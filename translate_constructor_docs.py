"""@fileoverview Переводит только официальные описания конструкторов и их полей."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

from translate_catalog import ROOT, TOKENS, groups, translate
from translate_languages import save


def read_json(path):
    """Читает локальный словарь, если он уже существует."""
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def translate_batch(job):
    """Принимает только переводы, в которых сохранены технические фрагменты."""
    lang, batch = job
    values = dict(translate(batch, {"arz": "ar-EG"}.get(lang, lang)))
    return lang, {source: translated for source, translated in values.items() if translated
                  and Counter(TOKENS.findall(source)) == Counter(TOKENS.findall(translated))}


def main():
    """Дополняет отдельные словари без перезаписи существующего каталога."""
    docs = read_json(ROOT / "official-constructor-docs.json")
    strings = {line for doc in docs.values()
               for value in [doc["description"], *doc["parameters"].values()]
               for line in value.splitlines() if line.strip()}
    if not strings:
        raise SystemExit("Нет описаний конструкторов для перевода.")
    locales = ROOT / "locales"
    langs = [lang for lang in read_json(locales / "languages.json") if lang not in {"en", "pcm"}]
    files = {lang: locales / f"{lang}-constructors.json" for lang in langs}
    dictionaries = {lang: read_json(path) for lang, path in files.items()}
    for lang in langs:
        glossary = read_json(ROOT / "translations-ru.json" if lang == "ru" else locales / f"{lang}.json")
        for line in strings & glossary.keys():
            if glossary[line] and glossary[line] != line:
                dictionaries[lang].setdefault(line, glossary[line])
    with ThreadPoolExecutor(max_workers=18) as pool:
        for limit in (30, 8):
            jobs = []
            for lang in langs:
                missing = strings - dictionaries[lang].keys()
                for batch in groups(missing):
                    jobs.extend((lang, batch[i:i + limit]) for i in range(0, len(batch), limit))
            for lang, values in pool.map(translate_batch, jobs):
                dictionaries[lang].update(values)
            for lang in langs:
                save(files[lang], dictionaries[lang])
    for lang in langs:
        print(f"{lang}: {len(strings & dictionaries[lang].keys())}/{len(strings)}", flush=True)


if __name__ == "__main__":
    main()
