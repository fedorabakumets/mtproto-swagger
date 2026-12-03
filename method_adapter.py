"""@fileoverview Преобразование аргументов TL и разовые локальные вызовы Telethon."""
import base64
import inspect
import json
from pathlib import Path
import re

from profile_adapter import ProfileAdapterError
from session_check import check_session

_SCHEMA = json.loads(Path(__file__).with_name("tl-schema.json").read_text(encoding="utf-8"))
_METHODS = {item["method"]: item for item in _SCHEMA["methods"]}
_CONSTRUCTORS = {item["predicate"]: item for item in _SCHEMA["constructors"]}
_FLAG = re.compile(r"flags\d*\.\d+\?(.+)")
_VECTOR = re.compile(r"[Vv]ector<(.+)>")


def _class(module, name, suffix=""):
    """Находит класс из известного пространства имён Telethon."""
    parts = name.split(".")
    for namespace in parts[:-1]:
        module = getattr(module, namespace, None)
    label = parts[-1]
    result = getattr(module, label[0].upper() + label[1:] + suffix, None)
    if result is None:
        raise ProfileAdapterError(422, f"{name} отсутствует в установленной версии Telethon.")
    return result


def _build(entry, value, module, name, depth, suffix=""):
    """Проверяет поля схемы и создаёт объект Telethon."""
    if not isinstance(value, dict) or depth > 24:
        raise ProfileAdapterError(400, f"Ожидается объект {name}.")
    fields = {field["name"]: field["type"] for field in entry["params"] if field["type"] != "#"}
    for extra in value.keys() - fields.keys():
        raise ProfileAdapterError(400, f"Лишнее поле {extra} в {name}.")
    kwargs = {}
    for key, kind in fields.items():
        flag = _FLAG.fullmatch(kind)
        if key in value:
            kwargs[key] = _convert(flag[1] if flag else kind, value[key], depth + 1)
        elif not flag:
            raise ProfileAdapterError(400, f"Укажите {key} в {name}.")
    cls = _class(module, name, suffix)
    try:
        inspect.signature(cls).bind(**kwargs)
        return cls(**kwargs)
    except TypeError:
        raise ProfileAdapterError(422, f"Поля {name} отличаются в установленной версии Telethon.") from None


def _convert(kind, value, depth):
    """Преобразует примитивы, массивы и вложенные конструкторы TL."""
    from telethon import functions, types

    if depth > 24:
        raise ProfileAdapterError(400, "Слишком глубокая вложенность JSON.")
    vector = _VECTOR.fullmatch(kind)
    if vector and isinstance(value, list):
        return [_convert(vector[1], item, depth + 1) for item in value]
    if kind == "string" and isinstance(value, str):
        return value
    if kind in {"Bool", "true"} and type(value) is bool and (kind == "Bool" or value):
        return value
    if kind in {"int", "long"}:
        bits = 32 if kind == "int" else 64
        if kind == "long" and isinstance(value, str) and re.fullmatch(r"-?\d{1,19}", value):
            value = int(value)
        if type(value) is int and -(2**(bits - 1)) <= value < 2**(bits - 1):
            return value
    if kind == "double" and type(value) in (int, float):
        return value
    if kind in {"bytes", "int128", "int256"} and isinstance(value, str):
        try:
            raw = base64.b64decode(value, validate=True)
            if kind == "bytes":
                return raw
            if len(raw) == int(kind[3:]) // 8:
                return int.from_bytes(raw, "little", signed=True)
        except ValueError:
            pass
    if isinstance(value, dict) and isinstance(value.get("_"), str):
        name = value["_"]
        args = {key: item for key, item in value.items() if key != "_"}
        if kind.startswith("!") and name in _METHODS:
            return _build(_METHODS[name], args, functions, name, depth, "Request")
        entry = _CONSTRUCTORS.get(name)
        if entry and (entry["type"] == kind or kind == "Object"):
            return _build(entry, args, types, name, depth)
    raise ProfileAdapterError(400, f"Ожидается значение типа {kind}.")


def call_method(payload):
    """Собирает подтверждённый вызов и отдаёт результат без записи ключей."""
    name = payload.get("method") if isinstance(payload, dict) and payload.get("confirmed") is True else None
    if not isinstance(name, str) or name not in _METHODS:
        raise ProfileAdapterError(400, "Выберите метод из каталога и подтвердите вызов.")
    try:
        from telethon import errors, functions
        from telethon.tl.tlobject import TLObject, _json_default
    except ImportError:
        raise ProfileAdapterError(503, "Установите Telethon для локальных вызовов.") from None
    request = _build(_METHODS[name], payload.get("request"), functions, name, 0, "Request")
    try:
        bytes(request)
    except (TypeError, ValueError, OverflowError):
        raise ProfileAdapterError(400, "Telethon не смог закодировать аргументы запроса.") from None

    def encode_result(value):
        """Раскрывает объекты TL, включая элементы внутри списков ответа."""
        return value.to_dict() if isinstance(value, TLObject) else _json_default(value)

    async def execute(client):
        """Вызывает метод и преобразует ответ TL в JSON."""
        try:
            result = await client(request)
        except errors.RPCError as error:
            if isinstance(error, (errors.FloodWaitError, errors.UnauthorizedError)):
                raise
            raise ProfileAdapterError(422, type(error).__name__) from None
        return {"result_type": type(result).__name__, "result": json.loads(json.dumps(result, default=encode_result))}

    return check_session(payload, execute)
