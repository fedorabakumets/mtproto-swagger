"""@fileoverview Разметка сведений о проекте и версии опубликованного сайта."""
from html import escape
import json
from pathlib import Path
import re
import subprocess


ROOT = Path(__file__).parent
REPO = "https://github.com/fedorabakumets/mtproto-swagger"
NEW_TAB = ' target="_blank" rel="noopener noreferrer"'


def overview_context():
    """Читает сведения о сборке один раз для всех языковых страниц."""
    messages = json.loads((ROOT / "locales/project-overview.json").read_text(encoding="utf-8"))
    teleproto = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))["dependencies"]["teleproto"]
    try:
        revision, date = subprocess.check_output(
            ["git", "log", "-1", "--format=%H %as"], cwd=ROOT, text=True, stderr=subprocess.DEVNULL,
        ).strip().split()
    except (OSError, ValueError, subprocess.CalledProcessError):
        revision, date = "", ""
    if not re.fullmatch(r"[a-f0-9]{40,64}", revision) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        revision, date = "", ""
    return messages, revision, date, teleproto


def render_overview(language, catalog_label, layer, context):
    """Формирует вводную часть и проверяемые сведения о проекте."""
    messages, revision, date, teleproto = context
    labels = messages.get(language, {})

    def label(key):
        """Возвращает безопасный текст из словаря с английским резервом."""
        return escape(labels.get(key, messages["en"][key]))

    def link(url, key):
        """Открывает внешние источники отдельно от справочника."""
        target = NEW_TAB if url.startswith("https://") else ""
        return f'<a href="{escape(url)}"{target}>{label(key)}</a>'

    version = (f'<p class="overview-version">{label("version")} <time datetime="{date}">{date}</time>'
               f' · <a href="{REPO}/commit/{revision}"{NEW_TAB}><code>{revision[:7]}</code></a></p>' if revision else "")
    return f"""<section class="catalog-overview">
<div class="overview-intro"><h1>Telegram Client API Swagger</h1>
<p class="lead">{label("project_intro")}</p>
<p class="lead">{label("project_audience")}</p>
<p class="overview-actions">
<a class="primary" href="./methods/{escape(language)}/">{escape(catalog_label)}</a>
{link(f"./methods/{language}/users.getFullUser/", "project_example")}
</p>
{version}</div>
<section class="overview-openapi">
<h2>{label("openapi_section")}</h2>
<p class="lead">{label("reuse")}</p>
<ul class="overview-uses">
<li>{label("use_design")}</li>
<li>{label("use_docs")}</li>
<li>{label("use_mcp")}</li>
</ul>
<p class="lead">{label("adapter")}</p>
<p class="overview-actions">
<a href="./openapi-{escape(language)}.json" download aria-describedby="openapi-download-language">{label("download")}</a>
</p>
<p id="openapi-download-language" class="overview-version">{label("download_language")}</p>
</section>
<p class="overview-support">{label("support")} {link(REPO, "star")}</p>
<div class="overview-grid">
<section><h2>{label("how_title")}</h2><p>{label("how")}</p>
<p>{label("official_descriptions")}</p>
<p>{link("https://core.telegram.org/schema", "tl_source")} · {link("https://core.telegram.org/methods", "docs_source")}</p></section>
<section><h2>{label("stack_title")}</h2><p>{label("stack")}</p>
<p>{link(REPO + "/blob/main/package.json", "dependencies")}</p></section>
<section><h2>{label("updates_title")}</h2>
<p id="published-tl-version"><strong>{label("published_version")}</strong> Teleproto <code>{escape(teleproto)}</code> · TL <code>{layer}</code></p>
<p>{label("updates")}</p><p>{label("update_validation")}</p>
<p>{link(REPO + "/actions/workflows/update-teleproto.yml", "checks")} · {link(REPO + "/actions/workflows/pages.yml", "deployments")}</p></section>
<section><h2>{label("trust_title")}</h2><p>{label("trust")}</p>
<p>{link(REPO + "/blob/main/browser-telegram.js", "client")} · {link(REPO + "/blob/main/SECURITY.md", "security")}</p></section>
</div>
<details class="overview-request-example">
<summary>{label("testing_title")}</summary>
<p>{label("testing_intro")}</p>
<h3>{label("testing_editor_title")}</h3>
<p>{label("testing_editor")}</p>
<pre><code>{{
  "id": {{ "_": "inputUserSelf" }}
}}</code></pre>
<h3>{label("testing_openapi_title")}</h3>
<p>{label("testing_openapi")}</p>
<pre><code>POST /catalog/users.getFullUser
Content-Type: application/json

{{
  "id": {{ "_": "inputUserSelf" }}
}}</code></pre>
<h3>{label("testing_browser_title")}</h3>
<p>{label("testing_browser")}</p>
<p>{label("testing_tl")}</p>
<pre><code>users.getFullUser#b60f5918 id:InputUser = users.UserFull
inputUserSelf#f7c1b13f = InputUser

18 59 0f b6 | 3f b1 c1 f7</code></pre>
<p>{label("testing_envelope")}</p>
<p>{label("testing_crypto")}</p>
<pre><code>auth_key_id | msg_key | AES-256-IGE(…)

TL → MTProto → WebSocket → Telegram
JSON ← TL ← MTProto ← Telegram</code></pre>
<p>{label("testing_reply")}</p>
<p>{link("https://core.telegram.org/mtproto/description", "testing_crypto_source")}</p>
<h3>{label("testing_adapter_title")}</h3>
<p>{label("testing_adapter")}</p>
<pre><code>POST /api/method/call
Content-Type: application/json

{{
  "method": "users.getFullUser",
  "request": {{ "id": {{ "_": "inputUserSelf" }} }},
  "confirmed": true
}}</code></pre>
<p>{label("testing_credentials")}</p>
<p>{link(f"./methods/{language}/users.getFullUser/", "testing_open_method")}
 · {link("https://core.telegram.org/method/users.getFullUser", "docs_source")}</p>
</details>
<footer class="overview-author">{label("author")} <a href="https://github.com/fedorabakumets"{NEW_TAB}>Фёдор (@fedorabakumets)</a>
<span>{label("independent")}</span></footer>
</section>"""
