"""search_tools, context_report and revit_set_tool_profile over the registry.

search_tools and context_report are read-only. revit_set_tool_profile changes
the session tool list only; it does not write a model.

The active profile (core, daily, full) hides tools from tools/list. search_tools
still searches all of them and says which profile shows each hidden one, so a
client can call revit_set_tool_profile (or ask the person to switch) instead of
guessing. Ranking is plain token matching; equal scores are ordered by local
usage counts (last 30 days, when counting is on) and then by tool name, so
results are repeatable.

context_report measures what the listed tools cost: the same serialization and
chars/4 estimate as scripts/measure_mcp_tokens.py, over the same list that
mcp_server.list_tools returns. It also shows the most used tools from the local
usage counts and suggests the `learned` profile when that would list far fewer tools.
"""
from __future__ import annotations

import json
import re
from typing import Any, Dict, List

from .base import AECProvider, ProviderTool
from ..tool_profiles import (
    CORE_TOOLS, DAILY_EXCLUDE, PROFILE_NAMES, PROFILE_SWITCH_ENV, SET_TOOL_PROFILE_TOOL,
    TOOL_SEARCH_PROVIDER_ID, ToolProfile, ToolProfileBlocked, profile_exposes_more,
    profile_for_session, wider_switch_allowed,
)

DEFAULT_LIMIT = 5
MAX_LIMIT = 25
REPORT_TOP = 10
# Suggest `learned` when it would list at most this share of the current list.
LEARNED_SUGGEST_RATIO = 0.75

_BUILTIN_PROFILES = (
    ToolProfile(name="full"),
    ToolProfile(name="daily", exclude=DAILY_EXCLUDE),
    ToolProfile(name="core", tools=CORE_TOOLS),
)
_WORD = re.compile(r"[a-z0-9]+")


def _words(text: str) -> list[str]:
    return _WORD.findall(text.lower())


class ToolSearchProvider(AECProvider):
    def __init__(self, registry: Any) -> None:
        self.registry = registry
        self._capabilities = [
            ProviderTool(
                name="search_tools",
                description=(
                    "Search every tool this server has, including tools the current profile hides, "
                    "and return the best matches with their schemas. Read-only. For a hidden tool "
                    "the result names the profile that shows it."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "Words to look for in tool names, descriptions and hints such as read-only or destructive.",
                        },
                        "limit": {
                            "type": "integer",
                            "minimum": 1,
                            "maximum": MAX_LIMIT,
                            "description": f"Most matches to return. Default {DEFAULT_LIMIT}, at most {MAX_LIMIT}.",
                        },
                        "include_schema": {
                            "type": "boolean",
                            "description": "Include each match's input schema. Default true.",
                        },
                    },
                    "required": ["query"],
                    "additionalProperties": False,
                },
            ),
            ProviderTool(
                name="context_report",
                description=(
                    "Report what this server's tool list costs in context: active profile, listed tool "
                    "count, approximate characters and tokens (chars/4), the 10 largest tool definitions, "
                    "the most used tools from local usage counts and tips to use less. Read-only; "
                    "estimates, not billed tokens."
                ),
                inputSchema={"type": "object", "properties": {}, "additionalProperties": False},
            ),
            ProviderTool(
                name=SET_TOOL_PROFILE_TOOL,
                description=(
                    "Switch the MCP tool profile for this session and send notifications/tools/list_changed. "
                    "A narrower profile is always allowed. A wider profile is allowed only when "
                    f"{PROFILE_SWITCH_ENV}=1; otherwise the call is refused. The switch is not persisted: "
                    "the next start uses MCP_REVIT_TOOL_PROFILE again. Approval and plan tools stay listed. "
                    "Writes still need plan_actions, human approval and execute_plan."
                ),
                inputSchema={
                    "type": "object",
                    "properties": {
                        "profile": {
                            "type": "string",
                            "enum": list(PROFILE_NAMES),
                            "description": "Profile to use for the rest of this session: full, daily, core, learned or custom.",
                        },
                    },
                    "required": ["profile"],
                    "additionalProperties": False,
                },
            ),
        ]

    def get_identity(self) -> str:
        return TOOL_SEARCH_PROVIDER_ID

    def get_capabilities(self) -> List[ProviderTool]:
        return self._capabilities

    async def check_health(self) -> Dict[str, Any]:
        return {"status": "healthy", "provider": TOOL_SEARCH_PROVIDER_ID}

    async def shutdown(self) -> None:
        pass

    async def execute_tool(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        name = name.replace(".", "_")
        if name == "context_report":
            if arguments:
                raise ValueError("context_report takes no arguments.")
            return self.context_report()
        if name == SET_TOOL_PROFILE_TOOL:
            return await self.set_tool_profile(arguments)
        if name != "search_tools":
            raise ValueError(f"Unknown tool: {name}")
        query = arguments.get("query")
        if not isinstance(query, str) or not _words(query):
            raise ValueError("query must be a non-empty string with at least one word.")
        limit = arguments.get("limit", DEFAULT_LIMIT)
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= MAX_LIMIT:
            raise ValueError(f"limit must be an integer from 1 to {MAX_LIMIT}.")
        include_schema = arguments.get("include_schema", True)
        if not isinstance(include_schema, bool):
            raise ValueError("include_schema must be true or false.")
        return self.search(query, limit, include_schema)

    async def set_tool_profile(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        from ..security.approval import HUMAN_ONLY_TOOLS

        extra = set(arguments) - {"profile"}
        if extra:
            raise ValueError(f"{SET_TOOL_PROFILE_TOOL} takes only 'profile'.")
        name = arguments.get("profile")
        if not isinstance(name, str) or name not in PROFILE_NAMES:
            raise ValueError(f"profile must be one of: {', '.join(PROFILE_NAMES)}")
        from .. import mcp_server
        if mcp_server.http_mode:  # one registry serves every HTTP session: a switch would change them all
            raise ToolProfileBlocked(
                f"{SET_TOOL_PROFILE_TOOL} is not available over the HTTP transport: the tool profile is shared by "
                "every session of this server. Set MCP_REVIT_TOOL_PROFILE and restart the server."
            )
        current = getattr(self.registry, "_tool_profile", None)
        if current is None or getattr(self.registry, "_tool_snapshot", None) is None:
            raise ToolProfileBlocked(
                f"{SET_TOOL_PROFILE_TOOL} applies only to a frozen MCP session profile."
            )
        try:
            target = profile_for_session(name)
        except ValueError as exc:
            raise ToolProfileBlocked(str(exc)) from exc
        if target.name == current.name:
            listed = sum(1 for tool in self.registry.get_all_tools() if tool.name not in HUMAN_ONLY_TOOLS)
            return {
                "ok": True,
                "profile": current.name,
                "previous_profile": current.name,
                "listed_tools": listed,
                "session_only": True,
                "changed": False,
            }
        if profile_exposes_more(target, current, self.registry.get_all_providers()) and not wider_switch_allowed():
            raise ToolProfileBlocked(
                f"Switching from '{current.name}' to '{target.name}' would list more tools. "
                f"Set {PROFILE_SWITCH_ENV}=1 to allow a wider profile for this session."
            )
        previous = current.name
        self.registry.switch_tool_profile(target)
        from .. import mcp_server
        await mcp_server.notify_tools_list_changed()
        listed = sum(1 for tool in self.registry.get_all_tools() if tool.name not in HUMAN_ONLY_TOOLS)
        return {
            "ok": True,
            "profile": target.name,
            "previous_profile": previous,
            "listed_tools": listed,
            "session_only": True,
            "changed": True,
        }

    def search(self, query: str, limit: int = DEFAULT_LIMIT, include_schema: bool = True) -> Dict[str, Any]:
        from ..security.approval import HUMAN_ONLY_TOOLS
        from ..tool_metadata import enrich_tool

        tokens = list(dict.fromkeys(_words(query)))
        active = getattr(self.registry, "_tool_profile", None)
        usage = {row["name"]: row["calls"] for row in self._usage_rows()}
        scored: list[tuple[int, str, dict[str, Any]]] = []
        total = 0
        for provider in self.registry.get_all_providers():
            pid = provider.get_identity()
            for tool in provider.get_capabilities():
                if tool.name in HUMAN_ONLY_TOOLS:
                    continue
                total += 1
                enriched = enrich_tool(pid, tool)
                score = _score(tokens, enriched)
                if score <= 0:
                    continue
                visible = active is None or active.allows(pid, tool.module_id, tool.name)
                profiles = [p.name for p in _BUILTIN_PROFILES if p.allows(pid, tool.module_id, tool.name)]
                ann = enriched.annotations
                item: dict[str, Any] = {
                    "name": tool.name,
                    "description": enriched.description,
                    "provider": pid,
                    "read_only": bool(ann and ann.readOnlyHint),
                    "destructive": bool(ann and ann.destructiveHint),
                    "visible_in_current_profile": visible,
                    "profiles": profiles,
                }
                if not visible:
                    item["note"] = _hidden_note(tool.name, active.name, profiles)
                if include_schema:
                    item["input_schema"] = enriched.inputSchema
                scored.append((score, tool.name, item))
        scored.sort(key=lambda row: (-row[0], -usage.get(row[1], 0), row[1]))
        return {
            "query": query,
            "current_profile": active.name if active else "full",
            "searched": total,
            "matched": len(scored),
            "returned": min(limit, len(scored)),
            "tools": [row[2] for row in scored[:limit]],
        }


    def context_report(self) -> Dict[str, Any]:
        from ..mcp_apps import listed_tool
        from ..security.approval import HUMAN_ONLY_TOOLS
        from ..tool_profiles import ALWAYS_LOADED_TOOLS

        active = getattr(self.registry, "_tool_profile", None)
        profile = active.name if active else "full"
        rows: list[dict[str, Any]] = []
        total_chars = 0
        always_chars = 0
        for provider, tool in self.registry.get_tools_with_providers():
            if tool.name in HUMAN_ONLY_TOOLS:
                continue
            chars = len(_dump(listed_tool(provider.get_identity(), tool)))
            total_chars += chars
            if tool.name in ALWAYS_LOADED_TOOLS:
                always_chars += chars
            rows.append({"name": tool.name, "provider": provider.get_identity(),
                         "chars": chars, "approx_tokens": _tokens(chars)})
        rows.sort(key=lambda row: (-row["chars"], row["name"]))
        listed = len(rows)
        usage = self._usage_report(listed)
        tips = _tips(profile, listed)
        if usage.get("learned_listed_tools") is not None and profile != "learned" and (
                usage["learned_listed_tools"] <= listed * LEARNED_SUGGEST_RATIO):
            tips.insert(0, (
                f"From local usage counts, MCP_REVIT_TOOL_PROFILE=learned would list "
                f"{usage['learned_listed_tools']} tools instead of {listed}. Call {SET_TOOL_PROFILE_TOOL} "
                f"with profile 'learned' for this session (a wider profile needs {PROFILE_SWITCH_ENV}=1), "
                "or set it and restart; search_tools still finds hidden tools."
            ))
        return {
            "profile": profile,
            "profile_detail": active.detail if active is not None else "",
            "listed_tools": listed,
            "chars": total_chars,
            "approx_tokens": _tokens(total_chars),
            "always_loaded": {"tools": sum(1 for r in rows if r["name"] in ALWAYS_LOADED_TOOLS),
                              "chars": always_chars, "approx_tokens": _tokens(always_chars)},
            "largest_tools": rows[:REPORT_TOP],
            "method": ("Each listed tool serialized as compact MCP JSON, summed; tokens are chars/4, "
                       "not billed tokens. Excludes server instructions and tool results."),
            "usage": usage,
            "tips": tips,
        }

    def _usage_rows(self) -> list[dict[str, Any]]:
        from ..usage_counts import top_tools

        counter = getattr(self.registry, "usage_counter", None)
        if counter is None or not counter.enabled:
            return []
        try:
            return top_tools(counter.snapshot())
        except Exception:
            return []

    def _usage_report(self, listed: int) -> dict[str, Any]:
        """Top tools from the local counts and how many tools `learned` would list."""
        from ..security.approval import HUMAN_ONLY_TOOLS
        from ..tool_profiles import LEARNED_MIN_CALLS, LEARNED_TOP_N_DEFAULT, learned_tools
        from ..usage_counts import ENV_VAR, WINDOW_DAYS, top_tools

        counter = getattr(self.registry, "usage_counter", None)
        enabled = bool(counter is not None and counter.enabled)
        report: dict[str, Any] = {"counting": enabled, "window_days": WINDOW_DAYS}
        if not enabled:
            report["note"] = f"Usage counts are off ({ENV_VAR}) or not available in this process."
            return report
        try:
            data = counter.snapshot()
        except Exception:
            data = {"tools": {}}
        rows = top_tools(data)
        names, calls = learned_tools(data, LEARNED_TOP_N_DEFAULT)
        report.update({"calls": calls, "top_tools": rows[:REPORT_TOP], "learned_listed_tools": None})
        if names is None:
            report["note"] = (f"{calls} calls counted in the last {WINDOW_DAYS} days; the learned profile "
                              f"needs {LEARNED_MIN_CALLS}.")
            return report
        learned = ToolProfile(name="learned", tools=names)
        report["learned_listed_tools"] = sum(
            1 for provider in self.registry.get_all_providers()
            for tool in provider.get_capabilities()
            if tool.name not in HUMAN_ONLY_TOOLS
            and learned.allows(provider.get_identity(), tool.module_id, tool.name)
        )
        return report


def _dump(tool: Any) -> str:
    if hasattr(tool, "model_dump_json"):
        return tool.model_dump_json(by_alias=True, exclude_none=True)
    return json.dumps(tool, ensure_ascii=False, separators=(",", ":"))


def _tokens(chars: int) -> int:
    return round(chars / 4)


def _tips(profile: str, listed: int) -> list[str]:
    tips = []
    if profile != "core":
        tips.append(
            f"Profile '{profile}' lists {listed} tools. Call {SET_TOOL_PROFILE_TOOL} with profile 'core' "
            "for this session, or set MCP_REVIT_TOOL_PROFILE=core and restart; search_tools still finds hidden tools."
        )
    tips += [
        "Clients with tool search can defer this server and keep the always_loaded set "
        "(docs/deferred-tool-loading.md).",
        "Take one snapshot_take, then answer multi-element questions with snapshot_compute.",
        "On list reads pass limit, count_only or response_options.fields; in snapshot_compute end with select and limit.",
    ]
    return tips


def _hidden_note(name: str, current: str, profiles: list[str]) -> str:
    if profiles:
        return (
            f"'{name}' is hidden by profile '{current}' and refused if called. Call {SET_TOOL_PROFILE_TOOL} "
            f"with profile '{profiles[0]}' for this session (a wider profile needs {PROFILE_SWITCH_ENV}=1), "
            f"or set MCP_REVIT_TOOL_PROFILE={profiles[0]} and restart the server. "
            f"Profiles that show it: {', '.join(profiles)}."
        )
    return (
        f"'{name}' is hidden by profile '{current}' and refused if called. No built-in profile shows it; "
        "it needs a custom profile file that includes it."
    )


def _score(tokens: list[str], tool: Any) -> int:
    name = tool.name.lower()
    name_parts = set(name.split("_"))
    desc = tool.description.lower()
    desc_words = set(_words(desc))
    ann = tool.annotations
    flags: set[str] = set()
    if ann is not None:
        if ann.readOnlyHint:
            flags.update({"readonly", "read"})
        else:
            flags.update({"write", "mutating", "modify"})
        if ann.destructiveHint:
            flags.add("destructive")
    score = 0
    joined = "_".join(tokens)
    if joined == name:
        score += 100
    elif joined and joined in name:
        score += 20
    for tok in tokens:
        if tok in name_parts:
            score += 10
        elif tok in name:
            score += 6
        if tok in desc_words:
            score += 3
        elif tok in desc:
            score += 1
        if tok in flags:
            score += 2
    return score
