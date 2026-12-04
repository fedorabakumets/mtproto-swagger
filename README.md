# Telegram MTProto Swagger

[English](README.en.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · **Русский** · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Интерактивный Swagger-справочник **клиентского API Telegram (MTProto)**. В каталоге 783 метода слоя TL 225, поиск по методам, описания параметров, схемы ответа и RPC-ошибки.

[Открыть Swagger](https://fedorabakumets.github.io/mtproto-swagger/) · [OpenAPI JSON](https://fedorabakumets.github.io/mtproto-swagger/openapi-ru.json) · [Сообщить об ошибке](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

## Как пользоваться

- Открой карточку метода, чтобы посмотреть типы TL, обязательные поля, ответы и ссылки на документацию Telegram.
- Для вызова нажми **Authorize** и введи свои `api_id`, `api_hash` и авторизованную Telethon `StringSession`. Затем нажми **«Попробовать»**, заполни параметры и проверь JSON перед подтверждением.
- В разделе **«Ответы»** появятся HTTP-статус, JSON, заголовки и копируемый пример для PowerShell. 64-битные значения TL `long` передаются строками, чтобы браузер сохранял точность.

Данные подключения хранятся в памяти открытой вкладки. При подтверждении вызова браузер передаёт их HTTP-адаптеру, который обращается к Telegram через Telethon. Доступность конкретного вызова зависит от версии Telethon, типа аккаунта и его прав. Проект независимый.

## Локальный запуск

```powershell
python -m pip install telethon==1.46.0
python server.py
```

Открой [Swagger на localhost](http://127.0.0.1:8766/). Справочник работает без Telegram-сессии. Для обновления снимка документации используются `fetch_schema.py` и `fetch_method_docs.py`.

## Источники

- [Схема Telegram TL](https://core.telegram.org/schema)
- [Методы клиентского API Telegram](https://core.telegram.org/methods)
- [Telethon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
- [Teleproto TL 236](https://github.com/sanyok12345/teleproto/blob/f59adf0c34c4e2f02a95d29d78375b154aa9ef23/teleproto_generator/static/tl/api.tl)


## Статический справочник

После `npm ci` команда `npm run build:pages` собирает Swagger и по три карточки методов для каждого языка в `pages-dist/`. Для просмотра запусти `python -m http.server 8771 --bind 127.0.0.1 --directory pages-dist` и открой [список языков статического справочника](http://127.0.0.1:8771/methods/).

Команда `npm run build:pages:full` собирает все страницы методов и `sitemap.xml`. Эту же команду использует GitHub Actions.
