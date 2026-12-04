"""@fileoverview Генерация статического справочника методов из локализованной OpenAPI."""
from html import escape
import json
import re
from urllib.parse import quote
from xml.etree import ElementTree as xml

from catalog_locale import missing_telegram_docs

BASE_URL = "https://fedorabakumets.github.io/mtproto-swagger/"
PREVIEW_METHODS = {"users.getFullUser", "messages.sendMessage", "messages.forwardMessages"}
RTL_LANGUAGES = {"ar", "arz", "ur"}


def reset_method_pages(target):
    """Удаляет только страницы, созданные предыдущей сборкой справочника."""
    for path in (target / "methods").glob("*/*/index.html"):
        if path.resolve().is_relative_to(target.resolve()):
            path.unlink()
            path.parent.rmdir()
    (target / "sitemap.xml").unlink(missing_ok=True)


def method_pages(target, spec, language, languages, ui, full):
    """Записывает выбранные страницы и возвращает адреса для sitemap."""
    index = []
    sitemap = []
    for route in spec["paths"].values():
        operation = route["post"]
        name = operation["operationId"]
        if not full and name not in PREVIEW_METHODS:
            continue
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.]*", name):
            raise ValueError(f"Недопустимое имя метода: {name}")
        page = target / "methods" / language / name / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(render_method(operation, language, languages, ui), encoding="utf-8")
        index.append(f'<li><a href="{name}/">{name}</a></li>')
        sitemap.append(method_url(language, name))
    directory = target / "methods" / language
    directory.joinpath("index.html").write_text(
        layout(language, "Telegram MTProto", f"<h1>Telegram MTProto</h1><ul>{''.join(index)}</ul>", "../../"),
        encoding="utf-8",
    )
    return sitemap


def write_languages(target, languages):
    """Создаёт общую страницу выбора языка для статического справочника."""
    links = "".join(f'<li><a lang="{lang}" href="{lang}/">{escape(label)}</a></li>'
                    for lang, label in languages.items())
    content = f'<h1>Telegram MTProto</h1><ul>{links}</ul><p><a href="../">Swagger UI</a></p>'
    (target / "methods" / "index.html").write_text(
        layout("en", "Telegram MTProto · API reference", content, "../"), encoding="utf-8",
    )


def method_url(language, name):
    """Возвращает канонический адрес языковой версии метода."""
    return f"{BASE_URL}methods/{language}/{name}/"


def layout(language, title, content, root, metadata=""):
    """Добавляет базовую разметку, язык и ссылку на общие стили."""
    direction = "rtl" if language in RTL_LANGUAGES else "ltr"
    return f"""<!doctype html>
<html lang="{escape(language)}" dir="{direction}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<link rel="stylesheet" href="{root}styles.css">
{metadata}
</head>
<body><main class="shell method-doc">{content}</main></body>
</html>
"""


def method_metadata(operation, language, language_name, ui):
    """Составляет метатеги из описания метода или его параметров и типа результата."""
    name = operation["operationId"]
    title = f"{name} · Telegram MTProto · {language_name}"
    summary = operation["summary"]
    description = operation["description"].split("\n\n", 1)[0]
    fallback = (
        "Метод клиентского API Telegram. Карточка описывает аргументы и ответ TL."
        if language == "ru" else ui.get(
            "Telegram Client API method. This card shows its TL arguments and response.",
            "Telegram Client API method. This card shows its TL arguments and response.",
        )
    )
    detail = description if description and description != fallback else ""
    if not detail and summary != name:
        detail = summary
    if not detail:
        response = "Ответ" if language == "ru" else ui.get("Response", ui.get("Responses", "Response"))
        detail = f"{response} {operation['x-tl-result']}."
        request = operation.get("requestBody", {}).get("content", {}).get("application/json", {})
        fields = request.get("schema", {}).get("properties", {})
        if fields:
            parameters = "Параметры" if language == "ru" else ui.get("Parameters", "Parameters")
            names = ", ".join(f"{field}: {schema.get('x-tl-type', schema['type'])}"
                              for field, schema in list(fields.items())[:3])
            detail += f" {parameters} {names}."
    detail = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", detail).replace(chr(96), "").replace("**", "")
    detail = " ".join(detail.split())
    description = f"{name} · {language_name} — {detail}"
    if len(description) > 250:
        description = description[:249].rstrip() + "…"
    return title, description


def render_method(operation, language, languages, ui):
    """Формирует карточку метода и ссылки на интерактивный Swagger и переводы."""
    name = operation["operationId"]
    canonical = method_url(language, name)
    title, meta_description = method_metadata(operation, language, languages[language], ui)
    description = operation["description"].split("\n\n", 1)[0]
    summary = operation["summary"]
    tag = quote(operation["tags"][0], safe="")
    run_link = f"../../../?lang={language}#/{tag}/{name}"
    embed_link = f"../../../?lang={language}&embed={name}#/{tag}/{name}"
    alternate = "\n".join(
        f'<link rel="alternate" hreflang="{lang}" href="{method_url(lang, name)}">' for lang in languages
    )
    metadata = f"""<link rel="canonical" href="{canonical}">
{alternate}
<meta name="description" content="{escape(meta_description)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(meta_description)}">
<meta property="og:url" content="{canonical}">"""
    label = "Открыть в Swagger" if language == "ru" else ui.get("Open Swagger", "Open Swagger")
    translations = " · ".join(
        f'<a lang="{lang}" href="../../{lang}/{name}/">{escape(text)}</a>' for lang, text in languages.items()
    )
    detail = render_details(operation, language, ui)
    docs = operation.get("externalDocs", {})
    docs_label = "Документация Telegram" if language == "ru" else ui.get("Telegram documentation ↗", "Telegram documentation ↗")
    docs_link = (
        f'<p><a href="{escape(docs["url"])}">{escape(docs_label)}</a></p>'
        if docs.get("url") else f'<p>{escape(missing_telegram_docs(language, ui))}</p>'
    )
    content = f"""<p><a href="../">Telegram MTProto</a></p>
<h1><code>{name}</code></h1>
{f'<p>{escape(summary)}</p>' if summary != name and summary != description else ''}
<p>{escape(description)}</p>
{detail}
{docs_link}
<iframe class="method-swagger" src="{escape(embed_link)}" title="Swagger · {escape(name)}"></iframe>
<p><a href="{escape(run_link)}">{escape(label)} ↗</a></p>
<footer><p>{translations}</p></footer>"""
    return layout(language, title, content, "../../../", metadata)


def render_details(operation, language, ui):
    """Выводит параметры, тип результата, примеры и известные RPC-ошибки."""
    request = operation.get("requestBody", {}).get("content", {}).get("application/json", {})
    schema = request.get("schema", {})
    required = set(schema.get("required", []))
    rows = []
    for name, field in schema.get("properties", {}).items():
        kind = field.get("x-tl-type", field["type"])
        key = "Yes" if name in required else "No"
        present = ("Да" if key == "Yes" else "Нет") if language == "ru" else ui.get(key, key)
        rows.append(f"<tr><td><code>{escape(name)}</code></td><td><code>{escape(kind)}</code></td>"
                    f"<td>{escape(present)}</td><td>{escape(field.get('description', ''))}</td></tr>")
    labels = ("Имя", "Тип", "Обязательное", "Описание") if language == "ru" else tuple(
        ui.get(key, key) for key in ("Name", "Type", "Required", "Description")
    )
    headers = "".join(f'<th scope="col">{escape(label)}</th>' for label in labels)
    table = f"<table><thead><tr>{headers}</tr></thead><tbody>{''.join(rows)}</tbody></table>" if rows else ""
    result = escape(operation["x-tl-result"])
    example = request.get("example")
    code = f"<pre>{escape(json.dumps(example, ensure_ascii=False, indent=2))}</pre>" if example is not None else ""
    errors = operation["responses"].get("default", {}).get("description", "")
    items = "".join(f"<li>{escape(line[2:].replace(chr(96), ''))}</li>" for line in errors.splitlines() if line.startswith("- "))
    rpc = f"<h2>MTProto RPC</h2><ul>{items}</ul>" if items else ""
    response = "Ответ" if language == "ru" else ui.get("Response", ui.get("Responses", "Response"))
    return f"{table}{code}<h2>{escape(response)}</h2><p><code>{result}</code></p>{rpc}"


def write_sitemap(target, urls):
    """Записывает публичные канонические URL в XML."""
    root = xml.Element("urlset", xmlns="http://www.sitemaps.org/schemas/sitemap/0.9")
    for address in [BASE_URL, *sorted(urls)]:
        xml.SubElement(xml.SubElement(root, "url"), "loc").text = address
    xml.ElementTree(root).write(target / "sitemap.xml", encoding="utf-8", xml_declaration=True)
