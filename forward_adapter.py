"""@fileoverview Разовая локальная пересылка сообщений через Telethon."""
import re

from profile_adapter import ProfileAdapterError
from session_check import check_session


_PEERS = {
    "inputPeerSelf": ("InputPeerSelf", ()),
    "inputPeerChat": ("InputPeerChat", ("chat_id",)),
    "inputPeerUser": ("InputPeerUser", ("user_id", "access_hash")),
    "inputPeerChannel": ("InputPeerChannel", ("channel_id", "access_hash")),
}


def _long(value):
    """Преобразует строковое значение TL long в целое число."""
    if isinstance(value, str) and re.fullmatch(r"-?[0-9]{1,19}", value):
        number = int(value)
        if -(2**63) <= number < 2**63:
            return number
    raise ProfileAdapterError(400, "Invalid TL long.")


def _peer(value):
    """Проверяет один из поддерживаемых вариантов InputPeer."""
    name = value.get("_") if isinstance(value, dict) else None
    if not isinstance(name, str) or name not in _PEERS:
        raise ProfileAdapterError(400, "Unsupported InputPeer.")
    constructor, fields = _PEERS[name]
    if set(value) != {"_", *fields}:
        raise ProfileAdapterError(400, "Invalid InputPeer fields.")
    return constructor, {field: _long(value[field]) for field in fields}


def forward_messages(payload):
    """Проверяет подтверждённый JSON и выполняет один вызов на сессии клиента."""
    data = payload.get("request") if isinstance(payload, dict) and payload.get("confirmed") is True else None
    required = {"from_peer", "to_peer", "id", "random_id"}
    if not isinstance(data, dict) or not required <= data.keys() or data.keys() - (required | {"silent"}):
        raise ProfileAdapterError(400, "Invalid forward request.")
    source, destination = _peer(data["from_peer"]), _peer(data["to_peer"])
    ids, random_ids = data["id"], data["random_id"]
    silent = data.get("silent")
    if (not isinstance(ids, list) or not 1 <= len(ids) <= 100
            or not all(type(item) is int and 0 < item < 2**31 for item in ids)
            or not isinstance(random_ids, list) or len(random_ids) != len(ids)
            or ("silent" in data and silent is not True)):
        raise ProfileAdapterError(400, "Invalid message IDs, random IDs or silent flag.")
    random_ids = [_long(value) for value in random_ids]
    if len(set(random_ids)) != len(random_ids):
        raise ProfileAdapterError(400, "Random IDs must be unique.")

    async def execute(client):
        """Пересылает подтверждённые сообщения и возвращает тип результата."""
        from telethon import errors, functions, types

        try:
            result = await client(functions.messages.ForwardMessagesRequest(
                from_peer=getattr(types, source[0])(**source[1]),
                to_peer=getattr(types, destination[0])(**destination[1]),
                id=ids, random_id=random_ids, silent=silent,
            ))
        except (errors.BadRequestError, errors.ForbiddenError) as error:
            raise ProfileAdapterError(422, error.__class__.__name__) from None
        return {"result_type": type(result).__name__}

    return check_session(payload, execute)
