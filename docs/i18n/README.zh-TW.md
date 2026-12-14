<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | **繁體中文**

> 本文由 AI 輔助翻譯。內容以英文版 [README](../../README.md) 為準；若發現錯誤或有改進建議，歡迎透過 Pull Request 提出，詳見 [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)。

# 一個 MCP 伺服器，支援 Revit、Rhino、IFC 與 Speckle

**AI 助理讀取並檢查你的 BIM 模型。預設情況下，在你核准計畫之前，Revit 模型不會有任何變更。**

適用於 AEC 與 BIM 的開源 MCP 伺服器 · Revit 2024 – 2027 · Rhino 與 Grasshopper · IFC · Speckle · 331 個工具 · Claude、Codex、Cursor、Copilot 及其他 MCP 用戶端

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#支援的軟體)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[支援的軟體](#支援的軟體) | [開始使用](#快速開始) | [範例工作流程](#範例工作流程) | [工具](../tools-generated.md) | [常見問題](#常見問題) | [下載](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="在 Revit 2026 中，於 Snowdon Towers 範例模型旁逐層建立一座 30 層的扭轉玻璃塔樓，接著環繞檢視。" width="420"></a>

<sub>Dev 模式，Revit 2026.5：透過 <code>revit_execute_python</code> 放置 30 層的樓板、核心筒、柱與帷幕牆。每一格畫面都由 Revit 彩現。[觀看 MP4](../images/readme/revit-tower.mp4)。</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="實機 Revit 2026：使用者在面板中核准一個含兩個動作的計畫，Revit 寫入兩個值，按一次 Ctrl+Z 即可復原整個計畫。" width="800"></a>

<sub>Revit 2026.5 在 Autodesk Snowdon Towers 範例模型上的螢幕錄影，除剪接外未經編輯。[觀看 MP4](../images/readme/revit-live.mp4)。</sub>

</div>

AEC Model Bridge 是適用於建築、工程與營建軟體的開源 MCP（Model Context Protocol）伺服器。一個本機伺服器就能為 Claude、Codex、Cursor、GitHub Copilot 及其他 MCP 用戶端提供 Autodesk Revit、Rhino 與 Grasshopper、IFC 檔案以及 Speckle 的工具。Navisworks 仍在開發中。

- **讀取會立即執行。** 警告、元件、參數、圖紙、視圖、IFC 結構與屬性。
- **寫入會等你決定。** 助理用 `plan_actions` 草擬計畫。你在 Revit 面板中檢視。只有在你核准之後，`execute_plan` 才會套用。
- **每個已執行的計畫都會留下一份證明檔。** 這份檔案可用來產生還原計畫，而還原計畫同樣要由你核准。
- **手邊沒有 Revit？** IFC 檢視與 mock 模式不需要 Revit 即可執行。[60 秒內試用](#快速開始)。

它適合 BIM 協調人員、BIM 經理與運算設計師：由助理檢查模型品質並準備修正，每一項變更都由人核准。你不需要撰寫腳本。

## 支援的軟體

| 軟體 | 助理能做什麼 | 狀態 |
| --- | --- | --- |
| Autodesk Revit 2024 至 2027 | 讀取開啟中的模型。透過已核准的計畫編輯元件、參數、視圖、圖紙與明細表。 | 可使用。原生 C# 增益集，Windows。 |
| IFC 檔案 (IfcOpenShell) | 讀取結構與屬性、查詢元件、驗證結構描述。 | 可使用。不需要 Revit。唯讀。 |
| Rhino 與 Grasshopper | 幾何、圖層、材質、布林運算。 | 可使用。需要位於 `localhost:3004` 的 Rhino 橋接增益集。 |
| Speckle | 專案、模型、版本、傳送與接收。 | 可使用。需要 Speckle 用戶端 ID。 |
| Navisworks Manage | 模型樹、視點、碰撞檢查。 | 開發中。工具已註冊；增益集尚未完成。 |
| Power BI | 以匯出的 QA 資料製作儀表板。 | 開發中。提供者尚未在 hub 中註冊。 |
| Excel 與 SQLite | 以 `.xlsx` 與 `.db` 檔案輸出報告與匯出資料。 | 可作為匯出使用。 |

AI 用戶端：已提供 Claude Desktop、搭配 GitHub Copilot 的 VS Code、Cursor 與 Codex 的設定文件。其他能啟動本機 stdio 伺服器的 MCP 用戶端應該也能使用（[相容性說明](../compatibility.md)）。產品名稱與標誌屬於其各自的擁有者。

<a id="status-and-limits"></a>
**狀態與限制。** 這是預先發行版本。請先在專案的副本上試用：核准計畫會變更開啟中的模型。

- 已實機驗證：Revit 2024 中範圍有限的唯讀檢查（[報告](../revit-addin-live-validation-2026-10-14.md)）。
- 尚未實機驗證：寫入、rollback、復原機制、Revit 2025 至 2027、Rhino 與 Navisworks。CI 會為四個 Revit 年度版本編譯增益集，但不會啟動 Revit。請參閱[發行檢查清單](../release-checklist.md)。
- 本頁內容對應開發分支。最新發行版本可能有所不同。

## 快速開始

**60 秒內完成，不需要 Revit（mock 模式）**

1. 安裝 [uv](https://docs.astral.sh/uv/getting-started/installation/)。
2. 使用「手動設定」中的 JSON 將伺服器加入你的用戶端，並設定 `"MCP_REVIT_MODE": "mock"`。下方的一鍵安裝按鈕使用 `bridge` 模式，該模式需要 Revit。
3. 重新啟動用戶端，請它列出工具，接著讀取目前的文件。mock 模式回傳的是產生的範例資料，絕不會是你的模型。

**一鍵安裝**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

這些按鈕只需要 uv。使用 Claude Desktop 時，請開啟最新版本中的 `.mcpb` 檔案。除非你自行指定，否則工作區為 `~/Documents/AEC Model Bridge`。

**手動設定**

將下列內容加入 `claude_desktop_config.json`。Codex、Cursor、VS Code 及其他 MCP 用戶端以各自的格式使用相同的值（[用戶端設定](../clients.md)）。兩個目錄變數為選用。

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

**實機 Revit**

要實際操作 Revit，需要 Windows、已授權的 Revit 2024 至 2027，以及增益集。從[最新版本](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)下載 `AECModelBridge-Setup-<version>.exe`，執行它，選擇你的 Revit 版本並重新啟動 Revit。它會安裝增益集與內建的 Python 伺服器，也可以設定 Claude Desktop 與 VS Code。之後 Revit 會顯示 `AEC Bridge` 功能區頁籤與核准面板。

[安裝指南](../install.md)說明從原始碼建置、各年度版本的套件、用 `MCP_REVIT_HOST_VERSION` 固定單一 Revit 年度版本、橋接健康檢查與疑難排解。

## 範例工作流程

| 工作流程 | 範例請求 | 使用的工具 |
| --- | --- | --- |
| 模型檢視 | "列出目前文件的警告，並找出受影響的元件。" | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| 參數更新 | "找出 Level 02 的牆，並提出批次更新 Comments 的建議。" | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| 圖面製作 | "根據這份 CSV 建立圖紙並放置視圖。" | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| IFC 檢視 | "顯示這個 IFC 檔案的樓層，並回報結構描述驗證的問題。" | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

先是第一個用於 Revit 的提示詞，接著是一次經過核准流程的參數修正：

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

接著試試修正參數，並將樓層與數值換成你專案中的內容：

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

[提示詞庫](../prompts/README.md)中有更多範例。快照型的 QA/QC 與報告模組需要已儲存的快照：請務必傳入 `snapshot_id`。

### 工具總覽

| 領域 | 工具數 | 功能 |
| --- | --- | --- |
| Revit | 112 | 讀取模型，編輯元件、參數、視圖、圖紙、明細表，匯出，工作共享(worksharing) |
| 核准 | 6 | 規劃、檢視、核准、執行並復原變更；顯示工作區政策 |
| 模組 | 130 | 快照檢查、參數表格、QA/QC 檢查、配方、報告、選取集 |
| Rhino 與 Grasshopper | 19 | 幾何、圖層、材質、布林運算 |
| Speckle | 17 | 專案、模型、版本、傳送與接收 |
| Navisworks | 15 | 模型樹、視點、碰撞檢查（開發中） |
| IFC | 7 | 無需 Revit 即可讀取 IFC 檔案 |
| 圖譜、快照、匯出、作業 | 25 | 圖譜稽核、快照差異比對、SQLite 匯出、背景作業 |

預設設定下共列出 331 個工具（在 mock 模式下由目前的伺服器統計）。[工具參考](../tools-generated.md)列出所有工具。每個工具都帶有 MCP 註解（`readOnlyHint`、`destructiveHint`），讓用戶端能分辨讀取與寫入。

對於工具目錄未涵蓋的需求，`revit_invoke_method` 與 `revit_execute_python` 可存取公開的 Revit API，權限與 Revit 程序相同。請只搭配你信任的用戶端與提示詞使用。

## 運作方式

MCP 用戶端與一個 Python hub 溝通，hub 會把每次呼叫轉送給擁有該工具的提供者。桌面應用程式的提供者則透過 localhost，與應用程式內的增益集溝通。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="架構：MCP 用戶端呼叫 Python hub，hub 再將呼叫轉送給 Revit、Rhino、Navisworks、IFC 與 Speckle 提供者。" width="900">
  </picture>
</p>

### 核准如何運作

- **你會用到的兩種模式。** `look_only` 讓助理只能讀取，並拒絕所有會變更模型的工具。`ask_first`（預設值，也寫作 `required`）讓助理草擬變更，但在有人核准之前不會執行任何動作。`auto` 會關閉這項檢查，僅供受控的流程使用（`MCP_REVIT_APPROVAL_MODE=auto`）。
- **只有人能核准。** 核准、拒絕與 rollback 計畫的功能不會提供給 AI 用戶端。請在 Revit 面板中核准，或使用 `aec-model-bridge-approve` 指令。
- **不會自動套用任何變更。** 一項變更只會執行一次，而且必須符合已核准計畫中的已核准動作。
- **復原與還原。** 參數與模型編輯類動作在具名的 Revit 交易（transaction）中執行，因此 Ctrl+Z 可以復原它們。儲存、同步、腳本與檔案輸出不在此範圍內。助理可以根據已執行計畫的證明，用 `plan_revert` 草擬還原計畫。目前沒有任何復原或還原路徑在實機 Revit 工作階段中驗證過（UNVERIFIED）。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="核准流程：助理草擬計畫，由人在面板或命令列中核准，hub 只執行已核准的動作。" width="900">
  </picture>
</p>

詳細資訊：[核准生命週期](../adr/0008-approval-gate-lifecycle.md)、[證明套件與還原計畫](../proof-and-revert.md)，以及[在面板中檢視計畫](../security.md#plan-review-in-the-panel)。

## 安全性

- Revit 橋接只在 localhost 上監聽。
- 伺服器只會在 `MCP_REVIT_ALLOWED_DIRECTORIES` 內讀寫。
- 除非關閉核准，否則會變更模型的工具都需要已核准的計畫。
- 核准會記錄管道（面板或命令列）與你的作業系統帳戶。它無法證明是誰在操作鍵盤，因此不要讓 AI 用戶端在你用來核准的帳戶上取得 shell。
- 工具呼叫會寫入稽核記錄，機密資訊會被遮蔽。

詳細資訊：[docs/security.md](../security.md) 與[隱私權](../privacy.md)。若要通報安全漏洞，請依照 [SECURITY.md](../../.github/SECURITY.md) 的說明。

## 常見問題

### AEC Model Bridge 是什麼？

適用於 BIM 軟體的開源 MCP 伺服器。Model Context Protocol（MCP）是一項開放標準，讓 AI 助理能夠呼叫其他軟體中的工具。這個伺服器把 Revit、Rhino、IFC 與 Speckle 的操作發布為工具，其中 Revit 的操作由原生增益集在 Revit 內執行。

### 有適用於 Rhino、Grasshopper、IFC、Speckle 或 Navisworks 的 MCP 伺服器嗎？

有，就是這一個。操作 Revit 的同一個伺服器也包含 Rhino 與 Grasshopper 工具、IFC 讀取器與 Speckle 工具。Navisworks 工具已註冊，但 Navisworks 增益集尚未完成。請參閱[支援的軟體](#支援的軟體)。

### 哪些 AI 助理可以搭配使用？

任何能啟動本機 stdio 伺服器的 MCP 用戶端都可以。已提供 Claude Desktop、搭配 GitHub Copilot 的 VS Code、Cursor 與 Codex 的設定文件。Windsurf、Cline、Roo Code、Continue、Zed、Claude Code 與 Gemini CLI 應該也能使用，但尚未測試（[相容性說明](../compatibility.md)）。

### AI 會在沒有詢問的情況下更動我的模型嗎？

預設模式下不會。會變更模型的工具在有人核准計畫之前會被擋下。若設定 `MCP_REVIT_APPROVAL_MODE=auto`，則會略過核准。請參閱[核准如何運作](#核准如何運作)。

### 它會把我的模型傳送到雲端嗎？

伺服器、增益集與橋接都在你的電腦上執行。工具的結果會傳送給你的用戶端背後的 AI 模型供應商。像 Speckle 這類雲端提供者，只有在你設定之後才會執行。

### 沒有 Revit 也能使用嗎？

可以，用於 IFC 檔案：IFC 提供者會讀取結構與屬性、查詢元件並驗證結構描述。它不會編輯 IFC 檔案。mock 模式同樣不需要 Revit，並會回傳範例資料。實際操作 Revit 則需要 Revit 2024 至 2027 與增益集。

### 可以和 Autodesk 的 Revit MCP 伺服器同時使用嗎？

在同一個用戶端中同時使用兩者屬於 UNVERIFIED。[這個頁面](../run-beside-autodesk-revit-mcp.md)列出工具名稱前綴與雙伺服器的設定。

### 它是免費的嗎？

是的。它以 GPL-3.0-or-later 並附 Revit Linking Exception 的方式開源。另提供商業授權（[授權說明](../../LICENSING.md)）。Revit、Navisworks 與 Rhino 是獨立的產品，需由你自行取得授權。

## 文件

- [安裝指南](../install.md)、[設定參考](../configuration-reference.md)與[疑難排解](../troubleshooting.md)
- [工具參考](../tools-generated.md)與[提示詞庫](../prompts/README.md)
- [架構](../adr/0001-multi-provider-architecture.md)與[模組撰寫](../module-authoring.md)
- [安全性](../security.md)與[隱私權](../privacy.md)
- [版本管理](../versioning.md)、[變更記錄](../../CHANGELOG.md)與[發行檢查清單](../release-checklist.md)
- [貢獻指南](../../.github/CONTRIBUTING.md)、[開發流程](../dev-workflow.md)與[行為準則](../../.github/CODE_OF_CONDUCT.md)
- 給 AI 代理：[llms.txt](../../llms.txt) 與 [AGENTS.md](../../AGENTS.md)

## 專案與授權

本專案使用 [Model Context Protocol](https://modelcontextprotocol.io) Python SDK、[IfcOpenShell](https://ifcopenshell.org)、[specklepy](https://github.com/specklesystems/specklepy)、[IronPython](https://ironpython.net) 等建置。本專案獨立於此處提及的任何專案或廠商，也未獲其背書。授權條款全文與完整套件清單：[THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md)。

感謝 [Yuhan Jiang](https://github.com/jyh100) 提供 Hermes Desktop 工具子集（[#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)），也感謝[貢獻者頁面](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors)上的每一位。

由 [A. Sam Mohammad](https://github.com/Sam-AEC) 維護。
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later 並附 Revit Linking Exception，或商業授權](../../LICENSING.md)。

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
