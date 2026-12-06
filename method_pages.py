"""@fileoverview Генерация статического справочника методов из локализованной OpenAPI."""
from html import escape
import json
import re
from urllib.parse import urlencode
from xml.etree import ElementTree as xml

from catalog_locale import missing_telegram_docs
from site_shell import render_site_shell

BASE_URL = "https://fedorabakumets.github.io/mtproto-swagger/"
PREVIEW_METHODS = {"users.getFullUser", "messages.sendMessage", "messages.forwardMessages"}


def method_bootstrap(operation, schemas):
    """Встраивает одну операцию и используемые ею определения TL."""
    selected = {}
    pending = [operation]
    while pending:
        value = pending.pop()
        if isinstance(value, dict):
            reference = value.get("$ref", "").removeprefix("#/components/schemas/")
            constructor = value.get("properties", {}).get("_", {}).get("enum", [])
            for name in (reference, *constructor[:1]):
                if name in schemas and name not in selected:
                    selected[name] = schemas[name]
                    pending.append(schemas[name])
            pending.extend(value.values())
        elif isinstance(value, list):
            pending.extend(value)
    document = json.dumps({"operation": operation, "schemas": selected},
                          ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return f'<script id="method-bootstrap" type="application/json">{document}</script>'


def reset_method_pages(target):
    """Удаляет только страницы, созданные предыдущей сборкой справочника."""
    for path in (target / "methods").glob("*/*/index.html"):
        if path.resolve().is_relative_to(target.resolve()):
            path.unlink()
            path.parent.rmdir()
    (target / "sitemap.xml").unlink(missing_ok=True)


def method_pages(target, spec, language, languages, ui, full, *, template, layer=None, catalog=""):
    """Записывает страницы методов и каталог языка со ссылками на все операции."""
    directory = target / "methods" / language
    directory.mkdir(parents=True, exist_ok=True)
    groups = {tag["name"]: [] for tag in spec["tags"]}
    preview = () if full else PREVIEW_METHODS
    schemas = spec.get("components", {}).get("schemas", {})
    # Заголовки уже присутствуют в первом кадре, ссылки догружаются внутрь тех же групп.
    catalog_shell = re.sub(r'<a\b[^>]*>.*?</a>', "", catalog, flags=re.S)
    sitemap = []
    for route in spec["paths"].values():
        operation = route["post"]
        name = operation["operationId"]
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.]*", name):
            raise ValueError(f"Недопустимое имя метода: {name}")
        static = full or name in PREVIEW_METHODS
        href = f"{name}/" if static else "../../?" + urlencode({"method": name, "lang": language})
        groups[operation["tags"][0]].append((name, href))
        if not static:
            continue
        page = directory / name / "index.html"
        page.parent.mkdir(parents=True, exist_ok=True)
        page.write_text(render_method(operation, language, languages, ui, template, preview, schemas, catalog_shell),
                        encoding="utf-8")
        sitemap.append(method_url(language, name))
    heading = "Справочник MTProto" if language == "ru" else ui.get("MTProto reference", "MTProto reference")
    title = f"{heading} · {languages[language]}"
    layer_label = ("Слой TL" if language == "ru" else ui.get("TL Layer", "TL Layer")) + f" {layer}"
    description = f"{title} · {layer_label}" if layer is not None else title
    metadata = seo_metadata(title, description, f"{BASE_URL}methods/{language}/")
    metadata += "\n" + alternate_links(languages)
    sections = []
    shortcuts = []
    for group, methods in groups.items():
        if methods:
            namespace, dot, _ = methods[0][0].partition(".")
            anchor = f"category-{namespace if dot else 'global'}"
            label = escape(group)
            shortcuts.append(f'<a href="#{anchor}">{label}</a>')
            links = "".join(f'<li><a href="{escape(href)}"><code>{name}</code></a></li>' for name, href in methods)
            sections.append(f'<details id="{anchor}"><summary>{label}</summary><ul>{links}</ul></details>')
    language_links = translations(languages, "../")
    overview = f'<article class="catalog-index"><h1>{escape(heading)}</h1>{"".join(sections)}<footer>{language_links}</footer></article>'
    html = render_site_shell(template, "../../", language, title, metadata, overview=overview, ui=ui,
                             catalog=catalog_shell or "".join(shortcuts), preview_methods=preview)
    (directory / "index.html").write_text(html, encoding="utf-8")
    return sitemap


def write_languages(target, languages, *, template, full, layer=None):
    """Создаёт общую страницу выбора языка для статического справочника."""
    title = "Telegram MTProto · Language"
    description = f"Telegram MTProto · TL Layer {layer}" if layer is not None else "Telegram MTProto"
    metadata = seo_metadata(title, description, BASE_URL + "methods/")
    overview = '<article class="catalog-index"><h1>Language</h1>' + translations(languages, "") + '</article>'
    directory = target / "methods"
    directory.mkdir(parents=True, exist_ok=True)
    html = render_site_shell(template, "../", "en", title, metadata, overview=overview,
                             preview_methods=() if full else PREVIEW_METHODS)
    (directory / "index.html").write_text(html, encoding="utf-8")


def method_url(language, name):
    """Возвращает канонический адрес языковой версии метода."""
    return f"{BASE_URL}methods/{language}/{name}/"


def translations(languages, prefix, suffix=""):
    """Показывает ссылки между языковыми версиями даже при отключённом JavaScript."""
    links = (f'<li><a lang="{lang}" hreflang="{lang}" href="{prefix}{lang}/{suffix}">{escape(label)}</a></li>'
             for lang, label in languages.items())
    return "<ul>" + "".join(links) + "</ul>"


def alternate_links(languages, name=""):
    """Связывает в метаданных языковые версии одной страницы каталога или метода."""
    suffix = f"{name}/" if name else ""
    return "\n".join(f'<link rel="alternate" hreflang="{lang}" href="{BASE_URL}methods/{lang}/{suffix}">'
                     for lang in languages)


def seo_metadata(title, description, canonical):
    """Формирует единые метатеги поиска и предпросмотра ссылки."""
    title, description, canonical = map(escape, (title, description, canonical))
    return f"""<link rel="canonical" href="{canonical}">
<meta name="description" content="{description}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Telegram Client API Swagger">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}">"""


def method_metadata(operation, language, language_name, ui):
    """Формирует описание по сигнатуре метода с локализованными подписями."""
    name = operation["operationId"]
    reference = "Справочник MTProto" if language == "ru" else ui.get("MTProto reference", "MTProto reference")
    title = f"{name} · {reference} · {language_name}"
    response = "Ответ" if language == "ru" else ui.get("Response", ui.get("Responses", "Response"))
    detail = f"{response}: {operation['x-tl-result']}."
    request = operation.get("requestBody", {}).get("content", {}).get("application/json", {})
    fields = request.get("schema", {}).get("properties", {})
    if fields:
        parameters = "Параметры" if language == "ru" else ui.get("Parameters", "Parameters")
        names = ", ".join(f"{field}: {schema.get('x-tl-type', schema.get('type', ''))}"
                          for field, schema in list(fields.items())[:3])
        detail = f"{parameters}: {names}. {detail}"
    description = f"{name} · {language_name} — {detail}"
    if len(description) > 250:
        description = description[:249].rstrip() + "…"
    return title, description


def render_method(operation, language, languages, ui, template, preview, schemas, catalog_shell):
    """Встраивает описание операции и языковые ссылки в общую оболочку без iframe."""
    name = operation["operationId"]
    canonical = method_url(language, name)
    title, meta_description = method_metadata(operation, language, languages[language], ui)
    description = operation["description"].split("\n\n", 1)[0]
    summary = operation["summary"]
    metadata = seo_metadata(title, meta_description, canonical) + "\n" + alternate_links(languages, name)
    metadata += "\n" + method_bootstrap(operation, schemas)
    detail = render_details(operation, language, ui)
    docs = operation.get("externalDocs", {})
    docs_label = "Документация Telegram" if language == "ru" else ui.get("Telegram documentation ↗", "Telegram documentation ↗")
    docs_link = (
        f'<p><a href="{escape(docs["url"])}" target="_blank" rel="noopener noreferrer">{escape(docs_label)}</a></p>'
        if docs.get("url") else f'<p>{escape(missing_telegram_docs(language, ui))}</p>'
    )
    catalog_label = "Справочник MTProto" if language == "ru" else ui.get("MTProto reference", "MTProto reference")
    catalog = f'<a href="../">{escape(catalog_label)}</a>'
    content = f"""<article class="method-fallback"><p>{catalog}</p>
<h1><code>{name}</code></h1>
{f'<p>{escape(summary)}</p>' if summary != name and summary != description else ''}
<p>{escape(description)}</p>
{detail}
{docs_link}
<footer>{translations(languages, "../../", name + "/")}</footer></article>"""
    current = f'<details data-group-label="{escape(operation["tags"][0])}"><summary>'
    active_catalog = catalog_shell.replace(current, current[:-1] + ' class="current-group">', 1)
    return render_site_shell(template, "../../../", language, title, metadata, method=name, ui=ui,
                             catalog=active_catalog or catalog, details=content, preview_methods=preview)


def render_details(operation, language, ui):
    """Выводит параметры, тип результата, примеры и известные RPC-ошибки."""
    request = operation.get("requestBody", {}).get("content", {}).get("application/json", {})
    schema = request.get("schema", {})
    required = set(schema.get("required", []))
    rows = []
    for name, field in schema.get("properties", {}).items():
        kind = field.get("x-tl-type", field.get("type", ""))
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
