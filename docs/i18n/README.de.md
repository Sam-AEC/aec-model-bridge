<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | **Deutsch** | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> Diese Übersetzung wurde mit KI-Unterstützung erstellt. Maßgeblich ist die englische [README](../../README.md); Korrekturen sind per Pull Request willkommen (siehe [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Ein MCP-Server für Revit, Rhino, IFC und Speckle

**KI-Assistenten lesen und prüfen Ihre BIM-Modelle. Standardmäßig ändert sich nichts an Ihrem Revit-Modell, bis Sie einen Plan freigeben.**

Open-Source-MCP-Server für AEC und BIM · Revit 2024 – 2027 · Rhino und Grasshopper · IFC · Speckle · 331 Werkzeuge · Claude, Codex, Cursor, Copilot und andere MCP-Clients

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#unterstützte-software)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Unterstützte Software](#unterstützte-software) | [Erste Schritte](#schnellstart) | [Beispiel-Workflows](#beispiel-workflows) | [Werkzeuge](../tools-generated.md) | [FAQ](#faq) | [Download](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Ein 30-geschossiger, in sich gedrehter Glasturm wird in Revit 2026 neben dem Beispielprojekt Snowdon Towers Geschoss für Geschoss aufgebaut und danach umkreist." width="420"></a>

<sub>Dev-Modus, Revit 2026.5: 30 Geschosse mit Decken, Kern, Stützen und Vorhangfassade, platziert über <code>revit_execute_python</code>. Jedes Einzelbild wurde von Revit gerendert. [MP4 ansehen](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Revit 2026 live: Eine Person gibt im Panel einen Plan mit zwei Aktionen frei, Revit schreibt beide Werte, und ein einziges Strg+Z macht den Plan rückgängig." width="800"></a>

<sub>Bildschirmaufnahme von Revit 2026.5 mit dem Autodesk-Beispielprojekt Snowdon Towers, bis auf Schnitte unbearbeitet. [MP4 ansehen](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge ist ein Open-Source-MCP-Server (Model Context Protocol) für Software aus Architektur, Ingenieurwesen und Bauwesen. Ein lokaler Server stellt Claude, Codex, Cursor, GitHub Copilot und anderen MCP-Clients Werkzeuge für Autodesk Revit, Rhino und Grasshopper, IFC-Dateien und Speckle bereit. Navisworks ist in Arbeit.

- **Lesezugriffe laufen sofort.** Warnungen, Elemente, Parameter, Pläne, Ansichten, IFC-Struktur und -Eigenschaften.
- **Schreibzugriffe warten auf Sie.** Der Assistent entwirft mit `plan_actions` einen Plan. Sie prüfen ihn im Revit-Panel. `execute_plan` wendet ihn erst nach Ihrer Freigabe an.
- **Jeder ausgeführte Plan hinterlässt eine Nachweisdatei.** Aus ihr kann ein Revert-Plan entstehen, den Sie auf dieselbe Weise freigeben.
- **Kein Revit zur Hand?** Die IFC-Prüfung und der Mock-Modus laufen ohne Revit. [In 60 Sekunden ausprobieren](#schnellstart).

Das Projekt richtet sich an BIM-Koordinatoren, BIM-Manager und Computational Designer, die einen Assistenten die Modellqualität prüfen und Korrekturen vorbereiten lassen möchten, während ein Mensch jede Änderung freigibt. Sie müssen keine Skripte schreiben.

## Unterstützte Software

| Software | Was ein Assistent tun kann | Status |
| --- | --- | --- |
| Autodesk Revit 2024 bis 2027 | Das geöffnete Modell lesen. Elemente, Parameter, Ansichten, Pläne und Bauteillisten über freigegebene Pläne bearbeiten. | Verfügbar. Natives C#-Add-in, Windows. |
| IFC-Dateien (IfcOpenShell) | Struktur und Eigenschaften lesen, Elemente abfragen, das Schema validieren. | Verfügbar. Läuft ohne Revit. Nur lesend. |
| Rhino und Grasshopper | Geometrie, Layer, Materialien, boolesche Operationen. | Verfügbar. Benötigt das Rhino-Bridge-Add-in auf `localhost:3004`. |
| Speckle | Projekte, Modelle, Versionen, Senden und Empfangen. | Verfügbar. Benötigt eine Speckle-Client-ID. |
| Navisworks Manage | Modellbaum, Ansichtspunkte, Kollisionsprüfungen. | In Arbeit. Die Werkzeuge sind registriert; das Add-in ist nicht fertig. |
| Power BI | Dashboards aus exportierten QA-Daten. | In Arbeit. Der Provider ist nicht im Hub registriert. |
| Excel und SQLite | Berichte und Exporte als `.xlsx`- und `.db`-Dateien. | Als Export verfügbar. |

KI-Clients: Die Einrichtung ist für Claude Desktop, VS Code mit GitHub Copilot, Cursor und Codex dokumentiert. Andere MCP-Clients, die einen lokalen stdio-Server starten, sollten funktionieren ([Kompatibilität](../compatibility.md)). Produktnamen und Logos gehören ihren jeweiligen Inhabern.

<a id="status-and-limits"></a>
**Status und Grenzen.** Dies ist eine Vorabversion. Probieren Sie sie zuerst an einer Kopie eines Projekts aus: Die Freigabe eines Plans ändert das geöffnete Modell.

- Live geprüft: begrenzte, rein lesende Prüfungen in Revit 2024 ([Bericht](../revit-addin-live-validation-2026-10-14.md)).
- Nicht live geprüft: Schreibvorgänge, Rollback, Wiederherstellung, Revit 2025 bis 2027, Rhino und Navisworks. Die CI kompiliert das Add-in für alle vier Revit-Jahre, startet Revit aber nicht. Siehe die [Release-Checkliste](../release-checklist.md).
- Diese Seite folgt dem Entwicklungszweig. Das neueste Release kann abweichen.

## Schnellstart

**In 60 Sekunden, ohne Revit (Mock-Modus)**

1. Installieren Sie [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Fügen Sie den Server mit dem JSON unter „Manuelle Einrichtung“ zu Ihrem Client hinzu und setzen Sie `"MCP_REVIT_MODE": "mock"`. Die Ein-Klick-Schaltflächen unten verwenden den Modus `bridge`, der Revit benötigt.
3. Starten Sie den Client neu und bitten Sie ihn, die Werkzeuge aufzulisten und dann das aktive Dokument zu lesen. Der Mock-Modus liefert generierte Beispieldaten, nie Ihr Modell.

**Installation mit einem Klick**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

Die Schaltflächen benötigen nur uv. Für Claude Desktop öffnen Sie die `.mcpb`-Datei aus dem neuesten Release. Der Arbeitsbereich ist `~/Documents/AEC Model Bridge`, sofern Sie keinen eigenen festlegen.

**Manuelle Einrichtung**

Fügen Sie Folgendes in `claude_desktop_config.json` ein. Codex, Cursor, VS Code und andere MCP-Clients verwenden dieselben Werte in ihrem eigenen Format ([Client-Konfigurationen](../clients.md)). Die beiden Verzeichnisvariablen sind optional.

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

**Revit live**

Für die Arbeit mit einem laufenden Revit benötigen Sie Windows, ein lizenziertes Revit 2024 bis 2027 und das Add-in. Laden Sie `AECModelBridge-Setup-<version>.exe` vom [neuesten Release](https://github.com/Sam-AEC/aec-model-bridge/releases/latest) herunter, führen Sie die Datei aus, wählen Sie Ihre Revit-Versionen und starten Sie Revit neu. Das Installationsprogramm installiert das Add-in und den mitgelieferten Python-Server und kann Claude Desktop und VS Code einrichten. Revit zeigt danach den Ribbon-Reiter `AEC Bridge` mit dem Freigabe-Panel.

Die [Installationsanleitung](../install.md) behandelt den Build aus dem Quellcode, die Pakete pro Revit-Jahr, das Festlegen auf ein Revit-Jahr mit `MCP_REVIT_HOST_VERSION`, die Zustandsprüfung der Bridge und die Fehlerbehebung.

## Beispiel-Workflows

| Workflow | Beispielanfrage | Verwendete Werkzeuge |
| --- | --- | --- |
| Modellprüfung | "Liste die Warnungen des aktiven Dokuments auf und finde die betroffenen Elemente." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Parameteraktualisierung | "Finde die Wände auf Level 02 und schlage eine Stapelaktualisierung von Comments vor." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Planerstellung | "Erstelle Pläne aus dieser CSV und platziere die Ansichten." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| IFC-Prüfung | "Zeige die Geschosse dieser IFC-Datei und melde Probleme bei der Schemavalidierung." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Ein erster Prompt für Revit, danach eine Parameterkorrektur, die durch die Freigabe läuft:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Probieren Sie dann eine Parameterkorrektur und ersetzen Sie Ebene und Wert durch die Angaben Ihres Projekts:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

Die [Prompt-Bibliothek](../prompts/README.md) enthält weitere Beispiele. Die Snapshot-basierten QA/QC- und Berichtsmodule benötigen einen gespeicherten Snapshot: Geben Sie immer `snapshot_id` an.

### Werkzeuge im Überblick

| Bereich | Werkzeuge | Was sie tun |
| --- | --- | --- |
| Revit | 112 | Modell lesen, Elemente, Parameter, Ansichten, Pläne und Bauteillisten bearbeiten, Exporte, Worksharing |
| Freigabe | 6 | Änderungen planen, prüfen, freigeben, ausführen und zurücksetzen; die Richtlinie des Arbeitsbereichs anzeigen |
| Module | 130 | Snapshot-Prüfung, Parametertabellen, QA/QC-Prüfungen, Rezepte, Berichte, Auswahlen |
| Rhino und Grasshopper | 19 | Geometrie, Layer, Materialien, boolesche Operationen |
| Speckle | 17 | Projekte, Modelle, Versionen, Senden und Empfangen |
| Navisworks | 15 | Modellbaum, Ansichtspunkte, Kollisionsprüfungen (in Arbeit) |
| IFC | 7 | IFC-Dateien ohne Revit lesen |
| Graph, Snapshots, Exporte, Jobs | 25 | Graph-Audits, Snapshot-Vergleiche, SQLite-Export, Hintergrundjobs |

In der Standardkonfiguration werden 331 Werkzeuge aufgelistet (gezählt am aktuellen Server im Mock-Modus). Die [Werkzeugreferenz](../tools-generated.md) listet jedes Werkzeug auf. Jedes Werkzeug trägt MCP-Annotationen (`readOnlyHint`, `destructiveHint`), sodass Clients Lese- von Schreibzugriffen unterscheiden können.

Für alles, was der Katalog nicht abdeckt, erreichen `revit_invoke_method` und `revit_execute_python` die öffentliche Revit-API mit den Berechtigungen des Revit-Prozesses. Verwenden Sie sie nur mit Clients und Prompts, denen Sie vertrauen.

## So funktioniert es

Der MCP-Client spricht mit einem Python-Hub, der jeden Aufruf an den Provider weiterleitet, dem das Werkzeug gehört. Provider für Desktop-Anwendungen sprechen über localhost mit einem Add-in in der Anwendung.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Architektur: Ein MCP-Client ruft den Python-Hub auf, der an die Provider für Revit, Rhino, Navisworks, IFC und Speckle weiterleitet." width="900">
  </picture>
</p>

### So funktioniert die Freigabe

- **Zwei Modi, die Sie verwenden werden.** `look_only` lässt den Assistenten lesen und lehnt jedes Werkzeug ab, das das Modell ändert. `ask_first` (der Standard, auch `required` geschrieben) lässt ihn Änderungen entwerfen, aber nichts läuft, bevor ein Mensch freigibt. `auto` schaltet die Prüfung ab und ist nur für kontrollierte Pipelines gedacht (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Nur ein Mensch gibt frei.** Das Freigeben, Ablehnen und Zurücksetzen von Plänen wird KI-Clients nicht angeboten. Geben Sie im Revit-Panel oder mit dem Befehl `aec-model-bridge-approve` frei.
- **Nichts wird von selbst angewendet.** Eine Änderung läuft einmal, und nur, wenn sie einer freigegebenen Aktion eines freigegebenen Plans entspricht.
- **Rückgängig machen und Revert.** Parameter- und Modellbearbeitungsaktionen laufen in benannten Revit-Transaktionen, daher macht Strg+Z sie rückgängig. Speichern, Synchronisieren, Skripte und Dateiausgaben sind nicht abgedeckt. Der Assistent kann mit `plan_revert` aus dem Nachweis eines ausgeführten Plans einen Revert-Plan entwerfen. Kein Weg zum Rückgängigmachen oder Zurücksetzen ist in einer Live-Sitzung von Revit geprüft (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Freigabeablauf: Der Assistent entwirft einen Plan, ein Mensch gibt ihn im Panel oder auf der Kommandozeile frei, und der Hub führt nur die freigegebenen Aktionen aus." width="900">
  </picture>
</p>

Details: [Lebenszyklus der Freigabe](../adr/0008-approval-gate-lifecycle.md), [Nachweisbündel und Revert-Pläne](../proof-and-revert.md) und [Planprüfung im Panel](../security.md#plan-review-in-the-panel).

## Sicherheit

- Die Revit-Bridge lauscht nur auf localhost.
- Der Server liest und schreibt nur innerhalb von `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Werkzeuge, die das Modell ändern, benötigen einen freigegebenen Plan, sofern Sie die Freigabe nicht abschalten.
- Die Freigabe protokolliert den Kanal (Panel oder Kommandozeile) und Ihr Betriebssystemkonto. Sie beweist nicht, wer tippt. Geben Sie einem KI-Client daher keine Shell unter dem Konto, mit dem Sie freigeben.
- Werkzeugaufrufe werden in ein Audit-Protokoll geschrieben, und Secrets werden unkenntlich gemacht.

Details: [docs/security.md](../security.md) und [Datenschutz](../privacy.md). Um eine Sicherheitslücke zu melden, folgen Sie [SECURITY.md](../../.github/SECURITY.md).

## FAQ

### Was ist AEC Model Bridge?

Ein Open-Source-MCP-Server für BIM-Software. Das Model Context Protocol (MCP) ist ein offener Standard, mit dem KI-Assistenten Werkzeuge in anderer Software aufrufen können. Dieser Server stellt Operationen für Revit, Rhino, IFC und Speckle als Werkzeuge bereit, und ein natives Add-in führt die Revit-Werkzeuge in Revit aus.

### Gibt es einen MCP-Server für Rhino, Grasshopper, IFC, Speckle oder Navisworks?

Ja, diesen. Derselbe Server, der Revit steuert, enthält auch Werkzeuge für Rhino und Grasshopper, einen IFC-Leser und Speckle-Werkzeuge. Die Navisworks-Werkzeuge sind registriert, aber das Navisworks-Add-in ist nicht fertig. Siehe [Unterstützte Software](#unterstützte-software).

### Mit welchen KI-Assistenten funktioniert es?

Mit jedem MCP-Client, der einen lokalen stdio-Server starten kann. Die Einrichtung ist für Claude Desktop, VS Code mit GitHub Copilot, Cursor und Codex dokumentiert. Windsurf, Cline, Roo Code, Continue, Zed, Claude Code und Gemini CLI sollten funktionieren, sind aber ungetestet ([Kompatibilität](../compatibility.md)).

### Kann die KI mein Modell ohne Rückfrage ändern?

Im Standardmodus nicht. Werkzeuge, die das Modell ändern, sind gesperrt, bis ein Mensch einen Plan freigibt. Mit `MCP_REVIT_APPROVAL_MODE=auto` entfällt die Freigabe. Siehe [So funktioniert die Freigabe](#so-funktioniert-die-freigabe).

### Wird mein Modell in die Cloud gesendet?

Server, Add-in und Bridge laufen auf Ihrem Rechner. Die Werkzeugergebnisse gehen an den Modellanbieter hinter Ihrem Client. Cloud-Provider wie Speckle laufen nur, wenn Sie sie konfigurieren.

### Kann ich es ohne Revit nutzen?

Ja, für IFC-Dateien: Der IFC-Provider liest Struktur und Eigenschaften, fragt Elemente ab und validiert das Schema. IFC-Dateien bearbeitet er nicht. Auch der Mock-Modus läuft ohne Revit und liefert Beispieldaten. Für die Arbeit mit einem laufenden Revit benötigen Sie Revit 2024 bis 2027 und das Add-in.

### Kann ich es neben dem Revit-MCP-Server von Autodesk betreiben?

Die Nutzung beider Server in einem Client ist UNVERIFIED. [Diese Seite](../run-beside-autodesk-revit-mcp.md) führt die Präfixe der Werkzeugnamen und eine Konfiguration mit zwei Servern auf.

### Ist es kostenlos?

Ja. Es ist Open Source unter GPL-3.0-or-later mit der Revit Linking Exception. Eine kommerzielle Lizenz ist erhältlich ([Lizenzierung](../../LICENSING.md)). Revit, Navisworks und Rhino sind eigenständige Produkte, die Sie selbst lizenzieren.

## Dokumentation

- [Installationsanleitung](../install.md), [Konfigurationsreferenz](../configuration-reference.md) und [Fehlerbehebung](../troubleshooting.md)
- [Werkzeugreferenz](../tools-generated.md) und [Prompt-Bibliothek](../prompts/README.md)
- [Architektur](../adr/0001-multi-provider-architecture.md) und [Module entwickeln](../module-authoring.md)
- [Sicherheit](../security.md) und [Datenschutz](../privacy.md)
- [Versionierung](../versioning.md), [Änderungsprotokoll](../../CHANGELOG.md) und [Release-Checkliste](../release-checklist.md)
- [Mitwirken](../../.github/CONTRIBUTING.md), [Entwicklungsablauf](../dev-workflow.md) und [Verhaltenskodex](../../.github/CODE_OF_CONDUCT.md)
- Für KI-Agenten: [llms.txt](../../llms.txt) und [AGENTS.md](../../AGENTS.md)

## Projekt und Lizenz

Entwickelt mit dem Python-SDK des [Model Context Protocol](https://modelcontextprotocol.io), [IfcOpenShell](https://ifcopenshell.org), [specklepy](https://github.com/specklesystems/specklepy), [IronPython](https://ironpython.net) und weiteren Paketen. Das Projekt ist unabhängig von den hier genannten Projekten und Herstellern und wird von keinem davon unterstützt oder empfohlen. Lizenztexte und die vollständige Paketliste: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Dank an [Yuhan Jiang](https://github.com/jyh100) für die Werkzeugauswahl für Hermes Desktop ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)) und an alle auf der [Seite der Mitwirkenden](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Gepflegt von [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later mit der Revit Linking Exception oder eine kommerzielle Lizenz](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
