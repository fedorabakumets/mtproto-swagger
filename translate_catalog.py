"""@fileoverview Подготовка локальных переводов справочника."""
from html import unescape
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import check_output, SubprocessError
from urllib.parse import quote, urlencode
from urllib.request import urlopen
from tl_catalog import build_spec

ROOT = Path(__file__).parent
TOKENS = re.compile(r"`[^`\n]+`|\]\([^\n)]+\)|\b[A-Z][A-Z_0-9]{2,}\b|\b[a-zA-Z]+[._][a-zA-Z_0-9]+\b")
MARKER = re.compile(r"⟦\s*(\d+)\s*⟧")


def translate(batch, language, source="en"):
    """Переводит группу строк, сохраняя технические идентификаторы."""
    tokens = []

    def protect(match):
        """Сохраняет технический фрагмент для восстановления после перевода."""
        tokens.append(match[0])
        return f"⟦{len(tokens) - 1}⟧"

    delimiter = "\n◆◆◆\n"
    payload = delimiter.join(TOKENS.sub(protect, line) for line in batch)
    query = urlencode({"client": "gtx", "sl": source, "tl": language, "dt": "t", "q": payload}, quote_via=quote)
    for _ in range(3):
        try:
            result = json.loads(check_output([
                "curl", "--silent", "--fail", "--max-time", "15",
                "https://translate.googleapis.com/translate_a/single?" + query,
            ]))
            translated = "".join(part[0] or "" for part in result[0])
            rows = re.split(r"\s*◆\s*◆\s*◆\s*", translated)
            if len(rows) == len(batch):
                return [(line, MARKER.sub(lambda match: tokens[int(match[1])], row).strip())
                        for line, row in zip(batch, rows)]
        except (OSError, ValueError, IndexError, SubprocessError):
            continue
    return []


def translate_mymemory(lines, language, source):
    """Переводит короткие строки через резервный API, сохраняя технические фрагменты."""
    for line in sorted(lines):
        tokens = TOKENS.findall(line)
        markers = iter(range(len(tokens)))
        masked = TOKENS.sub(lambda _: f"⟦{next(markers)}⟧", line)
        if len(masked.encode()) > 500:
            continue
        query = urlencode({"q": masked, "langpair": f"{source}|{language}"})
        try:
            with urlopen("https://api.mymemory.translated.net/get?" + query, timeout=8) as response:
                data = json.load(response)
            if data.get("responseStatus") in (429, 403):
                return
            if data.get("responseStatus") != 200:
                continue
            row = unescape(data["responseData"]["translatedText"]).strip()
        except (OSError, KeyError, ValueError):
            return
        if row and row != masked and sorted(map(int, MARKER.findall(row))) == list(range(len(tokens))):
            yield line, MARKER.sub(lambda match: tokens[int(match[1])], row)


def groups(lines):
    """Ограничивает размер каждой группы перевода."""
    batch = []
    size = 0
    for line in sorted(lines):
        if batch and size + len(line) > 1600:
            yield batch
            batch, size = [], 0
        batch.append(line)
        size += len(line) + 10
    if batch:
        yield batch


def strings(value):
    """Выбирает только текст документации и названия категорий."""
    if isinstance(value, dict):
        for key, child in value.items():
            if key in {"summary", "description", "title", "name"} and isinstance(child, str):
                yield from child.splitlines()
            else:
                yield from strings(child)
    elif isinstance(value, list):
        for child in value:
            yield from strings(child)


def main():
    """Сохраняет независимые словари для обоих языков."""
    spec = build_spec(json.loads((ROOT / "tl-schema.json").read_text(encoding="utf-8")))
    lines = set(strings(spec))
    for language in ("ru", "en"):
        pattern = r"[A-Za-z]{2}" if language == "ru" else r"[А-Яа-яЁё]"
        candidates = {line for line in lines if re.search(pattern, TOKENS.sub("", line))}
        if language == "ru":
            candidates = {line for line in candidates if not re.search(r"[А-Яа-яЁё]", line)
                          or re.search(r"[A-Za-z]{3,} [a-z]{2,}", TOKENS.sub("", line))}
        path = ROOT / f"translations-{language}.json"
        data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        with ThreadPoolExecutor(max_workers=10) as pool:
            batches = list(groups(candidates - data.keys()))
            for batch, translated in zip(batches, pool.map(lambda batch: translate(batch, language), batches)):
                data.update(translated)
                missing = set(batch) - data.keys()
                for line in missing:
                    data.update(translate([line], language))
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(language, len(candidates & data.keys()), len(candidates), flush=True)


if __name__ == "__main__":
    main()