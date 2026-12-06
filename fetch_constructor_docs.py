"""@fileoverview Сохраняет описания конструкторов из официальной документации Telegram."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
from urllib.request import urlopen

from build_pages import read_tl
from fetch_method_docs import ORIGIN, parse_page
from tl_catalog import build_spec

ROOT = Path(__file__).parent


def iter_refs(value):
    """Возвращает ссылки на конструкторы в параметрах и ответах OpenAPI."""
    if isinstance(value, dict):
        ref = value.get("$ref")
        if isinstance(ref, str) and ref.startswith("#/components/schemas/"):
            yield ref.rsplit("/", 1)[-1]
        for child in value.values():
            yield from iter_refs(child)
    elif isinstance(value, list):
        for child in value:
            yield from iter_refs(child)


def fetch_constructor(name):
    """Проверяет заголовок страницы и извлекает описание и параметры."""
    url = f"{ORIGIN}/constructor/{name}"
    try:
        with urlopen(url + ".md", timeout=8) as response:
            page = response.read().decode("utf-8").replace("\r\n", "\n")
        if page.partition("\n")[0].casefold() != f"# {name}".casefold():
            return name, None
        doc = parse_page(name, page)
        return name, {"url": url, "description": doc.get("description", ""),
                      "parameters": doc.get("parameters", {})}
    except (OSError, ValueError):
        return name, None


def main():
    """Обновляет снимок, сохраняя подтверждённые записи при сбоях сети."""
    schema, _ = read_tl(ROOT / "teleproto-layer.tl")
    paths = build_spec(schema, include_demo=False)["paths"]
    names = sorted(name for name in set(iter_refs(paths)) if re.fullmatch(r"[A-Za-z][\w.]*", name))
    target = ROOT / "official-constructor-docs.json"
    docs = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    with ThreadPoolExecutor(max_workers=12) as pool:
        for name, doc in pool.map(fetch_constructor, names):
            if doc:
                docs[name] = doc
    target.write_text(json.dumps(docs, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Подтверждено страниц конструкторов: {len(set(names) & docs.keys())} из {len(names)}")


if __name__ == "__main__":
    main()
