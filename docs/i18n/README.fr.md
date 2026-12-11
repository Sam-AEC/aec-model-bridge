<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | **Français** | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> Cette traduction a été réalisée avec l'aide de l'IA. Le [README](../../README.md) en anglais fait foi ; les corrections sont les bienvenues via une pull request (voir [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Un seul serveur MCP pour Revit, Rhino, IFC et Speckle

**Les assistants IA lisent et contrôlent vos modèles BIM. Par défaut, rien ne change dans votre modèle Revit tant que vous n'avez pas approuvé un plan.**

Serveur MCP open source pour l'AEC et le BIM · Revit 2024 – 2027 · Rhino et Grasshopper · IFC · Speckle · 331 outils · Claude, Codex, Cursor, Copilot et d'autres clients MCP

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#logiciels-pris-en-charge)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Logiciels pris en charge](#logiciels-pris-en-charge) | [Démarrage](#démarrage-rapide) | [Exemples de flux de travail](#exemples-de-flux-de-travail) | [Outils](../tools-generated.md) | [FAQ](#faq) | [Télécharger](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Une tour de verre torsadée de 30 étages construite étage par étage dans Revit 2026 à côté de l'exemple Snowdon Towers, puis vue en orbite." width="420"></a>

<sub>Mode Dev, Revit 2026.5 : 30 étages de dalles, noyau, poteaux et mur-rideau placés avec <code>revit_execute_python</code>. Chaque image a été rendue par Revit. [Voir le MP4](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Revit 2026 en direct : une personne approuve un plan de deux actions dans le panneau, Revit écrit les deux valeurs, et un seul Ctrl+Z annule le plan." width="800"></a>

<sub>Enregistrement d'écran de Revit 2026.5 sur l'exemple Autodesk Snowdon Towers, sans autre montage que des coupes. [Voir le MP4](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge est un serveur MCP (Model Context Protocol) open source pour
les logiciels d'architecture, d'ingénierie et de construction. Un seul serveur
local donne à Claude, Codex, Cursor, GitHub Copilot et aux autres clients MCP
des outils pour Autodesk Revit, Rhino et Grasshopper, les fichiers IFC et
Speckle. Navisworks est en cours de développement.

- **Les lectures s'exécutent tout de suite.** Avertissements, éléments,
  paramètres, feuilles, vues, structure et propriétés IFC.
- **Les écritures vous attendent.** L'assistant rédige un plan avec
  `plan_actions`. Vous l'examinez dans le panneau Revit. `execute_plan` ne
  l'applique qu'après votre approbation.
- **Chaque plan exécuté laisse un fichier de preuve** qui peut servir de base à
  un plan d'annulation, que vous approuvez de la même façon.
- **Pas de Revit sur cette machine ?** Le contrôle IFC et le mode mock
  fonctionnent sans lui. [Essayez en 60 secondes](#démarrage-rapide).

Il s'adresse aux coordinateurs BIM, aux BIM managers et aux concepteurs
computationnels qui veulent qu'un assistant contrôle la qualité du modèle et
prépare les corrections, pendant qu'une personne approuve chaque modification.
Vous n'avez pas besoin d'écrire de scripts.

## Logiciels pris en charge

| Logiciel | Ce que peut faire un assistant | État |
| --- | --- | --- |
| Autodesk Revit 2024 à 2027 | Lire le modèle ouvert. Modifier des éléments, paramètres, vues, feuilles et nomenclatures au moyen de plans approuvés. | Disponible. Add-in C# natif, Windows. |
| Fichiers IFC (IfcOpenShell) | Lire la structure et les propriétés, interroger les éléments, valider le schéma. | Disponible. Fonctionne sans Revit. Lecture seule. |
| Rhino et Grasshopper | Géométrie, calques, matériaux, opérations booléennes. | Disponible. Nécessite l'add-in de pont Rhino sur `localhost:3004`. |
| Speckle | Projets, modèles, versions, envoi et réception. | Disponible. Nécessite un identifiant client Speckle. |
| Navisworks Manage | Arbre du modèle, points de vue, tests de collision. | En cours. Les outils sont enregistrés ; l'add-in n'est pas terminé. |
| Power BI | Tableaux de bord à partir de données QA exportées. | En cours. Le fournisseur n'est pas enregistré dans le hub. |
| Excel et SQLite | Rapports et exports sous forme de fichiers `.xlsx` et `.db`. | Disponible en export. |

Clients IA : la configuration est documentée pour Claude Desktop, VS Code avec
GitHub Copilot, Cursor et Codex. Les autres clients MCP capables de lancer un
serveur stdio local devraient fonctionner
([compatibilité](../compatibility.md)). Les noms de produits et les logos
appartiennent à leurs propriétaires.

<a id="status-and-limits"></a>
**État et limites.** Il s'agit d'une préversion. Essayez-la d'abord sur une
copie d'un projet : approuver un plan modifie le modèle ouvert.

- Vérifié en conditions réelles : des contrôles limités en lecture seule dans
  Revit 2024 ([rapport](../revit-addin-live-validation-2026-10-14.md)).
- Non vérifié en conditions réelles : les écritures, l'annulation, la
  récupération, Revit 2025 à 2027, Rhino et Navisworks. La CI compile l'add-in
  pour les quatre années de Revit, mais ne lance pas Revit. Voir la
  [liste de contrôle de publication](../release-checklist.md).
- Cette page suit la branche de développement. La dernière version publiée peut
  différer.

## Démarrage rapide

**En 60 secondes, sans Revit (mode mock)**

1. Installez [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Ajoutez le serveur à votre client avec le JSON de la partie Installation
   manuelle et définissez `"MCP_REVIT_MODE": "mock"`. Les boutons en un clic
   ci-dessous utilisent le mode `bridge`, qui nécessite Revit.
3. Redémarrez le client et demandez-lui de lister les outils, puis de lire le
   document actif. Le mode mock renvoie des données d'exemple générées, jamais
   votre modèle.

**Installation en un clic**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

Les boutons n'ont besoin que de uv. Pour Claude Desktop, ouvrez le fichier
`.mcpb` de la dernière version. L'espace de travail est
`~/Documents/AEC Model Bridge`, sauf si vous en définissez un autre.

**Installation manuelle**

Ajoutez ceci à `claude_desktop_config.json`. Codex, Cursor, VS Code et les
autres clients MCP utilisent les mêmes valeurs dans leur propre format
([configurations des clients](../clients.md)). Les deux variables de répertoire
sont facultatives.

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

**Revit en direct**

Le travail en direct dans Revit nécessite Windows, Revit 2024 à 2027 sous
licence et l'add-in. Téléchargez `AECModelBridge-Setup-<version>.exe` depuis la
[dernière version](https://github.com/Sam-AEC/aec-model-bridge/releases/latest),
exécutez-le, choisissez vos versions de Revit et redémarrez Revit. Il installe
l'add-in et le serveur Python fourni, et peut configurer Claude Desktop et
VS Code. Revit affiche alors un onglet de ruban `AEC Bridge` avec le panneau
d'approbation.

Le [guide d'installation](../install.md) couvre la compilation depuis les
sources, les paquets par année, le verrouillage sur une année de Revit avec
`MCP_REVIT_HOST_VERSION`, le contrôle de santé du pont et le dépannage.

## Exemples de flux de travail

| Flux de travail | Exemple de demande | Outils utilisés |
| --- | --- | --- |
| Contrôle du modèle | "Liste les avertissements du document actif et trouve les éléments concernés." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Mise à jour de paramètres | "Trouve les murs du Level 02 et propose une mise à jour par lot de Comments." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Production de plans | "Crée des feuilles à partir de ce CSV et place les vues." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| Contrôle IFC | "Affiche les niveaux de ce fichier IFC et signale les problèmes de validation du schéma." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Un premier prompt pour Revit, puis une correction de paramètre qui passe par
l'approbation :

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Testez ensuite une correction de paramètre, en remplaçant le niveau et la valeur
par ceux de votre projet :

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

La [bibliothèque de prompts](../prompts/README.md) en contient d'autres. Les
modules de QA/QC et de rapports basés sur des snapshots nécessitent un snapshot
enregistré : passez toujours `snapshot_id`.

### Les outils en bref

| Domaine | Outils | Ce qu'ils font |
| --- | --- | --- |
| Revit | 112 | Lire le modèle, modifier des éléments, paramètres, vues, feuilles, nomenclatures, exports, travail collaboratif (worksharing) |
| Approbation | 6 | Planifier, examiner, approuver, exécuter et annuler les modifications ; afficher la politique de l'espace de travail |
| Modules | 130 | Inspection de snapshots, grilles de paramètres, contrôles QA/QC, recettes, rapports, sélections |
| Rhino et Grasshopper | 19 | Géométrie, calques, matériaux, opérations booléennes |
| Speckle | 17 | Projets, modèles, versions, envoi et réception |
| Navisworks | 15 | Arbre du modèle, points de vue, tests de collision (en cours) |
| IFC | 7 | Lire des fichiers IFC sans Revit |
| Graphe, snapshots, exports, tâches | 25 | Audits du graphe, différences entre snapshots, export SQLite, tâches en arrière-plan |

331 outils sont listés dans la configuration par défaut (comptés sur le serveur
actuel en mode mock). La [référence des outils](../tools-generated.md) les liste
tous. Chaque outil porte des annotations MCP (`readOnlyHint`,
`destructiveHint`), pour que les clients distinguent les lectures des écritures.

Pour ce que le catalogue ne couvre pas, `revit_invoke_method` et
`revit_execute_python` accèdent à l'API publique de Revit avec les permissions
du processus Revit. Ne les utilisez qu'avec des clients et des prompts de
confiance.

## Fonctionnement

Le client MCP parle à un seul hub Python, qui envoie chaque appel au fournisseur
qui détient l'outil. Les fournisseurs pour applications de bureau communiquent
via localhost avec un add-in installé dans l'application.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Architecture : un client MCP appelle le hub Python, qui route les appels vers les fournisseurs Revit, Rhino, Navisworks, IFC et Speckle." width="900">
  </picture>
</p>

### Fonctionnement de l'approbation

- **Deux modes que vous utiliserez.** `look_only` laisse l'assistant lire et
  refuse tout outil qui modifie le modèle. `ask_first` (le mode par défaut,
  aussi écrit `required`) le laisse rédiger des modifications, mais rien ne
  s'exécute tant qu'une personne n'a pas approuvé. `auto` désactive la
  vérification, uniquement pour des pipelines maîtrisés
  (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Seule une personne approuve.** L'approbation, le rejet et l'annulation des
  plans ne sont pas proposés aux clients IA. Approuvez dans le panneau Revit ou
  avec la commande `aec-model-bridge-approve`.
- **Rien ne s'applique tout seul.** Une modification s'exécute une seule fois,
  et seulement si elle correspond à une action approuvée d'un plan approuvé.
- **Annulation et retour arrière.** Les actions de paramètres et de modification
  du modèle s'exécutent dans des transactions Revit nommées, donc Ctrl+Z les
  annule. L'enregistrement, la synchronisation, les scripts et l'écriture de
  fichiers ne sont pas couverts. L'assistant peut rédiger un plan d'annulation
  avec `plan_revert` à partir de la preuve d'un plan exécuté. Aucune voie
  d'annulation ou de retour arrière n'est vérifiée dans une session Revit réelle
  (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Flux d'approbation : l'assistant rédige un plan, une personne l'approuve dans le panneau ou en ligne de commande, et le hub n'exécute que les actions approuvées." width="900">
  </picture>
</p>

Détails : [cycle de vie de l'approbation](../adr/0008-approval-gate-lifecycle.md),
[lots de preuve et plans d'annulation](../proof-and-revert.md) et
[revue du plan dans le panneau](../security.md#plan-review-in-the-panel).

## Sécurité

- Le pont Revit n'écoute que sur localhost.
- Le serveur lit et écrit uniquement dans `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Les outils qui modifient le modèle exigent un plan approuvé, sauf si vous
  désactivez l'approbation.
- L'approbation enregistre le canal (panneau ou ligne de commande) et votre
  compte du système d'exploitation. Elle ne prouve pas qui est au clavier : ne
  donnez donc pas à un client IA un shell sur le compte avec lequel vous
  approuvez.
- Les appels d'outils sont consignés dans un journal d'audit, et les secrets
  sont masqués.

Détails : [docs/security.md](../security.md) et
[confidentialité](../privacy.md). Pour signaler une vulnérabilité, suivez
[SECURITY.md](../../.github/SECURITY.md).

## FAQ

### Qu'est-ce qu'AEC Model Bridge ?

Un serveur MCP open source pour les logiciels BIM. Le Model Context Protocol
(MCP) est un standard ouvert qui permet aux assistants IA d'appeler des outils
dans d'autres logiciels. Ce serveur publie des opérations Revit, Rhino, IFC et
Speckle sous forme d'outils, et un add-in natif exécute celles de Revit dans
Revit.

### Existe-t-il un serveur MCP pour Rhino, Grasshopper, IFC, Speckle ou Navisworks ?

Oui, celui-ci. Le serveur qui pilote Revit propose aussi des outils Rhino et
Grasshopper, un lecteur IFC et des outils Speckle. Les outils Navisworks sont
enregistrés, mais l'add-in Navisworks n'est pas terminé. Voir les
[logiciels pris en charge](#logiciels-pris-en-charge).

### Avec quels assistants IA fonctionne-t-il ?

Avec tout client MCP capable de lancer un serveur stdio local. La configuration
est documentée pour Claude Desktop, VS Code avec GitHub Copilot, Cursor et
Codex. Windsurf, Cline, Roo Code, Continue, Zed, Claude Code et Gemini CLI
devraient fonctionner, mais n'ont pas été testés
([compatibilité](../compatibility.md)).

### L'IA peut-elle modifier mon modèle sans demander ?

Pas dans le mode par défaut. Les outils qui modifient le modèle sont bloqués
tant qu'une personne n'a pas approuvé un plan. Avec
`MCP_REVIT_APPROVAL_MODE=auto`, l'approbation est ignorée. Voir
[Fonctionnement de l'approbation](#fonctionnement-de-lapprobation).

### Mon modèle est-il envoyé dans le cloud ?

Le serveur, l'add-in et le pont s'exécutent sur votre machine. Les résultats des
outils sont transmis au fournisseur de modèle de votre client. Les fournisseurs
cloud, comme Speckle, ne s'exécutent que si vous les configurez.

### Puis-je l'utiliser sans Revit ?

Oui, pour les fichiers IFC : le fournisseur IFC lit la structure et les
propriétés, interroge les éléments et valide le schéma. Il ne modifie pas les
fichiers IFC. Le mode mock fonctionne aussi sans Revit et renvoie des données
d'exemple. Le travail en direct dans Revit nécessite Revit 2024 à 2027 et
l'add-in.

### Puis-je l'utiliser à côté du serveur MCP Revit d'Autodesk ?

L'utilisation des deux dans un même client est UNVERIFIED.
[Cette page](../run-beside-autodesk-revit-mcp.md) liste les préfixes des noms
d'outils et une configuration à deux serveurs.

### Est-ce gratuit ?

Oui. Le projet est open source sous GPL-3.0-or-later avec la Revit Linking
Exception. Une licence commerciale est disponible
([licences](../../LICENSING.md)). Revit, Navisworks et Rhino sont des produits
distincts, dont vous acquérez vous-même la licence.

## Documentation

- [Guide d'installation](../install.md), [référence de configuration](../configuration-reference.md) et [dépannage](../troubleshooting.md)
- [Référence des outils](../tools-generated.md) et [bibliothèque de prompts](../prompts/README.md)
- [Architecture](../adr/0001-multi-provider-architecture.md) et [écriture de modules](../module-authoring.md)
- [Sécurité](../security.md) et [confidentialité](../privacy.md)
- [Versionnage](../versioning.md), [journal des modifications](../../CHANGELOG.md) et [liste de contrôle de publication](../release-checklist.md)
- [Contribuer](../../.github/CONTRIBUTING.md), [processus de développement](../dev-workflow.md) et [Code de conduite](../../.github/CODE_OF_CONDUCT.md)
- Pour les agents IA : [llms.txt](../../llms.txt) et [AGENTS.md](../../AGENTS.md)

## Projet et licence

Construit avec le SDK Python du
[Model Context Protocol](https://modelcontextprotocol.io),
[IfcOpenShell](https://ifcopenshell.org),
[specklepy](https://github.com/specklesystems/specklepy),
[IronPython](https://ironpython.net) et d'autres. Le projet est indépendant des
projets et éditeurs cités ici, et n'est approuvé par aucun d'eux. Textes des
licences et liste complète des paquets :
[THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Merci à [Yuhan Jiang](https://github.com/jyh100) pour le sous-ensemble d'outils Hermes Desktop ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)), et à toutes les personnes de la [page des contributeurs](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Maintenu par [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later avec la Revit Linking Exception, ou une licence commerciale](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
