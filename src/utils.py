from collections.abc import Iterable
from math import isfinite
from typing import Literal

from src.aeroplane import Aeroplane


def filter_aeroplanes(planes: Iterable[Aeroplane], countries: str) -> list[Aeroplane]:
    """Отобрать самолёты по странам регистрации, перечисленным через запятую."""

    names = {name.strip().casefold() for name in countries.split(",") if name.strip()}

    if not names:
        raise ValueError("Укажите хотя бы одну страну регистрации.")

    return [plane for plane in planes if plane.country.casefold() in names]


def get_aeroplanes_by_altitude(
    planes: Iterable[Aeroplane],
    minimum: float,
    maximum: float,
) -> list[Aeroplane]:
    """Отобрать самолёты по высоте в метрах, включая обе границы."""

    for limit in (minimum, maximum):
        if isinstance(limit, bool) or not isinstance(limit, (int, float)) or not isfinite(limit):
            raise ValueError("Границы высоты должны быть конечными числами.")

    if minimum > maximum:
        raise ValueError("Минимальная высота превышает максимальную.")

    return [plane for plane in planes if plane.altitude is not None and minimum <= plane.altitude <= maximum]


def sort_aeroplanes(
    planes: Iterable[Aeroplane],
    by: Literal["altitude", "speed"] = "altitude",
) -> list[Aeroplane]:
    """Сортировать по убыванию, оставляя записи без измерения в конце."""

    if by not in ("altitude", "speed"):
        raise ValueError("Выберите altitude или speed.")

    def sort_key(plane: Aeroplane) -> float:
        """Получить числовое значение для сортировки."""

        value = plane.altitude if by == "altitude" else plane.speed

        return float("-inf") if value is None else value

    return sorted(planes, key=sort_key, reverse=True)


def get_top_aeroplanes(
    planes: Iterable[Aeroplane],
    n: int,
) -> list[Aeroplane]:
    """Вернуть до N самолётов с наибольшей известной высотой."""

    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("Количество самолётов должно быть положительным целым числом.")

    known = (plane for plane in planes if plane.altitude is not None)

    return sort_aeroplanes(known)[:n]
