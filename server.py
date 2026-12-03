"""@fileoverview HTTP-сервер справочника MTProto и проверок Telegram."""

import argparse
import json
import os
from functools import lru_cache
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from profile_adapter import ProfileAdapterError, get_full_user
from tl_catalog import build_spec
from catalog_locale import localized_spec
from method_adapter import call_method
from forward_adapter import forward_messages
from session_check import check_session
from web_access import has_swagger_access


ROOT = Path(__file__).resolve().parent
LIMIT = 4096
ASSETS = {
    "/": ("web/index.html", "text/html; charset=utf-8"),
    "/styles.css": ("web/styles.css", "text/css; charset=utf-8"),
    "/forward-local.js": ("web/forward-local.js", "text/javascript; charset=utf-8"),
    "/method-response.js": ("web/method-response.js", "text/javascript; charset=utf-8"),
    "/session-check.js": ("web/session-check.js", "text/javascript; charset=utf-8"),
    "/app.js": ("web/app.js", "text/javascript; charset=utf-8"),
    "/vendor/swagger-ui.css": ("vendor/swagger-ui.css", "text/css; charset=utf-8"),
    "/vendor/swagger-ui-bundle.js": ("vendor/swagger-ui-bundle.js", "text/javascript; charset=utf-8"),
}
TEST_ROUTE = "/api/users/get-full-user"


def encode(value):
    """Возвращает JSON для локального интерфейса в UTF-8."""
    return json.dumps(value, ensure_ascii=False).encode("utf-8")


class SwaggerHandler(BaseHTTPRequestHandler):
    """Отдаёт статический интерфейс и обрабатывает один разрешённый вызов."""

    def setup(self):
        """Ограничивает ожидание заголовков и тела локального запроса."""
        self.request.settimeout(10)
        super().setup()

    def log_message(self, _format, *_args):
        """Исключает ввод пользователя и детали подключения из журнала."""

    def respond(self, status, body, content_type="application/json; charset=utf-8", challenge=False):
        """Отправляет ответ с указанным статусом и типом содержимого."""
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("X-Frame-Options", "DENY")
        if challenge:
            self.send_header("WWW-Authenticate", 'Basic realm="MTProto Swagger", charset="UTF-8"')
        self.end_headers()
        self.wfile.write(body)

    def error(self, status, message):
        """Возвращает публичную причину ошибки без внутренних подробностей."""
        self.respond(status, encode({"error": message}))

    def allowed_host(self):
        """Ограничивает доступ адресом локального сервера."""
        port = self.server.server_port
        if self.server.public_host is not None:
            return (self.headers.get("Host") or "").lower() == self.server.public_host
        return (self.headers.get("Host") or "").lower() in (f"127.0.0.1:{port}", f"localhost:{port}")

    def require_access(self):
        """На Railway требует вход только для выполнения запроса."""
        if self.server.public_host is None:
            return True
        password = self.server.swagger_password
        if not password:
            self.error(HTTPStatus.SERVICE_UNAVAILABLE, "Настройте пароль Swagger в переменных сервиса.")
        elif has_swagger_access(self.headers.get("Authorization"), password):
            return True
        else:
            self.respond(HTTPStatus.UNAUTHORIZED, encode({"error": "Войдите в Swagger."}), challenge=True)
        return False

    def do_GET(self):
        """Выдаёт интерфейс и заранее подготовленный каталог."""
        if self.path == "/health":
            return self.respond(HTTPStatus.OK, encode({"status": "ok"}))
        if not self.allowed_host():
            return self.error(HTTPStatus.FORBIDDEN, "Используйте локальный адрес сервера.")
        path = urlsplit(self.path).path
        if path in ("/openapi.json", "/locale.json"):
            requested = parse_qs(urlsplit(self.path).query).get("lang", ["ru"])[0]
            language = requested if requested in self.server.languages else "ru"
            if path == "/openapi.json":
                return self.respond(HTTPStatus.OK, self.server.spec_for(language))
            locale = ROOT / "locales" / f"{language}-ui.json"
            return self.respond(HTTPStatus.OK, locale.read_bytes() if locale.is_file() else b"{}")
        asset = ASSETS.get(path)
        if not asset:
            return self.error(HTTPStatus.NOT_FOUND, "Страница не найдена.")
        name, content_type = asset
        try:
            content = (ROOT / name).read_bytes()
        except OSError:
            return self.error(HTTPStatus.NOT_FOUND, "Файл интерфейса недоступен.")
        self.respond(HTTPStatus.OK, content, content_type)

    def do_POST(self):
        """Принимает короткий JSON и выполняет проверку профиля."""
        if not self.allowed_host() or self.headers.get("Sec-Fetch-Site") not in (None, "same-origin", "none"):
            return self.error(HTTPStatus.FORBIDDEN, "Тестовый вызов доступен только из локального интерфейса.")
        origin = self.headers.get("Origin")
        scheme = "https" if self.server.public_host is not None else "http"
        if origin is not None and origin.lower() != f"{scheme}://{self.headers.get('Host', '').lower()}":
            return self.error(HTTPStatus.FORBIDDEN, "Тестовый вызов доступен только из локального интерфейса.")
        path = urlsplit(self.path).path
        session_call = path in ("/api/messages/forward", "/api/method/call")
        if path == "/api/messages/forward" and self.server.public_host is not None:
            return self.error(HTTPStatus.NOT_FOUND, "Local operation only.")
        if path != "/api/session/check" and not session_call and not self.require_access():
            return
        if path not in (TEST_ROUTE, "/api/session/check") and not session_call:
            return self.error(HTTPStatus.NOT_FOUND, "Эта операция доступна только в справочнике.")
        if self.headers.get_content_type() != "application/json":
            return self.error(HTTPStatus.UNSUPPORTED_MEDIA_TYPE, "Передайте тело в формате JSON.")
        try:
            size = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self.error(HTTPStatus.LENGTH_REQUIRED, "Нужно указать размер тела запроса.")
        if not 0 < size <= (65536 if session_call else LIMIT):
            limit = 65536 if session_call else LIMIT
            return self.error(HTTPStatus.REQUEST_ENTITY_TOO_LARGE, f"Размер JSON должен быть от 1 до {limit} байт.")
        try:
            payload = json.loads(self.rfile.read(size))
        except (ValueError, RecursionError):
            return self.error(HTTPStatus.BAD_REQUEST, "Тело запроса должно содержать корректный JSON.")
        if path == "/api/session/check" or session_call:
            try:
                handler = {"/api/messages/forward": forward_messages, "/api/method/call": call_method}.get(path, check_session)
                return self.respond(HTTPStatus.OK, encode(handler(payload)))
            except ProfileAdapterError as error:
                return self.error(error.status, str(error))
            except Exception:
                return self.error(HTTPStatus.BAD_GATEWAY, "Telegram session check failed.")
        user = payload.get("user") if isinstance(payload, dict) else None
        if not isinstance(user, str) or not 1 <= len(user.strip()) <= 64:
            return self.error(HTTPStatus.BAD_REQUEST, "Укажите имя пользователя или числовой ID в поле user.")
        try:
            result = get_full_user(user.strip())
        except ProfileAdapterError as error:
            return self.error(error.status, str(error))
        except Exception:
            return self.error(HTTPStatus.INTERNAL_SERVER_ERROR, "Не удалось выполнить тестовый вызов.")
        self.respond(HTTPStatus.OK, encode(result))


def create_server(port=8766, public_host=None):
    """Загружает снимок TL и включает закрытый доступ на Railway."""
    password = os.environ.get("SWAGGER_ACCESS_PASSWORD", "")
    if public_host is not None and len(password) < 24:
        password = ""
    with (ROOT / "tl-schema.json").open(encoding="utf-8") as source:
        spec = build_spec(json.load(source))
    server = ThreadingHTTPServer(("0.0.0.0" if public_host is not None else "127.0.0.1", port), SwaggerHandler)
    server.public_host = public_host.lower() if public_host is not None else None
    server.swagger_password = password
    manifest = ROOT / "locales" / "languages.json"
    server.languages = json.loads(manifest.read_text(encoding="utf-8")) if manifest.is_file() else {"ru", "en"}

    @lru_cache(maxsize=4)
    def spec_for(language):
        """Кэширует недавно открытые языки без загрузки всех схем при запуске."""
        return encode(localized_spec(spec, ROOT, language))

    server.spec_for = spec_for
    return server


def main():
    """Запускает сервер на выбранном локальном порту."""
    parser = argparse.ArgumentParser(description="Локальный Swagger для клиентского Telegram API")
    parser.add_argument("--port", type=int, default=os.environ.get("PORT", 8766), help="Порт сервера")
    options = parser.parse_args()
    try:
        public_host = os.environ.get("RAILWAY_PUBLIC_DOMAIN", "" if "RAILWAY_ENVIRONMENT_ID" in os.environ else None)
        with create_server(options.port, public_host) as server:
            address = f"https://{public_host}/" if public_host else f"http://127.0.0.1:{server.server_port}/"
            print(f"Swagger MTProto: {address}", flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        return


if __name__ == "__main__":
    main()
