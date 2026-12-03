# Telegram MTProto Swagger

**English** · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

[Swagger on GitHub Pages](https://fedorabakumets.github.io/mtproto-swagger/?lang=en)

Interactive Swagger reference for the **Telegram client API (MTProto)**. Browse 783 methods from TL layer 225, with search, parameter descriptions, response schemas and RPC errors.

[Open Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=en) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=en) · [Report an issue](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## How to use

- Open a method to see its TL types, required fields, responses and links to Telegram's documentation.
- To run a method, click **Authorize** and enter your `api_id`, `api_hash` and an authorized Telethon `StringSession`. Click **Try it out**, fill in the fields and review the JSON before confirming.
- The **Responses** section shows the HTTP status, JSON body, response headers and a copyable PowerShell command. TL `long` values are returned as decimal strings to preserve all 64 bits.

Credentials stay in the open tab's memory. When you confirm a call, the browser sends them to the HTTP adapter, which calls Telegram through Telethon. Method availability depends on the Telethon version, account type and permissions. This is an independent project.

## Run locally

```powershell
python -m pip install telethon==1.46.0
python server.py
```

Open [Swagger on localhost](http://127.0.0.1:8766/?lang=en). You can browse the reference without a Telegram session. Use `fetch_schema.py` and `fetch_method_docs.py` to update the documentation snapshot.

## Sources

- [Telegram TL schema](https://core.telegram.org/schema)
- [Telegram client API methods](https://core.telegram.org/methods)
- [Telethon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
- [Teleproto TL 236](https://github.com/sanyok12345/teleproto/blob/f59adf0c34c4e2f02a95d29d78375b154aa9ef23/teleproto_generator/static/tl/api.tl)
