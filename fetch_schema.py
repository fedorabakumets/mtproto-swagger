"""Загрузка и атомарное обновление официального снимка Telegram TL."""

import json
import os
import tempfile
from pathlib import Path
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener


SOURCE = "https://core.telegram.org/schema/json"
SNAPSHOT = Path(__file__).with_name("tl-schema.json")
MAX_BYTES = 16 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    """Ограничивает загрузку опубликованным адресом Telegram."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        """Позволяет urllib сообщить о перенаправлении как об ошибке."""
        return None


def validate_schema(schema):
    """Проверяет наборы методов и конструкторов, их имена и параметры."""
    if not isinstance(schema, dict):
        raise ValueError("Ожидался JSON-объект TL-схемы.")

    for section, name_key in (("methods", "method"), ("constructors", "predicate")):
        entries = schema.get(section)
        if not isinstance(entries, list) or not entries:
            raise ValueError(f"Отсутствует непустой список {section}.")

        names = set()
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError(f"Элемент {section} должен быть объектом.")
            name = entry.get(name_key)
            params = entry.get("params")
            if (
                not isinstance(name, str) or not name.strip()
                or not isinstance(entry.get("type"), str) or not entry["type"].strip()
                or type(entry.get("id")) not in (str, int)
                or not isinstance(params, list)
            ):
                raise ValueError(f"Неполное описание элемента в {section}.")
            try:
                int(entry["id"])
            except ValueError as exc:
                raise ValueError(f"Неверный ID элемента в {section}.") from exc
            if name in names:
                raise ValueError(f"Повтор имени в разделе {section}.")
            names.add(name)

            for param in params:
                if not isinstance(param, dict) or any(
                    not isinstance(param.get(key), str) or not param[key].strip()
                    for key in ("name", "type")
                ):
                    raise ValueError(f"Некорректный параметр в разделе {section}.")

    return len(schema["methods"]), len(schema["constructors"])


def download_schema():
    """Получает один ограниченный по размеру официальный JSON и проверяет его."""
    request = Request(SOURCE, headers={"Accept": "application/json"})
    with build_opener(NoRedirect()).open(request, timeout=30) as response:
        payload = response.read(MAX_BYTES + 1)
    if len(payload) > MAX_BYTES:
        raise ValueError("Размер схемы превышает 16 МиБ.")

    schema = json.loads(payload)
    return schema, validate_schema(schema)


def write_snapshot(schema, destination=SNAPSHOT):
    """Заменяет снимок после полной записи файла в той же папке."""
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="\n", dir=destination.parent,
            prefix=f".{destination.name}.", suffix=".tmp", delete=False
        ) as temporary:
            temporary_path = Path(temporary.name)
            json.dump(schema, temporary, ensure_ascii=False, separators=(",", ":"))
            temporary.write("\n")
        os.replace(temporary_path, destination)
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main():
    """Обновляет локальный снимок и сообщает количество определений."""
    try:
        schema, (methods, constructors) = download_schema()
        write_snapshot(schema)
    except (OSError, URLError, ValueError) as error:
        raise SystemExit(f"Снимок не обновлён. {error}") from None
    print(f"Снимок обновлён. Методов: {methods}. Конструкторов: {constructors}.")


if __name__ == "__main__":
    main()
