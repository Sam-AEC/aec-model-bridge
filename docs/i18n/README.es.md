<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge logo: an isometric model cube with a bridge arch" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | **Español** | [हिन्दी](README.hi.md) | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> Esta traducción se ha realizado con ayuda de IA. El [README](../../README.md) en inglés es la fuente de referencia; las correcciones son bienvenidas mediante pull request (consulta [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

# Un servidor MCP para Revit, Rhino, IFC y Speckle

**Los asistentes de IA leen y comprueban tus modelos BIM. De forma predeterminada, nada cambia en tu modelo de Revit hasta que apruebas un plan.**

Servidor MCP de código abierto para AEC y BIM · Revit 2024 – 2027 · Rhino y Grasshopper · IFC · Speckle · 331 herramientas · Claude, Codex, Cursor, Copilot y otros clientes MCP

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#software-compatible)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[Software compatible](#software-compatible) | [Primeros pasos](#inicio-rápido) | [Flujos de trabajo de ejemplo](#flujos-de-trabajo-de-ejemplo) | [Herramientas](../tools-generated.md) | [Preguntas frecuentes](#preguntas-frecuentes) | [Descargar](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Una torre de vidrio retorcida de 30 plantas construida planta a planta en Revit 2026 junto al modelo de ejemplo Snowdon Towers, y después una órbita a su alrededor." width="420"></a>

<sub>Modo Dev, Revit 2026.5: 30 plantas de losas, núcleo, pilares y muro cortina colocadas mediante <code>revit_execute_python</code>. Revit renderizó cada fotograma. [Ver el MP4](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Revit 2026 en vivo: una persona aprueba en el panel un plan de dos acciones, Revit escribe ambos valores y un solo Ctrl+Z deshace el plan." width="800"></a>

<sub>Grabación de pantalla de Revit 2026.5 con el modelo de ejemplo Snowdon Towers de Autodesk, sin más edición que los cortes. [Ver el MP4](../images/readme/revit-live.mp4).</sub>

</div>

AEC Model Bridge es un servidor MCP (Model Context Protocol) de código abierto para
software de arquitectura, ingeniería y construcción. Un único servidor local ofrece a
Claude, Codex, Cursor, GitHub Copilot y otros clientes MCP herramientas para Autodesk
Revit, Rhino y Grasshopper, archivos IFC y Speckle. Navisworks está en desarrollo.

- **Las lecturas se ejecutan al momento.** Advertencias, elementos, parámetros, hojas,
  vistas, estructura y propiedades de IFC.
- **Las escrituras te esperan.** El asistente redacta un plan con `plan_actions`. Tú lo
  revisas en el panel de Revit. `execute_plan` lo aplica solo después de que lo apruebes.
- **Cada plan ejecutado deja un archivo de prueba** que puede servir de base para un plan
  de reversión, que apruebas de la misma manera.
- **¿No tienes Revit en este equipo?** La revisión de IFC y el modo mock funcionan sin él.
  [Pruébalo en 60 segundos](#inicio-rápido).

Está pensado para coordinadores BIM, responsables BIM y diseñadores computacionales que
quieren que un asistente compruebe la calidad del modelo y prepare correcciones mientras
una persona aprueba cada cambio. No necesitas escribir scripts.

## Software compatible

| Software | Qué puede hacer un asistente | Estado |
| --- | --- | --- |
| Autodesk Revit 2024 a 2027 | Leer el modelo abierto. Editar elementos, parámetros, vistas, hojas y tablas de planificación mediante planes aprobados. | Disponible. Complemento nativo en C#, Windows. |
| Archivos IFC (IfcOpenShell) | Leer la estructura y las propiedades, consultar elementos, validar el esquema. | Disponible. Funciona sin Revit. Solo lectura. |
| Rhino y Grasshopper | Geometría, capas, materiales, operaciones booleanas. | Disponible. Requiere el complemento puente de Rhino en `localhost:3004`. |
| Speckle | Proyectos, modelos, versiones, envío y recepción. | Disponible. Requiere un ID de cliente de Speckle. |
| Navisworks Manage | Árbol del modelo, puntos de vista, pruebas de interferencias. | En desarrollo. Las herramientas están registradas; el complemento no está terminado. |
| Power BI | Paneles a partir de datos de QA exportados. | En desarrollo. El proveedor no está registrado en el hub. |
| Excel y SQLite | Informes y exportaciones como archivos `.xlsx` y `.db`. | Disponible como exportación. |

Clientes de IA: la configuración está documentada para Claude Desktop, VS Code con GitHub
Copilot, Cursor y Codex. Otros clientes MCP que inician un servidor stdio local deberían
funcionar ([compatibilidad](../compatibility.md)). Los nombres de producto y los logotipos
pertenecen a sus propietarios.

<a id="status-and-limits"></a>
**Estado y límites.** Esta es una versión preliminar. Pruébala primero en una copia de un
proyecto: aprobar un plan cambia el modelo abierto.

- Verificado en vivo: comprobaciones limitadas de solo lectura en Revit 2024
  ([informe](../revit-addin-live-validation-2026-10-14.md)).
- No verificado en vivo: escrituras, reversión, recuperación, Revit 2025 a 2027, Rhino y
  Navisworks. La CI compila el complemento para los cuatro años de Revit, pero no
  inicia Revit. Consulta la [lista de comprobación de publicación](../release-checklist.md).
- Esta página sigue la rama de desarrollo. La última versión publicada puede diferir.

## Inicio rápido

**En 60 segundos, sin Revit (modo mock)**

1. Instala [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. Añade el servidor a tu cliente con el JSON de Configuración manual y define
   `"MCP_REVIT_MODE": "mock"`. Los botones de un clic de abajo usan el modo `bridge`,
   que necesita Revit.
3. Reinicia el cliente y pídele que liste las herramientas y que después lea el documento
   activo. El modo mock devuelve datos de ejemplo generados, nunca tu modelo.

**Instalación con un clic**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

Los botones solo necesitan uv. Para Claude Desktop, abre el archivo `.mcpb` de la
última versión. El espacio de trabajo es `~/Documents/AEC Model Bridge` salvo que
definas el tuyo.

**Configuración manual**

Añade esto a `claude_desktop_config.json`. Codex, Cursor, VS Code y otros clientes MCP
usan los mismos valores en su propio formato
([configuraciones de clientes](../clients.md)). Las dos variables de directorio son opcionales.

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

**Revit en vivo**

El trabajo en vivo con Revit necesita Windows, Revit 2024 a 2027 con licencia y el complemento.
Descarga `AECModelBridge-Setup-<version>.exe` de la
[última versión](https://github.com/Sam-AEC/aec-model-bridge/releases/latest),
ejecútalo, elige tus versiones de Revit y reinicia Revit. Instala el complemento y el
servidor de Python incluido, y puede configurar Claude Desktop y VS Code. Revit muestra
entonces una pestaña `AEC Bridge` en la cinta con el panel de aprobación.

La [guía de instalación](../install.md) explica la compilación desde el código fuente, los
paquetes por año, cómo fijar un año de Revit con `MCP_REVIT_HOST_VERSION`, la
comprobación de estado del puente y la resolución de problemas.

## Flujos de trabajo de ejemplo

| Flujo de trabajo | Solicitud de ejemplo | Herramientas utilizadas |
| --- | --- | --- |
| Revisión del modelo | "Lista las advertencias del documento activo y encuentra los elementos afectados." | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| Actualización de parámetros | "Busca los muros del Level 02 y propón una actualización por lotes de Comments." | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| Producción de planos | "Crea hojas a partir de este CSV y coloca las vistas." | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| Revisión de IFC | "Muestra las plantas de este archivo IFC e informa de los problemas de validación del esquema." | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Un primer prompt para Revit y, después, una corrección de parámetros que pasa por la aprobación:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

Después prueba una corrección de parámetros, sustituyendo el nivel y el valor por los de tu proyecto:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

La [biblioteca de prompts](../prompts/README.md) tiene más. Los módulos de QA/QC y de informes
basados en instantáneas (snapshots) necesitan una instantánea guardada: pasa siempre `snapshot_id`.

### Herramientas de un vistazo

| Área | Herramientas | Qué hacen |
| --- | --- | --- |
| Revit | 112 | Leer el modelo, editar elementos, parámetros, vistas, hojas, tablas de planificación, exportaciones, trabajo compartido |
| Aprobación | 6 | Planificar, revisar, aprobar, ejecutar y revertir cambios; mostrar la política del espacio de trabajo |
| Módulos | 130 | Inspección de instantáneas, cuadrículas de parámetros, comprobaciones de QA/QC, recetas, informes, selecciones |
| Rhino y Grasshopper | 19 | Geometría, capas, materiales, operaciones booleanas |
| Speckle | 17 | Proyectos, modelos, versiones, envío y recepción |
| Navisworks | 15 | Árbol del modelo, puntos de vista, pruebas de interferencias (en desarrollo) |
| IFC | 7 | Leer archivos IFC sin Revit |
| Grafo, instantáneas, exportaciones, tareas | 25 | Auditorías del grafo, diferencias entre instantáneas, exportación a SQLite, tareas en segundo plano |

En la configuración predeterminada aparecen 331 herramientas (contadas desde el servidor actual en modo
mock). La [referencia de herramientas](../tools-generated.md) las enumera todas.
Cada herramienta incluye anotaciones MCP (`readOnlyHint`, `destructiveHint`), de modo que
los clientes distinguen las lecturas de las escrituras.

Para lo que el catálogo no cubre, `revit_invoke_method` y
`revit_execute_python` acceden a la API pública de Revit con los permisos del
proceso de Revit. Úsalas solo con clientes y prompts de confianza.

## Cómo funciona

El cliente MCP habla con un único hub de Python, que envía cada llamada al proveedor
que posee la herramienta. Los proveedores de aplicaciones de escritorio hablan con un
complemento dentro de la aplicación a través de localhost.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="Arquitectura: un cliente MCP llama al hub de Python, que dirige las llamadas a los proveedores de Revit, Rhino, Navisworks, IFC y Speckle." width="900">
  </picture>
</p>

### Cómo funciona la aprobación

- **Dos modos que vas a usar.** `look_only` permite al asistente leer y rechaza
  toda herramienta que modifique el modelo. `ask_first` (el predeterminado, también escrito
  `required`) le permite redactar cambios, pero nada se ejecuta hasta que una persona aprueba.
  `auto` desactiva la comprobación, solo para pipelines controlados
  (`MCP_REVIT_APPROVAL_MODE=auto`).
- **Solo aprueba una persona.** Aprobar, rechazar y revertir planes no se
  ofrece a los clientes de IA. Aprueba en el panel de Revit o con el comando
  `aec-model-bridge-approve`.
- **Nada se aplica por sí solo.** Un cambio se ejecuta una vez, y solo si coincide con una
  acción aprobada de un plan aprobado.
- **Deshacer y revertir.** Las acciones de parámetros y de edición del modelo se ejecutan en
  transacciones de Revit con nombre, así que Ctrl+Z las deshace. Guardar, sincronizar, los scripts
  y la escritura de archivos no están cubiertos. El asistente puede redactar un plan de reversión con
  `plan_revert` a partir de la prueba de un plan ejecutado. Ninguna vía para deshacer o revertir
  está verificada en una sesión real de Revit (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="Flujo de aprobación: el asistente redacta un plan, una persona lo aprueba en el panel o en la línea de comandos, y el hub ejecuta solo las acciones aprobadas." width="900">
  </picture>
</p>

Detalles: [ciclo de vida de la aprobación](../adr/0008-approval-gate-lifecycle.md),
[paquetes de prueba y planes de reversión](../proof-and-revert.md) y
[revisión del plan en el panel](../security.md#plan-review-in-the-panel).

## Seguridad

- El puente de Revit escucha solo en localhost.
- El servidor lee y escribe únicamente dentro de `MCP_REVIT_ALLOWED_DIRECTORIES`.
- Las herramientas que modifican el modelo necesitan un plan aprobado, salvo que desactives la aprobación.
- La aprobación registra el canal (panel o línea de comandos) y tu cuenta del sistema
  operativo. No demuestra quién está escribiendo, así que no des a un cliente de IA una shell
  en la cuenta con la que apruebas.
- Las llamadas a herramientas se registran en un registro de auditoría y los secretos se enmascaran.

Detalles: [docs/security.md](../security.md) y [privacidad](../privacy.md). Para
notificar una vulnerabilidad, sigue [SECURITY.md](../../.github/SECURITY.md).

## Preguntas frecuentes

### ¿Qué es AEC Model Bridge?

Un servidor MCP de código abierto para software BIM. El Model Context Protocol (MCP) es
un estándar abierto que permite a los asistentes de IA llamar a herramientas de otro software. Este
servidor publica operaciones de Revit, Rhino, IFC y Speckle como herramientas, y un complemento
nativo ejecuta las de Revit dentro de Revit.

### ¿Hay un servidor MCP para Rhino, Grasshopper, IFC, Speckle o Navisworks?

Sí, este. El mismo servidor que maneja Revit tiene también herramientas de Rhino y Grasshopper,
un lector de IFC y herramientas de Speckle. Las herramientas de Navisworks están registradas, pero el
complemento de Navisworks no está terminado. Consulta el [software compatible](#software-compatible).

### ¿Con qué asistentes de IA funciona?

Con cualquier cliente MCP capaz de iniciar un servidor stdio local. La configuración está documentada para
Claude Desktop, VS Code con GitHub Copilot, Cursor y Codex. Windsurf, Cline,
Roo Code, Continue, Zed, Claude Code y Gemini CLI deberían funcionar, pero no se han
probado ([compatibilidad](../compatibility.md)).

### ¿Puede la IA cambiar mi modelo sin preguntar?

No en el modo predeterminado. Las herramientas que modifican el modelo quedan bloqueadas hasta que una persona
aprueba un plan. Con `MCP_REVIT_APPROVAL_MODE=auto` se omite la aprobación. Consulta
[Cómo funciona la aprobación](#cómo-funciona-la-aprobación).

### ¿Envía mi modelo a la nube?

El servidor, el complemento y el puente se ejecutan en tu equipo. Los resultados de las herramientas van al
proveedor del modelo que hay detrás de tu cliente. Los proveedores en la nube, como Speckle, solo se ejecutan cuando
los configuras.

### ¿Puedo usarlo sin Revit?

Sí, para archivos IFC: el proveedor de IFC lee la estructura y las propiedades, consulta
elementos y valida el esquema. No edita archivos IFC. El modo mock también
funciona sin Revit y devuelve datos de ejemplo. El trabajo en vivo con Revit necesita Revit 2024 a
2027 y el complemento.

### ¿Puedo ejecutarlo junto al servidor MCP de Revit de Autodesk?

El uso de ambos en un mismo cliente está UNVERIFIED (sin verificar).
[Esta página](../run-beside-autodesk-revit-mcp.md) recoge los prefijos de los nombres de las herramientas
y una configuración con dos servidores.

### ¿Es gratuito?

Sí. Es de código abierto bajo GPL-3.0-or-later con la Revit Linking Exception.
Hay una licencia comercial disponible ([licencias](../../LICENSING.md)). Revit, Navisworks
y Rhino son productos independientes cuya licencia obtienes por tu cuenta.

## Documentación

- [Guía de instalación](../install.md), [referencia de configuración](../configuration-reference.md) y [resolución de problemas](../troubleshooting.md)
- [Referencia de herramientas](../tools-generated.md) y [biblioteca de prompts](../prompts/README.md)
- [Arquitectura](../adr/0001-multi-provider-architecture.md) y [creación de módulos](../module-authoring.md)
- [Seguridad](../security.md) y [privacidad](../privacy.md)
- [Versionado](../versioning.md), [registro de cambios](../../CHANGELOG.md) y [lista de comprobación de publicación](../release-checklist.md)
- [Guía de contribución](../../.github/CONTRIBUTING.md), [flujo de trabajo de desarrollo](../dev-workflow.md) y [Código de conducta](../../.github/CODE_OF_CONDUCT.md)
- Para agentes de IA: [llms.txt](../../llms.txt) y [AGENTS.md](../../AGENTS.md)

## Proyecto y licencia

Creado con el SDK de Python del [Model Context Protocol](https://modelcontextprotocol.io),
[IfcOpenShell](https://ifcopenshell.org),
[specklepy](https://github.com/specklesystems/specklepy),
[IronPython](https://ironpython.net) y otros. Es independiente de los proyectos y
proveedores aquí nombrados, y ninguno de ellos lo respalda. Los textos de las licencias y la lista completa
de paquetes: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

Gracias a [Yuhan Jiang](https://github.com/jyh100) por el subconjunto de herramientas para Hermes Desktop ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)), y a todas las personas de la [página de colaboradores](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

Mantenido por [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later con la Revit Linking Exception, o una licencia comercial](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
