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
_RESPONSE_CONSTRUCTORS_BY_ID = {int(item["id"]) & 0xFFFFFFFF: item for item in _CONSTRUCTORS.values()}
_RESPONSE_CONSTRUCTORS_BY_NAME = {}
for _entry in _CONSTRUCTORS.values():
    _class_name = _entry["predicate"].rsplit(".", 1)[-1].casefold()
    _RESPONSE_CONSTRUCTORS_BY_NAME.setdefault(_class_name, []).append(_entry)
_FLAG = re.compile(r"flags\d*\.\d+\?(.+)")
_VECTOR = re.compile(r"[Vv]ector<(.+)>")
_MAX_SAFE_JSON_INTEGER = (1 << 53) - 1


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


def _response_constructor(value, name, kind):
    """Определяет схему ответа по ID или однозначному имени класса."""
    identifier = getattr(value, "CONSTRUCTOR_ID", None)
    if type(identifier) is int:
        entry = _RESPONSE_CONSTRUCTORS_BY_ID.get(identifier & 0xFFFFFFFF)
        if entry:
            return entry
    if not isinstance(name, str):
        return None
    if "." in name and name in _CONSTRUCTORS:
        return _CONSTRUCTORS[name]
    matches = _RESPONSE_CONSTRUCTORS_BY_NAME.get(name.casefold(), [])
    if kind:
        typed = [entry for entry in matches if entry["type"] == kind]
        if typed:
            matches = typed
    return matches[0] if len(matches) == 1 else None


def _serialize_response(value, kind=None, original=None):
    """Сохраняет TL long в десятичной записи, включая списки и поля конструкторов."""
    if type(value) is int and (kind == "long" or abs(value) > _MAX_SAFE_JSON_INTEGER):
        return str(value)
    if isinstance(value, (list, tuple)):
        vector = _VECTOR.fullmatch(kind) if isinstance(kind, str) else None
        item_type = vector[1] if vector else None
        original_items = original if isinstance(original, (list, tuple)) else value
        return [_serialize_response(item, item_type, original_items[index] if index < len(original_items) else None)
                for index, item in enumerate(value)]
    if original is None:
        original = value
    to_dict = getattr(value, "to_dict", None)
    if callable(to_dict):
        value = to_dict()
    if not isinstance(value, dict):
        return value

    entry = _response_constructor(original, value.get("_"), kind)
    field_types = {}
    if entry:
        for field in entry["params"]:
            flag = _FLAG.fullmatch(field["type"])
            field_types[field["name"]] = flag[1] if flag else field["type"]
    return {name: _serialize_response(item, field_types.get(name), getattr(original, name, item))
            for name, item in value.items()}


def call_method(payload):
    """Собирает подтверждённый вызов и отдаёт результат без записи ключей."""
    name = payload.get("method") if isinstance(payload, dict) and payload.get("confirmed") is True else None
    if not isinstance(name, str) or name not in _METHODS:
        raise ProfileAdapterError(400, "Выберите метод из каталога и подтвердите вызов.")
    try:
        from telethon import errors, functions
        from telethon.tl.tlobject import _json_default
    except ImportError:
        raise ProfileAdapterError(503, "Установите Telethon для локальных вызовов.") from None
    request = _build(_METHODS[name], payload.get("request"), functions, name, 0, "Request")
    try:
        bytes(request)
    except (TypeError, ValueError, OverflowError):
        raise ProfileAdapterError(400, "Telethon не смог закодировать аргументы запроса.") from None

    async def execute(client):
        """Вызывает метод и преобразует ответ TL в JSON."""
        try:
            result = await client(request)
        except errors.RPCError as error:
            if isinstance(error, (errors.FloodWaitError, errors.UnauthorizedError)):
                raise
            raise ProfileAdapterError(422, type(error).__name__) from None
        normalized = _serialize_response(result, _METHODS[name]["type"])
        return {"result_type": type(result).__name__, "result": json.loads(json.dumps(normalized, default=_json_default))}

    return check_session(payload, execute)
