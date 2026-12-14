<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logosu: köprü kemerli izometrik bir model küpü" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | **Türkçe** | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> Bu çeviri yapay zekâ desteğiyle hazırlanmıştır. Esas kaynak İngilizce [README](../../README.md) dosyasıdır; düzeltmeler için pull request göndermekten çekinmeyin (bkz. [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Revit, Rhino, IFC ve Speckle için tek bir MCP sunucusu

**Yapay zekâ asistanları BIM modellerinizi okur ve denetler. Varsayılan olarak, siz bir planı onaylayana kadar Revit modelinizde hiçbir şey değişmez.**

AEC ve BIM için açık kaynaklı MCP sunucusu · Revit 2024 – 2027 · Rhino ve Grasshopper · IFC · Speckle · 331 araç · Claude, Codex, Cursor, Copilot ve diğer MCP istemcileri

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#desteklenen-yazılımlar)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Desteklenen yazılımlar](#desteklenen-yazılımlar) | [Başlangıç](#hızlı-başlangıç) | [Örnek iş akışları](#örnek-iş-akışları) | [Araçlar](../tools-generated.md) | [SSS](#sss) | [İndir](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Revit 2026'da Snowdon Towers örneğinin yanında kat kat inşa edilen ve ardından çevresinde dönülen, 30 katlı burgulu bir cam kule." width="420"></a>

<sub>Dev modu, Revit 2026.5: 30 katın döşemeleri, çekirdeği, kolonları ve giydirme cephesi <code>revit_execute_python</code> ile yerleştirildi. Her kareyi Revit oluşturdu. [MP4'ü izleyin](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Canlı Revit 2026: bir kişi panelde iki eylemli bir planı onaylar, Revit iki değeri de yazar ve tek bir Ctrl+Z planı geri alır." width="800"></a>

<sub>Autodesk Snowdon Towers örneği üzerinde Revit 2026.5 ekran kaydı; kesmeler dışında düzenlenmemiştir. [MP4'ü izleyin](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge, mimarlık, mühendislik ve inşaat yazılımları için açık kaynaklı
bir MCP (Model Context Protocol) sunucusudur. Tek bir yerel sunucu Claude,
Codex, Cursor, GitHub Copilot ve diğer MCP istemcilerine Autodesk Revit, Rhino
ve Grasshopper, IFC dosyaları ve Speckle için araçlar sağlar. Navisworks
üzerinde geliştirme sürüyor.

- **Okumalar hemen çalışır.** Uyarılar, elemanlar, parametreler, paftalar,
  görünümler, IFC yapısı ve özellikleri.
- **Yazmalar sizi bekler.** Asistan `plan_actions` ile bir plan taslağı
  hazırlar. Siz planı Revit panelinde incelersiniz. `execute_plan` planı ancak
  siz onayladıktan sonra uygular.
- **Yürütülen her plan bir kanıt dosyası bırakır.** Bu dosyadan bir geri alma
  planı hazırlanabilir; onu da aynı şekilde siz onaylarsınız.
- **Burada Revit yok mu?** IFC incelemesi ve mock modu Revit olmadan çalışır.
  [60 saniyede deneyin](#hızlı-başlangıç).

Bir asistanın model kalitesini denetlemesini ve düzeltmeleri hazırlamasını,
her değişikliği de bir insanın onaylamasını isteyen BIM koordinatörleri, BIM
yöneticileri ve hesaplamalı tasarımcılar içindir. Betik yazmanız gerekmez.

## Desteklenen yazılımlar

| Yazılım | Asistan ne yapabilir | Durum |
| --- | --- | --- |
| Autodesk Revit 2024–2027 | Açık modeli okur. Elemanları, parametreleri, görünümleri, paftaları ve çizelgeleri onaylanmış planlarla düzenler. | Kullanılabilir. Yerel C# eklentisi, Windows. |
| IFC dosyaları (IfcOpenShell) | Yapıyı ve özellikleri okur, elemanları sorgular, şemayı doğrular. | Kullanılabilir. Revit olmadan çalışır. Salt okunur. |
| Rhino ve Grasshopper | Geometri, katmanlar, malzemeler, boolean işlemleri. | Kullanılabilir. `localhost:3004` üzerinde Rhino köprü eklentisi gerekir. |
| Speckle | Projeler, modeller, sürümler, gönderme ve alma. | Kullanılabilir. Bir Speckle istemci kimliği gerekir. |
| Navisworks Manage | Model ağacı, bakış noktaları, çakışma testleri. | Geliştirme sürüyor. Araçlar kayıtlı; eklenti bitmedi. |
| Power BI | Dışa aktarılan QA verilerinden panolar. | Geliştirme sürüyor. Sağlayıcı hub'a kayıtlı değil. |
| Excel ve SQLite | `.xlsx` ve `.db` dosyaları olarak raporlar ve dışa aktarmalar. | Dışa aktarma olarak kullanılabilir. |

Yapay zekâ istemcileri: kurulum Claude Desktop, GitHub Copilot'lı VS Code,
Cursor ve Codex için belgelenmiştir. Yerel bir stdio sunucusu başlatabilen diğer
MCP istemcileri de çalışmalıdır ([uyumluluk](../compatibility.md)). Ürün adları
ve logolar sahiplerine aittir.

<a id="status-and-limits"></a>
**Durum ve sınırlar.** Bu bir ön sürümdür. Önce projenin bir kopyasında deneyin:
bir planı onaylamak açık modeli değiştirir.

- Canlı olarak doğrulandı: Revit 2024'te sınırlı, salt okunur kontroller
  ([rapor](../revit-addin-live-validation-2026-10-14.md)).
- Canlı olarak doğrulanmadı: yazma, geri alma, kurtarma, Revit 2025–2027, Rhino
  ve Navisworks. CI eklentiyi dört Revit yılı için de derler ama Revit'i
  başlatmaz. [Yayın kontrol listesine](../release-checklist.md) bakın.
- Bu sayfa geliştirme dalını izler. En son yayın farklı olabilir.

## Hızlı başlangıç

**60 saniyede, Revit olmadan (mock modu)**

1. [uv](https://docs.astral.sh/uv/getting-started/installation/) kurun.
2. Sunucuyu, Elle kurulum bölümündeki JSON ile istemcinize ekleyin ve
   `"MCP_REVIT_MODE": "mock"` ayarlayın. Aşağıdaki tek tıkla kurulum düğmeleri
   Revit gerektiren `bridge` modunu kullanır.
3. İstemciyi yeniden başlatın; ondan araçları listelemesini, ardından aktif
   belgeyi okumasını isteyin. Mock modu üretilmiş örnek veri döndürür, asla
   sizin modelinizi değil.

**Tek tıkla kurulum**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

Düğmeler yalnızca uv gerektirir. Claude Desktop için en son yayındaki `.mcpb`
dosyasını açın. Kendiniz belirlemediğiniz sürece çalışma alanı
`~/Documents/AEC Model Bridge` klasörüdür.

**Elle kurulum**

Bunu `claude_desktop_config.json` dosyasına ekleyin. Codex, Cursor, VS Code ve
diğer MCP istemcileri aynı değerleri kendi biçimlerinde kullanır
([istemci yapılandırmaları](../clients.md)). İki dizin değişkeni isteğe
bağlıdır.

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

**Canlı Revit**

Canlı Revit çalışması için Windows, lisanslı Revit 2024–2027 ve eklenti gerekir.
[En son yayından](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
`AECModelBridge-Setup-<version>.exe` dosyasını indirin, çalıştırın, Revit
sürümlerinizi seçin ve Revit'i yeniden başlatın. Kurulum programı eklentiyi ve
birlikte gelen Python sunucusunu kurar; Claude Desktop ile VS Code'u da
ayarlayabilir. Ardından Revit, onay panelini içeren bir `AEC Bridge` şerit
sekmesi gösterir.

[Kurulum kılavuzu](../install.md) kaynaktan derlemeyi, yıla özel paketleri,
`MCP_REVIT_HOST_VERSION` ile tek bir Revit yılına sabitlemeyi, köprü sağlık
kontrolünü ve sorun gidermeyi anlatır.

## Örnek iş akışları

| İş akışı | Örnek istek | Kullanılan araçlar |
| --- | --- | --- |
| Model incelemesi | "Aktif belgenin uyarılarını listele ve etkilenen elemanları bul." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Parametre güncellemeleri | "Level 02'deki duvarları bul ve Comments için toplu bir güncelleme öner." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Çizim üretimi | "Bu CSV'den paftalar (sheet) oluştur ve görünümleri yerleştir." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| IFC incelemesi | "Bu IFC dosyasının katlarını göster ve şema doğrulama sorunlarını raporla." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Revit için bir ilk prompt, ardından onaydan geçen bir parametre düzeltmesi:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Ardından bir parametre düzeltmesi deneyin; seviyeyi ve değeri projenize göre
değiştirin:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

[Prompt kitaplığında](../prompts/README.md) daha fazlası var. Snapshot tabanlı
QA/QC ve rapor modülleri kaydedilmiş bir snapshot gerektirir: `snapshot_id`
değerini her zaman verin.

### Araçlara genel bakış

| Alan | Araçlar | Ne yaparlar |
| --- | --- | --- |
| Revit | 112 | Modeli okuma; eleman, parametre, görünüm, pafta ve çizelge düzenleme; dışa aktarma; çalışma paylaşımı (worksharing) |
| Onay | 6 | Değişiklikleri planlama, inceleme, onaylama, çalıştırma ve geri alma; çalışma alanı politikasını gösterme |
| Modüller | 130 | Snapshot incelemesi, parametre ızgaraları, QA/QC kontrolleri, reçeteler, raporlar, seçimler |
| Rhino ve Grasshopper | 19 | Geometri, katmanlar, malzemeler, boolean işlemleri |
| Speckle | 17 | Projeler, modeller, sürümler, gönderme ve alma |
| Navisworks | 15 | Model ağacı, bakış noktaları, çakışma testleri (geliştirme sürüyor) |
| IFC | 7 | IFC dosyalarını Revit olmadan okuma |
| Grafik, snapshot'lar, dışa aktarmalar, işler | 25 | Grafik denetimleri, snapshot farkları, SQLite dışa aktarma, arka plan işleri |

Varsayılan kurulumda 331 araç listelenir (mock modundaki mevcut sunucudan
sayılmıştır). [Araç başvurusu](../tools-generated.md) tüm araçları listeler. Her
araç MCP ek açıklamaları (`readOnlyHint`, `destructiveHint`) taşır; böylece
istemciler okuma ile yazmayı ayırt edebilir.

Kataloğun kapsamadığı durumlar için `revit_invoke_method` ve
`revit_execute_python`, Revit işleminin izinleriyle genel Revit API'sine erişir.
Bunları yalnızca güvendiğiniz istemciler ve prompt'larla kullanın.

## Nasıl çalışır

MCP istemcisi tek bir Python hub'ıyla konuşur; hub her çağrıyı aracın sahibi
olan sağlayıcıya yönlendirir. Masaüstü sağlayıcıları, uygulamanın içindeki bir
eklentiyle localhost üzerinden haberleşir.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Mimari: bir MCP istemcisi Python hub'ını çağırır; hub çağrıları Revit, Rhino, Navisworks, IFC ve Speckle sağlayıcılarına yönlendirir." width="900">
  </picture>
</p>

### Onay nasıl çalışır

- **Kullanacağınız iki mod.** `look_only` asistanın okumasına izin verir ve
  modeli değiştiren her aracı reddeder. `ask_first` (varsayılan; `required`
  olarak da yazılır) değişiklik taslağı hazırlamasına izin verir, ancak bir
  insan onaylayana kadar hiçbir şey çalışmaz. `auto` denetimi kapatır; yalnızca
  kontrollü pipeline'lar içindir (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Yalnızca bir insan onaylar.** Planları onaylama, reddetme ve geri alma
  yapay zekâ istemcilerine sunulmaz. Revit panelinde veya
  `aec-model-bridge-approve` komutuyla onaylayın.
- **Hiçbir şey kendiliğinden uygulanmaz.** Bir değişiklik bir kez çalışır;
  o da yalnızca onaylanmış bir planın onaylanmış bir eylemiyle eşleşiyorsa.
- **Geri alma ve geri döndürme.** Parametre ve model düzenleme eylemleri
  adlandırılmış Revit transaction'ları içinde çalışır, bu yüzden Ctrl+Z onları
  geri alır. Kaydetme, senkronizasyon, betikler ve dosya çıktısı bunun
  kapsamında değildir. Asistan, yürütülmüş bir planın kanıtından `plan_revert`
  ile bir geri alma planı taslağı hazırlayabilir. Hiçbir geri alma veya geri
  döndürme yolu canlı bir Revit oturumunda doğrulanmamıştır (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Onay akışı: asistan bir plan taslağı hazırlar, bir insan planı panelde veya komut satırında onaylar ve hub yalnızca onaylanan eylemleri çalıştırır." width="900">
  </picture>
</p>

Ayrıntılar: [onay yaşam döngüsü](../adr/0008-approval-gate-lifecycle.md),
[kanıt paketleri ve geri alma planları](../proof-and-revert.md) ve
[panelde plan incelemesi](../security.md#plan-review-in-the-panel).

## Güvenlik

- Revit köprüsü yalnızca localhost'u dinler.
- Sunucu yalnızca `MCP_REVIT_ALLOWED_DIRECTORIES` içinde okur ve yazar.
- Onayı kapatmadığınız sürece modeli değiştiren araçlar onaylanmış bir plan
  gerektirir.
- Onay, kanalı (panel veya komut satırı) ve işletim sistemi hesabınızı
  kaydeder. Klavyenin başında kimin olduğunu kanıtlamaz; bu yüzden onay
  verdiğiniz hesapta bir yapay zekâ istemcisine shell erişimi vermeyin.
- Araç çağrıları bir denetim günlüğüne yazılır ve gizli bilgiler maskelenir.

Ayrıntılar: [docs/security.md](../security.md) ve [gizlilik](../privacy.md). Bir
güvenlik açığı bildirmek için [SECURITY.md](../../.github/SECURITY.md) belgesini
izleyin.

## SSS

### AEC Model Bridge nedir?

BIM yazılımları için açık kaynaklı bir MCP sunucusudur. Model Context Protocol
(MCP), yapay zekâ asistanlarının başka yazılımlardaki araçları çağırmasını
sağlayan açık bir standarttır. Bu sunucu Revit, Rhino, IFC ve Speckle
işlemlerini araç olarak sunar; Revit işlemlerini de yerel bir eklenti Revit
içinde çalıştırır.

### Rhino, Grasshopper, IFC, Speckle veya Navisworks için bir MCP sunucusu var mı?

Evet, bu sunucu. Revit'i yöneten aynı sunucuda Rhino ve Grasshopper araçları,
bir IFC okuyucusu ve Speckle araçları da vardır. Navisworks araçları kayıtlıdır,
ancak Navisworks eklentisi bitmemiştir.
[Desteklenen yazılımlara](#desteklenen-yazılımlar) bakın.

### Hangi yapay zekâ asistanlarıyla çalışır?

Yerel bir stdio sunucusu başlatabilen her MCP istemcisiyle. Kurulum Claude
Desktop, GitHub Copilot'lı VS Code, Cursor ve Codex için belgelenmiştir.
Windsurf, Cline, Roo Code, Continue, Zed, Claude Code ve Gemini CLI'ın da
çalışması beklenir, ancak test edilmemiştir
([uyumluluk](../compatibility.md)).

### Yapay zekâ modelimi sormadan değiştirebilir mi?

Varsayılan modda hayır. Modeli değiştiren araçlar, bir insan bir planı
onaylayana kadar engellenir. `MCP_REVIT_APPROVAL_MODE=auto` ile onay atlanır.
[Onay nasıl çalışır](#onay-nasıl-çalışır) bölümüne bakın.

### Modelimi buluta gönderir mi?

Sunucu, eklenti ve köprü makinenizde çalışır. Araç sonuçları istemcinizin
arkasındaki model sağlayıcısına gider. Speckle gibi bulut sağlayıcıları yalnızca
siz yapılandırdığınızda çalışır.

### Revit olmadan kullanabilir miyim?

Evet, IFC dosyaları için: IFC sağlayıcısı yapıyı ve özellikleri okur, elemanları
sorgular ve şemayı doğrular. IFC dosyalarını düzenlemez. Mock modu da Revit
olmadan çalışır ve örnek veri döndürür. Canlı Revit çalışması için Revit
2024–2027 ve eklenti gerekir.

### Autodesk'in Revit MCP sunucusuyla yan yana çalıştırabilir miyim?

İkisini tek bir istemcide kullanmak UNVERIFIED durumundadır.
[Bu sayfa](../run-beside-autodesk-revit-mcp.md) araç adı öneklerini ve iki
sunuculu bir yapılandırmayı listeler.

### Ücretsiz mi?

Evet. Revit Linking Exception ile GPL-3.0-or-later lisansı altında açık
kaynaklıdır. Ticari lisans da mevcuttur ([lisanslama](../../LICENSING.md)).
Revit, Navisworks ve Rhino, lisansını kendinizin aldığı ayrı ürünlerdir.

## Dokümantasyon

- [Kurulum kılavuzu](../install.md), [yapılandırma başvurusu](../configuration-reference.md) ve [sorun giderme](../troubleshooting.md)
- [Araç başvurusu](../tools-generated.md) ve [prompt kitaplığı](../prompts/README.md)
- [Mimari](../adr/0001-multi-provider-architecture.md) ve [modül yazımı](../module-authoring.md)
- [Güvenlik](../security.md) ve [gizlilik](../privacy.md)
- [Sürümleme](../versioning.md), [değişiklik günlüğü](../../CHANGELOG.md) ve [yayın kontrol listesi](../release-checklist.md)
- [Katkıda bulunma](../../.github/CONTRIBUTING.md), [geliştirme iş akışı](../dev-workflow.md) ve [Davranış Kuralları](../../.github/CODE_OF_CONDUCT.md)
- Yapay zekâ ajanları için: [llms.txt](../../llms.txt) ve [AGENTS.md](../../AGENTS.md)

## Proje ve lisans

[Model Context Protocol](https://modelcontextprotocol.io) Python SDK'sı,
[IfcOpenShell](https://ifcopenshell.org),
[specklepy](https://github.com/specklesystems/specklepy),
[IronPython](https://ironpython.net) ve başka kütüphanelerle geliştirilmiştir.
Burada adı geçen hiçbir projeye veya üreticiye bağlı değildir ve onlar
tarafından desteklenmemektedir. Lisans metinleri ve tam paket listesi:
[THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Hermes Desktop araç alt kümesi için [Yuhan Jiang](https://github.com/jyh100)'a ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)) ve [katkıda bulunanlar sayfasındaki](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors) herkese teşekkürler.

[A. Sam Mohammad](https://github.com/Sam-AEC) tarafından sürdürülmektedir.
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[Revit Linking Exception ile GPL-3.0-or-later veya ticari lisans](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
