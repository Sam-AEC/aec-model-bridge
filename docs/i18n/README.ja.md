<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | **日本語** | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> この文書は AI の支援で翻訳されたものです。内容は英語版の [README](../../README.md) が正であり、誤りや改善点があれば Pull Request でお寄せください。詳しくは [CONTRIBUTING.md](../../.github/CONTRIBUTING.md) をご覧ください。

# Revit、Rhino、IFC、Speckle に 1 つの MCP サーバーで対応

**AI アシスタントが BIM モデルを読み取り、チェックします。デフォルトでは、プランを承認するまで Revit モデルは一切変更されません。**

AEC と BIM 向けのオープンソース MCP サーバー · Revit 2024 – 2027 · Rhino と Grasshopper · IFC · Speckle · 331 個のツール · Claude、Codex、Cursor、Copilot などの MCP クライアント

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#対応ソフトウェア)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[対応ソフトウェア](#対応ソフトウェア) | [はじめに](#クイックスタート) | [ワークフローの例](#ワークフローの例) | [ツール](../tools-generated.md) | [FAQ](#faq) | [ダウンロード](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Revit 2026 で、サンプルプロジェクト Snowdon Towers の隣に、ねじれた 30 階建てのガラスのタワーを 1 階ずつ建て、その後カメラが周囲を回ります。" width="420"></a>

<sub>Dev モード、Revit 2026.5：30 階分の床スラブ、コア、柱、カーテンウォールを <code>revit_execute_python</code> で配置しています。すべてのフレームは Revit がレンダリングしたものです。[MP4 を見る](../images/readme/revit-tower.mp4)。</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="実際に動作する Revit 2026：人がパネルで 2 つのアクションからなるプランを承認すると、Revit が両方の値を書き込み、Ctrl+Z を 1 回押すとプランが元に戻ります。" width="800"></a>

<sub>Autodesk のサンプルプロジェクト Snowdon Towers を開いた Revit 2026.5 の画面録画です。カット以外の編集はしていません。[MP4 を見る](../images/readme/revit-live.mp4)。</sub>

</div>

AEC Model Bridge は、建築・エンジニアリング・建設分野のソフトウェア向けのオープンソース MCP サーバー（Model Context Protocol）です。1 つのローカルサーバーが、Claude、Codex、Cursor、GitHub Copilot などの MCP クライアントに、Autodesk Revit、Rhino と Grasshopper、IFC ファイル、Speckle 用のツールを提供します。Navisworks は開発中です。

- **読み取りはすぐに実行されます。** 警告、要素、パラメータ、シート、ビュー、IFC の構造とプロパティ。
- **書き込みはあなたの承認を待ちます。** アシスタントが `plan_actions` でプランを作成します。あなたは Revit のパネルで内容を確認します。`execute_plan` は、承認のあとにだけプランを適用します。
- **実行されたプランは必ず証跡ファイルを残します。** このファイルから元に戻すためのプランを作成でき、同じ手順で承認します。
- **手元に Revit がない場合。** IFC のレビューとモックモードは Revit なしで動作します。[60 秒で試す](#クイックスタート)。

対象は、BIM コーディネーター、BIM マネージャー、コンピュテーショナルデザイナーです。アシスタントにモデルの品質をチェックさせ、修正を準備させながら、すべての変更を人が承認できます。スクリプトを書く必要はありません。

## 対応ソフトウェア

| ソフトウェア | アシスタントができること | 状況 |
| --- | --- | --- |
| Autodesk Revit 2024〜2027 | 開いているモデルを読み取る。承認済みのプランを通じて、要素、パラメータ、ビュー、シート、集計表を編集する。 | 利用可能。ネイティブの C# アドイン、Windows。 |
| IFC ファイル（IfcOpenShell） | 構造とプロパティの読み取り、要素の検索、スキーマの検証。 | 利用可能。Revit なしで動作。読み取り専用。 |
| Rhino と Grasshopper | ジオメトリ、レイヤー、マテリアル、ブーリアン演算。 | 利用可能。`localhost:3004` の Rhino ブリッジアドインが必要。 |
| Speckle | プロジェクト、モデル、バージョン、送信と受信。 | 利用可能。Speckle のクライアント ID が必要。 |
| Navisworks Manage | モデルツリー、ビューポイント、干渉チェック。 | 開発中。ツールは登録済みですが、アドインは未完成です。 |
| Power BI | 書き出した QA データからのダッシュボード。 | 開発中。プロバイダーはハブに登録されていません。 |
| Excel と SQLite | `.xlsx` ファイルと `.db` ファイルでのレポートとエクスポート。 | エクスポートとして利用可能。 |

AI クライアント：セットアップ手順を用意しているのは、Claude Desktop、GitHub Copilot を併用する VS Code、Cursor、Codex です。ローカルの stdio サーバーを起動できる他の MCP クライアントでも動作するはずです（[互換性](../compatibility.md)）。製品名とロゴは各所有者に帰属します。

<a id="status-and-limits"></a>
**現状と制限。** これはプレリリース版です。まずプロジェクトのコピーで試してください。プランを承認すると、開いているモデルが変更されます。

- 実際の Revit で検証済み：Revit 2024 での、範囲を限定した読み取り専用のチェック（[レポート](../revit-addin-live-validation-2026-10-14.md)）。
- 実際の Revit で未検証：書き込み、ロールバック、復旧、Revit 2025〜2027、Rhino、Navisworks。CI は 4 つの Revit 年バージョンすべてに対してアドインをコンパイルしますが、Revit は起動しません。[リリースチェックリスト](../release-checklist.md)をご覧ください。
- このページは開発ブランチの内容に沿っています。最新リリースとは異なる場合があります。

## クイックスタート

**60 秒で、Revit なしで試す（モックモード）**

1. [uv](https://docs.astral.sh/uv/getting-started/installation/) をインストールします。
2. 「手動セットアップ」の JSON を使ってサーバーをクライアントに追加し、`"MCP_REVIT_MODE": "mock"` を設定します。下のワンクリックボタンは `bridge` モードを使うため、Revit が必要です。
3. クライアントを再起動し、ツールを一覧表示してからアクティブなドキュメントを読み取るよう依頼します。モックモードが返すのは生成されたサンプルデータで、あなたのモデルが返されることはありません。

**ワンクリックインストール**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

ボタンに必要なのは uv だけです。Claude Desktop の場合は、最新リリースの `.mcpb` ファイルを開きます。独自に指定しない限り、ワークスペースは `~/Documents/AEC Model Bridge` です。

**手動セットアップ**

次を `claude_desktop_config.json` に追加します。Codex、Cursor、VS Code などの MCP クライアントでは、同じ値をそれぞれの形式で使います（[クライアントごとの設定](../clients.md)）。2 つのディレクトリ変数は任意です。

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

**実際の Revit で使う**

実際の Revit を操作するには、Windows、ライセンスのある Revit 2024〜2027、そしてアドインが必要です。[最新リリース](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)から `AECModelBridge-Setup-<version>.exe` をダウンロードして実行し、使用する Revit のバージョンを選んでから、Revit を再起動します。インストーラーはアドインと同梱の Python サーバーをインストールし、Claude Desktop と VS Code の設定も行えます。インストール後、Revit のリボンに `AEC Bridge` タブが表示され、そこに承認パネルがあります。

[インストールガイド](../install.md)では、ソースからのビルド、年バージョンごとのパッケージ、`MCP_REVIT_HOST_VERSION` による特定の Revit 年バージョンへの固定、ブリッジのヘルスチェック、トラブルシューティングを説明しています。

## ワークフローの例

| ワークフロー | リクエスト例 | 使用するツール |
| --- | --- | --- |
| モデルレビュー | "アクティブなドキュメントの警告を一覧にして、影響を受ける要素を見つけて。" | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| パラメータの更新 | "Level 02 の壁を探して、Comments の一括更新を提案して。" | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| 図面作成 | "この CSV からシートを作成し、ビューを配置して。" | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| IFC レビュー | "この IFC ファイルの階を表示し、スキーマ検証の問題を報告して。" | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Revit 向けの最初のプロンプトと、承認を経て適用するパラメータ修正の例です。

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

続いてパラメータの修正を試します。レベルと値はプロジェクトに合わせて置き換えてください。

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

ほかの例は[プロンプトライブラリ](../prompts/README.md)にあります。スナップショットを使う QA/QC とレポートのモジュールには、保存済みのスナップショットが必要です。必ず `snapshot_id` を指定してください。

### ツール一覧

| 分野 | ツール数 | できること |
| --- | --- | --- |
| Revit | 112 | モデルの読み取り、要素・パラメータ・ビュー・シート・集計表の編集、エクスポート、ワークシェアリング |
| 承認 | 6 | 変更の計画、レビュー、承認、実行、ロールバック、ワークスペースのポリシーの表示 |
| モジュール | 130 | スナップショットの検査、パラメータグリッド、QA/QC チェック、レシピ、レポート、選択 |
| Rhino と Grasshopper | 19 | ジオメトリ、レイヤー、マテリアル、ブーリアン演算 |
| Speckle | 17 | プロジェクト、モデル、バージョン、送信と受信 |
| Navisworks | 15 | モデルツリー、ビューポイント、干渉チェック（開発中） |
| IFC | 7 | Revit なしで IFC ファイルを読み取り |
| グラフ、スナップショット、エクスポート、ジョブ | 25 | グラフの監査、スナップショットの差分、SQLite へのエクスポート、バックグラウンドジョブ |

デフォルトの構成では 331 個のツールが一覧表示されます（現行のサーバーをモックモードで起動して数えた値です）。すべてのツールは[ツールリファレンス](../tools-generated.md)に掲載しています。各ツールには MCP アノテーション（`readOnlyHint`、`destructiveHint`）が付いているため、クライアントは読み取りと書き込みを区別できます。

カタログで対応していない操作には、`revit_invoke_method` と `revit_execute_python` を使えます。どちらも Revit プロセスの権限で Revit の公開 API にアクセスします。信頼できるクライアントとプロンプトでのみ使ってください。

## 仕組み

MCP クライアントは 1 つの Python ハブと通信し、ハブは各呼び出しを、そのツールを持つプロバイダーに振り分けます。デスクトップアプリケーション用のプロバイダーは、アプリケーション内のアドインと localhost 経由で通信します。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="アーキテクチャ：MCP クライアントが Python ハブを呼び出し、ハブが Revit、Rhino、Navisworks、IFC、Speckle の各プロバイダーに振り分けます。" width="900">
  </picture>
</p>

### 承認の仕組み

- **普段使うモードは 2 つです。** `look_only` では、アシスタントは読み取りができ、モデルを変更するツールはすべて拒否されます。`ask_first`（デフォルト。`required` とも書きます）では、アシスタントは変更案を作成できますが、人が承認するまで何も実行されません。`auto` はこのチェックをオフにするモードで、管理されたパイプライン専用です（`MCP_REVIT_APPROVAL_MODE=auto`）。
- **承認するのは人だけです。** プランの承認、却下、ロールバックは AI クライアントには提供されません。承認は Revit のパネルか `aec-model-bridge-approve` コマンドで行います。
- **勝手に適用されるものはありません。** 変更が実行されるのは 1 回だけで、承認済みプランの承認済みアクションと一致する場合に限られます。
- **元に戻す操作とリバート。** パラメータとモデル編集のアクションは名前付きの Revit トランザクションで実行されるため、Ctrl+Z で元に戻せます。保存、同期、スクリプト、ファイル出力は対象外です。アシスタントは、実行済みプランの証跡から `plan_revert` でリバート用のプランを作成できます。元に戻す操作とリバートのどの経路も、実際の Revit セッションでは検証されていません（UNVERIFIED）。

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="承認フロー：アシスタントがプランを作成し、人がパネルまたはコマンドラインで承認し、ハブは承認済みのアクションだけを実行します。" width="900">
  </picture>
</p>

詳細：[承認のライフサイクル](../adr/0008-approval-gate-lifecycle.md)、[証跡バンドルとリバートプラン](../proof-and-revert.md)、[パネルでのプランのレビュー](../security.md#plan-review-in-the-panel)。

## セキュリティ

- Revit ブリッジは localhost でのみ待ち受けます。
- サーバーは `MCP_REVIT_ALLOWED_DIRECTORIES` の内側でのみ読み書きします。
- 承認をオフにしない限り、モデルを変更するツールには承認済みのプランが必要です。
- 承認では、経路（パネルまたはコマンドライン）と OS のアカウントが記録されます。誰が入力しているかまでは証明できません。そのため、承認に使うアカウントのシェルを AI クライアントに与えないでください。
- ツール呼び出しは監査ログに記録され、機密情報はマスクされます。

詳細：[docs/security.md](../security.md) と[プライバシー](../privacy.md)。脆弱性を報告する場合は [SECURITY.md](../../.github/SECURITY.md) に従ってください。

## FAQ

### AEC Model Bridge とは何ですか？

BIM ソフトウェア向けのオープンソース MCP サーバーです。Model Context Protocol（MCP）は、AI アシスタントが他のソフトウェアのツールを呼び出せるようにするオープンな標準です。このサーバーは Revit、Rhino、IFC、Speckle の操作をツールとして公開し、Revit の操作はネイティブアドインが Revit の中で実行します。

### Rhino、Grasshopper、IFC、Speckle、Navisworks 用の MCP サーバーはありますか？

はい、このサーバーです。Revit を操作するのと同じサーバーに、Rhino と Grasshopper のツール、IFC リーダー、Speckle のツールも含まれます。Navisworks のツールは登録済みですが、Navisworks アドインは未完成です。[対応ソフトウェア](#対応ソフトウェア)をご覧ください。

### どの AI アシスタントで使えますか？

ローカルの stdio サーバーを起動できる MCP クライアントであれば使えます。セットアップ手順を用意しているのは、Claude Desktop、GitHub Copilot を併用する VS Code、Cursor、Codex です。Windsurf、Cline、Roo Code、Continue、Zed、Claude Code、Gemini CLI も動作するはずですが、未検証です（[互換性](../compatibility.md)）。

### AI が確認なしにモデルを変更することはありますか？

デフォルトのモードではありません。モデルを変更するツールは、人がプランを承認するまでブロックされます。`MCP_REVIT_APPROVAL_MODE=auto` を設定すると、承認は省略されます。[承認の仕組み](#承認の仕組み)をご覧ください。

### モデルがクラウドに送信されますか？

サーバー、アドイン、ブリッジは、あなたのマシン上で動作します。ツールの結果は、クライアントが利用する AI モデルのプロバイダーに送信されます。Speckle などのクラウドプロバイダーは、あなたが設定した場合にのみ動作します。

### Revit なしで使えますか？

はい、IFC ファイルには使えます。IFC プロバイダーは構造とプロパティを読み取り、要素を検索し、スキーマを検証します。IFC ファイルの編集はしません。モックモードも Revit なしで動作し、サンプルデータを返します。実際の Revit を操作するには、Revit 2024〜2027 とアドインが必要です。

### Autodesk の Revit MCP サーバーと並べて使えますか？

1 つのクライアントで両方を使う構成は UNVERIFIED です。[こちらのページ](../run-beside-autodesk-revit-mcp.md)に、ツール名のプレフィックスと、2 つのサーバーを使う設定を掲載しています。

### 無料ですか？

はい。GPL-3.0-or-later と Revit Linking Exception のもとで公開しているオープンソースです。商用ライセンスも用意しています（[ライセンス](../../LICENSING.md)）。Revit、Navisworks、Rhino は別の製品であり、ライセンスはご自身で取得してください。

## ドキュメント

- [インストールガイド](../install.md)、[設定リファレンス](../configuration-reference.md)、[トラブルシューティング](../troubleshooting.md)
- [ツールリファレンス](../tools-generated.md)と[プロンプトライブラリ](../prompts/README.md)
- [アーキテクチャ](../adr/0001-multi-provider-architecture.md)と[モジュールの作成](../module-authoring.md)
- [セキュリティ](../security.md)と[プライバシー](../privacy.md)
- [バージョニング](../versioning.md)、[変更履歴](../../CHANGELOG.md)、[リリースチェックリスト](../release-checklist.md)
- [コントリビューション](../../.github/CONTRIBUTING.md)、[開発ワークフロー](../dev-workflow.md)、[行動規範](../../.github/CODE_OF_CONDUCT.md)
- AI エージェント向け：[llms.txt](../../llms.txt) と [AGENTS.md](../../AGENTS.md)

## プロジェクトとライセンス

[Model Context Protocol](https://modelcontextprotocol.io) の Python SDK、[IfcOpenShell](https://ifcopenshell.org)、[specklepy](https://github.com/specklesystems/specklepy)、[IronPython](https://ironpython.net) などを使って開発しています。ここに挙げたプロジェクトやベンダーとは独立しており、いずれの承認や推奨も受けていません。ライセンス文とパッケージの全一覧は [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md) にあります。

Hermes Desktop 向けのツールサブセット（[#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)）を提供してくださった [Yuhan Jiang](https://github.com/jyh100) さんと、[コントリビューターのページ](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors)に載っているすべての方に感謝します。

メンテナー：[A. Sam Mohammad](https://github.com/Sam-AEC)。
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later と Revit Linking Exception、または商用ライセンス](../../LICENSING.md)。

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
