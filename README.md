# MTProto Swagger

Отдельный локальный прототип для просмотра клиентского Telegram API. Swagger показывает методы из сохранённой TL-схемы, группирует их по пространствам имён и даёт ссылки на официальную документацию.

У операций каталога доступны поиск, параметры и описание ответа. Кнопка **Try it out** действует для **`POST /api/users/get-full-user`**, тестового HTTP-адаптера метода `users.getFullUser`.

## Запуск

Для запуска нужен Python 3. Swagger UI 5.36.0 хранится локально в папке `vendor`. Демонстрационный режим работает на стандартной библиотеке Python без внешней сети.

```powershell
cd "$env:USERPROFILE\Desktop\mtproto-swagger-test"
python server.py
```

Откройте [Swagger UI](http://127.0.0.1:8766/) или [OpenAPI JSON](http://127.0.0.1:8766/openapi.json). В Swagger найдите **users.getFullUser**, откройте тестовую операцию, нажмите **Try it out** и отправьте `{"user":"me"}`. Ответ с `"mode":"demo"` содержит демонстрационные данные. Подключать Telegram для него не требуется.

Для обновления локального снимка выполните `python fetch_schema.py` и перезапустите сервер.

На Railway справочник и OpenAPI доступны без входа. Для выполнения тестового запроса на Railway нужны логин `swagger` и пароль из переменной сервиса `SWAGGER_ACCESS_PASSWORD`.

## Вызов через Telethon

Живой режим использует заранее авторизованную **StringSession** вашего Telegram-аккаунта. Установите Telethon в отдельное окружение, задайте серверному процессу `MTPROTO_LIVE=1`, `TG_API_ID`, `TG_API_HASH` и `TG_SESSION_STRING`, затем запустите `python server.py`. Данные сессии вводятся только на сервере. В Swagger передаётся идентификатор пользователя, например `me` или `@username`.

Живой запрос к Telegram при проверке прототипа не выполнялся.

## Источники

- [Официальная TL-схема Telegram в JSON](https://core.telegram.org/schema/json)
- [Документация метода users.getFullUser](https://core.telegram.org/method/users.getFullUser)
- [Справка Telethon по Raw API](https://docs.telethon.dev/en/stable/concepts/full-api.html)
