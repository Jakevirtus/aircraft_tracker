from pathlib import Path
from unittest.mock import patch

import pytest

from main import select_planes, show, user_interaction
from src.aeroplane import Aeroplane
from src.exceptions import APIError
from src.file_manager import StorageError
from src.json_saver import JSONSaver

A = Aeroplane(
    "TEST1",
    "France",
    0,
    1000,
    "abc123",
)

B = Aeroplane(
    None,
    "Spain",
    None,
    3000,
    "abc124",
)

ROW = [
    "abc123",
    "TEST1",
    "France",
    0,
    0,
    0,
    0,
    1000,
    False,
    0,
]


@pytest.mark.parametrize(
    "choice, answers, expected",
    [
        ("2", [], [A, B]),
        ("3", ["1"], [B]),
        ("4", ["5"], [A]),
        ("5", ["france"], [A]),
        ("6", ["1000", "2000,5"], [A]),
    ],
)
def test_selection(
    choice: str,
    answers: list[str],
    expected: list[Aeroplane],
) -> None:
    """Проверить сортировку и фильтрацию через консольное меню."""

    with patch("builtins.input", side_effect=answers):
        assert select_planes(choice, [A, B]) == expected


@pytest.mark.parametrize(
    "choice, value",
    [
        ("3", "0"),
        ("4", "abc"),
        ("6", "abc"),
        ("5", " "),
    ],
)
def test_bad_input(choice: str, value: str) -> None:
    """Проверить обработку некорректного пользовательского ввода."""

    with patch("builtins.input", return_value=value), pytest.raises(ValueError):
        select_planes(choice, [A])


def test_menu(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проверить основной сценарий работы программы и обработку сбоя API."""

    storage = JSONSaver(tmp_path / "planes.json")

    answers = [
        "2",
        "x",
        "1",
        "Spain",
        "1",
        "Italy",
        "2",
        "9",
        "7",
        "0",
    ]

    with patch("main.JSONSaver", return_value=storage), patch("main.AeroplanesAPI") as api:
        fetch = api.return_value.get_aeroplanes

        fetch.side_effect = [
            [ROW],
            APIError("Сбой"),
            [],
        ]

        with patch("builtins.input", side_effect=answers):
            user_interaction()

        fetch.assert_called_with("Spain")

    output = capsys.readouterr().out

    assert "Сбой" in output

    assert "Текущий запрос: Spain | Самолётов: 1" in output.split("Сбой")[-1]

    assert "Получено самолётов: 0" in output

    assert storage.get_aeroplanes() == [A]


@pytest.mark.parametrize(
    "answer, expected",
    [
        ("да", []),
        ("нет", [A]),
    ],
)
def test_delete(
    tmp_path: Path,
    answer: str,
    expected: list[Aeroplane],
) -> None:
    """Проверить подтверждение и отмену удаления записи."""

    storage = JSONSaver(tmp_path / "planes.json")

    storage.add_aeroplane(A)

    with patch("main.JSONSaver", return_value=storage):
        with patch(
            "builtins.input",
            side_effect=["8", "1", answer, "0"],
        ):
            user_interaction()

    assert storage.get_aeroplanes() == expected


def test_save_error(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проверить доступность данных при ошибке сохранения JSON."""

    with patch("main.JSONSaver") as storage, patch("main.AeroplanesAPI") as api:
        storage.return_value.add_many.side_effect = StorageError("Нет доступа")

        api.return_value.get_aeroplanes.return_value = [ROW]

        with patch(
            "builtins.input",
            side_effect=["1", "Spain", "2", EOFError()],
        ):
            user_interaction()

    output = capsys.readouterr().out

    assert "Нет доступа" in output
    assert "TEST1" in output


def test_pages(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Проверить постраничный вывод и отсутствующие данные."""

    with patch("builtins.input", return_value="0"):
        show([B] * 21)

    output = capsys.readouterr().out

    assert "20. Без позывного" in output

    assert "21. Без позывного" not in output

    assert "нет данных" in output
