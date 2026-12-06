"""@fileoverview Преобразование схемы Telegram TL в каталог Swagger."""

import hashlib
import json
import re
from collections import defaultdict
from typing import Any
from method_docs import load_constructor_docs, load_method_docs


# Слой официального снимка, сверенного со схемой Telegram.
_SCHEMA_LAYERS = {"f7bff95cacb991e70a2cc945c3aa4438123dfe26c30f9c4d8de83c9b9be1df11": 225}

_METHOD = re.compile(r"[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*\Z")
_FLAG = re.compile(r"flags\d*\.\d+\?(.+)\Z")
_VECTOR = re.compile(r"(?:[Vv]ector)<(.+)>\Z")
_TAG_NAMES = {
    "account": "Аккаунт", "auth": "Авторизация", "bots": "Боты",
    "channels": "Каналы и супергруппы", "chatlists": "Папки чатов",
    "contacts": "Контакты", "folders": "Папки", "fragment": "Fragment",
    "help": "Конфигурация и справка", "langpack": "Переводы",
    "messages": "Сообщения", "payments": "Платежи", "phone": "Звонки",
    "photos": "Фотографии", "premium": "Telegram Premium",
    "smsjobs": "SMS", "stats": "Статистика", "stickers": "Стикеры",
    "stories": "Истории", "updates": "Обновления", "upload": "Файлы",
    "users": "Пользователи",
}
_METHOD_CAPTIONS = {
    "account.getPrivacy": "Прочитать настройки приватности",
    "channels.getFullChannel": "Получить подробные сведения о канале",
    "contacts.resolveUsername": "Найти чат или пользователя по имени",
    "messages.editMessage": "Изменить сообщение",
    "messages.forwardMessages": "Переслать сообщения",
    "messages.getDialogs": "Получить список диалогов",
    "messages.getHistory": "Прочитать историю чата",
    "messages.search": "Найти сообщения в чате",
    "messages.sendMessage": "Отправить сообщение",
    "users.getFullUser": "Получить подробный профиль пользователя",
}
_CATALOG_DESCRIPTION = "Метод клиентского API Telegram. Карточка описывает аргументы и ответ TL."


def _type_schema(tl_type: str, constructors: dict[str, list[dict[str, Any]]], expand: bool = True) -> dict[str, Any]:
    """Возвращает понятное Swagger представление одного типа TL."""
    vector = _VECTOR.fullmatch(tl_type)
    if vector:
        return {"type": "array", "items": _type_schema(vector.group(1), constructors, expand), "x-tl-type": tl_type}
    primitive: dict[str, dict[str, Any]] = {
        "int": {"type": "integer", "format": "int32"},
        "long": {"type": "string", "pattern": r"^-?\d+$", "description": "64-битное целое в десятичной записи."},
        "double": {"type": "number", "format": "double"},
        "string": {"type": "string"},
        "bytes": {"type": "string", "format": "byte"},
        "Bool": {"type": "boolean"},
        "true": {"type": "boolean", "enum": [True]},
        "int128": {"type": "string", "format": "byte"},
        "int256": {"type": "string", "format": "byte"},
    }
    if tl_type in primitive:
        return {**primitive[tl_type], "x-tl-type": tl_type}
    available = constructors.get(tl_type, [])
    schema: dict[str, Any] = {"type": "object", "x-tl-type": tl_type, "additionalProperties": True}
    if available and expand:
        schema.pop("additionalProperties")
        schema["oneOf"] = [
            {"$ref": f"#/components/schemas/{item['predicate']}"} for item in available
        ]
    elif available:
        schema["properties"] = {"_": {"type": "string", "enum": [item["predicate"] for item in available]}}
    schema["description"] = f"Тип TL: {tl_type}."
    return schema


def _constructor_schema(item: dict[str, Any], constructors: dict[str, list[dict[str, Any]]],
                        docs: dict[str, Any]) -> dict[str, Any]:
    """Раскрывает поля конструктора на один уровень, включая условные поля."""
    name = item["predicate"]
    fields = {"_": {"type": "string", "enum": [name]}}
    required = ["_"]
    for field in item.get("params", []):
        field_name, field_type = field["name"], field["type"]
        if field_type == "#":
            continue
        flag = _FLAG.fullmatch(field_type)
        fields[field_name] = _type_schema(flag.group(1) if flag else field_type, constructors, expand=False)
        description = docs.get("parameters", {}).get(field_name)
        if description:
            fields[field_name]["description"] = description
            fields[field_name]["x-telegram-field-docs"] = True
        if flag:
            fields[field_name]["x-tl-flag"] = field_type
        else:
            required.append(field_name)
    return {
        "title": name,
        **({"description": docs["description"]} if docs.get("description") else {}),
        **({"externalDocs": {"url": docs["url"]}} if docs.get("url") else {}),
        "type": "object",
        "properties": fields,
        "required": required,
        "additionalProperties": False,
    }


def _request_body(fields: dict[str, Any], required: list[str]) -> dict[str, Any]:
    """Формирует схему JSON тела с явным списком обязательных свойств."""
    schema: dict[str, Any] = {"type": "object", "properties": fields, "additionalProperties": False}
    if required:
        schema["required"] = required
    return {"required": bool(required), "content": {"application/json": {"schema": schema}}}


def _argument_description(fields: dict[str, Any], required: list[str]) -> str:
    """Показывает параметры TL рядом с JSON-схемой тела."""
    entries = []
    for name, schema in fields.items():
        presence = "обязательный" if name in required else "необязательный"
        entries.append(f"- `{name}` · `{schema['x-tl-type']}` · {presence}. {schema['description']}")
    return "\n".join(entries)


def _catalog_operation(method: dict[str, Any], tag: str, constructors: dict[str, list[dict[str, Any]]],
                       docs: dict[str, Any]) -> dict[str, Any]:
    """Описывает одну операцию TL и скрывает вычисляемые маски флагов."""
    name = method["method"]
    response_type = method.get("type") or "Object"
    operation = {
        "operationId": name,
        "tags": [tag],
        "summary": docs.get("summary") or _METHOD_CAPTIONS.get(name, name),
        "description": docs.get("description") or _CATALOG_DESCRIPTION,
        "x-tl-method": name,
        "x-tl-id": method.get("id"),
        "x-tl-result": response_type,
        "x-catalog-only": True,
        "x-telegram-audience": docs.get("audience"),
        "x-telegram-related": docs.get("related", []),
        "responses": {
            "200": {
                "description": f"Результат MTProto · `{response_type}`." + ("\n\n" + docs["result"] if docs.get("result") else ""),
                "content": {"application/json": {"schema": _type_schema(response_type, constructors)}},
            },
        },
    }
    if docs.get("has_official_page"):
        operation["externalDocs"] = {
            "description": "Официальная документация Telegram",
            "url": f"https://core.telegram.org/method/{name}",
        }
    fields = {}
    required = []
    for parameter in method.get("params", []):
        field_name, field_type = parameter.get("name"), parameter.get("type")
        if not isinstance(field_name, str) or not isinstance(field_type, str) or field_type == "#":
            continue
        flag = _FLAG.fullmatch(field_type)
        if flag:
            fields[field_name] = {**_type_schema(flag.group(1), constructors), "x-tl-flag": field_type}
        else:
            fields[field_name] = _type_schema(field_type, constructors)
            required.append(field_name)
        field_docs = docs.get("parameters", {}).get(field_name)
        if field_docs:
            fields[field_name]["description"] = field_docs
    for field in fields.values():
        field.setdefault("description", f"Значение типа TL `{field['x-tl-type']}`.")
    if fields:
        operation["requestBody"] = _request_body(fields, required)
        operation["requestBody"]["description"] = _argument_description(fields, required)
    errors = docs.get("rpc_errors", [])
    if errors:
        operation["x-telegram-rpc-errors"] = [name for _, name, _ in errors]
        entries = [f"- {code + ' · ' if code else ''}`{name}` — {description}" for code, name, description in errors]
        operation["responses"]["default"] = {
            "description": "### Ошибки MTProto (RPC)\n\n" + "\n".join(entries),
        }
    return operation


def _interactive_get_full_user(operation: dict[str, Any]) -> dict[str, Any]:
    """Описывает единственный маршрут, который действительно выполняет метод."""
    user_schema = {"type": "object", "properties": {
        "id": {"type": "string", "description": "Числовой ID в десятичной записи."},
        "first_name": {"type": "string", "nullable": True},
        "last_name": {"type": "string", "nullable": True},
        "username": {"type": "string", "nullable": True},
        "about": {"type": "string", "nullable": True},
        "bot": {"type": "boolean"},
        "verified": {"type": "boolean"},
    }}
    success = {"type": "object", "required": ["mode", "user"], "properties": {
        "mode": {"type": "string", "enum": ["demo", "live"]},
        "user": user_schema,
    }}
    error = {"type": "object", "required": ["error"], "properties": {"error": {"type": "string"}}}
    statuses = {
        "400": "Некорректный пользователь или неверное тело запроса.",
        "403": "Вызов разрешён в локальном интерфейсе.",
        "404": "Пользователь не найден или недоступен аккаунту.",
        "429": "Telegram временно ограничил частоту вызовов.",
        "502": "Не удалось получить профиль от Telegram.",
        "503": "Для живого вызова требуется авторизованная сессия Telethon.",
        "504": "Telegram не ответил вовремя.",
    }
    rpc_reference = operation["responses"].get("default", {}).get("description")
    if rpc_reference:
        statuses["502"] += "\n\n" + rpc_reference
    return {
        **operation,
        "description": (
            "По умолчанию тестовый маршрут возвращает демонстрационный профиль. "
            "В живом режиме сервер читает профиль через Telethon. "
            "Введите @username, числовой ID, который знает сессия, или me для своего аккаунта."
        ),
        "x-catalog-only": False,
        "x-tl-request-schema": operation["requestBody"]["content"]["application/json"]["schema"],
        "requestBody": _request_body({"user": {
            "type": "string", "maxLength": 40, "minLength": 1, "example": "me",
            "description": "Имя пользователя, известный сессии числовой ID или me.",
            "x-tl-type": "InputUser",
        }}, ["user"]),
        "responses": {
            "200": {"description": "Поля профиля, возвращаемые тестовым сервером.",
                    "content": {"application/json": {"schema": success}}},
            **{code: {"description": description, "content": {"application/json": {"schema": error}}}
               for code, description in statuses.items()},
        },
    }


def build_spec(tl: dict[str, Any], *, include_demo: bool = True) -> dict[str, Any]:
    """Строит самодостаточную спецификацию из JSON с методами и конструкторами Telegram."""
    constructors = defaultdict(list)
    for item in tl.get("constructors", []):
        name, result = item.get("predicate"), item.get("type")
        if isinstance(name, str) and isinstance(result, str):
            constructors[result].append(item)
    paths = {}
    tags = {}
    docs = load_method_docs()
    constructor_docs = load_constructor_docs()
    for method in tl.get("methods", []):
        name = method.get("method")
        if not isinstance(name, str) or not _METHOD.fullmatch(name):
            continue
        namespace, dot, _ = name.partition(".")
        tag = _TAG_NAMES.get(namespace, namespace) if dot else "Служебные методы"
        tags[tag] = {"name": tag, "description": f"Пространство имён TL: {namespace}." if dot else "Глобальные операции TL."}
        operation = _catalog_operation(method, tag, constructors, docs.get(name, {}))
        if include_demo and name == "users.getFullUser":
            paths["/api/users/get-full-user"] = {"post": _interactive_get_full_user(operation)}
        else:
            paths[f"/catalog/{name}"] = {"post": operation}
    digest = hashlib.sha256(json.dumps(tl, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    layer = _SCHEMA_LAYERS.get(digest)
    return {
        "openapi": "3.0.3",
        **({"x-telegram-layer": layer} if layer is not None else {}),
        "info": {
            "title": "Telegram MTProto · тестовый каталог",
            "version": "0.1.0",
            "description": (
                "Каталог методов клиентского API Telegram. Живой вызов доступен только для users.getFullUser."
                if include_demo else "Каталог методов клиентского API Telegram."
            ),
        },
        "servers": [{"url": "/"}],
        "tags": list(tags.values()),
        "paths": paths,
        "components": {"schemas": {
            item["predicate"]: _constructor_schema(item, constructors, constructor_docs.get(item["predicate"], {}))
            for items in constructors.values() for item in items
        }},
    }
