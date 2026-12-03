"""Проверка закрытого доступа к Swagger при размещении на Railway."""

import base64
import binascii
import hmac


def has_swagger_access(authorization, password):
    """Сверяет пароль пользователя swagger без публикации данных в спецификации."""
    scheme, _, encoded = (authorization or "").partition(" ")
    if scheme.lower() != "basic" or not password or len(encoded) > 1024:
        return False
    try:
        supplied = base64.b64decode(encoded, validate=True)
    except (ValueError, binascii.Error):
        return False
    return hmac.compare_digest(supplied, b"swagger:" + password.encode("utf-8"))
