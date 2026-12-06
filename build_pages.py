"""@fileoverview Сборка статической версии Swagger для GitHub Pages."""
from argparse import ArgumentParser
from hashlib import sha256
from html import escape
import json
import re
from pathlib import Path
import shutil
from urllib.parse import quote

from catalog_locale import localized_spec
from method_pages import BASE_URL, PREVIEW_METHODS, method_pages, reset_method_pages, seo_metadata, write_languages, write_sitemap
from site_shell import prototype_dictionary_markup, render_site_shell
from project_overview import overview_context, render_overview
from tl_catalog import build_spec


def read_tl(path):
    """Преобразует закреплённый снимок Teleproto в формат генератора OpenAPI."""
    source = path.read_text(encoding="utf-8")
    layer = int(re.search(r"^// LAYER (\d+)$", source, re.M)[1])
    schema = {"constructors": [], "methods": []}
    section, key = "constructors", "predicate"
    for line in source.splitlines():
        if line == "---functions---":
            section, key = "methods", "method"
        match = re.fullmatch(r"([\w.]+)#([a-f0-9]+)(.*?) = (.*);", line)
        if not match:
            continue
        name, identifier, fields, result = match.groups()
        params = [{"name": field, "type": kind} for field, kind in
                  re.findall(r"(?:^|\s)(\w+):([^\s{}]+)", fields)]
        schema[section].append({key: name, "id": str(int(identifier, 16)), "params": params, "type": result})
    return schema, layer


def read_template(root):
    """Версионирует локальные CSS и скрипты по содержимому файла."""
    prototype = root / "prototype"
    source = (prototype / "index.html").read_text(encoding="utf-8")

    def revision(match):
        """Сохраняет относительный адрес ресурса и обновляет ключ кеша."""
        address = match[2]
        asset = prototype / address
        if not asset.is_file():
            return match[0]
        digest = sha256(asset.read_bytes()).hexdigest()[:12]
        return f'{match[1]}"{address}?v={digest}"'

    html = re.sub(r'(src=|href=)"((?:\.\.?/)[\w.-]+\.(?:css|js))(?:\?[^"]*)?"', revision, source)
    return html.replace("</head>", f'<meta name="catalog-revision" content="{catalog_revision(root)}">\n</head>', 1)


def catalog_revision(root):
    """Версионирует кеш по схеме, словарям и коду генерации спецификации."""
    inputs = [root / name for name in ("teleproto-layer.tl", "build_pages.py", "tl_catalog.py",
                                       "catalog_locale.py", "method_docs.py")]
    inputs.extend(root.glob("*-docs.json"))
    inputs.extend(root.glob("translations-*.json"))
    inputs.extend((root / "locales").glob("*.json"))
    digest = sha256()
    for path in sorted(inputs):
        digest.update(path.relative_to(root).as_posix().encode("utf-8"))
        digest.update(sha256(path.read_bytes()).digest())
    return digest.hexdigest()[:16]


def render_metrics(template, spec, layer, ui):
    """Готовит те же подписи шапки, которые показывает клиент после загрузки."""
    count = len(spec["paths"])
    labels = [
        ui.get("TL layer {count}", "TL layer {count}").replace("{count}", str(layer)),
        ui.get("{count} methods", "{count} methods").replace("{count}", str(count)),
        "OpenAPI " + spec["openapi"],
    ]
    metrics = "".join(f"<span>{escape(label)}</span>" for label in labels)
    template = re.sub(r'(<div class="metrics" id="metrics">).*?(</div>)',
                      lambda match: match[1] + metrics + match[2], template, count=1)
    return template.replace('<small id="method-count"></small>', f'<small id="method-count">{count}</small>', 1)


def main():
    """Экспортирует интерфейс, все переводы и статические спецификации."""
    parser = ArgumentParser(description="Сборка Swagger и статических страниц методов")
    parser.add_argument("--full", action="store_true", help="Собрать все страницы и sitemap")
    args = parser.parse_args()
    root = Path(__file__).parent
    target = root / "pages-dist"
    target.mkdir(exist_ok=True)
    # Удаляем только известные артефакты старого интерфейса при повторной сборке.
    for asset in ("app.js", "styles.css", "forward-local.js", "method-response.js", "session-check.js",
                  "vendor/swagger-ui.css", "vendor/swagger-ui-bundle.js"):
        (target / asset).unlink(missing_ok=True)
    schema, layer = read_tl(root / "teleproto-layer.tl")
    spec = build_spec(schema, include_demo=False)
    # Пример запроса собственного профиля использует тот же InputUser, что и форма.
    profile = spec["paths"]["/catalog/users.getFullUser"]["post"]
    body = profile["requestBody"]["content"]["application/json"]
    body["example"] = {"id": {"_": "inputUserSelf"}}
    body["schema"]["properties"]["id"]["example"] = body["example"]["id"]
    spec["x-telegram-layer"] = layer
    languages = json.loads((root / "locales/languages.json").read_text(encoding="utf-8"))
    template = read_template(root)
    reset_method_pages(target)
    (target / "locales").mkdir(exist_ok=True)
    sitemap = []
    previews = {}
    for language in languages:
        localized = localized_spec(spec, root, language)
        localized["servers"] = [{"url": "."}]
        for route in localized["paths"].values():
            route["post"]["x-browser-schema-id"] = route["post"].get("x-tl-id")
        (target / f"openapi-{language}.json").write_text(json.dumps(localized, ensure_ascii=False), encoding="utf-8")
        dictionary = root / f"locales/{language}-ui.json"
        ui = {}
        if dictionary.exists():
            ui = json.loads(dictionary.read_text(encoding="utf-8"))
            shutil.copyfile(dictionary, target / f"locale-{language}.json")
        prototype_dictionary = root / f"locales/{language}-prototype.json"
        if prototype_dictionary.exists():
            ui.update(json.loads(prototype_dictionary.read_text(encoding="utf-8")))
            shutil.copyfile(prototype_dictionary, target / "locales" / prototype_dictionary.name)
        catalog = render_catalog_preview(localized, language, args.full)
        (target / f"catalog-{language}.html").write_text(catalog, encoding="utf-8")
        previews[language] = (catalog, ui)
        sitemap.extend(method_pages(target, localized, language, languages, ui, args.full,
                                    template=render_metrics(template, localized, layer, ui), layer=layer,
                                    catalog=catalog))
    write_languages(target, languages, template=template, full=args.full, layer=layer)
    if args.full:
        write_sitemap(target, sitemap)
    write_catalog_homes(target, template, previews, spec, layer, languages, args.full)
    shutil.copytree(root / "prototype", target / "prototype", dirs_exist_ok=True)
    standalone = template.replace("</head>", prototype_dictionary_markup("ru", previews["ru"][1]) + "\n</head>", 1)
    (target / "prototype" / "index.html").write_text(standalone, encoding="utf-8")
    for asset in ("BingSiteAuth.xml", "google58d7ec530d1b05cd.html"):
        shutil.copyfile(root / "web" / asset, target / asset)
    (target / ".nojekyll").touch()


def render_catalog_preview(spec, language, full):
    """Готовит доступные без скрипта группы и ссылки до отрисовки Swagger."""
    groups = {tag["name"]: [] for tag in spec["tags"]}
    namespaces = {}
    for route in spec["paths"].values():
        operation = route["post"]
        name = operation["operationId"]
        group = operation["tags"][0]
        namespaces[group] = name.partition(".")[0] if "." in name else ""
        href = (f"./methods/{language}/{name}/" if full or name in PREVIEW_METHODS
                else f"./?method={quote(name, safe='')}&lang={quote(language, safe='')}")
        summary = escape(operation.get("summary", ""))
        groups[group].append(f'<a href="{escape(href)}" data-method-name="{escape(name)}" data-summary="{summary}">'
                             f'<span>{escape(name)}</span><b>POST</b></a>')
    return "\n".join(
        f'<details data-group-label="{escape(group)}"><summary><span data-category-icon="{escape(namespaces[group])}"></span>'
        f'{escape(group)}<small>{len(items)}</small><span data-icon="chevron"></span></summary>{"".join(items)}</details>'
        for group, items in groups.items() if items
    )


def home_metadata(spec, layer, language, ui):
    """Локализует заголовок и краткое описание главной из словаря интерфейса."""
    if language == "ru":
        return (
            f"Telegram Client API Swagger — OpenAPI {spec['openapi']} · Слой TL {layer}",
            f"Интерактивный справочник клиентского API Telegram. Слой TL {layer}, схемы параметров и ответов, запуск запросов в Swagger.",
        )
    title = "Telegram Client API Swagger — OpenAPI {version} · {count} methods"
    intro = ("Interactive reference for the Telegram Client API ({catalog}). Browse methods by topic to see "
             "parameter types, required fields, response schemas and codes, and links to official documentation. "
             "Use Try it out to edit and run requests on this page.")
    methods = f"{len(spec['paths'])} {ui.get('methods', 'methods')}"
    catalog = f"{ui.get('TL Layer', 'TL Layer')} {layer} · {methods}"
    before, separator, after = ui.get(intro, intro).partition("{catalog}")
    ending = re.match(r"[^.!?。।؟]*[.!?。।؟]", after)
    description = before + catalog + (ending[0] if ending else after) if separator else before
    return ui.get(title, title).format(version=spec["openapi"], count=len(spec["paths"])), description


def render_home_overview(language, ui, layer, context):
    """Выводит локализованное вступление и навигацию до загрузки JavaScript."""
    catalog_label = ui.get("All methods", ui.get("MTProto reference", "All methods"))
    return render_overview(language, catalog_label, layer, context)


def write_catalog_homes(target, template, previews, spec, layer, languages, full):
    """Записывает локализованные главные страницы на общем интерфейсе."""
    names = {lang: "index.html" if lang == "ru" else f"index-{lang}.html" for lang in previews}
    addresses = {lang: BASE_URL if lang == "ru" else BASE_URL + name for lang, name in names.items()}
    alternate = "\n".join(
        f'<link rel="alternate" hreflang="{escape(lang)}" href="{escape(address)}">' for lang, address in addresses.items()
    )
    context = overview_context()
    for lang, (preview, ui) in previews.items():
        title, description = home_metadata(spec, layer, lang, ui)
        title = f"{title} · {languages[lang]}"
        metadata = seo_metadata(title, description, addresses[lang]) + "\n" + alternate
        overview = render_home_overview(lang, ui, layer, context)
        html = render_site_shell(render_metrics(template, spec, layer, ui), "./", lang, title, metadata, overview=overview, ui=ui,
                                 catalog=preview, page="about", preview_methods=() if full else PREVIEW_METHODS)
        (target / names[lang]).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
