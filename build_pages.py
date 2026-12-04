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


def main():
    """Экспортирует интерфейс, все переводы и статические спецификации."""
    parser = ArgumentParser(description="Сборка Swagger и статических страниц методов")
    parser.add_argument("--full", action="store_true", help="Собрать все страницы и sitemap")
    args = parser.parse_args()
    root = Path(__file__).parent
    target = root / "pages-dist"
    target.mkdir(exist_ok=True)
    schema, layer = read_tl(root / "teleproto-layer.tl")
    spec = build_spec(schema, include_demo=False)
    # Пример запроса собственного профиля использует тот же InputUser, что и форма.
    profile = spec["paths"]["/catalog/users.getFullUser"]["post"]
    body = profile["requestBody"]["content"]["application/json"]
    body["example"] = {"id": {"_": "inputUserSelf"}}
    body["schema"]["properties"]["id"]["example"] = body["example"]["id"]
    spec["x-telegram-layer"] = layer
    languages = json.loads((root / "locales/languages.json").read_text(encoding="utf-8"))
    reset_method_pages(target)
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
        previews[language] = (render_catalog_preview(localized, language, ui, args.full), ui)
        sitemap.extend(method_pages(target, localized, language, languages, ui, args.full))
    write_languages(target, languages)
    if args.full:
        write_sitemap(target, sitemap)
    shutil.copytree(root / "vendor", target / "vendor", dirs_exist_ok=True)
    for path in (root / "web").iterdir():
        if path.name == "session-check.js":
            continue
        source = path.read_text(encoding="utf-8")
        if path.name == "index.html":
            source = source.replace(
                '<script src="/app.js" defer></script>\n  <script src="/session-check.js" defer></script>',
                '<script src="./browser-telegram.js" defer></script>\n  <script src="/app.js" defer></script>',
            )
            source = "\n".join(line for line in source.splitlines() if 'id="session-open"' not in line)
            source = source.replace('src="/', 'src="./').replace('href="/', 'href="./')
            # Версия ресурса меняется вместе с файлом, даже если браузер сохранил предыдущую сборку.
            assets = {asset: root / "web" / asset for asset in ("app.js", "forward-local.js", "method-response.js", "styles.css")}
            assets["browser-telegram.js"] = root / "browser-telegram.js"
            for asset, asset_path in assets.items():
                revision = sha256(Path(__file__).read_bytes() + asset_path.read_bytes()).hexdigest()[:12]
                source = source.replace(f'"./{asset}"', f'"./{asset}?v={revision}"')
        if path.name in {"app.js", "forward-local.js"}:
            source = source.replace("'/openapi.json?lang=' + language", "'./openapi-' + language + '.json'")
            source = source.replace("'/locale.json?lang=' + encodeURIComponent(language)", "'./locale-' + language + '.json'")
            source = source.replace("'/openapi.json?lang=' + encodeURIComponent(document.documentElement.lang)",
                                    "'./openapi-' + document.documentElement.lang + '.json'")
        if path.name == "app.js":
            source = source.replace("'/api/users/get-full-user'", "'/catalog/users.getFullUser'")
            source = source.replace("Click Try it out, then Execute. By default, the server returns a demo profile without connecting to Telegram.",
                                    "Review the parameters before sending the request.")
            source = source.replace("    document.documentElement.lang = language;", """    document.documentElement.lang = language;
    document.querySelector('.intro-actions p').textContent = 'Перед отправкой проверьте параметры запроса.';""")
            source = source.replace(
                "OpenAPI reference for the Telegram client API. Browse methods by category to see arguments, response types, RPC errors and links to the official documentation.",
                "Explore the Telegram client API by topic. Each method shows parameter types, required fields, response schemas, RPC errors, and links to the official documentation. Use Try it out to edit a request and Authorize to run it directly from your browser.",
            )
        if path.name == "index.html":
            source = render_browser_shell(source, spec, layer)
            write_catalog_homes(target, source, previews, spec, layer, languages)
            continue
        (target / path.name).write_text(source, encoding="utf-8")
    (target / ".nojekyll").touch()


def render_browser_shell(source, spec, layer):
    """Встраивает итоговую шапку и вступление до запуска JavaScript."""
    count = len(spec["paths"])
    ending = count % 10
    noun = "методов"
    if not 11 <= count % 100 <= 14:
        noun = "метод" if ending == 1 else "метода" if 2 <= ending <= 4 else noun
    methods = f"{count} {noun}"
    layer_label = f"Слой TL {layer}"
    title = f"Telegram Client API Swagger — OpenAPI {spec['openapi']} для {methods}"
    description = (
        f"Интерактивная документация клиентского API Telegram (<strong>{methods} · {layer_label}</strong>). "
        "Методы сгруппированы по темам. В карточках указаны типы параметров, обязательные поля, "
        "схемы и коды ответов и ссылки на официальную документацию. Нажмите «Попробовать», "
        "чтобы заполнить параметры и выполнить запрос на странице."
    )
    source = source.replace('class="intro"', 'class="intro intro-browser"')
    source = source.replace('class="catalog-meta" hidden></span>',
                            f'class="catalog-meta" data-prebuilt>{layer_label} · {methods}</span>')
    source = re.sub(r'(<h1 id="page-title">).*?(</h1>\s*<p>).*?(</p>)',
                    lambda match: f"{match[1]}{title}{match[2]}{description}{match[3]}", source, count=1)
    source = source.replace('<div class="intro-actions">', '<div class="intro-actions">\n'
                            '        <button class="local-authorize" type="button" disabled>🔑 Authorize</button>')
    source = source.replace('</main>', '  <p><a href="./methods/">Telegram MTProto · HTML</a></p>\n  </main>', 1)
    return re.sub(r'<p>Нажмите «Попробовать», затем .*?</p>',
                  '<p>Перед отправкой проверьте параметры запроса.</p>', source, count=1)


def render_catalog_preview(spec, language, ui, full):
    """Готовит доступные без скрипта группы и ссылки до отрисовки Swagger."""
    groups = {tag["name"]: [] for tag in spec["tags"]}
    for route in spec["paths"].values():
        operation = route["post"]
        name = operation["operationId"]
        group = operation["tags"][0]
        href = (f"./methods/{language}/{name}/" if full or name in PREVIEW_METHODS
                else f"#/{quote(group, safe='')}/{name}")
        summary = operation["summary"]
        caption = f" <span>{escape(summary)}</span>" if summary and summary != name else ""
        groups[group].append(f'<li><a href="{escape(href)}"><code>{escape(name)}</code></a>{caption}</li>')
    sections = "\n".join(
        f"<details><summary>{escape(group)}</summary><ul>{''.join(items)}</ul></details>"
        for group, items in groups.items() if items
    )
    label = "Справочник MTProto" if language == "ru" else ui.get("MTProto reference", "MTProto reference")
    return f'<section id="catalog-preview" aria-label="{escape(label)}">\n{sections}\n</section>'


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
    before, after = ui.get(intro, intro).split("{catalog}", 1)
    ending = re.match(r"[^.!?。।؟]*[.!?。।؟]", after)
    description = before + catalog + (ending[0] if ending else after)
    return ui.get(title, title).format(version=spec["openapi"], count=len(spec["paths"])), description


def write_catalog_homes(target, source, previews, spec, layer, languages):
    """Записывает языковые HTML-версии с общими ресурсами Swagger."""
    names = {lang: "index.html" if lang == "ru" else f"index-{lang}.html" for lang in previews}
    addresses = {lang: BASE_URL if lang == "ru" else BASE_URL + name for lang, name in names.items()}
    alternate = "\n".join(
        f'<link rel="alternate" hreflang="{lang}" href="{address}">' for lang, address in addresses.items()
    )
    for lang, (preview, ui) in previews.items():
        direction = "rtl" if lang in {"ar", "arz", "ur"} else "ltr"
        html = source.replace('<html lang="ru">', f'<html lang="{lang}" dir="{direction}" data-static-catalog>')
        title, description = home_metadata(spec, layer, lang, ui)
        html = re.sub(r'  <meta name="description"[^>]+>\n', "", html, count=1)
        if lang != "ru":
            html = re.sub(r'<h1 id="page-title">.*?</h1>',
                          lambda _: f'<h1 id="page-title">{escape(title)}</h1>', html, count=1)
        title = f"{title} · {languages[lang]}"
        html = re.sub(r"<title>[^<]*</title>", lambda _: f"<title>{escape(title)}</title>", html, count=1)
        metadata = seo_metadata(title, description, addresses[lang]) + "\n" + alternate
        html = html.replace("</head>", metadata + "\n</head>", 1)
        html = html.replace('<div id="swagger-ui"', preview + '\n    <div id="swagger-ui"', 1)
        html = html.replace('href="#swagger-ui"', 'href="#catalog-preview"', 1)
        if lang != "ru":
            html = html.replace(f'<option value="{lang}"', f'<option selected value="{lang}"', 1)
        (target / names[lang]).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
