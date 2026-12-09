<div align="center">

<img src="../../assets/logo.svg" alt="AEC Model Bridge का लोगो: ब्रिज आर्च वाला आइसोमेट्रिक मॉडल क्यूब" height="120">

[English](../../README.md) | [简体中文](README.zh-CN.md) | [Español](README.es.md) | **हिन्दी** | [العربية](README.ar.md) | [Português (BR)](README.pt-BR.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [Deutsch](README.de.md) | [Français](README.fr.md) | [Bahasa Indonesia](README.id.md) | [Türkçe](README.tr.md) | [한국어](README.ko.md) | [Tiếng Việt](README.vi.md) | [Italiano](README.it.md) | [Polski](README.pl.md) | [繁體中文](README.zh-TW.md)

> यह अनुवाद AI की मदद से किया गया है। मूल स्रोत अंग्रेज़ी [README](../../README.md) है; सुधार के लिए pull request का स्वागत है (देखें [CONTRIBUTING.md](../../.github/CONTRIBUTING.md))।

# Revit, Rhino, IFC और Speckle के लिए एक MCP सर्वर

**AI असिस्टेंट आपके BIM मॉडल पढ़ते और जाँचते हैं। डिफ़ॉल्ट रूप से, जब तक आप किसी योजना को मंज़ूर नहीं करते, आपके Revit मॉडल में कुछ नहीं बदलता।**

AEC और BIM के लिए ओपन-सोर्स MCP सर्वर · Revit 2024 – 2027 · Rhino और Grasshopper · IFC · Speckle · 331 टूल · Claude, Codex, Cursor, Copilot और अन्य MCP क्लाइंट

[![CI](https://img.shields.io/github/actions/workflow/status/Sam-AEC/aec-model-bridge/ci.yml?branch=main&style=flat-square&label=CI)](https://github.com/Sam-AEC/aec-model-bridge/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/Sam-AEC/aec-model-bridge?style=flat-square&color=0F766E)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)
[![Coverage floor](https://img.shields.io/badge/coverage_floor-80%25-0F766E?style=flat-square)](../../packages/mcp-server-revit/pyproject.toml)
[![Revit](https://img.shields.io/badge/Revit-2024--2027-0696D7?style=flat-square)](#समर्थित-सॉफ़्टवेयर)
[![License](https://img.shields.io/badge/license-GPL--3.0%20%2B%20commercial-2563EB?style=flat-square)](../../LICENSING.md)
[![OpenSSF Scorecard](https://img.shields.io/ossf-scorecard/github.com/Sam-AEC/aec-model-bridge?style=flat-square&label=OpenSSF%20Scorecard)](https://scorecard.dev/viewer/?uri=github.com/Sam-AEC/aec-model-bridge)

[समर्थित सॉफ़्टवेयर](#समर्थित-सॉफ़्टवेयर) | [शुरुआत करें](#क्विक-स्टार्ट) | [वर्कफ़्लो के उदाहरण](#वर्कफ़्लो-के-उदाहरण) | [टूल](../tools-generated.md) | [अक्सर पूछे जाने वाले सवाल](#अक्सर-पूछे-जाने-वाले-सवाल) | [डाउनलोड](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

<a href="../images/readme/revit-tower.mp4"><img src="../images/readme/revit-tower.gif" alt="Revit 2026 में Snowdon Towers नमूना मॉडल के बगल में 30 मंज़िल का घुमावदार काँच का टावर मंज़िल-दर-मंज़िल बनता है, फिर कैमरा उसके चारों ओर घूमता है।" width="420"></a>

<sub>Dev मोड, Revit 2026.5: स्लैब, कोर, कॉलम और कर्टेन वॉल की 30 मंज़िलें <code>revit_execute_python</code> के ज़रिए रखी गईं। हर फ़्रेम Revit ने रेंडर किया। [MP4 देखें](../images/readme/revit-tower.mp4)।</sub>

<a href="../images/readme/revit-live.mp4"><img src="../images/readme/revit-live.gif" alt="लाइव Revit 2026: एक व्यक्ति पैनल में दो एक्शन वाली योजना मंज़ूर करता है, Revit दोनों मान लिखता है, और एक Ctrl+Z पूरी योजना पूर्ववत कर देता है।" width="800"></a>

<sub>Autodesk के Snowdon Towers नमूना मॉडल पर Revit 2026.5 की स्क्रीन रिकॉर्डिंग, जिसमें कट के अलावा कोई संपादन नहीं है। [MP4 देखें](../images/readme/revit-live.mp4)।</sub>

</div>

AEC Model Bridge आर्किटेक्चर, इंजीनियरिंग और कंस्ट्रक्शन सॉफ़्टवेयर के लिए एक ओपन-सोर्स MCP सर्वर (Model Context Protocol) है। एक लोकल सर्वर Claude, Codex, Cursor, GitHub Copilot और अन्य MCP क्लाइंट को Autodesk Revit, Rhino और Grasshopper, IFC फ़ाइलों और Speckle के लिए टूल देता है। Navisworks पर काम जारी है।

- **पढ़ने वाले टूल तुरंत चलते हैं।** चेतावनियाँ, एलिमेंट, पैरामीटर, शीट, व्यू, IFC संरचना और प्रॉपर्टी।
- **लिखने वाले टूल आपकी मंज़ूरी का इंतज़ार करते हैं।** असिस्टेंट `plan_actions` से योजना का मसौदा बनाता है। आप Revit पैनल में उसकी समीक्षा करते हैं। `execute_plan` उसे आपकी मंज़ूरी के बाद ही लागू करता है।
- **हर चलाई गई योजना एक प्रूफ़ फ़ाइल छोड़ती है**, जिससे रिवर्ट योजना बनाई जा सकती है, और उसे भी आप इसी तरह मंज़ूर करते हैं।
- **इस मशीन पर Revit नहीं है?** IFC समीक्षा और mock मोड उसके बिना चलते हैं। [60 सेकंड में आज़माएँ](#क्विक-स्टार्ट)।

यह BIM समन्वयकों, BIM प्रबंधकों और कम्प्यूटेशनल डिज़ाइनरों के लिए है, जो चाहते हैं कि असिस्टेंट मॉडल की गुणवत्ता जाँचे और सुधार तैयार करे, जबकि हर बदलाव को कोई व्यक्ति मंज़ूर करे। आपको स्क्रिप्ट लिखने की ज़रूरत नहीं है।

## समर्थित सॉफ़्टवेयर

| सॉफ़्टवेयर | असिस्टेंट क्या कर सकता है | स्थिति |
| --- | --- | --- |
| Autodesk Revit 2024 से 2027 | खुला मॉडल पढ़ना। मंज़ूर की हुई योजनाओं के ज़रिए एलिमेंट, पैरामीटर, व्यू, शीट और शेड्यूल संपादित करना। | उपलब्ध। नेटिव C# ऐड-इन, Windows। |
| IFC फ़ाइलें (IfcOpenShell) | संरचना और प्रॉपर्टी पढ़ना, एलिमेंट क्वेरी करना, स्कीमा वैलिडेट करना। | उपलब्ध। Revit के बिना चलता है। केवल पढ़ने के लिए। |
| Rhino और Grasshopper | ज्यामिति, लेयर, मटीरियल, बूलियन ऑपरेशन। | उपलब्ध। `localhost:3004` पर Rhino ब्रिज ऐड-इन चाहिए। |
| Speckle | प्रोजेक्ट, मॉडल, वर्ज़न, भेजना और प्राप्त करना। | उपलब्ध। Speckle क्लाइंट ID चाहिए। |
| Navisworks Manage | मॉडल ट्री, व्यूपॉइंट, क्लैश टेस्ट। | विकास जारी। टूल रजिस्टर हैं; ऐड-इन अधूरा है। |
| Power BI | एक्सपोर्ट किए गए QA डेटा से डैशबोर्ड। | विकास जारी। प्रोवाइडर हब में रजिस्टर नहीं है। |
| Excel और SQLite | `.xlsx` और `.db` फ़ाइलों के रूप में रिपोर्ट और एक्सपोर्ट। | एक्सपोर्ट के रूप में उपलब्ध। |

AI क्लाइंट: सेटअप Claude Desktop, GitHub Copilot वाले VS Code, Cursor और Codex के लिए दस्तावेज़ में दिया गया है। लोकल stdio सर्वर शुरू करने वाले अन्य MCP क्लाइंट भी काम करने चाहिए ([संगतता](../compatibility.md))। उत्पादों के नाम और लोगो उनके मालिकों के हैं।

<a id="status-and-limits"></a>
**स्थिति और सीमाएँ।** यह प्री-रिलीज़ है। इसे पहले किसी प्रोजेक्ट की कॉपी पर आज़माएँ: योजना मंज़ूर करने से खुला मॉडल बदलता है।

- लाइव सत्यापित: Revit 2024 में सीमित रीड-ओनली जाँचें ([रिपोर्ट](../revit-addin-live-validation-2026-10-14.md))।
- लाइव सत्यापित नहीं: लिखना, रोलबैक, रिकवरी, Revit 2025 से 2027, Rhino और Navisworks। CI चारों Revit वर्षों के लिए ऐड-इन कंपाइल करता है, पर Revit शुरू नहीं करता। [रिलीज़ चेकलिस्ट](../release-checklist.md) देखें।
- यह पेज डेवलपमेंट ब्रांच के अनुसार है। नवीनतम रिलीज़ इससे अलग हो सकती है।

## क्विक स्टार्ट

**60 सेकंड में, Revit के बिना (mock मोड)**

1. [uv](https://docs.astral.sh/uv/getting-started/installation/) इंस्टॉल करें।
2. "मैन्युअल सेटअप" के नीचे दिए JSON से सर्वर को अपने क्लाइंट में जोड़ें और `"MCP_REVIT_MODE": "mock"` सेट करें। नीचे के वन-क्लिक बटन `bridge` मोड इस्तेमाल करते हैं, जिसके लिए Revit चाहिए।
3. क्लाइंट दोबारा शुरू करें और उससे टूल सूचीबद्ध करने, फिर सक्रिय दस्तावेज़ पढ़ने को कहें। mock मोड बनाया हुआ नमूना डेटा लौटाता है, आपका मॉडल कभी नहीं।

**वन-क्लिक इंस्टॉल**

[![Install in VS Code](https://img.shields.io/badge/Install_in-VS_Code-0098FF?style=for-the-badge)](../install.md#vs-code)
[![Install in Cursor](https://img.shields.io/badge/Install_in-Cursor-111111?style=for-the-badge)](https://cursor.com/en/install-mcp?name=aec-model-bridge&config=eyJjb21tYW5kIjoidXZ4IiwiYXJncyI6WyItLWZyb20iLCJnaXQraHR0cHM6Ly9naXRodWIuY29tL1NhbS1BRUMvYWVjLW1vZGVsLWJyaWRnZSNzdWJkaXJlY3Rvcnk9cGFja2FnZXMvbWNwLXNlcnZlci1yZXZpdCIsImFlYy1tb2RlbC1icmlkZ2UiXSwiZW52Ijp7Ik1DUF9SRVZJVF9NT0RFIjoiYnJpZGdlIn19)
[![Claude Desktop bundle](https://img.shields.io/badge/Claude_Desktop-.mcpb_bundle-D97757?style=for-the-badge)](https://github.com/Sam-AEC/aec-model-bridge/releases/latest)

इन बटनों के लिए सिर्फ़ uv चाहिए। Claude Desktop के लिए नवीनतम रिलीज़ की `.mcpb` फ़ाइल खोलें। जब तक आप अपना न चुनें, वर्कस्पेस `~/Documents/AEC Model Bridge` होता है।

**मैन्युअल सेटअप**

इसे `claude_desktop_config.json` में जोड़ें। Codex, Cursor, VS Code और अन्य MCP क्लाइंट अपने-अपने फ़ॉर्मैट में यही मान इस्तेमाल करते हैं ([क्लाइंट कॉन्फ़िगरेशन](../clients.md))। दोनों डायरेक्टरी वेरिएबल वैकल्पिक हैं।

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

**लाइव Revit**

लाइव Revit काम के लिए Windows, लाइसेंस वाला Revit 2024 से 2027 और ऐड-इन चाहिए। [नवीनतम रिलीज़](https://github.com/Sam-AEC/aec-model-bridge/releases/latest) से `AECModelBridge-Setup-<version>.exe` डाउनलोड करें, उसे चलाएँ, अपने Revit वर्ज़न चुनें और Revit दोबारा शुरू करें। यह ऐड-इन और साथ आया Python सर्वर इंस्टॉल करता है, और Claude Desktop व VS Code को सेट अप कर सकता है। इसके बाद Revit में `AEC Bridge` रिबन टैब दिखता है, जिसमें मंज़ूरी पैनल होता है।

[इंस्टॉलेशन गाइड](../install.md) में सोर्स से बिल्ड करना, हर वर्ष के पैकेज, `MCP_REVIT_HOST_VERSION` से किसी एक Revit वर्ष को तय करना, ब्रिज की हेल्थ जाँच और समस्या-निवारण शामिल हैं।

## वर्कफ़्लो के उदाहरण

| वर्कफ़्लो | अनुरोध का उदाहरण | इस्तेमाल होने वाले टूल |
| --- | --- | --- |
| मॉडल समीक्षा | "सक्रिय दस्तावेज़ की चेतावनियाँ सूचीबद्ध करो और प्रभावित एलिमेंट खोजो।" | `revit_get_document_info`, `revit_get_warnings`, `revit_get_elements_by_type` |
| पैरामीटर अपडेट | "Level 02 की दीवारें खोजो और Comments के बैच अपडेट का प्रस्ताव दो।" | `revit_get_elements_by_type`, `revit_get_element_parameters`, `revit_batch_set_parameters` |
| ड्रॉइंग तैयार करना | "इस CSV से शीट बनाओ और व्यू रखो।" | `revit_batch_create_sheets_from_csv`, `revit_place_viewport_on_sheet` |
| IFC समीक्षा | "इस IFC फ़ाइल की मंज़िलें दिखाओ और स्कीमा वैलिडेशन की समस्याएँ बताओ।" | `ifc_get_spatial_structure`, `ifc_get_properties`, `ifc_validate` |

Revit के लिए पहला प्रॉम्प्ट, फिर एक पैरामीटर सुधार जो मंज़ूरी से गुज़रता है:

```text
Read the active model's warnings. Group them by description and show the
affected element IDs. Then suggest which issues to investigate first.
```

फिर पैरामीटर सुधार आज़माएँ, और लेवल व मान अपने प्रोजेक्ट के अनुसार बदल लें:

```text
Find walls on Level 02 and show their current Comments values. Propose setting
Comments to "Coordination reviewed" for the elements I choose. After I approve
the plan in Revit, apply it and read the values back to confirm the result.
```

[प्रॉम्प्ट लाइब्रेरी](../prompts/README.md) में और उदाहरण हैं। स्नैपशॉट आधारित QA/QC और रिपोर्ट मॉड्यूल के लिए सेव किया हुआ स्नैपशॉट ज़रूरी है: हमेशा `snapshot_id` दें।

### टूल एक नज़र में

| क्षेत्र | टूल | क्या करते हैं |
| --- | --- | --- |
| Revit | 112 | मॉडल पढ़ना, एलिमेंट, पैरामीटर, व्यू, शीट, शेड्यूल संपादित करना, एक्सपोर्ट, वर्कशेयरिंग |
| मंज़ूरी | 6 | बदलावों की योजना बनाना, समीक्षा, मंज़ूरी, निष्पादन और रोलबैक; वर्कस्पेस नीति दिखाना |
| मॉड्यूल | 130 | स्नैपशॉट जाँच, पैरामीटर ग्रिड, QA/QC जाँचें, रेसिपी, रिपोर्ट, सेलेक्शन |
| Rhino और Grasshopper | 19 | ज्यामिति, लेयर, मटीरियल, बूलियन ऑपरेशन |
| Speckle | 17 | प्रोजेक्ट, मॉडल, वर्ज़न, भेजना और प्राप्त करना |
| Navisworks | 15 | मॉडल ट्री, व्यूपॉइंट, क्लैश टेस्ट (विकास जारी) |
| IFC | 7 | Revit के बिना IFC फ़ाइलें पढ़ना |
| ग्राफ़, स्नैपशॉट, एक्सपोर्ट, जॉब | 25 | ग्राफ़ ऑडिट, स्नैपशॉट अंतर, SQLite एक्सपोर्ट, बैकग्राउंड जॉब |

डिफ़ॉल्ट सेटअप में 331 टूल सूचीबद्ध हैं (mock मोड में मौजूदा सर्वर से गिने गए)। [टूल संदर्भ](../tools-generated.md) में हर टूल दिया गया है। हर टूल पर MCP एनोटेशन (`readOnlyHint`, `destructiveHint`) होते हैं, ताकि क्लाइंट पढ़ने और लिखने वाले टूल में फ़र्क कर सकें।

जो कैटलॉग में नहीं है, उसके लिए `revit_invoke_method` और `revit_execute_python` Revit प्रोसेस के अधिकारों के साथ सार्वजनिक Revit API तक पहुँचते हैं। इन्हें सिर्फ़ उन क्लाइंट और प्रॉम्प्ट के साथ इस्तेमाल करें जिन पर आपको भरोसा है।

## यह कैसे काम करता है

MCP क्लाइंट एक Python हब से बात करता है, जो हर कॉल को उस प्रोवाइडर तक भेजता है जिसके पास वह टूल है। डेस्कटॉप ऐप के प्रोवाइडर localhost के ज़रिए ऐप के अंदर के ऐड-इन से बात करते हैं।

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/architecture-dark.png">
    <img src="../images/architecture-light.png" alt="आर्किटेक्चर: MCP क्लाइंट Python हब को कॉल करता है, जो कॉल को Revit, Rhino, Navisworks, IFC और Speckle प्रोवाइडर तक पहुँचाता है।" width="900">
  </picture>
</p>

### मंज़ूरी कैसे काम करती है

- **दो मोड जो आप इस्तेमाल करेंगे।** `look_only` असिस्टेंट को पढ़ने देता है और मॉडल बदलने वाले हर टूल को मना कर देता है। `ask_first` (डिफ़ॉल्ट, जिसे `required` भी लिखा जाता है) उसे बदलावों का मसौदा बनाने देता है, पर जब तक कोई व्यक्ति मंज़ूर न करे, कुछ नहीं चलता। `auto` यह जाँच बंद कर देता है, और सिर्फ़ नियंत्रित पाइपलाइनों के लिए है (`MCP_REVIT_APPROVAL_MODE=auto`)।
- **मंज़ूरी सिर्फ़ व्यक्ति देता है।** योजनाओं को मंज़ूर करना, अस्वीकार करना और रोलबैक करना AI क्लाइंट को उपलब्ध नहीं कराया जाता। Revit पैनल में या `aec-model-bridge-approve` कमांड से मंज़ूर करें।
- **कुछ भी अपने-आप लागू नहीं होता।** कोई बदलाव एक बार चलता है, और तभी जब वह मंज़ूर की हुई योजना के मंज़ूर किए हुए एक्शन से मेल खाता हो।
- **पूर्ववत और रिवर्ट।** पैरामीटर और मॉडल-संपादन वाले एक्शन नामित Revit ट्रांज़ैक्शन में चलते हैं, इसलिए Ctrl+Z उन्हें पूर्ववत कर देता है। सेव, सिंक, स्क्रिप्ट और फ़ाइल आउटपुट इसमें शामिल नहीं हैं। असिस्टेंट किसी चलाई जा चुकी योजना के प्रूफ़ से `plan_revert` द्वारा रिवर्ट योजना का मसौदा बना सकता है। पूर्ववत या रिवर्ट का कोई भी रास्ता लाइव Revit सेशन में सत्यापित नहीं हुआ है (UNVERIFIED)।

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="../images/approval-flow-dark.png">
    <img src="../images/approval-flow-light.png" alt="मंज़ूरी का प्रवाह: असिस्टेंट योजना का मसौदा बनाता है, कोई व्यक्ति पैनल में या कमांड लाइन से उसे मंज़ूर करता है, और हब केवल मंज़ूर किए हुए एक्शन चलाता है।" width="900">
  </picture>
</p>

विवरण: [मंज़ूरी का जीवनचक्र](../adr/0008-approval-gate-lifecycle.md), [प्रूफ़ बंडल और रिवर्ट योजनाएँ](../proof-and-revert.md) और [पैनल में योजना की समीक्षा](../security.md#plan-review-in-the-panel)।

## सुरक्षा

- Revit ब्रिज सिर्फ़ localhost पर सुनता है।
- सर्वर सिर्फ़ `MCP_REVIT_ALLOWED_DIRECTORIES` के अंदर पढ़ता और लिखता है।
- मॉडल बदलने वाले टूल को मंज़ूर की हुई योजना चाहिए, जब तक आप मंज़ूरी बंद न करें।
- मंज़ूरी में चैनल (पैनल या कमांड लाइन) और आपका ऑपरेटिंग सिस्टम खाता दर्ज होता है। इससे यह साबित नहीं होता कि टाइप कौन कर रहा है, इसलिए जिस खाते से आप मंज़ूरी देते हैं, उस पर किसी AI क्लाइंट को शेल न दें।
- टूल कॉल ऑडिट लॉग में दर्ज होती हैं, और गोपनीय जानकारी छिपा दी जाती है।

विवरण: [docs/security.md](../security.md) और [गोपनीयता](../privacy.md)। किसी सुरक्षा कमज़ोरी की रिपोर्ट करने के लिए [SECURITY.md](../../.github/SECURITY.md) का पालन करें।

## अक्सर पूछे जाने वाले सवाल

### AEC Model Bridge क्या है?

BIM सॉफ़्टवेयर के लिए एक ओपन-सोर्स MCP सर्वर। Model Context Protocol (MCP) एक ओपन स्टैंडर्ड है जो AI असिस्टेंट को दूसरे सॉफ़्टवेयर के टूल कॉल करने देता है। यह सर्वर Revit, Rhino, IFC और Speckle के ऑपरेशन को टूल के रूप में उपलब्ध कराता है, और एक नेटिव ऐड-इन Revit वाले टूल को Revit के अंदर चलाता है।

### क्या Rhino, Grasshopper, IFC, Speckle या Navisworks के लिए कोई MCP सर्वर है?

हाँ, यही है। जो सर्वर Revit चलाता है, उसी में Rhino और Grasshopper टूल, एक IFC रीडर और Speckle टूल भी हैं। Navisworks टूल रजिस्टर हैं, पर Navisworks ऐड-इन अधूरा है। [समर्थित सॉफ़्टवेयर](#समर्थित-सॉफ़्टवेयर) देखें।

### कौन-से AI असिस्टेंट इसके साथ काम करते हैं?

कोई भी MCP क्लाइंट जो लोकल stdio सर्वर शुरू कर सके। सेटअप Claude Desktop, GitHub Copilot वाले VS Code, Cursor और Codex के लिए दस्तावेज़ में दिया गया है। Windsurf, Cline, Roo Code, Continue, Zed, Claude Code और Gemini CLI को भी काम करना चाहिए, पर इन्हें परखा नहीं गया है ([संगतता](../compatibility.md))।

### क्या AI बिना पूछे मेरा मॉडल बदल सकता है?

डिफ़ॉल्ट मोड में नहीं। मॉडल बदलने वाले टूल तब तक रुके रहते हैं जब तक कोई व्यक्ति योजना मंज़ूर न करे। `MCP_REVIT_APPROVAL_MODE=auto` के साथ मंज़ूरी छोड़ दी जाती है। [मंज़ूरी कैसे काम करती है](#मंज़ूरी-कैसे-काम-करती-है) देखें।

### क्या यह मेरा मॉडल क्लाउड पर भेजता है?

सर्वर, ऐड-इन और ब्रिज आपकी मशीन पर चलते हैं। टूल के नतीजे आपके क्लाइंट के पीछे के मॉडल प्रोवाइडर को जाते हैं। Speckle जैसे क्लाउड प्रोवाइडर तभी चलते हैं जब आप उन्हें कॉन्फ़िगर करें।

### क्या मैं इसे Revit के बिना इस्तेमाल कर सकता हूँ?

हाँ, IFC फ़ाइलों के लिए: IFC प्रोवाइडर संरचना और प्रॉपर्टी पढ़ता है, एलिमेंट क्वेरी करता है और स्कीमा वैलिडेट करता है। यह IFC फ़ाइलें संपादित नहीं करता। mock मोड भी Revit के बिना चलता है और नमूना डेटा लौटाता है। लाइव Revit काम के लिए Revit 2024 से 2027 और ऐड-इन चाहिए।

### क्या मैं इसे Autodesk के Revit MCP सर्वर के साथ चला सकता हूँ?

एक ही क्लाइंट में दोनों का इस्तेमाल UNVERIFIED (असत्यापित) है। [इस पेज](../run-beside-autodesk-revit-mcp.md) पर टूल नामों के प्रीफ़िक्स और दो सर्वर वाली कॉन्फ़िगरेशन दी गई है।

### क्या यह मुफ़्त है?

हाँ। यह Revit Linking Exception के साथ GPL-3.0-or-later के तहत ओपन सोर्स है। व्यावसायिक लाइसेंस भी उपलब्ध है ([लाइसेंसिंग](../../LICENSING.md))। Revit, Navisworks और Rhino अलग उत्पाद हैं, जिनका लाइसेंस आप ख़ुद लेते हैं।

## दस्तावेज़ीकरण

- [इंस्टॉलेशन गाइड](../install.md), [कॉन्फ़िगरेशन संदर्भ](../configuration-reference.md) और [समस्या-निवारण](../troubleshooting.md)
- [टूल संदर्भ](../tools-generated.md) और [प्रॉम्प्ट लाइब्रेरी](../prompts/README.md)
- [आर्किटेक्चर](../adr/0001-multi-provider-architecture.md) और [मॉड्यूल बनाना](../module-authoring.md)
- [सुरक्षा](../security.md) और [गोपनीयता](../privacy.md)
- [वर्ज़निंग](../versioning.md), [चेंजलॉग](../../CHANGELOG.md) और [रिलीज़ चेकलिस्ट](../release-checklist.md)
- [योगदान गाइड](../../.github/CONTRIBUTING.md), [डेवलपमेंट वर्कफ़्लो](../dev-workflow.md) और [आचार संहिता](../../.github/CODE_OF_CONDUCT.md)
- AI एजेंट के लिए: [llms.txt](../../llms.txt) और [AGENTS.md](../../AGENTS.md)

## प्रोजेक्ट और लाइसेंस

[Model Context Protocol](https://modelcontextprotocol.io) Python SDK, [IfcOpenShell](https://ifcopenshell.org), [specklepy](https://github.com/specklesystems/specklepy), [IronPython](https://ironpython.net) और अन्य से बना है। यह यहाँ बताए गए हर प्रोजेक्ट और विक्रेता से स्वतंत्र है, और उनमें से किसी ने इसका समर्थन नहीं किया है। लाइसेंस के पाठ और पैकेजों की पूरी सूची: [THIRD_PARTY_NOTICES.md](../../THIRD_PARTY_NOTICES.md)।

Hermes Desktop टूल सबसेट ([#19](https://github.com/Sam-AEC/aec-model-bridge/pull/19)) के लिए [Yuhan Jiang](https://github.com/jyh100) का, और [योगदानकर्ता पेज](https://github.com/Sam-AEC/aec-model-bridge/graphs/contributors) पर मौजूद सभी लोगों का धन्यवाद।

[A. Sam Mohammad](https://github.com/Sam-AEC) द्वारा संचालित।
[LinkedIn](https://www.linkedin.com/in/a-sam-mohammad-92790416b) |
[Issues](https://github.com/Sam-AEC/aec-model-bridge/issues)

[Revit Linking Exception के साथ GPL-3.0-or-later, या व्यावसायिक लाइसेंस](../../LICENSING.md)।

<a href="https://www.star-history.com/?repos=sam-aec%2Faec-model-bridge&type=date&legend=top-right">
  <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=sam-aec/aec-model-bridge&type=date&legend=bottom-right">
</a>
