"""Loopback-only HTTP shim for the Revit dockable panel (WebView2 JS).

The MCP hub (mcp_server.py) speaks stdio to AI clients (Claude Desktop/Code) —
a browser page in WebView2 cannot launch or speak to a stdio subprocess, so
the panel UI talks HTML/JS to the add-in over the WebView2 message bridge,
and the add-in reaches the hub via localhost. This module runs the *same*
provider registry as the stdio server behind a minimal local-only HTTP
server, so the C# add-in can forward panel button clicks to real MCP tools.

This is not a general-purpose remote API: it binds 127.0.0.1 only, mirroring
every other switch in this product (Revit/Rhino/Navisworks bridges), and
exists purely so a WebView2 page in the same machine's Revit process can
reach the hub.
"""
from __future__ import annotations

import asyncio
import collections
import contextlib
import hmac
import json
import logging
import os
import queue
import select
import shutil
import socket
import socketserver
import threading
import time
from urllib.parse import parse_qs, urlsplit
from logging.handlers import RotatingFileHandler
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, Optional

from . import __version__, agent_bridge
from . import agent_native
from . import call_limits
from .config import config
from .errors import CommandFailed, InvalidArgument, RevitMCPError
from .registry_factory import build_registry
from .security.approval import HUMAN_ONLY_TOOLS
from .security.safe_paths import PLAN_ID_RE
from .security.proof import panel_plans_redacted
from .security.audit import redact_data, redact_for_approval, redact_known_secrets, register_secret_value
from .security.dispatch import run_gated_tool
from .security.read_mode import ReadModeViolation
from .security.dev_mode import set_panel_mode
from .security.panel_token import (
    REVIEWER_HEADER,
    TOKEN_HEADER,
    PanelTokenError,
    load_or_create_token,
    read_reviewer_token,
    read_token,
)
from .security.workspace import WorkspaceMonitor

logger = logging.getLogger(__name__)

DEFAULT_PORT = 8787

# report_generator writes exports directly to the workspace root (see
# modules/report_generator/module.py's _ws_dir). Other modules keep their own
# state there too (qaqc_issues.db, saved_selections.json) - these are never
# something a user exported and would want to open, so they're excluded by
# name even though qaqc_issues.db shares a report extension.
REPORT_EXTENSIONS = {".xlsx", ".csv", ".db"}
NON_REPORT_FILENAMES = {"qaqc_issues.db", "clash_triage.db"}


# (plan_actions is NOT here: it reads before-values from Revit, so it must be routed or refused like
# any tool that reaches Revit.)
# Tools that only touch the hub's own plan files and never call a Revit bridge. With several
# Revits open they do not need an `instance`; everything else does (see resolve_instance).
HUB_LOCAL_TOOLS = frozenset({"list_pending_plans", "approve_plan", "reject_plan", "get_proof_bundle"})

# What the read-only reviewer credential may reach. Everything not listed here needs the approving
# token (default deny): approve, reject, rollback, execute, plan, mode changes, chat, unknown routes.
REVIEWER_GET_ROUTES = frozenset({"/diagnostics", "/reports"})
REVIEWER_TOOLS = frozenset({"list_pending_plans", "get_proof_bundle"})
REVIEWER_REFUSAL = "This is a read-only reviewer credential. Only the approving token can do this."

MAX_BODY_BYTES = 1_048_576
# Deepest JSON nesting a request body may have. Real panel requests are a few levels deep; a
# deeper body is refused before any tool sees it, so no recursive walk can overflow the stack.
MAX_JSON_DEPTH = 64
MAX_TOKEN_HEADER_CHARS = 256
FAILURE_LIMIT = 20
FAILURE_WINDOW_SECONDS = 60.0
# Seconds a blocking read or write on one connection may wait. Bounds a slow or stalled request
# body; it does not limit how long a tool call runs.
SOCKET_TIMEOUT_SECONDS = 30
# Most request threads the hub runs at once (AEC_PANEL_MAX_THREADS). RESERVED_EXECUTE_SLOTS of
# them serve only requests whose path is /execute, so the panel's approve and execute calls still
# get a thread while other routes fill the rest. The tool name is in the body, so the reservation
# covers /execute as a whole, not only approval tools.
DEFAULT_MAX_THREADS = 32
MIN_MAX_THREADS = 4
MAX_MAX_THREADS = 256
RESERVED_EXECUTE_SLOTS = 2
BUSY_RETRY_AFTER_SECONDS = 1
BUSY_ERROR = "The panel hub is busy. Try again in a moment."


def max_threads_from_env(environ: Any = None) -> int:
    """``AEC_PANEL_MAX_THREADS`` as an int in 4-256. Unset gives 32; a bad or out-of-range value
    gives 32 and logs a warning."""
    env = os.environ if environ is None else environ
    raw = env.get("AEC_PANEL_MAX_THREADS")
    if raw is None or not str(raw).strip():
        return DEFAULT_MAX_THREADS
    try:
        value: int | None = int(str(raw).strip())
    except ValueError:
        value = None
    if value is None or not MIN_MAX_THREADS <= value <= MAX_MAX_THREADS:
        logger.warning(
            "AEC_PANEL_MAX_THREADS=%r is not a whole number from %d to %d; using %d.",
            raw, MIN_MAX_THREADS, MAX_MAX_THREADS, DEFAULT_MAX_THREADS,
        )
        return DEFAULT_MAX_THREADS
    return value


def _busy_response_bytes() -> bytes:
    body = json.dumps({"ok": False, "kind": "hub_busy", "error": BUSY_ERROR}).encode("utf-8")
    head = (
        "HTTP/1.0 503 Service Unavailable\r\n"
        "Content-Type: application/json\r\n"
        f"Content-Length: {len(body)}\r\n"
        f"Retry-After: {BUSY_RETRY_AFTER_SECONDS}\r\n"
        "Connection: close\r\n\r\n"
    ).encode("ascii")
    return head + body


# A refused client's request is drained for at most this long and this many bytes.
REFUSAL_DRAIN_SECONDS = 0.25
REFUSAL_DRAIN_MAX_BYTES = 1024 * 1024
# Refused sockets wait for one closer thread in a queue of this size. When it is full, a refused
# socket is closed after a non-blocking read, so the accept thread waits on a client for at most
# REFUSAL_LAST_RESORT_WAIT_SECONDS.
REFUSAL_CLOSER_QUEUE = 32
# Last-resort path (closer queue full): wait this long for the request to arrive before closing.
REFUSAL_LAST_RESORT_WAIT_SECONDS = 0.05

# Request line and headers must arrive this fast on a reserved /execute slot.
RESERVED_HEADER_TIMEOUT_SECONDS = 2.0


class BoundedThreadingHTTPServer(ThreadingHTTPServer):
    """ThreadingHTTPServer with a cap on request threads.

    A slot is taken on the accept thread before a request thread starts. General slots go first;
    when they are all in use, a connection gets one of the ``reserved_execute`` slots, and its
    thread answers 503 unless the request path is ``/execute``. When every slot is in use, the
    connection is answered 503 with ``Retry-After`` on the accept thread and handed to one shared
    closer thread that drains and closes it; no thread starts per refused connection. A slot is released when its request ends, also after an exception, and before the socket closes.
    """

    def __init__(self, server_address, handler_class, max_threads: int = DEFAULT_MAX_THREADS,
                 reserved_execute: int = RESERVED_EXECUTE_SLOTS, bind_and_activate: bool = True) -> None:
        if reserved_execute < 0 or max_threads <= reserved_execute:
            raise ValueError("max_threads must be larger than reserved_execute")
        self.max_threads = max_threads
        self.reserved_execute = reserved_execute
        self._general_slots = threading.BoundedSemaphore(max_threads - reserved_execute)
        self._execute_slots = threading.BoundedSemaphore(reserved_execute) if reserved_execute else None
        self._slot_state = threading.local()
        self._count_lock = threading.Lock()
        self.active_threads = 0
        self.refused_busy = 0
        self._refusal_queue: queue.Queue = queue.Queue(maxsize=REFUSAL_CLOSER_QUEUE)
        self._refusal_closer: threading.Thread | None = None
        super().__init__(server_address, handler_class, bind_and_activate)

    def current_slot(self) -> str:
        """``general`` or ``execute`` for the calling request thread (``general`` elsewhere)."""
        return getattr(self._slot_state, "kind", "general")

    def _take_slot(self) -> str | None:
        if self._general_slots.acquire(blocking=False):
            return "general"
        if self._execute_slots is not None and self._execute_slots.acquire(blocking=False):
            return "execute"
        return None

    def _release_slot(self, kind: str) -> None:
        if kind == "general":
            self._general_slots.release()
        elif self._execute_slots is not None:
            self._execute_slots.release()

    def _refuse_busy(self, request) -> None:
        """Answer 503 on the accept thread, then hand the socket to the closer thread.

        The closer sends FIN, reads what the client sent (bounded in bytes and time) and closes, so
        closing with unread data does not reset the connection before the client reads the 503.
        Windows resets (WinError 10053) otherwise. The accept thread does not wait for the drain.
        """
        with self._count_lock:
            self.refused_busy += 1
        try:
            request.settimeout(1.0)
            request.sendall(_busy_response_bytes())
            with contextlib.suppress(OSError):
                request.shutdown(socket.SHUT_WR)
        except OSError:
            self.shutdown_request(request)
            return
        try:
            self._refusal_queue.put_nowait(request)
        except queue.Full:
            self._drain_nonblocking(request)
            self.shutdown_request(request)
            return
        self._ensure_refusal_closer()

    def _ensure_refusal_closer(self) -> None:
        with self._count_lock:
            if self._refusal_closer is not None and self._refusal_closer.is_alive():
                return
            t = threading.Thread(target=self._run_refusal_closer, name="panel-refusal-closer", daemon=True)
            self._refusal_closer = t
        t.start()

    def _run_refusal_closer(self) -> None:
        while True:
            try:
                request = self._refusal_queue.get(timeout=5.0)
            except queue.Empty:
                with self._count_lock:
                    if self._refusal_queue.empty():
                        self._refusal_closer = None
                        return
                continue
            try:
                self._drain_bounded(request)
            finally:
                self.shutdown_request(request)

    @staticmethod
    def _drain_nonblocking(request) -> None:
        with contextlib.suppress(OSError, ValueError):
            # A client that connected a moment ago may not have its request bytes here yet. Closing
            # with data still arriving makes Windows reset the connection and drop the 503, so wait
            # briefly (bounded) for the first bytes before draining what is there.
            select.select([request], [], [], REFUSAL_LAST_RESORT_WAIT_SECONDS)
        with contextlib.suppress(OSError):
            request.setblocking(False)
            for _ in range(16):
                if not request.recv(65536):
                    break

    @staticmethod
    def _drain_bounded(request) -> None:
        deadline = time.monotonic() + REFUSAL_DRAIN_SECONDS
        remaining_bytes = REFUSAL_DRAIN_MAX_BYTES
        with contextlib.suppress(OSError):
            while remaining_bytes > 0:
                left = deadline - time.monotonic()
                if left <= 0:
                    break
                request.settimeout(left)
                data = request.recv(min(65536, remaining_bytes))
                if not data:
                    break
                remaining_bytes -= len(data)

    def process_request(self, request, client_address) -> None:
        kind = self._take_slot()
        if kind is None:
            self._refuse_busy(request)
            return
        if self.block_on_close:
            vars(self).setdefault("_threads", socketserver._Threads())  # as ThreadingMixIn does
        t = threading.Thread(target=self._process_request_in_slot, args=(request, client_address, kind))
        t.daemon = self.daemon_threads
        with self._count_lock:
            self.active_threads += 1
        try:
            t.start()
        except RuntimeError:
            with self._count_lock:
                self.active_threads -= 1
            self._release_slot(kind)
            self._refuse_busy(request)
            return
        self._threads.append(t)

    def _process_request_in_slot(self, request, client_address, kind: str) -> None:
        self._slot_state.kind = kind
        released = False

        def release() -> None:
            nonlocal released
            if released:
                return
            released = True
            self._slot_state.kind = "general"
            with self._count_lock:
                self.active_threads -= 1
            self._release_slot(kind)

        try:
            try:
                self.finish_request(request, client_address)
            except Exception:
                self.handle_error(request, client_address)
        finally:
            # Free the slot before the socket closes. A client that has seen the end of its
            # response (EOF) can then connect again and always finds this slot free.
            release()
            self.shutdown_request(request)


class InstanceRoutingError(Exception):
    """The request cannot be routed to exactly one Revit. The message is safe to show."""


class FailureLimiter:
    """Light cap on failed token checks (default 20 per minute per process).

    It only throttles *failures*: a request with the right token is never counted or
    limited, so an attacker spraying bad tokens cannot lock the real panel out. Over the
    limit, a bad request is answered 429 without further work or logging.
    """

    def __init__(self, limit: int = FAILURE_LIMIT, window: float = FAILURE_WINDOW_SECONDS) -> None:
        self.limit = limit
        self.window = window
        self._events: collections.deque = collections.deque(maxlen=limit + 1)
        self._lock = threading.Lock()

    def record_failure(self) -> bool:
        """Record a failed attempt. Returns False once the limit for the window is exceeded."""
        now = time.monotonic()
        with self._lock:
            while self._events and now - self._events[0] > self.window:
                self._events.popleft()
            self._events.append(now)
            return len(self._events) <= self.limit


def _describe_instances(switches) -> str:
    return "; ".join(
        f"pid {s.pid} (Revit {s.host_version}, started {s.started_at})" for s in switches
    ) or "none"


def resolve_instance(instance: Any, tool: str):
    """Pick the Revit bridge a request should act on, from the live bridge registry.

    ``instance`` is ``{"pid": <Revit process id>, "document": <title, informational>}``, sent
    by the add-in that hosts the panel. Rules:

    * Mock mode, or an explicit MCP_REVIT_BRIDGE_URL: no routing (returns None).
    * Hub-local tools with no ``instance``: no routing (they never reach Revit).
    * ``instance`` given: must match a live registry entry by pid, else an error listing the
      live instances. The registry decides the endpoint and token, never the request.
    * No ``instance``: the single live instance; no live instance returns None (the provider
      reports "no bridge"); two or more is refused rather than guessed.

    The document title is not in the registry, so it is carried for messages only and is
    not used to match. A pid alone can be reused by Windows; that is the open item in
    docs/adr/0014-multi-revit-routing.md.
    """
    from .config import BridgeMode
    from .bridge import discovery

    if config.mode != BridgeMode.bridge or config.bridge_url:
        return None
    pid = None
    if instance is not None:
        raw_pid = instance.get("pid") if isinstance(instance, dict) else None
        if isinstance(raw_pid, bool) or not isinstance(raw_pid, int):
            raise InstanceRoutingError("'instance' must be an object with an integer 'pid' (the Revit process id).")
        pid = raw_pid
    elif tool in HUB_LOCAL_TOOLS:
        return None

    live = [s for s in discovery.discover_switch_list(prune=False) if s.provider_id == "revit"]
    if pid is not None:
        for switch in live:
            if switch.pid == pid:
                return switch
        raise InstanceRoutingError(
            f"No live Revit bridge for process {pid}. Live Revit instances: {_describe_instances(live)}. "
            "Reopen the panel from that Revit, or restart it."
        )
    if len(live) > 1:
        raise InstanceRoutingError(
            "More than one Revit is open and the request did not say which one. "
            f"Live Revit instances: {_describe_instances(live)}. "
            "Use the panel in the Revit you mean, or close the others."
        )
    return live[0] if live else None


def _route(registry, switch):
    if switch is None:
        return contextlib.nullcontext()
    provider = registry.get_provider("revit")
    if provider is None or not hasattr(provider, "routed_to"):
        return contextlib.nullcontext()
    return provider.routed_to(switch.endpoint, switch.session_token, switch)


def _run_tool_sync(registry, approval_provider, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
    """Execute one tool call to completion in a fresh event loop.

    Mirrors the approval-gate check and post-execution plan-state transition
    that mcp_server.py's call_tool() applies, so a tool called through the
    panel is gated identically to one called through MCP.
    """
    async def _run() -> Dict[str, Any]:
        if name in HUMAN_ONLY_TOOLS:
            # The panel's Plans view: the channel is recorded as 'panel' by this route,
            # never taken from the request. See docs/security.md for what this route
            # does not authenticate.
            return await approval_provider.execute_human_tool(name, arguments, via="panel")
        return await run_gated_tool(registry, approval_provider.gate, name, arguments)

    return asyncio.run(_run())


APPROVAL_MODE_NOTES = {
    "look_only": "Look only: I read, never change the model.",
    "ask_first": "Ask me first: changes need your approval in this panel.",
    "auto": "Auto: approvals are skipped. Not recommended.",
}


def collect_diagnostics(workspace_dir: Path, approval_mode: Any = None, auto_window: Any = None,
                        dev_mode: bool = False, dev_token: Optional[str] = None,
                        reviewer: bool = False) -> Dict[str, Any]:
    """Install-to-first-check status: one entry per thing that can block a first run.

    Each check carries a ``next_step`` so the panel can show a specific recovery
    action instead of a generic connection error.

    ``reviewer`` (#210): read-only. No write test, and no absolute workspace path in the answer.
    """
    from .bridge.discovery import available_host_versions
    from .config import BridgeMode, normalize_approval_mode

    mode_value = normalize_approval_mode(config.approval_mode if approval_mode is None else approval_mode)
    dev_mode = bool(dev_mode and mode_value == "auto")
    mode_note = "Dev mode: approvals are skipped until you switch it off. Calls are audited." if dev_mode else APPROVAL_MODE_NOTES[mode_value]
    dev_token = dev_token if isinstance(dev_token, str) else None
    # Reporting only: the folder that holds plans and the Dev key, and why Dev reads off.
    if dev_mode:
        dev_off_reason = None
    elif mode_value == "look_only":
        dev_off_reason = "approval mode is look_only; Dev mode is never allowed in it"
    else:
        from .security.dev_mode import dev_off_reason as _dev_off_reason
        dev_off_reason = _dev_off_reason(workspace_dir, token=dev_token)
    checks = []

    def add(check_id: str, ok: bool, detail: str, next_step: str = "") -> None:
        checks.append({"id": check_id, "ok": ok, "detail": detail, "next_step": "" if ok else next_step})

    add("hub", True, "Panel hub is running.")

    if config.mode == BridgeMode.mock:
        add(
            "mode", False,
            "Hub is in mock mode: tools return generated sample data, not your Revit model.",
            "Set MCP_REVIT_MODE=bridge and restart the hub.",
        )
    else:
        add("mode", True, f"Hub mode is '{config.mode.value}'.")
        versions = available_host_versions("revit", prune=False)
        add(
            "revit_bridge", bool(versions),
            f"Live Revit bridge(s): {', '.join(versions)}." if versions else "No live Revit bridge found.",
            "Open Revit with the AEC Model Bridge add-in loaded and an active project, then refresh. "
            "If Revit is open, check that the add-in matches your Revit version (docs/install.md).",
        )

    if reviewer:
        add(
            "workspace", workspace_dir.is_dir(),
            "Workspace folder exists. A reviewer does not run the write test." if workspace_dir.is_dir()
            else "Workspace folder does not exist.",
            "Ask the approver to run the setup check.",
        )
    else:
        try:
            workspace_dir.mkdir(parents=True, exist_ok=True)
            probe = workspace_dir / ".diagnostics-write-test"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink()
            add("workspace", True, f"Workspace is writable: {workspace_dir}")
        except OSError as e:
            add(
                "workspace", False, f"Workspace is not writable: {workspace_dir} ({e.strerror or e})",
                "Set MCP_REVIT_WORKSPACE_DIR to a folder you can write to and restart the hub.",
            )

    ai_ok = (bool(config.anthropic_api_key) or shutil.which("claude") is not None
             or shutil.which("codex") is not None)
    add(
        "ai_provider", ai_ok,
        "An AI provider is available for panel chat." if ai_ok else "No AI provider for panel chat.",
        "Set MCP_REVIT_ANTHROPIC_API_KEY, or install and sign in to the claude or codex CLI, then restart Revit.",
    )

    add(
        "approval_mode", mode_value != "auto", mode_note,
        "Set approval_mode to ask_first (or look_only) so changes need your approval, then restart the hub.",
    )

    result = {
        "ok": all(c["ok"] for c in checks),
        "hub_version": __version__,
        "approval_mode": mode_value,
        "approval_mode_note": mode_note,
        "dev_mode": dev_mode,
        "workspace_dir": str(workspace_dir),
        "dev_off_reason": dev_off_reason,
        "auto_expires_at": auto_window["expires_at"] if not dev_mode and mode_value == "auto" and isinstance(auto_window, dict) else None,
        "checks": checks,
    }
    if reviewer:
        del result["workspace_dir"]
    return result


def _reject_constant(name: str) -> Any:
    raise ValueError(f"{name} is not valid JSON")


def _finite_float(text: str) -> float:
    value = float(text)
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError("number out of range")
    return value


def _json_depth_exceeds(value: Any, limit: int) -> bool:
    """True when ``value`` nests lists or objects deeper than ``limit``. Iterative, so it
    cannot overflow the stack itself."""
    stack = [(value, 1)]
    while stack:
        item, depth = stack.pop()
        if isinstance(item, (dict, list)):
            if depth > limit:
                return True
            children = item.values() if isinstance(item, dict) else item
            stack.extend((child, depth + 1) for child in children)
    return False


def parse_json_object(raw: bytes) -> Dict[str, Any]:
    """Parse a panel request body. Raises ValueError (with a plain message) for anything that is
    not a strict UTF-8 JSON object of bounded depth: invalid UTF-8, NaN or Infinity, numbers
    too long or too large, nesting deeper than MAX_JSON_DEPTH, or a non-object top level."""
    try:
        body = json.loads(raw or b"{}", parse_constant=_reject_constant, parse_float=_finite_float)
    except RecursionError:
        raise ValueError("Request body is nested too deeply") from None
    except ValueError:  # JSONDecodeError, UnicodeDecodeError, int digit limit, NaN/Infinity
        raise ValueError("Request body must be valid JSON") from None
    if not isinstance(body, dict):
        raise ValueError("Request body must be a JSON object")
    if _json_depth_exceeds(body, MAX_JSON_DEPTH):
        raise ValueError("Request body is nested too deeply")
    return body


class PanelRequestHandler(BaseHTTPRequestHandler):
    registry = None
    approval_provider = None
    workspace = None
    token: str | None = None
    reviewer_token: str | None = None
    role: str = ""
    failures: FailureLimiter | None = None
    limiter: call_limits.RateLimiter | None = None
    timeout = SOCKET_TIMEOUT_SECONDS
    _stale_logged = False

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        logger.debug("panel_server: " + format, *args)

    def _on_reserved_slot(self) -> bool:
        current_slot = getattr(self.server, "current_slot", None)
        return callable(current_slot) and current_slot() == "execute"

    def setup(self) -> None:
        super().setup()
        if self._on_reserved_slot():
            # A reserved /execute slot must not be held by a client that sends its request line or
            # headers slowly (#336 review): the route is unknown until they arrive, so they get a
            # short read timeout. The normal timeout is restored once the route is /execute.
            self.connection.settimeout(RESERVED_HEADER_TIMEOUT_SECONDS)

    def parse_request(self) -> bool:
        if not super().parse_request():
            return False
        reserved = self._on_reserved_slot()
        if reserved and self.path.split("?", 1)[0] == "/execute":
            self.connection.settimeout(self.timeout)
        if reserved and self.path.split("?", 1)[0] != "/execute":
            # A reserved slot serves only /execute; other routes wait for a general slot.
            self.close_connection = True
            self._send_json(503, {"ok": False, "kind": "hub_busy", "error": BUSY_ERROR},
                            headers={"Retry-After": str(BUSY_RETRY_AFTER_SECONDS), "Connection": "close"})
            return False
        return True

    def _send_json(self, status: int, payload: Dict[str, Any], headers: Dict[str, str] | None = None) -> None:
        try:
            body = json.dumps(payload, allow_nan=False).encode("utf-8")
        except ValueError:
            status = 500
            body = json.dumps({"ok": False, "error": "The response held a number that is not valid JSON."}).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _rate_limited(self, route: str) -> bool:
        """Answer 429 with Retry-After and return True when ``route`` is over its limit."""
        limiter = self.limiter
        refusal = limiter.check_route(route) if limiter is not None else None
        if refusal is None:
            return False
        self._send_json(429, {
            "ok": False, "kind": "rate_limited", "error": refusal.message(),
            "retry_after_seconds": refusal.retry_after_seconds,
        }, headers={"Retry-After": str(refusal.retry_after_seconds)})
        return True

    def _reject(self, status: int, error: str) -> bool:
        """Send an error and return False. Reads (a bounded amount of) the request
        body first: closing a socket with unread data makes Windows send a reset
        that can destroy the response before the client reads it."""
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if 0 < length <= 1_048_576:
            try:
                self.rfile.read(length)
            except OSError:
                pass
        self._send_json(status, {"ok": False, "error": error})
        return False

    def _authorize(self, is_post: bool) -> bool:
        """Reject requests with an unexpected Host, any Origin, or a non-JSON POST.

        The only legitimate caller is the add-in's C# HttpClient, which sends a
        loopback Host and no Origin header. Sends the error response and returns
        False when the request must not proceed. No CORS headers are served and
        OPTIONS is not handled.
        """
        port = self.server.server_address[1]
        allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}
        host = (self.headers.get("Host") or "").strip().lower()
        if host not in allowed_hosts:
            return self._reject(403, "Forbidden host")
        if self.headers.get("Origin") is not None:
            return self._reject(403, "Requests with an Origin header are not allowed")
        if is_post:
            ctype = (self.headers.get("Content-Type") or "").split(";", 1)[0].strip().lower()
            if ctype != "application/json":
                return self._reject(415, "Content-Type must be application/json")
        return True

    def _check_token(self) -> bool:
        """Require the per-user token (header X-AMB-Token) with a constant-time compare.

        The response never says whether the header was missing or wrong. A hub with no token
        configured refuses everything (fail closed).
        """
        def matches(header: str, expected: str | None) -> bool:
            supplied = self.headers.get(header) or ""
            return bool(expected) and 0 < len(supplied) <= MAX_TOKEN_HEADER_CHARS and hmac.compare_digest(
                supplied.encode("utf-8"), (expected or "").encode("utf-8")
            )

        self.role = ""
        if matches(TOKEN_HEADER, self.token):
            self.role = "approver"
            return True
        # A wrong approving token is a failed login even when a valid reviewer header comes with it.
        if not self.headers.get(TOKEN_HEADER) and matches(REVIEWER_HEADER, getattr(self, "reviewer_token", None)):
            self.role = "reviewer"
            return True
        limiter = self.failures
        if limiter is not None and not limiter.record_failure():
            return self._reject(429, "Too many failed requests")
        self._warn_if_token_file_changed()
        return self._reject(401, "Unauthorized")

    def _refuse_reviewer(self) -> bool:
        """403 for a reviewer on anything outside the read allowlist. Returns True if refused."""
        if self.role != "reviewer":
            return False
        self._reject(403, REVIEWER_REFUSAL)
        return True

    def _warn_if_token_file_changed(self) -> None:
        """Log (once, without any token text) when the token file no longer matches this hub."""
        cls = type(self)
        if cls._stale_logged or not self.token:
            return
        try:
            on_disk = read_token()
        except PanelTokenError:
            on_disk = None
        if on_disk is not None and not hmac.compare_digest(on_disk.encode(), self.token.encode()):
            cls._stale_logged = True
            logger.warning(
                "The panel token file changed after this hub started. Restart the hub so it uses the new token."
            )

    def _read_body(self) -> bytes | None:
        """Read the request body (bounded). Sends 400/413 and returns None when it is unusable."""
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = -1
        if length < 0:
            self._send_json(400, {"ok": False, "error": "Invalid Content-Length"})
            return None
        if length > MAX_BODY_BYTES:
            self._send_json(413, {"ok": False, "error": "Request body too large"})
            return None
        return self.rfile.read(length) if length else b"{}"

    def _read_json_object(self) -> Dict[str, Any] | None:
        """Read and parse the body (see parse_json_object). Sends 400/413 and returns None when
        it is unusable."""
        raw = self._read_body()
        if raw is None:
            return None
        try:
            return parse_json_object(raw)
        except ValueError as e:
            self._send_json(400, {"ok": False, "error": str(e)})
            return None

    def _handle_plan_page(self) -> None:
        """A static page for the link the server hands out after plan_actions (/panel?plan=<id>).

        It needs no token because it holds no plan data and no controls: it names the plan and
        says where to review it. Approval happens only in the Revit panel or the approve command.
        """
        plan_ids = parse_qs(urlsplit(self.path).query, keep_blank_values=True).get("plan", [])
        if len(plan_ids) != 1 or not PLAN_ID_RE.fullmatch(plan_ids[0]):
            self._send_html(400, "<p>This link needs one plan id such as plan_0123456789ab.</p>")
            return
        self._send_html(200, (
            f"<h1>Plan {plan_ids[0]} is waiting for review</h1>"
            "<p>Open the AEC Model Bridge panel in Revit and choose the Plans view. "
            "Read the plan there, then approve or reject it.</p>"
            "<p>This page cannot approve, reject or run a plan.</p>"
        ))

    def _send_html(self, status: int, fragment: str) -> None:
        body = ("<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
                "<title>AEC Model Bridge</title></head><body>" + fragment + "</body></html>").encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'none'")
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:  # noqa: N802
        if not self._authorize(is_post=False):
            return
        if self.path == "/health":
            self._send_json(200, {"status": "healthy"})
            return
        if self.path.split("?", 1)[0] == "/panel":
            self._handle_plan_page()
            return
        if not self._check_token():
            return
        if self.role == "reviewer" and self.path not in REVIEWER_GET_ROUTES:
            self._refuse_reviewer()
            return
        if self.path == "/diagnostics":
            gate = getattr(self.approval_provider, "gate", None)
            self._send_json(200, collect_diagnostics(
                    self.workspace.allowed_directories[0],
                    getattr(gate, "approval_mode", None) if gate is not None else getattr(self.approval_provider, "approval_mode", None),
                    gate.auto_window() if gate is not None and hasattr(gate, "auto_window") else None,
                    bool(getattr(gate, "dev_mode", False)),
                    dev_token=getattr(gate, "override_token", None),
                    reviewer=self.role == "reviewer",
                ),
            )
            return
        if self.path == "/reports":
            self._handle_list_reports()
            return
        if self.path == "/agent/providers":
            self._handle_agent_providers()
            return
        self._send_json(404, {"ok": False, "error": f"Unknown path '{self.path}'"})

    def _handle_set_approval_mode(self) -> None:
        """Authenticated panel switch for timed Auto, persistent Dev, or Ask first.
        Enabling either override requires confirm:true; look_only is never relaxed."""
        body = self._read_json_object()
        if body is None:
            return

        gate = self.approval_provider.gate
        mode = body.get("mode")
        if mode in ("auto", "dev"):
            if gate.baseline_approval_mode == "look_only":
                self._send_json(409, {"ok": False, "error": "Approvals are locked to look-only for this hub; "
                                      "the panel cannot relax them."})
                return
            if body.get("confirm") is not True:
                self._send_json(400, {"ok": False, "error": "Switching to Auto or Dev needs an explicit confirmation."})
                return
            if mode == "dev" and set(body) - {"mode", "confirm"}:
                self._send_json(400, {"ok": False, "error": "Dev accepts only mode and confirm; filesystem scope is unchanged."})
                return
            try:
                set_panel_mode(gate.workspace_dir, mode, token=self.token or "", minutes=body.get("minutes"))
            except (OSError, RevitMCPError, PanelTokenError) as e:
                self._send_json(500, {"ok": False, "error": redact_data(f"Could not save the approval mode: {e}")})
                return
            logger.warning("Approval mode switched to %s from the panel (expires %s)",
                           mode.upper(), (gate.auto_window() or {}).get("expires_at"))
        elif mode in ("ask_first", "required"):
            try:
                set_panel_mode(gate.workspace_dir, mode, token=self.token or "")
            except OSError as e:
                self._send_json(500, {"ok": False, "error": redact_data(f"Could not save the approval mode: {e}")})
                return
            logger.info("Approval mode set back to ask_first from the panel")
        else:
            self._send_json(400, {"ok": False, "error": "mode must be 'auto', 'dev' or 'ask_first'"})
            return

        self._send_json(200, collect_diagnostics(gate.workspace_dir, gate.approval_mode, gate.auto_window(), gate.dev_mode,
                                                  dev_token=gate.override_token))

    def _handle_agent_providers(self) -> None:
        """Reports which chat providers are actually usable right now, so the
        panel's dropdown can show/enable options accordingly. "claude" covers
        both the native (API key) and CLI-fallback paths that /agent/chat's
        dispatch chain below may route to; "codex" has no native path (CLI
        only, per Task 1's ADR)."""
        claude_available = bool(config.anthropic_api_key) or shutil.which("claude") is not None
        codex_available = shutil.which("codex") is not None
        self._send_json(200, {"ok": True, "providers": {"claude": claude_available, "codex": codex_available}})

    def _handle_list_reports(self) -> None:
        workspace_dir = self.workspace.allowed_directories[0]
        reviewer = self.role == "reviewer"
        reports = [
            {
                **({} if reviewer else {"path": str(entry)}),
                "name": entry.name,
                "modified": entry.stat().st_mtime,
            }
            for entry in workspace_dir.iterdir()
            if entry.is_file()
            and entry.suffix.lower() in REPORT_EXTENSIONS
            and entry.name not in NON_REPORT_FILENAMES
        ]
        reports.sort(key=lambda r: r["modified"], reverse=True)
        self._send_json(200, {"ok": True, "reports": reports})

    def do_POST(self) -> None:  # noqa: N802
        if not self._authorize(is_post=True):
            return
        if not self._check_token():
            return
        if self.role == "reviewer" and self.path != "/execute":
            self._refuse_reviewer()
            return
        if self.path == "/agent/chat":
            self._handle_agent_chat()
            return
        if self.path == "/approval-mode":
            self._handle_set_approval_mode()
            return

        if self.path != "/execute":
            self._send_json(404, {"ok": False, "error": f"Unknown path '{self.path}'"})
            return

        body = self._read_json_object()
        if body is None:
            return

        tool = body.get("tool")
        arguments = body.get("arguments", {})
        if self.role == "reviewer" and (not isinstance(tool, str) or tool not in REVIEWER_TOOLS):
            self._send_json(403, {"ok": False, "error": REVIEWER_REFUSAL})
            return
        if not tool or not isinstance(tool, str):
            self._send_json(400, {"ok": False, "error": "Request body must include a string 'tool' field"})
            return
        # The person's approve, reject and rollback clicks are never rate limited.
        if tool not in HUMAN_ONLY_TOOLS and self._rate_limited("panel_execute"):
            return
        if not isinstance(arguments, dict):
            self._send_json(400, {"ok": False, "error": "'arguments' must be a JSON object"})
            return

        if tool not in HUMAN_ONLY_TOOLS and self.registry.lookup_tool_provider(tool) is None:
            # The caller's input, not a hub fault. A ValueError from inside a provider stays 500.
            self._send_json(400, {"ok": False, "error": f"Unknown tool '{tool}'"})
            return

        try:
            # A reviewer never picks an instance: a bad one would list the live Revit sessions.
            switch = resolve_instance(None if self.role == "reviewer" else body.get("instance"), tool)
        except InstanceRoutingError as e:
            self._send_json(409, {"ok": False, "error": str(e)})
            return

        try:
            with _route(self.registry, switch):
                result = _run_tool_sync(self.registry, self.approval_provider, tool, arguments)
            if tool == "list_pending_plans":
                # Fail closed if redaction would change what the person approves.
                result = panel_plans_redacted(result, redact_data, redact_for_approval)
            else:
                result = redact_data(result)
            self._send_json(200, {"ok": True, "result": result})
        except (ReadModeViolation, InvalidArgument) as e:
            self._send_json(400, {"ok": False, "error": redact_data(str(e))})
        except CommandFailed as e:
            failure = {"ok": False, "error": redact_data(str(e))}
            if e.payload is not None:
                failure["result"] = redact_data(e.payload)
            self._send_json(409, failure)
        except RevitMCPError as e:
            self._send_json(409, {"ok": False, "error": redact_data(str(e))})
        except Exception as e:
            self._send_json(500, {"ok": False, "error": redact_data(str(e))})

    def _handle_agent_chat(self) -> None:
        body = self._read_json_object()
        if body is None:
            return
        # Checked after the body is read: closing a socket with unread data can reset it on Windows.
        if self._rate_limited("panel_chat"):
            return

        message = body.get("message")
        if not message or not isinstance(message, str):
            self._send_json(400, {"ok": False, "error": "Request body must include a string 'message' field"})
            return

        provider = body.get("provider") or "claude"
        session_id = body.get("session_id")

        try:
            switch = resolve_instance(body.get("instance"), "agent_chat")
        except InstanceRoutingError as e:
            self._send_json(409, {"ok": False, "error": str(e)})
            return
        uses_cli = provider == "codex" or not config.anthropic_api_key
        if uses_cli:
            # The CLI starts its own MCP server process, which picks the newest Revit and cannot
            # be pinned yet (docs/adr/0014-multi-revit-routing.md, problem 4). Refuse rather than guess.
            from .bridge import discovery
            from .config import BridgeMode

            live = [s for s in discovery.discover_switch_list(prune=False) if s.provider_id == "revit"]
            if config.mode == BridgeMode.bridge and not config.bridge_url and len(live) > 1:
                self._send_json(409, {"ok": False, "error": (
                    "More than one Revit is open, and chat through the claude/codex CLI cannot be pinned to one yet. "
                    f"Live Revit instances: {_describe_instances(live)}. Close the others, or set "
                    "MCP_REVIT_ANTHROPIC_API_KEY to use the built-in assistant."
                )})
                return

        try:
            with _route(self.registry, switch):
                result = self._dispatch_chat(provider, message, session_id)
        except Exception as e:
            self._send_json(500, {"ok": False, "error": redact_data(str(e))})
            return

        if not result.get("ok"):
            result["error"] = redact_data(result.get("error", ""))
        self._send_json(200 if result.get("ok") else 502, result)

    def _dispatch_chat(self, provider: str, message: str, session_id: Any) -> Dict[str, Any]:
        if provider == "codex":
            # codex has no native path (Task 1's ADR scopes it as
            # CLI-only) - route here unconditionally, even when an API
            # key is configured for the "claude" native path. agent_bridge
            # itself reports a missing-CLI error if codex isn't on PATH.
            result = agent_bridge.run_agent_turn(provider, message, session_id)
        elif config.anthropic_api_key:
            # Native path takes priority for "claude" (or an unspecified
            # provider, which defaults to "claude") whenever an API key
            # is configured - it replaces the CLI-based "claude" option
            # entirely (see /agent/providers above for how the panel
            # learns this).
            result = agent_native.run_native_turn(message, session_id, self.registry, self.approval_provider)
        elif provider == "claude" and shutil.which("claude") is not None:
            # CLI fallback: only reached with no API key configured AND
            # the claude CLI resolvable on PATH.
            result = agent_bridge.run_agent_turn(provider, message, session_id)
        else:
            result = {
                "ok": False,
                "error": (
                    "No AI provider is available. Set the MCP_REVIT_ANTHROPIC_API_KEY "
                    "environment variable and restart Revit, or install and sign in "
                    "to the claude/codex CLI."
                ),
            }
        return result


def build_handler(workspace: WorkspaceMonitor | None, token: str, reviewer_token: str | None = None) -> type:
    """The request handler class bound to a fresh registry, approval gate and token. Opens no
    socket: build_server serves it, and tests drive it in memory."""
    registry, approval_provider, _job_manager, _module_registry, resolved_workspace = build_registry(workspace=workspace)
    return type("BoundPanelRequestHandler", (PanelRequestHandler,), {
        "registry": registry,
        "approval_provider": approval_provider,
        "workspace": resolved_workspace,
        "token": token,
        "reviewer_token": reviewer_token,
        "failures": FailureLimiter(),
        "limiter": call_limits.RateLimiter(),
        "_stale_logged": False,
    })


def _load_reviewer_token() -> str | None:
    """The reviewer token file, or None: off when absent. An unusable file leaves it off (fail closed)."""
    try:
        return read_reviewer_token()
    except PanelTokenError as e:
        logger.warning("Reviewer access is off: %s", e)
        return None


def build_server(
    port: int | None = None,
    workspace: WorkspaceMonitor | None = None,
    token: str | None = None,
    max_threads: int | None = None,
    reviewer_token: str | None = None,
) -> BoundedThreadingHTTPServer:
    """Build the hub. ``token`` defaults to the per-user token file (created if this is the first
    hub to start); raises PanelTokenError if that file is unsafe. A hub never runs without a token."""
    resolved_token = token if token is not None else load_or_create_token()
    if not resolved_token:
        raise PanelTokenError("The panel hub needs an access token.")
    register_secret_value(resolved_token)
    resolved_reviewer = reviewer_token if reviewer_token is not None else _load_reviewer_token()
    if resolved_reviewer == resolved_token:
        resolved_reviewer = None  # one secret must never be both roles
    if resolved_reviewer:
        register_secret_value(resolved_reviewer)
    handler = build_handler(workspace=workspace, token=resolved_token, reviewer_token=resolved_reviewer)
    resolved_port = port if port is not None else int(os.getenv("MCP_PANEL_HTTP_PORT", str(DEFAULT_PORT)))
    resolved_max = max_threads if max_threads is not None else max_threads_from_env()
    return BoundedThreadingHTTPServer(("127.0.0.1", resolved_port), handler, max_threads=resolved_max)


def default_log_path() -> Path:
    """``%APPDATA%/AECModelBridge/Logs/panel-hub.log``, beside the add-in's bridge.jsonl."""
    appdata = os.getenv("APPDATA")
    base = Path(appdata) if appdata else Path.home() / ".local" / "share"
    return base / "AECModelBridge" / "Logs" / "panel-hub.log"


def _mask_known_secrets(record: logging.LogRecord) -> bool:
    """Defence in depth: nothing should log the hub token, but if it ever did the file would not keep it."""
    try:
        text = record.getMessage()
    except Exception:
        return True
    masked = redact_known_secrets(text)
    if masked != text:
        record.msg, record.args = masked, None
    return True


class _RedactingFormatter(logging.Formatter):
    """Wraps another formatter and masks known secrets in the whole formatted line, tracebacks included."""

    def __init__(self, inner: logging.Formatter | None = None) -> None:
        super().__init__()
        self._inner = inner or logging.Formatter()

    def format(self, record: logging.LogRecord) -> str:
        return redact_known_secrets(self._inner.format(record))


def mask_secrets_on_all_handlers() -> None:
    """Install the redacting formatter on every handler of the package and root loggers (console too)."""
    for lg in (logging.getLogger(__name__.rsplit(".", 1)[0]), logging.getLogger()):
        for h in lg.handlers:
            if not isinstance(h.formatter, _RedactingFormatter):
                h.setFormatter(_RedactingFormatter(h.formatter))


def configure_file_logging(log_path: Path | None = None) -> Path | None:
    """Persist hub logs to a rotating file.

    The add-in launches the hub without capturing stdout/stderr, so without a
    file handler failures such as a stale plan state would be invisible.
    Returns the log path, or None if the file could not be opened (logging to a
    file must never stop the hub from starting).
    """
    path = log_path or default_log_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(path, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    except OSError:
        logger.warning("Could not open panel hub log file %s", path, exc_info=True)
        return None
    handler.addFilter(_mask_known_secrets)
    handler.setFormatter(_RedactingFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s")))
    package_logger = logging.getLogger(__name__.rsplit(".", 1)[0])
    package_logger.addHandler(handler)
    if package_logger.getEffectiveLevel() > logging.INFO:
        package_logger.setLevel(logging.INFO)
    return path


def run_panel_server() -> None:
    """Entry point for running the panel HTTP shim as a standalone process."""
    from .cli_flags import handle_standard_flags

    handle_standard_flags(
        "aec-model-bridge-panel-server",
        "Local HTTP shim for the AEC Model Bridge panel. Listens on 127.0.0.1 only.",
    )
    configure_file_logging()
    try:
        server = build_server()
        mask_secrets_on_all_handlers()
    except PanelTokenError as e:
        logger.error("Panel hub not started: %s", e)
        raise SystemExit(f"Panel hub not started: {e}") from None
    logger.info("Panel HTTP shim listening on http://127.0.0.1:%d", server.server_address[1])
    try:
        server.serve_forever()
    finally:
        server.shutdown()


if __name__ == "__main__":
    run_panel_server()
