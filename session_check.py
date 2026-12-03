"""@fileoverview Разовая проверка пользовательской сессии Telegram в памяти."""
import asyncio
from ipaddress import ip_address, ip_network
import re
from threading import BoundedSemaphore

from profile_adapter import ProfileAdapterError

_SLOTS = BoundedSemaphore(4)
_NETWORKS = tuple(map(ip_network, (
    "149.154.160.0/20", "91.108.4.0/22", "91.108.56.0/22",
    "2001:67c:4e8::/48", "2001:b28:f23d::/48", "2001:b28:f23f::/48",
)))


async def _check(api_id, api_hash, value, operation):
    """Проверяет адрес из сессии перед подключением и читает текущий аккаунт."""
    try:
        from telethon import TelegramClient, errors
        from telethon.sessions import StringSession
    except ImportError:
        raise ProfileAdapterError(503, "Telethon is unavailable.") from None

    try:
        session = StringSession(value)
        address = ip_address(session.server_address)
        if session.port != 443 or not any(address in network for network in _NETWORKS) or not session.auth_key:
            raise ValueError
    except (ValueError, TypeError):
        raise ProfileAdapterError(400, "Invalid or unsupported Telegram session.") from None

    client = TelegramClient(
        session, api_id, api_hash, use_ipv6=address.version == 6, connection_retries=0,
        request_retries=0, auto_reconnect=False, flood_sleep_threshold=0, receive_updates=False,
    )
    try:
        await client.connect()
        return await operation(client)
    except errors.AuthKeyDuplicatedError:
        raise ProfileAdapterError(422, "Telegram rejected a session used on multiple connections.") from None
    except errors.UnauthorizedError:
        raise ProfileAdapterError(422, "Telegram session is no longer authorized.") from None
    except errors.FloodWaitError:
        raise ProfileAdapterError(429, "Telegram rate limit reached. Try again later.") from None
    finally:
        await client.disconnect()


async def _read_account(client):
    """Читает профиль текущего аккаунта."""
    account = await client.get_me()
    if account is None:
        raise ProfileAdapterError(422, "Telegram session is no longer authorized.")
    return {"id": str(account.id), "first_name": account.first_name,
            "last_name": account.last_name, "username": account.username}


def check_session(payload, operation=_read_account):
    """Проверяет входные значения и ограничивает число параллельных вызовов."""
    values = [payload.get(name) for name in ("api_id", "api_hash", "session")] if isinstance(payload, dict) else []
    patterns = (r"[1-9][0-9]{0,9}", r"[a-fA-F0-9]{32}", r"1(?:[A-Za-z0-9_-]{351}|[A-Za-z0-9_-]{367})=")
    if not values or not all(isinstance(value, str) and re.fullmatch(pattern, value)
                             for value, pattern in zip(values, patterns)) or int(values[0]) > 2**31 - 1:
        raise ProfileAdapterError(400, "Enter a valid API ID, API hash and Telethon StringSession.")
    if not _SLOTS.acquire(blocking=False):
        raise ProfileAdapterError(429, "Too many checks. Try again shortly.")
    try:
        return asyncio.run(asyncio.wait_for(_check(int(values[0]), values[1], values[2], operation), timeout=12))
    except TimeoutError:
        raise ProfileAdapterError(504, "Telegram did not respond in time.") from None
    finally:
        _SLOTS.release()
