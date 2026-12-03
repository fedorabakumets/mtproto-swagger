# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · **বাংলা** · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

**টেলিগ্রাম ক্লায়েন্ট API (MTProto)** এর জন্য ইন্টারেক্টিভ সোয়াগার রেফারেন্স। অনুসন্ধান, পরামিতি বর্ণনা, প্রতিক্রিয়া স্কিমা এবং RPC ত্রুটি সহ TL স্তর 225 থেকে 783 টি পদ্ধতি ব্রাউজ করুন। ইন্টারফেসটি ইংরেজি এবং রাশিয়ান ভাষায় উপলব্ধ।

[Open Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=bn) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=bn) · [একটি সমস্যা প্রতিবেদন করুন](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## কিভাবে ব্যবহার করবেন

- এর TL প্রকার, প্রয়োজনীয় ক্ষেত্র, প্রতিক্রিয়া এবং টেলিগ্রামের ডকুমেন্টেশনের লিঙ্ক দেখতে একটি পদ্ধতি খুলুন।
- একটি পদ্ধতি চালানোর জন্য, **অনুমোদিত** এ ক্লিক করুন এবং আপনার `api_id`, `api_hash` এবং একটি অনুমোদিত টেলিথন `StringSession` লিখুন। **এটি ব্যবহার করে দেখুন** ক্লিক করুন, ক্ষেত্রগুলি পূরণ করুন এবং নিশ্চিত করার আগে JSON পর্যালোচনা করুন৷
- **প্রতিক্রিয়া** বিভাগটি HTTP স্থিতি, JSON বডি, প্রতিক্রিয়া শিরোনাম এবং একটি অনুলিপিযোগ্য PowerShell কমান্ড দেখায়। সমস্ত 64 বিট সংরক্ষণের জন্য TL `long` মানগুলি দশমিক স্ট্রিং হিসাবে ফেরত দেওয়া হয়।

শংসাপত্রগুলি খোলা ট্যাবের মেমরিতে থাকে। আপনি যখন একটি কল নিশ্চিত করেন, ব্রাউজার তাদের HTTP অ্যাডাপ্টারে পাঠায়, যা টেলিথনের মাধ্যমে টেলিগ্রামকে কল করে। পদ্ধতির প্রাপ্যতা টেলিথন সংস্করণ, অ্যাকাউন্টের ধরন এবং অনুমতির উপর নির্ভর করে। এটি একটি স্বাধীন প্রকল্প।

## স্থানীয়ভাবে চালান

```powershell
python -m pip install telethon==1.46.0
python server.py
```

খুলুন [Swagger on localhost](http://127.0.0.1:8766/?lang=bn)। আপনি টেলিগ্রাম সেশন ছাড়াই রেফারেন্স ব্রাউজ করতে পারেন। ডকুমেন্টেশন স্ন্যাপশট আপডেট করতে `fetch_schema.py` এবং `fetch_method_docs.py` ব্যবহার করুন।

## সূত্র

- [টেলিগ্রাম TL স্কিমা](https://core.telegram.org/schema)
- [টেলিগ্রাম ক্লায়েন্ট API পদ্ধতি](https://core.telegram.org/methods)
- [টেলিথন কাঁচা API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
