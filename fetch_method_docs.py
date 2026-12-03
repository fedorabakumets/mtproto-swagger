"""@fileoverview Обновление справочника из официальных страниц Telegram."""
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

ROOT = Path(__file__).parent
ORIGIN = "https://core.telegram.org"


def parse_page(name, page):
    """Извлекает вводный текст, поля, результат и таблицу ошибок."""
    intro = page.split("```", 1)[0].split("\n", 1)[1].strip()
    if not intro:
        return {}
    intro = re.sub(r"\]\(/", f"]({ORIGIN}/", intro)
    sections = dict(re.findall(r"^### ([^\n]+)\n(.*?)(?=^### |\Z)", page, re.M | re.S))
    result = {"summary": re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", intro.splitlines()[0]),
              "description": intro, "parameters": {}, "rpc_errors": []}
    for section, target in (("Parameters", "parameters"), ("Possible errors", "rpc_errors")):
        body = re.sub(r"\]\(/", f"]({ORIGIN}/", sections.get(section, ""))
        for row in re.findall(r"^\| (.*?)\|(?=\n\s*\||\s*\Z)", body, re.M | re.S):
            columns = [cell.strip().replace("\\_", "_") for cell in row.strip().split(" | " , 2)]
            if len(columns) != 3:
                continue
            key, kind, description = columns
            description = description.replace("\\\n", " ").strip()
            if section == "Parameters" and re.fullmatch(r"[a-zA-Z0-9_]+", key.strip("*`")) and key not in {"Name", "flags"}:
                result[target][key.strip("*`")] = description
            if section == "Possible errors" and key.isdecimal():
                result[target].append([key, kind.strip("`"), description])
    if sections.get("Result", "").strip():
        result["result"] = re.sub(r"\]\(/", f"]({ORIGIN}/", sections["Result"].strip())
    access = {
        "Only users can use this method": "user",
        "Only bots can use this method": "bot",
        "Both users and bots can use this method": "both",
    }
    for heading, audience in access.items():
        if heading in sections:
            result["audience"] = audience
            break
    links = []
    for title, path in re.findall(r"^#### \[([^\]]+)\]\((/(?:api|mtproto)/[^ )]+)\)",
                                  sections.get("Related pages", ""), re.M):
        links.append([title, ORIGIN + path])
    if links:
        result["related"] = links
    return result


def fetch_method(name):
    """Читает Markdown метода с ограничением времени ожидания."""
    for _ in range(2):
        try:
            with urlopen(f"{ORIGIN}/method/{name}.md", timeout=10) as response:
                page = response.read().decode("utf-8")
            if page.partition("\n")[0].casefold() == f"# {name}".casefold():
                return name, parse_page(name, page)
        except (HTTPError, URLError, TimeoutError, OSError):
            continue
    return name, {}


def main():
    """Сохраняет справочник и сохраняет старые записи при сбоях загрузки."""
    schema = json.loads((ROOT / "tl-schema.json").read_text(encoding="utf-8"))
    path = ROOT / "official-method-docs.json"
    previous = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    names = [entry["method"] for entry in schema["methods"]]
    with ThreadPoolExecutor(max_workers=12) as executor:
        docs = {name: doc or previous.get(name, {}) for name, doc in executor.map(fetch_method, names)}
    docs = {name: doc for name, doc in docs.items() if doc}
    path.write_text(json.dumps(docs, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Загружено {len(docs)} из {len(names)} страниц")


if __name__ == "__main__":
    main()
