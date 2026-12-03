"""Загрузка локальных русских подсказок к методам MTProto."""
from pathlib import Path
from typing import TypedDict
import json


class MethodDoc(TypedDict):
    """Название метода, пояснение и подписи полей для справочника."""

    summary: str
    description: str
    parameters: dict[str, str]


def load_method_docs() -> dict[str, MethodDoc]:
    """Возвращает подсказки из поставляемого JSON без сетевых обращений."""
    path = Path(__file__).with_name("method-docs.json")
    if not path.is_file():
        return {}
    with path.open(encoding="utf-8") as file:
        return json.load(file)
