# Telegram MTProto Swagger

[English](README.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · **Русский** · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Интерактивный Swagger-справочник **клиентского API Telegram (MTProto)**. В каталоге 899 методов слоя TL 236, поиск по методам, описания параметров, схемы ответа и RPC-ошибки.

[Открыть Swagger](https://fedorabakumets.github.io/mtproto-swagger/) · [OpenAPI JSON](https://fedorabakumets.github.io/mtproto-swagger/openapi-ru.json) · [Сообщить об ошибке](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

![Демонстрация выполнения запроса в Swagger](docs/swagger-demo.gif)

## Как пользоваться

- Открой метод в каталоге.
- Нажми **«Авторизация»** и введи API ID, API hash и авторизованную StringSession.
- Заполни JSON или отдельные поля и нажми **«Выполнить запрос»**. Ответ Telegram появится в панели запроса. Во вкладке **«Ответы»** доступны примеры по схеме и описания RPC-ошибок.

Версия на GitHub Pages подключается к Telegram напрямую из браузера. Настройки остаются в хранилище текущей вкладки. Кнопка **«Отключить»** удаляет их. Проект независимый.

## Источники

- [Схема Telegram TL](https://core.telegram.org/schema)
- [Методы клиентского API Telegram](https://core.telegram.org/methods)
- [Telethon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
- [Teleproto TL 236](https://github.com/sanyok12345/teleproto/blob/f59adf0c34c4e2f02a95d29d78375b154aa9ef23/teleproto_generator/static/tl/api.tl)


## Статический справочник

После `npm ci` команда `npm run build:pages` собирает Swagger и по три карточки методов для каждого языка в `pages-dist/`. Для просмотра запусти `python -m http.server 8771 --bind 127.0.0.1 --directory pages-dist` и открой [список языков статического справочника](http://127.0.0.1:8771/methods/).

Команда `npm run build:pages:full` собирает все страницы методов и `sitemap.xml`. Эту же команду использует GitHub Actions.
