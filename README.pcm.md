# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · **Naijá** · [مصري](README.arz.md)

Dis na interactive Swagger guide for di **Telegram client API (MTProto)**. You fit search 783 methods for TL layer 225, see wetin each field mean, check reply schemas, and see RPC errors.

[Open Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=pcm) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=pcm) · [Report wahala](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## How to use am

- Open any method to see di TL types, di fields wey you must fill, possible replies and links to Telegram documentation.
- To run method, click **Authorize**, put your `api_id`, `api_hash` and authorized Telethon `StringSession`. Click **Try am**, fill di fields and check di JSON before you confirm.
- For **Replies**, you go see HTTP status, JSON body, reply headers and PowerShell command wey you fit copy. TL `long` values dey come as decimal strings so all 64 bits go remain correct.

Your keys dey stay for memory inside di tab wey you open. When you confirm di call, your browser go send dem to di HTTP adapter wey dey call Telegram through Telethon. Di methods wey go work depend on Telethon version, your account type and permissions. Dis project dey independent.

## Run am for your computer

```powershell
python -m pip install telethon==1.46.0
python server.py
```

Open [Swagger for localhost](http://127.0.0.1:8766/?lang=pcm). You fit browse di guide without Telegram session. Use `fetch_schema.py` and `fetch_method_docs.py` to update di copy of di documentation.

## Where di documentation come from

- [Telegram TL schema](https://core.telegram.org/schema)
- [Telegram client API methods](https://core.telegram.org/methods)
- [Telethon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
