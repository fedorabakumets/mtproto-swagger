"""@fileoverview Сборка статической версии Swagger для GitHub Pages."""
from hashlib import sha256
import json
import re
from pathlib import Path
import shutil

from catalog_locale import localized_spec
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
    for language in languages:
        localized = localized_spec(spec, root, language)
        localized["servers"] = [{"url": "."}]
        for route in localized["paths"].values():
            route["post"]["x-browser-schema-id"] = route["post"].get("x-tl-id")
        (target / f"openapi-{language}.json").write_text(json.dumps(localized, ensure_ascii=False), encoding="utf-8")
        dictionary = root / f"locales/{language}-ui.json"
        if dictionary.exists():
            shutil.copyfile(dictionary, target / f"locale-{language}.json")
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
                                    "Review the parameters before confirming a request.")
            source = source.replace("    document.documentElement.lang = language;", """    document.documentElement.lang = language;
    document.querySelector('.intro-actions p').textContent = 'Перед отправкой проверьте параметры запроса.';""")
            source = source.replace(
                "OpenAPI reference for the Telegram client API. Browse methods by category to see arguments, response types, RPC errors and links to the official documentation.",
                "Explore the Telegram client API by topic. Each method shows parameter types, required fields, response schemas, RPC errors, and links to the official documentation. Use Try it out to edit a request and Authorize to run it directly from your browser.",
            )
        if path.name == "index.html":
            source = source.replace('class="intro"', 'class="intro intro-browser"')
            source = source.replace(
                "Справочник клиентского API Telegram в формате OpenAPI. В карточках методов есть аргументы, типы ответов, RPC-ошибки и ссылки на официальную документацию.",
                "Интерактивный справочник клиентского API Telegram. Методы сгруппированы по темам. В карточках указаны типы параметров, обязательные поля, схемы ответов, RPC-ошибки и ссылки на документацию Telegram. Кнопка «Попробовать» открывает редактор запроса, а Authorize подключает сессию для выполнения вызова прямо из браузера.",
            )
        (target / path.name).write_text(source, encoding="utf-8")
    (target / ".nojekyll").touch()


if __name__ == "__main__":
    main()
