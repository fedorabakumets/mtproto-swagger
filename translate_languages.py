"""@fileoverview Пакетное обновление переводов интерфейса, справочника и README."""
import json
import re
from concurrent.futures import ThreadPoolExecutor, as_completed

from tl_catalog import build_spec
from translate_catalog import ROOT, TOKENS, groups, strings, translate

LANGUAGES = {
    "en": "English", "zh-CN": "简体中文", "hi": "हिन्दी", "es": "Español",
    "ar": "العربية", "fr": "Français", "bn": "বাংলা", "pt": "Português",
    "id": "Bahasa Indonesia", "ur": "اردو", "ru": "Русский", "de": "Deutsch",
    "ja": "日本語", "pcm": "Naijá", "arz": "مصري",
}
UI = """Skip to methods
Documentation sources
Telegram documentation ↗
Telegram Client API
OpenAPI reference for the Telegram client API. Browse methods by category to see arguments, response types, RPC errors and links to the official documentation.
Open
Click Try it out, then Execute. By default, the server returns a demo profile without connecting to Telegram.
Loading methods…
MTProto reference
Could not load the catalog. Reload the page to retry.
Filter by tag
Filter by tag or path
Parameters
Responses
Request body
No parameters
Example Value
Example
Schema
Name
Type
Required
Description
Code
Links
No links
Media type
Try it out
Try with session
Execute
Cancel
Clear
required
Models
Server response
Response body
Response headers
Request URL
Find more details
Controls Accept header.
Download
Undocumented
Duration
Close
Copy
Copied
Select and copy
Copy cURL command
Copy path to clipboard
Expand operation
Collapse operation
Server variables
Credentials stay in this tab until reload or disconnect. They are sent to the server only when you confirm a call.
Disconnect
Check API ID, API hash and StringSession.
Session connected
Authorize Telegram session
Check your session
The server uses your credentials for one Telegram check. Use a separate session and disconnect it from other apps before checking.
Check
Checking…
Session is active
Could not check the session.
Select
Omit
Send an empty string
This method takes no arguments.
Check the value of
Preview
Messages
Confirm and forward
Confirm and run
Enter a JSON object.
Running…
Could not read the result. Check whether the action took effect before retrying.
Loading fields…
Could not load fields.
Replace the three placeholders at the start of the command before running it.
Yes
No
Who can call this method
Related documentation
Telegram users only.
Telegram bots only.
Telegram users and bots.
methods
method
TL Layer
Language""".splitlines()


def save(path, data):
    """Записывает словарь в стабильном порядке."""
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def readme_lines(source):
    """Возвращает только переводимые строки README."""
    code = False
    for line in source.splitlines():
        if line.startswith("```"):
            code = not code
        elif not code and line and line != "# Telegram MTProto Swagger" and "README.zh-CN.md" not in line:
            yield line


def navigation(current):
    """Собирает ссылки на все языки README."""
    return " · ".join(f"**{label}**" if code == current else
                      f"[{label}](README{'' if code == 'ru' else '.' + code}.md)"
                      for code, label in LANGUAGES.items())


def make_readme(source, translations, language):
    """Переводит текст, сохраняя заголовки, ссылки и блок команд."""
    selected = set(readme_lines(source))
    return "\n".join(
        navigation(language) if line.startswith("[Русский]") or "README.zh-CN.md" in line else
        translations.get(line, line).replace("?lang=en", f"?lang={language}") if line in selected else line
        for line in source.splitlines()
    ) + "\n"


def main():
    """Обновляет перевод в параллельных пакетах и сохраняет локальные файлы."""
    import sys

    selected = sys.argv[1:] or [lang for lang in LANGUAGES if lang not in {"ru", "en", "pcm"}]
    original_en = (ROOT / "README.en.md").read_text(encoding="utf-8-sig")
    readme = set(readme_lines(original_en))
    spec = build_spec(json.loads((ROOT / "tl-schema.json").read_text(encoding="utf-8")))
    en = json.loads((ROOT / "translations-en.json").read_text(encoding="utf-8"))
    catalog = {line for line in strings(spec) if re.search(r"[a-zA-Zа-яА-Я]{2}", TOKENS.sub("", line))}
    display = {key: en.get(key, key) for key in catalog}
    related = {title for route in spec["paths"].values() for title, _ in route["post"]["x-telegram-related"]}
    # Для README и интерфейса используются небольшие отдельные пакеты.
    ui = set(UI) | related
    target_lines = set(display.values()) | ui | readme
    target = ROOT / "locales"
    target.mkdir(exist_ok=True)
    data = {lang: {} for lang in selected}
    with ThreadPoolExecutor(max_workers=34) as pool:
        jobs = {pool.submit(translate, batch, "ar-EG" if lang == "arz" else lang): (lang, batch)
                for lang in selected for source in (ui | readme, target_lines - ui - readme) for batch in groups(source)}
        for future in as_completed(jobs):
            lang, _ = jobs[future]
            data[lang].update(future.result())
        missing = {pool.submit(translate, [line], "ar-EG" if lang == "arz" else lang): lang
                   for lang, values in data.items() for line in (ui | readme) - values.keys()}
        for future in as_completed(missing):
            data[missing[future]].update(future.result())
    for lang, values in data.items():
        catalog_path = target / f"{lang}.json"
        previous = json.loads(catalog_path.read_text(encoding="utf-8")) if catalog_path.exists() else {}
        previous.update({key: values[value] for key, value in display.items() if value in values})
        save(catalog_path, previous)
        save(target / f"{lang}-ui.json", {key: values[key] for key in ui if key in values})
        (ROOT / f"README.{lang}.md").write_text(make_readme(original_en, values, lang), encoding="utf-8")
        print(lang, len(values), "/", len(target_lines), "readme", len(readme & values.keys()), "/", len(readme), flush=True)
    save(target / "languages.json", LANGUAGES)


if __name__ == "__main__":
    main()
