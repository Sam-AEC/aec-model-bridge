<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | **Português (BR)** | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> Esta tradução foi feita com apoio de IA. O [README](../../README.md) em inglês é a fonte de referência; correções são bem-vindas por pull request (veja [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Um servidor MCP para Revit, Rhino, IFC e Speckle

**Assistentes de IA leem e verificam seus modelos BIM. Por padrão, nada muda no seu modelo do Revit até você aprovar um plano.**

Servidor MCP de código aberto para AEC e BIM · Revit 2024 – 2027 · Rhino e Grasshopper · IFC · Speckle · 331 ferramentas · Claude, Codex, Cursor, Copilot e outros clientes MCP

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#software-compatível)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Software compatível](#software-compatível) | [Primeiros passos](#início-rápido) | [Exemplos de fluxos de trabalho](#exemplos-de-fluxos-de-trabalho) | [Ferramentas](../tools-generated.md) | [Perguntas frequentes](#perguntas-frequentes) | [Baixar](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Uma torre de vidro torcida de 30 pavimentos é construída pavimento por pavimento no Revit 2026, ao lado do projeto de exemplo Snowdon Towers, e depois a câmera orbita ao redor dela." width="420"></a>

<sub>Modo Dev, Revit 2026.5: 30 pavimentos de lajes, núcleo, pilares e parede cortina posicionados por meio de <code>revit_execute_python</code>. Todos os quadros foram renderizados pelo Revit. [Assista ao MP4](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Revit 2026 em execução: uma pessoa aprova no painel um plano com duas ações, o Revit grava os dois valores e um único Ctrl+Z desfaz o plano." width="800"></a>

<sub>Gravação de tela do Revit 2026.5 no projeto de exemplo Snowdon Towers da Autodesk, sem edição além de cortes. [Assista ao MP4](../images/readme/revit-live.mp4).</sub>

</div>

O AEC Model Bridge é um servidor MCP (Model Context Protocol) de código aberto para software de arquitetura, engenharia e construção. Um único servidor local oferece ao Claude, ao Codex, ao Cursor, ao GitHub Copilot e a outros clientes MCP ferramentas para Autodesk Revit, Rhino e Grasshopper, arquivos IFC e Speckle. O suporte ao Navisworks está em desenvolvimento.

- **As leituras são executadas na hora.** Avisos, elementos, parâmetros, folhas, vistas, estrutura e propriedades de IFC.
- **As gravações esperam por você.** O assistente elabora um plano com `plan_actions`. Você o revisa no painel do Revit. O `execute_plan` só o aplica depois da sua aprovação.
- **Todo plano executado deixa um arquivo de prova.** Ele pode servir de base para um plano de reversão, que você aprova da mesma forma.
- **Não tem o Revit aqui?** A revisão de IFC e o modo mock funcionam sem ele. [Experimente em 60 segundos](#início-rápido).

O projeto é para coordenadores BIM, gerentes BIM e designers computacionais que querem um assistente para verificar a qualidade do modelo e preparar correções, enquanto uma pessoa aprova cada alteração. Você não precisa escrever scripts.

## Software compatível

| Software | O que um assistente pode fazer | Status |
| --- | --- | --- |
| Autodesk Revit 2024 a 2027 | Ler o modelo aberto. Editar elementos, parâmetros, vistas, folhas e tabelas por meio de planos aprovados. | Disponível. Add-in nativo em C#, Windows. |
| Arquivos IFC (IfcOpenShell) | Ler estrutura e propriedades, consultar elementos, validar o esquema. | Disponível. Funciona sem o Revit. Somente leitura. |
| Rhino e Grasshopper | Geometria, camadas, materiais, operações booleanas. | Disponível. Precisa do add-in de ponte do Rhino em `localhost:3004`. |
| Speckle | Projetos, modelos, versões, envio e recebimento. | Disponível. Precisa de um client ID do Speckle. |
| Navisworks Manage | Árvore do modelo, pontos de vista, testes de interferência. | Em desenvolvimento. As ferramentas estão registradas; o add-in não está concluído. |
| Power BI | Painéis a partir de dados de QA exportados. | Em desenvolvimento. O provedor não está registrado no hub. |
| Excel e SQLite | Relatórios e exportações em arquivos `.xlsx` e `.db`. | Disponível como exportação. |

Clientes de IA: a configuração está documentada para Claude Desktop, VS Code com GitHub Copilot, Cursor e Codex. Outros clientes MCP que iniciam um servidor stdio local devem funcionar ([compatibilidade](../compatibility.md)). Os nomes e logotipos dos produtos pertencem aos respectivos donos.

<a id="status-and-limits"></a>
**Status e limites.** Esta é uma versão de pré-lançamento. Experimente primeiro em uma cópia do projeto: aprovar um plano altera o modelo aberto.

- Verificado em um Revit em execução: verificações limitadas, somente leitura, no Revit 2024 ([relatório](../revit-addin-live-validation-2026-10-14.md)).
- Não verificado em um Revit em execução: gravações, rollback, recuperação, Revit 2025 a 2027, Rhino e Navisworks. A CI compila o add-in para os quatro anos do Revit, mas não inicia o Revit. Veja a [lista de verificação de lançamento](../release-checklist.md).
- Esta página acompanha o branch de desenvolvimento. A versão mais recente pode ser diferente.

## Início rápido

**Em 60 segundos, sem o Revit (modo mock)**

1. Instale o [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Adicione o servidor ao seu cliente com o JSON de "Configuração manual" e defina `"MCP_REVIT_MODE": "mock"`. Os botões de um clique abaixo usam o modo `bridge`, que precisa do Revit.
3. Reinicie o cliente e peça que ele liste as ferramentas e depois leia o documento ativo. O modo mock devolve dados de exemplo gerados, nunca o seu modelo.

**Instalação com um clique**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

Os botões só precisam do uv. Para o Claude Desktop, abra o arquivo `.mcpb` da versão mais recente. O workspace é `~/Documents/AEC Model Bridge`, a menos que você defina o seu.

**Configuração manual**

Adicione isto ao `claude_desktop_config.json`. Codex, Cursor, VS Code e outros clientes MCP usam os mesmos valores em seu próprio formato ([configurações de clientes](../clients.md)). As duas variáveis de diretório são opcionais.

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

**Revit em execução**

O trabalho com o Revit em execução exige Windows, um Revit 2024 a 2027 licenciado e o add-in. Baixe `AECModelBridge-Setup-<version>.exe` da [versão mais recente](https://github.com/Sam-AEC/aec-model-bridge/releases/latest), execute-o, escolha suas versões do Revit e reinicie o Revit. Ele instala o add-in e o servidor Python incluído, e pode configurar o Claude Desktop e o VS Code. O Revit passa a mostrar a guia `AEC Bridge` na faixa de opções, com o painel de aprovação.

O [guia de instalação](../install.md) cobre a compilação a partir do código-fonte, os pacotes por ano do Revit, a fixação em um ano do Revit com `MCP_REVIT_HOST_VERSION`, a verificação de integridade da ponte e a solução de problemas.

## Exemplos de fluxos de trabalho

| Fluxo de trabalho | Pedido de exemplo | Ferramentas usadas |
| --- | --- | --- |
| Revisão do modelo | "Liste os avisos do documento ativo e encontre os elementos afetados." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Atualização de parâmetros | "Encontre as paredes do Level 02 e proponha uma atualização em lote de Comments." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Produção de desenhos | "Crie folhas a partir deste CSV e posicione as vistas." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| Revisão de IFC | "Mostre os pavimentos deste arquivo IFC e informe os problemas de validação do esquema." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Um primeiro prompt para o Revit e, em seguida, uma correção de parâmetro que passa pela aprovação:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Depois experimente uma correção de parâmetro, trocando o nível e o valor pelos do seu projeto:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

A [biblioteca de prompts](../prompts/README.md) traz mais exemplos. Os módulos de QA/QC e de relatórios baseados em snapshot precisam de um snapshot salvo: sempre informe `snapshot_id`.

### Ferramentas em resumo

| Área | Ferramentas | O que fazem |
| --- | --- | --- |
| Revit | 112 | Ler o modelo, editar elementos, parâmetros, vistas, folhas, tabelas, exportações, trabalho compartilhado |
| Aprovação | 6 | Planejar, revisar, aprovar, executar e reverter alterações; mostrar a política do workspace |
| Módulos | 130 | Inspeção de snapshots, grades de parâmetros, verificações de QA/QC, receitas, relatórios, seleções |
| Rhino e Grasshopper | 19 | Geometria, camadas, materiais, operações booleanas |
| Speckle | 17 | Projetos, modelos, versões, envio e recebimento |
| Navisworks | 15 | Árvore do modelo, pontos de vista, testes de interferência (em desenvolvimento) |
| IFC | 7 | Ler arquivos IFC sem o Revit |
| Grafo, snapshots, exportações, tarefas | 25 | Auditorias do grafo, diferenças entre snapshots, exportação para SQLite, tarefas em segundo plano |

A configuração padrão lista 331 ferramentas (contadas no servidor atual em modo mock). A [referência de ferramentas](../tools-generated.md) lista todas elas. Cada ferramenta traz anotações MCP (`readOnlyHint`, `destructiveHint`), para que os clientes distingam leituras de gravações.

Para o que o catálogo não cobre, `revit_invoke_method` e `revit_execute_python` acessam a API pública do Revit com as permissões do processo do Revit. Use-as somente com clientes e prompts em que você confia.

## Como funciona

O cliente MCP conversa com um hub em Python, que encaminha cada chamada ao provedor dono da ferramenta. Os provedores de aplicativos de desktop conversam por localhost com um add-in dentro do aplicativo.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Arquitetura: um cliente MCP chama o hub em Python, que encaminha as chamadas aos provedores de Revit, Rhino, Navisworks, IFC e Speckle." width="900">
  </picture>
</p>

### Como funciona a aprovação

- **Dois modos que você vai usar.** `look_only` deixa o assistente ler e recusa toda ferramenta que altera o modelo. `ask_first` (o padrão, também escrito `required`) deixa o assistente elaborar alterações, mas nada é executado até que uma pessoa aprove. `auto` desliga a verificação e serve apenas para pipelines controlados (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Só uma pessoa aprova.** Aprovar, rejeitar e reverter planos não são ações oferecidas aos clientes de IA. Aprove no painel do Revit ou com o comando `aec-model-bridge-approve`.
- **Nada é aplicado sozinho.** Uma alteração é executada uma única vez, e somente se corresponder a uma ação aprovada de um plano aprovado.
- **Desfazer e reverter.** As ações de parâmetros e de edição do modelo são executadas em transações nomeadas do Revit, então Ctrl+Z as desfaz. Salvar, sincronizar, scripts e saída de arquivos não estão cobertos. O assistente pode elaborar um plano de reversão com `plan_revert` a partir da prova de um plano executado. Nenhum caminho de desfazer ou de reversão foi verificado em uma sessão real do Revit (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Fluxo de aprovação: o assistente elabora um plano, uma pessoa o aprova no painel ou na linha de comando, e o hub executa somente as ações aprovadas." width="900">
  </picture>
</p>

Detalhes: [ciclo de vida da aprovação](../adr/0008-approval-gate-lifecycle.md), [pacotes de prova e planos de reversão](../proof-and-revert.md) e [revisão do plano no painel](../security.md#plan-review-in-the-panel).

## Segurança

- A ponte do Revit escuta somente em localhost.
- O servidor lê e grava somente dentro de `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Ferramentas que alteram o modelo exigem um plano aprovado, a menos que você desative a aprovação.
- A aprovação registra o canal (painel ou linha de comando) e a sua conta do sistema operacional. Ela não prova quem está digitando, então não dê a um cliente de IA um shell na conta com a qual você aprova.
- As chamadas de ferramentas vão para um log de auditoria, e os segredos são ocultados.

Detalhes: [docs/security.md](../security.md) e [privacidade](../privacy.md). Para relatar uma vulnerabilidade, siga o [SECURITY.md](../../.github/SECURITY.md).

## Perguntas frequentes

### O que é o AEC Model Bridge?

Um servidor MCP de código aberto para software BIM. O Model Context Protocol (MCP) é um padrão aberto que permite a assistentes de IA chamar ferramentas em outros programas. Este servidor publica operações de Revit, Rhino, IFC e Speckle como ferramentas, e um add-in nativo executa as do Revit dentro do Revit.

### Existe um servidor MCP para Rhino, Grasshopper, IFC, Speckle ou Navisworks?

Sim, este. O mesmo servidor que controla o Revit também tem ferramentas para Rhino e Grasshopper, um leitor de IFC e ferramentas do Speckle. As ferramentas do Navisworks estão registradas, mas o add-in do Navisworks não está concluído. Veja [software compatível](#software-compatível).

### Quais assistentes de IA funcionam com ele?

Qualquer cliente MCP capaz de iniciar um servidor stdio local. A configuração está documentada para Claude Desktop, VS Code com GitHub Copilot, Cursor e Codex. Windsurf, Cline, Roo Code, Continue, Zed, Claude Code e Gemini CLI devem funcionar, mas não foram testados ([compatibilidade](../compatibility.md)).

### A IA pode alterar meu modelo sem pedir?

No modo padrão, não. As ferramentas que alteram o modelo ficam bloqueadas até que uma pessoa aprove um plano. Com `MCP_REVIT_APPROVAL_MODE=auto`, a aprovação é dispensada. Veja [Como funciona a aprovação](#como-funciona-a-aprovação).

### Ele envia meu modelo para a nuvem?

O servidor, o add-in e a ponte rodam na sua máquina. Os resultados das ferramentas vão para o provedor do modelo de IA por trás do seu cliente. Provedores em nuvem, como o Speckle, só são executados quando você os configura.

### Posso usar sem o Revit?

Sim, para arquivos IFC: o provedor de IFC lê estrutura e propriedades, consulta elementos e valida o esquema. Ele não edita arquivos IFC. O modo mock também funciona sem o Revit e devolve dados de exemplo. O trabalho com o Revit em execução exige o Revit 2024 a 2027 e o add-in.

### Posso usá-lo junto com o servidor MCP para Revit da Autodesk?

O uso dos dois em um mesmo cliente é UNVERIFIED. [Esta página](../run-beside-autodesk-revit-mcp.md) lista os prefixos dos nomes de ferramentas e uma configuração com dois servidores.

### É gratuito?

Sim. É código aberto sob a GPL-3.0-or-later com a Revit Linking Exception. Há uma licença comercial disponível ([licenciamento](../../LICENSING.md)). Revit, Navisworks e Rhino são produtos separados, que você mesmo licencia.

## Documentação

- [Guia de instalação](../install.md), [referência de configuração](../configuration-reference.md) e [solução de problemas](../troubleshooting.md)
- [Referência de ferramentas](../tools-generated.md) e [biblioteca de prompts](../prompts/README.md)
- [Arquitetura](../adr/0001-multi-provider-architecture.md) e [criação de módulos](../module-authoring.md)
- [Segurança](../security.md) e [privacidade](../privacy.md)
- [Versionamento](../versioning.md), [registro de alterações](../../CHANGELOG.md) e [lista de verificação de lançamento](../release-checklist.md)
- [Como contribuir](../../.github/CONTRIBUTING.md), [fluxo de desenvolvimento](../dev-workflow.md) e [Código de Conduta](../../.github/CODE_OF_CONDUCT.md)
- Para agentes de IA: [llms.txt](../../llms.txt) e [AGENTS.md](../../AGENTS.md)

## Projeto e licença

Feito com o SDK Python do [Model Context Protocol](https://modelcontextprotocol.io), [IfcOpenShell](https://ifcopenshell.org), [specklepy](https://github.com/specklesystems/specklepy), [IronPython](https://ironpython.net) e outros. O projeto é independente dos projetos e fornecedores citados aqui e não é endossado por nenhum deles. Textos das licenças e a lista completa de pacotes: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Agradecimentos a [Yuhan Jiang](https://github.com/jyh100) pelo subconjunto de ferramentas para o Hermes Desktop ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)) e a todos na [página de contribuidores](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Mantido por [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later com a Revit Linking Exception ou uma licença comercial](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
