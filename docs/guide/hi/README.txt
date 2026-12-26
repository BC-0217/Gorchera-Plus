Gorchera Plus 0.6.0 | हिन्दी मार्गदर्शिका
केवल GorcheraPlus.exe ज़रूरी है। GorcheraProviders.exe एक वैकल्पिक डैशबोर्ड है।
MCP: 23 (default) / 25 (--worker) / 27 (manual) · CLI: 1 Codex / 2 Claude Code / 3 Gemini / 4 agy

Windows x64: EXE को स्थायी फ़ोल्डर में रखें। Codex के लिए 1, Claude Code के लिए 2 या मैन्युअल JSON के लिए 3 चुनें। पहले संबंधित CLI स्थापित करें और पंजीकरण के बाद क्लाइंट फिर से शुरू करें। शुरुआती योजना एक उदाहरण है। नीचे दिए Python कमांड केवल स्रोत कोड के लिए हैं।
https://github.com/BC-0217/Gorchera-Plus/releases/tag/v0.6.0

सभी 23 MCP टूल मूल Gorchera के बिना चलते हैं। दूसरे चरण में Enter स्थानीय जाँच, 1 Codex और 2 Claude Code चुनता है। AI के लिए लॉगिन और शुल्क की अनुमति आवश्यक है। डिफ़ॉल्ट रूप से कोई फ़ाइल नहीं भेजी जाती। --share चुने गए inspect इनपुट भेजता है। समानांतर काम और क्रमिक श्रृंखलाएँ उपलब्ध हैं। review में परिणाम और अंतर जाँचें। स्वीकृति केवल अगले चरण को परिणाम देती है, मूल फ़ाइल नहीं बदलती। interrupted काम फिर शुरू करने से पहले प्रदाता का रिकॉर्ड जाँचें। अलग इंजन केवल पुराने run --engine के लिए है।

gorchera_start_job {"goal":"Review","request_id":"review-001"}
gorchera_status {"job_id":"ID","wait":true}
gorchera_artifacts {"job_id":"ID"}
gorchera_diff {"job_id":"ID"}

MCP: plus_preflight {} | plus_runs {} | plus_checkpoint_draft {}
+ plus_audit {"jobs":[{"status":"done"}]} | plus_review {"packet": …} (examples/review.json)

Python 3.11 या नया संस्करण इस्तेमाल करें। रिपॉज़िटरी के मूल फ़ोल्डर से कमांड चलाएँ। उदाहरण किसी मॉडल को नहीं बुलाता। योजना जाँचकर PLAN_ID की जगह दिखाया गया id लिखें।

python -m gplus plan examples/plan.json
python -m gplus run examples/plan.json --approve PLAN_ID
python -m gplus status examples/plan.json
python -m gplus review examples/review.json
python -m gplus dashboard examples/plan.json
python -m gplus mcp examples/plan.json

1. प्रारंभिक जाँच: plan इनपुट का पथ और आकार जाँचता है। इंजन के काम के लिए Git की स्थिति, कमांड और प्रोग्राम भी जाँचता है। doctor अलग से स्थापित इंजन का कनेक्शन जाँचता है।

2. नियम: जाँचे गए निर्देश rules में लिखें। rules_file और rules_sha256 देने पर मूल दस्तावेज़ बदलते ही काम रुकता है। दस्तावेज़ की स्वतः व्याख्या नहीं होती।

3. कार्य: inspect फ़ाइलों के हैश दर्ज करता है और verify उन्हें अपेक्षित हैश से मिलाता है। implement, fix और integrate के काम Gorchera को दिए जाते हैं।

4. चयन: सक्रिय Codex या Claude प्रोफ़ाइल में से पहली योग्य प्रोफ़ाइल चुनी जाती है। बचा हुआ कोटा सीधे नहीं जाँचा जाता।

5. क्रम: needs के सभी काम सफल होने पर ही अगला काम चलता है। slots इंजन के एक साथ चलने वाले कामों की सीमा 1 से 8 तक तय करता है।

6. विफलता: audit कामों की JSON सूची में त्रुटियों को वर्गीकृत करता है। submitting पर अटकने पर दोबारा भेजने से पहले इंजन के रिकॉर्ड जाँचें।

7. खपत: इनपुट के बाइट और निर्देश की लंबाई सीमित हैं। टोकन की जानकारी न मिलने का अर्थ शून्य खपत नहीं है।

8. हस्तांतरण: handoff रन के रिकॉर्ड से हर स्थिति की गिनती और हैश निकालता है। RepoPlane के लिए केवल मसौदा बनता है, भेजा नहीं जाता।

9. समीक्षा: review दिए गए प्रमाण, आपत्तियाँ, जवाब और मॉडल के नाम जाँचता है। अनसुलझे मुद्दे आश्रित काम रोकते हैं। किसी मॉडल को नहीं बुलाया जाता।

10. निगरानी: dashboard हर सेकंड Tk से स्थानीय स्थिति पढ़ता है। MCP: plus_preflight · plus_runs · plus_checkpoint_draft · plus_audit · plus_review.

इंजन के असली काम पर शुल्क लग सकता है। लिखने योग्य फ़ाइलों की सूची सुरक्षा घेरा नहीं है। केवल विश्वसनीय रिपॉज़िटरी इस्तेमाल करें। इंजन का कनेक्शन और नकली कार्य जाँचे गए हैं, सशुल्क मॉडल नहीं।

https://github.com/BC-0217/Gorchera-Plus
