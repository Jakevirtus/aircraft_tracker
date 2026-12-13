import json
from pathlib import Path
from unittest.mock import patch

import pytest

from src.aeroplane import Aeroplane
from src.file_manager import StorageError
from src.json_saver import JSONSaver

FIRST = Aeroplane(
    "TVF28VV",
    "France",
    154.68,
    1584.96,
    "39de4d",
)

SECOND = Aeroplane(
    None,
    "United States",
    None,
    None,
    "abc123",
)


def test_save_and_read(tmp_path: Path) -> None:
    """Проверить сохранение и последующее чтение самолётов."""

    path = tmp_path / "data" / "planes.json"

    storage = JSONSaver(path)

    assert storage.get_aeroplanes() == []

    storage.add_many([FIRST, SECOND])

    assert JSONSaver(path).get_aeroplanes() == [FIRST, SECOND]

    assert json.loads(path.read_text(encoding="utf-8"))[1]["speed"] is None


def test_update(tmp_path: Path) -> None:
    """Проверить обновление самолёта и отсутствие дубликатов."""

    storage = JSONSaver(tmp_path / "planes.json")

    updated = Aeroplane(
        "TVF28VV",
        "France",
        200,
        3000,
        "39DE4D",
    )

    storage.add_many([FIRST, FIRST, SECOND])

    storage.add_aeroplane(updated)

    assert storage.get_aeroplanes() == [updated, SECOND]

    assert not storage.delete_aeroplane(FIRST)


def test_no_address(tmp_path: Path) -> None:
    """Проверить сохранение самолётов без идентификатора ICAO24."""

    storage = JSONSaver(tmp_path / "planes.json")

    a = Aeroplane(None, "France", 100, 500)
    b = Aeroplane(None, "France", 120, 700)

    storage.add_many([a, b, a])

    assert storage.get_aeroplanes() == [a, b]


def test_filter(tmp_path: Path) -> None:
    """Проверить фильтрацию по стране регистрации."""

    storage = JSONSaver(tmp_path / "planes.json")

    storage.add_many([FIRST, SECOND])

    assert storage.get_aeroplanes(" united STATES ") == [SECOND]

    assert storage.get_aeroplanes("Spain") == []

    with pytest.raises(ValueError):
        storage.get_aeroplanes(" ")


def test_delete(tmp_path: Path) -> None:
    """Проверить удаление существующей и отсутствующей записи."""

    storage = JSONSaver(tmp_path / "planes.json")

    storage.add_many([FIRST, SECOND])

    assert storage.delete_aeroplane(FIRST)

    assert not storage.delete_aeroplane(FIRST)

    assert storage.get_aeroplanes() == [SECOND]


@pytest.mark.parametrize(
    "text",
    [
        "",
        "{",
        "{}",
        "[null]",
        "[{}]",
    ],
)
def test_invalid_file(tmp_path: Path, text: str) -> None:
    """Проверить обработку повреждённого JSON-файла."""

    path = tmp_path / "planes.json"

    path.write_text(text, encoding="utf-8")

    with pytest.raises(StorageError):
        JSONSaver(path).add_aeroplane(FIRST)

    assert path.read_text(encoding="utf-8") == text


def test_failed_replace(tmp_path: Path) -> None:
    """Проверить сохранность исходного файла при ошибке записи."""

    path = tmp_path / "planes.json"

    storage = JSONSaver(path)

    storage.add_aeroplane(FIRST)

    with patch.object(Path, "replace", side_effect=PermissionError):
        with pytest.raises(StorageError):
            storage.add_aeroplane(SECOND)

    assert storage.get_aeroplanes() == [FIRST]

    assert list(tmp_path.iterdir()) == [path]
