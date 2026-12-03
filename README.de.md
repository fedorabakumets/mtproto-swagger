# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · **Deutsch** · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Interaktive Swagger-Referenz für den **Telegram-Client API (MTProto)**. Durchsuchen Sie 783 Methoden der TL-Schicht 225 mit Suche, Parameterbeschreibungen, Antwortschemata und RPC Fehlern.

[Open Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=de) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=de) · [Ein Problem melden](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## Wie man es benutzt

- Öffnen Sie eine Methode, um deren TL-Typen, erforderliche Felder, Antworten und Links zur Telegram-Dokumentation anzuzeigen.
- Um eine Methode auszuführen, klicken Sie auf **Autorisieren** und geben Sie Ihre `api_id`, `api_hash` und einen autorisierten Telethon `StringSession` ein. Klicken Sie auf **Ausprobieren**, füllen Sie die Felder aus und überprüfen Sie die JSON, bevor Sie bestätigen.
– Der Abschnitt **Antworten** zeigt den HTTP-Status, JSON-Text, Antwortheader und einen kopierbaren PowerShell-Befehl. TL `long`-Werte werden als Dezimalzeichenfolgen zurückgegeben, um alle 64 Bits beizubehalten.

Anmeldeinformationen bleiben im Speicher des geöffneten Tabs. Wenn Sie einen Anruf bestätigen, sendet der Browser ihn an den HTTP-Adapter, der Telegram über Telethon aufruft. Die Verfügbarkeit der Methode hängt von der Telethon-Version, dem Kontotyp und den Berechtigungen ab. Dies ist ein unabhängiges Projekt.

## Lokal ausführen

```powershell
python -m pip install telethon==1.46.0
python server.py
```

Öffnen Sie [Swagger auf localhost](http://127.0.0.1:8766/?lang=de). Sie können die Referenz ohne Telegram-Sitzung durchsuchen. Verwenden Sie `fetch_schema.py` und `fetch_method_docs.py`, um den Dokumentations-Snapshot zu aktualisieren.

## Quellen

- [Telegramm-TL-Schema](https://core.telegram.org/schema)
- [Telegram-Client API Methoden](https://core.telegram.org/methods)
- [Telethon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
