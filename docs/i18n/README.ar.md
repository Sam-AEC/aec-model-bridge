<div align="center">

<img src="../../assets/logo.svg" alt="شعار AEC Model Bridge: مكعب نموذج أيزومتري يعلوه قوس جسر" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | [हिन्दी](README.hi.md) | **العربية** | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

<div dir="rtl">

> تمت هذه الترجمة بمساعدة الذكاء الاصطناعي. المرجع الأساسي هو ملف [README](../../README.md) الإنجليزي، ونرحّب بالتصحيحات عبر pull request (راجع [CONTRIBUTING.md](../../.github/CONTRIBUTING.md)).

</div>

# خادم MCP واحد لـ Revit وRhino وIFC وSpeckle

**يقرأ مساعدو الذكاء الاصطناعي نماذج BIM لديك ويفحصونها. افتراضيًا، لا يتغير شيء في نموذج Revit إلى أن توافق على خطة.**

خادم MCP مفتوح المصدر لقطاع AEC وBIM · Revit 2024 – 2027 · Rhino وGrasshopper · IFC · Speckle · 331 أداة · Claude وCodex وCursor وCopilot وعملاء MCP الآخرون

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#البرامج-المدعومة)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[البرامج المدعومة](#البرامج-المدعومة) | [ابدأ الآن](#البدء-السريع) | [أمثلة على سير العمل](#أمثلة-على-سير-العمل) | [الأدوات](../tools-generated.md) | [الأسئلة الشائعة](#الأسئلة-الشائعة) | [التنزيل](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="برج زجاجي ملتوٍ من 30 طابقًا يُبنى طابقًا بعد طابق في Revit 2026 بجانب نموذج Snowdon Towers التجريبي، ثم تدور الكاميرا حوله." width="420"></a>

<sub>وضع Dev، Revit 2026.5: ثلاثون طابقًا من البلاطات والقلب الإنشائي والأعمدة والجدار الستائري وُضعت عبر <code>revit_execute_python</code>. كل إطار من تصيير Revit. [شاهد ملف MP4](../images/readme/revit-tower.mp4).</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="Revit 2026 حيًّا: شخص يوافق في اللوحة على خطة من إجراءين، فيكتب Revit القيمتين، ثم يتراجع Ctrl+Z واحد عن الخطة." width="800"></a>

<sub>تسجيل شاشة لـ Revit 2026.5 على نموذج Snowdon Towers التجريبي من Autodesk، دون أي تعديل سوى القص. [شاهد ملف MP4](../images/readme/revit-live.mp4).</sub>

</div>

<div dir="rtl">

AEC Model Bridge خادم MCP (Model Context Protocol) مفتوح المصدر لبرامج العمارة والهندسة والتشييد. خادم محلي واحد يمنح Claude وCodex وCursor وGitHub Copilot وعملاء MCP الآخرين أدوات لـ Autodesk Revit وRhino وGrasshopper وملفات IFC وSpeckle. أما Navisworks فما زال قيد التطوير.

- **القراءة تُنفَّذ فورًا.** التحذيرات والعناصر والمعاملات (parameters) واللوحات والمناظير وبنية IFC وخصائصه.
- **الكتابة تنتظرك.** يصوغ المساعد خطة باستخدام `plan_actions`. تراجعها أنت في لوحة Revit. ولا يطبّقها `execute_plan` إلا بعد موافقتك.
- **كل خطة منفَّذة تترك ملف إثبات (proof)** يمكن أن تُبنى عليه خطة تراجع، وتوافق عليها بالطريقة نفسها.
- **لا يوجد Revit على هذا الجهاز؟** مراجعة IFC والوضع التجريبي (mock) يعملان دونه. [جرّبه في 60 ثانية](#البدء-السريع).

هو موجَّه إلى منسّقي BIM ومديري BIM والمصممين الحسابيين الذين يريدون مساعدًا يفحص جودة النموذج ويجهّز التصحيحات، على أن يوافق شخص على كل تغيير. لا تحتاج إلى كتابة سكربتات.

## البرامج المدعومة

| البرنامج | ما يستطيع المساعد فعله | الحالة |
| --- | --- | --- |
| Autodesk Revit من 2024 إلى 2027 | قراءة النموذج المفتوح. تحرير العناصر والمعاملات والمناظير واللوحات والجداول عبر خطط معتمدة. | متاح. إضافة أصلية بلغة C#، على Windows. |
| ملفات IFC (IfcOpenShell) | قراءة البنية والخصائص، والاستعلام عن العناصر، والتحقق من المخطط. | متاح. يعمل دون Revit. للقراءة فقط. |
| Rhino وGrasshopper | الهندسة، والطبقات، والخامات، والعمليات المنطقية (boolean). | متاح. يحتاج إلى إضافة جسر Rhino على `localhost:3004`. |
| Speckle | المشاريع، والنماذج، والإصدارات، والإرسال والاستقبال. | متاح. يحتاج إلى معرّف عميل Speckle. |
| Navisworks Manage | شجرة النموذج، ونقاط الرؤية، واختبارات التعارض. | قيد التطوير. الأدوات مسجّلة؛ والإضافة لم تكتمل. |
| Power BI | لوحات معلومات من بيانات QA المصدَّرة. | قيد التطوير. المزوّد غير مسجّل في الموزّع (hub). |
| Excel وSQLite | تقارير وملفات مصدَّرة بصيغتي `.xlsx` و`.db`. | متاح كتصدير. |

عملاء الذكاء الاصطناعي: الإعداد موثّق لـ Claude Desktop وVS Code مع GitHub Copilot وCursor وCodex. ويُتوقع أن يعمل غيرها من عملاء MCP التي تشغّل خادم stdio محليًا ([التوافق](../compatibility.md)). أسماء المنتجات والشعارات مملوكة لأصحابها.

<a id="status-and-limits"></a>
**الحالة والحدود.** هذا إصدار تمهيدي. جرّبه أولًا على نسخة من المشروع: الموافقة على خطة تغيّر النموذج المفتوح.

- تم التحقق منه في Revit حي: فحوص قراءة محدودة في Revit 2024 ([التقرير](../revit-addin-live-validation-2026-10-14.md)).
- لم يُتحقق منه في Revit حي: الكتابة، والتراجع، والاستعادة، وRevit من 2025 إلى 2027، وRhino، وNavisworks. يبني CI الإضافة لسنوات Revit الأربع كلها لكنه لا يشغّل Revit. راجع [قائمة التحقق من الإصدار](../release-checklist.md).
- تتبع هذه الصفحة فرع التطوير. وقد يختلف عنها أحدث إصدار.

## البدء السريع

**في 60 ثانية، دون Revit (الوضع التجريبي mock)**

1. ثبّت [uv](https://docs.astral.sh/uv/getting-started/installation/).
2. أضف الخادم إلى عميلك باستخدام JSON الوارد تحت «الإعداد اليدوي»، واضبط `"MCP_REVIT_MODE": "mock"`. أزرار النقرة الواحدة أدناه تستخدم وضع `bridge`، وهو يحتاج إلى Revit.
3. أعد تشغيل العميل واطلب منه سرد الأدوات، ثم قراءة المستند النشط. يعيد الوضع التجريبي بيانات نموذجية مولَّدة، ولا يعيد نموذجك أبدًا.

**التثبيت بنقرة واحدة**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

تحتاج الأزرار إلى uv فقط. بالنسبة إلى Claude Desktop، افتح ملف `.mcpb` من أحدث إصدار. مساحة العمل هي `~/Documents/AEC Model Bridge` ما لم تحدد مساحتك الخاصة.

**الإعداد اليدوي**

أضف ما يلي إلى `claude_desktop_config.json`. يستخدم Codex وCursor وVS Code وغيرها من عملاء MCP القيم نفسها بصيغة كل منها ([إعدادات العملاء](../clients.md)). متغيرا المجلدين اختياريان.

</div>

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

<div dir="rtl">

**Revit الحي**

يحتاج العمل الحي مع Revit إلى Windows، ونسخة مرخّصة من Revit من 2024 إلى 2027، والإضافة. نزّل `AECModelBridge-Setup-<version>.exe` من [أحدث إصدار](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)، وشغّله، واختر إصدارات Revit لديك، ثم أعد تشغيل Revit. يثبّت الإضافة وخادم Python المرفق، ويمكنه إعداد Claude Desktop وVS Code. بعدها يعرض Revit علامة التبويب `AEC Bridge` في الشريط، وفيها لوحة الموافقة.

يشرح [دليل التثبيت](../install.md) البناء من المصدر، والحزم الخاصة بكل سنة، وتثبيت سنة Revit واحدة بالمتغير `MCP_REVIT_HOST_VERSION`، وفحص سلامة الجسر، واستكشاف الأخطاء وإصلاحها.

## أمثلة على سير العمل

| سير العمل | مثال على الطلب | الأدوات المستخدمة |
| --- | --- | --- |
| مراجعة النموذج | "أدرج تحذيرات المستند النشط وابحث عن العناصر المتأثرة." | `revit_get_document_info`، `revit_get_warnings`، `revit_get_elements_by_type` |
| تحديث المعاملات | "ابحث عن الجدران في Level 02 واقترح تحديثًا دفعيًا لقيمة Comments." | `revit_get_elements_by_type`، `revit_get_element_parameters`، `revit_batch_set_parameters` |
| إنتاج المخططات | "أنشئ لوحات (sheets) من ملف CSV هذا وضع المناظير (views)." | `revit_batch_create_sheets_from_csv`، `revit_place_viewport_on_sheet` |
| مراجعة IFC | "اعرض طوابق ملف IFC هذا وأبلغ عن مشكلات التحقق من المخطط." | `ifc_get_spatial_structure`، `ifc_get_properties`، `ifc_validate` |

طلب أول لـ Revit، ثم تصحيح معامل يمر عبر الموافقة:

</div>

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

<div dir="rtl">

ثم جرّب تصحيح معامل، مع استبدال المستوى والقيمة بما يناسب مشروعك:

</div>

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

<div dir="rtl">

في [مكتبة الطلبات (prompts)](../prompts/README.md) أمثلة أخرى. تحتاج وحدات QA/QC والتقارير القائمة على اللقطات (snapshots) إلى لقطة محفوظة: مرّر `snapshot_id` دائمًا.

### نظرة سريعة على الأدوات

| المجال | الأدوات | ماذا تفعل |
| --- | --- | --- |
| Revit | 112 | قراءة النموذج، وتحرير العناصر والمعاملات والمناظير واللوحات والجداول، والتصدير، والعمل المشترك (worksharing) |
| الموافقة | 6 | تخطيط التغييرات ومراجعتها واعتمادها وتنفيذها والتراجع عنها؛ وعرض سياسة مساحة العمل |
| الوحدات | 130 | فحص اللقطات، وشبكات المعاملات، وفحوص QA/QC، والوصفات، والتقارير، والتحديدات |
| Rhino وGrasshopper | 19 | الهندسة، والطبقات، والخامات، والعمليات المنطقية (boolean) |
| Speckle | 17 | المشاريع، والنماذج، والإصدارات، والإرسال والاستقبال |
| Navisworks | 15 | شجرة النموذج، ونقاط الرؤية، واختبارات التعارض (قيد التطوير) |
| IFC | 7 | قراءة ملفات IFC دون Revit |
| الرسم البياني، واللقطات، والتصدير، والمهام | 25 | تدقيق الرسم البياني، وفروق اللقطات، والتصدير إلى SQLite، والمهام الخلفية |

تُدرج 331 أداة في الإعداد الافتراضي (عُدّت من الخادم الحالي في الوضع التجريبي mock). يسرد [مرجع الأدوات](../tools-generated.md) كل أداة. تحمل كل أداة تعليقات MCP التوضيحية (`readOnlyHint` و`destructiveHint`)، ليتمكّن العملاء من التمييز بين القراءة والكتابة.

لما لا يغطيه الفهرس، تصل `revit_invoke_method` و`revit_execute_python` إلى واجهة Revit API العامة بصلاحيات عملية Revit. لا تستخدمهما إلا مع عملاء وطلبات (prompts) تثق بها.

## كيف يعمل

يتحدث عميل MCP مع موزّع (hub) واحد مكتوب بـ Python، يرسل كل استدعاء إلى المزوّد الذي يملك الأداة. وتتحدث مزوّدات تطبيقات سطح المكتب عبر localhost مع إضافة داخل التطبيق.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="البنية: يستدعي عميل MCP موزّع Python، فيوجّه الموزّع الاستدعاءات إلى مزوّدات Revit وRhino وNavisworks وIFC وSpeckle." width="900">
  </picture>
</p>

### كيف تعمل الموافقة

- **وضعان ستستخدمهما.** يتيح `look_only` للمساعد القراءة ويرفض كل أداة تغيّر النموذج. ويتيح له `ask_first` (الوضع الافتراضي، ويُكتب أيضًا `required`) صياغة التغييرات، لكن لا يُنفَّذ شيء إلى أن يوافق شخص. أما `auto` فيوقف هذا الفحص، وهو مخصص لخطوط المعالجة الخاضعة للتحكم فقط (`MCP_REVIT_APPROVAL_MODE=auto`).
- **الموافقة للأشخاص فقط.** الموافقة على الخطط ورفضها والتراجع عنها غير متاحة لعملاء الذكاء الاصطناعي. وافق في لوحة Revit أو بالأمر `aec-model-bridge-approve`.
- **لا شيء يُطبَّق من تلقاء نفسه.** يُنفَّذ التغيير مرة واحدة، وفقط إذا طابق إجراءً معتمدًا في خطة معتمدة.
- **التراجع وخطة التراجع.** تُنفَّذ إجراءات المعاملات (parameters) وتعديل النموذج ضمن معاملات (transactions) مسمّاة في Revit، لذا يتراجع عنها Ctrl+Z. أما الحفظ والمزامنة والسكربتات وكتابة الملفات فغير مشمولة. يستطيع المساعد صياغة خطة تراجع بالأداة `plan_revert` انطلاقًا من إثبات خطة نُفّذت. لم يُتحقَّق من أي مسار للتراجع في جلسة Revit حية (UNVERIFIED).

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="تدفق الموافقة: يصوغ المساعد خطة، ويوافق عليها شخص في اللوحة أو عبر سطر الأوامر، وينفّذ الموزّع الإجراءات المعتمدة فقط." width="900">
  </picture>
</p>

التفاصيل: [دورة حياة الموافقة](../adr/0008-approval-gate-lifecycle.md)، و[حزم الإثبات وخطط التراجع](../proof-and-revert.md)، و[مراجعة الخطة في اللوحة](../security.md#plan-review-in-the-panel).

## الأمان

- يستمع جسر Revit على localhost فقط.
- يقرأ الخادم ويكتب داخل `MCP_REVIT_ALLOWED_DIRECTORIES` فقط.
- تحتاج الأدوات التي تغيّر النموذج إلى خطة معتمدة ما لم توقف الموافقة.
- تسجّل الموافقة القناة (اللوحة أو سطر الأوامر) وحسابك في نظام التشغيل. وهي لا تثبت هوية من يكتب، فلا تمنح عميل ذكاء اصطناعي واجهة أوامر (shell) على الحساب الذي توافق به.
- تُسجَّل استدعاءات الأدوات في سجل تدقيق، وتُخفى القيم السرية.

التفاصيل: [docs/security.md](../security.md) و[الخصوصية](../privacy.md). للإبلاغ عن ثغرة أمنية، اتبع [SECURITY.md](../../.github/SECURITY.md).

## الأسئلة الشائعة

### ما هو AEC Model Bridge؟

خادم MCP مفتوح المصدر لبرامج BIM. بروتوكول Model Context Protocol (MCP) معيار مفتوح يتيح لمساعدي الذكاء الاصطناعي استدعاء أدوات في برامج أخرى. ينشر هذا الخادم عمليات Revit وRhino وIFC وSpeckle على هيئة أدوات، وتنفّذ إضافة أصلية أدوات Revit داخل Revit.

### هل يوجد خادم MCP لـ Rhino أو Grasshopper أو IFC أو Speckle أو Navisworks؟

نعم، هذا الخادم. الخادم نفسه الذي يتعامل مع Revit يضم أيضًا أدوات Rhino وGrasshopper وقارئ IFC وأدوات Speckle. أدوات Navisworks مسجّلة، لكن إضافة Navisworks لم تكتمل. راجع [البرامج المدعومة](#البرامج-المدعومة).

### ما مساعدو الذكاء الاصطناعي الذين يعملون معه؟

أي عميل MCP قادر على تشغيل خادم stdio محلي. الإعداد موثّق لـ Claude Desktop وVS Code مع GitHub Copilot وCursor وCodex. ويُتوقع أن تعمل Windsurf وCline وRoo Code وContinue وZed وClaude Code وGemini CLI، لكنها لم تُختبر ([التوافق](../compatibility.md)).

### هل يستطيع الذكاء الاصطناعي تغيير نموذجي دون أن يسأل؟

ليس في الوضع الافتراضي. تُحجب الأدوات التي تغيّر النموذج حتى يوافق شخص على خطة. ومع `MCP_REVIT_APPROVAL_MODE=auto` تُتجاوز الموافقة. راجع [كيف تعمل الموافقة](#كيف-تعمل-الموافقة).

### هل يُرسَل نموذجي إلى السحابة؟

يعمل الخادم والإضافة والجسر على جهازك. تذهب نتائج الأدوات إلى مزوّد النموذج الذي يقف خلف عميلك. أما المزوّدات السحابية، مثل Speckle، فلا تعمل إلا عندما تضبطها.

### هل يمكنني استخدامه دون Revit؟

نعم، مع ملفات IFC: يقرأ مزوّد IFC البنية والخصائص، ويستعلم عن العناصر، ويتحقق من المخطط. ولا يحرّر ملفات IFC. ويعمل الوضع التجريبي (mock) أيضًا دون Revit ويعيد بيانات نموذجية. أما العمل الحي مع Revit فيحتاج إلى Revit من 2024 إلى 2027 والإضافة.

### هل يمكنني تشغيله إلى جانب خادم Revit MCP من Autodesk؟

استخدام الاثنين في عميل واحد UNVERIFIED (لم يُتحقق منه). تسرد [هذه الصفحة](../run-beside-autodesk-revit-mcp.md) بادئات أسماء الأدوات وإعدادًا بخادمين.

### هل هو مجاني؟

نعم. هو مفتوح المصدر بترخيص GPL-3.0-or-later مع استثناء الربط بـ Revit (Revit Linking Exception). ويتوفر ترخيص تجاري ([الترخيص](../../LICENSING.md)). أما Revit وNavisworks وRhino فمنتجات مستقلة تحصل على ترخيصها بنفسك.

## التوثيق

- [دليل التثبيت](../install.md) و[مرجع الإعدادات](../configuration-reference.md) و[استكشاف الأخطاء وإصلاحها](../troubleshooting.md)
- [مرجع الأدوات](../tools-generated.md) و[مكتبة الطلبات (prompts)](../prompts/README.md)
- [البنية المعمارية](../adr/0001-multi-provider-architecture.md) و[كتابة الوحدات](../module-authoring.md)
- [الأمان](../security.md) و[الخصوصية](../privacy.md)
- [نظام الإصدارات](../versioning.md) و[سجل التغييرات](../../CHANGELOG.md) و[قائمة التحقق من الإصدار](../release-checklist.md)
- [دليل المساهمة](../../.github/CONTRIBUTING.md) و[سير عمل التطوير](../dev-workflow.md) و[مدونة السلوك](../../.github/CODE_OF_CONDUCT.md)
- لوكلاء الذكاء الاصطناعي: [llms.txt](../../llms.txt) و[AGENTS.md](../../AGENTS.md)

## المشروع والترخيص

مبني باستخدام Python SDK الخاص بـ [Model Context Protocol](https://modelcontextprotocol.io)، و[IfcOpenShell](https://ifcopenshell.org)، و[specklepy](https://github.com/specklesystems/specklepy)، و[IronPython](https://ironpython.net) وغيرها. المشروع مستقل عن كل مشروع أو مورّد مذكور هنا، ولا يحظى بتأييد أي منها. نصوص التراخيص وقائمة الحزم الكاملة: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md).

الشكر لـ [Yuhan Jiang](https://github.com/jyh100) على مجموعة أدوات Hermes Desktop الفرعية ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19))، ولكل من في [صفحة المساهمين](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors).

يتولى صيانته [A. Sam Mohammad](https://github.com/Sam-AEC).
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[GPL-3.0-or-later مع استثناء الربط بـ Revit (Revit Linking Exception)، أو ترخيص تجاري](../../LICENSING.md).

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>

</div>
