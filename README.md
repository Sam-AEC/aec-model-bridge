<div align="center">

<img src="assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

**English** | [简体中文](docs/i18n/README.zh-CN.md) | [Español](docs/i18n/README.es.md) | [हिन्दी](docs/i18n/README.hi.md) | [العربية](docs/i18n/README.ar.md) | [Português (BR)](docs/i18n/README.pt-BR.md) | [Русский](docs/i18n/README.ru.md) | [日本語](docs/i18n/README.ja.md) | [Deutsch](docs/i18n/README.de.md) | [Français](docs/i18n/README.fr.md) | [Bahasa Indonesia](docs/i18n/README.id.md) | [Türkçe](docs/i18n/README.tr.md) | [한국어](docs/i18n/README.ko.md) | [Tiếng Việt](docs/i18n/README.vi.md) | [Italiano](docs/i18n/README.it.md) | [Polski](docs/i18n/README.pl.md) | [繁體中文](docs/i18n/README.zh-TW.md)

# One MCP server for Revit, Rhino, IFC and Speckle

**AI assistants read and check your BIM models. By default, nothing in your Revit model changes until you approve a plan.**

Open-source MCP server for AEC and BIM · Revit 2024 – 2027 · Rhino and Grasshopper · IFC · Speckle · 331 tools · Claude, Codex, Cursor, Copilot and other MCP clients

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#supported-software)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Supported software](#supported-software) | [Get started](#quick-start) | [Example workflows](#example-workflows) | [Tools](docs/tools-generated.md) | [FAQ](#faq) | [Download](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="docs/images/readme/revit-tower.mp4"><img src="docs/images/readme/revit-tower.gif" alt="A 30-storey twisting glass tower built floor by floor in Revit 2026 beside the Snowdon Towers sample, then orbited." width="420"></a>

<sub>Dev mode, Revit 2026.5: 30 floors of slabs, core, columns and curtain wall placed through <code>revit_execute_python</code>. Every frame was rendered by Revit. [Watch the MP4](docs/images/readme/revit-tower.mp4).</sub>

<a href="docs/images/readme/revit-live.mp4"><img src="docs/images/readme/revit-live.gif" alt="Live Revit 2026: a person approves a two-action plan in the panel, Revit writes both values, and one Ctrl+Z undoes the plan." width="800"></a>

<sub>Screen recording of Revit 2026.5 on the Autodesk Snowdon Towers sample, not edited beyond cuts. [Watch the MP4](docs/images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge is an open-source MCP server (Model Context Protocol) for
architecture, engineering and construction software. One local server gives
Claude, Codex, Cursor, GitHub Copilot and other MCP clients tools for Autodesk
Revit, Rhino and Grasshopper, IFC files and Speckle. Navisworks is in progress.

- **Reads run straight away.** Warnings, elements, parameters, sheets, views,
  IFC structure and properties.
- **Writes wait for you.** The assistant drafts a plan with `plan_actions`. You
  review it in the Revit panel. `execute_plan` applies it only after you approve.
- **Every executed plan leaves a proof file** that can seed a revert plan, which
  you approve the same way.
- **No Revit here?** IFC review and mock mode run without it.
  [Try it in 60 seconds](#quick-start).

It is for BIM coordinators, BIM managers and computational designers who want an
assistant to check model quality and prepare fixes while a person approves every
change. You do not need to write scripts.

## Supported software

| Software | What an assistant can do | Status |
| --- | --- | --- |
| Autodesk Revit 2024 to 2027 | Read the open model. Edit elements, parameters, views, sheets and schedules through approved plans. | Available. Native C# add-in, Windows. |
| IFC files (IfcOpenShell) | Read structure and properties, query elements, validate the schema. | Available. Runs without Revit. Read-only. |
| Rhino and Grasshopper | Geometry, layers, materials, boolean operations. | Available. Needs the Rhino bridge add-in on `localhost:3004`. |
| Speckle | Projects, models, versions, send and receive. | Available. Needs a Speckle client ID. |
| Navisworks Manage | Model tree, viewpoints, clash tests. | In progress. Tools are registered; the add-in is not finished. |
| Power BI | Dashboards from exported QA data. | In progress. The provider is not registered in the hub. |
| Excel and SQLite | Reports and exports as `.xlsx` and `.db` files. | Available as export. |

AI clients: setup is documented for Claude Desktop, VS Code with GitHub Copilot,
Cursor and Codex. Other MCP clients that start a local stdio server should work
([compatibility](docs/compatibility.md)). Product names and logos belong to
their owners.

<a id="status-and-limits"></a>
**Status and limits.** This is a pre-release. Try it on a copy of a project
first: approving a plan changes the open model.

- Verified live: bounded read-only checks in Revit 2024
  ([report](docs/revit-addin-live-validation-2026-10-14.md)).
- Not verified live: writes, rollback, recovery, Revit 2025 to 2027, Rhino and
  Navisworks. CI compiles the add-in for all four Revit years but does not
  start Revit. See the [release checklist](docs/release-checklist.md).
- This page follows the development branch. The latest release may differ.

## Quick start

**In 60 seconds, without Revit (mock mode)**

1. Install [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Add the server to your client with the JSON under Manual setup and set
   `"MCP_REVIT_MODE": "mock"`. The one-click buttons below use `bridge` mode,
   which needs Revit.
3. Restart the client and ask it to list the tools, then read the active
   document. Mock mode returns generated sample data, never your model.

**One-click install**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](docs/install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

The buttons need only uv. For Claude Desktop, open the `.mcpb` file from the
latest release. The workspace is `~/Documents/AEC Model Bridge` unless you set
your own.

**Manual setup**

Add this to `claude_desktop_config.json`. Codex, Cursor, VS Code and other MCP
clients use the same values in their own format
([client configs](docs/clients.md)). The two directory variables are optional.

```json
{
  "mcpServers": {
    "aec-model-bridge": {
      "command": "uvx",
      "args": [
        "--from",
        "git+https://github.com/Sam-AEC/aec-model-bridge#subdirectory=packages/mcp-server-revit",
        "aec-model-bridge"
      ],
      "env": {
        "MCP_REVIT_MODE": "bridge",
        "MCP_REVIT_WORKSPACE_DIR": "C:\\RevitProjects",
        "MCP_REVIT_ALLOWED_DIRECTORIES": "C:\\RevitProjects"
      }
    }
  }
}
```

**Live Revit**

Live Revit work needs Windows, a licensed Revit 2024 to 2027 and the add-in.
Download `AECModelBridge-Setup-<version>.exe` from the
[latest release](https://github.com/Sam-AEC/aec-model-bridge/releases/latest),
run it, pick your Revit versions and restart Revit. It installs the add-in and
the bundled Python server, and can set up Claude Desktop and VS Code. Revit then
shows an `AEC Bridge` ribbon tab with the approval panel.

The [install guide](docs/install.md) covers building from source, per-year
packages, pinning one Revit year with `MCP_REVIT_HOST_VERSION`, the bridge
health check and troubleshooting.

## Example workflows

| Workflow | Example request | Tools used |
| --- | --- | --- |
| Model review | "List the active document's warnings and find affected elements." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Parameter updates | "Find walls on Level 02 and propose a batch update of Comments." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Drawing production | "Create sheets from this CSV and place the views." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| IFC review | "Show this IFC file's storeys and report schema validation issues." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

A first prompt for Revit, then a parameter correction that goes through approval:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Then try a parameter correction, replacing the level and value for your project:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

The [prompt library](docs/prompts/README.md) has more. Snapshot QA/QC and report
modules need a saved snapshot: always pass `snapshot_id`.

### Tools at a glance

| Area | Tools | What they do |
| --- | --- | --- |
| Revit | 112 | Read the model, edit elements, parameters, views, sheets, schedules, exports, worksharing |
| Approval | 6 | Plan, review, approve, execute and roll back changes; show the workspace policy |
| Modules | 130 | Snapshot inspection, parameter grids, QA/QC checks, recipes, reports, selections |
| Rhino and Grasshopper | 19 | Geometry, layers, materials, boolean operations |
| Speckle | 17 | Projects, models, versions, send and receive |
| Navisworks | 15 | Model tree, viewpoints, clash tests (in progress) |
| IFC | 7 | Read IFC files without Revit |
| Graph, snapshots, exports, jobs | 25 | Graph audits, snapshot diffs, SQLite export, background jobs |

331 tools are listed in the default setup (counted from the current server in
mock mode). The [tool reference](docs/tools-generated.md) lists every tool.
Each tool carries MCP annotations (`readOnlyHint`, `destructiveHint`), so
clients can tell reads from writes.

For anything the catalog does not cover, `revit_invoke_method` and
`revit_execute_python` reach the public Revit API with the permissions of the
Revit process. Use them only with clients and prompts you trust.

## How it works

The MCP client talks to one Python hub, which routes each call to the provider
that owns the tool. Desktop providers talk to an add-in inside the app over
localhost.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/architecture-dark.png">
    <img src="docs/images/architecture-light.png" alt="Architecture: an MCP client calls the Python hub, which routes to the Revit, Rhino, Navisworks, IFC and Speckle providers." width="900">
  </picture>
</p>

### How approval works

- **Two modes you will use.** `look_only` lets the assistant read and refuses
  every tool that changes the model. `ask_first` (the default, also written
  `required`) lets it draft changes, but nothing runs until a person approves.
  `auto` switches the check off, for controlled pipelines only
  (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Only a person approves.** Approving, rejecting and rolling back plans are
  not offered to AI clients. Approve in the Revit panel or with the
  `aec-model-bridge-approve` command.
- **Nothing applies on its own.** A change runs once, and only if it matches an
  approved action of an approved plan.
- **Undo and revert.** Parameter and model-edit actions run in named Revit
  transactions, so Ctrl+Z undoes them. Save, sync, scripts and file output are
  not covered. The assistant can draft a revert plan with `plan_revert` from the
  proof of an executed plan. No undo or revert path is verified in a live Revit
  session (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/approval-flow-dark.png">
    <img src="docs/images/approval-flow-light.png" alt="Approval flow: the assistant drafts a plan, a person approves it in the panel or the command line, and the hub runs only the approved actions." width="900">
  </picture>
</p>

Details: [approval lifecycle](docs/adr/0008-approval-gate-lifecycle.md),
[proof bundles and revert plans](docs/proof-and-revert.md) and
[plan review in the panel](docs/security.md#plan-review-in-the-panel).

## Security

- The Revit bridge listens on localhost only.
- The server reads and writes only inside `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Mutating tools need an approved plan unless you turn approval off.
- Approval records the channel (panel or command line) and your operating-system
  account. It does not prove who is typing, so do not give an AI client a shell
  on the account you approve with.
- Tool calls go to an audit log, and secrets are redacted.

Details: [docs/security.md](docs/security.md) and [privacy](docs/privacy.md). To
report a vulnerability, follow [SECURITY.md](.github/SECURITY.md).

## FAQ

### What is AEC Model Bridge?

An open-source MCP server for BIM software. The Model Context Protocol (MCP) is
an open standard that lets AI assistants call tools in other software. This
server publishes Revit, Rhino, IFC and Speckle operations as tools, and a native
add-in runs the Revit ones inside Revit.

### Is there an MCP server for Rhino, Grasshopper, IFC, Speckle or Navisworks?

Yes, this one. The same server that drives Revit also has Rhino and Grasshopper
tools, an IFC reader and Speckle tools. Navisworks tools are registered, but the
Navisworks add-in is not finished. See [supported software](#supported-software).

### Which AI assistants work with it?

Any MCP client that can start a local stdio server. Setup is documented for
Claude Desktop, VS Code with GitHub Copilot, Cursor and Codex. Windsurf, Cline,
Roo Code, Continue, Zed, Claude Code and Gemini CLI should work but are
untested ([compatibility](docs/compatibility.md)).

### Can the AI change my model without asking?

Not in the default mode. Tools that change the model are blocked until a person
approves a plan. With `MCP_REVIT_APPROVAL_MODE=auto`, approval is skipped. See
[How approval works](#how-approval-works).

### Does it send my model to the cloud?

The server, add-in and bridge run on your machine. Tool results go to the model
provider behind your client. Cloud providers such as Speckle run only when you
configure them.

### Can I use it without Revit?

Yes, for IFC files: the IFC provider reads structure and properties, queries
elements and validates the schema. It does not edit IFC files. Mock mode also
runs without Revit and returns sample data. Live Revit work needs Revit 2024 to
2027 and the add-in.

### Can I run it beside Autodesk's Revit MCP server?

Using both in one client is UNVERIFIED.
[This page](docs/run-beside-autodesk-revit-mcp.md) lists the tool name prefixes
and a two-server configuration.

### Is it free?

Yes. It is open source under GPL-3.0-or-later with the Revit Linking Exception.
A commercial licence is available ([licensing](LICENSING.md)). Revit, Navisworks
and Rhino are separate products that you license yourself.

## Documentation

- [Installation guide](docs/install.md), [configuration reference](docs/configuration-reference.md) and [troubleshooting](docs/troubleshooting.md)
- [Tool reference](docs/tools-generated.md) and [prompt library](docs/prompts/README.md)
- [Architecture](docs/adr/0001-multi-provider-architecture.md) and [module authoring](docs/module-authoring.md)
- [Security](docs/security.md) and [privacy](docs/privacy.md)
- [Versioning](docs/versioning.md), [changelog](CHANGELOG.md) and [release checklist](docs/release-checklist.md)
- [Contributing](.github/CONTRIBUTING.md), [development workflow](docs/dev-workflow.md) and [Code of Conduct](.github/CODE_OF_CONDUCT.md)
- For AI agents: [llms.txt](llms.txt) and [AGENTS.md](AGENTS.md)

## Project and license

Built with the [Model Context Protocol](https://modelcontextprotocol.io) Python
SDK, [IfcOpenShell](https://ifcopenshell.org),
[specklepy](https://github.com/specklesystems/specklepy),
[IronPython](https://ironpython.net) and others. Independent of, and not
endorsed by, any project or vendor named here. Licence texts and the full
package list: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Thanks to [Yuhan Jiang](https://github.com/jyh100) for the Hermes Desktop tool subset ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)), and to everyone on the [contributors page](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Maintained by [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later with the Revit Linking Exception, or a commercial license](LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
