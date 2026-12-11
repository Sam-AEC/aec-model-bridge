<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | **Bahasa Indonesia** | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> Terjemahan ini dibuat dengan bantuan AI. README bahasa Inggris ([README](../../README.md)) adalah sumber acuan; koreksi sangat kami hargai melalui pull request (lihat [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Satu server MCP untuk Revit, Rhino, IFC, dan Speckle

**Asisten AI membaca dan memeriksa model BIM Anda. Secara default, tidak ada yang berubah di model Revit Anda sampai Anda menyetujui sebuah rencana.**

Server MCP sumber terbuka untuk AEC dan BIM · Revit 2024 – 2027 · Rhino dan Grasshopper · IFC · Speckle · 331 tool · Claude, Codex, Cursor, Copilot, dan klien MCP lainnya

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#perangkat-lunak-yang-didukung)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Perangkat lunak yang didukung](#perangkat-lunak-yang-didukung) | [Mulai](#mulai-cepat) | [Contoh alur kerja](#contoh-alur-kerja) | [Tool](../tools-generated.md) | [FAQ](#faq) | [Unduh](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Menara kaca berpuntir 30 lantai dibangun lantai demi lantai di Revit 2026 di samping sampel Snowdon Towers, lalu diputar mengelilinginya." width="420"></a>

<sub>Mode Dev, Revit 2026.5: 30 lantai berisi pelat, core, kolom, dan curtain wall ditempatkan melalui <code>revit_execute_python</code>. Setiap frame dirender oleh Revit. [Tonton MP4](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Revit 2026 secara langsung: seseorang menyetujui rencana berisi dua aksi di panel, Revit menulis kedua nilai, dan satu Ctrl+Z membatalkan rencana itu." width="800"></a>

<sub>Rekaman layar Revit 2026.5 pada sampel Autodesk Snowdon Towers, tanpa penyuntingan selain pemotongan. [Tonton MP4](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge adalah server MCP (Model Context Protocol) sumber terbuka untuk
perangkat lunak arsitektur, teknik, dan konstruksi. Satu server lokal memberi
Claude, Codex, Cursor, GitHub Copilot, dan klien MCP lain tool untuk Autodesk
Revit, Rhino dan Grasshopper, file IFC, dan Speckle. Navisworks masih dalam
pengerjaan.

- **Operasi baca langsung berjalan.** Peringatan, elemen, parameter, sheet,
  view, struktur dan properti IFC.
- **Operasi tulis menunggu Anda.** Asisten menyusun rencana dengan
  `plan_actions`. Anda meninjaunya di panel Revit. `execute_plan` baru
  menerapkannya setelah Anda menyetujui.
- **Setiap rencana yang dieksekusi meninggalkan file bukti** yang dapat menjadi
  dasar rencana pembalikan, yang Anda setujui dengan cara yang sama.
- **Tidak ada Revit di sini?** Tinjauan IFC dan mode mock berjalan tanpa Revit.
  [Coba dalam 60 detik](#mulai-cepat).

Proyek ini ditujukan bagi koordinator BIM, manajer BIM, dan desainer
komputasional yang ingin asisten memeriksa kualitas model dan menyiapkan
perbaikan, sementara manusia menyetujui setiap perubahan. Anda tidak perlu
menulis skrip.

## Perangkat lunak yang didukung

| Perangkat lunak | Yang dapat dilakukan asisten | Status |
| --- | --- | --- |
| Autodesk Revit 2024 sampai 2027 | Membaca model yang terbuka. Mengedit elemen, parameter, view, sheet, dan schedule melalui rencana yang disetujui. | Tersedia. Add-in C# native, Windows. |
| File IFC (IfcOpenShell) | Membaca struktur dan properti, mengkueri elemen, memvalidasi skema. | Tersedia. Berjalan tanpa Revit. Hanya baca. |
| Rhino dan Grasshopper | Geometri, layer, material, operasi boolean. | Tersedia. Memerlukan add-in bridge Rhino di `localhost:3004`. |
| Speckle | Proyek, model, versi, kirim dan terima. | Tersedia. Memerlukan client ID Speckle. |
| Navisworks Manage | Model tree, viewpoint, uji clash. | Dalam pengerjaan. Tool sudah terdaftar; add-in belum selesai. |
| Power BI | Dasbor dari data QA yang diekspor. | Dalam pengerjaan. Provider belum terdaftar di hub. |
| Excel dan SQLite | Laporan dan ekspor sebagai file `.xlsx` dan `.db`. | Tersedia sebagai ekspor. |

Klien AI: pengaturan didokumentasikan untuk Claude Desktop, VS Code dengan
GitHub Copilot, Cursor, dan Codex. Klien MCP lain yang dapat menjalankan server
stdio lokal seharusnya dapat bekerja ([kompatibilitas](../compatibility.md)).
Nama produk dan logo adalah milik pemiliknya masing-masing.

<a id="status-and-limits"></a>
**Status dan batasan.** Ini adalah versi pra-rilis. Coba dulu pada salinan
proyek: menyetujui rencana akan mengubah model yang terbuka.

- Sudah diverifikasi secara langsung: pemeriksaan hanya baca yang terbatas di
  Revit 2024 ([laporan](../revit-addin-live-validation-2026-10-14.md)).
- Belum diverifikasi secara langsung: penulisan, rollback, pemulihan, Revit 2025
  sampai 2027, Rhino, dan Navisworks. CI mengompilasi add-in untuk keempat tahun
  Revit tetapi tidak menjalankan Revit. Lihat
  [daftar periksa rilis](../release-checklist.md).
- Halaman ini mengikuti branch pengembangan. Rilis terbaru bisa berbeda.

## Mulai cepat

**Dalam 60 detik, tanpa Revit (mode mock)**

1. Pasang [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Tambahkan server ke klien Anda dengan JSON di bagian Pengaturan manual dan
   atur `"MCP_REVIT_MODE": "mock"`. Tombol sekali klik di bawah memakai mode
   `bridge`, yang memerlukan Revit.
3. Mulai ulang klien dan minta klien menampilkan daftar tool, lalu membaca
   dokumen aktif. Mode mock mengembalikan data contoh buatan, bukan model Anda.

**Instalasi sekali klik**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

Tombol ini hanya membutuhkan uv. Untuk Claude Desktop, buka file `.mcpb` dari
rilis terbaru. Workspace-nya adalah `~/Documents/AEC Model Bridge` kecuali Anda
menentukan sendiri.

**Pengaturan manual**

Tambahkan ini ke `claude_desktop_config.json`. Codex, Cursor, VS Code, dan klien
MCP lain memakai nilai yang sama dalam formatnya masing-masing
([konfigurasi klien](../clients.md)). Kedua variabel direktori bersifat
opsional.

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

**Revit secara langsung**

Pekerjaan Revit secara langsung memerlukan Windows, Revit 2024 sampai 2027
berlisensi, dan add-in. Unduh `AECModelBridge-Setup-<version>.exe` dari
[rilis terbaru](https://github.com/Sam-AEC/aec-model-bridge/releases/latest),
jalankan, pilih versi Revit Anda, lalu mulai ulang Revit. Installer ini memasang
add-in dan server Python bawaan, serta dapat menyiapkan Claude Desktop dan
VS Code. Revit kemudian menampilkan tab ribbon `AEC Bridge` dengan panel
persetujuan.

[Panduan instalasi](../install.md) membahas build dari sumber, paket per tahun,
mengunci satu tahun Revit dengan `MCP_REVIT_HOST_VERSION`, pemeriksaan kesehatan
bridge, dan pemecahan masalah.

## Contoh alur kerja

| Alur kerja | Contoh permintaan | Tool yang dipakai |
| --- | --- | --- |
| Tinjauan model | "Daftarkan peringatan dokumen aktif dan temukan elemen yang terdampak." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Pembaruan parameter | "Cari dinding di Level 02 dan usulkan pembaruan massal untuk Comments." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Produksi gambar | "Buat sheet dari CSV ini dan tempatkan view-nya." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| Tinjauan IFC | "Tampilkan lantai (storey) pada file IFC ini dan laporkan masalah validasi skema." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Prompt pertama untuk Revit, lalu koreksi parameter yang melewati persetujuan:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Lalu coba koreksi parameter, dengan mengganti level dan nilainya sesuai proyek
Anda:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

[Pustaka prompt](../prompts/README.md) berisi contoh lainnya. Modul QA/QC dan
laporan berbasis snapshot memerlukan snapshot tersimpan: selalu sertakan
`snapshot_id`.

### Ringkasan tool

| Bidang | Tool | Fungsinya |
| --- | --- | --- |
| Revit | 112 | Membaca model, mengedit elemen, parameter, view, sheet, schedule, ekspor, worksharing |
| Persetujuan | 6 | Merencanakan, meninjau, menyetujui, menjalankan, dan membatalkan perubahan; menampilkan kebijakan workspace |
| Modul | 130 | Inspeksi snapshot, grid parameter, pemeriksaan QA/QC, resep, laporan, seleksi |
| Rhino dan Grasshopper | 19 | Geometri, layer, material, operasi boolean |
| Speckle | 17 | Proyek, model, versi, kirim dan terima |
| Navisworks | 15 | Model tree, viewpoint, uji clash (dalam pengerjaan) |
| IFC | 7 | Membaca file IFC tanpa Revit |
| Graf, snapshot, ekspor, job | 25 | Audit graf, selisih snapshot, ekspor SQLite, job latar belakang |

Ada 331 tool yang terdaftar pada pengaturan default (dihitung dari server saat
ini dalam mode mock). [Referensi tool](../tools-generated.md) mencantumkan
setiap tool. Setiap tool membawa anotasi MCP (`readOnlyHint`,
`destructiveHint`), sehingga klien dapat membedakan operasi baca dari tulis.

Untuk hal yang tidak tercakup katalog, `revit_invoke_method` dan
`revit_execute_python` menjangkau Revit API publik dengan izin yang sama dengan
proses Revit. Gunakan hanya dengan klien dan prompt yang Anda percaya.

## Cara kerja

Klien MCP berbicara dengan satu hub Python, yang meneruskan setiap panggilan ke
provider pemilik tool tersebut. Provider desktop berkomunikasi melalui localhost
dengan add-in di dalam aplikasi.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Arsitektur: klien MCP memanggil hub Python, yang meneruskan panggilan ke provider Revit, Rhino, Navisworks, IFC, dan Speckle." width="900">
  </picture>
</p>

### Cara kerja persetujuan

- **Dua mode yang akan Anda pakai.** `look_only` mengizinkan asisten membaca dan
  menolak setiap tool yang mengubah model. `ask_first` (mode default, juga
  ditulis `required`) mengizinkannya menyusun perubahan, tetapi tidak ada yang
  berjalan sampai seseorang menyetujui. `auto` mematikan pemeriksaan ini, hanya
  untuk pipeline yang terkendali (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Hanya manusia yang menyetujui.** Menyetujui, menolak, dan melakukan rollback
  rencana tidak ditawarkan kepada klien AI. Setujui di panel Revit atau dengan
  perintah `aec-model-bridge-approve`.
- **Tidak ada yang diterapkan dengan sendirinya.** Sebuah perubahan berjalan
  satu kali, dan hanya jika cocok dengan aksi yang disetujui dari rencana yang
  disetujui.
- **Undo dan pembalikan.** Aksi parameter dan pengeditan model berjalan dalam
  transaksi Revit bernama, sehingga Ctrl+Z membatalkannya. Simpan, sinkronisasi,
  skrip, dan keluaran file tidak tercakup. Asisten dapat menyusun rencana
  pembalikan dengan `plan_revert` dari bukti rencana yang sudah dieksekusi.
  Belum ada jalur undo atau pembalikan yang diverifikasi di sesi Revit langsung
  (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Alur persetujuan: asisten menyusun rencana, seseorang menyetujuinya di panel atau lewat baris perintah, dan hub hanya menjalankan aksi yang disetujui." width="900">
  </picture>
</p>

Detail: [siklus hidup persetujuan](../adr/0008-approval-gate-lifecycle.md),
[bundel bukti dan rencana pembalikan](../proof-and-revert.md), dan
[tinjauan rencana di panel](../security.md#plan-review-in-the-panel).

## Keamanan

- Bridge Revit hanya mendengarkan di localhost.
- Server hanya membaca dan menulis di dalam `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Tool yang mengubah model memerlukan rencana yang disetujui kecuali Anda
  mematikan persetujuan.
- Persetujuan mencatat salurannya (panel atau baris perintah) dan akun sistem
  operasi Anda. Persetujuan tidak membuktikan siapa yang mengetik, jadi jangan
  beri klien AI akses shell pada akun yang Anda pakai untuk menyetujui.
- Panggilan tool dicatat dalam log audit, dan rahasia disamarkan.

Detail: [docs/security.md](../security.md) dan [privasi](../privacy.md). Untuk
melaporkan kerentanan, ikuti [SECURITY.md](../../.github/SECURITY.md).

## FAQ

### Apa itu AEC Model Bridge?

Server MCP sumber terbuka untuk perangkat lunak BIM. Model Context Protocol
(MCP) adalah standar terbuka yang memungkinkan asisten AI memanggil tool di
perangkat lunak lain. Server ini menyediakan operasi Revit, Rhino, IFC, dan
Speckle sebagai tool, dan add-in native menjalankan operasi Revit di dalam
Revit.

### Apakah ada server MCP untuk Rhino, Grasshopper, IFC, Speckle, atau Navisworks?

Ya, server ini. Server yang sama yang mengendalikan Revit juga memiliki tool
Rhino dan Grasshopper, pembaca IFC, dan tool Speckle. Tool Navisworks sudah
terdaftar, tetapi add-in Navisworks belum selesai. Lihat
[perangkat lunak yang didukung](#perangkat-lunak-yang-didukung).

### Asisten AI apa saja yang bisa dipakai?

Klien MCP apa pun yang dapat menjalankan server stdio lokal. Pengaturan
didokumentasikan untuk Claude Desktop, VS Code dengan GitHub Copilot, Cursor,
dan Codex. Windsurf, Cline, Roo Code, Continue, Zed, Claude Code, dan Gemini CLI
seharusnya dapat bekerja tetapi belum diuji
([kompatibilitas](../compatibility.md)).

### Bisakah AI mengubah model saya tanpa bertanya?

Tidak pada mode default. Tool yang mengubah model diblokir sampai seseorang
menyetujui sebuah rencana. Dengan `MCP_REVIT_APPROVAL_MODE=auto`, persetujuan
dilewati. Lihat [Cara kerja persetujuan](#cara-kerja-persetujuan).

### Apakah model saya dikirim ke cloud?

Server, add-in, dan bridge berjalan di komputer Anda. Hasil tool dikirim ke
penyedia model di balik klien Anda. Provider cloud seperti Speckle hanya
berjalan jika Anda mengonfigurasinya.

### Bisakah dipakai tanpa Revit?

Ya, untuk file IFC: provider IFC membaca struktur dan properti, mengkueri
elemen, dan memvalidasi skema. Provider ini tidak mengedit file IFC. Mode mock
juga berjalan tanpa Revit dan mengembalikan data contoh. Pekerjaan Revit secara
langsung memerlukan Revit 2024 sampai 2027 dan add-in.

### Bisakah dijalankan berdampingan dengan server MCP Revit dari Autodesk?

Memakai keduanya dalam satu klien masih UNVERIFIED.
[Halaman ini](../run-beside-autodesk-revit-mcp.md) mencantumkan prefiks nama
tool dan konfigurasi dua server.

### Apakah gratis?

Ya. Proyek ini bersumber terbuka di bawah GPL-3.0-or-later dengan Revit Linking
Exception. Lisensi komersial tersedia ([lisensi](../../LICENSING.md)). Revit,
Navisworks, dan Rhino adalah produk terpisah yang lisensinya Anda urus sendiri.

## Dokumentasi

- [Panduan instalasi](../install.md), [referensi konfigurasi](../configuration-reference.md), dan [pemecahan masalah](../troubleshooting.md)
- [Referensi tool](../tools-generated.md) dan [pustaka prompt](../prompts/README.md)
- [Arsitektur](../adr/0001-multi-provider-architecture.md) dan [penulisan modul](../module-authoring.md)
- [Keamanan](../security.md) dan [privasi](../privacy.md)
- [Versioning](../versioning.md), [catatan perubahan](../../CHANGELOG.md), dan [daftar periksa rilis](../release-checklist.md)
- [Kontribusi](../../.github/CONTRIBUTING.md), [alur kerja pengembangan](../dev-workflow.md), dan [Kode Etik](../../.github/CODE_OF_CONDUCT.md)
- Untuk agen AI: [llms.txt](../../llms.txt) dan [AGENTS.md](../../AGENTS.md)

## Proyek dan lisensi

Dibangun dengan SDK Python
[Model Context Protocol](https://modelcontextprotocol.io),
[IfcOpenShell](https://ifcopenshell.org),
[specklepy](https://github.com/specklesystems/specklepy),
[IronPython](https://ironpython.net), dan lainnya. Proyek ini independen dari,
dan tidak didukung oleh, proyek atau vendor mana pun yang disebut di sini. Teks
lisensi dan daftar paket lengkap:
[THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Terima kasih kepada [Yuhan Jiang](https://github.com/jyh100) atas subset tool Hermes Desktop ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)), dan kepada semua orang di [halaman kontributor](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Dikelola oleh [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later dengan Revit Linking Exception, atau lisensi komersial](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
