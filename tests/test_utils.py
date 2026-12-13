import pytest

from src.aeroplane import Aeroplane
from src.utils import (
    filter_aeroplanes,
    get_aeroplanes_by_altitude,
    get_top_aeroplanes,
    sort_aeroplanes,
)

LOW = Aeroplane("A", "France", 250, -10)
HIGH = Aeroplane("B", "United States", 180, 9000)
MID = Aeroplane("C", "Spain", None, 5000)
UNKNOWN = Aeroplane("D", "France", 0, None)

PLANES = [LOW, UNKNOWN, HIGH, MID]


def test_filter_countries() -> None:
    """Проверить фильтрацию по нескольким странам регистрации."""

    assert filter_aeroplanes(
        PLANES,
        " united STATES, France ",
    ) == [LOW, UNKNOWN, HIGH]

    assert filter_aeroplanes(PLANES, "United") == []

    assert filter_aeroplanes(
        PLANES,
        "France, france",
    ) == [LOW, UNKNOWN]


@pytest.mark.parametrize(
    "countries",
    [
        "",
        "  ",
        " , ",
    ],
)
def test_empty_filter(countries: str) -> None:
    """Проверить обработку пустого списка стран."""

    with pytest.raises(ValueError):
        filter_aeroplanes(PLANES, countries)


def test_altitude_range() -> None:
    """Проверить фильтрацию по диапазону высот."""

    assert get_aeroplanes_by_altitude(
        PLANES,
        -10,
        5000,
    ) == [LOW, MID]

    assert get_aeroplanes_by_altitude(
        PLANES,
        9000,
        9000,
    ) == [HIGH]

    assert (
        get_aeroplanes_by_altitude(
            PLANES,
            0,
            100,
        )
        == []
    )


@pytest.mark.parametrize(
    "low, high",
    [
        (5, 1),
        (float("nan"), 1),
        (0, float("inf")),
        (False, 1),
    ],
)
def test_invalid_range(low: float, high: float) -> None:
    """Проверить обработку некорректного диапазона высот."""

    with pytest.raises(ValueError):
        get_aeroplanes_by_altitude(PLANES, low, high)


def test_sort() -> None:
    """Проверить сортировку самолётов по высоте и скорости."""

    original = PLANES.copy()

    assert sort_aeroplanes(original) == [
        HIGH,
        MID,
        LOW,
        UNKNOWN,
    ]

    assert sort_aeroplanes(original, "speed") == [
        LOW,
        HIGH,
        UNKNOWN,
        MID,
    ]

    assert original == PLANES


def test_top() -> None:
    """Проверить получение топ-N самолётов по высоте."""

    assert get_top_aeroplanes(PLANES, 2) == [
        HIGH,
        MID,
    ]

    assert get_top_aeroplanes(PLANES, 10) == [
        HIGH,
        MID,
        LOW,
    ]

    assert get_top_aeroplanes([UNKNOWN], 1) == []

    assert get_top_aeroplanes([], 3) == []


def test_equal_altitudes() -> None:
    """Проверить сортировку самолётов с одинаковой высотой."""

    other = Aeroplane("E", "Spain", 300, 9000)

    assert get_top_aeroplanes(
        [MID, HIGH, other],
        2,
    ) == [HIGH, other]


@pytest.mark.parametrize(
    "n",
    [
        0,
        -1,
        True,
    ],
)
def test_invalid_top(n: int) -> None:
    """Проверить обработку некорректного количества самолётов."""

    with pytest.raises(ValueError):
        get_top_aeroplanes(PLANES, n)


def test_combined_filters() -> None:
    """Проверить совместную работу нескольких фильтров."""

    selected = filter_aeroplanes(
        PLANES,
        "France, Spain",
    )

    ranged = get_aeroplanes_by_altitude(
        selected,
        0,
        10000,
    )

    assert get_top_aeroplanes(ranged, 1) == [MID]
