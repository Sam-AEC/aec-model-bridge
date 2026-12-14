<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | **Italiano** | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> Questa traduzione è stata realizzata con l'aiuto dell'IA. Il [README](../../README.md) in inglese è la fonte di riferimento; le correzioni sono benvenute tramite pull request (vedi [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Un solo server MCP per Revit, Rhino, IFC e Speckle

**Gli assistenti IA leggono e controllano i tuoi modelli BIM. Per impostazione predefinita, nel tuo modello Revit non cambia nulla finché non approvi un piano.**

Server MCP open source per AEC e BIM · Revit 2024 – 2027 · Rhino e Grasshopper · IFC · Speckle · 331 strumenti · Claude, Codex, Cursor, Copilot e altri client MCP

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#software-supportato)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Software supportato](#software-supportato) | [Per iniziare](#avvio-rapido) | [Flussi di lavoro di esempio](#flussi-di-lavoro-di-esempio) | [Strumenti](../tools-generated.md) | [FAQ](#faq) | [Download](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Una torre di vetro a torsione di 30 piani costruita piano per piano in Revit 2026 accanto al modello di esempio Snowdon Towers, poi ripresa in orbita." width="420"></a>

<sub>Modalità Dev, Revit 2026.5: 30 piani di solai, nucleo, pilastri e facciata continua posizionati tramite <code>revit_execute_python</code>. Ogni fotogramma è stato renderizzato da Revit. [Guarda l'MP4](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Revit 2026 in esecuzione: una persona approva nel pannello un piano di due azioni, Revit scrive entrambi i valori e un solo Ctrl+Z annulla il piano." width="800"></a>

<sub>Registrazione dello schermo di Revit 2026.5 sul modello di esempio Autodesk Snowdon Towers, senza modifiche a parte i tagli. [Guarda l'MP4](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge è un server MCP (Model Context Protocol) open source per il software di architettura, ingegneria e costruzioni. Un unico server locale offre a Claude, Codex, Cursor, GitHub Copilot e ad altri client MCP strumenti per Autodesk Revit, Rhino e Grasshopper, i file IFC e Speckle. Navisworks è in sviluppo.

- **Le letture vengono eseguite subito.** Avvisi, elementi, parametri, tavole, viste, struttura e proprietà IFC.
- **Le scritture aspettano te.** L'assistente prepara un piano con `plan_actions`. Tu lo esamini nel pannello di Revit. `execute_plan` lo applica solo dopo la tua approvazione.
- **Ogni piano eseguito lascia un file di prova.** Da quel file si può ricavare un piano di ripristino, che approvi allo stesso modo.
- **Non hai Revit?** La verifica IFC e la modalità mock funzionano senza. [Provalo in 60 secondi](#avvio-rapido).

È pensato per coordinatori BIM, BIM manager e computational designer che vogliono un assistente che controlli la qualità del modello e prepari le correzioni, mentre una persona approva ogni modifica. Non serve scrivere script.

## Software supportato

| Software | Cosa può fare un assistente | Stato |
| --- | --- | --- |
| Autodesk Revit dal 2024 al 2027 | Leggere il modello aperto. Modificare elementi, parametri, viste, tavole e abachi tramite piani approvati. | Disponibile. Add-in nativo in C#, Windows. |
| File IFC (IfcOpenShell) | Leggere struttura e proprietà, interrogare gli elementi, validare lo schema. | Disponibile. Funziona senza Revit. Sola lettura. |
| Rhino e Grasshopper | Geometria, layer, materiali, operazioni booleane. | Disponibile. Richiede l'add-in bridge di Rhino su `localhost:3004`. |
| Speckle | Progetti, modelli, versioni, invio e ricezione. | Disponibile. Richiede un client ID di Speckle. |
| Navisworks Manage | Albero del modello, punti di vista, verifiche di interferenza. | In sviluppo. Gli strumenti sono registrati; l'add-in non è terminato. |
| Power BI | Dashboard dai dati di QA esportati. | In sviluppo. Il provider non è registrato nell'hub. |
| Excel e SQLite | Report ed esportazioni come file `.xlsx` e `.db`. | Disponibile come esportazione. |

Client IA: la configurazione è documentata per Claude Desktop, VS Code con GitHub Copilot, Cursor e Codex. Gli altri client MCP in grado di avviare un server stdio locale dovrebbero funzionare ([compatibilità](../compatibility.md)). I nomi dei prodotti e i loghi appartengono ai rispettivi proprietari.

<a id="status-and-limits"></a>
**Stato e limiti.** Questa è una versione preliminare. Provala prima su una copia del progetto: approvare un piano modifica il modello aperto.

- Verificato su Revit reale: controlli limitati di sola lettura in Revit 2024 ([report](../revit-addin-live-validation-2026-10-14.md)).
- Non verificato su software reale: scritture, rollback, recupero, Revit dal 2025 al 2027, Rhino e Navisworks. La CI compila l'add-in per tutti e quattro gli anni di Revit ma non avvia Revit. Vedi la [checklist di rilascio](../release-checklist.md).
- Questa pagina segue il ramo di sviluppo. L'ultima release può essere diversa.

## Avvio rapido

**In 60 secondi, senza Revit (modalità mock)**

1. Installa [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Aggiungi il server al tuo client con il JSON riportato in Configurazione manuale e imposta `"MCP_REVIT_MODE": "mock"`. I pulsanti di installazione con un clic qui sotto usano la modalità `bridge`, che richiede Revit.
3. Riavvia il client e chiedigli di elencare gli strumenti, poi di leggere il documento attivo. La modalità mock restituisce dati di esempio generati, mai il tuo modello.

**Installazione con un clic**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

I pulsanti richiedono solo uv. Per Claude Desktop, apri il file `.mcpb` dell'ultima release. Il workspace è `~/Documents/AEC Model Bridge`, a meno che tu non ne imposti uno tuo.

**Configurazione manuale**

Aggiungi questo a `claude_desktop_config.json`. Codex, Cursor, VS Code e gli altri client MCP usano gli stessi valori nel proprio formato ([configurazioni dei client](../clients.md)). Le due variabili di directory sono facoltative.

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

**Revit in esecuzione**

Per lavorare su Revit in esecuzione servono Windows, Revit dal 2024 al 2027 con licenza e l'add-in. Scarica `AECModelBridge-Setup-<version>.exe` dall'[ultima release](https://github.com/Sam-AEC/aec-model-bridge/releases/latest), eseguilo, scegli le tue versioni di Revit e riavvia Revit. Installa l'add-in e il server Python incluso, e può configurare Claude Desktop e VS Code. Revit mostra quindi una scheda della barra multifunzione `AEC Bridge` con il pannello di approvazione.

La [guida all'installazione](../install.md) spiega la compilazione dai sorgenti, i pacchetti per anno, come fissare un anno di Revit con `MCP_REVIT_HOST_VERSION`, il controllo di integrità del bridge e la risoluzione dei problemi.

## Flussi di lavoro di esempio

| Flusso di lavoro | Richiesta di esempio | Strumenti usati |
| --- | --- | --- |
| Verifica del modello | "Elenca gli avvisi del documento attivo e trova gli elementi interessati." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Aggiornamento dei parametri | "Trova i muri al Level 02 e proponi un aggiornamento in blocco di Comments." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Produzione degli elaborati | "Crea le tavole da questo CSV e posiziona le viste." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| Verifica IFC | "Mostra i piani di questo file IFC e segnala i problemi di validazione dello schema." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Un primo prompt per Revit, poi una correzione di parametro che passa per l'approvazione:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Poi prova con una correzione di parametro, sostituendo livello e valore con quelli del tuo progetto:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

La [libreria di prompt](../prompts/README.md) ne contiene altri. I moduli di QA/QC e di report basati su snapshot richiedono uno snapshot salvato: passa sempre `snapshot_id`.

### Gli strumenti in sintesi

| Area | Strumenti | Cosa fanno |
| --- | --- | --- |
| Revit | 112 | Leggere il modello, modificare elementi, parametri, viste, tavole, abachi, esportazioni, condivisione del lavoro (worksharing) |
| Approvazione | 6 | Pianificare, rivedere, approvare, eseguire e annullare le modifiche; mostrare la policy del workspace |
| Moduli | 130 | Ispezione degli snapshot, griglie di parametri, controlli QA/QC, ricette, report, selezioni |
| Rhino e Grasshopper | 19 | Geometria, layer, materiali, operazioni booleane |
| Speckle | 17 | Progetti, modelli, versioni, invio e ricezione |
| Navisworks | 15 | Albero del modello, punti di vista, verifiche di interferenza (in sviluppo) |
| IFC | 7 | Leggere file IFC senza Revit |
| Grafo, snapshot, esportazioni, job | 25 | Audit del grafo, differenze tra snapshot, esportazione SQLite, job in background |

Nella configurazione predefinita sono elencati 331 strumenti (contati dal server attuale in modalità mock). Il [riferimento degli strumenti](../tools-generated.md) li elenca tutti. Ogni strumento ha annotazioni MCP (`readOnlyHint`, `destructiveHint`), così i client possono distinguere le letture dalle scritture.

Per ciò che il catalogo non copre, `revit_invoke_method` e `revit_execute_python` accedono all'API pubblica di Revit con i permessi del processo Revit. Usali solo con client e prompt di cui ti fidi.

## Come funziona

Il client MCP parla con un unico hub Python, che invia ogni chiamata al provider che possiede lo strumento. I provider per le applicazioni desktop comunicano via localhost con un add-in all'interno dell'applicazione.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Architettura: un client MCP chiama l'hub Python, che instrada le chiamate ai provider Revit, Rhino, Navisworks, IFC e Speckle." width="900">
  </picture>
</p>

### Come funziona l'approvazione

- **Due modalità che userai.** `look_only` permette all'assistente di leggere e rifiuta ogni strumento che modifica il modello. `ask_first` (la modalità predefinita, scritta anche `required`) gli permette di preparare le modifiche, ma nulla viene eseguito finché una persona non approva. `auto` disattiva il controllo ed è destinata solo alle pipeline controllate (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Approva solo una persona.** Approvazione, rifiuto e rollback dei piani non sono offerti ai client IA. Approva nel pannello di Revit o con il comando `aec-model-bridge-approve`.
- **Nulla si applica da solo.** Una modifica viene eseguita una sola volta, e solo se corrisponde a un'azione approvata di un piano approvato.
- **Annullamento e ripristino.** Le azioni sui parametri e di modifica del modello vengono eseguite in transazioni Revit con nome, quindi Ctrl+Z le annulla. Salvataggio, sincronizzazione, script e file prodotti non sono coperti. L'assistente può preparare un piano di ripristino con `plan_revert` a partire dalla prova di un piano eseguito. Nessun percorso di annullamento o ripristino è verificato in una sessione Revit reale (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Flusso di approvazione: l'assistente prepara un piano, una persona lo approva nel pannello o dalla riga di comando e l'hub esegue solo le azioni approvate." width="900">
  </picture>
</p>

Dettagli: [ciclo di vita dell'approvazione](../adr/0008-approval-gate-lifecycle.md), [pacchetti di prova e piani di ripristino](../proof-and-revert.md) e [revisione del piano nel pannello](../security.md#plan-review-in-the-panel).

## Sicurezza

- Il bridge di Revit è in ascolto solo su localhost.
- Il server legge e scrive solo all'interno di `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Gli strumenti che modificano il modello richiedono un piano approvato, a meno che tu non disattivi l'approvazione.
- L'approvazione registra il canale (pannello o riga di comando) e il tuo account del sistema operativo. Non dimostra chi sta digitando, quindi non dare a un client IA una shell sull'account con cui approvi.
- Le chiamate agli strumenti vengono scritte in un registro di audit e i segreti vengono mascherati.

Dettagli: [docs/security.md](../security.md) e [privacy](../privacy.md). Per segnalare una vulnerabilità, segui [SECURITY.md](../../.github/SECURITY.md).

## FAQ

### Che cos'è AEC Model Bridge?

Un server MCP open source per il software BIM. Il Model Context Protocol (MCP) è uno standard aperto che permette agli assistenti IA di chiamare strumenti in altri software. Questo server pubblica come strumenti le operazioni di Revit, Rhino, IFC e Speckle, e un add-in nativo esegue quelle di Revit dentro Revit.

### Esiste un server MCP per Rhino, Grasshopper, IFC, Speckle o Navisworks?

Sì, questo. Lo stesso server che controlla Revit ha anche strumenti per Rhino e Grasshopper, un lettore IFC e strumenti per Speckle. Gli strumenti per Navisworks sono registrati, ma l'add-in di Navisworks non è terminato. Vedi il [software supportato](#software-supportato).

### Con quali assistenti IA funziona?

Con qualsiasi client MCP in grado di avviare un server stdio locale. La configurazione è documentata per Claude Desktop, VS Code con GitHub Copilot, Cursor e Codex. Windsurf, Cline, Roo Code, Continue, Zed, Claude Code e Gemini CLI dovrebbero funzionare, ma non sono stati testati ([compatibilità](../compatibility.md)).

### L'IA può modificare il mio modello senza chiedere?

Non nella modalità predefinita. Gli strumenti che modificano il modello sono bloccati finché una persona non approva un piano. Con `MCP_REVIT_APPROVAL_MODE=auto` l'approvazione viene saltata. Vedi [Come funziona l'approvazione](#come-funziona-lapprovazione).

### Invia il mio modello al cloud?

Il server, l'add-in e il bridge girano sul tuo computer. I risultati degli strumenti vanno al fornitore del modello IA dietro il tuo client. I provider cloud, come Speckle, funzionano solo quando li configuri.

### Posso usarlo senza Revit?

Sì, per i file IFC: il provider IFC legge struttura e proprietà, interroga gli elementi e valida lo schema. Non modifica i file IFC. Anche la modalità mock funziona senza Revit e restituisce dati di esempio. Per lavorare su Revit in esecuzione servono Revit dal 2024 al 2027 e l'add-in.

### Posso usarlo insieme al server Revit MCP di Autodesk?

L'uso di entrambi nello stesso client è UNVERIFIED. [Questa pagina](../run-beside-autodesk-revit-mcp.md) elenca i prefissi dei nomi degli strumenti e una configurazione con due server.

### È gratuito?

Sì. È open source con licenza GPL-3.0-or-later e la Revit Linking Exception. È disponibile una licenza commerciale ([licenze](../../LICENSING.md)). Revit, Navisworks e Rhino sono prodotti separati, la cui licenza è a tuo carico.

## Documentazione

- [Guida all'installazione](../install.md), [riferimento della configurazione](../configuration-reference.md) e [risoluzione dei problemi](../troubleshooting.md)
- [Riferimento degli strumenti](../tools-generated.md) e [libreria di prompt](../prompts/README.md)
- [Architettura](../adr/0001-multi-provider-architecture.md) e [sviluppo di moduli](../module-authoring.md)
- [Sicurezza](../security.md) e [privacy](../privacy.md)
- [Versioning](../versioning.md), [changelog](../../CHANGELOG.md) e [checklist di rilascio](../release-checklist.md)
- [Come contribuire](../../.github/CONTRIBUTING.md), [flusso di sviluppo](../dev-workflow.md) e [Codice di condotta](../../.github/CODE_OF_CONDUCT.md)
- Per gli agenti IA: [llms.txt](../../llms.txt) e [AGENTS.md](../../AGENTS.md)

## Progetto e licenza

Realizzato con l'SDK Python del [Model Context Protocol](https://modelcontextprotocol.io), [IfcOpenShell](https://ifcopenshell.org), [specklepy](https://github.com/specklesystems/specklepy), [IronPython](https://ironpython.net) e altri. Il progetto è indipendente dai progetti e dai fornitori qui citati e non è approvato da loro. Testi delle licenze ed elenco completo dei pacchetti: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Grazie a [Yuhan Jiang](https://github.com/jyh100) per il sottoinsieme di strumenti per Hermes Desktop ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)) e a tutte le persone nella [pagina dei contributori](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Mantenuto da [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later con la Revit Linking Exception, oppure licenza commerciale](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
