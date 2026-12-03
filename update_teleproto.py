"""@fileoverview Поиск нового релиза Teleproto и подготовка изменений схемы."""
import json
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from build_pages import read_tl


def fetch(url):
    """Получает ограниченный по размеру файл из реестра или репозитория."""
    with urlopen(url, timeout=30) as response:
        payload = response.read(4 * 1024 * 1024 + 1)
    if len(payload) > 4 * 1024 * 1024:
        raise ValueError("Исходный файл превышает 4 МиБ.")
    return payload


def methods(snapshot):
    """Индексирует сигнатуры методов для сравнения слоёв."""
    return {entry["method"]: entry for entry in snapshot["methods"]}


def main():
    """Обновляет снимок при выходе релиза и сохраняет описание PR."""
    root = Path(__file__).parent
    old_version = json.loads((root / "package.json").read_text(encoding="utf-8"))["dependencies"]["teleproto"]
    metadata = json.loads(fetch("https://registry.npmjs.org/teleproto/latest"))
    version = metadata["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version) or not re.fullmatch(r"\d+\.\d+\.\d+", old_version):
        raise ValueError("Ожидалась стабильная версия Teleproto.")
    if tuple(map(int, version.split("."))) <= tuple(map(int, old_version.split("."))):
        print(f"Teleproto {old_version} актуален.")
        return

    commit = metadata.get("gitHead", "")
    if not re.fullmatch(r"[a-f0-9]{40}", commit):
        raise ValueError("В npm отсутствует точный коммит релиза.")
    layer = int(version.split(".")[1])
    path = "teleproto_generator/static/tl/api.tl"
    url = f"https://raw.githubusercontent.com/sanyok12345/teleproto/{commit}/{path}"
    source = fetch(url)
    snapshot = root / "teleproto-layer.tl"
    old_schema, old_layer = read_tl(snapshot)
    with TemporaryDirectory() as directory:
        candidate = Path(directory) / "api.tl"
        candidate.write_bytes(source)
        new_schema, new_layer = read_tl(candidate)
    if new_layer != layer or new_layer < old_layer or not new_schema["methods"] or not new_schema["constructors"]:
        raise ValueError("Снимок схемы не соответствует опубликованному слою npm.")

    before, after = methods(old_schema), methods(new_schema)
    changed = {name for name in before.keys() & after.keys() if before[name] != after[name]}
    report = [
        f"Teleproto `{old_version}` → `{version}`, TL {old_layer} → TL {layer}.",
        "",
        f"Схема закреплена на [коммите релиза]({url}).",
        "Описания и переводы новых методов требуют отдельного обновления.",
    ]
    for label, names in [
        ("Добавлены", after.keys() - before.keys()),
        ("Удалены", before.keys() - after.keys()),
        ("Изменены сигнатуры", changed),
    ]:
        report.extend(["", f"### {label} ({len(names)})", ""])
        report.extend(f"- `{name}`" for name in sorted(names))
    snapshot.write_bytes(source)
    Path(sys.argv[1]).write_text("\n".join(report) + "\n", encoding="utf-8")
    Path(sys.argv[2]).write_text(version + "\n", encoding="ascii")


if __name__ == "__main__":
    main()
