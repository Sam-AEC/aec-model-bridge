<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | **Tiếng Việt** | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> Bản dịch này được thực hiện với sự hỗ trợ của AI. [README](../../README.md) tiếng Anh là bản gốc; rất hoan nghênh các chỉnh sửa qua pull request (xem [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Một máy chủ MCP cho Revit, Rhino, IFC và Speckle

**Trợ lý AI đọc và kiểm tra các mô hình BIM của bạn. Theo mặc định, không có gì trong mô hình Revit thay đổi cho đến khi bạn phê duyệt một kế hoạch.**

Máy chủ MCP mã nguồn mở cho AEC và BIM · Revit 2024 – 2027 · Rhino và Grasshopper · IFC · Speckle · 331 công cụ · Claude, Codex, Cursor, Copilot và các ứng dụng khách MCP khác

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#phần-mềm-được-hỗ-trợ)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Phần mềm được hỗ trợ](#phần-mềm-được-hỗ-trợ) | [Bắt đầu](#bắt-đầu-nhanh) | [Quy trình mẫu](#quy-trình-mẫu) | [Công cụ](../tools-generated.md) | [Câu hỏi thường gặp](#câu-hỏi-thường-gặp) | [Tải xuống](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Một tòa tháp kính xoắn 30 tầng được dựng từng tầng trong Revit 2026 bên cạnh mô hình mẫu Snowdon Towers, sau đó camera quay quanh tòa tháp." width="420"></a>

<sub>Chế độ Dev, Revit 2026.5: 30 tầng gồm sàn, lõi, cột và vách kính được đặt qua <code>revit_execute_python</code>. Mọi khung hình đều do Revit kết xuất. [Xem tệp MP4](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Revit 2026 chạy thật: một người phê duyệt kế hoạch gồm hai hành động trong bảng điều khiển, Revit ghi cả hai giá trị, và một lần Ctrl+Z hoàn tác kế hoạch." width="800"></a>

<sub>Bản ghi màn hình Revit 2026.5 trên mô hình mẫu Snowdon Towers của Autodesk, chỉ cắt ghép, không chỉnh sửa gì thêm. [Xem tệp MP4](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge là máy chủ MCP (Model Context Protocol) mã nguồn mở cho phần mềm kiến trúc, kỹ thuật và xây dựng. Một máy chủ chạy cục bộ cung cấp cho Claude, Codex, Cursor, GitHub Copilot và các ứng dụng khách MCP khác các công cụ dành cho Autodesk Revit, Rhino và Grasshopper, tệp IFC và Speckle. Navisworks đang được phát triển.

- **Thao tác đọc chạy ngay.** Cảnh báo, phần tử, tham số, sheet, view, cấu trúc và thuộc tính IFC.
- **Thao tác ghi chờ bạn.** Trợ lý soạn kế hoạch bằng `plan_actions`. Bạn xem xét kế hoạch trong bảng điều khiển Revit. `execute_plan` chỉ áp dụng kế hoạch sau khi bạn phê duyệt.
- **Mỗi kế hoạch đã thực thi để lại một tệp bằng chứng.** Tệp này có thể làm cơ sở cho một kế hoạch hoàn nguyên, và bạn phê duyệt kế hoạch đó theo cùng cách.
- **Không có Revit ở đây?** Rà soát IFC và chế độ mock chạy được mà không cần Revit. [Thử trong 60 giây](#bắt-đầu-nhanh).

Công cụ này dành cho điều phối viên BIM, quản lý BIM và nhà thiết kế tính toán muốn có một trợ lý kiểm tra chất lượng mô hình và chuẩn bị các bản sửa, trong khi con người phê duyệt mọi thay đổi. Bạn không cần viết script.

## Phần mềm được hỗ trợ

| Phần mềm | Trợ lý làm được gì | Trạng thái |
| --- | --- | --- |
| Autodesk Revit 2024 đến 2027 | Đọc mô hình đang mở. Chỉnh sửa phần tử, tham số, view, sheet và bảng thống kê (schedule) thông qua các kế hoạch đã phê duyệt. | Sẵn sàng. Add-in C# gốc, Windows. |
| Tệp IFC (IfcOpenShell) | Đọc cấu trúc và thuộc tính, truy vấn phần tử, xác thực lược đồ. | Sẵn sàng. Chạy không cần Revit. Chỉ đọc. |
| Rhino và Grasshopper | Hình học, layer, vật liệu, phép toán boolean. | Sẵn sàng. Cần add-in cầu nối Rhino tại `localhost:3004`. |
| Speckle | Dự án, mô hình, phiên bản, gửi và nhận. | Sẵn sàng. Cần client ID của Speckle. |
| Navisworks Manage | Cây mô hình, viewpoint, kiểm tra va chạm. | Đang phát triển. Các công cụ đã được đăng ký; add-in chưa hoàn thiện. |
| Power BI | Dashboard từ dữ liệu QA đã xuất. | Đang phát triển. Nhà cung cấp chưa được đăng ký trong hub. |
| Excel và SQLite | Báo cáo và dữ liệu xuất dưới dạng tệp `.xlsx` và `.db`. | Sẵn sàng ở dạng xuất dữ liệu. |

Ứng dụng khách AI: đã có tài liệu thiết lập cho Claude Desktop, VS Code với GitHub Copilot, Cursor và Codex. Các ứng dụng khách MCP khác có thể khởi chạy máy chủ stdio cục bộ cũng nên hoạt động được ([khả năng tương thích](../compatibility.md)). Tên sản phẩm và logo thuộc về chủ sở hữu của chúng.

<a id="status-and-limits"></a>
**Trạng thái và giới hạn.** Đây là bản tiền phát hành. Hãy thử trên một bản sao của dự án trước: phê duyệt một kế hoạch sẽ thay đổi mô hình đang mở.

- Đã xác minh trên Revit thật: các kiểm tra chỉ đọc có giới hạn trong Revit 2024 ([báo cáo](../revit-addin-live-validation-2026-10-14.md)).
- Chưa xác minh trên phần mềm thật: thao tác ghi, rollback, khôi phục, Revit 2025 đến 2027, Rhino và Navisworks. CI biên dịch add-in cho cả bốn năm Revit nhưng không khởi động Revit. Xem [danh sách kiểm tra phát hành](../release-checklist.md).
- Trang này theo nhánh phát triển. Bản phát hành mới nhất có thể khác.

## Bắt đầu nhanh

**Trong 60 giây, không cần Revit (chế độ mock)**

1. Cài đặt [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Thêm máy chủ vào ứng dụng khách của bạn bằng đoạn JSON trong phần Thiết lập thủ công và đặt `"MCP_REVIT_MODE": "mock"`. Các nút cài đặt một cú nhấp bên dưới dùng chế độ `bridge`, vốn cần Revit.
3. Khởi động lại ứng dụng khách và yêu cầu nó liệt kê các công cụ, sau đó đọc tài liệu đang hoạt động. Chế độ mock trả về dữ liệu mẫu được tạo sẵn, không bao giờ là mô hình của bạn.

**Cài đặt một cú nhấp**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

Các nút này chỉ cần uv. Với Claude Desktop, hãy mở tệp `.mcpb` từ bản phát hành mới nhất. Workspace là `~/Documents/AEC Model Bridge` trừ khi bạn tự chỉ định.

**Thiết lập thủ công**

Thêm đoạn sau vào `claude_desktop_config.json`. Codex, Cursor, VS Code và các ứng dụng khách MCP khác dùng cùng các giá trị theo định dạng riêng của chúng ([cấu hình ứng dụng khách](../clients.md)). Hai biến thư mục là tùy chọn.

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

**Revit trực tiếp**

Làm việc trực tiếp với Revit cần Windows, Revit 2024 đến 2027 có bản quyền và add-in. Tải `AECModelBridge-Setup-<version>.exe` từ [bản phát hành mới nhất](https://github.com/Sam-AEC/aec-model-bridge/releases/latest), chạy tệp, chọn các phiên bản Revit của bạn và khởi động lại Revit. Trình cài đặt sẽ cài add-in và máy chủ Python đi kèm, và có thể thiết lập Claude Desktop và VS Code. Sau đó Revit hiển thị tab ribbon `AEC Bridge` cùng bảng phê duyệt.

[Hướng dẫn cài đặt](../install.md) trình bày cách build từ mã nguồn, các gói theo từng năm, cách cố định một năm Revit bằng `MCP_REVIT_HOST_VERSION`, kiểm tra tình trạng cầu nối và xử lý sự cố.

## Quy trình mẫu

| Quy trình | Yêu cầu mẫu | Công cụ sử dụng |
| --- | --- | --- |
| Rà soát mô hình | "Liệt kê các cảnh báo của tài liệu đang hoạt động và tìm các phần tử bị ảnh hưởng." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Cập nhật tham số | "Tìm các bức tường ở Level 02 và đề xuất cập nhật hàng loạt cho Comments." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Triển khai bản vẽ | "Tạo các sheet từ tệp CSV này và đặt các view." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| Rà soát IFC | "Hiển thị các tầng của tệp IFC này và báo cáo các lỗi xác thực lược đồ." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Một prompt đầu tiên cho Revit, tiếp theo là một lần sửa tham số đi qua bước phê duyệt:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Sau đó thử sửa một tham số, thay cao độ (level) và giá trị cho phù hợp với dự án của bạn:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

[Thư viện prompt](../prompts/README.md) có thêm ví dụ. Các mô-đun QA/QC và báo cáo dựa trên snapshot cần một snapshot đã lưu: luôn truyền `snapshot_id`.

### Tổng quan công cụ

| Lĩnh vực | Công cụ | Chức năng |
| --- | --- | --- |
| Revit | 112 | Đọc mô hình, chỉnh sửa phần tử, tham số, view, sheet, bảng thống kê (schedule), xuất dữ liệu, làm việc chung (worksharing) |
| Phê duyệt | 6 | Lập kế hoạch, xem xét, phê duyệt, thực thi và hoàn tác các thay đổi; hiển thị chính sách của workspace |
| Mô-đun | 130 | Kiểm tra snapshot, lưới tham số, kiểm tra QA/QC, recipe, báo cáo, vùng chọn |
| Rhino và Grasshopper | 19 | Hình học, layer, vật liệu, phép toán boolean |
| Speckle | 17 | Dự án, mô hình, phiên bản, gửi và nhận |
| Navisworks | 15 | Cây mô hình, viewpoint, kiểm tra va chạm (đang phát triển) |
| IFC | 7 | Đọc tệp IFC mà không cần Revit |
| Đồ thị, snapshot, xuất dữ liệu, tác vụ | 25 | Kiểm toán đồ thị, so sánh snapshot, xuất SQLite, tác vụ nền |

Cấu hình mặc định liệt kê 331 công cụ (đếm từ máy chủ hiện tại ở chế độ mock). [Tài liệu tham khảo công cụ](../tools-generated.md) liệt kê từng công cụ. Mỗi công cụ đều có chú thích MCP (`readOnlyHint`, `destructiveHint`), nên ứng dụng khách phân biệt được thao tác đọc với thao tác ghi.

Với những gì danh mục chưa bao quát, `revit_invoke_method` và `revit_execute_python` truy cập Revit API công khai với quyền hạn của tiến trình Revit. Chỉ dùng chúng với các ứng dụng khách và prompt mà bạn tin tưởng.

## Cách hoạt động

Ứng dụng khách MCP làm việc với một hub Python. Hub chuyển từng lệnh gọi đến nhà cung cấp sở hữu công cụ đó. Các nhà cung cấp cho ứng dụng máy tính giao tiếp qua localhost với một add-in nằm trong ứng dụng.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Kiến trúc: một ứng dụng khách MCP gọi hub Python, hub chuyển lệnh gọi đến các nhà cung cấp Revit, Rhino, Navisworks, IFC và Speckle." width="900">
  </picture>
</p>

### Cách phê duyệt hoạt động

- **Hai chế độ bạn sẽ dùng.** `look_only` cho phép trợ lý đọc và từ chối mọi công cụ làm thay đổi mô hình. `ask_first` (mặc định, còn được viết là `required`) cho phép trợ lý soạn các thay đổi, nhưng không có gì chạy cho đến khi một người phê duyệt. `auto` tắt bước kiểm tra, chỉ dành cho các pipeline được kiểm soát (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Chỉ con người phê duyệt.** Việc phê duyệt, từ chối và rollback kế hoạch không được cung cấp cho ứng dụng khách AI. Hãy phê duyệt trong bảng điều khiển Revit hoặc bằng lệnh `aec-model-bridge-approve`.
- **Không có gì tự áp dụng.** Một thay đổi chỉ chạy một lần, và chỉ khi nó khớp với một hành động đã phê duyệt của một kế hoạch đã phê duyệt.
- **Hoàn tác và hoàn nguyên.** Các hành động sửa tham số và chỉnh sửa mô hình chạy trong các transaction có tên của Revit, nên Ctrl+Z hoàn tác được chúng. Lưu, đồng bộ, script và việc xuất tệp thì không. Trợ lý có thể soạn một kế hoạch hoàn nguyên bằng `plan_revert` từ bằng chứng của một kế hoạch đã thực thi. Chưa cách hoàn tác hay hoàn nguyên nào được xác minh trong một phiên Revit thật (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Luồng phê duyệt: trợ lý soạn một kế hoạch, một người phê duyệt nó trong bảng điều khiển hoặc dòng lệnh, và hub chỉ chạy các hành động đã được phê duyệt." width="900">
  </picture>
</p>

Chi tiết: [vòng đời phê duyệt](../adr/0008-approval-gate-lifecycle.md), [gói bằng chứng và kế hoạch hoàn nguyên](../proof-and-revert.md) và [xem xét kế hoạch trong bảng điều khiển](../security.md#plan-review-in-the-panel).

## Bảo mật

- Cầu nối Revit chỉ lắng nghe trên localhost.
- Máy chủ chỉ đọc và ghi bên trong `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Các công cụ thay đổi mô hình cần một kế hoạch đã phê duyệt trừ khi bạn tắt phê duyệt.
- Việc phê duyệt ghi lại kênh (bảng điều khiển hoặc dòng lệnh) và tài khoản hệ điều hành của bạn. Nó không chứng minh ai đang gõ phím, vì vậy đừng cấp cho ứng dụng khách AI một shell trên tài khoản bạn dùng để phê duyệt.
- Các lệnh gọi công cụ được ghi vào nhật ký kiểm toán, và thông tin bí mật được che đi.

Chi tiết: [docs/security.md](../security.md) và [quyền riêng tư](../privacy.md). Để báo cáo lỗ hổng bảo mật, hãy làm theo [SECURITY.md](../../.github/SECURITY.md).

## Câu hỏi thường gặp

### AEC Model Bridge là gì?

Một máy chủ MCP mã nguồn mở cho phần mềm BIM. Model Context Protocol (MCP) là một tiêu chuẩn mở cho phép trợ lý AI gọi các công cụ trong phần mềm khác. Máy chủ này công bố các thao tác của Revit, Rhino, IFC và Speckle dưới dạng công cụ, và một add-in gốc chạy các công cụ Revit bên trong Revit.

### Có máy chủ MCP cho Rhino, Grasshopper, IFC, Speckle hay Navisworks không?

Có, chính là máy chủ này. Cùng máy chủ điều khiển Revit cũng có các công cụ Rhino và Grasshopper, một trình đọc IFC và các công cụ Speckle. Các công cụ Navisworks đã được đăng ký, nhưng add-in Navisworks chưa hoàn thiện. Xem [phần mềm được hỗ trợ](#phần-mềm-được-hỗ-trợ).

### Những trợ lý AI nào dùng được?

Bất kỳ ứng dụng khách MCP nào có thể khởi chạy máy chủ stdio cục bộ. Đã có tài liệu thiết lập cho Claude Desktop, VS Code với GitHub Copilot, Cursor và Codex. Windsurf, Cline, Roo Code, Continue, Zed, Claude Code và Gemini CLI nên hoạt động được nhưng chưa được kiểm thử ([khả năng tương thích](../compatibility.md)).

### AI có thể thay đổi mô hình của tôi mà không hỏi không?

Không ở chế độ mặc định. Các công cụ làm thay đổi mô hình bị chặn cho đến khi một người phê duyệt kế hoạch. Với `MCP_REVIT_APPROVAL_MODE=auto`, bước phê duyệt bị bỏ qua. Xem [Cách phê duyệt hoạt động](#cách-phê-duyệt-hoạt-động).

### Nó có gửi mô hình của tôi lên đám mây không?

Máy chủ, add-in và cầu nối chạy trên máy của bạn. Kết quả công cụ được gửi tới nhà cung cấp mô hình AI đứng sau ứng dụng khách của bạn. Các nhà cung cấp đám mây như Speckle chỉ chạy khi bạn cấu hình chúng.

### Tôi có thể dùng mà không có Revit không?

Có, với tệp IFC: nhà cung cấp IFC đọc cấu trúc và thuộc tính, truy vấn phần tử và xác thực lược đồ. Nó không chỉnh sửa tệp IFC. Chế độ mock cũng chạy không cần Revit và trả về dữ liệu mẫu. Làm việc trực tiếp với Revit cần Revit 2024 đến 2027 và add-in.

### Tôi có thể chạy nó cùng với máy chủ Revit MCP của Autodesk không?

Việc dùng cả hai trong một ứng dụng khách là UNVERIFIED. [Trang này](../run-beside-autodesk-revit-mcp.md) liệt kê các tiền tố tên công cụ và một cấu hình hai máy chủ.

### Nó có miễn phí không?

Có. Đây là mã nguồn mở theo GPL-3.0-or-later kèm Revit Linking Exception. Có giấy phép thương mại ([cấp phép](../../LICENSING.md)). Revit, Navisworks và Rhino là các sản phẩm riêng mà bạn tự mua bản quyền.

## Tài liệu

- [Hướng dẫn cài đặt](../install.md), [tài liệu tham khảo cấu hình](../configuration-reference.md) và [xử lý sự cố](../troubleshooting.md)
- [Tài liệu tham khảo công cụ](../tools-generated.md) và [thư viện prompt](../prompts/README.md)
- [Kiến trúc](../adr/0001-multi-provider-architecture.md) và [viết mô-đun](../module-authoring.md)
- [Bảo mật](../security.md) và [quyền riêng tư](../privacy.md)
- [Quản lý phiên bản](../versioning.md), [nhật ký thay đổi](../../CHANGELOG.md) và [danh sách kiểm tra phát hành](../release-checklist.md)
- [Hướng dẫn đóng góp](../../.github/CONTRIBUTING.md), [quy trình phát triển](../dev-workflow.md) và [Quy tắc ứng xử](../../.github/CODE_OF_CONDUCT.md)
- Dành cho tác nhân AI: [llms.txt](../../llms.txt) và [AGENTS.md](../../AGENTS.md)

## Dự án và giấy phép

Được xây dựng với Python SDK của [Model Context Protocol](https://modelcontextprotocol.io), [IfcOpenShell](https://ifcopenshell.org), [specklepy](https://github.com/specklesystems/specklepy), [IronPython](https://ironpython.net) và các thư viện khác. Dự án độc lập với mọi dự án hay nhà cung cấp được nêu ở đây và không được họ bảo trợ. Nội dung giấy phép và danh sách gói đầy đủ: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Cảm ơn [Yuhan Jiang](https://github.com/jyh100) về tập con công cụ cho Hermes Desktop ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)), và cảm ơn mọi người trên [trang những người đóng góp](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Được duy trì bởi [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later kèm Revit Linking Exception, hoặc giấy phép thương mại](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
