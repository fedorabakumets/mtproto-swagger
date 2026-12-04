# Telegram MTProto Swagger

**English** · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Explore the Telegram **Client API (MTProto)** in Swagger UI. Browse 899 methods from TL layer 236, inspect their schemas and RPC errors, and run requests directly from your browser.

[Open Swagger](https://fedorabakumets.github.io/mtproto-swagger/?lang=en) · [Try users.getFullUser](https://fedorabakumets.github.io/mtproto-swagger/methods/en/users.getFullUser/) · [OpenAPI JSON](https://fedorabakumets.github.io/mtproto-swagger/openapi-en.json)

![Swagger demo showing a Telegram request and its response](docs/swagger-demo.gif)

## Try a method

1. Open a method and select **Try it out**.
2. Configure your **API ID** through **Authorize**. To call Telegram as your account, also provide your API hash and an authorized StringSession.
3. Fill in the parameters and click **Execute**. The **Responses** section shows the request, Telegram response, and any RPC error.

On GitHub Pages, the browser connects directly to Telegram through WebSocket. Connection settings stay in the current tab's session storage and can be cleared using **Disconnect**. The reference and examples are available without signing in.

## Run locally

```sh
npm ci
npm run build:pages
python -m http.server 8771 --bind 127.0.0.1 --directory pages-dist
```

Open [Swagger on localhost](http://127.0.0.1:8771/?lang=en). The preview build includes three static method pages for each language. Use `npm run build:pages:full` to generate all method pages and the sitemap.

## Project links

- [Discussions](https://github.com/fedorabakumets/mtproto-swagger/discussions) · [Releases](https://github.com/fedorabakumets/mtproto-swagger/releases)
- [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [License](LICENSE)
- [Telegram Client API](https://core.telegram.org/api) · [Teleproto](https://github.com/sanyok12345/teleproto)

This is an independent project. Bundled third-party materials retain their respective licenses and notices, including [Swagger UI](vendor/LICENSE).
