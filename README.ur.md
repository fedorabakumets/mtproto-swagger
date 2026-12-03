# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · **اردو** · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

**ٹیلیگرام کلائنٹ API (MTProto)** کے لیے انٹرایکٹو سویگر حوالہ۔ TL پرت 225 سے 783 طریقوں کو براؤز کریں، تلاش، پیرامیٹر کی تفصیل، جوابی اسکیموں اور RPC غلطیوں کے ساتھ۔

[Open Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=ur) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=ur) · [مسئلہ کی اطلاع دیں](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## استعمال کرنے کا طریقہ

- اس کی TL اقسام، مطلوبہ فیلڈز، جوابات اور ٹیلیگرام کی دستاویزات کے لنکس دیکھنے کے لیے ایک طریقہ کھولیں۔
- طریقہ چلانے کے لیے، **Authorize** پر کلک کریں اور اپنا `api_id`، `api_hash` اور ایک مجاز ٹیلی تھون `StringSession` درج کریں۔ **اسے آزمائیں** پر کلک کریں، کھیتوں کو پُر کریں اور تصدیق کرنے سے پہلے JSON کا جائزہ لیں۔
- **جوابات** سیکشن HTTP اسٹیٹس، JSON باڈی، رسپانس ہیڈرز اور ایک قابل کاپی پاور شیل کمانڈ دکھاتا ہے۔ تمام 64 بٹس کو محفوظ رکھنے کے لیے TL `long` ویلیوز کو ڈیسیمل سٹرنگ کے طور پر واپس کیا جاتا ہے۔

اسناد کھلے ٹیب کی میموری میں رہتی ہیں۔ جب آپ کال کی تصدیق کرتے ہیں، تو براؤزر انہیں HTTP اڈاپٹر پر بھیجتا ہے، جو ٹیلیگرام کو ٹیلی تھون کے ذریعے کال کرتا ہے۔ طریقہ کی دستیابی ٹیلی تھون ورژن، اکاؤنٹ کی قسم اور اجازتوں پر منحصر ہے۔ یہ ایک آزاد منصوبہ ہے۔

## مقامی طور پر چلائیں۔

```powershell
python -m pip install telethon==1.46.0
python server.py
```

[Swagger on localhost](http://127.0.0.1:8766/?lang=ur) کھولیں۔ آپ ٹیلیگرام سیشن کے بغیر حوالہ براؤز کر سکتے ہیں۔ دستاویزی اسنیپ شاٹ کو اپ ڈیٹ کرنے کے لیے `fetch_schema.py` اور `fetch_method_docs.py` استعمال کریں۔

## ذرائع

- [ٹیلیگرام TL سکیما](https://core.telegram.org/schema)
- [ٹیلیگرام کلائنٹ API طریقے](https://core.telegram.org/methods)
- [ٹیلی تھون را API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
