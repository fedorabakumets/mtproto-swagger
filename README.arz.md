# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · **مصري**

ده دليل Swagger تفاعلي لـ Telegram Client API (MTProto). تقدر تدور في 783 طريقة من طبقة TL 225 وتشوف الحقول والردود وأخطاء RPC وروابط التوثيق.

[افتح Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=arz) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=arz) · [GitHub Issues](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## تستخدمه إزاي

افتح الطريقة عشان تشوف أنواع TL والحقول المطلوبة والردود. عشان تجرّبها، دوس Authorize وحط API ID وAPI hash وTelethon StringSession، وراجع الـ JSON قبل التأكيد. بيانات الدخول بتفضل في ذاكرة التبويب، وبتتبعت للوسيط وقت تأكيد الطلب. الرد بيعرض حالة HTTP والـ JSON والهيدرز وأمر PowerShell. قيم TL long بترجع كنص عشان الدقة.

## شغّله عندك

```powershell
python -m pip install telethon==1.46.0
python server.py
```

[Swagger localhost](http://127.0.0.1:8766/?lang=arz) · [Telegram TL schema](https://core.telegram.org/schema) · [Telegram client API methods](https://core.telegram.org/methods) · [Telethon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
