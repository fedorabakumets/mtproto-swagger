# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · **Español** · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · [Русский](README.md) · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Referencia interactiva de Swagger para el **cliente Telegram API (MTProto)**. Explore 783 métodos de la capa TL 225, con búsqueda, descripciones de parámetros, esquemas de respuesta y errores RPC.

[Open Swagger](https://mtproto-swagger-test-production.up.railway.app/?lang=es) · [OpenAPI JSON](https://mtproto-swagger-test-production.up.railway.app/openapi.json?lang=es) · [Reportar un problema](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## Cómo utilizar

- Abra un método para ver sus tipos de TL, campos obligatorios, respuestas y enlaces a la documentación de Telegram.
- Para ejecutar un método, haga clic en **Autorizar** e ingrese su `api_id`, `api_hash` y un Telethon autorizado `StringSession`. Haz clic en **Pruébalo**, completa los campos y revisa el JSON antes de confirmar.
- La sección **Respuestas** muestra el estado HTTP, el cuerpo JSON, los encabezados de respuesta y un comando de PowerShell copiable. Los valores TL `long` se devuelven como cadenas decimales para conservar los 64 bits.

Las credenciales permanecen en la memoria de la pestaña abierta. Cuando confirmas una llamada, el navegador las envía al adaptador HTTP, que llama a Telegram a través de Telethon. La disponibilidad del método depende de la versión del Telethon, el tipo de cuenta y los permisos. Este es un proyecto independiente.

## Ejecutar localmente

```powershell
python -m pip install telethon==1.46.0
python server.py
```

Abra [Swagger en localhost](http://127.0.0.1:8766/?lang=es). Puedes navegar por la referencia sin sesión de Telegram. Utilice `fetch_schema.py` y `fetch_method_docs.py` para actualizar la instantánea de la documentación.

## Fuentes

- [Esquema TL de Telegram](https://core.telegram.org/schema)
- [Cliente de Telegram API métodos](https://core.telegram.org/methods)
- [Telethon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
