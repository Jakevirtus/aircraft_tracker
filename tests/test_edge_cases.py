import runpy
from pathlib import Path
from unittest.mock import patch

import pytest

from main import archive
from src.aeroplane import Aeroplane
from src.json_saver import JSONSaver
from src.utils import sort_aeroplanes


def test_invalid_callsign() -> None:
    """Проверить создание самолёта с некорректным позывным."""

    with pytest.raises(ValueError, match="позывной"):
        Aeroplane(123, "France", 200, 5000)  # type: ignore[arg-type]


def test_invalid_icao24() -> None:
    """Проверить создание самолёта с некорректным идентификатором ICAO24."""

    with pytest.raises(ValueError, match="ICAO24"):
        Aeroplane("ABC", "France", 200, 5000, 123)  # type: ignore[arg-type]


def test_compare_with_number() -> None:
    """Проверить попытку сравнения самолёта с числом."""

    plane = Aeroplane("ABC", "France", 200, 5000)

    with pytest.raises(TypeError):
        _ = plane < 100  # type: ignore[operator]


def test_unknown_sort_field() -> None:
    """Проверить обработку неподдерживаемого параметра сортировки."""

    with pytest.raises(ValueError, match="altitude или speed"):
        sort_aeroplanes([], by="country")  # type: ignore[arg-type]


def test_invalid_delete_number(tmp_path: Path) -> None:
    """Проверить попытку удаления несуществующей записи."""

    storage = JSONSaver(tmp_path / "planes.json")

    plane = Aeroplane("ABC", "France", 200, 5000)

    storage.add_aeroplane(plane)

    with patch("builtins.input", return_value="2"):
        with pytest.raises(ValueError, match="Такой записи нет"):
            archive(storage, delete=True)

    assert storage.get_aeroplanes() == [plane]


def test_start_and_exit(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проверить запуск программы через точку входа и штатное завершение."""

    script = Path(__file__).resolve().parents[1] / "main.py"

    with patch("builtins.input", side_effect=["0"]) as answer:
        runpy.run_path(str(script), run_name="__main__")

    answer.assert_called_once()

    output = capsys.readouterr().out

    assert "Aircraft Tracker" in output
    assert "0. Выход" in output
