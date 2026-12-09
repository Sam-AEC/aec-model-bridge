<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | **한국어** | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> 이 문서는 AI의 도움으로 번역되었습니다. 영문 [README](../../README.md)가 기준 문서이며, 오류나 개선 사항은 Pull Request로 알려 주세요. 자세한 내용은 [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)를 참고하세요.

# Revit, Rhino, IFC, Speckle을 위한 하나의 MCP 서버

**AI 어시스턴트가 BIM 모델을 읽고 점검합니다. 기본 설정에서는 계획을 승인하기 전까지 Revit 모델에서 아무것도 바뀌지 않습니다.**

AEC와 BIM을 위한 오픈소스 MCP 서버 · Revit 2024 – 2027 · Rhino 및 Grasshopper · IFC · Speckle · 도구 331개 · Claude, Codex, Cursor, Copilot 및 다른 MCP 클라이언트

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#지원-소프트웨어)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[지원 소프트웨어](#지원-소프트웨어) | [시작하기](#빠른-시작) | [워크플로 예시](#워크플로-예시) | [도구](../tools-generated.md) | [FAQ](#faq) | [다운로드](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Revit 2026에서 Snowdon Towers 샘플 옆에 30층짜리 비틀린 유리 타워를 한 층씩 지은 뒤 주위를 돌며 보여 주는 화면." width="420"></a>

<sub>Dev 모드, Revit 2026.5: 30개 층의 슬래브, 코어, 기둥, 커튼월을 <code>revit_execute_python</code>으로 배치했습니다. 모든 프레임은 Revit이 렌더링했습니다. [MP4 보기](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="실제 Revit 2026: 사람이 패널에서 작업 두 개짜리 계획을 승인하면 Revit이 두 값을 쓰고, Ctrl+Z 한 번으로 계획이 되돌려집니다." width="800"></a>

<sub>Autodesk Snowdon Towers 샘플에서 Revit 2026.5를 녹화한 화면이며, 컷 편집 외에는 수정하지 않았습니다. [MP4 보기](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge는 건축, 엔지니어링, 건설 소프트웨어를 위한 오픈소스 MCP(Model
Context Protocol) 서버입니다. 로컬 서버 하나가 Claude, Codex, Cursor, GitHub
Copilot 및 다른 MCP 클라이언트에 Autodesk Revit, Rhino 및 Grasshopper, IFC
파일, Speckle용 도구를 제공합니다. Navisworks는 개발 중입니다.

- **읽기는 바로 실행됩니다.** 경고, 요소, 매개변수, 시트, 뷰, IFC 구조와 속성.
- **쓰기는 사용자를 기다립니다.** 어시스턴트가 `plan_actions`로 계획 초안을
  만듭니다. 사용자는 Revit 패널에서 검토합니다. `execute_plan`은 사용자가
  승인한 뒤에만 계획을 적용합니다.
- **실행된 계획마다 증빙 파일이 남습니다.** 이 파일로 되돌리기 계획을 만들 수
  있으며, 이 계획도 같은 방식으로 승인합니다.
- **Revit이 없나요?** IFC 검토와 mock 모드는 Revit 없이 실행됩니다.
  [60초 만에 사용해 보기](#빠른-시작).

어시스턴트가 모델 품질을 점검하고 수정안을 준비하되 모든 변경은 사람이
승인하기를 원하는 BIM 코디네이터, BIM 매니저, 컴퓨테이셔널 디자이너를 위한
도구입니다. 스크립트를 작성할 필요가 없습니다.

## 지원 소프트웨어

| 소프트웨어 | 어시스턴트가 할 수 있는 일 | 상태 |
| --- | --- | --- |
| Autodesk Revit 2024~2027 | 열려 있는 모델 읽기. 승인된 계획을 통해 요소, 매개변수, 뷰, 시트, 일람표 편집. | 사용 가능. 네이티브 C# 애드인, Windows. |
| IFC 파일 (IfcOpenShell) | 구조와 속성 읽기, 요소 조회, 스키마 검증. | 사용 가능. Revit 없이 실행됩니다. 읽기 전용. |
| Rhino 및 Grasshopper | 지오메트리, 레이어, 재료, 불리언 연산. | 사용 가능. `localhost:3004`의 Rhino 브리지 애드인이 필요합니다. |
| Speckle | 프로젝트, 모델, 버전, 전송 및 수신. | 사용 가능. Speckle 클라이언트 ID가 필요합니다. |
| Navisworks Manage | 모델 트리, 뷰포인트, 간섭 검토. | 개발 중. 도구는 등록되어 있지만 애드인은 완성되지 않았습니다. |
| Power BI | 내보낸 QA 데이터로 만드는 대시보드. | 개발 중. 프로바이더가 허브에 등록되어 있지 않습니다. |
| Excel 및 SQLite | `.xlsx` 및 `.db` 파일 형식의 보고서와 내보내기. | 내보내기로 사용 가능. |

AI 클라이언트: Claude Desktop, GitHub Copilot과 함께 쓰는 VS Code, Cursor,
Codex에 대한 설정 문서를 제공합니다. 로컬 stdio 서버를 시작할 수 있는 다른 MCP
클라이언트에서도 동작할 것으로 예상됩니다([호환성](../compatibility.md)). 제품
이름과 로고는 각 소유자에게 귀속됩니다.

<a id="status-and-limits"></a>
**상태와 제한 사항.** 이 프로젝트는 사전 릴리스입니다. 먼저 프로젝트 사본에서
사용해 보세요. 계획을 승인하면 열려 있는 모델이 변경됩니다.

- 실제 환경에서 검증됨: Revit 2024에서의 제한된 읽기 전용 검사
  ([보고서](../revit-addin-live-validation-2026-10-14.md)).
- 실제 환경에서 검증되지 않음: 쓰기, 롤백, 복구, Revit 2025~2027, Rhino,
  Navisworks. CI는 네 가지 Revit 연도 버전 모두에 대해 애드인을 컴파일하지만
  Revit을 실행하지는 않습니다. [릴리스 체크리스트](../release-checklist.md)를
  참고하세요.
- 이 페이지는 개발 브랜치를 기준으로 합니다. 최신 릴리스와 다를 수 있습니다.

## 빠른 시작

**60초 만에, Revit 없이 (mock 모드)**

1. [uv](https://docs.astral.sh/uv/getting-started/installation/)를 설치합니다.
2. 수동 설정의 JSON으로 클라이언트에 서버를 추가하고
   `"MCP_REVIT_MODE": "mock"`으로 설정합니다. 아래의 원클릭 버튼은 Revit이
   필요한 `bridge` 모드를 사용합니다.
3. 클라이언트를 다시 시작한 뒤 도구 목록을 보여 달라고 하고, 이어서 활성 문서를
   읽어 달라고 요청합니다. mock 모드는 생성된 샘플 데이터를 반환하며, 사용자의
   모델은 반환하지 않습니다.

**원클릭 설치**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

버튼에는 uv만 있으면 됩니다. Claude Desktop은 최신 릴리스의 `.mcpb` 파일을 열면
됩니다. 별도로 지정하지 않으면 작업 공간은 `~/Documents/AEC Model Bridge`입니다.

**수동 설정**

아래 내용을 `claude_desktop_config.json`에 추가하세요. Codex, Cursor, VS Code 및
다른 MCP 클라이언트는 같은 값을 각자의 형식으로 사용합니다
([클라이언트 설정](../clients.md)). 두 디렉터리 변수는 선택 사항입니다.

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

**실제 Revit**

실제 Revit 작업에는 Windows, 정식 라이선스의 Revit 2024~2027, 애드인이
필요합니다.
[최신 릴리스](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)에서
`AECModelBridge-Setup-<version>.exe`를 내려받아 실행하고, Revit 버전을 선택한
뒤 Revit을 다시 시작하세요. 설치 프로그램은 애드인과 함께 제공되는 Python
서버를 설치하며, Claude Desktop과 VS Code도 설정할 수 있습니다. 그러면 Revit에
승인 패널이 있는 `AEC Bridge` 리본 탭이 표시됩니다.

[설치 가이드](../install.md)에서는 소스에서 빌드하기, 연도별 패키지,
`MCP_REVIT_HOST_VERSION`으로 특정 Revit 연도 버전 고정하기, 브리지 상태 확인,
문제 해결을 다룹니다.

## 워크플로 예시

| 워크플로 | 요청 예시 | 사용하는 도구 |
| --- | --- | --- |
| 모델 검토 | "활성 문서의 경고를 나열하고 영향받는 요소를 찾아 주세요." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| 매개변수 업데이트 | "Level 02의 벽을 찾아 Comments 일괄 업데이트를 제안해 주세요." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| 도면 작성 | "이 CSV로 시트를 만들고 뷰를 배치해 주세요." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| IFC 검토 | "이 IFC 파일의 층을 보여 주고 스키마 검증 문제를 보고해 주세요." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Revit용 첫 프롬프트와, 이어서 승인을 거치는 매개변수 수정입니다.

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

이어서 매개변수 수정을 시도해 보세요. 레벨과 값은 프로젝트에 맞게 바꾸세요.

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

[프롬프트 라이브러리](../prompts/README.md)에 더 많은 예시가 있습니다. 스냅샷
QA/QC 및 보고서 모듈에는 저장된 스냅샷이 필요합니다. 항상 `snapshot_id`를
전달하세요.

### 도구 한눈에 보기

| 영역 | 도구 수 | 기능 |
| --- | --- | --- |
| Revit | 112 | 모델 읽기, 요소·매개변수·뷰·시트·일람표 편집, 내보내기, 워크셰어링 |
| 승인 | 6 | 변경의 계획, 검토, 승인, 실행, 롤백. 작업 공간 정책 표시 |
| 모듈 | 130 | 스냅샷 검사, 매개변수 그리드, QA/QC 점검, 레시피, 보고서, 선택 |
| Rhino 및 Grasshopper | 19 | 지오메트리, 레이어, 재료, 불리언 연산 |
| Speckle | 17 | 프로젝트, 모델, 버전, 전송 및 수신 |
| Navisworks | 15 | 모델 트리, 뷰포인트, 간섭 검토(개발 중) |
| IFC | 7 | Revit 없이 IFC 파일 읽기 |
| 그래프, 스냅샷, 내보내기, 작업 | 25 | 그래프 감사, 스냅샷 비교, SQLite 내보내기, 백그라운드 작업 |

기본 설정에서는 331개의 도구가 나열됩니다(mock 모드에서 현재 서버 기준으로
집계). [도구 레퍼런스](../tools-generated.md)에서 모든 도구를 확인할 수
있습니다. 각 도구에는 MCP 어노테이션(`readOnlyHint`, `destructiveHint`)이 있어
클라이언트가 읽기와 쓰기를 구분할 수 있습니다.

카탈로그가 다루지 않는 작업에는 `revit_invoke_method`와
`revit_execute_python`이 Revit 프로세스의 권한으로 공개 Revit API에 접근합니다.
신뢰하는 클라이언트와 프롬프트에서만 사용하세요.

## 동작 방식

MCP 클라이언트는 하나의 Python 허브와 통신하고, 허브는 각 호출을 해당 도구를
가진 프로바이더로 전달합니다. 데스크톱 프로바이더는 localhost를 통해 애플리케이션
안의 애드인과 통신합니다.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="아키텍처: MCP 클라이언트가 Python 허브를 호출하고, 허브가 Revit, Rhino, Navisworks, IFC, Speckle 프로바이더로 호출을 전달합니다." width="900">
  </picture>
</p>

### 승인 방식

- **실제로 쓰게 될 두 가지 모드.** `look_only`는 어시스턴트가 읽을 수 있게 하고,
  모델을 변경하는 모든 도구를 거부합니다. `ask_first`(기본값, `required`로도
  표기)는 변경 초안을 만들 수 있게 하지만, 사람이 승인하기 전에는 아무것도
  실행되지 않습니다. `auto`는 이 확인을 끄며, 통제된 파이프라인에서만
  사용합니다(`MCP_REVIT_APPROVAL_MODE=auto`).
- **승인은 사람만 합니다.** 계획의 승인, 거부, 롤백은 AI 클라이언트에 제공되지
  않습니다. Revit 패널이나 `aec-model-bridge-approve` 명령으로 승인하세요.
- **저절로 적용되는 것은 없습니다.** 변경은 한 번만 실행되며, 승인된 계획의
  승인된 작업과 일치할 때만 실행됩니다.
- **실행 취소와 되돌리기.** 매개변수 및 모델 편집 작업은 이름이 붙은 Revit
  트랜잭션으로 실행되므로 Ctrl+Z로 취소할 수 있습니다. 저장, 동기화, 스크립트,
  파일 출력은 해당하지 않습니다. 어시스턴트는 실행된 계획의 증빙으로
  `plan_revert`를 사용해 되돌리기 계획 초안을 만들 수 있습니다. 실행 취소나
  되돌리기 경로는 실제 Revit 세션에서 검증된 것이 없습니다(UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="승인 흐름: 어시스턴트가 계획 초안을 만들고, 사람이 패널이나 명령줄에서 승인하면, 허브가 승인된 작업만 실행합니다." width="900">
  </picture>
</p>

자세한 내용: [승인 수명 주기](../adr/0008-approval-gate-lifecycle.md),
[증빙 번들과 되돌리기 계획](../proof-and-revert.md),
[패널의 계획 검토](../security.md#plan-review-in-the-panel).

## 보안

- Revit 브리지는 localhost에서만 수신합니다.
- 서버는 `MCP_REVIT_ALLOWED_DIRECTORIES` 안에서만 읽고 씁니다.
- 승인을 끄지 않는 한, 모델을 변경하는 도구에는 승인된 계획이 필요합니다.
- 승인 시 채널(패널 또는 명령줄)과 운영 체제 계정이 기록됩니다. 누가 입력하고
  있는지를 증명하지는 않으므로, 승인에 사용하는 계정의 셸을 AI 클라이언트에
  주지 마세요.
- 도구 호출은 감사 로그에 기록되며, 시크릿은 마스킹됩니다.

자세한 내용: [docs/security.md](../security.md) 및
[개인정보 보호](../privacy.md). 취약점을 신고하려면
[SECURITY.md](../../.github/SECURITY.md)를 따르세요.

## FAQ

### AEC Model Bridge란 무엇인가요?

BIM 소프트웨어를 위한 오픈소스 MCP 서버입니다. Model Context Protocol(MCP)은 AI
어시스턴트가 다른 소프트웨어의 도구를 호출할 수 있게 하는 개방형 표준입니다. 이
서버는 Revit, Rhino, IFC, Speckle 작업을 도구로 제공하며, Revit 작업은 네이티브
애드인이 Revit 안에서 실행합니다.

### Rhino, Grasshopper, IFC, Speckle, Navisworks용 MCP 서버가 있나요?

네, 이 서버입니다. Revit을 다루는 같은 서버에 Rhino 및 Grasshopper 도구, IFC
리더, Speckle 도구도 들어 있습니다. Navisworks 도구는 등록되어 있지만 Navisworks
애드인은 완성되지 않았습니다. [지원 소프트웨어](#지원-소프트웨어)를 참고하세요.

### 어떤 AI 어시스턴트와 함께 쓸 수 있나요?

로컬 stdio 서버를 시작할 수 있는 모든 MCP 클라이언트에서 사용할 수 있습니다.
Claude Desktop, GitHub Copilot과 함께 쓰는 VS Code, Cursor, Codex에 대한 설정
문서를 제공합니다. Windsurf, Cline, Roo Code, Continue, Zed, Claude Code, Gemini
CLI도 동작할 것으로 예상되지만 테스트되지 않았습니다
([호환성](../compatibility.md)).

### AI가 묻지 않고 모델을 변경할 수 있나요?

기본 모드에서는 불가능합니다. 모델을 변경하는 도구는 사람이 계획을 승인할 때까지
차단됩니다. `MCP_REVIT_APPROVAL_MODE=auto`를 사용하면 승인이 생략됩니다.
[승인 방식](#승인-방식)을 참고하세요.

### 모델이 클라우드로 전송되나요?

서버, 애드인, 브리지는 사용자의 컴퓨터에서 실행됩니다. 도구 결과는 사용하는
클라이언트의 모델 제공자에게 전달됩니다. Speckle 같은 클라우드 프로바이더는
사용자가 구성한 경우에만 실행됩니다.

### Revit 없이 사용할 수 있나요?

네, IFC 파일에는 사용할 수 있습니다. IFC 프로바이더는 구조와 속성을 읽고, 요소를
조회하고, 스키마를 검증합니다. IFC 파일을 편집하지는 않습니다. mock 모드도 Revit
없이 실행되며 샘플 데이터를 반환합니다. 실제 Revit 작업에는 Revit 2024~2027과
애드인이 필요합니다.

### Autodesk의 Revit MCP 서버와 함께 실행할 수 있나요?

하나의 클라이언트에서 둘을 함께 사용하는 것은 UNVERIFIED입니다.
[이 페이지](../run-beside-autodesk-revit-mcp.md)에 도구 이름 접두사와 서버 두
개를 쓰는 구성이 정리되어 있습니다.

### 무료인가요?

네. Revit Linking Exception이 포함된 GPL-3.0-or-later로 배포되는 오픈소스입니다.
상용 라이선스도 제공됩니다([라이선스](../../LICENSING.md)). Revit, Navisworks,
Rhino는 사용자가 직접 라이선스를 취득해야 하는 별도 제품입니다.

## 문서

- [설치 가이드](../install.md), [구성 레퍼런스](../configuration-reference.md), [문제 해결](../troubleshooting.md)
- [도구 레퍼런스](../tools-generated.md), [프롬프트 라이브러리](../prompts/README.md)
- [아키텍처](../adr/0001-multi-provider-architecture.md), [모듈 작성](../module-authoring.md)
- [보안](../security.md), [개인정보 보호](../privacy.md)
- [버전 관리](../versioning.md), [변경 이력](../../CHANGELOG.md), [릴리스 체크리스트](../release-checklist.md)
- [기여 가이드](../../.github/CONTRIBUTING.md), [개발 워크플로](../dev-workflow.md), [행동 강령](../../.github/CODE_OF_CONDUCT.md)
- AI 에이전트용: [llms.txt](../../llms.txt), [AGENTS.md](../../AGENTS.md)

## 프로젝트와 라이선스

[Model Context Protocol](https://modelcontextprotocol.io) Python SDK,
[IfcOpenShell](https://ifcopenshell.org),
[specklepy](https://github.com/specklesystems/specklepy),
[IronPython](https://ironpython.net) 등을 사용해 만들었습니다. 여기에 언급된
어떤 프로젝트나 벤더와도 관계가 없으며, 그들의 보증을 받지 않았습니다. 라이선스
전문과 전체 패키지 목록:
[THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Hermes Desktop 도구 서브셋([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19))을 기여해 주신 [Yuhan Jiang](https://github.com/jyh100) 님과 [기여자 페이지](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors)의 모든 분께 감사드립니다.

메인테이너: [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[Revit Linking Exception이 포함된 GPL-3.0-or-later 또는 상용 라이선스](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
