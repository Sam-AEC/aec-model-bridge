<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | **简体中文** | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> 本文为 AI 辅助翻译。内容以英文版 [README](../../README.md) 为准；发现错误或有改进建议，欢迎通过 Pull Request 提交，详见 [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)。

# 一个 MCP 服务器，连接 Revit、Rhino、IFC 和 Speckle

**AI 助手读取并检查你的 BIM 模型。默认情况下，在你批准计划之前，Revit 模型不会有任何改动。**

面向 AEC 和 BIM 的开源 MCP 服务器 · Revit 2024 – 2027 · Rhino 与 Grasshopper · IFC · Speckle · 331 个工具 · Claude、Codex、Cursor、Copilot 及其他 MCP 客户端

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#支持的软件)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[支持的软件](#支持的软件) | [快速开始](#快速开始) | [示例工作流](#示例工作流) | [工具](../tools-generated.md) | [常见问题](#常见问题) | [下载](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="在 Revit 2026 中，一座 30 层的扭转玻璃塔楼在 Snowdon Towers 示例模型旁逐层建成，随后环绕展示。" width="420"></a>

<sub>Dev 模式，Revit 2026.5：通过 <code>revit_execute_python</code> 放置 30 层的楼板、核心筒、柱和幕墙。每一帧都由 Revit 渲染。[观看 MP4](../images/readme/revit-tower.mp4)。</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="实时 Revit 2026：一个人在面板中批准包含两个操作的计划，Revit 写入两个值，按一次 Ctrl+Z 即可撤销该计划。" width="800"></a>

<sub>Revit 2026.5 的屏幕录制，使用 Autodesk Snowdon Towers 示例模型，除剪切外未作编辑。[观看 MP4](../images/readme/revit-live.mp4)。</sub>

</div>

AEC Model Bridge 是面向建筑、工程和施工软件的开源 MCP 服务器（Model Context Protocol）。一个本地服务器为 Claude、Codex、Cursor、GitHub Copilot 及其他 MCP 客户端提供用于 Autodesk Revit、Rhino 与 Grasshopper、IFC 文件和 Speckle 的工具。Navisworks 仍在开发中。

- **读取立即执行。** 警告、构件、参数、图纸、视图、IFC 结构和属性。
- **写入等你批准。** 助手用 `plan_actions` 起草计划。你在 Revit 面板中审阅。只有在你批准之后，`execute_plan` 才会应用它。
- **每个已执行的计划都会留下一个凭证文件**，可据此生成还原计划，还原计划同样由你批准。
- **这台机器上没有 Revit？** IFC 审查和 mock 模式无需 Revit 即可运行。[60 秒内试用](#快速开始)。

它面向 BIM 协调人员、BIM 经理和计算设计师：让助手检查模型质量并准备修复方案，每一项变更都由人批准。你不需要编写脚本。

## 支持的软件

| 软件 | 助手可以做什么 | 状态 |
| --- | --- | --- |
| Autodesk Revit 2024 至 2027 | 读取已打开的模型。通过已批准的计划编辑构件、参数、视图、图纸和明细表。 | 可用。原生 C# 插件，Windows。 |
| IFC 文件（IfcOpenShell） | 读取结构和属性，查询构件，校验模式。 | 可用。无需 Revit 即可运行。只读。 |
| Rhino 与 Grasshopper | 几何体、图层、材质、布尔运算。 | 可用。需要位于 `localhost:3004` 的 Rhino 桥接插件。 |
| Speckle | 项目、模型、版本、发送与接收。 | 可用。需要 Speckle 客户端 ID。 |
| Navisworks Manage | 模型树、视点、碰撞测试。 | 开发中。工具已注册；插件尚未完成。 |
| Power BI | 基于导出的 QA 数据生成仪表板。 | 开发中。提供程序尚未在 hub 中注册。 |
| Excel 与 SQLite | 以 `.xlsx` 和 `.db` 文件形式输出报告和导出内容。 | 以导出方式可用。 |

AI 客户端：已提供 Claude Desktop、搭配 GitHub Copilot 的 VS Code、Cursor 和 Codex 的设置文档。其他能够启动本地 stdio 服务器的 MCP 客户端应当也能使用（[兼容性说明](../compatibility.md)）。产品名称和徽标归其各自所有者所有。

<a id="status-and-limits"></a>
**状态与限制。** 这是预发布版本。请先在项目副本上试用：批准计划会修改已打开的模型。

- 已实机验证：Revit 2024 中有限的只读检查（[报告](../revit-addin-live-validation-2026-10-14.md)）。
- 未实机验证：写入、回滚、恢复、Revit 2025 至 2027、Rhino 和 Navisworks。CI 会为全部四个 Revit 年份编译插件，但不会启动 Revit。参见[发布检查清单](../release-checklist.md)。
- 本页面跟随开发分支。最新发布版本可能有所不同。

## 快速开始

**60 秒内上手，无需 Revit（mock 模式）**

1. 安装 [uv](https://docs.astral.sh/uv/getting-started/installation/)。
2. 用“手动设置”下的 JSON 把服务器添加到你的客户端，并设置 `"MCP_REVIT_MODE": "mock"`。下面的一键按钮使用 `bridge` 模式，该模式需要 Revit。
3. 重启客户端，让它列出工具，然后读取当前文档。mock 模式返回生成的示例数据，绝不会返回你的模型。

**一键安装**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

这些按钮只需要 uv。使用 Claude Desktop 时，请打开最新发布版本中的 `.mcpb` 文件。除非你另行指定，工作区为 `~/Documents/AEC Model Bridge`。

**手动设置**

将以下内容添加到 `claude_desktop_config.json`。Codex、Cursor、VS Code 和其他 MCP 客户端以各自的格式使用相同的值（[客户端配置](../clients.md)）。两个目录变量是可选的。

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

**实时 Revit**

实时操作 Revit 需要 Windows、已授权的 Revit 2024 至 2027 以及插件。从[最新发布版本](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)下载 `AECModelBridge-Setup-<version>.exe`，运行它，选择你的 Revit 版本并重启 Revit。它会安装插件和内置的 Python 服务器，还可以设置 Claude Desktop 和 VS Code。之后 Revit 会显示 `AEC Bridge` 功能区选项卡，其中包含审批面板。

[安装指南](../install.md)涵盖从源码构建、按年份的安装包、用 `MCP_REVIT_HOST_VERSION` 固定某个 Revit 年份、桥接健康检查以及故障排查。

## 示例工作流

| 工作流 | 示例请求 | 使用的工具 |
| --- | --- | --- |
| 模型审查 | "列出当前文档的警告并找出受影响的构件。" | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| 参数更新 | "查找 Level 02 上的墙，并提议批量更新 Comments。" | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| 出图 | "根据这个 CSV 创建图纸并放置视图。" | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| IFC 审查 | "显示这个 IFC 文件的楼层，并报告模式校验问题。" | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

先是一条用于 Revit 的入门提示词，然后是一次经过审批的参数修正：

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

然后试试修正参数，请将标高和值替换为你项目中的实际内容：

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

[提示词库](../prompts/README.md)中还有更多示例。快照 QA/QC 和报告模块需要已保存的快照：请始终传入 `snapshot_id`。

### 工具一览

| 领域 | 工具数 | 功能 |
| --- | --- | --- |
| Revit | 112 | 读取模型，编辑构件、参数、视图、图纸、明细表，导出，工作共享 |
| 审批 | 6 | 规划、审阅、批准、执行并回滚变更；显示工作区策略 |
| 模块 | 130 | 快照检查、参数网格、QA/QC 检查、配方、报告、选择集 |
| Rhino 与 Grasshopper | 19 | 几何体、图层、材质、布尔运算 |
| Speckle | 17 | 项目、模型、版本、发送与接收 |
| Navisworks | 15 | 模型树、视点、碰撞测试（开发中） |
| IFC | 7 | 无需 Revit 即可读取 IFC 文件 |
| 图谱、快照、导出、作业 | 25 | 图谱审计、快照差异比对、SQLite 导出、后台作业 |

默认配置下共列出 331 个工具（在 mock 模式下统计自当前服务器）。[工具参考](../tools-generated.md)列出了所有工具。每个工具都带有 MCP 注解（`readOnlyHint`、`destructiveHint`），客户端据此区分读取和写入。

对于工具目录未覆盖的需求，`revit_invoke_method` 和 `revit_execute_python` 可以用 Revit 进程的权限访问公开的 Revit API。请仅配合你信任的客户端和提示词使用。

## 工作原理

MCP 客户端与一个 Python hub 通信，hub 将每次调用转发给拥有该工具的提供程序。面向桌面应用的提供程序通过 localhost 与应用内的插件通信。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="架构：MCP 客户端调用 Python hub，hub 将调用转发给 Revit、Rhino、Navisworks、IFC 和 Speckle 提供程序。" width="900">
  </picture>
</p>

### 审批如何运作

- **你会用到的两种模式。** `look_only` 允许助手读取，并拒绝所有会修改模型的工具。`ask_first`（默认模式，也写作 `required`）允许助手起草变更，但在有人批准之前什么都不会运行。`auto` 会关闭这项检查，仅用于受控的流水线（`MCP_REVIT_APPROVAL_MODE=auto`）。
- **只有人可以批准。** 批准、拒绝和回滚计划的操作不向 AI 客户端提供。请在 Revit 面板中批准，或使用 `aec-model-bridge-approve` 命令。
- **没有任何变更会自行应用。** 一项变更只运行一次，并且只有在它与已批准计划中的已批准操作一致时才会运行。
- **撤销与还原。** 参数和模型编辑类操作在命名的 Revit 事务中运行，因此 Ctrl+Z 可以撤销它们。保存、同步、脚本和文件输出不在此范围内。助手可以根据已执行计划的凭证，用 `plan_revert` 起草还原计划。目前没有任何撤销或还原路径在真实的 Revit 会话中得到验证（UNVERIFIED）。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="审批流程：助手起草计划，人在面板或命令行中批准，hub 只运行已批准的操作。" width="900">
  </picture>
</p>

详情：[审批生命周期](../adr/0008-approval-gate-lifecycle.md)、[凭证包与还原计划](../proof-and-revert.md)以及[面板中的计划审阅](../security.md#plan-review-in-the-panel)。

## 安全

- Revit 桥接仅监听 localhost。
- 服务器仅在 `MCP_REVIT_ALLOWED_DIRECTORIES` 内读写。
- 除非你关闭审批，否则会修改模型的工具都需要已批准的计划。
- 审批会记录渠道（面板或命令行）和你的操作系统账户。它无法证明是谁在键入，因此不要让 AI 客户端在你用来批准的账户上获得 shell。
- 工具调用会写入审计日志，并对机密信息脱敏。

详情见 [docs/security.md](../security.md) 和[隐私说明](../privacy.md)。如需报告漏洞，请遵循 [SECURITY.md](../../.github/SECURITY.md)。

## 常见问题

### AEC Model Bridge 是什么？

面向 BIM 软件的开源 MCP 服务器。Model Context Protocol（MCP）是一项开放标准，让 AI 助手能够调用其他软件中的工具。本服务器将 Revit、Rhino、IFC 和 Speckle 的操作发布为工具，Revit 的工具由原生插件在 Revit 内运行。

### 有适用于 Rhino、Grasshopper、IFC、Speckle 或 Navisworks 的 MCP 服务器吗？

有，就是这一个。驱动 Revit 的同一个服务器还包含 Rhino 与 Grasshopper 工具、IFC 读取器和 Speckle 工具。Navisworks 工具已注册，但 Navisworks 插件尚未完成。参见[支持的软件](#支持的软件)。

### 哪些 AI 助手可以使用？

任何能够启动本地 stdio 服务器的 MCP 客户端。已提供 Claude Desktop、搭配 GitHub Copilot 的 VS Code、Cursor 和 Codex 的设置文档。Windsurf、Cline、Roo Code、Continue、Zed、Claude Code 和 Gemini CLI 应当也能使用，但尚未测试（[兼容性说明](../compatibility.md)）。

### AI 会未经询问就修改我的模型吗？

默认模式下不会。修改模型的工具会被阻止，直到有人批准计划。如果设置 `MCP_REVIT_APPROVAL_MODE=auto`，则会跳过审批。参见[审批如何运作](#审批如何运作)。

### 它会把我的模型发送到云端吗？

服务器、插件和桥接都在你的机器上运行。工具结果会发送给你的客户端背后的模型提供方。Speckle 等云端提供程序只有在你配置之后才会运行。

### 没有 Revit 可以使用吗？

可以，适用于 IFC 文件：IFC 提供程序读取结构和属性，查询构件并校验模式。它不会编辑 IFC 文件。mock 模式同样无需 Revit 即可运行，并返回示例数据。实时操作 Revit 需要 Revit 2024 至 2027 和插件。

### 可以与 Autodesk 的 Revit MCP 服务器并行运行吗？

在同一个客户端中同时使用两者尚未验证（UNVERIFIED）。[此页面](../run-beside-autodesk-revit-mcp.md)列出了工具名称前缀和双服务器配置。

### 它是免费的吗？

是的。它是开源软件，采用 GPL-3.0-or-later 并附 Revit Linking Exception。也可获取商业许可证（[许可说明](../../LICENSING.md)）。Revit、Navisworks 和 Rhino 是独立的产品，需要你自行获得授权。

## 文档

- [安装指南](../install.md)、[配置参考](../configuration-reference.md)和[故障排查](../troubleshooting.md)
- [工具参考](../tools-generated.md)和[提示词库](../prompts/README.md)
- [架构](../adr/0001-multi-provider-architecture.md)和[模块编写](../module-authoring.md)
- [安全](../security.md)和[隐私](../privacy.md)
- [版本管理](../versioning.md)、[更新日志](../../CHANGELOG.md)和[发布检查清单](../release-checklist.md)
- [贡献指南](../../.github/CONTRIBUTING.md)、[开发工作流](../dev-workflow.md)和[行为准则](../../.github/CODE_OF_CONDUCT.md)
- 面向 AI 智能体：[llms.txt](../../llms.txt) 和 [AGENTS.md](../../AGENTS.md)

## 项目与许可证

基于 [Model Context Protocol](https://modelcontextprotocol.io) Python SDK、[IfcOpenShell](https://ifcopenshell.org)、[specklepy](https://github.com/specklesystems/specklepy)、[IronPython](https://ironpython.net) 等构建。本项目独立于此处提到的任何项目或厂商，也未获得其背书。许可证文本和完整的软件包列表见 [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md)。

感谢 [Yuhan Jiang](https://github.com/jyh100) 贡献 Hermes Desktop 工具子集（[#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)），也感谢[贡献者页面](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors)上的每一位。

由 [A. Sam Mohammad](https://github.com/Sam-AEC) 维护。
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later 并附 Revit Linking Exception，或商业许可证](../../LICENSING.md)。

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
