# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · **हिन्दी** · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

**टेलीग्राम क्लाइंट API (MTProto)** के लिए इंटरैक्टिव स्वैगर संदर्भ। खोज, पैरामीटर विवरण, प्रतिक्रिया स्कीमा और RPC त्रुटियों के साथ टीएल परत 225 से 783 विधियां ब्राउज़ करें। इंटरफ़ेस अंग्रेजी और रूसी में उपलब्ध है।

[ओपन स्वैगर](https://mtproto-swagger-test-production.up.railway.app/?lang=hi) · [ओपनएपीआई JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=hi) · [किसी समस्या की रिपोर्ट करें](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## कैसे उपयोग करें

- इसके टीएल प्रकार, आवश्यक फ़ील्ड, प्रतिक्रियाएं और टेलीग्राम के दस्तावेज़ीकरण के लिंक देखने के लिए एक विधि खोलें।
- एक विधि चलाने के लिए, **अधिकृत** पर क्लिक करें और अपना `api_id`, `api_hash` और एक अधिकृत टेलीथॉन `StringSession` दर्ज करें। **इसे आज़माएं** पर क्लिक करें, फ़ील्ड भरें और पुष्टि करने से पहले JSON की समीक्षा करें।
- **प्रतिक्रियाएं** अनुभाग HTTP स्थिति, JSON मुख्य भाग, प्रतिक्रिया शीर्षलेख और एक प्रतिलिपि योग्य पावरशेल कमांड दिखाता है। सभी 64 बिट्स को संरक्षित करने के लिए TL `long` मान दशमलव स्ट्रिंग के रूप में लौटाए जाते हैं।

क्रेडेंशियल खुले टैब की मेमोरी में रहते हैं। जब आप किसी कॉल की पुष्टि करते हैं, तो ब्राउज़र उन्हें HTTP एडाप्टर पर भेजता है, जो टेलीथॉन के माध्यम से टेलीग्राम को कॉल करता है। विधि की उपलब्धता टेलीथॉन संस्करण, खाता प्रकार और अनुमतियों पर निर्भर करती है। यह एक स्वतंत्र परियोजना है.

## स्थानीय स्तर पर चलाएँ

```powershell
python -m pip install telethon==1.46.0
python server.py
```

[लोकलहोस्ट](http://127.0.0.1:8766/?lang=hi) पर स्वैगर खोलें। आप टेलीग्राम सत्र के बिना संदर्भ ब्राउज़ कर सकते हैं। दस्तावेज़ स्नैपशॉट को अद्यतन करने के लिए `fetch_schema.py` और `fetch_method_docs.py` का उपयोग करें।

## स्रोत

- [टेलीग्राम टीएल स्कीमा](https://core.telegram.org/schema)
- [टेलीग्राम क्लाइंट API तरीके](https://core.telegram.org/methods)
- [टेलीथॉन रॉ API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
