<div align="center">

<img src="../../assets/logo.svg" alt="Logo AEC Model Bridge: izometryczna kostka modelu z łukiem mostu" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | **Polski** | [繁體中文](README.zh-TW.md)

> To tłumaczenie powstało z pomocą AI. Wiążące jest angielskie [README](../../README.md); poprawki są mile widziane w formie pull requestów (zob. [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Jeden serwer MCP dla Revit, Rhino, IFC i Speckle

**Asystenci AI odczytują i sprawdzają Twoje modele BIM. Domyślnie nic w Twoim modelu Revit się nie zmienia, dopóki nie zatwierdzisz planu.**

Otwartoźródłowy serwer MCP dla AEC i BIM · Revit 2024 – 2027 · Rhino i Grasshopper · IFC · Speckle · 331 narzędzi · Claude, Codex, Cursor, Copilot i inni klienci MCP

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#obsługiwane-oprogramowanie)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Obsługiwane oprogramowanie](#obsługiwane-oprogramowanie) | [Pierwsze kroki](#szybki-start) | [Przykładowe procesy pracy](#przykładowe-procesy-pracy) | [Narzędzia](../tools-generated.md) | [FAQ](#faq) | [Pobierz](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="30-kondygnacyjna skręcona szklana wieża budowana piętro po piętrze w Revit 2026 obok przykładowego modelu Snowdon Towers, a potem pokazana w obrocie kamery." width="420"></a>

<sub>Tryb Dev, Revit 2026.5: 30 kondygnacji stropów, trzonu, słupów i ściany kurtynowej umieszczonych przez <code>revit_execute_python</code>. Każdą klatkę wyrenderował Revit. [Obejrzyj MP4](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Revit 2026 na żywo: człowiek zatwierdza w panelu plan z dwiema akcjami, Revit zapisuje obie wartości, a jedno Ctrl+Z cofa cały plan." width="800"></a>

<sub>Nagranie ekranu Revit 2026.5 na przykładowym modelu Autodesk Snowdon Towers, bez edycji poza cięciami. [Obejrzyj MP4](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge to otwartoźródłowy serwer MCP (Model Context Protocol) dla oprogramowania do architektury, inżynierii i budownictwa. Jeden lokalny serwer udostępnia Claude, Codex, Cursorowi, GitHub Copilot i innym klientom MCP narzędzia do Autodesk Revit, Rhino i Grasshoppera, plików IFC oraz Speckle. Nad Navisworks trwają prace.

- **Odczyty działają od razu.** Ostrzeżenia, elementy, parametry, arkusze, widoki, struktura i właściwości IFC.
- **Zapisy czekają na Ciebie.** Asystent przygotowuje plan za pomocą `plan_actions`. Przeglądasz go w panelu Revit. `execute_plan` stosuje go dopiero po Twoim zatwierdzeniu.
- **Każdy wykonany plan zostawia plik dowodowy.** Na jego podstawie można przygotować plan wycofania, który zatwierdzasz w ten sam sposób.
- **Nie masz tu Revit?** Przegląd IFC i tryb mock działają bez niego. [Wypróbuj w 60 sekund](#szybki-start).

Narzędzie jest przeznaczone dla koordynatorów BIM, menedżerów BIM i projektantów obliczeniowych, którzy chcą, żeby asystent sprawdzał jakość modelu i przygotowywał poprawki, a każdą zmianę zatwierdzał człowiek. Nie musisz pisać skryptów.

## Obsługiwane oprogramowanie

| Oprogramowanie | Co może zrobić asystent | Stan |
| --- | --- | --- |
| Autodesk Revit 2024–2027 | Odczyt otwartego modelu. Edycja elementów, parametrów, widoków, arkuszy i zestawień przez zatwierdzone plany. | Dostępne. Natywny dodatek w C#, Windows. |
| Pliki IFC (IfcOpenShell) | Odczyt struktury i właściwości, zapytania o elementy, walidacja schematu. | Dostępne. Działa bez Revit. Tylko odczyt. |
| Rhino i Grasshopper | Geometria, warstwy, materiały, operacje boolowskie. | Dostępne. Wymaga dodatku mostu Rhino pod `localhost:3004`. |
| Speckle | Projekty, modele, wersje, wysyłanie i odbieranie. | Dostępne. Wymaga identyfikatora klienta Speckle. |
| Navisworks Manage | Drzewo modelu, punkty widzenia, testy kolizji. | W trakcie prac. Narzędzia są zarejestrowane; dodatek nie jest ukończony. |
| Power BI | Pulpity z wyeksportowanych danych QA. | W trakcie prac. Dostawca nie jest zarejestrowany w hubie. |
| Excel i SQLite | Raporty i eksporty jako pliki `.xlsx` i `.db`. | Dostępne jako eksport. |

Klienci AI: konfiguracja jest udokumentowana dla Claude Desktop, VS Code z GitHub Copilot, Cursor i Codex. Inni klienci MCP, którzy potrafią uruchomić lokalny serwer stdio, powinni działać ([zgodność](../compatibility.md)). Nazwy produktów i logotypy należą do ich właścicieli.

<a id="status-and-limits"></a>
**Stan i ograniczenia.** To wersja przedpremierowa. Najpierw wypróbuj ją na kopii projektu: zatwierdzenie planu zmienia otwarty model.

- Zweryfikowane na żywo: ograniczone kontrole tylko do odczytu w Revit 2024 ([raport](../revit-addin-live-validation-2026-10-14.md)).
- Niezweryfikowane na żywo: zapisy, rollback, odzyskiwanie, Revit 2025–2027, Rhino i Navisworks. CI kompiluje dodatek dla wszystkich czterech roczników Revit, ale nie uruchamia Revit. Zob. [listę kontrolną wydania](../release-checklist.md).
- Ta strona odpowiada gałęzi rozwojowej. Najnowsze wydanie może się różnić.

## Szybki start

**W 60 sekund, bez Revit (tryb mock)**

1. Zainstaluj [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Dodaj serwer do swojego klienta, używając kodu JSON z części Konfiguracja ręczna, i ustaw `"MCP_REVIT_MODE": "mock"`. Przyciski instalacji jednym kliknięciem poniżej używają trybu `bridge`, który wymaga Revit.
3. Uruchom klienta ponownie i poproś go o listę narzędzi, a potem o odczytanie aktywnego dokumentu. Tryb mock zwraca wygenerowane dane przykładowe, nigdy Twój model.

**Instalacja jednym kliknięciem**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

Przyciski wymagają tylko uv. W przypadku Claude Desktop otwórz plik `.mcpb` z najnowszego wydania. Obszarem roboczym jest `~/Documents/AEC Model Bridge`, chyba że ustawisz własny.

**Konfiguracja ręczna**

Dodaj poniższe do `claude_desktop_config.json`. Codex, Cursor, VS Code i inni klienci MCP używają tych samych wartości we własnym formacie ([konfiguracje klientów](../clients.md)). Obie zmienne katalogów są opcjonalne.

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

**Revit na żywo**

Praca na żywo w Revit wymaga Windows, licencjonowanego Revit 2024–2027 i dodatku. Pobierz `AECModelBridge-Setup-<version>.exe` z [najnowszego wydania](https://github.com/Sam-AEC/aec-model-bridge/releases/latest), uruchom go, wybierz swoje wersje Revit i uruchom Revit ponownie. Instalator instaluje dodatek i dołączony serwer Pythona, a także może skonfigurować Claude Desktop i VS Code. Revit pokazuje potem kartę wstążki `AEC Bridge` z panelem zatwierdzania.

[Przewodnik instalacji](../install.md) opisuje kompilację ze źródeł, pakiety dla poszczególnych roczników, przypięcie jednego rocznika Revit za pomocą `MCP_REVIT_HOST_VERSION`, kontrolę stanu mostu i rozwiązywanie problemów.

## Przykładowe procesy pracy

| Proces | Przykładowe polecenie | Użyte narzędzia |
| --- | --- | --- |
| Przegląd modelu | "Wypisz ostrzeżenia aktywnego dokumentu i znajdź elementy, których dotyczą." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Aktualizacja parametrów | "Znajdź ściany na Level 02 i zaproponuj zbiorczą aktualizację Comments." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Przygotowanie rysunków | "Utwórz arkusze z tego pliku CSV i rozmieść widoki." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| Przegląd IFC | "Pokaż kondygnacje tego pliku IFC i zgłoś problemy z walidacją schematu." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Pierwszy prompt dla Revit, a potem poprawka parametru, która przechodzi przez zatwierdzanie:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Potem wypróbuj poprawkę parametru, podmieniając poziom i wartość na właściwe dla Twojego projektu:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

Więcej przykładów zawiera [biblioteka promptów](../prompts/README.md). Moduły QA/QC i raportów oparte na migawkach (snapshot) wymagają zapisanej migawki: zawsze podawaj `snapshot_id`.

### Narzędzia w skrócie

| Obszar | Narzędzia | Co robią |
| --- | --- | --- |
| Revit | 112 | Odczyt modelu, edycja elementów, parametrów, widoków, arkuszy, zestawień, eksporty, współpraca (worksharing) |
| Zatwierdzanie | 6 | Planowanie, przegląd, zatwierdzanie, wykonywanie i wycofywanie zmian; podgląd zasad obszaru roboczego |
| Moduły | 130 | Inspekcja migawek, siatki parametrów, kontrole QA/QC, receptury, raporty, zaznaczenia |
| Rhino i Grasshopper | 19 | Geometria, warstwy, materiały, operacje boolowskie |
| Speckle | 17 | Projekty, modele, wersje, wysyłanie i odbieranie |
| Navisworks | 15 | Drzewo modelu, punkty widzenia, testy kolizji (w trakcie prac) |
| IFC | 7 | Odczyt plików IFC bez Revit |
| Graf, migawki, eksporty, zadania | 25 | Audyty grafu, różnice migawek, eksport do SQLite, zadania w tle |

W konfiguracji domyślnej widocznych jest 331 narzędzi (policzone na aktualnym serwerze w trybie mock). [Opis narzędzi](../tools-generated.md) zawiera listę wszystkich. Każde narzędzie ma adnotacje MCP (`readOnlyHint`, `destructiveHint`), dzięki czemu klienci odróżniają odczyty od zapisów.

W sytuacjach, których katalog nie obejmuje, `revit_invoke_method` i `revit_execute_python` sięgają do publicznego API Revit z uprawnieniami procesu Revit. Używaj ich tylko z klientami i promptami, którym ufasz.

## Jak to działa

Klient MCP komunikuje się z jednym hubem w Pythonie, który przekazuje każde wywołanie do dostawcy, który posiada dane narzędzie. Dostawcy dla aplikacji desktopowych komunikują się przez localhost z dodatkiem wewnątrz aplikacji.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Architektura: klient MCP wywołuje hub w Pythonie, który kieruje wywołania do dostawców Revit, Rhino, Navisworks, IFC i Speckle." width="900">
  </picture>
</p>

### Jak działa zatwierdzanie

- **Dwa tryby, których będziesz używać.** `look_only` pozwala asystentowi odczytywać i odrzuca każde narzędzie zmieniające model. `ask_first` (tryb domyślny, zapisywany też jako `required`) pozwala mu przygotowywać zmiany, ale nic się nie wykona, dopóki nie zatwierdzi tego człowiek. `auto` wyłącza kontrolę i jest przeznaczony wyłącznie dla kontrolowanych potoków (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Zatwierdza tylko człowiek.** Zatwierdzanie, odrzucanie i rollback planów nie są dostępne dla klientów AI. Zatwierdzaj w panelu Revit albo poleceniem `aec-model-bridge-approve`.
- **Nic nie stosuje się samo.** Zmiana wykonuje się raz i tylko wtedy, gdy odpowiada zatwierdzonej akcji zatwierdzonego planu.
- **Cofanie i wycofywanie.** Akcje parametrów i edycji modelu działają w nazwanych transakcjach Revit, więc Ctrl+Z je cofa. Nie dotyczy to zapisu, synchronizacji, skryptów ani plików wyjściowych. Asystent może przygotować plan wycofania za pomocą `plan_revert` na podstawie dowodu wykonanego planu. Żadna ścieżka cofania ani wycofywania nie została zweryfikowana w sesji Revit na żywo (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Przebieg zatwierdzania: asystent przygotowuje plan, człowiek zatwierdza go w panelu lub w wierszu poleceń, a hub wykonuje tylko zatwierdzone akcje." width="900">
  </picture>
</p>

Szczegóły: [cykl życia zatwierdzania](../adr/0008-approval-gate-lifecycle.md), [pakiety dowodowe i plany wycofania](../proof-and-revert.md) oraz [przegląd planu w panelu](../security.md#plan-review-in-the-panel).

## Bezpieczeństwo

- Most Revit nasłuchuje wyłącznie na localhost.
- Serwer odczytuje i zapisuje tylko wewnątrz `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Narzędzia zmieniające model wymagają zatwierdzonego planu, chyba że wyłączysz zatwierdzanie.
- Zatwierdzenie zapisuje kanał (panel lub wiersz poleceń) i Twoje konto w systemie operacyjnym. Nie dowodzi, kto pisze na klawiaturze, więc nie dawaj klientowi AI powłoki na koncie, z którego zatwierdzasz.
- Wywołania narzędzi trafiają do dziennika audytu, a sekrety są maskowane.

Szczegóły: [docs/security.md](../security.md) i [prywatność](../privacy.md). Aby zgłosić lukę w zabezpieczeniach, postępuj zgodnie z [SECURITY.md](../../.github/SECURITY.md).

## FAQ

### Czym jest AEC Model Bridge?

To otwartoźródłowy serwer MCP dla oprogramowania BIM. Model Context Protocol (MCP) to otwarty standard, który pozwala asystentom AI wywoływać narzędzia w innym oprogramowaniu. Ten serwer udostępnia operacje Revit, Rhino, IFC i Speckle jako narzędzia, a natywny dodatek wykonuje operacje Revit wewnątrz Revit.

### Czy istnieje serwer MCP dla Rhino, Grasshoppera, IFC, Speckle lub Navisworks?

Tak, właśnie ten. Ten sam serwer, który obsługuje Revit, ma też narzędzia Rhino i Grasshoppera, czytnik IFC oraz narzędzia Speckle. Narzędzia Navisworks są zarejestrowane, ale dodatek do Navisworks nie jest ukończony. Zob. [obsługiwane oprogramowanie](#obsługiwane-oprogramowanie).

### Z którymi asystentami AI to działa?

Z każdym klientem MCP, który potrafi uruchomić lokalny serwer stdio. Konfiguracja jest udokumentowana dla Claude Desktop, VS Code z GitHub Copilot, Cursor i Codex. Windsurf, Cline, Roo Code, Continue, Zed, Claude Code i Gemini CLI powinny działać, ale nie były testowane ([zgodność](../compatibility.md)).

### Czy AI może zmienić mój model bez pytania?

W trybie domyślnym nie. Narzędzia zmieniające model są blokowane, dopóki człowiek nie zatwierdzi planu. Przy `MCP_REVIT_APPROVAL_MODE=auto` zatwierdzanie jest pomijane. Zob. [Jak działa zatwierdzanie](#jak-działa-zatwierdzanie).

### Czy wysyła mój model do chmury?

Serwer, dodatek i most działają na Twoim komputerze. Wyniki narzędzi trafiają do dostawcy modelu AI, z którego korzysta Twój klient. Dostawcy chmurowi, tacy jak Speckle, działają tylko wtedy, gdy ich skonfigurujesz.

### Czy mogę używać tego bez Revit?

Tak, do plików IFC: dostawca IFC odczytuje strukturę i właściwości, wykonuje zapytania o elementy i waliduje schemat. Nie edytuje plików IFC. Tryb mock też działa bez Revit i zwraca dane przykładowe. Praca na żywo w Revit wymaga Revit 2024–2027 i dodatku.

### Czy mogę używać tego obok serwera Revit MCP firmy Autodesk?

Używanie obu w jednym kliencie jest UNVERIFIED. [Ta strona](../run-beside-autodesk-revit-mcp.md) podaje prefiksy nazw narzędzi i konfigurację z dwoma serwerami.

### Czy to jest darmowe?

Tak. To oprogramowanie open source na licencji GPL-3.0-or-later z wyjątkiem Revit Linking Exception. Dostępna jest licencja komercyjna ([licencjonowanie](../../LICENSING.md)). Revit, Navisworks i Rhino to osobne produkty, na które licencje kupujesz samodzielnie.

## Dokumentacja

- [Przewodnik instalacji](../install.md), [opis konfiguracji](../configuration-reference.md) i [rozwiązywanie problemów](../troubleshooting.md)
- [Opis narzędzi](../tools-generated.md) i [biblioteka promptów](../prompts/README.md)
- [Architektura](../adr/0001-multi-provider-architecture.md) i [tworzenie modułów](../module-authoring.md)
- [Bezpieczeństwo](../security.md) i [prywatność](../privacy.md)
- [Wersjonowanie](../versioning.md), [dziennik zmian](../../CHANGELOG.md) i [lista kontrolna wydania](../release-checklist.md)
- [Jak współtworzyć](../../.github/CONTRIBUTING.md), [proces rozwoju](../dev-workflow.md) i [Kodeks postępowania](../../.github/CODE_OF_CONDUCT.md)
- Dla agentów AI: [llms.txt](../../llms.txt) i [AGENTS.md](../../AGENTS.md)

## Projekt i licencja

Zbudowano z użyciem SDK [Model Context Protocol](https://modelcontextprotocol.io) dla Pythona, [IfcOpenShell](https://ifcopenshell.org), [specklepy](https://github.com/specklesystems/specklepy), [IronPython](https://ironpython.net) i innych. Projekt jest niezależny od wymienionych tu projektów i dostawców i nie jest przez nich wspierany. Teksty licencji i pełna lista pakietów: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Podziękowania dla [Yuhan Jiang](https://github.com/jyh100) za podzbiór narzędzi dla Hermes Desktop ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)) oraz dla wszystkich ze [strony współtwórców](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Utrzymuje [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later z wyjątkiem Revit Linking Exception lub licencja komercyjna](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
