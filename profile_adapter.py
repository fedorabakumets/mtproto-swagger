"""Возвращает ограниченные данные профиля Telegram для тестового Swagger."""
from __future__ import annotations

import asyncio
import os
import re
from typing import Any


class ProfileAdapterError(Exception):
    """Безопасная ошибка адаптера и соответствующий статус HTTP."""

    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status


def _parse_target(value: str) -> str | int:
    """Разрешает ссылку на текущий аккаунт, числовой ID или имя пользователя."""
    if not isinstance(value, str) or len(value) > 40:
        raise ProfileAdapterError(400, "Введите me, числовой ID или @username.")
    target = value.strip()
    if target == "me":
        return target
    if re.fullmatch(r"[1-9][0-9]{0,18}", target) and int(target) < 2**63:
        return int(target)
    if re.fullmatch(r"@?[A-Za-z][A-Za-z0-9_]{3,31}", target):
        return target.lstrip("@")
    raise ProfileAdapterError(400, "Введите me, числовой ID или @username.")


def _demo() -> dict[str, Any]:
    """Возвращает один вымышленный профиль без обращения к сети."""
    return {
        "mode": "demo",
        "user": {
            "id": "0",
            "first_name": "Демо",
            "last_name": None,
            "username": "mtproto_demo",
            "about": "Демонстрационный ответ тестового сервера.",
            "bot": False,
            "verified": False,
        },
    }


def _live_credentials() -> tuple[int, str, str]:
    """Читает параметры заранее авторизованной сессии из окружения сервера."""
    api_id = os.environ.get("TG_API_ID", "")
    api_hash = os.environ.get("TG_API_HASH", "")
    session = os.environ.get("TG_SESSION_STRING", "")
    if not re.fullmatch(r"[1-9][0-9]{0,9}", api_id) or not api_hash or not session:
        raise ProfileAdapterError(503, "Для живого режима настройте параметры Telegram на сервере.")
    return int(api_id), api_hash, session


async def _live(target: str | int) -> dict[str, Any]:
    """Выполняет только чтение профиля через существующую сессию Telethon."""
    api_id, api_hash, session = _live_credentials()
    try:
        from telethon import TelegramClient, errors, functions, types, utils
        from telethon.sessions import StringSession
    except ImportError:
        raise ProfileAdapterError(503, "Для живого режима установите Telethon.") from None

    try:
        client = TelegramClient(
            StringSession(session), api_id, api_hash,
            connection_retries=0, request_retries=0, auto_reconnect=False,
            flood_sleep_threshold=0, receive_updates=False,
        )
        try:
            await client.connect()
            if not await client.is_user_authorized():
                raise ProfileAdapterError(503, "Серверу нужна действующая авторизованная сессия Telegram.")
            if target == "me":
                user = types.InputUserSelf()
            else:
                user = utils.get_input_user(await client.get_input_entity(target))
            result = await client(functions.users.GetFullUserRequest(id=user))
        finally:
            await client.disconnect()
    except ProfileAdapterError:
        raise
    except errors.FloodWaitError:
        raise ProfileAdapterError(429, "Telegram временно ограничил частоту вызовов.") from None
    except (errors.UsernameNotOccupiedError, errors.UsernameInvalidError, errors.UserIdInvalidError):
        raise ProfileAdapterError(404, "Пользователь не найден или недоступен этому аккаунту.") from None
    except ValueError:
        raise ProfileAdapterError(400, "Проверьте сессию или укажите доступный @username.") from None
    except (ConnectionError, OSError):
        raise ProfileAdapterError(502, "Не удалось подключиться к Telegram.") from None
    except Exception:
        raise ProfileAdapterError(502, "Telegram не вернул данные профиля.") from None

    full = result.full_user
    profile = next((item for item in result.users if item.id == full.id), None)
    if profile is None:
        raise ProfileAdapterError(502, "Telegram вернул неполные данные профиля.")
    return {
        "mode": "live",
        "user": {
            "id": str(profile.id),
            "first_name": getattr(profile, "first_name", None),
            "last_name": getattr(profile, "last_name", None),
            "username": getattr(profile, "username", None),
            "about": getattr(full, "about", None),
            "bot": bool(getattr(profile, "bot", False)),
            "verified": bool(getattr(profile, "verified", False)),
        },
    }


def get_full_user(user: str) -> dict[str, Any]:
    """Проверяет цель и возвращает демонстрационный или реальный профиль."""
    target = _parse_target(user)
    if os.environ.get("MTPROTO_LIVE") != "1":
        return _demo()
    try:
        return asyncio.run(asyncio.wait_for(_live(target), timeout=15))
    except TimeoutError:
        raise ProfileAdapterError(504, "Telegram не ответил за отведённое время.") from None
