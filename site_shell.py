"""@fileoverview Собирает общую HTML-оболочку статических страниц каталога MTProto."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote


# Тексты первого экрана используют те же ключи словаря, что и интерактивная оболочка.
_LABELS = {
    "Каталог методов": "Method catalog", "Каталог": "Catalog",
    "Документация Telegram": "Telegram documentation", "Доки": "Docs",
    "Авторизация": "Authorization", "Ресурсы": "Resources",
    "Поиск методов": "Search methods", "О проекте": "About", "Все методы": "All methods",
    "Разделы API": "API sections", "Загружаем каталог…": "Loading catalog…",
    "Загружаем метод…": "Loading method…", "Язык / Language": "Language",
    "Слой TL": "TL Layer", "методов": "methods",
}
_LABEL_PATTERN = re.compile("|".join(map(re.escape, sorted(_LABELS, key=len, reverse=True))))
_ASSET = re.compile(r'(?P<attr>\b(?:src|href)=")(?P<path>\./|\.\./(?=browser-telegram\.js\b))')
_LOADING = re.compile(r'<main\b(?=[^>]*\bid="method-loading")[^>]*>.*?</main>', re.S)
_CATALOG = re.compile(r'(<nav\b(?=[^>]*\bid="catalog")[^>]*>).*?</nav>', re.S)
_STATUS = re.compile(r'(<p\b(?=[^>]*\bid="catalog-status")[^>]*>).*?</p>', re.S)
_PROTOTYPE_KEYS = json.loads((Path(__file__).parent / "locales/en-prototype.json").read_text(encoding="utf-8"))


def prototype_dictionary_markup(language, ui):
    """Встраивает компактный словарь интерфейса в исходный HTML."""
    labels = {key: ui[key] for key in _PROTOTYPE_KEYS if key in ui}
    if not labels:
        return ""
    # Экранируем начало тега, чтобы словарь не мог закрыть элемент script.
    dictionary = json.dumps(labels, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
    return (f'<script id="prototype-dictionary" type="application/json" '
            f'data-lang="{escape(language)}">{dictionary}</script>')


def render_site_shell(template, root, language, title, metadata, overview="", method="",
                      ui=None, catalog="", details="", preview_methods=(), page="catalog"):
    """Вставляет проверенные HTML-фрагменты сборщика; значения атрибутов и заголовок экранирует.

    Префикс root ведёт из каталога страницы в корень сайта. Статический текст остаётся видимым
    без JavaScript и до успешной загрузки интерактивной карточки. В сокращённой сборке
    preview_methods перечисляет методы, у которых действительно создана отдельная страница.
    """
    page = "method" if method else page
    if page not in {"method", "about", "catalog"}:
        raise ValueError("Неизвестный вид страницы каталога")
    direction = "rtl" if language.split("-", 1)[0] in {"ar", "arz", "ur"} else "ltr"
    prefix = root if not root or root.endswith("/") else root + "/"
    safe_prefix = escape(prefix)
    attrs = {"lang": language, "dir": direction, "data-site-root": root, "data-method": method,
             "data-page": page}
    if preview_methods:
        attrs["data-preview-methods"] = " ".join(sorted(preview_methods))
    attributes = " ".join(f'{name}="{escape(value)}"' for name, value in attrs.items())
    html = re.sub(r"<html\b[^>]*>", lambda _: f"<html {attributes} data-production>", template, count=1)
    html = re.sub(r'<meta\b(?=[^>]*\bname="robots")(?=[^>]*\bcontent="noindex")[^>]*>\s*', "", html, count=1)
    html = _ASSET.sub(lambda m: m["attr"] + safe_prefix + ("prototype/" if m["path"] == "./" else ""), html)

    # Навигация работает и до запуска клиентского маршрутизатора.
    home = (safe_prefix or "./") if language == "ru" else safe_prefix + "index-" + quote(language, safe="") + ".html"
    methods = safe_prefix + "methods/" + quote(language, safe="") + "/"
    html = re.sub(r'(<a\b(?=[^>]*\b(?:class="brand"|id="about-link"))[^>]*?\bhref=")[^"]*(")',
                  lambda m: m[1] + home + m[2], html)
    html = re.sub(r'(<a\b(?=[^>]*\bid="all-methods-link")[^>]*?\bhref=")[^"]*(")',
                  lambda m: m[1] + methods + m[2], html)
    docs = "https://core.telegram.org/" + ("method/" + quote(method, safe=".") if method else "methods")
    html = re.sub(r'(<a\b(?=[^>]*\bclass="header-docs")[^>]*?\bhref=")[^"]*(")',
                  lambda m: m[1] + docs + m[2], html)
    html = html.replace(f'<option value="{escape(language)}"', f'<option selected value="{escape(language)}"', 1)
    if language != "ru":
        head, marker, tail = html.partition('<main id="method-content"')
        labels = ui or {}
        head = _LABEL_PATTERN.sub(lambda m: escape(labels.get(_LABELS[m[0]], _LABELS[m[0]])), head)
        html = head + marker + tail

    # Метаданные и содержимое вставляются последними, чтобы текст документа не менялся при локализации.
    html = re.sub(r"<title>.*?</title>", lambda _: f"<title>{escape(title)}</title>", html, count=1, flags=re.S)
    metadata += "\n" + prototype_dictionary_markup(language, ui or {})
    html = html.replace("</head>", metadata + "\n</head>", 1)
    if catalog:
        html = _STATUS.sub(lambda m: m[1] + "</p>", html, count=1)
        html = _CATALOG.sub(lambda m: m[1] + catalog + "</nav>", html, count=1)
    if overview or details:
        content = "\n".join(fragment for fragment in (overview, details) if fragment)
        html = _LOADING.sub(lambda _: '<main id="method-loading" aria-busy="false">' + content + "</main>",
                            html, count=1)
    return html
