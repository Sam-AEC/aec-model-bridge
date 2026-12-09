<div align="center">

<img src="../../assets/logo.svg" alt="Логотип AEC Model Bridge: изометрический куб модели с аркой моста" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | **Русский** | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> Этот перевод выполнен с помощью ИИ. Основным источником остаётся английский [README](../../README.md); исправления приветствуются через pull request (см. [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Один MCP-сервер для Revit, Rhino, IFC и Speckle

**ИИ-ассистенты читают и проверяют ваши BIM-модели. По умолчанию в модели Revit ничего не меняется, пока вы не согласуете план.**

MCP-сервер с открытым исходным кодом для AEC и BIM · Revit 2024 – 2027 · Rhino и Grasshopper · IFC · Speckle · 331 инструмент · Claude, Codex, Cursor, Copilot и другие MCP-клиенты

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#поддерживаемое-по)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Поддерживаемое ПО](#поддерживаемое-по) | [Начало работы](#быстрый-старт) | [Примеры рабочих процессов](#примеры-рабочих-процессов) | [Инструменты](../tools-generated.md) | [Вопросы и ответы](#вопросы-и-ответы) | [Скачать](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="30-этажная закрученная стеклянная башня строится этаж за этажом в Revit 2026 рядом с учебным проектом Snowdon Towers, затем камера облетает её." width="420"></a>

<sub>Режим Dev, Revit 2026.5: 30 этажей с перекрытиями, ядром, колоннами и витражным остеклением размещены через <code>revit_execute_python</code>. Каждый кадр отрисован в Revit. [Смотреть MP4](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Работающий Revit 2026: человек согласует на панели план из двух действий, Revit записывает оба значения, и одно нажатие Ctrl+Z отменяет план." width="800"></a>

<sub>Запись экрана Revit 2026.5 с учебным проектом Autodesk Snowdon Towers; из обработки только склейки. [Смотреть MP4](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge — это MCP-сервер (Model Context Protocol) с открытым исходным кодом для программ, применяемых в архитектуре, проектировании и строительстве. Один локальный сервер даёт Claude, Codex, Cursor, GitHub Copilot и другим MCP-клиентам инструменты для Autodesk Revit, Rhino и Grasshopper, IFC-файлов и Speckle. Поддержка Navisworks в разработке.

- **Чтение выполняется сразу.** Предупреждения, элементы, параметры, листы, виды, структура и свойства IFC.
- **Запись ждёт вас.** Ассистент составляет план через `plan_actions`. Вы просматриваете его на панели Revit. `execute_plan` применяет план только после вашего согласования.
- **Каждый выполненный план оставляет файл подтверждения.** На его основе можно составить план отката, который вы согласуете так же.
- **Под рукой нет Revit?** Проверка IFC и режим mock работают без него. [Попробуйте за 60 секунд](#быстрый-старт).

Проект предназначен для BIM-координаторов, BIM-менеджеров и специалистов по вычислительному проектированию, которым нужно, чтобы ассистент проверял качество модели и готовил исправления, а каждое изменение согласовывал человек. Писать скрипты не нужно.

## Поддерживаемое ПО

| Программа | Что может делать ассистент | Статус |
| --- | --- | --- |
| Autodesk Revit 2024–2027 | Читать открытую модель. Править элементы, параметры, виды, листы и спецификации через согласованные планы. | Доступно. Нативный плагин на C#, Windows. |
| IFC-файлы (IfcOpenShell) | Читать структуру и свойства, запрашивать элементы, проверять схему. | Доступно. Работает без Revit. Только чтение. |
| Rhino и Grasshopper | Геометрия, слои, материалы, булевы операции. | Доступно. Нужен плагин-мост для Rhino на `localhost:3004`. |
| Speckle | Проекты, модели, версии, отправка и получение. | Доступно. Нужен идентификатор клиента Speckle. |
| Navisworks Manage | Дерево модели, точки обзора, проверка коллизий. | В разработке. Инструменты зарегистрированы; плагин не завершён. |
| Power BI | Дашборды по выгруженным данным QA. | В разработке. Провайдер не зарегистрирован в хабе. |
| Excel и SQLite | Отчёты и выгрузки в файлы `.xlsx` и `.db`. | Доступно в виде экспорта. |

ИИ-клиенты: настройка описана для Claude Desktop, VS Code с GitHub Copilot, Cursor и Codex. Другие MCP-клиенты, которые запускают локальный stdio-сервер, должны работать ([совместимость](../compatibility.md)). Названия и логотипы продуктов принадлежат их владельцам.

<a id="status-and-limits"></a>
**Статус и ограничения.** Это предварительный выпуск. Сначала попробуйте его на копии проекта: согласование плана изменяет открытую модель.

- Проверено в работающем Revit: ограниченные проверки только на чтение в Revit 2024 ([отчёт](../revit-addin-live-validation-2026-10-14.md)).
- Не проверено в работающем Revit: запись, откат, восстановление, Revit 2025–2027, Rhino и Navisworks. CI компилирует плагин для всех четырёх версий Revit, но не запускает Revit. См. [чек-лист релиза](../release-checklist.md).
- Эта страница соответствует ветке разработки. Последний релиз может отличаться.

## Быстрый старт

**За 60 секунд, без Revit (режим mock)**

1. Установите [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Добавьте сервер в свой клиент с помощью JSON из раздела «Ручная настройка» и задайте `"MCP_REVIT_MODE": "mock"`. Кнопки установки в один клик ниже используют режим `bridge`, которому нужен Revit.
3. Перезапустите клиент и попросите его перечислить инструменты, а затем прочитать активный документ. Режим mock возвращает сгенерированные демонстрационные данные и никогда не возвращает вашу модель.

**Установка в один клик**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

Кнопкам нужен только uv. Для Claude Desktop откройте файл `.mcpb` из последнего релиза. Рабочая папка — `~/Documents/AEC Model Bridge`, если вы не задали свою.

**Ручная настройка**

Добавьте это в `claude_desktop_config.json`. Codex, Cursor, VS Code и другие MCP-клиенты используют те же значения в собственном формате ([конфигурации клиентов](../clients.md)). Две переменные с каталогами необязательны.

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

**Работающий Revit**

Для работы с запущенным Revit нужны Windows, лицензионный Revit 2024–2027 и плагин. Скачайте `AECModelBridge-Setup-<version>.exe` из [последнего релиза](https://github.com/Sam-AEC/aec-model-bridge/releases/latest), запустите его, выберите свои версии Revit и перезапустите Revit. Установщик ставит плагин и встроенный Python-сервер и может настроить Claude Desktop и VS Code. После этого в Revit появляется вкладка ленты `AEC Bridge` с панелью согласования.

В [руководстве по установке](../install.md) описаны сборка из исходного кода, пакеты для отдельных версий Revit, привязка к одной версии Revit через `MCP_REVIT_HOST_VERSION`, проверка состояния моста и устранение неполадок.

## Примеры рабочих процессов

| Процесс | Пример запроса | Используемые инструменты |
| --- | --- | --- |
| Проверка модели | "Перечисли предупреждения активного документа и найди затронутые элементы." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Обновление параметров | "Найди стены на уровне Level 02 и предложи пакетное обновление Comments." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Выпуск чертежей | "Создай листы из этого CSV и размести виды." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| Проверка IFC | "Покажи этажи этого IFC-файла и сообщи о проблемах проверки схемы." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Первый запрос для Revit, а затем исправление параметра, которое проходит через согласование:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Затем попробуйте исправить параметр, подставив уровень и значение из вашего проекта:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

Другие примеры есть в [библиотеке запросов](../prompts/README.md). Модулям QA/QC и отчётов на основе снимков (snapshot) нужен сохранённый снимок: всегда передавайте `snapshot_id`.

### Инструменты вкратце

| Область | Инструменты | Что делают |
| --- | --- | --- |
| Revit | 112 | Чтение модели, правка элементов, параметров, видов, листов, спецификаций, экспорт, совместная работа |
| Согласование | 6 | Планирование, проверка, согласование, выполнение и откат изменений; показ политики рабочей папки |
| Модули | 130 | Анализ снимков, таблицы параметров, проверки QA/QC, рецепты, отчёты, выборки |
| Rhino и Grasshopper | 19 | Геометрия, слои, материалы, булевы операции |
| Speckle | 17 | Проекты, модели, версии, отправка и получение |
| Navisworks | 15 | Дерево модели, точки обзора, проверка коллизий (в разработке) |
| IFC | 7 | Чтение IFC-файлов без Revit |
| Граф, снимки, экспорт, задания | 25 | Аудит графа, сравнение снимков, экспорт в SQLite, фоновые задания |

В конфигурации по умолчанию доступен 331 инструмент (подсчитано на текущем сервере в режиме mock). Все инструменты перечислены в [справочнике инструментов](../tools-generated.md). У каждого инструмента есть MCP-аннотации (`readOnlyHint`, `destructiveHint`), поэтому клиенты отличают чтение от записи.

Для всего, чего нет в каталоге, `revit_invoke_method` и `revit_execute_python` обращаются к публичному API Revit с правами процесса Revit. Используйте их только с клиентами и запросами, которым доверяете.

## Как это работает

MCP-клиент общается с одним хабом на Python, а хаб направляет каждый вызов провайдеру, которому принадлежит инструмент. Провайдеры настольных приложений общаются через localhost с плагином внутри приложения.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Архитектура: MCP-клиент обращается к хабу на Python, который направляет вызовы провайдерам Revit, Rhino, Navisworks, IFC и Speckle." width="900">
  </picture>
</p>

### Как работает согласование

- **Два режима, которыми вы будете пользоваться.** `look_only` разрешает ассистенту читать и отклоняет любой инструмент, изменяющий модель. `ask_first` (режим по умолчанию, также записывается как `required`) разрешает ему составлять изменения, но ничего не выполняется, пока человек не согласует. `auto` отключает проверку и предназначен только для контролируемых конвейеров (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Согласует только человек.** Согласование, отклонение и откат планов ИИ-клиентам не предлагаются. Согласуйте план на панели Revit или командой `aec-model-bridge-approve`.
- **Ничто не применяется само.** Изменение выполняется один раз и только если оно совпадает с согласованным действием согласованного плана.
- **Отмена и откат.** Действия с параметрами и правки модели выполняются в именованных транзакциях Revit, поэтому Ctrl+Z их отменяет. На сохранение, синхронизацию, скрипты и вывод файлов это не распространяется. Ассистент может составить план отката через `plan_revert` на основе подтверждения выполненного плана. Ни один способ отмены или отката не проверен в реальном сеансе Revit (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Схема согласования: ассистент составляет план, человек согласует его на панели или в командной строке, и хаб выполняет только согласованные действия." width="900">
  </picture>
</p>

Подробнее: [жизненный цикл согласования](../adr/0008-approval-gate-lifecycle.md), [пакеты подтверждений и планы отката](../proof-and-revert.md) и [проверка плана на панели](../security.md#plan-review-in-the-panel).

## Безопасность

- Мост Revit слушает только localhost.
- Сервер читает и записывает данные только внутри `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Инструментам, изменяющим модель, нужен согласованный план, если вы не отключили согласование.
- При согласовании записываются канал (панель или командная строка) и ваша учётная запись операционной системы. Это не доказывает, кто именно печатает, поэтому не давайте ИИ-клиенту командную оболочку под учётной записью, с которой вы согласуете планы.
- Вызовы инструментов записываются в журнал аудита, секреты скрываются.

Подробнее: [docs/security.md](../security.md) и [конфиденциальность](../privacy.md). Чтобы сообщить об уязвимости, следуйте [SECURITY.md](../../.github/SECURITY.md).

## Вопросы и ответы

### Что такое AEC Model Bridge?

MCP-сервер с открытым исходным кодом для BIM-программ. Model Context Protocol (MCP) — открытый стандарт, который позволяет ИИ-ассистентам вызывать инструменты в других программах. Этот сервер публикует операции Revit, Rhino, IFC и Speckle как инструменты, а нативный плагин выполняет операции Revit внутри Revit.

### Есть ли MCP-сервер для Rhino, Grasshopper, IFC, Speckle или Navisworks?

Да, этот. Сервер, который управляет Revit, содержит также инструменты для Rhino и Grasshopper, средство чтения IFC и инструменты Speckle. Инструменты Navisworks зарегистрированы, но плагин для Navisworks не завершён. См. [поддерживаемое ПО](#поддерживаемое-по).

### С какими ИИ-ассистентами это работает?

С любым MCP-клиентом, который может запустить локальный stdio-сервер. Настройка описана для Claude Desktop, VS Code с GitHub Copilot, Cursor и Codex. Windsurf, Cline, Roo Code, Continue, Zed, Claude Code и Gemini CLI должны работать, но не проверялись ([совместимость](../compatibility.md)).

### Может ли ИИ изменить мою модель без спроса?

В режиме по умолчанию нет. Инструменты, изменяющие модель, заблокированы, пока человек не согласует план. При `MCP_REVIT_APPROVAL_MODE=auto` согласование пропускается. См. [Как работает согласование](#как-работает-согласование).

### Отправляется ли моя модель в облако?

Сервер, плагин и мост работают на вашем компьютере. Результаты инструментов передаются поставщику ИИ-модели, с которым работает ваш клиент. Облачные провайдеры, такие как Speckle, работают, только если вы их настроили.

### Можно ли использовать без Revit?

Да, для IFC-файлов: провайдер IFC читает структуру и свойства, запрашивает элементы и проверяет схему. IFC-файлы он не редактирует. Режим mock тоже работает без Revit и возвращает демонстрационные данные. Для работы с запущенным Revit нужны Revit 2024–2027 и плагин.

### Можно ли запускать его рядом с MCP-сервером Revit от Autodesk?

Использование обоих серверов в одном клиенте UNVERIFIED. На [этой странице](../run-beside-autodesk-revit-mcp.md) перечислены префиксы имён инструментов и приведена конфигурация с двумя серверами.

### Это бесплатно?

Да. Это проект с открытым исходным кодом под лицензией GPL-3.0-or-later с Revit Linking Exception. Доступна коммерческая лицензия ([лицензирование](../../LICENSING.md)). Revit, Navisworks и Rhino — отдельные продукты, лицензии на которые вы приобретаете сами.

## Документация

- [Руководство по установке](../install.md), [справочник по конфигурации](../configuration-reference.md) и [устранение неполадок](../troubleshooting.md)
- [Справочник инструментов](../tools-generated.md) и [библиотека запросов](../prompts/README.md)
- [Архитектура](../adr/0001-multi-provider-architecture.md) и [создание модулей](../module-authoring.md)
- [Безопасность](../security.md) и [конфиденциальность](../privacy.md)
- [Версионирование](../versioning.md), [журнал изменений](../../CHANGELOG.md) и [чек-лист релиза](../release-checklist.md)
- [Участие в проекте](../../.github/CONTRIBUTING.md), [процесс разработки](../dev-workflow.md) и [Кодекс поведения](../../.github/CODE_OF_CONDUCT.md)
- Для ИИ-агентов: [llms.txt](../../llms.txt) и [AGENTS.md](../../AGENTS.md)

## Проект и лицензия

Проект построен на Python SDK для [Model Context Protocol](https://modelcontextprotocol.io), [IfcOpenShell](https://ifcopenshell.org), [specklepy](https://github.com/specklesystems/specklepy), [IronPython](https://ironpython.net) и других пакетах. Он не зависит от названных здесь проектов и производителей и не одобрен ни одним из них. Тексты лицензий и полный список пакетов: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Спасибо [Yuhan Jiang](https://github.com/jyh100) за набор инструментов для Hermes Desktop ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)) и всем, кто указан на [странице участников](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Проект ведёт [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later с Revit Linking Exception или коммерческая лицензия](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
