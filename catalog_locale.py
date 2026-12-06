"""@fileoverview Выбор языка OpenAPI без изменения идентификаторов методов."""
import json


def localized_spec(spec, root, language):
    """Переводит видимый текст и сохраняет ссылки между операциями и категориями."""
    english = language != "ru"
    path = root / ("translations-en.json" if english else "translations-ru.json")
    translations = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
    ui_path = root / "locales" / f"{language}-ui.json"
    ui = json.loads(ui_path.read_text(encoding="utf-8")) if ui_path.is_file() else {}
    glossary = root / "locales" / f"{language}.json"
    if glossary.is_file():
        translations.update(json.loads(glossary.read_text(encoding="utf-8")))
    constructor_glossary = root / "locales" / f"{language}-constructors.json"
    if constructor_glossary.is_file():
        translations.update(json.loads(constructor_glossary.read_text(encoding="utf-8")))
    # Имена пространств TL остаются неизменными. Переводятся только подписи разделов.
    category_path = root / "locales" / "catalog-categories.json"
    if category_path.is_file():
        categories = json.loads(category_path.read_text(encoding="utf-8"))
        keys = ("aicompose", "communities", "ephemeral", "wallet", "feed")
        translations.update(zip(keys, categories.get(language, categories["en"]), strict=True))
        translations.update({"toncenter": "TON Center", "Telegram Premium": "Telegram Premium", "Fragment": "Fragment"})
    labels = {tag["name"]: translations.get(tag["name"], tag["name"]) for tag in spec["tags"]}

    def translate_line(line):
        """Переводит стандартные описания, сохраняя имена пространств и типы TL."""
        if english:
            for prefix, suffix, template in (
                ("Пространство имён TL: ", ".", "TL namespace: {value}."),
                ("Значение типа TL `", "`.", "Value of TL type `{value}`."),
            ):
                if line.startswith(prefix) and line.endswith(suffix):
                    identifier = line[len(prefix):-len(suffix)]
                    return ui.get(template, template).replace("{value}", identifier)
            if line == "Метод клиентского API Telegram. Карточка описывает аргументы и ответ TL.":
                template = "Telegram Client API method. This card shows its TL arguments and response."
                return ui.get(template, template)
        return translations.get(line, line)

    def visit(value):
        """Обходит спецификацию, переводя только поля для отображения."""
        if isinstance(value, list):
            return [visit(child) for child in value]
        if not isinstance(value, dict):
            return value
        result = {}
        for key, child in value.items():
            if key in {"summary", "description", "title", "name"} and isinstance(child, str):
                result[key] = "\n".join(translate_line(line) for line in child.split("\n"))
            elif key == "tags" and isinstance(child, list) and all(isinstance(item, str) for item in child):
                result[key] = [labels.get(item, item) for item in child]
            else:
                result[key] = visit(child)
        return result

    localized = visit(spec)
    for route in localized["paths"].values():
        operation = route["post"]
        _append_telegram_docs(operation, english, ui)
        body = operation.get("requestBody")
        if body:
            body["description"] = _body_field_table(body, english, ui)
    localized["x-tag-labels"] = labels
    return localized


def _body_field_table(body, english, ui):
    """Формирует таблицу Swagger из схемы полей JSON."""
    schema = body["content"]["application/json"]["schema"]
    required = set(schema.get("required", []))
    headers = ("Name", "Type", "Required", "Description") if english else (
        "Имя", "Тип", "Обязательное", "Описание",
    )
    lines = ["| " + " | ".join(ui.get(label, label) for label in headers) + " |", "| --- | --- | --- | --- |"]
    for name, field in schema["properties"].items():
        kind = field.get("x-tl-type", field["type"])
        presence = ("Yes" if english else "Да") if name in required else ("No" if english else "Нет")
        presence = ui.get(presence, presence)
        description = " ".join(field.get("description", "").splitlines()).replace("|", r"\|")
        lines.append(f"| `{name}` | `{kind}` | {presence} | {description} |")
    return "\n".join(lines)


def missing_telegram_docs(language, ui):
    """Возвращает локализованную пометку об отсутствии подтверждённой страницы."""
    key = "No official Telegram documentation page was found for this method."
    return "Для этого метода не найдена отдельная страница в документации Telegram." if language == "ru" else ui.get(key, key)


def _append_telegram_docs(operation, english, ui):
    """Добавляет аудиторию и ссылки из структурированных данных Telegram."""
    if not operation.get("externalDocs"):
        note = missing_telegram_docs("en" if english else "ru", ui)
        operation["x-telegram-docs-note"] = note
        operation["description"] += "\n\n" + note
    audience = {
        "user": ("Telegram users only.", "Только пользователи Telegram."),
        "bot": ("Telegram bots only.", "Только боты Telegram."),
        "both": ("Telegram users and bots.", "Пользователи и боты Telegram."),
    }.get(operation.get("x-telegram-audience"))
    if audience:
        title = "Who can call this method" if english else "Кто может вызвать метод"
        description = audience[0 if english else 1]
        operation["description"] += f"\n\n**{ui.get(title, title)}** · {ui.get(description, description)}"
    links = operation.get("x-telegram-related", [])
    if links:
        heading = "Related documentation" if english else "Связанная документация"
        operation["description"] += f"\n\n**{ui.get(heading, heading)}**\n\n" + "\n".join(
            f"- [{ui.get(title, title)}]({url})" for title, url in links
        )
