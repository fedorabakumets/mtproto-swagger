"""Проверки каталога и демонстрационного HTTP-вызова Telegram MTProto."""
from __future__ import annotations

import json
import os
from contextlib import closing
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread
import unittest
from unittest.mock import patch

from method_adapter import _serialize_response
from profile_adapter import ProfileAdapterError, get_full_user
from server import create_server
from tl_catalog import build_spec


ROOT = Path(__file__).parent
PROFILE_PATH = "/api/users/get-full-user"


class CatalogTests(unittest.TestCase):
    """Проверяет полноту и явное разделение просматриваемых и исполняемых методов."""

    @classmethod
    def setUpClass(cls) -> None:
        """Читает проверяемый официальный снимок без обращения к сети."""
        cls.snapshot = json.loads((ROOT / "tl-schema.json").read_text(encoding="utf-8"))
        cls.spec = build_spec(cls.snapshot)

    def test_includes_every_method_with_telegram_reference(self) -> None:
        """Проверяет точное покрытие схемы и ссылки на страницы методов."""
        raw_names = {item["method"] for item in self.snapshot["methods"]}
        operations = [route["post"] for route in self.spec["paths"].values()]
        self.assertGreater(len(raw_names), 700)
        self.assertEqual(len(operations), len(raw_names))
        self.assertEqual({operation["x-tl-method"] for operation in operations}, raw_names)
        for operation in operations:
            self.assertEqual(
                operation["externalDocs"]["url"],
                f"https://core.telegram.org/method/{operation['x-tl-method']}",
            )

    def test_media_schema_exposes_peer_constructors_and_access(self) -> None:
        """Проверяет варианты получателя и опубликованные правила доступа."""
        operation = self.spec["paths"]["/catalog/messages.sendMedia"]["post"]
        schema = operation["requestBody"]["content"]["application/json"]["schema"]
        peer = schema["properties"]["peer"]
        self.assertIn({"$ref": "#/components/schemas/inputPeerUser"}, peer["oneOf"])
        fields = self.spec["components"]["schemas"]["inputPeerUser"]["properties"]
        self.assertEqual(fields["user_id"]["x-tl-type"], "long")
        self.assertEqual(operation["x-telegram-audience"], "both")
        self.assertTrue(operation["x-telegram-related"])

    def test_keeps_rpc_errors_in_responses(self) -> None:
        """Проверяет, что коды RPC собраны в ответах и не объявлены HTTP-статусами."""
        operation = self.spec["paths"]["/catalog/stats.getStoryStats"]["post"]
        self.assertNotIn("PEER_ID_INVALID", operation["description"])
        self.assertNotIn("400", operation["responses"])
        errors = operation["responses"]["default"]["description"]
        for code in ("CHANNEL_INVALID", "PEER_ID_INVALID", "STORIES_NEVER_CREATED"):
            self.assertIn(code, errors)

    def test_only_profile_has_a_testable_http_route(self) -> None:
        """Проверяет, что запись и другие операции остаются только справочными."""
        active_paths = [
            path for path, route in self.spec["paths"].items()
            if route["post"]["x-catalog-only"] is False
        ]
        self.assertEqual(active_paths, [PROFILE_PATH])
        self.assertTrue(self.spec["paths"]["/catalog/messages.sendMessage"]["post"]["x-catalog-only"])
        form = self.spec["paths"][PROFILE_PATH]["post"]["requestBody"]["content"]["application/json"]["schema"]
        self.assertEqual(form["required"], ["user"])
        self.assertEqual(form["properties"]["user"]["type"], "string")


class AdapterTests(unittest.TestCase):
    """Проверяет демонстрационные ответы и безопасные ошибки без Telegram."""

    def test_demo_cannot_call_live_adapter(self) -> None:
        """Проверяет, что демонстрационный режим не использует Telegram."""
        with patch.dict(os.environ, {"MTPROTO_LIVE": "0"}, clear=True):
            with patch("profile_adapter._live", side_effect=AssertionError("Живой вызов запрещён")):
                self.assertEqual(get_full_user("me")["mode"], "demo")
                self.assertEqual(get_full_user("@demo_user")["user"]["id"], "0")

    def test_invalid_target_raises_public_bad_request(self) -> None:
        """Проверяет, что неверное поле ввода отклоняется до отправки запроса."""
        with patch.dict(os.environ, {"MTPROTO_LIVE": "0"}, clear=True):
            with self.assertRaises(ProfileAdapterError) as caught:
                get_full_user("https://example.invalid/")
        self.assertEqual(caught.exception.status, 400)


class TlLongTests(unittest.TestCase):
    """Проверяет целые числа TL без сетевых вызовов и зависимости от Telethon."""

    def test_long_uses_decimal_string_across_signed_64_bit_range(self) -> None:
        """Проверяет единый формат для малых чисел и границ знакового long."""
        for value in (0, 17, -17, -(2**63), 2**63 - 1):
            with self.subTest(value=value):
                self.assertEqual(_serialize_response(value, "long"), str(value))

    def test_vector_long_preserves_order_and_exact_values(self) -> None:
        """Проверяет точные десятичные значения во вложенных массивах TL."""
        value = [[17, 2**63 - 1], [-(2**63)]]
        self.assertEqual(
            _serialize_response(value, "Vector<Vector<long>>"),
            [["17", "9223372036854775807"], ["-9223372036854775808"]],
        )

    def test_constructor_fields_use_types_instead_of_number_size(self) -> None:
        """Проверяет сериализацию полей известного конструктора внутри вектора."""
        value = [{"_": "inputPeerUser", "user_id": 17, "access_hash": -(2**63)}]
        self.assertEqual(
            _serialize_response(value, "Vector<InputPeer>"),
            [{"_": "inputPeerUser", "user_id": "17", "access_hash": "-9223372036854775808"}],
        )

    def test_untyped_numbers_preserve_only_js_safe_integers(self) -> None:
        """Проверяет безопасные границы JSON и сохранение булевых значений."""
        limit = 2**53 - 1
        value = {"small": 17, "min": -limit, "max": limit, "flag": True, "extra": [-limit - 1, limit + 1]}
        result = _serialize_response(value, None)
        self.assertEqual(result, {**value, "extra": [str(-limit - 1), str(limit + 1)]})
        self.assertIs(result["flag"], True)


class LocalHttpTests(unittest.TestCase):
    """Запускает сервер на случайном локальном порту в демонстрационном режиме."""

    def setUp(self) -> None:
        """Изолирует окружение и гарантирует остановку HTTP-сервера."""
        env = patch.dict(os.environ, {"MTPROTO_LIVE": "0"}, clear=True)
        env.start()
        self.addCleanup(env.stop)
        server = create_server(port=0)
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        thread.start()
        self.addCleanup(thread.join, timeout=2)
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.port = server.server_port

    def request(self, method: str, path: str, payload: str | None = None, **headers: str):
        """Выполняет только запрос к тестовому localhost и читает JSON."""
        with closing(HTTPConnection("127.0.0.1", self.port, timeout=3)) as connection:
            connection.request(method, path, body=payload, headers={"Content-Type": "application/json", **headers})
            response = connection.getresponse()
            return response.status, json.loads(response.read())

    def test_local_spec_demo_and_catalog_route(self) -> None:
        """Подтверждает локальное выполнение профиля и недоступность справочного метода."""
        status, spec = self.request("GET", "/openapi.json")
        self.assertEqual(status, 200)
        self.assertTrue(spec["openapi"].startswith("3."))
        status, profile = self.request("POST", PROFILE_PATH, '{"user":"me"}')
        self.assertEqual(status, 200)
        self.assertEqual(profile["mode"], "demo")
        http_status, _ = self.request("POST", "/catalog/messages.sendMessage", "{}")
        self.assertEqual(http_status, 404)

    def test_session_checker_accepts_only_same_origin_and_valid_credentials(self) -> None:
        """Проверяет публичный маршрут без отправки данных в Telegram."""
        status, _ = self.request("POST", "/api/session/check", "{}")
        self.assertEqual(status, 400)
        status, _ = self.request("POST", "/api/session/check", "{}", Origin="https://example.invalid")
        self.assertEqual(status, 403)

    def test_rejects_bad_json_and_cross_origin(self) -> None:
        """Проверяет ошибки для некорректного тела и чужого источника."""
        status, _ = self.request("POST", PROFILE_PATH, "{")
        self.assertEqual(status, 400)
        status, _ = self.request("POST", PROFILE_PATH, '{"user":"me"}', Origin="https://example.invalid")
        self.assertEqual(status, 403)


if __name__ == "__main__":
    unittest.main()
