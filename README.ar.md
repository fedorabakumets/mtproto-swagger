# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · **العربية** · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

مرجع Swagger التفاعلي **لعميل Telegram API (MTProto)**. تصفح 783 طريقة من طبقة TL 225، مع البحث وأوصاف المعلمات ومخططات الاستجابة وأخطاء RPC.

[افتح Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=ar) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=ar) · [الإبلاغ عن مشكلة](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## طريقة الاستخدام

- افتح طريقة لرؤية أنواع TL والحقول المطلوبة والاستجابات والروابط إلى وثائق Telegram.
- لتشغيل طريقة ما، انقر فوق **تفويض** وأدخل `api_id`، `api_hash` وTelethon معتمد `StringSession`. انقر **جربه**، واملأ الحقول وراجع JSON قبل التأكيد.
- يعرض قسم **الردود** الحالة HTTP والنص JSON ورؤوس الاستجابة وأمر PowerShell القابل للنسخ. يتم إرجاع قيم TL `long` كسلاسل عشرية للحفاظ على جميع البتات البالغ عددها 64 بت.

تبقى بيانات الاعتماد في ذاكرة علامة التبويب المفتوحة. عند تأكيد مكالمة، يرسلها المتصفح إلى المحول HTTP، الذي يتصل بـ Telegram عبر Telethon. يعتمد توفر الطريقة على إصدار Telethon ونوع الحساب والأذونات. هذا مشروع مستقل.

## تشغيل محليا

```powershell
python -m pip install telethon==1.46.0
python server.py
```

افتح [Swagger على المضيف المحلي](http://127.0.0.1:8766/?lang=ar). يمكنك تصفح المرجع بدون جلسة Telegram. استخدم `fetch_schema.py` و`fetch_method_docs.py` لتحديث لقطة التوثيق.

## المصادر

- [مخطط Telegram TL](https://core.telegram.org/schema)
- [عميل التليجرام API الطرق](https://core.telegram.org/methods)
- [تيليثون راو API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
