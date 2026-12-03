"""@fileoverview Выбор языка OpenAPI без изменения идентификаторов методов."""
import json
from urllib.parse import urlsplit


def localized_spec(spec, root, language, origin=None):
    """Переводит видимый текст и сохраняет ссылки между операциями и категориями."""
    path = root / f"translations-{language}.json"
    translations = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    labels = {tag["name"]: translations.get(tag["name"], tag["name"]) for tag in spec["tags"]}

    def visit(value):
        """Обходит спецификацию, переводя только поля для отображения."""
        if isinstance(value, list):
            return [visit(child) for child in value]
        if not isinstance(value, dict):
            return value
        result = {}
        for key, child in value.items():
            if key in {"summary", "description", "title", "name"} and isinstance(child, str):
                result[key] = "\n".join(translations.get(line, line) for line in child.split("\n"))
            elif key == "tags" and isinstance(child, list) and all(isinstance(item, str) for item in child):
                result[key] = [labels.get(item, item) for item in child]
            else:
                result[key] = visit(child)
        return result

    localized = visit(spec)
    for route in localized["paths"].values():
        body = route["post"].get("requestBody")
        if body:
            body["description"] = _body_field_table(body, language)
    if origin:
        localized["servers"] = [_swagger_server(origin, language)]
    localized["x-tag-labels"] = labels
    return localized


def _body_field_table(body, language):
    """Формирует таблицу Swagger из схемы полей JSON."""
    schema = body["content"]["application/json"]["schema"]
    required = set(schema.get("required", []))
    english = language == "en"
    headers = ("Name", "Type", "Required", "Description") if english else (
        "Имя", "Тип", "Обязательное", "Описание",
    )
    lines = ["| " + " | ".join(headers) + " |", "| --- | --- | --- | --- |"]
    for name, field in schema["properties"].items():
        kind = field.get("x-tl-type", field["type"])
        presence = ("Yes" if english else "Да") if name in required else ("No" if english else "Нет")
        description = " ".join(field.get("description", "").splitlines()).replace("|", r"\|")
        lines.append(f"| `{name}` | `{kind}` | {presence} | {description} |")
    return "\n".join(lines)


def _swagger_server(origin, language):
    """Показывает фактический HTTP-адрес адаптера через переменные сервера."""
    url = urlsplit(origin)
    english = language == "en"
    return {
        "url": "{scheme}://{host}",
        "description": "MTProto HTTP adapter" if english else "HTTP-адаптер MTProto",
        "variables": {
            "scheme": {
                "default": url.scheme, "enum": [url.scheme],
                "description": "Connection protocol" if english else "Протокол подключения",
            },
            "host": {
                "default": url.netloc, "enum": [url.netloc],
                "description": "Adapter address" if english else "Адрес адаптера",
            },
        },
    }
