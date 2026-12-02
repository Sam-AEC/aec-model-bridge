"""Static MCP profiles hide discovery and refuse dispatch without weakening approval."""
from __future__ import annotations

import asyncio
import json
from types import SimpleNamespace

import pytest

from revit_mcp_server import mcp_server
from revit_mcp_server.module_registry import ModuleRegistry
from revit_mcp_server.providers.approval_provider import ApprovalProvider
from revit_mcp_server.providers.base import AECProvider, ProviderTool
from revit_mcp_server.providers.module_provider import ModuleProvider
from revit_mcp_server.providers.registry import ProviderRegistry
from revit_mcp_server.providers.revit import RevitProvider
from revit_mcp_server.providers.revit_jobs import RevitJobProvider
from revit_mcp_server.jobs import JobManager
from revit_mcp_server.security.approval import HUMAN_ONLY_TOOLS
from revit_mcp_server.security.dispatch import gate_before, run_gated_tool
from revit_mcp_server.security import policy as pol
from revit_mcp_server.security import tiers
from revit_mcp_server.security.workspace import WorkspaceMonitor
from revit_mcp_server.registry_factory import build_registry
from revit_mcp_server.tool_profiles import (
    CORE_TOOLS, PROFILE_SWITCH_ENV, SET_TOOL_PROFILE_TOOL, ToolProfile, ToolProfileBlocked,
    load_tool_profile, profile_exposes_more, wider_switch_allowed,
)


def tool(name, module_id=None, mutating=False):
    return ProviderTool(name=name, module_id=module_id, description="test",
                        inputSchema={"type": "object"}, is_mutating=mutating)


class FakeProvider(AECProvider):
    def __init__(self, identity, tools):
        self.identity, self.tools, self.calls = identity, tools, []

    def get_identity(self):
        return self.identity

    def get_capabilities(self):
        return self.tools

    async def execute_tool(self, name, arguments):
        self.calls.append(name)
        return {"ok": True}

    async def check_health(self):
        return {"status": "healthy"}

    async def shutdown(self):
        pass


def registry_with(*providers):
    registry = ProviderRegistry()
    for provider in providers:
        registry.register(provider)
    return registry


def test_default_full_preserves_discovery_and_dispatch(monkeypatch):
    provider = FakeProvider("rhino", [tool("odd_alias", "revit_mep", True)])
    registry = registry_with(provider)
    registry.freeze_tool_profile(load_tool_profile({}))
    assert [t.name for t in registry.get_all_tools()] == ["odd_alias"]
    assert registry.lookup_tool_provider("odd_alias") is provider
    assert registry.lookup_tool("odd_alias").is_mutating
    monkeypatch.setattr(mcp_server, "registry", registry)
    assert [t.name for t in asyncio.run(mcp_server.list_tools())] == ["odd_alias"]


def test_daily_matches_provider_and_manifest_ids_not_tool_prefixes():
    registry = registry_with(
        FakeProvider("module", [tool("unrelated_alias", "revit_mep"),
                                tool("rhino_named_but_retained", "revit_docs"),
                                tool("custom_ifc_alias", "revit_ifc")]),
        FakeProvider("speckle_cloud", [tool("unprefixed_cloud")]),
        FakeProvider("revit", [tool("revit_execute_python", mutating=True)]),
    )
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "daily"}))
    assert {t.name for t in registry.get_all_tools()} == {"rhino_named_but_retained", "revit_execute_python"}
    with pytest.raises(ToolProfileBlocked, match="profile 'daily'"):
        registry.lookup_tool("unrelated_alias")


def test_custom_globs_match_either_identity_and_exclusion_wins(tmp_path):
    path = tmp_path / "profile.json"
    path.write_text(json.dumps({"include": ["revit", "revit_d*"], "exclude": ["revit_docs"]}))
    registry = registry_with(
        FakeProvider("revit", [tool("native")]),
        FakeProvider("module", [tool("doc_alias", "revit_docs"), tool("detail_alias", "revit_details"),
                                tool("param_alias", "revit_params")]),
    )
    registry.freeze_tool_profile(load_tool_profile({
        "MCP_REVIT_TOOL_PROFILE": "custom", "MCP_REVIT_TOOL_PROFILE_FILE": str(path)}))
    assert {t.name for t in registry.get_all_tools()} == {"native", "detail_alias"}


def test_exclude_only_file_and_daily_builtin_exclusion_win(tmp_path):
    path = tmp_path / "profile.json"
    path.write_text(json.dumps({"exclude": ["revit_docs"]}))
    profile = load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "daily", "MCP_REVIT_TOOL_PROFILE_FILE": str(path)})
    assert profile.allows("module", "revit_params")
    assert not profile.allows("module", "revit_docs")
    assert not profile.allows("module", "revit_mep")


@pytest.mark.parametrize("value", ["", "DAILY", "invalid", " daily "])
def test_invalid_profile_fails(value):
    with pytest.raises(ValueError, match="MCP_REVIT_TOOL_PROFILE"):
        load_tool_profile({"MCP_REVIT_TOOL_PROFILE": value})


def test_custom_requires_file_and_missing_or_empty_files_fail(tmp_path):
    for env in ({"MCP_REVIT_TOOL_PROFILE": "custom"},
                {"MCP_REVIT_TOOL_PROFILE_FILE": ""},
                {"MCP_REVIT_TOOL_PROFILE_FILE": str(tmp_path / "missing.json")}):
        with pytest.raises(ValueError, match="MCP_REVIT_TOOL_PROFILE"):
            load_tool_profile(env)


@pytest.mark.parametrize("content", ["not json", "[]", '{"tools":["revit_get_context"]}',
                                    '{"include":"revit"}', '{"exclude":[1]}',
                                    '{"include":[""]}', '{"include":[" revit"]}',
                                    '{"exclude":null}'])
def test_invalid_files_fail_instead_of_silently_using_full(tmp_path, content):
    path = tmp_path / "profile.json"
    path.write_text(content)
    with pytest.raises(ValueError, match="profile|PROFILE"):
        load_tool_profile({"MCP_REVIT_TOOL_PROFILE_FILE": str(path)})


def test_invalid_settings_fail_before_server_startup(monkeypatch):
    monkeypatch.setenv("MCP_REVIT_TOOL_PROFILE", "invalid")
    monkeypatch.setattr(mcp_server, "build_registry", lambda: pytest.fail("providers constructed before validation"))
    with pytest.raises(ValueError, match="MCP_REVIT_TOOL_PROFILE"):
        asyncio.run(mcp_server.main())


def test_snapshot_does_not_reconsult_file_env_or_provider_capabilities(tmp_path, monkeypatch):
    path = tmp_path / "profile.json"
    path.write_text('{"exclude":["revit_mep"]}')
    monkeypatch.setenv("MCP_REVIT_TOOL_PROFILE", "custom")
    monkeypatch.setenv("MCP_REVIT_TOOL_PROFILE_FILE", str(path))
    provider = FakeProvider("revit", [tool("hidden", "revit_mep"), tool("visible")])
    registry = registry_with(provider)
    registry.freeze_tool_profile(load_tool_profile())
    path.write_text('{}')
    monkeypatch.setenv("MCP_REVIT_TOOL_PROFILE", "full")
    provider.tools.append(tool("late_added"))
    provider.tools[1].is_mutating = True
    assert [t.name for t in registry.get_all_tools()] == ["visible"]
    assert not registry.lookup_tool("visible").is_mutating
    assert registry.lookup_tool("late_added") is None
    with pytest.raises(ToolProfileBlocked):
        registry.lookup_tool_provider("hidden")
    with pytest.raises(RuntimeError, match="static"):
        registry.freeze_tool_profile(ToolProfile())
    with pytest.raises(RuntimeError, match="frozen"):
        registry.register(FakeProvider("late", []))


@pytest.mark.parametrize("run_async", [False, True])
def test_hidden_write_refused_before_claim_execution_or_queue(monkeypatch, run_async):
    provider = FakeProvider("module", [tool("hidden_write", "revit_mep", True)])
    registry = registry_with(provider)
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "daily"}))
    monkeypatch.setattr(mcp_server, "registry", registry)
    monkeypatch.setattr(mcp_server, "approval_provider", SimpleNamespace(
        gate=SimpleNamespace(claim_action=lambda *a: pytest.fail("hidden action claimed"))))
    monkeypatch.setattr(mcp_server, "job_manager", SimpleNamespace(
        submit=lambda *a, **kw: pytest.fail("hidden action queued")))
    result = asyncio.run(mcp_server.call_tool("hidden_write", {"run_async": run_async}))
    assert result.isError
    assert result.structuredContent["error"]["kind"] == "tool_profile_blocked"
    assert "restart" in result.content[0].text
    assert provider.calls == []
    with pytest.raises(ToolProfileBlocked):
        asyncio.run(run_gated_tool(registry, None, "hidden_write", {}))


def test_manifest_discovery_hides_modules_but_retains_required_workflows(tmp_path):
    modules = ModuleRegistry()
    modules.discover_and_load()
    registry = ProviderRegistry()
    provider = ModuleProvider(modules, WorkspaceMonitor([tmp_path]), registry)
    registry.register(provider)
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "daily"}))
    discovery = asyncio.run(provider.execute_tool("module_list_commands", {}))
    ids = {m["id"] for m in discovery["modules"]}
    assert {"revit_sparing", "revit_recipes", "revit_params", "revit_docs", "selection_tools", "revit", "revit_api"} <= ids
    assert "revit_mep" not in ids
    for identity in ids:
        assert not identity.startswith(("rhino", "speckle", "navisworks", "bcf_exchange", "clash_triage", "ifc", "revit_ifc"))


@pytest.mark.parametrize("command", ["revit_create_duct", "revit.create_duct", "revit_create_pipe"])
def test_jobs_cannot_wrap_hidden_native_mep_before_claim(tmp_path, command):
    revit = RevitProvider(workspace=WorkspaceMonitor([tmp_path]))
    jobs = RevitJobProvider(revit, JobManager())
    registry = registry_with(revit, jobs)
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "daily"}))
    gate = SimpleNamespace(claim_action=lambda *a: pytest.fail("hidden job claimed"))
    with pytest.raises(ToolProfileBlocked):
        gate_before(registry, gate, "revit_run_job", {"command": command})
    with pytest.raises(ToolProfileBlocked):
        jobs._resolve({"command": command})


@pytest.mark.parametrize("nested_job", [False, True])
@pytest.mark.parametrize("mixed", [False, True])
def test_existing_plan_hidden_action_is_not_claimed(tmp_path, monkeypatch, nested_job, mixed):
    workspace = WorkspaceMonitor([tmp_path])
    revit = RevitProvider(workspace=workspace)
    jobs = RevitJobProvider(revit, JobManager())
    registry = registry_with(revit, jobs)
    approval = ApprovalProvider(workspace, registry, approval_mode="required")
    registry.register(approval)
    target = "revit_run_job" if nested_job else "revit_create_pipe"
    args = {"command": "revit_create_pipe"} if nested_job else {}
    actions = ([{"tool": "revit_execute_python", "arguments": {"script": "pass", "mode": "write"}}]
               if mixed else [])
    actions.append({"tool": target, "arguments": args})
    plan = approval.gate.create_plan(actions, {})
    approval.gate.update_plan_state(plan["plan_id"], "approved", approver="test", via="cli", expected_hash=plan["plan_hash"])
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "daily"}))
    monkeypatch.setattr(approval.gate, "claim_action", lambda *a: pytest.fail("hidden plan action claimed"))
    with pytest.raises(ToolProfileBlocked, match="profile 'daily'"):
        asyncio.run(approval.execute_tool("execute_plan", {"plan_id": plan["plan_id"]}))
    saved = approval.gate.load_plan(plan["plan_id"])
    assert saved["state"] == "approved"
    assert "executed_at" not in saved
    assert approval.gate.load_proof(plan["plan_id"]) is None
    assert all(action["state"] == "pending" for action in saved["actions"])


def test_custom_jobs_cannot_wrap_hidden_python_provider(tmp_path):
    revit = RevitProvider(workspace=WorkspaceMonitor([tmp_path]))
    jobs = RevitJobProvider(revit, JobManager())
    registry = registry_with(revit, jobs)
    registry.freeze_tool_profile(ToolProfile(name="custom", exclude=("revit",)))
    gate = SimpleNamespace(claim_action=lambda *a: pytest.fail("hidden script job claimed"))
    with pytest.raises(ToolProfileBlocked):
        gate_before(registry, gate, "revit_run_job", {"script": "pass", "mode": "write"})


def test_daily_retains_native_audited_calls_and_write_approval(tmp_path):
    revit = RevitProvider(workspace=WorkspaceMonitor([tmp_path]))
    registry = registry_with(revit)
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "daily"}))
    for name in ("revit_get_context", "revit_execute_python", "revit_get_result"):
        assert registry.lookup_tool(name) is not None
    assert registry.lookup_tool("revit_execute_python").is_mutating
    claimed = []
    gate = SimpleNamespace(claim_action=lambda *a: claimed.append(a) or {"action_id": "test"})
    gate_before(registry, gate, "revit_execute_python", {"script": "pass", "mode": "write"})
    assert claimed


def test_panel_registry_is_unfiltered_even_when_env_requests_daily(tmp_path, monkeypatch):
    monkeypatch.setenv("MCP_REVIT_TOOL_PROFILE", "daily")
    provider = FakeProvider("module", [tool("native_alias", "revit_mep")])
    registry = registry_with(provider)
    assert registry.lookup_tool("native_alias") is not None
    assert registry.is_tool_visible("native_alias")


APPROVAL_TOOLS = {"plan_actions", "execute_plan", "list_pending_plans", "plan_revert", "get_proof_bundle", "policy_show"}


def _approval_names(profile):
    registry = ProviderRegistry()
    registry.register(ApprovalProvider.__new__(ApprovalProvider))
    registry.register(FakeProvider("revit", [tool("native")]))
    registry.freeze_tool_profile(profile)
    return {t.name for t in registry.get_all_tools()}


@pytest.mark.parametrize("profile_name", ["full", "daily", "core"])
def test_approval_tools_are_visible_in_every_builtin_profile(profile_name):
    names = _approval_names(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": profile_name}))
    assert APPROVAL_TOOLS <= names


@pytest.mark.parametrize("profile", [
    {"include": ["revit"]},
    {"include": ["nothing_matches"]},
    {"exclude": ["rhino*"]},
])
def test_custom_profile_files_never_hide_approval_tools(tmp_path, profile):
    path = tmp_path / "profile.json"
    path.write_text(json.dumps(profile))
    names = _approval_names(load_tool_profile({
        "MCP_REVIT_TOOL_PROFILE": "custom", "MCP_REVIT_TOOL_PROFILE_FILE": str(path)}))
    assert APPROVAL_TOOLS <= names


@pytest.mark.parametrize("pattern", ["approval", "appro*", "*"])
def test_custom_profile_exclusion_naming_approval_is_refused_with_clear_error(tmp_path, pattern):
    path = tmp_path / "profile.json"
    path.write_text(json.dumps({"exclude": [pattern]}))
    with pytest.raises(ValueError, match="approval tools cannot be excluded"):
        load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "custom", "MCP_REVIT_TOOL_PROFILE_FILE": str(path)})


def test_approval_provider_is_allowed_even_for_a_hand_built_excluding_profile():
    profile = ToolProfile(name="custom", include=("revit",), exclude=("approval", "*"))
    assert profile.allows("approval")
    assert not profile.allows("rhino")


# ---- core profile: a short allowlist of tool names -----------------------------------

CORE_COUNT = 59  # CORE_TOOLS (50) + six approval tools + search_tools + context_report + revit_set_tool_profile


def test_core_list_is_pinned_and_names_each_tool_once():
    assert len(CORE_TOOLS) == 50 and len(set(CORE_TOOLS)) == 50
    assert not APPROVAL_TOOLS & set(CORE_TOOLS)  # approval tools come from the provider rule


def test_core_exposes_only_its_list_plus_approval_tools(tmp_path):
    registry, *_ = build_registry(WorkspaceMonitor([tmp_path]))
    everything = {t.name for t in registry.get_all_tools()}
    assert set(CORE_TOOLS) <= everything, "CORE_TOOLS names a tool that no longer exists"
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "core"}))
    names = {t.name for t in registry.get_all_tools()} - HUMAN_ONLY_TOOLS  # human-only tools are never listed
    assert names == set(CORE_TOOLS) | APPROVAL_TOOLS | {"search_tools", "context_report", SET_TOOL_PROFILE_TOOL}
    assert len(names) == CORE_COUNT


def test_core_refuses_hidden_tools_at_dispatch_and_says_how_to_switch(tmp_path):
    registry, *_ = build_registry(WorkspaceMonitor([tmp_path]))
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "core"}))
    for hidden in ("revit_delete_element", "revit_create_wall", "qaqc_checker_export_rule_pack", "rhino_health"):
        with pytest.raises(ToolProfileBlocked, match="profile 'core'") as info:
            registry.lookup_tool(hidden)
        assert "MCP_REVIT_TOOL_PROFILE=daily or full" in str(info.value)
        with pytest.raises(ToolProfileBlocked):
            registry.validate_profile_call(hidden, {})
    gate = SimpleNamespace(claim_action=lambda *a: pytest.fail("a hidden write must not be claimed"))
    with pytest.raises(ToolProfileBlocked):
        gate_before(registry, gate, "revit_delete_element", {"element_id": 1})
    for visible in ("revit_execute_python", "revit_set_parameters", "plan_actions", SET_TOOL_PROFILE_TOOL):
        assert registry.lookup_tool(visible) is not None


def test_core_via_mcp_list_tools_and_call_tool(tmp_path, monkeypatch):
    registry, approval, jobs, *_ = build_registry(WorkspaceMonitor([tmp_path]))
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "core"}))
    monkeypatch.setattr(mcp_server, "registry", registry)
    monkeypatch.setattr(mcp_server, "approval_provider", approval)
    monkeypatch.setattr(mcp_server, "job_manager", jobs)
    assert len(asyncio.run(mcp_server.list_tools())) == CORE_COUNT
    out = asyncio.run(mcp_server.call_tool("revit_create_wall", {}))
    assert out.isError and out.structuredContent["error"]["kind"] == "tool_profile_blocked"


def test_core_links_worksets_audit_reads_its_live_dependencies(tmp_path, monkeypatch):
    registry, approval, *_ = build_registry(WorkspaceMonitor([tmp_path]))
    replies = {
        "revit_get_rvt_links": {"links": [
            {"id": 1, "name": "Structure.rvt", "is_loaded": False, "path": "RSN://server/Structure.rvt"}
        ]},
        "revit_get_link_instances": {"instances": []},
        "revit_get_worksets": {"is_workshared": True, "worksets": [{"id": 1, "name": "Workset1"}]},
    }
    calls = []

    async def read_tool(name, arguments):
        calls.append(name)
        return replies[name]

    monkeypatch.setattr(registry.get_provider("revit"), "execute_tool", read_tool)
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "core"}))
    result = asyncio.run(run_gated_tool(registry, approval.gate, "links_worksets_audit_audit", {}))

    assert calls == list(replies)
    assert result["source"] == "live_revit"
    assert result["links_checked"] == 1
    assert result["worksets_checked"] == 1
    assert {finding["rule"] for finding in result["findings"]} == {"link_unloaded", "workset_default_name"}
    assert not any("Could not read" in note for note in result["notes"])


def test_core_file_can_narrow_but_never_hide_approval(tmp_path):
    path = tmp_path / "profile.json"
    path.write_text(json.dumps({"include": ["revit"]}))
    registry, *_ = build_registry(WorkspaceMonitor([tmp_path]))
    registry.freeze_tool_profile(load_tool_profile({
        "MCP_REVIT_TOOL_PROFILE": "core", "MCP_REVIT_TOOL_PROFILE_FILE": str(path)}))
    names = {t.name for t in registry.get_all_tools()}
    assert APPROVAL_TOOLS <= names and "revit_execute_python" in names
    assert "revit_set_parameters" not in names  # provider 'module' is outside the file's include


def test_server_instructions_carry_the_family_map_and_unchanged_approval_text():
    text = mcp_server.SERVER_INSTRUCTIONS
    for prefix in ("revit_*", "qaqc_checker_*", "snapshot_*", "model_*", "MCP_REVIT_TOOL_PROFILE"):
        assert prefix in text
    assert len(text.splitlines()) == 4  # the approval paragraph, then a 3-line map
    for phrase in (
        "Read-only tools run immediately. Every tool that changes a model requires an approved plan: ",
        "call plan_actions with the proposed changes, then STOP and ask the person to review and approve the plan "
        "themselves, in the Revit panel's Plans view or with the command-line tool `aec-model-bridge-approve`. ",
        "You cannot approve, reject or roll back a plan, and must not try to work around that. ",
        "Only after the person tells you the plan is approved, call execute_plan (or pass the plan_id to the write tool "
        "with exactly the arguments that were approved; an approved action runs once). ",
        "Before the first change in a task, call revit_get_context once and read server.plans_required: "
        "false (Dev mode or Auto) means call write tools directly, with no plan_actions and no plan_id; "
        "true means the plan steps above apply.",
    ):
        assert phrase in text
    assert len(text) < 2400


@pytest.mark.parametrize("profile", ["full", "daily", "core"])
def test_pyrevit_run_tool_is_hidden_until_an_addin_runner_exists(tmp_path, profile):
    run = "pyrevit_bridge_run_pyrevit_script"
    registry, *_ = build_registry(WorkspaceMonitor([tmp_path]))
    assert run in {t.name for t in registry.get_all_tools()}
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": profile}))
    names = {t.name for t in registry.get_all_tools()}
    assert run not in names
    if profile != "core":
        assert "pyrevit_bridge_list_pyrevit_scripts" in names
        assert "pyrevit_bridge_plan_run_pyrevit_script" in names
    with pytest.raises(ToolProfileBlocked):
        registry.lookup_tool(run)


# ---- runtime profile switch (revit_set_tool_profile) ---------------------------------

class RecordingSession:
    def __init__(self):
        self.notifications = []

    async def send_tool_list_changed(self):
        self.notifications.append("notifications/tools/list_changed")


def _wire_mcp(monkeypatch, tmp_path, profile, session=None):
    registry, approval, jobs, *_ = build_registry(WorkspaceMonitor([tmp_path]))
    registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": profile}))
    monkeypatch.setattr(mcp_server, "registry", registry)
    monkeypatch.setattr(mcp_server, "approval_provider", approval)
    monkeypatch.setattr(mcp_server, "job_manager", jobs)
    if session is not None:
        monkeypatch.setattr(mcp_server, "_client_session", lambda: session)
    return registry, approval, jobs


def _listed_names():
    return {t.name for t in asyncio.run(mcp_server.list_tools())}


def _call_set_profile(profile):
    return asyncio.run(mcp_server.call_tool(SET_TOOL_PROFILE_TOOL, {"profile": profile}))


def test_incomparable_profiles_count_as_wider():
    providers = [
        FakeProvider("revit", [tool("revit_get_context")]),
        FakeProvider("speckle", [tool("speckle_foo")]),
    ]
    custom = ToolProfile(name="custom", include=("speckle",))
    core = ToolProfile(name="core", tools=CORE_TOOLS)
    assert profile_exposes_more(custom, core, providers) is True
    assert profile_exposes_more(core, custom, providers) is True


def test_wider_switch_allowed_only_when_env_is_exactly_one(monkeypatch):
    monkeypatch.delenv(PROFILE_SWITCH_ENV, raising=False)
    assert wider_switch_allowed() is False
    monkeypatch.setenv(PROFILE_SWITCH_ENV, "true")
    assert wider_switch_allowed() is False
    monkeypatch.setenv(PROFILE_SWITCH_ENV, "1")
    assert wider_switch_allowed() is True


def test_narrow_profile_switch_is_always_allowed(tmp_path, monkeypatch):
    monkeypatch.delenv(PROFILE_SWITCH_ENV, raising=False)
    session = RecordingSession()
    _wire_mcp(monkeypatch, tmp_path, "daily", session)
    out = _call_set_profile("core")
    text = out[0].text if isinstance(out, list) else out.content[0].text
    assert "core" in text and "previous_profile" in text
    names = _listed_names()
    assert names == set(CORE_TOOLS) | APPROVAL_TOOLS | {"search_tools", "context_report", SET_TOOL_PROFILE_TOOL}
    assert APPROVAL_TOOLS <= names
    assert session.notifications == ["notifications/tools/list_changed"]
    assert "revit_create_wall" not in names


def test_switch_is_refused_over_the_http_transport(tmp_path, monkeypatch):
    # One registry serves every HTTP session, so a switch by one client would change the list of all.
    session = RecordingSession()
    _wire_mcp(monkeypatch, tmp_path, "daily", session)
    monkeypatch.setattr(mcp_server, "http_mode", True)
    before = _listed_names()
    out = _call_set_profile("core")
    text = out[0].text if isinstance(out, list) else out.content[0].text
    assert "not available over the HTTP transport" in text
    assert session.notifications == []
    assert _listed_names() == before


def test_same_profile_switch_is_a_no_op(tmp_path, monkeypatch):
    session = RecordingSession()
    _wire_mcp(monkeypatch, tmp_path, "core", session)
    before = _listed_names()
    out = _call_set_profile("core")
    text = (out[0].text if isinstance(out, list) else out.content[0].text).replace(" ", "")
    assert '"changed":false' in text and '"profile":"core"' in text
    assert session.notifications == []
    assert _listed_names() == before


def test_narrow_switch_works_when_export_tier_is_off(tmp_path, monkeypatch):
    monkeypatch.delenv(PROFILE_SWITCH_ENV, raising=False)
    monkeypatch.delenv(pol.POLICY_ENV, raising=False)
    monkeypatch.delenv(pol.MACHINE_POLICY_ENV, raising=False)
    (tmp_path / "policy.yaml").write_text("blocked_tiers: [export]\n", encoding="utf-8")
    session = RecordingSession()
    registry, *_ = _wire_mcp(monkeypatch, tmp_path, "daily", session)
    switch = registry.lookup_tool(SET_TOOL_PROFILE_TOOL)
    pid = registry.lookup_tool_provider(SET_TOOL_PROFILE_TOOL).get_identity()
    assert tiers.tier_of(SET_TOOL_PROFILE_TOOL, switch, pid) == "read"
    assert SET_TOOL_PROFILE_TOOL in _listed_names()
    out = _call_set_profile("core")
    text = out[0].text if isinstance(out, list) else out.content[0].text
    assert "core" in text
    names = _listed_names()
    assert SET_TOOL_PROFILE_TOOL in names
    assert "snapshot_take" not in names
    blocked = asyncio.run(mcp_server.call_tool("snapshot_take", {}))
    assert blocked.isError and blocked.structuredContent["error"]["kind"] == "policy_refused"
    assert session.notifications == ["notifications/tools/list_changed"]


def test_widen_without_env_is_refused_and_list_is_unchanged(tmp_path, monkeypatch):
    monkeypatch.delenv(PROFILE_SWITCH_ENV, raising=False)
    session = RecordingSession()
    registry, *_ = _wire_mcp(monkeypatch, tmp_path, "core", session)
    before = _listed_names()
    out = _call_set_profile("daily")
    assert out.isError
    assert out.structuredContent["error"]["kind"] == "tool_profile_blocked"
    assert PROFILE_SWITCH_ENV in out.content[0].text
    assert session.notifications == []
    assert _listed_names() == before
    with pytest.raises(ToolProfileBlocked, match=SET_TOOL_PROFILE_TOOL):
        registry.lookup_tool("revit_create_wall")


def test_widen_core_to_daily_with_env_sends_list_changed_and_lists_daily(tmp_path, monkeypatch):
    monkeypatch.setenv(PROFILE_SWITCH_ENV, "1")
    session = RecordingSession()
    registry, approval, *_ = _wire_mcp(monkeypatch, tmp_path, "core", session)
    expected_daily, *_ = build_registry(WorkspaceMonitor([tmp_path]))
    expected_daily.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": "daily"}))
    expected = {t.name for t in expected_daily.get_all_tools()} - HUMAN_ONLY_TOOLS

    out = _call_set_profile("daily")
    text = out[0].text if isinstance(out, list) else out.content[0].text
    assert '"profile":"daily"' in text.replace(" ", "")
    names = _listed_names()
    assert names == expected
    assert APPROVAL_TOOLS <= names
    assert "revit_create_wall" in names
    assert SET_TOOL_PROFILE_TOOL in names
    assert session.notifications == ["notifications/tools/list_changed"]
    claimed = []
    gate = SimpleNamespace(claim_action=lambda *a: claimed.append(a) or {"action_id": "test"})
    gate_before(registry, gate, "revit_create_wall", {})
    assert claimed
    blocked = asyncio.run(mcp_server.call_tool("revit_create_wall", {}))
    assert blocked.isError and blocked.structuredContent["error"]["kind"] == "approval_blocked"


def test_set_tool_profile_is_listed_in_every_builtin_profile(tmp_path):
    for profile_name in ("full", "daily", "core"):
        registry, *_ = build_registry(WorkspaceMonitor([tmp_path]))
        registry.freeze_tool_profile(load_tool_profile({"MCP_REVIT_TOOL_PROFILE": profile_name}))
        tool = registry.lookup_tool(SET_TOOL_PROFILE_TOOL)
        assert tool is not None and not tool.is_mutating, profile_name
        names = {t.name for t in registry.get_all_tools()}
        assert APPROVAL_TOOLS <= names
