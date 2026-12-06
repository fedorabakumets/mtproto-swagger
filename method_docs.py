"""@fileoverview Загрузка локальных русских подсказок к методам MTProto."""
from pathlib import Path
from typing import Any
import json


def load_method_docs() -> dict[str, dict[str, Any]]:
    """Объединяет официальный справочник с русскими пояснениями."""
    root = Path(__file__).parent
    docs = {}
    for filename in ("official-method-docs.json", "method-docs.json"):
        path = root / filename
        if not path.is_file():
            continue
        for name, entry in json.loads(path.read_text(encoding="utf-8")).items():
            previous = docs.get(name, {})
            docs[name] = {**previous, **entry, "parameters": {
                **previous.get("parameters", {}), **entry.get("parameters", {}),
            }}
            if filename == "official-method-docs.json":
                docs[name]["has_official_page"] = True
    return docs


def load_constructor_docs() -> dict[str, dict[str, Any]]:
    """Читает подтверждённые описания конструкторов и их полей."""
    path = Path(__file__).with_name("official-constructor-docs.json")
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
