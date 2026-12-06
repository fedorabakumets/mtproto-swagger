# Telegram MTProto Swagger

**English** · [Русский](README.ru.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Explore the Telegram **Client API (MTProto)**. Browse methods from the published TL layer, inspect their schemas and RPC errors, and run requests from your browser. The catalog displays the layer, method count and Teleproto version for the published build.

[Download OpenAPI JSON](https://fedorabakumets.github.io/mtproto-swagger/openapi-en.json) · [Open the catalog](https://fedorabakumets.github.io/mtproto-swagger/index-en.html) · [Try users.getFullUser](https://fedorabakumets.github.io/mtproto-swagger/methods/en/users.getFullUser/)

The source code is open under the [MIT license](LICENSE). If the catalog helps you, **star this repository** so more developers can discover it.

## Reuse the OpenAPI specification

OpenAPI JSON is available in **15 languages**. On the [catalog site](https://fedorabakumets.github.io/mtproto-swagger/index-en.html), choose a language in the header and click **Download OpenAPI JSON** to download that language version.

### OpenAPI JSON by language

| Language | Language | Language |
| --- | --- | --- |
| [العربية](https://fedorabakumets.github.io/mtproto-swagger/openapi-ar.json) | [مصري](https://fedorabakumets.github.io/mtproto-swagger/openapi-arz.json) | [বাংলা](https://fedorabakumets.github.io/mtproto-swagger/openapi-bn.json) |
| [Deutsch](https://fedorabakumets.github.io/mtproto-swagger/openapi-de.json) | [English](https://fedorabakumets.github.io/mtproto-swagger/openapi-en.json) | [Español](https://fedorabakumets.github.io/mtproto-swagger/openapi-es.json) |
| [Français](https://fedorabakumets.github.io/mtproto-swagger/openapi-fr.json) | [हिन्दी](https://fedorabakumets.github.io/mtproto-swagger/openapi-hi.json) | [Bahasa Indonesia](https://fedorabakumets.github.io/mtproto-swagger/openapi-id.json) |
| [日本語](https://fedorabakumets.github.io/mtproto-swagger/openapi-ja.json) | [Naijá](https://fedorabakumets.github.io/mtproto-swagger/openapi-pcm.json) | [Português](https://fedorabakumets.github.io/mtproto-swagger/openapi-pt.json) |
| [Русский](https://fedorabakumets.github.io/mtproto-swagger/openapi-ru.json) | [اردو](https://fedorabakumets.github.io/mtproto-swagger/openapi-ur.json) | [简体中文](https://fedorabakumets.github.io/mtproto-swagger/openapi-zh-CN.json) |

- Import the JSON into [Postman](https://learning.postman.com/v11/docs/getting-started/importing-and-exporting/importing-from-swagger) or another OpenAPI tool to build collections and test cases.
- Reuse request and response schemas in your own documentation, form builders, or JSON validation tools.
- Use method descriptions and input schemas to define tools for your own MCP server. Connect its handlers to an MTProto client.

To run requests outside this site, connect your tool to an MTProto client or an HTTP adapter. The published JSON describes calls and data shapes.

### Browse the catalog

![Searching for users.getUsers, viewing its request fields and opening an example response](docs/swagger-demo.gif)

### Run a live request

The demo runs `help.getConfig`. After clicking **Run request**, the panel shows **Telegram response** and **200 OK**.

![Clicking Run request and receiving a live Telegram response for help.getConfig](docs/swagger-live-demo.gif)

## Try a method

1. Open a method from the catalog.
2. Select **Authorize** and enter your API ID, API hash and an authorized StringSession.
3. Fill in the request as JSON or use individual fields, then select **Execute request**. The request panel shows the live response. The **Responses** tab lists schema examples and documented RPC errors.

## How it works

| Component | Role |
| --- | --- |
| Python | Generates OpenAPI and localized static method pages from the pinned Telegram TL schema |
| [Teleproto](https://github.com/sanyok12345/teleproto) | Sends MTProto requests from the browser |
| [big-integer](https://www.npmjs.com/package/big-integer) | Preserves the precision of Telegram’s 64-bit values |
| [esbuild](https://esbuild.github.io/) | Bundles the browser client |

## How updates work

1. A daily GitHub Actions job compares the npm `latest` release of Teleproto with the pinned dependency in [package.json](package.json).
2. When a newer stable release appears, the job fetches the TL schema from its exact release commit, checks the layer and schema contents, and lists added, removed and changed method signatures.
3. The job updates the pinned dependency and translations for new strings, runs tests and the preview build, and opens an update PR. After the PR is merged, GitHub Pages rebuilds the full catalog, localized OpenAPI files and sitemap. The homepage shows the deployed commit and date.

[Update checks](https://github.com/fedorabakumets/mtproto-swagger/actions/workflows/update-teleproto.yml) · [Latest deployments](https://github.com/fedorabakumets/mtproto-swagger/actions/workflows/pages.yml) · [Pinned TL schema](teleproto-layer.tl)

## Security and ownership

The reference and examples are available without signing in. On GitHub Pages, requests go from your browser directly to Telegram over WebSocket. Connection credentials stay in the tab’s session storage. Review the browser client and use the security policy to report vulnerabilities. [Browser client source](browser-telegram.js) · [Security policy](SECURITY.md)

Created by [Фёдор (@fedorabakumets)](https://github.com/fedorabakumets). This is an independent project.

## Run locally

```sh
npm ci
npm run build:pages
python -m http.server 8771 --bind 127.0.0.1 --directory pages-dist
```

Open [the catalog on localhost](http://127.0.0.1:8771/index-en.html). The preview build includes three static method pages for each language. Use `npm run build:pages:full` to generate all method pages and the sitemap.

## Project links

- [Discussions](https://github.com/fedorabakumets/mtproto-swagger/discussions) · [Releases](https://github.com/fedorabakumets/mtproto-swagger/releases)
- [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [License](LICENSE)
- [Telegram Client API](https://core.telegram.org/api) · [Teleproto](https://github.com/sanyok12345/teleproto)

Third-party materials in the repository retain their respective licenses and notices, including [Swagger UI](vendor/LICENSE).
