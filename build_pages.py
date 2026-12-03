"""@fileoverview Сборка статической версии Swagger для GitHub Pages."""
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
    schema, layer = read_tl(root / "teleproto-layer-236.tl")
    spec = build_spec(schema)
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
            source = source.replace('src="/session-check.js" defer', 'src="./browser-telegram.js" defer')
            source = "\n".join(line for line in source.splitlines() if 'id="session-open"' not in line)
            source = source.replace('src="/', 'src="./').replace('href="/', 'href="./')
        if path.name in {"app.js", "forward-local.js"}:
            source = source.replace("'/openapi.json?lang=' + language", "'./openapi-' + language + '.json'")
            source = source.replace("'/locale.json?lang=' + encodeURIComponent(language)", "'./locale-' + language + '.json'")
            source = source.replace("'/openapi.json?lang=' + encodeURIComponent(document.documentElement.lang)",
                                    "'./openapi-' + document.documentElement.lang + '.json'")
        if path.name == "app.js":
            source = source.replace("supportedSubmitMethods: ['post']", "supportedSubmitMethods: []")
            source = source.replace("Click Try it out, then Execute. By default, the server returns a demo profile without connecting to Telegram.",
                                    "Connect a session to call Telegram directly from this tab.")
            source = source.replace("    document.documentElement.lang = language;", """    document.documentElement.lang = language;
    document.querySelector('.intro-actions p').textContent = 'Подключите сессию для прямого вызова Telegram из вкладки.';""")
        (target / path.name).write_text(source, encoding="utf-8")
    (target / ".nojekyll").touch()


if __name__ == "__main__":
    main()
