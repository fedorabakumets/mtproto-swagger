# Telegram MTProto Swagger

[English](README.md) · [简体中文](README.zh-CN.md) · [हिन्दी](README.hi.md) · [Español](README.es.md) · [العربية](README.ar.md) · [Français](README.fr.md) · [বাংলা](README.bn.md) · [Português](README.pt.md) · [Bahasa Indonesia](README.id.md) · [اردو](README.ur.md) · **Русский** · [Deutsch](README.de.md) · [日本語](README.ja.md) · [Naijá](README.pcm.md) · [مصري](README.arz.md)

Интерактивный Swagger-справочник **клиентского API Telegram (MTProto)**. В каталоге есть поиск, параметры методов, схемы ответов и RPC-ошибки. Слой TL, число методов и версия Teleproto показаны для опубликованной сборки.

[Скачать OpenAPI JSON](https://fedorabakumets.github.io/mtproto-swagger/openapi-ru.json) · [Открыть каталог](https://fedorabakumets.github.io/mtproto-swagger/) · [Сообщить об ошибке](https://github.com/fedorabakumets/mtproto-swagger/issues/new)

Код открыт под [лицензией MIT](LICENSE). Если справочник вам пригодился, **поставьте звезду репозиторию**. Так другим разработчикам будет проще найти проект.

## Где использовать OpenAPI JSON

OpenAPI JSON доступен на **15 языках**. Выберите язык в шапке [сайта](https://fedorabakumets.github.io/mtproto-swagger/) и нажмите **«Скачать OpenAPI JSON»**, чтобы получить файл на выбранном языке.

### OpenAPI JSON по языкам

| Язык | Язык | Язык |
| --- | --- | --- |
| [العربية](https://fedorabakumets.github.io/mtproto-swagger/openapi-ar.json) | [مصري](https://fedorabakumets.github.io/mtproto-swagger/openapi-arz.json) | [বাংলা](https://fedorabakumets.github.io/mtproto-swagger/openapi-bn.json) |
| [Deutsch](https://fedorabakumets.github.io/mtproto-swagger/openapi-de.json) | [English](https://fedorabakumets.github.io/mtproto-swagger/openapi-en.json) | [Español](https://fedorabakumets.github.io/mtproto-swagger/openapi-es.json) |
| [Français](https://fedorabakumets.github.io/mtproto-swagger/openapi-fr.json) | [हिन्दी](https://fedorabakumets.github.io/mtproto-swagger/openapi-hi.json) | [Bahasa Indonesia](https://fedorabakumets.github.io/mtproto-swagger/openapi-id.json) |
| [日本語](https://fedorabakumets.github.io/mtproto-swagger/openapi-ja.json) | [Naijá](https://fedorabakumets.github.io/mtproto-swagger/openapi-pcm.json) | [Português](https://fedorabakumets.github.io/mtproto-swagger/openapi-pt.json) |
| [Русский](https://fedorabakumets.github.io/mtproto-swagger/openapi-ru.json) | [اردو](https://fedorabakumets.github.io/mtproto-swagger/openapi-ur.json) | [简体中文](https://fedorabakumets.github.io/mtproto-swagger/openapi-zh-CN.json) |

- Импортируйте JSON в [Postman](https://learning.postman.com/v11/docs/getting-started/importing-and-exporting/importing-from-swagger) или другой инструмент с поддержкой OpenAPI, чтобы собрать коллекции запросов и тестовые сценарии.
- Используйте схемы запроса и ответа в своей документации, конструкторах форм и для проверки JSON.
- Возьмите описания методов и входные схемы за основу инструментов своего MCP-сервера. Подключите их обработчики к MTProto-клиенту.

Для выполнения запросов вне сайта подключите свой инструмент к MTProto-клиенту или HTTP-адаптеру. Опубликованный JSON описывает вызовы и структуру данных.

### Поиск по каталогу

![Поиск users.getUsers, просмотр полей запроса и раскрытие примера ответа](docs/swagger-demo.gif)

### Выполнение реального запроса

В GIF показан вызов `help.getConfig`. После нажатия **«Выполнить запрос»** в панели появляются **Telegram response** и **200 OK**.

![Нажатие Run request и реальный ответ Telegram на help.getConfig](docs/swagger-live-demo.gif)

## Как пользоваться

- Открой метод в каталоге.
- Нажми **«Авторизация»** и введи API ID, API hash и авторизованную StringSession.
- Заполни JSON или отдельные поля и нажми **«Выполнить запрос»**. Ответ Telegram появится в панели запроса. Во вкладке **«Ответы»** доступны примеры по схеме и описания RPC-ошибок.

## Как работает проект

Python генерирует OpenAPI и локализованные страницы из закреплённой схемы TL. Teleproto выполняет запросы MTProto, big-integer сохраняет точность 64-битных чисел, а esbuild собирает браузерный клиент. [Зависимости](package.json)

## Как обновляется каталог

1. GitHub Actions ежедневно сравнивает релиз Teleproto с тегом npm `latest` с версией, закреплённой в [package.json](package.json).
2. Если вышел более новый стабильный релиз, автоматизация берёт схему TL из конкретного коммита релиза, проверяет слой и содержимое схемы и перечисляет добавленные, удалённые методы и изменённые сигнатуры.
3. Автоматизация обновляет зависимость, переводит новые строки, запускает тесты и предварительную сборку, затем открывает PR. После слияния GitHub Pages пересобирает полный каталог, OpenAPI для всех языков и sitemap. На главной видны дата и коммит публикации.

[Проверки обновлений](https://github.com/fedorabakumets/mtproto-swagger/actions/workflows/update-teleproto.yml) · [Последние публикации](https://github.com/fedorabakumets/mtproto-swagger/actions/workflows/pages.yml) · [Закреплённая схема TL](teleproto-layer.tl)

## Безопасность и автор

Справочник и примеры доступны без входа. На GitHub Pages браузер подключается напрямую к Telegram по WebSocket. Данные подключения остаются в хранилище текущей вкладки. [Код браузерного клиента](browser-telegram.js) · [Политика безопасности](SECURITY.md)

Создатель проекта — [Фёдор (@fedorabakumets)](https://github.com/fedorabakumets). Проект независимый.

## Источники

- [Схема Telegram TL](https://core.telegram.org/schema)
- [Методы клиентского API Telegram](https://core.telegram.org/methods)
- [Telethon Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
- [Teleproto](https://github.com/sanyok12345/teleproto)


## Статический справочник

После `npm ci` команда `npm run build:pages` собирает Swagger и по три карточки методов для каждого языка в `pages-dist/`. Для просмотра запусти `python -m http.server 8771 --bind 127.0.0.1 --directory pages-dist` и открой [список языков статического справочника](http://127.0.0.1:8771/methods/).

Команда `npm run build:pages:full` собирает все страницы методов и `sitemap.xml`. Эту же команду использует GitHub Actions.
