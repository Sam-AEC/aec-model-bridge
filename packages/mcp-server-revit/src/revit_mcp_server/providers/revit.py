import asyncio
import copy
import re
import contextlib
import contextvars
import logging
import math
import os
from pathlib import Path
from typing import Any, Dict, List

import httpx

from ..bridge import cassette
from ..bridge.client import MAX_BATCH_COMMANDS, MAX_PLAN_BATCH_ACTIONS, BridgeClient
from ..bridge.contract_generated import validate_command
from ..bridge.routing import RoutedBridgeCache
from ..bridge.mock import MockBridge
from ..check_contract import PageSpec, paginate
from ..config import BridgeMode, config
from ..elicitation import missing_export_path
from ..errors import BridgeError, CommandFailed, WorkspaceViolation
from ..legacy.tools import TOOL_HANDLERS
from ..script_lint import lint_script
from ..security import file_binding
from ..security.read_mode import execute_python_payload, is_read_mode_call
from ..security.workspace import WorkspaceMonitor
from .base import AECProvider, ProviderTool, enrich_mutation_metadata
from .element_inspection import INSPECTION_SCHEMA, inspect_elements, validate_inspection
from . import revit_context, revit_payloads, revit_perf, revit_reconnect

logger = logging.getLogger(__name__)


# Options the add-in's revit.extract_snapshot reads (issues 289, 290). Values pass through
# unchanged; the add-in validates and clamps them and refuses a malformed params list.
_SNAPSHOT_PAYLOAD_KEYS = (
    "categories", "max_elements", "time_budget_ms", "params", "include", "slice_size", "cursor", "base_epoch", "base_seq",
)


def _snapshot_payload(args: Dict[str, Any]) -> Dict[str, Any]:
    payload: Dict[str, Any] = {"dirty_only": args.get("dirty_only", False)}
    payload.update({k: args[k] for k in _SNAPSHOT_PAYLOAD_KEYS if args.get(k) is not None})
    return payload


def _optional(args: Dict[str, Any], *names: str) -> Dict[str, Any]:
    """Forward only the arguments the caller actually gave, so the add-in applies its own defaults."""
    return {name: args[name] for name in names if args.get(name) is not None}


def _category_names(value: Any) -> Any:
    """Category names as a list. One name becomes a one-item list; anything else passes unchanged
    so the contract check refuses it with a plain message."""
    if isinstance(value, str):
        return [value]
    return value


# Read tools whose add-in result is one unpaginated list. limit, offset and count_only slice that
# list here, after the add-in answered; nothing is sent to Revit differently. value = the list key.
PAGED_READS = {
    "revit_list_elements": "elements",
    "revit_list_views": "views",
    "revit_list_families": "families",
    "revit_get_categories": "categories",
    "revit_get_warnings": "warnings",
    "revit_get_schedule_data": "fields",
}
_PAGE_ARGS = ("limit", "offset", "count_only")


def _page_args(arguments: Dict[str, Any]) -> "PageSpec | None":
    """Validate limit/offset/count_only; None when nothing asks for paging (count_only:false alone)."""
    for key in ("limit", "offset"):
        value = arguments.get(key)
        if value is None or isinstance(value, bool):
            continue
        try:
            finite = math.isfinite(float(value))
        except (TypeError, ValueError):
            continue  # not numeric: PageSpec falls back to its default as before
        except OverflowError:
            finite = False
        if not finite:
            raise ValueError(f"{key} must be a finite number.")
    raw = arguments.get("count_only")
    if raw is None or isinstance(raw, bool):
        count_only = bool(raw)
    elif str(raw).strip().lower() in ("true", "1"):
        count_only = True
    elif str(raw).strip().lower() in ("false", "0"):
        count_only = False
    else:
        raise ValueError("count_only must be true or false.")
    if arguments.get("limit") is None and arguments.get("offset") is None and not count_only:
        return None
    return PageSpec.from_args(arguments.get("limit"), arguments.get("offset"), count_only)
_PAGE_PROPERTIES = {
    "limit": {"type": "integer", "description": "Max items."},
    "offset": {"type": "integer", "description": "Items to skip."},
    "count_only": {"type": "boolean", "description": "Count only."},
}


def page_read_result(result: Any, key: str, page: PageSpec) -> Any:
    """Slice result[key]; errors and unexpected shapes come back unchanged."""
    if not isinstance(result, dict) or not isinstance(result.get(key), list):
        return result
    items = result[key]
    window, more = paginate(items, page)
    out = {k: v for k, v in result.items() if not (page.count_only and k == key)}
    if not page.count_only:
        out[key] = window
    out.update(total=len(items), returned=len(window), offset=page.offset, has_more=more)
    if page.count_only:
        out["count_only"] = True
    return out


# Per-request bridge chosen by the panel hub's instance routing. A ContextVar so concurrent
# requests aimed at different Revit instances cannot see each other's choice.
_BRIDGE_OVERRIDE: contextvars.ContextVar = contextvars.ContextVar("revit_bridge_override", default=None)



_RAW_COMMAND_RE = re.compile(r"revit\.[a-z][a-z0-9_]{1,63}")

# Tools that never run inside a read batch (#277), whatever their flags say: they forward a
# caller-chosen command or code, or the hub answers them itself instead of one add-in command.
BATCH_EXCLUDED = frozenset({
    "revit_raw_command", "revit_execute_python", "revit_inspect_elements",
    "revit_get_context", "revit_get_result", "revit_list_commands", "revit_reconnect",
})

# Add-in commands declared read-only that still write files, open a transaction, change the
# selection or view, or reset the dirty tracker. The add-in refuses them in a batch
# (BridgeBatch.HasSideEffects); the server refuses them before sending. Also every revit.export_*.
BATCH_SIDE_EFFECT_COMMANDS = frozenset({
    "revit.extract_snapshot", "revit.get_snapshot_delta", "revit.select_by_unique_ids",
    "revit.preview_elements", "revit.clear_preview",
})


def _command_has_side_effects(command: str) -> bool:
    return command.startswith("revit.export_") or command in BATCH_SIDE_EFFECT_COMMANDS


# Plan batches (#294): MCP tools whose approved actions may run together in one Revit turn and one
# undo step (revit.execute_plan_batch). Only plain model writes that open one transaction and nothing
# else. Keep the commands equal to PlanBatch._batchable in the add-in (PlanBatch.cs). A plan with any
# other tool runs one action at a time, as before.
PLAN_BATCH_TOOLS = {
    "revit_set_parameter_value": "revit.set_parameter_value",
    "revit_move_element": "revit.move_element",
    "revit_rotate_element": "revit.rotate_element",
}
PLAN_BATCH_COMMANDS = frozenset(PLAN_BATCH_TOOLS.values())
_PLAN_BATCH_ID_RE = re.compile(r"[A-Za-z0-9_-]{1,64}")


class UnavailableBridge:
    def __init__(self, message: str) -> None:
        self.message = message

    def initialize(self) -> None:
        return None

    def _get(self, path: str) -> Dict[str, Any]:
        return {"status": "unhealthy", "error": self.message}

    def send_tool(self, tool_name: str, payload: dict) -> dict:
        raise BridgeError(self.message)


class RevitProvider(AECProvider):
    def __init__(
        self,
        workspace: WorkspaceMonitor,
        mode: BridgeMode = config.mode,
        bridge_url: str | None = config.bridge_url,
        host_version: str | None = config.host_version,
        bridge_factory=None,
        bridge_transport: str | None = config.bridge_transport,
    ) -> None:
        self.workspace = workspace
        self.mode = mode
        self.bridge_url = bridge_url
        self.host_version = host_version
        self.bridge_transport = bridge_transport
        self._bridge_factory = bridge_factory
        # Set by build_registry to ApprovalGate.approval_state, so revit_get_context reports the
        # live mode (with any temporary Auto window), not only the configured one.
        self.approval_state_source = None
        self._bridge = self._build_bridge(bridge_factory)
        self._routed_bridges = RoutedBridgeCache()
        self._init_tool_mapping()
        self._enrich_tool_metadata()

    def _approval_state(self) -> Dict[str, Any] | None:
        source = self.approval_state_source
        if source is None:
            return None
        try:
            return source()
        except Exception:
            return None

    def _enrich_tool_metadata(self) -> None:
        mutating_verbs = {
            "create",
            "place",
            "set",
            "delete",
            "save",
            "close",
            "renumber",
            "duplicate",
            "move",
            "copy",
            "rotate",
            "mirror",
            "pin",
            "unpin",
            "sync",
            "relinquish",
            "convert",
            "edit",
            "apply",
            "change",
            "replace",
            "invoke",
            "populate",
            "tag",
            "ungroup",
        }
        enrich_mutation_metadata(
            self._capabilities,
            mutating_verbs=mutating_verbs,
            # render_3d_view opens a transaction and writes an image file to disk.
            mutating_names=frozenset({
                "revit_render_3d",
                # Reflection getter on an arbitrary object: a property getter can have side
                # effects, so fail closed and gate it.
                "revit_reflect_get",
            }),
            destructive={"revit_execute_python", "revit_raw_command"},
        )
        # Changes only the UI selection, like revit_select_by_unique_ids; the "set" verb must not gate it.
        for tool in self._capabilities:
            if tool.name == "revit_set_selection":
                tool.is_mutating = False

    def get_identity(self) -> str:
        return "revit"

    @property
    def _uses_bridge(self) -> bool:
        """Calls go to a bridge object: the live add-in, or a recorded cassette in replay mode."""
        return self.mode in (BridgeMode.bridge, BridgeMode.replay)

    def _maybe_record(self, bridge):
        """Wrap a live bridge in the opt-in cassette recorder (MCP_REVIT_RECORD). An invalid
        recording name fails closed: every call then reports why, nothing is sent unrecorded."""
        try:
            return cassette.wrap_for_recording(bridge, config.workspace_dir)
        except cassette.CassetteError as exc:
            logger.error("%s", exc)
            return UnavailableBridge(str(exc))

    def _active_bridge(self):
        return _BRIDGE_OVERRIDE.get() or self._bridge

    def live_context(self) -> Dict[str, Any]:
        """revit_get_context, synchronously and for the bridge in force. The approval gate uses it to
        compare a plan's document binding with the live document."""
        return revit_context.get_context(
            self._active_bridge(), live=self.mode == BridgeMode.bridge,
            approval_mode=config.approval_mode, approval=self._approval_state(),
        )

    @contextlib.contextmanager
    def routed_to(self, endpoint: str, token: str | None, switch=None):
        """Send every Revit call made inside this block (same task/thread context) to the
        bridge at ``endpoint`` instead of the one chosen at hub start-up. Used by the panel
        hub's instance routing; the registry decides the endpoint, never the request.

        Cached clients whose registry entry is gone are dropped first. A connection failure
        inside the block triggers a /health probe; a client that fails it
        ``RoutedBridgeCache.max_strikes`` times in a row is dropped. No network call runs
        under the cache lock.

        ``switch`` is the registry entry behind ``endpoint``. When the server uses the opt-in
        pipe transport (``MCP_REVIT_BRIDGE_TRANSPORT=pipe``), a new routed client uses that
        entry's pipe, or warns and keeps HTTP if the entry publishes none. An invalid
        transport setting, or ``pipe`` off Windows, raises BridgeError before any call."""
        from ..bridge.pipe_transport import require_windows, resolve_transport

        transport = resolve_transport(self.bridge_transport)
        if transport == "pipe":
            require_windows()
        key = (endpoint, token)
        live = self._live_route_keys()
        if live is not None:
            self._routed_bridges.evict_missing(live, keep=key)
        base_factory = self._bridge_factory or (lambda u, t=None: BridgeClient(u, token=t))

        def factory(u, t=None):
            made = base_factory(u, t)
            if transport == "pipe":
                self._apply_pipe(made, switch, u)
            return self._maybe_record(made)

        bridge = self._routed_bridges.get(key, factory)
        reset = _BRIDGE_OVERRIDE.set(bridge)
        try:
            yield bridge
        except (CommandFailed, WorkspaceViolation):
            self._routed_bridges.record_success(key)  # Revit answered, or the call never left
            raise
        except (BridgeError, httpx.RequestError, OSError):
            self._routed_bridges.record_failure(key, bridge)
            raise
        else:
            self._routed_bridges.record_success(key)
        finally:
            _BRIDGE_OVERRIDE.reset(reset)

    @staticmethod
    def _live_route_keys():
        """(endpoint, token) of every live Revit registry entry, or None when the registry cannot be read."""
        from ..bridge import discovery

        try:
            return [
                (s.endpoint, s.session_token)
                for s in discovery.discover_switch_list(prune=False)
                if s.provider_id == "revit"
            ]
        except Exception as e:
            logger.debug("Registry read for routed-client eviction failed: %s", type(e).__name__)
            return None

    def call_is_read_only(self, name: str, arguments: Dict[str, Any]) -> bool:
        """Lets the approval gate skip a revit_execute_python call made with mode='read'."""
        return name == "revit_execute_python" and is_read_mode_call(arguments)

    @staticmethod
    def _apply_pipe(bridge, switch, url) -> bool:
        """Point ``bridge`` at the named pipe the registry entry ``switch`` publishes (ADR 0021).

        Returns False, after a warning, when there is no pipe to use and HTTP stays in place.
        Raises BridgeError when the pipe is refused (bad name, not Windows)."""
        pipe_name = getattr(switch, "pipe_name", None) if switch is not None else None
        if pipe_name and hasattr(bridge, "use_pipe"):
            bridge.use_pipe(pipe_name, switch.pid)
            logger.info("Using the named-pipe transport to Revit %s.", switch.host_version)
            return True
        logger.warning(
            "MCP_REVIT_BRIDGE_TRANSPORT=pipe, but the selected Revit bridge publishes no pipe "
            "(older add-in, explicit bridge URL, or AEC_BRIDGE_TRANSPORT=pipe not set for Revit). "
            "Falling back to HTTP on %s.",
            url,
        )
        return False

    @staticmethod
    def _probe_document(bridge) -> str | None:
        """Active document title from the add-in's unqueued /health, or None. Best effort, read-only."""
        try:
            health = bridge._get("/health")
        except Exception:
            return None
        title = health.get("active_document") if isinstance(health, dict) else None
        return title if isinstance(title, str) else None

    def _session_documents(self, sessions) -> Dict[int, str | None]:
        """Active document title per session, read from each session's own /health with its registry
        token. A session that does not answer shows None; nothing here sends a model request."""
        factory = self._bridge_factory or (lambda u, t=None: BridgeClient(u, token=t))
        titles: Dict[int, str | None] = {}
        for switch in sessions:
            probe = None
            try:
                probe = factory(switch.endpoint, switch.session_token)
                titles[switch.pid] = self._probe_document(probe)
            except Exception:
                titles[switch.pid] = None
            finally:
                close = getattr(probe, "close", None)
                if callable(close):
                    try:
                        close()
                    except Exception:
                        pass
        return titles

    def _connect_session(self, switch) -> None:
        """Handshake with one registry session, then make it this server's bridge. The old bridge is
        replaced only after the new one passed the health check; any failure leaves it in place."""
        from ..bridge.pipe_transport import require_windows, resolve_transport

        transport = resolve_transport(self.bridge_transport)
        if transport == "pipe":
            require_windows()
        factory = self._bridge_factory or (lambda u, t=None: BridgeClient(u, token=t))
        bridge = factory(switch.endpoint, switch.session_token)
        try:
            if hasattr(bridge, "bind_registry_session"):
                bridge.bind_registry_session(switch)
            if transport == "pipe":
                self._apply_pipe(bridge, switch, switch.endpoint)
            if hasattr(bridge, "initialize"):
                bridge.initialize()
        except Exception as exc:
            close = getattr(bridge, "close", None)
            if callable(close):
                close()
            if isinstance(exc, BridgeError):
                raise
            raise BridgeError(str(exc)) from exc
        old = self._bridge
        self._bridge = self._maybe_record(bridge)
        close = getattr(old, "close", None)
        if callable(close) and old is not bridge:
            try:
                close()
            except Exception as e:
                logger.debug("Closing the replaced Revit bridge failed: %s", type(e).__name__)

    def reconnect(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """revit_reconnect: list live Revit sessions and re-bind this server to one. Discovery and
        health handshake only: no model request, no plan or approval change. Fails closed."""
        from ..bridge import discovery

        if self.mode != BridgeMode.bridge:
            raise ValueError("revit_reconnect needs a live Revit connection; it is not available in mock or replay mode.")
        if _BRIDGE_OVERRIDE.get() is not None:
            raise ValueError(
                "revit_reconnect cannot run inside a panel-routed call. Choose the Revit instance in the panel instead."
            )
        if self.bridge_url:
            raise ValueError(
                "This server uses an explicit bridge URL, which is not tied to a registry session, so there is "
                "nothing to reconnect. Check that Revit is running with the add-in loaded and the URL is correct."
            )
        wanted = revit_reconnect.read_pid(arguments or {})
        sessions = [
            s for s in discovery.discover_switch_list(prune=False)
            if s.provider_id == "revit" and revit_reconnect.version_matches(s.host_version, self.host_version)
        ]
        chosen = revit_reconnect.pick(sessions, wanted)
        titles = self._session_documents(sessions)
        previous = getattr(self._bridge, "_registry_session", None)
        previous_pid = previous[0] if previous else None
        listing = [revit_reconnect.describe(s, titles.get(s.pid), previous_pid) for s in sessions]
        if chosen is None:
            return {
                "ok": True,
                "tool": "revit_reconnect",
                "reconnected": False,
                "sessions": listing,
                "message": (
                    "More than one Revit session is open, so nothing was changed. Call revit_reconnect again "
                    "with pid set to the session you want."
                ),
            }
        try:
            self._connect_session(chosen)
        except BridgeError as exc:
            raise BridgeError(
                f"Could not connect to Revit {chosen.host_version} (process {chosen.pid}): {exc} "
                "The previous connection was not changed."
            ) from exc
        for entry in listing:
            entry["bound"] = entry["pid"] == chosen.pid
        return {
            "ok": True,
            "tool": "revit_reconnect",
            "reconnected": True,
            "session": next(e for e in listing if e["pid"] == chosen.pid),
            "previous_pid": previous_pid,
            "sessions": listing,
            "message": f"Connected to Revit {chosen.host_version} (process {chosen.pid}). Call revit_get_context next.",
            "warnings": [revit_reconnect.CHECK_MODEL_WARNING, revit_reconnect.PLANS_UNTOUCHED_NOTE],
        }

    def _build_bridge(self, factory=None):
        if self.mode == BridgeMode.replay:
            return cassette.replay_bridge_from_env()
        if self.mode == BridgeMode.bridge:
            from ..bridge.discovery import available_host_versions, select_switch
            from ..bridge.pipe_transport import require_windows, resolve_transport

            try:
                transport = resolve_transport(self.bridge_transport)
                if transport == "pipe":
                    require_windows()
            except BridgeError as e:
                logger.warning(str(e))
                return UnavailableBridge(str(e))

            url = self.bridge_url
            token = None
            switch = None

            if not url:
                switch = select_switch("revit", self.host_version, prune=False)
                if switch:
                    url = switch.endpoint
                    token = switch.session_token
                    logger.info(
                        "Resolved Revit %s switch from registry: %s",
                        switch.host_version,
                        url,
                    )
                elif self.host_version:
                    versions = available_host_versions("revit", prune=False)
                    available = ", ".join(versions) if versions else "none"
                    message = (
                        f"No live Revit {self.host_version} bridge found. "
                        f"Available Revit versions: {available}."
                    )
                    logger.warning(message)
                    return UnavailableBridge(message)
                else:
                    url = "http://127.0.0.1:3000"
                    for port in (3000, 3002):
                        probe_url = f"http://127.0.0.1:{port}"
                        try:
                            resp = httpx.get(f"{probe_url}/health", timeout=0.5)
                            if resp.status_code == 200:
                                url = probe_url
                                break
                        except Exception:
                            continue

                    logger.warning(
                        "No Revit switch found in registry, falling back to legacy port %s. "
                        "Tokenless connections are deprecated.",
                        url,
                    )

            bridge_factory = factory or (lambda u, t=None: BridgeClient(u, token=t))
            bridge = bridge_factory(url, token)
            if switch is not None and hasattr(bridge, "bind_registry_session"):
                bridge.bind_registry_session(switch)
            if transport == "pipe":
                try:
                    self._apply_pipe(bridge, switch, url)
                except BridgeError as e:
                    logger.warning(str(e))
                    return UnavailableBridge(str(e))
            if hasattr(bridge, "initialize"):
                try:
                    bridge.initialize()
                except Exception as e:
                    logger.error(f"Failed to initialize Revit Bridge client: {e}")
            return self._maybe_record(bridge)
        if (os.environ.get(cassette.RECORD_ENV) or "").strip():
            logger.warning("%s is ignored in mock mode; only live bridge traffic is recorded.", cassette.RECORD_ENV)
        return MockBridge()

    def get_capabilities(self) -> List[ProviderTool]:
        # Defined below to keep the class readable.
        return self._capabilities

    async def check_health(self) -> Dict[str, Any]:
        if self.mode == BridgeMode.replay:
            return {"status": "healthy", "mode": "replay"}
        if self.mode == BridgeMode.bridge:
            try:
                # Direct check
                bridge = self._active_bridge()
                if hasattr(bridge, "_get"):
                    return bridge._get("/health")
                return {"status": "healthy", "mode": "bridge"}
            except Exception as e:
                return {"status": "unhealthy", "error": str(e)}
        return {"status": "healthy", "mode": "mock"}

    def _list_commands(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if not self._uses_bridge:
            raise ValueError("revit_list_commands asks the live Revit add-in; it is not available in mock mode.")
        listed = self._active_bridge().list_commands()
        needle = str(arguments.get("contains") or "").lower()
        want = arguments.get("mutating")
        commands = [
            {"command": c.get("name"), "mutating": bool(c.get("is_mutating"))}
            for c in listed
            if (not needle or needle in str(c.get("name", "")).lower())
            and (want is None or bool(c.get("is_mutating")) == bool(want))
        ]
        commands.sort(key=lambda c: c["command"] or "")
        return {"count": len(commands), "commands": commands}

    async def execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        result = await self._execute_tool(name, arguments)
        if name == "revit_execute_python" and isinstance(result, dict) and isinstance(arguments, dict):
            # Advisory only: the script was already sent unchanged. See script_lint.py.
            warnings = lint_script(arguments.get("script"))
            if warnings:
                result = {**result, "lint_warnings": warnings}
        return result

    async def _execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if name in PAGED_READS and any(k in arguments for k in _PAGE_ARGS):
            page = _page_args(arguments)
            rest = {k: v for k, v in arguments.items() if k not in _PAGE_ARGS}
            result = await self.execute_tool(name, rest)
            return result if page is None else page_read_result(result, PAGED_READS[name], page)

        if name == "revit_inspect_elements":
            validate_inspection(arguments)
            if not self._uses_bridge:
                raise ValueError("revit_inspect_elements requires a live Revit connection; it is not available in mock mode.")
            return await inspect_elements(self.execute_tool, arguments, execute_batch=self.execute_read_batch)

        if name == "revit_get_context":
            return await asyncio.to_thread(self.live_context)
        if name == "revit_perf_report":
            return await asyncio.to_thread(
                revit_perf.perf_report, self._active_bridge(), arguments, live=self.mode == BridgeMode.bridge
            )
        if name == "revit_reconnect":
            return await asyncio.to_thread(self.reconnect, arguments)
        if name == "revit_get_result":
            if not self._uses_bridge:
                raise ValueError("revit_get_result needs a live Revit connection; it is not available in mock mode.")
            return await asyncio.to_thread(revit_context.get_result, self._active_bridge(), arguments)

        # An export without its output file is refused here too (other paths than MCP call this).
        need = missing_export_path(name, arguments, None)
        if need is not None:
            raise need

        # Check path parameters for workspace compliance
        self._assert_paths_in_workspace(arguments)

        if name == "revit_list_commands":
            return self._list_commands(arguments)

        bridge_tool, payload = self._bridge_call_for(name, arguments)

        if self._uses_bridge:
            self._check_with_legacy_handler(bridge_tool, payload)

            # Send to bridge client. send_tool blocks (HTTP plus polling for up to the soft
            # wait), so run it off the event loop; the loop keeps serving other calls (B-16).
            bridge = self._active_bridge()
            with cassette.tool_call(name, arguments):
                return await asyncio.to_thread(bridge.send_tool, bridge_tool, payload)
        else:
            # Mock mode
            legacy_dot_name = bridge_tool
            handler = TOOL_HANDLERS.get(legacy_dot_name)
            if handler:
                # The legacy handlers' models require a request_id, which the MCP
                # tool schemas do not expose. Supply one for the handler only, so a
                # plain tool call (for example from a registry introspecting the
                # server in mock mode) does not fail validation.
                return handler({"request_id": "mcp-mock", **payload}, self.workspace)

            # Fallback to general mock response
            bridge = self._active_bridge()
            return await asyncio.to_thread(bridge.send_tool, bridge_tool, payload)

    def _bridge_call_for(self, name: str, arguments: Dict[str, Any]) -> tuple[str, Dict[str, Any]]:
        """The add-in command and payload for one tool call (no I/O)."""
        if "." in name:
            # Legacy dot notation (e.g. "revit.health")
            return name, arguments
        # MCP underscore notation (e.g. "revit_health")
        if name not in self._tool_mapping:
            raise ValueError(f"Unknown Revit tool '{name}'")
        bridge_tool, payload_builder = self._tool_mapping[name]
        if name == "revit_raw_command":
            bridge_tool = str(arguments.get("command") or "")
            if not _RAW_COMMAND_RE.fullmatch(bridge_tool):
                raise ValueError("revit_raw_command needs a command like 'revit.create_wall'.")
            if not self._uses_bridge:
                raise ValueError("revit_raw_command talks to a live Revit add-in; it is not available in mock mode.")
        payload = payload_builder(arguments)
        if "request_id" in arguments and "request_id" not in payload:
            payload["request_id"] = arguments["request_id"]
        return bridge_tool, payload

    def _check_with_legacy_handler(self, bridge_tool: str, payload: Dict[str, Any]) -> None:
        """Under bridge mode, run the legacy handler for validation/prep only. Its return value is
        discarded; the bridge call is the real result."""
        handler = TOOL_HANDLERS.get(bridge_tool)
        if not handler:
            return
        try:
            handler({"request_id": "mcp-bridge", **payload}, self.workspace)
        except WorkspaceViolation:
            # A workspace-sandbox escape must always block the call — swallowing
            # this as a warning would let a path-outside-workspace request reach
            # the live bridge anyway, silently defeating the sandbox for every
            # tool that happens to have a legacy handler.
            raise
        except Exception as e:
            # Other legacy-schema validation failures are advisory only: these
            # Pydantic input models predate the current provider architecture
            # and can drift out of sync with what the bridge actually accepts.
            logger.warning(f"Revit legacy handler validation warning: {e}")

    def batch_refusal(self, name: Any, arguments: Any) -> str | None:
        """Why ``name`` may not be a member of a read batch, or None when it may (#277).

        Only a read-only tool (tool_metadata.is_read_only_tool) that forwards one fixed add-in
        command qualifies, so a batch can never carry a write past the approval gate. Fails closed."""
        from ..tool_metadata import is_read_only_tool  # lazy: tool_metadata imports the providers package

        if not isinstance(name, str) or "." in name:
            return f"{name!r} is not a Revit tool name"
        if name in BATCH_EXCLUDED or name not in self._tool_mapping:
            return f"{name} cannot run inside a read batch"
        if _command_has_side_effects(self._tool_mapping[name][0]):
            return f"{name} writes files or changes the selection or view, so it cannot run inside a read batch"
        tool = next((t for t in self._capabilities if t.name == name), None)
        if not is_read_only_tool(name, tool):
            return f"{name} is not a read-only tool; model changes go through a plan and approval"
        if not isinstance(arguments, dict):
            return f"{name} arguments must be an object"
        if name in PAGED_READS and any(k in arguments for k in _PAGE_ARGS):
            return f"{name} paging arguments are not supported inside a read batch"
        return None

    async def execute_read_batch(self, calls: List[Any]) -> List[Any]:
        """Run read-only tool calls in order. Returns one entry per call: the result dict, or the
        exception that call raised.

        Every member is checked before anything is sent; one write or unknown tool refuses the
        whole batch with ValueError. With a live add-in that lists revit.batch, members go up to 25
        at a time, each group in one Revit turn (#277). Otherwise they run one by one through
        execute_tool, exactly as separate calls would."""
        calls = list(calls)
        for index, call in enumerate(calls):
            if not (isinstance(call, (tuple, list)) and len(call) == 2):
                raise ValueError(f"Read batch entry {index} must be (tool name, arguments).")
            reason = self.batch_refusal(call[0], call[1])
            if reason:
                raise ValueError(f"Read batch refused (entry {index}): {reason}.")

        results: List[Any] = [None] * len(calls)
        bridge = self._active_bridge()
        supports = getattr(bridge, "supports_batch", None)
        batched = (
            self.mode == BridgeMode.bridge
            and callable(getattr(bridge, "call_batch", None))
            and callable(supports)
            and supports() is True
        )
        if not batched:
            for index, (name, arguments) in enumerate(calls):
                try:
                    results[index] = await self.execute_tool(name, arguments)
                except Exception as exc:  # reported per call, like separate tool calls
                    results[index] = exc
            return results

        pending: List[tuple[int, Dict[str, Any]]] = []
        for index, (name, arguments) in enumerate(calls):
            try:
                self._assert_paths_in_workspace(arguments)
                bridge_tool, payload = self._bridge_call_for(name, arguments)
                self._check_with_legacy_handler(bridge_tool, payload)
            except Exception as exc:  # this member is not sent
                results[index] = exc
                continue
            pending.append((index, {"tool": bridge_tool, "payload": payload}))

        for start in range(0, len(pending), MAX_BATCH_COMMANDS):
            chunk = pending[start:start + MAX_BATCH_COMMANDS]
            try:
                answers = await asyncio.to_thread(bridge.call_batch, [command for _, command in chunk])
            except Exception as exc:
                answers = [exc] * len(chunk)
            if not isinstance(answers, list) or len(answers) != len(chunk):
                answers = [BridgeError("The add-in returned a batch result that does not match the request.")] * len(chunk)
            for (index, _), answer in zip(chunk, answers):
                results[index] = answer
        return results

    def plan_batch_members(self, plan_id: Any, actions: List[Any]) -> List[Dict[str, Any]] | None:
        """The add-in members for running these approved plan actions as one batch (#294), or None
        when the plan must run one action at a time (today's path).

        None unless: a live add-in lists revit.execute_plan_batch, there are 1 to 50 actions, every
        tool is in PLAN_BATCH_TOOLS, and every payload builds and fits the command contract. No I/O
        and nothing is claimed here, so a None answer changes nothing."""
        return self._batch_members(plan_id, actions, "supports_plan_batch", "call_plan_batch")

    def plan_preview_members(self, actions: List[Any]) -> List[Dict[str, Any]] | None:
        """The add-in members for a rolled-back preview of these draft actions (#293), or None when no
        preview can be taken. Same rules as plan_batch_members, but the add-in must list
        revit.preview_plan_batch. Each action needs an ``action_id`` (any id of letters, digits, _ and -)."""
        return self._batch_members("preview", actions, "supports_plan_preview", "call_plan_preview")

    def _batch_members(self, plan_id: Any, actions: List[Any], supports_name: str,
                       call_name: str) -> List[Dict[str, Any]] | None:
        if self.mode != BridgeMode.bridge:
            return None
        if not isinstance(plan_id, str) or not _PLAN_BATCH_ID_RE.fullmatch(plan_id):
            return None
        bridge = self._active_bridge()
        supports = getattr(bridge, supports_name, None)
        if not (callable(supports) and callable(getattr(bridge, call_name, None))):
            return None
        try:
            if supports() is not True:
                return None
        except Exception:  # noqa: BLE001 - an unknown answer means no batch
            return None
        if not actions or len(actions) > MAX_PLAN_BATCH_ACTIONS:
            return None
        members: List[Dict[str, Any]] = []
        for action in actions:
            if not isinstance(action, dict):
                return None
            tool = action.get("tool")
            action_id = action.get("action_id")
            arguments = action.get("arguments")
            if tool not in PLAN_BATCH_TOOLS or not isinstance(arguments, dict):
                return None
            if not isinstance(action_id, str) or not _PLAN_BATCH_ID_RE.fullmatch(action_id):
                return None
            try:
                args = {**arguments, "plan_id": plan_id}
                self._assert_paths_in_workspace(args)
                bridge_tool, payload = self._bridge_call_for(tool, args)
                if bridge_tool != PLAN_BATCH_TOOLS[tool]:
                    return None
                validate_command(bridge_tool, payload)
                self._check_with_legacy_handler(bridge_tool, payload)
            except Exception:  # noqa: BLE001 - the one-by-one path reports this action's own error
                return None
            members.append({"action_id": action_id, "tool": bridge_tool, "payload": payload})
        return members

    async def preview_plan_batch(self, title: str, members: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Send prepared members (plan_preview_members) as one revit.preview_plan_batch request. The add-in
        rolls the group back whatever happens. Nothing is claimed and no plan state changes."""
        bridge = self._active_bridge()
        return await asyncio.to_thread(bridge.call_plan_preview, title, members)

    async def execute_plan_batch(self, plan_id: str, title: str, members: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Send prepared members (plan_batch_members) as one revit.execute_plan_batch request. The
        caller must have claimed every action first. Blocks off the event loop, like execute_tool."""
        bridge = self._active_bridge()
        return await asyncio.to_thread(bridge.call_plan_batch, plan_id, title, members)

    def _assert_paths_in_workspace(self, arguments: Dict[str, Any]) -> None:
        path_keys = ["path", "csv_path", "output_path", "output_directory", "file_path", "template_path"]
        for key in path_keys:
            value = arguments.get(key)
            if value is not None and not isinstance(value, str):
                # Every schema types these as strings. A list or object would skip the check
                # below and reach Revit unchecked, so refuse it (fail closed).
                raise WorkspaceViolation(f"'{key}' must be a text path inside the workspace folder.")
            if isinstance(value, str):
                try:
                    self.workspace.assert_in_workspace(Path(arguments[key]))
                except WorkspaceViolation as exc:
                    if "outside the allowed workspace" not in str(exc):
                        raise
                    folders = ", ".join(str(d) for d in self.workspace.allowed_directories)
                    raise WorkspaceViolation(
                        f"{exc}. Dev mode does not change this. Use a path inside the workspace folder: {folders}"
                    ) from exc

    def _sheets_from_csv_payload(self, args: Dict[str, Any]) -> Dict[str, Any]:
        """The add-in reads a sheets list, not a file: read the CSV here, after the workspace check."""
        csv_path = args.get("csv_path")
        if not isinstance(csv_path, str) or not csv_path:
            raise ValueError("revit_batch_create_sheets_from_csv needs csv_path, a CSV file inside the workspace.")
        tool = "revit_batch_create_sheets_from_csv"
        if file_binding.bound_file(tool).digest_key in args:
            # Planned call: parse exactly the bytes checked against the approved digest.
            data = file_binding.read_verified(tool, args, self.workspace)
            return revit_payloads.sheets_from_csv_bytes(data, args.get("titleblock_name"))
        resolved = self.workspace.assert_in_workspace(Path(csv_path))
        return revit_payloads.sheets_from_csv(resolved, args.get("titleblock_name"))

    def _init_tool_mapping(self):
        self._tool_mapping = {
            "revit_health": ("revit.health", lambda args: {}),
            "revit_get_context": ("revit.get_context", lambda args: {}),
            "revit_list_levels": ("revit.list_levels", lambda args: {}),
            "revit_list_views": ("revit.list_views", lambda args: {}),
            "revit_get_document_info": ("revit.get_document_info", lambda args: {}),
            "revit_list_elements": (
                "revit.list_elements_by_category",
                lambda args: {"category": args.get("category", "Walls")},
            ),
            "revit_create_wall": (
                "revit.create_wall",
                lambda args: {
                    "start_point": {
                        "x": args.get("start_x", 0),
                        "y": args.get("start_y", 0),
                        "z": args.get("start_z", 0),
                    },
                    "end_point": {"x": args.get("end_x", 0), "y": args.get("end_y", 0), "z": args.get("end_z", 0)},
                    "height": args.get("height", 10),
                    "level": args.get("level", "L1"),
                    **_optional(args, "wall_type", "reverse"),
                },
            ),
            "revit_create_floor": (
                "revit.create_floor",
                lambda args: {
                    "boundary_points": [
                        {"x": p.get("x", 0), "y": p.get("y", 0), "z": p.get("z", 0)} for p in args.get("points", [])
                    ],
                    "level": args.get("level", "L1"),
                    **_optional(args, "floor_type"),
                },
            ),
            "revit_create_roof": (
                "revit.create_roof",
                lambda args: {
                    "boundary_points": [
                        {"x": p.get("x", 0), "y": p.get("y", 0), "z": p.get("z", 0)} for p in args.get("points", [])
                    ],
                    "level": args.get("level", "Level 2"),
                    **_optional(args, "roof_type", "slope"),
                },
            ),
            "revit_create_level": (
                "revit.create_level",
                lambda args: {
                    "name": args.get("name", "New Level"),
                    "elevation": args.get("elevation", 10),
                    **_optional(args, "create_plan_view"),
                },
            ),
            "revit_save_document": ("revit.save_document", lambda args: {"path": args.get("path", "")}),
            "revit_create_grid": (
                "revit.create_grid",
                lambda args: {
                    "start_point": {"x": args.get("start_x"), "y": args.get("start_y"), "z": args.get("start_z", 0)},
                    "end_point": {"x": args.get("end_x"), "y": args.get("end_y"), "z": args.get("end_z", 0)},
                    "name": args.get("name"),
                },
            ),
            "revit_create_room": (
                "revit.create_room",
                lambda args: {
                    "level": args.get("level"),
                    "location_point": {"x": args.get("x"), "y": args.get("y"), "z": 0},
                    "name": args.get("name"),
                    "number": args.get("number"),
                },
            ),
            "revit_delete_element": ("revit.delete_element", lambda args: {"element_id": args.get("element_id")}),
            "revit_place_family_instance": (
                "revit.place_family_instance",
                lambda args: {
                    "family_name": args.get("family_name"),
                    "type_name": args.get("type_name"),
                    "level": args.get("level"),
                    "location": {"x": args.get("x"), "y": args.get("y"), "z": args.get("z", 0)},
                },
            ),
            "revit_place_door": ("revit.place_door", revit_payloads.hosted_opening("revit_place_door")),
            "revit_place_window": ("revit.place_window", revit_payloads.hosted_opening("revit_place_window")),
            "revit_list_families": ("revit.list_families", lambda args: {}),
            "revit_create_floor_plan_view": ("revit.create_floor_plan_view", revit_payloads.floor_plan_view),
            "revit_create_3d_view": ("revit.create_3d_view", lambda args: {"view_name": args.get("view_name")}),
            "revit_create_section_view": (
                "revit.create_section_view",
                lambda args: {
                    "view_name": args.get("view_name"),
                    "start_point": {"x": args.get("start_x"), "y": args.get("start_y"), "z": args.get("start_z", 0)},
                    "end_point": {"x": args.get("end_x"), "y": args.get("end_y"), "z": args.get("end_z", 0)},
                    "height": args.get("height", 10),
                },
            ),
            "revit_get_element_parameters": (
                "revit.get_element_parameters",
                lambda args: {"element_id": args.get("element_id")},
            ),
            "revit_set_parameter_value": (
                "revit.set_parameter_value",
                lambda args: {
                    "element_id": args.get("element_id"),
                    "parameter_name": args.get("parameter_name"),
                    "value": args.get("value"),
                },
            ),
            "revit_get_parameter_value": (
                "revit.get_parameter_value",
                lambda args: {"element_id": args.get("element_id"), "parameter_name": args.get("parameter_name")},
            ),
            "revit_list_shared_parameters": ("revit.list_shared_parameters", lambda args: {}),
            "revit_create_shared_parameter": (
                "revit.create_shared_parameter",
                lambda args: {
                    "name": args.get("name"),
                    "parameter_type": args.get("type") or "Text",
                    "group_name": args.get("group") or "Data",
                    "categories": _category_names(args.get("categories")),
                    **_optional(args, "is_instance", "visible", "definition_group"),
                },
            ),
            "revit_list_project_parameters": ("revit.list_project_parameters", lambda args: {}),
            "revit_create_project_parameter": (
                "revit.create_project_parameter",
                lambda args: {
                    "name": args.get("name"),
                    "parameter_type": args.get("type") or "Text",
                    "group": args.get("group") or "Data",
                    "is_instance": args.get("is_instance", True),
                    "categories": _category_names(args.get("categories")),
                    **_optional(args, "visible"),
                },
            ),
            "revit_batch_set_parameters": ("revit.batch_set_parameters", revit_payloads.batch_set_parameters),
            "revit_get_type_parameters": (
                "revit.get_type_parameters",
                lambda args: {"element_id": args.get("element_id")},
            ),
            "revit_set_type_parameter": ("revit.set_type_parameter", revit_payloads.set_type_parameter),
            "revit_list_sheets": ("revit.list_sheets", lambda args: {}),
            "revit_create_sheet": ("revit.create_sheet", revit_payloads.create_sheet),
            "revit_delete_sheet": ("revit.delete_sheet", lambda args: {"sheet_id": args.get("sheet_id")}),
            "revit_place_viewport_on_sheet": (
                "revit.place_viewport_on_sheet",
                lambda args: {
                    "sheet_id": args.get("sheet_id"),
                    "view_id": args.get("view_id"),
                    "location": {"x": args.get("x"), "y": args.get("y"), "z": 0},
                },
            ),
            "revit_batch_create_sheets_from_csv": ("revit.batch_create_sheets_from_csv", self._sheets_from_csv_payload),
            "revit_populate_titleblock": (
                "revit.populate_titleblock",
                lambda args: {"sheet_id": args.get("sheet_id"), "parameters": args.get("parameters")},
            ),
            "revit_list_titleblocks": ("revit.list_titleblocks", lambda args: {}),
            "revit_get_sheet_info": ("revit.get_sheet_info", lambda args: {"sheet_id": args.get("sheet_id")}),
            "revit_duplicate_sheet": ("revit.duplicate_sheet", revit_payloads.duplicate_sheet),
            "revit_renumber_sheets": ("revit.renumber_sheets", revit_payloads.renumber_sheets),
            "revit_get_selection": ("revit.get_selection", lambda args: {}),
            "revit_set_selection": ("revit.set_selection", lambda args: {"element_ids": args.get("element_ids")}),
            "revit_select_by_unique_ids": (
                "revit.select_by_unique_ids",
                lambda args: {"element_uids": args.get("element_uids")},
            ),
            "revit_preview_elements": (
                "revit.preview_elements",
                lambda args: {
                    "element_uids": args.get("element_uids") or [],
                    "element_ids": args.get("element_ids") or [],
                    "isolate": args.get("isolate", True),
                },
            ),
            "revit_clear_preview": ("revit.clear_preview", lambda args: {}),
            "revit_create_text_note": ("revit.create_text_note", revit_payloads.text_note),
            "revit_create_tag": ("revit.create_tag", revit_payloads.tag),
            "revit_create_column": (
                "revit.create_column",
                lambda args: {
                    "family_name": args.get("family_name"),
                    "type_name": args.get("type_name"),
                    "level": args.get("level"),
                    "location": {"x": args.get("x"), "y": args.get("y"), "z": 0},
                },
            ),
            "revit_create_beam": (
                "revit.create_beam",
                lambda args: {
                    "family_name": args.get("family_name"),
                    "type_name": args.get("type_name"),
                    "level": args.get("level"),
                    "start_point": {"x": args.get("start_x"), "y": args.get("start_y"), "z": 0},
                    "end_point": {"x": args.get("end_x"), "y": args.get("end_y"), "z": 0},
                },
            ),
            "revit_create_foundation": (
                "revit.create_foundation",
                lambda args: {
                    "family_name": args.get("family_name"),
                    "type_name": args.get("type_name"),
                    "level": args.get("level"),
                    "location": {"x": args.get("x"), "y": args.get("y"), "z": args.get("z", 0)},
                },
            ),
            "revit_create_duct": (
                "revit.create_duct",
                lambda args: {
                    "level": args.get("level"),
                    "start_point": {"x": args.get("start_x"), "y": args.get("start_y"), "z": args.get("z", 10)},
                    "end_point": {"x": args.get("end_x"), "y": args.get("end_y"), "z": args.get("z", 10)},
                    "system_type": args.get("system_type"),
                    "duct_type": args.get("duct_type"),
                },
            ),
            "revit_create_pipe": (
                "revit.create_pipe",
                lambda args: {
                    "level": args.get("level"),
                    "start_point": {"x": args.get("start_x"), "y": args.get("start_y"), "z": args.get("z", 0)},
                    "end_point": {"x": args.get("end_x"), "y": args.get("end_y"), "z": args.get("z", 0)},
                    "system_type": args.get("system_type"),
                    "pipe_type": args.get("pipe_type"),
                },
            ),
            "revit_get_categories": ("revit.get_categories", lambda args: {}),
            "revit_get_element_type": (
                "revit.get_element_type",
                lambda args: {"category_name": args.get("category_name"), "family_name": args.get("family_name")},
            ),
            "revit_close_document": (
                "revit.close_document",
                lambda args: {"save_changes": args.get("save_changes", False)},
            ),
            "revit_create_new_document": (
                "revit.create_new_document",
                lambda args: {"template_path": args.get("template_path")},
            ),
            "revit_export_dwg": (
                "revit.export_dwg_by_view",
                lambda args: revit_payloads.export_dwg(args, resolve=self.workspace.assert_in_workspace),
            ),
            "revit_export_ifc": (
                "revit.export_ifc_with_settings",
                lambda args: {"output_path": args.get("output_path")},
            ),
            "revit_export_navisworks": (
                "revit.export_navisworks",
                lambda args: {"output_path": args.get("output_path")},
            ),
            "revit_export_image": (
                "revit.export_image",
                lambda args: {
                    "view_id": args.get("view_id"),
                    "output_path": args.get("output_path"),
                    "width": args.get("width"),
                    "height": args.get("height"),
                },
            ),
            "revit_render_3d": (
                "revit.render_3d_view",
                lambda args: {
                    "view_id": args.get("view_id"),
                    "output_path": args.get("output_path"),
                    "quality": args.get("quality", "Medium"),
                },
            ),
            "revit_move_element": (
                "revit.move_element",
                lambda args: {
                    "element_id": args.get("element_id"),
                    "vector": {"x": args.get("x"), "y": args.get("y"), "z": args.get("z", 0)},
                },
            ),
            "revit_copy_element": (
                "revit.copy_element",
                lambda args: {
                    "element_id": args.get("element_id"),
                    "vector": {"x": args.get("x"), "y": args.get("y"), "z": args.get("z", 0)},
                },
            ),
            "revit_rotate_element": (
                "revit.rotate_element",
                lambda args: {
                    "element_id": args.get("element_id"),
                    "axis_point": {"x": args.get("center_x"), "y": args.get("center_y"), "z": args.get("center_z", 0)},
                    "angle_radians": args.get("angle_radians"),
                },
            ),
            "revit_mirror_element": (
                "revit.mirror_element",
                lambda args: {
                    "element_id": args.get("element_id"),
                    "plane_origin": {
                        "x": args.get("plane_origin_x"),
                        "y": args.get("plane_origin_y"),
                        "z": args.get("plane_origin_z", 0),
                    },
                    "plane_normal": {
                        "x": args.get("plane_normal_x"),
                        "y": args.get("plane_normal_y"),
                        "z": args.get("plane_normal_z", 0),
                    },
                },
            ),
            "revit_pin_element": ("revit.pin_element", lambda args: {"element_id": args.get("element_id")}),
            "revit_unpin_element": ("revit.unpin_element", lambda args: {"element_id": args.get("element_id")}),
            "revit_sync_to_central": (
                "revit.sync_to_central",
                lambda args: {
                    "comment": args.get("comment", "Sync via MCP"),
                    "relinquish": args.get("relinquish", True),
                },
            ),
            "revit_relinquish_all": ("revit.relinquish_all", lambda args: {}),
            "revit_get_worksets": ("revit.get_worksets", lambda args: {}),
            "revit_create_schedule": (
                "revit.create_schedule",
                lambda args: {"category_name": args.get("category_name"), "name": args.get("name")},
            ),
            "revit_get_schedule_data": (
                "revit.get_schedule_data",
                lambda args: {"schedule_id": args.get("schedule_id")},
            ),
            "revit_get_element_bounding_box": (
                "revit.get_element_bounding_box",
                lambda args: {"element_id": args.get("element_id")},
            ),
            "revit_get_phases": ("revit.get_phases", lambda args: {}),
            "revit_get_phase_filters": ("revit.get_phase_filters", lambda args: {}),
            "revit_get_design_options": ("revit.get_design_options", lambda args: {}),
            "revit_create_group": (
                "revit.create_group",
                lambda args: {"element_ids": args.get("element_ids"), "name": args.get("name")},
            ),
            "revit_ungroup": ("revit.ungroup", lambda args: {"group_id": args.get("group_id")}),
            "revit_get_group_members": ("revit.get_group_members", lambda args: {"group_id": args.get("group_id")}),
            "revit_get_rvt_links": ("revit.get_rvt_links", lambda args: {}),
            "revit_get_link_instances": ("revit.get_link_instances", lambda args: {}),
            "revit_create_conduit": (
                "revit.create_conduit",
                lambda args: {
                    "level": args.get("level"),
                    "start_point": {"x": args.get("start_x"), "y": args.get("start_y"), "z": args.get("start_z", 10)},
                    "end_point": {"x": args.get("end_x"), "y": args.get("end_y"), "z": args.get("end_z", 10)},
                    "diameter": args.get("diameter", 0.0625),
                    "conduit_type": args.get("conduit_type"),
                },
            ),
            "revit_check_clashes": (
                "revit.check_clashes",
                lambda args: {
                    "category1": args.get("category1"),
                    "category2": args.get("category2"),
                    "tolerance": args.get("tolerance", 0.01),
                    "max_pairs": args.get("max_pairs", 200000),
                    "time_budget_s": args.get("time_budget_s", 20),
                },
            ),
            "revit_create_material": (
                "revit.create_material",
                lambda args: {
                    "name": args.get("name"),
                    "color": args.get("color"),
                    "transparency": args.get("transparency", 0),
                    "shininess": args.get("shininess", 50),
                    "smoothness": args.get("smoothness", 50),
                },
            ),
            "revit_set_element_material": ("revit.set_element_material", revit_payloads.element_material),
            "revit_convert_to_group": (
                "revit.convert_to_group",
                lambda args: {"element_ids": args.get("element_ids"), "name": args.get("name")},
            ),
            "revit_edit_family": ("revit.edit_family", revit_payloads.edit_family),
            "revit_create_dimension": (
                "revit.create_dimension",
                lambda args: {
                    "start_point": args.get("start_point"),
                    "end_point": args.get("end_point"),
                    "element1_id": args.get("element1_id"),
                    "element2_id": args.get("element2_id"),
                },
            ),
            "revit_get_revision_sequences": ("revit.get_revision_sequences", lambda args: {}),
            "revit_tag_all_in_view": ("revit.tag_all_in_view", lambda args: {"category": args.get("category")}),
            "revit_get_view_templates": ("revit.get_view_templates", lambda args: {}),
            "revit_apply_view_template": (
                "revit.apply_view_template",
                lambda args: {"view_id": args.get("view_id"), "template_id": args.get("template_id")},
            ),
            "revit_calculate_material_quantities": (
                "revit.calculate_material_quantities",
                lambda args: {"category": args.get("category")},
            ),
            "revit_get_warnings": ("revit.get_warnings", lambda args: {}),
            "revit_invoke_method": (
                "revit.invoke_method",
                lambda args: {
                    "class_name": args.get("class_name"),
                    "method_name": args.get("method_name"),
                    "arguments": args.get("arguments"),
                    "target_id": args.get("target_id"),
                    "use_transaction": args.get("use_transaction", True),
                },
            ),
            "revit_reflect_get": (
                "revit.reflect_get",
                lambda args: {"target_id": args.get("target_id"), "property_name": args.get("property_name")},
            ),
            "revit_reflect_set": (
                "revit.reflect_set",
                lambda args: {
                    "target_id": args.get("target_id"),
                    "property_name": args.get("property_name"),
                    "value": args.get("value"),
                },
            ),
            "revit_execute_python": ("revit.execute_python", execute_python_payload),
            # Direct mode: the real command name and payload come from the call itself (checked in execute_tool).
            "revit_raw_command": ("", lambda args: dict(args.get("payload") or {})),
            "revit_change_element_type": (
                "revit.change_element_type",
                lambda args: {
                    "source_type_id": args.get("source_type_id"),
                    "target_type_id": args.get("target_type_id"),
                    "category": args.get("category"),
                },
            ),
            "revit_get_elements_by_type": (
                "revit.get_elements_by_type",
                lambda args: {
                    "type_id": args.get("type_id"),
                    "category": args.get("category"),
                    "level": args.get("level"),
                    "fields": args.get("fields"),
                    "offset": args.get("offset", 0),
                    "limit": args.get("limit", 200),
                },
            ),
            "revit_batch_set_parameters_by_filter": (
                "revit.batch_set_parameters_by_filter",
                lambda args: {
                    "filter": args.get("filter"),
                    "parameter_name": args.get("parameter_name"),
                    "value": args.get("value"),
                },
            ),
            "revit_replace_family_type": (
                "revit.replace_family_type",
                lambda args: {
                    "old_family": args.get("old_family"),
                    "old_type": args.get("old_type"),
                    "new_family": args.get("new_family"),
                    "new_type": args.get("new_type"),
                },
            ),
            "revit_get_element_geometry": (
                "revit.get_element_geometry",
                lambda args: {"element_id": args.get("element_id")},
            ),
            "revit_extract_snapshot": (
                "revit.extract_snapshot",
                _snapshot_payload,
            ),
            "revit_get_snapshot_delta": ("revit.get_snapshot_delta", lambda args: {}),
        }

    # Define _capabilities schema list
    _capabilities = [
        ProviderTool(
            name="revit_extract_snapshot",
            description="Extract a semantic BIM snapshot of the active document. Streams to a JSON file in the workspace directory.",
            inputSchema={
                "type": "object",
                "properties": {
                    "dirty_only": {
                        "type": "boolean",
                        "description": "Extract only added or modified elements tracked in this session",
                        "default": False,
                    }
                },
                "required": [],
            },
        ),
        ProviderTool(
            name="revit_get_snapshot_delta",
            description="Get lists of unique IDs for elements added, modified, or deleted during the active session.",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        ProviderTool(
            name="revit_health",
            description="Check if Revit is running and get status information",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        ProviderTool(
            name="revit_create_wall",
            description="Create a wall in Revit between two points",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_x": {"type": "number", "description": "Start point X coordinate in feet"},
                    "start_y": {"type": "number", "description": "Start point Y coordinate in feet"},
                    "start_z": {"type": "number", "description": "Start point Z coordinate in feet", "default": 0},
                    "end_x": {"type": "number", "description": "End point X coordinate in feet"},
                    "end_y": {"type": "number", "description": "End point Y coordinate in feet"},
                    "end_z": {"type": "number", "description": "End point Z coordinate in feet", "default": 0},
                    "height": {"type": "number", "description": "Wall height in feet", "default": 10},
                    "level": {"type": "string", "description": "Level name (e.g., 'L1', 'L2')", "default": "L1"},
                    "wall_type": {
                        "type": "string",
                        "description": "Wall type name. Omit to use the project's default basic wall type; an unknown name fails.",
                    },
                    "reverse": {
                        "type": "boolean",
                        "description": "Flip the wall so its exterior face is on the other side of the drawn line. Default false.",
                        "default": False,
                    },
                },
                "required": ["start_x", "start_y", "end_x", "end_y"],
            },
        ),
        ProviderTool(
            name="revit_create_floor",
            description="Create a floor in Revit with a rectangular or custom boundary",
            inputSchema={
                "type": "object",
                "properties": {
                    "points": {
                        "type": "array",
                        "description": "Array of boundary points [{x, y, z}]. Minimum 3 points for a closed boundary.",
                        "items": {
                            "type": "object",
                            "properties": {
                                "x": {"type": "number"},
                                "y": {"type": "number"},
                                "z": {"type": "number", "default": 0},
                            },
                            "required": ["x", "y"],
                        },
                    },
                    "level": {"type": "string", "description": "Level name", "default": "L1"},
                    "floor_type": {
                        "type": "string",
                        "description": "Floor type name. Omit to use the first non-foundation floor type; an unknown name fails.",
                    },
                },
                "required": ["points"],
            },
        ),
        ProviderTool(
            name="revit_create_roof",
            description="Create a roof in Revit",
            inputSchema={
                "type": "object",
                "properties": {
                    "points": {
                        "type": "array",
                        "description": "Array of boundary points for the roof",
                        "items": {
                            "type": "object",
                            "properties": {"x": {"type": "number"}, "y": {"type": "number"}, "z": {"type": "number"}},
                        },
                    },
                    "level": {"type": "string", "description": "Level name"},
                    "roof_type": {
                        "type": "string",
                        "description": "Roof type name. Omit to use the project's default roof type; an unknown name fails.",
                    },
                    "slope": {
                        "type": "number",
                        "description": "Roof slope as rise over run (0.5 = 1:2) applied to every boundary edge. Omit or 0 for a flat roof.",
                    },
                },
                "required": ["points", "level"],
            },
        ),
        ProviderTool(
            name="revit_list_levels",
            description="List all levels in the Revit project",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        ProviderTool(
            name="revit_list_views",
            description="List all views in the Revit project",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        ProviderTool(
            name="revit_list_elements",
            description="List elements by category (Walls, Floors, Roofs, Doors, Windows, etc.)",
            inputSchema={
                "type": "object",
                "properties": {
                    "category": {"type": "string", "description": "Category name (e.g., 'Walls', 'Floors', 'Doors')"}
                },
                "required": ["category"],
            },
        ),
        ProviderTool(
            name="revit_get_document_info",
            description="Get information about the active Revit document",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
        ProviderTool(
            name="revit_create_level",
            description="Create a new level in Revit",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Level name"},
                    "elevation": {"type": "number", "description": "Elevation in feet"},
                    "create_plan_view": {
                        "type": "boolean",
                        "description": "Also create a floor plan view for the level in the same step. Default true.",
                        "default": True,
                    },
                },
                "required": ["name", "elevation"],
            },
        ),
        ProviderTool(
            name="revit_save_document",
            description="Save the current Revit document",
            inputSchema={
                "type": "object",
                "properties": {
                    "path": {"type": "string", "description": "File path to save to (optional for existing files)"}
                },
            },
        ),
        ProviderTool(
            name="revit_create_grid",
            description="Create a grid line in Revit",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_x": {"type": "number"},
                    "start_y": {"type": "number"},
                    "start_z": {"type": "number", "default": 0},
                    "end_x": {"type": "number"},
                    "end_y": {"type": "number"},
                    "end_z": {"type": "number", "default": 0},
                    "name": {"type": "string"},
                },
                "required": ["start_x", "start_y", "end_x", "end_y"],
            },
        ),
        ProviderTool(
            name="revit_create_room",
            description="Create a room at a specific point on a level",
            inputSchema={
                "type": "object",
                "properties": {
                    "level": {"type": "string"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                    "name": {"type": "string", "default": "Room"},
                    "number": {"type": "string"},
                },
                "required": ["level", "x", "y"],
            },
        ),
        ProviderTool(
            name="revit_delete_element",
            description="Delete an element by ID",
            inputSchema={
                "type": "object",
                "properties": {"element_id": {"type": "integer"}},
                "required": ["element_id"],
            },
        ),
        ProviderTool(
            name="revit_place_family_instance",
            description="Place a family instance (e.g., furniture, equipment)",
            inputSchema={
                "type": "object",
                "properties": {
                    "family_name": {"type": "string"},
                    "type_name": {"type": "string"},
                    "level": {"type": "string"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                    "z": {"type": "number", "default": 0},
                },
                "required": ["family_name", "type_name", "level", "x", "y"],
            },
        ),
        ProviderTool(
            name="revit_place_door",
            description=(
                "Place a door in a wall. Coordinates are in feet (project units). Refuses, naming the wall id and the "
                "numbers in mm, when the door is wider than the wall at that point or taller than the wall; "
                "returns host_wall_id and volume_delta_m3."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "wall_id": {"type": "integer"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                    "z": {"type": "number", "default": 0},
                    "location": {
                        "type": "object",
                        "properties": {
                            "x": {"type": "number"},
                            "y": {"type": "number"},
                            "z": {"type": "number", "default": 0},
                        },
                        "required": ["x", "y"],
                    },
                    "family_name": {
                        "type": "string",
                        "description": "Family name. Omit family_name and type_name to use the first loaded door type (the result reports which one).",
                    },
                    "type_name": {"type": "string", "description": "Type name inside the family."},
                    "hand_flipped": {
                        "type": "boolean",
                        "description": "Flip the hand (swing side) after placing. Fails if the family cannot flip.",
                    },
                    "facing_flipped": {
                        "type": "boolean",
                        "description": "Flip the facing (inside/outside) after placing. Fails if the family cannot flip.",
                    },
                },
                "required": ["wall_id"],
                "oneOf": [{"required": ["x", "y"]}, {"required": ["location"]}],
            },
        ),
        ProviderTool(
            name="revit_place_window",
            description=(
                "Place a window in a wall. Coordinates are in feet (project units); z is the sill. Refuses, naming the "
                "wall id and the numbers in mm, when the window does not fit the wall width or height; "
                "returns host_wall_id and volume_delta_m3."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "wall_id": {"type": "integer"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                    "z": {"type": "number", "default": 0},
                    "location": {
                        "type": "object",
                        "properties": {
                            "x": {"type": "number"},
                            "y": {"type": "number"},
                            "z": {"type": "number", "default": 0},
                        },
                        "required": ["x", "y"],
                    },
                    "family_name": {
                        "type": "string",
                        "description": "Family name. Omit family_name and type_name to use the first loaded window type (the result reports which one).",
                    },
                    "type_name": {"type": "string", "description": "Type name inside the family."},
                    "hand_flipped": {
                        "type": "boolean",
                        "description": "Flip the hand (swing side) after placing. Fails if the family cannot flip.",
                    },
                    "facing_flipped": {
                        "type": "boolean",
                        "description": "Flip the facing (inside/outside) after placing. Fails if the family cannot flip.",
                    },
                },
                "required": ["wall_id"],
                "oneOf": [{"required": ["x", "y"]}, {"required": ["location"]}],
            },
        ),
        ProviderTool(
            name="revit_list_families",
            description="List all loaded families and their types",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_create_floor_plan_view",
            description="Create a floor plan view for a level",
            inputSchema={
                "type": "object",
                "properties": {"level_name": {"type": "string"}, "view_name": {"type": "string"}},
                "required": ["level_name"],
            },
        ),
        ProviderTool(
            name="revit_create_3d_view",
            description="Create a new 3D view",
            inputSchema={"type": "object", "properties": {"view_name": {"type": "string"}}, "required": ["view_name"]},
        ),
        ProviderTool(
            name="revit_create_section_view",
            description="Create a section view",
            inputSchema={
                "type": "object",
                "properties": {
                    "view_name": {"type": "string"},
                    "start_x": {"type": "number"},
                    "start_y": {"type": "number"},
                    "start_z": {"type": "number"},
                    "end_x": {"type": "number"},
                    "end_y": {"type": "number"},
                    "end_z": {"type": "number"},
                    "height": {"type": "number", "default": 10},
                },
                "required": ["start_x", "start_y", "end_x", "end_y"],
            },
        ),
        ProviderTool(
            name="revit_get_element_parameters",
            description="Get all parameters of an element",
            inputSchema={
                "type": "object",
                "properties": {"element_id": {"type": "integer"}},
                "required": ["element_id"],
            },
        ),
        ProviderTool(
            name="revit_set_parameter_value",
            description="Set a parameter value for an element",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_id": {"type": "integer"},
                    "parameter_name": {"type": "string"},
                    "value": {"type": ["string", "number", "boolean"]},
                },
                "required": ["element_id", "parameter_name", "value"],
            },
        ),
        ProviderTool(
            name="revit_get_parameter_value",
            description="Get a specific parameter value",
            inputSchema={
                "type": "object",
                "properties": {"element_id": {"type": "integer"}, "parameter_name": {"type": "string"}},
                "required": ["element_id", "parameter_name"],
            },
        ),
        ProviderTool(
            name="revit_list_shared_parameters",
            description="List shared parameters in the document",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_create_shared_parameter",
            description="Create a shared parameter in the shared parameter file set in Revit and bind it to categories",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "group": {"type": "string"},
                    "type": {"type": "string"},
                    "is_instance": {"type": "boolean"},
                    "visible": {"type": "boolean"},
                    "definition_group": {"type": "string"},
                },
                "required": ["name", "categories"],
            },
        ),
        ProviderTool(
            name="revit_list_project_parameters",
            description="List project parameters",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_create_project_parameter",
            description="Create a project parameter and bind it to categories",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "categories": {"type": "array", "items": {"type": "string"}},
                    "group": {"type": "string"},
                    "type": {"type": "string"},
                    "is_instance": {"type": "boolean"},
                    "visible": {"type": "boolean"},
                },
                "required": ["name", "categories"],
            },
        ),
        ProviderTool(
            name="revit_batch_set_parameters",
            description="Set a parameter value for multiple elements",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_ids": {"type": "array", "items": {"type": "integer"}},
                    "parameter_name": {"type": "string"},
                    "value": {"type": ["string", "number"]},
                },
                "required": ["element_ids", "parameter_name", "value"],
            },
        ),
        ProviderTool(
            name="revit_get_type_parameters",
            description="Get type parameters for an element",
            inputSchema={
                "type": "object",
                "properties": {"element_id": {"type": "integer"}},
                "required": ["element_id"],
            },
        ),
        ProviderTool(
            name="revit_set_type_parameter",
            description="Set a type parameter value",
            inputSchema={
                "type": "object",
                "properties": {
                    "type_id": {
                        "type": "integer",
                        "description": "ElementId of the type itself. revit_get_type_parameters returns it as type_id.",
                    },
                    "element_id": {
                        "type": "integer",
                        "description": "Older name for type_id. It must be the type's id; an instance id is refused.",
                    },
                    "parameter_name": {"type": "string"},
                    "value": {"type": ["string", "number"]},
                },
                "required": ["parameter_name", "value"],
                "oneOf": [{"required": ["type_id"]}, {"required": ["element_id"]}],
            },
        ),
        ProviderTool(
            name="revit_list_sheets", description="List all sheets", inputSchema={"type": "object", "properties": {}}
        ),
        ProviderTool(
            name="revit_create_sheet",
            description="Create a new sheet",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "number": {"type": "string"},
                    "titleblock_name": {
                        "type": "string",
                        "description": "Title block family name. Omit for a placeholder sheet.",
                    },
                },
                "required": ["name", "number"],
            },
        ),
        ProviderTool(
            name="revit_delete_sheet",
            description="Delete a sheet",
            inputSchema={"type": "object", "properties": {"sheet_id": {"type": "integer"}}, "required": ["sheet_id"]},
        ),
        ProviderTool(
            name="revit_place_viewport_on_sheet",
            description="Place a view on a sheet",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_id": {"type": "integer"},
                    "view_id": {"type": "integer"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                },
                "required": ["sheet_id", "view_id", "x", "y"],
            },
        ),
        ProviderTool(
            name="revit_batch_create_sheets_from_csv",
            description="Create multiple sheets from a CSV file",
            inputSchema={
                "type": "object",
                "properties": {
                    "csv_path": {"type": "string"}, "titleblock_name": {"type": "string"},
                    "csv_sha256": {"type": "string"}, "csv_row_count": {"type": "integer"},
                },
                "required": ["csv_path"],
            },
        ),
        ProviderTool(
            name="revit_populate_titleblock",
            description="Populate titleblock parameters",
            inputSchema={
                "type": "object",
                "properties": {"sheet_id": {"type": "integer"}, "parameters": {"type": "object"}},
                "required": ["sheet_id", "parameters"],
            },
        ),
        ProviderTool(
            name="revit_list_titleblocks",
            description="List available titleblocks",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_get_sheet_info",
            description="Get detailed information about a sheet",
            inputSchema={"type": "object", "properties": {"sheet_id": {"type": "integer"}}, "required": ["sheet_id"]},
        ),
        ProviderTool(
            name="revit_duplicate_sheet",
            description="Duplicate a sheet",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_id": {"type": "integer"},
                    "new_sheet_number": {"type": "string", "description": "Number for the new sheet."},
                    "new_sheet_name": {"type": "string", "description": "Name for the new sheet."},
                    "with_views": {"type": "boolean", "description": "Also copy the viewports. Default false."},
                },
                "required": ["sheet_id", "new_sheet_number", "new_sheet_name"],
            },
        ),
        ProviderTool(
            name="revit_renumber_sheets",
            description="Renumber the listed sheets in one transaction",
            inputSchema={
                "type": "object",
                "properties": {
                    "sheet_ids": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "description": "Sheets to renumber, in the new order. Numbered prefix + start_number upward.",
                    },
                    "start_number": {"type": "integer", "description": "Number for the first sheet in sheet_ids."},
                    "prefix": {"type": "string", "description": "Text before each number, for example 'A-'."},
                    "sheets": {
                        "type": "array",
                        "items": {
                            "type": "object",
                            "properties": {"sheet_id": {"type": "integer"}, "new_sheet_number": {"type": "string"}},
                            "required": ["sheet_id", "new_sheet_number"],
                        },
                        "description": "Explicit numbers instead of sheet_ids: [{sheet_id, new_sheet_number}].",
                    },
                },
                "oneOf": [{"required": ["sheet_ids", "start_number"]}, {"required": ["sheets"]}],
            },
        ),
        ProviderTool(
            name="revit_get_selection",
            description="Get currently selected element IDs",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_set_selection",
            description="Set selection by element IDs",
            inputSchema={
                "type": "object",
                "properties": {"element_ids": {"type": "array", "items": {"type": "integer"}}},
                "required": ["element_ids"],
            },
        ),
        # Not flagged mutating: only changes what's selected/framed in the active
        # view, never the document, so the dockable panel can jump to a flagged
        # element (by its stable UniqueId, unlike revit_set_selection's
        # session-scoped ElementIds) without an approval round trip.
        ProviderTool(
            name="revit_select_by_unique_ids",
            description="Select and zoom to elements in the active view by their UniqueId",
            inputSchema={
                "type": "object",
                "properties": {"element_uids": {"type": "array", "items": {"type": "string"}}},
                "required": ["element_uids"],
            },
        ),
        # Not flagged mutating: selects/zooms and uses Revit's temporary isolate
        # mode only; nothing is saved to the model. See docs/preview-in-model.md.
        ProviderTool(
            name="revit_preview_elements",
            description="Preview elements in the active view (select, zoom, temporary isolate)",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_uids": {"type": "array", "items": {"type": "string"}},
                    "element_ids": {"type": "array", "items": {"type": "integer"}},
                    "isolate": {"type": "boolean", "default": True},
                },
            },
        ),
        ProviderTool(
            name="revit_clear_preview",
            description="Clear the element preview and restore the active view",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_create_text_note",
            description="Create a text note",
            inputSchema={
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                    "view_id": {"type": "integer"},
                },
                "required": ["text", "x", "y"],
            },
        ),
        ProviderTool(
            name="revit_create_tag",
            description="Tag an element",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_id": {"type": "integer"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                    "view_id": {"type": "integer"},
                },
                "required": ["element_id", "x", "y"],
            },
        ),
        ProviderTool(
            name="revit_create_column",
            description="Create structural column",
            inputSchema={
                "type": "object",
                "properties": {
                    "family_name": {"type": "string"},
                    "type_name": {"type": "string"},
                    "level": {"type": "string"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                },
                "required": ["family_name", "type_name", "level", "x", "y"],
            },
        ),
        ProviderTool(
            name="revit_create_beam",
            description="Create structural beam",
            inputSchema={
                "type": "object",
                "properties": {
                    "family_name": {"type": "string"},
                    "type_name": {"type": "string"},
                    "level": {"type": "string"},
                    "start_x": {"type": "number"},
                    "start_y": {"type": "number"},
                    "end_x": {"type": "number"},
                    "end_y": {"type": "number"},
                },
                "required": ["family_name", "type_name", "level", "start_x", "start_y", "end_x", "end_y"],
            },
        ),
        ProviderTool(
            name="revit_create_foundation",
            description="Create foundation",
            inputSchema={
                "type": "object",
                "properties": {
                    "family_name": {"type": "string"},
                    "type_name": {"type": "string"},
                    "level": {"type": "string"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                    "z": {"type": "number", "default": 0},
                },
                "required": ["family_name", "type_name", "level", "x", "y"],
            },
        ),
        ProviderTool(
            name="revit_create_duct",
            module_id="revit_mep",
            description="Create duct",
            inputSchema={
                "type": "object",
                "properties": {
                    "level": {"type": "string"},
                    "start_x": {"type": "number"},
                    "start_y": {"type": "number"},
                    "end_x": {"type": "number"},
                    "end_y": {"type": "number"},
                    "z": {"type": "number", "default": 10},
                    "system_type": {"type": "string"},
                    "duct_type": {"type": "string"},
                },
                "required": ["level", "start_x", "start_y", "end_x", "end_y"],
            },
        ),
        ProviderTool(
            name="revit_create_pipe",
            module_id="revit_mep",
            description="Create pipe",
            inputSchema={
                "type": "object",
                "properties": {
                    "level": {"type": "string"},
                    "start_x": {"type": "number"},
                    "start_y": {"type": "number"},
                    "end_x": {"type": "number"},
                    "end_y": {"type": "number"},
                    "z": {"type": "number", "default": 0},
                    "system_type": {"type": "string"},
                    "pipe_type": {"type": "string"},
                },
                "required": ["level", "start_x", "start_y", "end_x", "end_y"],
            },
        ),
        ProviderTool(
            name="revit_get_categories",
            description="List Revit categories",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_get_element_type",
            description="Find element types/families",
            inputSchema={
                "type": "object",
                "properties": {"category_name": {"type": "string"}, "family_name": {"type": "string"}},
                "required": ["category_name"],
            },
        ),
        ProviderTool(
            name="revit_close_document",
            description="Close active document",
            inputSchema={"type": "object", "properties": {"save_changes": {"type": "boolean", "default": False}}},
        ),
        ProviderTool(
            name="revit_create_new_document",
            description="Create new project",
            inputSchema={"type": "object", "properties": {"template_path": {"type": "string"}}},
        ),
        ProviderTool(
            name="revit_export_dwg",
            description="Export one view to DWG files in a workspace folder",
            inputSchema={
                "type": "object",
                "properties": {
                    "view_id": {"type": "integer"},
                    "output_directory": {
                        "type": "string",
                        "description": "Folder inside the workspace. The add-in names the file after the view.",
                    },
                    "output_path": {
                        "type": "string",
                        "description": "Older name for output_directory. A file name such as A101.dwg is refused.",
                    },
                    "dwg_version": {
                        "type": "string",
                        "enum": ["AutoCAD2018", "AutoCAD2013", "AutoCAD2010"],
                        "description": "DWG file version. Omit for AutoCAD2018.",
                    },
                },
                "required": ["view_id"],
                "oneOf": [{"required": ["output_directory"]}, {"required": ["output_path"]}],
            },
        ),
        ProviderTool(
            name="revit_export_ifc",
            description="Export to IFC",
            inputSchema={
                "type": "object",
                "properties": {"output_path": {"type": "string"}},
                "required": [],
            },
        ),
        ProviderTool(
            name="revit_export_navisworks",
            description="Export to NWC",
            inputSchema={
                "type": "object",
                "properties": {"output_path": {"type": "string"}},
                "required": [],
            },
        ),
        ProviderTool(
            name="revit_export_image",
            description="Export view to Image",
            inputSchema={
                "type": "object",
                "properties": {
                    "view_id": {"type": "integer"},
                    "output_path": {"type": "string"},
                    "width": {"type": "integer"},
                    "height": {"type": "integer"},
                    "return_image": {
                        "type": "boolean",
                        "description": (
                            "Also return the exported PNG as an MCP image block next to the JSON result. "
                            "Images over 2 MB are refused, not truncated; the file stays in the workspace. Default false."
                        ),
                    },
                },
                "required": ["view_id"],
            },
        ),
        ProviderTool(
            name="revit_render_3d",
            description="Render 3D view to image",
            inputSchema={
                "type": "object",
                "properties": {
                    "view_id": {"type": "integer"},
                    "output_path": {"type": "string"},
                    "quality": {"type": "string", "enum": ["Draft", "Medium", "High"]},
                },
                "required": ["view_id", "output_path"],
            },
        ),
        ProviderTool(
            name="revit_move_element",
            description="Move an element",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_id": {"type": "integer"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                    "z": {"type": "number", "default": 0},
                },
                "required": ["element_id", "x", "y"],
            },
        ),
        ProviderTool(
            name="revit_copy_element",
            description="Copy an element",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_id": {"type": "integer"},
                    "x": {"type": "number"},
                    "y": {"type": "number"},
                    "z": {"type": "number", "default": 0},
                },
                "required": ["element_id", "x", "y"],
            },
        ),
        ProviderTool(
            name="revit_rotate_element",
            description="Rotate an element",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_id": {"type": "integer"},
                    "center_x": {"type": "number"},
                    "center_y": {"type": "number"},
                    "center_z": {"type": "number", "default": 0},
                    "angle_radians": {"type": "number"},
                },
                "required": ["element_id", "center_x", "center_y", "angle_radians"],
            },
        ),
        ProviderTool(
            name="revit_mirror_element",
            description="Mirror an element",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_id": {"type": "integer"},
                    "plane_origin_x": {"type": "number"},
                    "plane_origin_y": {"type": "number"},
                    "plane_origin_z": {"type": "number", "default": 0},
                    "plane_normal_x": {"type": "number"},
                    "plane_normal_y": {"type": "number"},
                    "plane_normal_z": {"type": "number", "default": 0},
                },
                "required": ["element_id", "plane_origin_x", "plane_origin_y", "plane_normal_x", "plane_normal_y"],
            },
        ),
        ProviderTool(
            name="revit_pin_element",
            description="Pin an element",
            inputSchema={
                "type": "object",
                "properties": {"element_id": {"type": "integer"}},
                "required": ["element_id"],
            },
        ),
        ProviderTool(
            name="revit_unpin_element",
            description="Unpin an element",
            inputSchema={
                "type": "object",
                "properties": {"element_id": {"type": "integer"}},
                "required": ["element_id"],
            },
        ),
        ProviderTool(
            name="revit_sync_to_central",
            description="Sync to central model",
            inputSchema={
                "type": "object",
                "properties": {"comment": {"type": "string"}, "relinquish": {"type": "boolean", "default": True}},
            },
        ),
        ProviderTool(
            name="revit_relinquish_all",
            description="Relinquish all elements and worksets",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_get_worksets", description="Get all worksets", inputSchema={"type": "object", "properties": {}}
        ),
        ProviderTool(
            name="revit_create_schedule",
            description="Create a schedule",
            inputSchema={
                "type": "object",
                "properties": {"category_name": {"type": "string"}, "name": {"type": "string"}},
                "required": ["category_name", "name"],
            },
        ),
        ProviderTool(
            name="revit_get_schedule_data",
            description="Get schedule data",
            inputSchema={
                "type": "object",
                "properties": {"schedule_id": {"type": "integer"}},
                "required": ["schedule_id"],
            },
        ),
        ProviderTool(
            name="revit_get_element_bounding_box",
            description="Get element bounding box",
            inputSchema={
                "type": "object",
                "properties": {"element_id": {"type": "integer"}},
                "required": ["element_id"],
            },
        ),
        ProviderTool(
            name="revit_get_phases", description="Get project phases", inputSchema={"type": "object", "properties": {}}
        ),
        ProviderTool(
            name="revit_get_phase_filters",
            description="Get phase filters",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_get_design_options",
            description="Get design options",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_create_group",
            description="Create a group",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_ids": {"type": "array", "items": {"type": "integer"}},
                    "name": {"type": "string"},
                },
                "required": ["element_ids", "name"],
            },
        ),
        ProviderTool(
            name="revit_ungroup",
            description="Ungroup a group",
            inputSchema={"type": "object", "properties": {"group_id": {"type": "integer"}}, "required": ["group_id"]},
        ),
        ProviderTool(
            name="revit_get_group_members",
            description="Get group members",
            inputSchema={"type": "object", "properties": {"group_id": {"type": "integer"}}, "required": ["group_id"]},
        ),
        ProviderTool(
            name="revit_get_rvt_links", description="Get RVT links", inputSchema={"type": "object", "properties": {}}
        ),
        ProviderTool(
            name="revit_get_link_instances",
            description="Get link instances",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_create_conduit",
            description="Create electrical conduit",
            inputSchema={
                "type": "object",
                "properties": {
                    "level": {"type": "string"},
                    "start_x": {"type": "number"},
                    "start_y": {"type": "number"},
                    "start_z": {"type": "number", "default": 10},
                    "end_x": {"type": "number"},
                    "end_y": {"type": "number"},
                    "end_z": {"type": "number", "default": 10},
                    "diameter": {"type": "number", "default": 0.0625},
                },
                "required": ["level", "start_x", "start_y", "end_x", "end_y"],
            },
        ),
        ProviderTool(
            name="revit_check_clashes",
            description=(
                "Check clashes between categories by bounding-box overlap (false positives likely). "
                "Stops at max_pairs or time_budget_s and then returns truncated=true with the counts examined."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "category1": {"type": "string"},
                    "category2": {"type": "string"},
                    "tolerance": {"type": "number", "default": 0.01, "description": "Box expansion in feet."},
                    "max_pairs": {
                        "type": "integer",
                        "default": 200000,
                        "minimum": 1,
                        "description": "Stop after this many bounding-box pairs examined (a count, not a length).",
                    },
                    "time_budget_s": {
                        "type": "number",
                        "default": 20,
                        "minimum": 0.5,
                        "maximum": 25,
                        "description": "Stop after this many seconds (default 20, capped at 25; the bridge waits 30 s).",
                    },
                },
                "required": ["category1", "category2"],
            },
        ),
        ProviderTool(
            name="revit_create_material",
            description="Create a new material with color and properties",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string"},
                    "color": {
                        "type": "object",
                        "properties": {"r": {"type": "integer"}, "g": {"type": "integer"}, "b": {"type": "integer"}},
                    },
                    "transparency": {"type": "integer", "default": 0},
                    "shininess": {"type": "integer", "default": 50},
                    "smoothness": {"type": "integer", "default": 50},
                },
                "required": ["name"],
            },
        ),
        ProviderTool(
            name="revit_set_element_material",
            description="Set material for an element or specific face",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_id": {"type": "integer"},
                    "material_name": {"type": "string"},
                    "face_index": {"type": "integer", "description": "Optional face index for face-specific material"},
                },
                "required": ["element_id", "material_name"],
            },
        ),
        ProviderTool(
            name="revit_convert_to_group",
            description="Convert elements into a group",
            inputSchema={
                "type": "object",
                "properties": {
                    "element_ids": {"type": "array", "items": {"type": "integer"}},
                    "name": {"type": "string"},
                },
                "required": ["element_ids"],
            },
        ),
        ProviderTool(
            name="revit_edit_family",
            description="Open a family for editing",
            inputSchema={
                "type": "object",
                "properties": {
                    "family_name": {"type": "string"},
                    "family_symbol_id": {"type": "integer"},
                    "family_instance_id": {"type": "integer"},
                },
                "required": [],
                "anyOf": [
                    {"required": ["family_name"]},
                    {"required": ["family_symbol_id"]},
                    {"required": ["family_instance_id"]},
                ],
            },
        ),
        ProviderTool(
            name="revit_create_dimension",
            description="Create linear dimension between elements",
            inputSchema={
                "type": "object",
                "properties": {
                    "start_point": {
                        "type": "object",
                        "properties": {"x": {"type": "number"}, "y": {"type": "number"}, "z": {"type": "number"}},
                    },
                    "end_point": {
                        "type": "object",
                        "properties": {"x": {"type": "number"}, "y": {"type": "number"}, "z": {"type": "number"}},
                    },
                    "element1_id": {"type": "integer"},
                    "element2_id": {"type": "integer"},
                },
                "required": ["start_point", "end_point", "element1_id", "element2_id"],
            },
        ),
        ProviderTool(
            name="revit_get_revision_sequences",
            description="Get list of revision sequences",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_tag_all_in_view",
            description="Tag all elements of a category in view",
            inputSchema={"type": "object", "properties": {"category": {"type": "string"}}, "required": ["category"]},
        ),
        ProviderTool(
            name="revit_get_view_templates",
            description="Get list of view templates",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_apply_view_template",
            description="Apply view template to a view",
            inputSchema={
                "type": "object",
                "properties": {"view_id": {"type": "integer"}, "template_id": {"type": "integer"}},
                "required": ["view_id", "template_id"],
            },
        ),
        ProviderTool(
            name="revit_calculate_material_quantities",
            description="Calculate material volumes for a category",
            inputSchema={"type": "object", "properties": {"category": {"type": "string"}}, "required": ["category"]},
        ),
        ProviderTool(
            name="revit_get_warnings",
            description="Get current project warnings",
            inputSchema={"type": "object", "properties": {}},
        ),
        ProviderTool(
            name="revit_invoke_method",
            description=(
                "Advanced: call a public Revit API method by reflection. class_name is a type such as Wall "
                "or Autodesk.Revit.DB.Wall. target_id is an element id (string) or an obj_N handle for an "
                "instance method, and is omitted for a static method. arguments is a JSON array of numbers, "
                "strings, booleans, {x, y, z} (converted to XYZ) or {\"type\": \"reference\", \"id\": \"<element id or obj_N>\"}. "
                "use_transaction defaults to true (the call runs in its own transaction); set it to false for "
                "a read-only call. For several related calls, revit_execute_python is the better tool."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "class_name": {"type": "string"},
                    "method_name": {"type": "string"},
                    "arguments": {"type": "array", "items": {}},
                    "target_id": {"type": "string"},
                    "use_transaction": {"type": "boolean", "default": True},
                },
                "required": ["class_name", "method_name", "arguments"],
            },
        ),
        ProviderTool(
            name="revit_reflect_get",
            description=(
                "Advanced: read a public property of a Revit object by reflection. target_id is an element id "
                "(string) or an obj_N handle returned by an earlier call. Treated as a model change for approval "
                "purposes, because a property getter on an arbitrary object can have side effects."
            ),
            inputSchema={
                "type": "object",
                "properties": {"target_id": {"type": "string"}, "property_name": {"type": "string"}},
                "required": ["target_id", "property_name"],
            },
        ),
        ProviderTool(
            name="revit_reflect_set",
            description=(
                "Advanced: set a public property of a Revit object by reflection. target_id is an element id "
                "(string) or an obj_N handle. This changes the model; lengths are in Revit internal units (feet)."
            ),
            inputSchema={
                "type": "object",
                "properties": {"target_id": {"type": "string"}, "property_name": {"type": "string"}, "value": {}},
                "required": ["target_id", "property_name", "value"],
            },
        ),
        ProviderTool(
            name="revit_list_commands",
            description=(
                "List the commands the open Revit add-in supports (for example revit.create_wall) and whether each "
                "one changes the model. Use this before revit_raw_command or revit_execute_python. Read-only; "
                "requires a live Revit connection."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "contains": {"type": "string", "description": "Only commands whose name contains this text, for example wall."},
                    "mutating": {"type": "boolean", "description": "true: only commands that change the model; false: only read-only ones."},
                },
                "required": [],
            },
        ),
        ProviderTool(
            name="revit_raw_command",
            description=(
                "Advanced: send any Revit add-in command (for example revit.create_wall) with its native payload "
                "directly to the open Revit session, bypassing the curated tool wrappers. Use revit_list_commands to "
                "see what exists. Approval rules match revit_execute_python: refused in look-only mode, requires an "
                "approved plan in ask-first mode, and runs immediately while the panel's timed Auto window is on. "
                "Intended for prototyping; prefer a dedicated tool when one exists."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "Add-in command name, for example revit.create_wall."},
                    "payload": {"type": "object", "description": "Native payload for that command (units are Revit internal feet)."},
                },
                "required": ["command"],
            },
        ),
        ProviderTool(
            name="revit_execute_python",
            description=(
                "Advanced: run IronPython 2.7 inside the open Revit session with full Revit API access. "
                "Predefined variables: doc (active Document), uidoc, uiapp and app. Results are returned as "
                "{success, output, error}; write output with print() or by setting __output__. "
                "Scripts in the default mode='write', including read-only scripts, follow the approval rules: refused "
                "in look-only mode, requires an approved plan in ask-first mode, and runs while the panel's timed Auto "
                "window is on. "
                "mode='read' needs no approval but cannot open transactions: the script is refused if it mentions "
                "Transaction, SubTransaction or TransactionGroup, and the add-in blocks them at run time. "
                "To change the model, open your own transaction: "
                "t = Transaction(doc, 'name'); t.Start(); ...; t.Commit(). "
                "Lengths are in Revit internal units (feet; divide millimetres by 304.8). "
                "The script runs on Revit's user-interface thread and cannot be cancelled, so keep it short "
                "(well under 20 seconds) and work from element ids rather than whole-model geometry. "
                "Use revit_list_commands first: a dedicated command is safer when one exists. "
                "Check unfamiliar API members with revit_api_lookup first: it confirms the name and signature from the Revit docs. "
                "helpers=true puts the amb helper library before the script (fast collectors, parameter and bounding-box "
                "filters, unit conversion; in write mode also batched transactions); see docs/python-automation.md."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "script": {"type": "string", "description": "IronPython 2.7 source. Example: print(doc.Title)"},
                    "mode": {
                        "type": "string",
                        "enum": ["read", "write"],
                        "default": "write",
                        "description": (
                            "'write' (default) may change the model and needs an approved plan_id. "
                            "'read' needs no approval; the script is refused if it mentions Transaction, "
                            "SubTransaction or TransactionGroup, and the add-in blocks them at run time. "
                            "A safety rail against mistakes, not a security boundary."
                        ),
                    },
                    "helpers": {
                        "type": "boolean",
                        "default": False,
                        "description": (
                            "true puts the amb helper library before the script. Read mode gets only the read "
                            "helpers and the combined text must still pass read mode. Error line numbers then "
                            "include the helper lines. No 'from __future__' import with helpers."
                        ),
                    },
                },
                "required": ["script"],
            },
        ),
        ProviderTool(
            name="revit_change_element_type",
            description="Swap all instances of one element type to another type.",
            inputSchema={
                "type": "object",
                "properties": {
                    "source_type_id": {"type": "integer", "description": "Element type ID to replace (all instances)"},
                    "target_type_id": {"type": "integer", "description": "Element type ID to change to"},
                    "category": {
                        "type": "string",
                        "description": "Optional category filter (e.g. 'Walls', 'Doors') to limit scope",
                    },
                },
                "required": ["source_type_id", "target_type_id"],
            },
        ),
        ProviderTool(
            name="revit_get_elements_by_type",
            description="Get element IDs and key parameters, filtered by type, category, and/or level.",
            inputSchema={
                "type": "object",
                "properties": {
                    "type_id": {"type": "integer", "description": "Filter by element type ID (optional)"},
                    "category": {
                        "type": "string",
                        "description": "Filter by category name, e.g. 'Walls', 'Doors' (optional)",
                    },
                    "level": {"type": "string", "description": "Whole level name as revit_list_levels gives it (optional). An unknown name is refused."},
                    "fields": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Fields to return: id always included. Options: name, category, type_id, level, length, area, volume",
                    },
                    "offset": {"type": "integer", "description": "Pagination offset (default 0)", "default": 0},
                    "limit": {
                        "type": "integer",
                        "description": "Max results to return (default 200, max 500)",
                        "default": 200,
                    },
                },
                "required": [],
            },
        ),
        ProviderTool(
            name="revit_batch_set_parameters_by_filter",
            description="Set a parameter value on all elements matching a filter (category, type, level, or parameter value).",
            inputSchema={
                "type": "object",
                "properties": {
                    "filter": {
                        "type": "object",
                        "description": "Filter criteria to select elements",
                        "properties": {
                            "category": {"type": "string", "description": "Category name, e.g. 'Walls'"},
                            "type_id": {"type": "integer", "description": "Element type ID filter"},
                            "level": {"type": "string", "description": "Whole level name; an unknown name is refused"},
                            "parameter_filter": {
                                "type": "object",
                                "description": "Only include elements where this parameter equals this value",
                                "properties": {"name": {"type": "string"}, "value": {}},
                                "required": ["name", "value"],
                            },
                        },
                    },
                    "parameter_name": {"type": "string", "description": "Name of the parameter to set"},
                    "value": {"description": "Value to set (string, number, or boolean)"},
                },
                "required": ["filter", "parameter_name", "value"],
            },
        ),
        ProviderTool(
            name="revit_replace_family_type",
            description="Replace all instances of one family/type combination with another, identified by name.",
            inputSchema={
                "type": "object",
                "properties": {
                    "old_family": {
                        "type": "string",
                        "description": "Current family name (exact match, case-insensitive)",
                    },
                    "old_type": {"type": "string", "description": "Current type name"},
                    "new_family": {"type": "string", "description": "Replacement family name"},
                    "new_type": {"type": "string", "description": "Replacement type name"},
                },
                "required": ["old_family", "old_type", "new_family", "new_type"],
            },
        ),
        ProviderTool(
            name="revit_inspect_elements",
            description=(
                "Read-only bounded inspection of explicit element IDs using existing dedicated document, geometry "
                "and selected parameter reads. Up to 50 IDs, 20 exact parameter names, and 200 total element sections. "
                "Reads run sequentially and return per-section outcomes and completeness. Geometry uses internal "
                "feet (area ft^2, volume ft^3); parameter values retain the host's formatting. Document identity is "
                "checked before and after; this is not an atomic snapshot. Requires a live Revit connection. "
                "One MCP retrieval replaces repeated agent retrieval; internal Revit reads are unchanged."
            ),
            inputSchema=INSPECTION_SCHEMA,
        ),
        ProviderTool(
            name="revit_get_element_geometry",
            description="Get geometric data for an element: location point or curve endpoints, bounding box, level, area, volume, and length.",
            inputSchema={
                "type": "object",
                "properties": {"element_id": {"type": "integer", "description": "Element ID"}},
                "required": ["element_id"],
            },
        ),
    ]
    _capabilities += revit_context.CONTEXT_TOOLS
    _capabilities += revit_perf.PERF_TOOLS
    _capabilities += revit_reconnect.RECONNECT_TOOLS
    for _tool in _capabilities:
        if _tool.name in PAGED_READS:
            _tool.input_schema.setdefault("properties", {}).update(copy.deepcopy(_PAGE_PROPERTIES))
    del _tool

    async def shutdown(self) -> None:
        close = getattr(getattr(self, "_bridge", None), "close", None)
        if callable(close):
            close()
        routed = getattr(self, "_routed_bridges", None)
        if routed is not None:
            routed.close_all()
