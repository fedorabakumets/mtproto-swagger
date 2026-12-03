"""@fileoverview Выбор языка OpenAPI без изменения идентификаторов методов."""
import json


def localized_spec(spec, root, language):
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
        operation = route["post"]
        _append_telegram_docs(operation, language)
        body = operation.get("requestBody")
        if body:
            body["description"] = _body_field_table(body, language)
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


def _append_telegram_docs(operation, language):
    """Добавляет аудиторию и ссылки из структурированных данных Telegram."""
    english = language == "en"
    audience = {
        "user": ("Telegram users only.", "Только пользователи Telegram."),
        "bot": ("Telegram bots only.", "Только боты Telegram."),
        "both": ("Telegram users and bots.", "Пользователи и боты Telegram."),
    }.get(operation.get("x-telegram-audience"))
    if audience:
        title = "Who can call this method" if english else "Кто может вызвать метод"
        operation["description"] += f"\n\n**{title}** · {audience[0 if english else 1]}"
    links = operation.get("x-telegram-related", [])
    if links:
        heading = "Related documentation" if english else "Связанная документация"
        operation["description"] += f"\n\n**{heading}**\n\n" + "\n".join(
            f"- [{title}]({url})" for title, url in links
        )
