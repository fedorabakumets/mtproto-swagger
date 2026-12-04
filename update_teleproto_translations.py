"""@fileoverview Добавление переводов новых строк в PR обновления Teleproto."""
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from subprocess import check_output
import sys
from tempfile import TemporaryDirectory

from build_pages import read_tl
from tl_catalog import build_spec
from translate_catalog import ROOT, TOKENS, groups, strings, translate, translate_mymemory
from translate_languages import save


def catalog(snapshot):
    """Выбирает отображаемые строки, оставляя имена методов и типы TL без перевода."""
    schema, _ = read_tl(snapshot)
    return {
        line for line in strings(build_spec(schema))
        if re.search(r"[A-Za-zА-Яа-яЁё]{2}", TOKENS.sub("", line))
        and not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.]*", line)
    }


def update_language(path, sources, language):
    """Добавляет полученные переводы, сохраняя старые и отмечая пропуски."""
    previous = json.loads(path.read_text(encoding="utf-8"))
    pending = {key: value for key, value in sources.items() if key not in previous}
    translated = {}
    if language != "pcm":
        russian = {line for line in pending.values() if re.search(r"[А-Яа-яЁё]", TOKENS.sub("", line))}
        for source, lines in (("ru", russian), ("en", set(pending.values()) - russian)):
            target = {"arz": "ar-EG"}.get(language, language)
            for batch in groups(lines):
                translated.update(translate(batch, target, source))
            translated.update(translate_mymemory(lines - translated.keys(), target, source))
    additions = {key: translated[value] for key, value in pending.items() if translated.get(value)}
    if additions:
        save(path, {**previous, **additions})
    return language, len(additions), len(pending) - len(additions)


def main():
    """Переводит разницу между опубликованным и новым снимками схемы."""
    with TemporaryDirectory() as directory:
        old_snapshot = Path(directory) / "old.tl"
        old_snapshot.write_bytes(check_output(["git", "show", "HEAD:teleproto-layer.tl"], cwd=ROOT))
        lines = catalog(ROOT / "teleproto-layer.tl") - catalog(old_snapshot)

    en_path = ROOT / "translations-en.json"
    english_lines = {line: line for line in lines if re.search(r"[А-Яа-яЁё]", TOKENS.sub("", line))}
    results = [update_language(en_path, english_lines, "en")]
    english = json.loads(en_path.read_text(encoding="utf-8"))
    languages = json.loads((ROOT / "locales/languages.json").read_text(encoding="utf-8"))
    with ThreadPoolExecutor(max_workers=4) as pool:
        jobs = []
        for lang in languages:
            if lang == "en":
                continue
            path = ROOT / ("translations-ru.json" if lang == "ru" else f"locales/{lang}.json")
            sources = {
                line: english.get(line, line) for line in lines
                if lang != "ru" or not re.search(r"[А-Яа-яЁё]", TOKENS.sub("", line))
            }
            jobs.append(pool.submit(update_language, path, sources, lang))
        results.extend(job.result() for job in jobs)

    report = Path(sys.argv[1])
    with report.open("a", encoding="utf-8") as output:
        output.write(f"\n### Переводы ({len(lines)} новых строк)\n\n")
        for lang, added, missing in results:
            if added or missing:
                output.write(f"- `{lang}` — добавлено {added}, без нового перевода {missing}.\n")
        output.write("\nПри пропуске используется существующий язык справочника. Naijá сохраняет английский текст новых карточек.\n")


if __name__ == "__main__":
    main()
