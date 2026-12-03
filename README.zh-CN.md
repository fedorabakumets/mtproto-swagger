# Telegram MTProto Swagger

[English](README.en.md) · **简体中文** · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

**Telegram 客户端 API (MTProto)** 的交互式 Swagger 参考。浏览 TL 225 层的 783 个方法，包括搜索、参数描述、响应模式和 RPC 错误。

[开放 Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=zh-CN) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=zh-CN) · [报告问题](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## 如何使用

- 打开一个方法以查看其 TL 类型、必填字段、响应以及 Telegram 文档的链接。
- 要运行方法，请单击 **授权** 并输入您的 `api_id`、`api_hash` 和授权的 Telethon `StringSession`。单击 **尝试一下**，填写字段并在确认之前查看JSON。
- **响应**部分显示 HTTP 状态、JSON 正文、响应标头和可复制的 PowerShell 命令。 TL `long` 值以十进制字符串形式返回，以保留所有 64 位。

凭据保留在打开的选项卡的内存中。当您确认呼叫时，浏览器会将其发送到 HTTP 适配器，该适配器通过 Telethon 调用 Telegram。方法的可用性取决于 Telethon 版本、帐户类型和权限。这是一个独立的项目。

## 本地运行

```powershell
python -m pip install telethon==1.46.0
python server.py
```

在本地主机上打开 [Swagger](http://127.0.0.1:8766/?lang=zh-CN)。您无需 Telegram 会话即可浏览参考资料。使用`fetch_schema.py`和`fetch_method_docs.py`更新文档快照。

## 来源

- [电报 TL 模式](https://core.telegram.org/schema)
- [Telegram 客户端API方法](https://core.telegram.org/methods)
- [电视节目原始API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
