# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · **日本語** · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Telegram クライアント API（MTProto）の対話型 Swagger リファレンスです。TL レイヤー 225 の 783 メソッドを検索し、引数、レスポンス、RPC エラー、公式ドキュメントを確認できます。

[Swagger を開く](https://mtproto-swagger-test-production.up.railway.app/?lang=ja) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=ja) · [GitHub Issues](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## 使い方

各メソッドを開くと、TL 型、必須項目、レスポンスが表示されます。呼び出すときは Authorize で API ID、API hash、Telethon StringSession を入力し、実行前に JSON を確認してください。認証情報はタブのメモリに保持され、呼び出しを確定したときにアダプターへ送られます。実行結果では HTTP ステータス、JSON、ヘッダー、PowerShell コマンドを確認できます。TL long は精度を保つため文字列で返ります。

## ローカルで実行

```powershell
python -m pip install telethon==1.46.0
python server.py
```

[Swagger localhost](http://127.0.0.1:8766/?lang=ja) · [Telegram TL schema](https://core.telegram.org/schema) · [Telegram client API methods](https://core.telegram.org/methods) · [Telethon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
