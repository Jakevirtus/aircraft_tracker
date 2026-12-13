from dataclasses import FrozenInstanceError

import pytest

from src.aeroplane import Aeroplane


def test_real_state() -> None:
    """Проверить преобразование реального ответа OpenSky."""

    row = [
        "39de4d",
        "TVF28VV ",
        "France",
        1797193404,
        1797193404,
        2.9776,
        42.8663,
        1584.96,
        False,
        154.68,
        183.81,
        -7.8,
        None,
        1752.6,
        "1000",
        False,
        0,
    ]

    planes = Aeroplane.cast_to_object_list([row])

    assert planes == [
        Aeroplane(
            "TVF28VV",
            "France",
            154.68,
            1584.96,
            "39de4d",
        )
    ]


def test_comparisons() -> None:
    """Проверить сравнение самолётов по скорости и высоте."""

    low = Aeroplane("A", "Spain", 240, 1000)
    high = Aeroplane("B", "France", 180, 5000)

    assert low < high
    assert high > low

    assert low.is_faster_than(high)
    assert not high.is_faster_than(low)


def test_missing_values() -> None:
    """Проверить обработку отсутствующих значений."""

    plane = Aeroplane("  ", " Spain ", None, None)

    assert plane.callsign is None
    assert plane.country == "Spain"
    assert plane.speed is None
    assert plane.altitude is None

    other = Aeroplane(None, "France", 0, -10)

    with pytest.raises(ValueError, match="Высота"):
        _ = plane < other

    with pytest.raises(ValueError, match="Скорость"):
        other.is_faster_than(plane)


def test_immutable() -> None:
    """Проверить защиту атрибутов от изменения."""

    plane = Aeroplane("A", "Spain", 100, 500)

    with pytest.raises(FrozenInstanceError):
        setattr(plane, "speed", -10)


@pytest.mark.parametrize(
    "speed",
    [
        -1,
        float("nan"),
        float("inf"),
        True,
    ],
)
def test_bad_speed(speed: float) -> None:
    """Проверить обработку некорректной скорости."""

    with pytest.raises(ValueError):
        Aeroplane("A", "Spain", speed, 500)


def test_empty_country() -> None:
    """Проверить обработку пустой страны регистрации."""

    with pytest.raises(ValueError):
        Aeroplane(None, " ", 0, 0)


@pytest.mark.parametrize(
    "row",
    [
        [],
        [None] * 10,
        ["39de4d", 42, "France"] + [None] * 7,
    ],
)
def test_bad_state(row: list[object]) -> None:
    """Проверить обработку повреждённых записей OpenSky."""

    with pytest.raises(ValueError):
        Aeroplane.from_state(row)
