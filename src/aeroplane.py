from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from math import isfinite


def _number(value: object) -> float | None:
    """Сохранить пропуск и отклонить некорректное измерение."""

    if value is None:
        return None

    if isinstance(value, bool) or not isinstance(value, (int, float)) or not isfinite(value):
        raise ValueError(f"Некорректное измерение: {value!r}")

    return float(value)


@dataclass(frozen=True, slots=True)
class Aeroplane:
    """Данные одного самолёта на момент запроса."""

    callsign: str | None
    country: str
    speed: float | None
    altitude: float | None
    icao24: str = ""

    def __post_init__(self) -> None:
        """Проверить и нормализовать данные самолёта."""

        if self.callsign is not None and not isinstance(self.callsign, str):
            raise ValueError("Некорректный позывной.")

        if not isinstance(self.country, str) or not self.country.strip():
            raise ValueError("Не указана страна регистрации.")

        if not isinstance(self.icao24, str):
            raise ValueError("Некорректный адрес ICAO24.")

        speed = _number(self.speed)

        if speed is not None and speed < 0:
            raise ValueError("Скорость не может быть отрицательной.")

        object.__setattr__(self, "callsign", (self.callsign or "").strip() or None)
        object.__setattr__(self, "country", self.country.strip())
        object.__setattr__(self, "speed", speed)
        object.__setattr__(self, "altitude", _number(self.altitude))
        object.__setattr__(self, "icao24", self.icao24.strip().lower())

    def __lt__(self, other: "Aeroplane") -> bool:
        """Сравнить самолёты по барометрической высоте в метрах."""

        if not isinstance(other, Aeroplane):
            return NotImplemented

        if self.altitude is None or other.altitude is None:
            raise ValueError("Высота неизвестна.")

        return self.altitude < other.altitude

    def is_faster_than(self, other: "Aeroplane") -> bool:
        """Сравнить путевые скорости самолётов в м/с."""

        if self.speed is None or other.speed is None:
            raise ValueError("Скорость неизвестна.")

        return self.speed > other.speed

    @classmethod
    def from_state(cls, row: Sequence[object]) -> "Aeroplane":
        """Преобразовать одну запись OpenSky в объект самолёта."""

        if len(row) < 10:
            raise ValueError("Неполная запись OpenSky.")

        address, callsign, country = row[0], row[1], row[2]

        if not isinstance(address, str) or not isinstance(country, str):
            raise ValueError("Некорректный адрес или страна.")

        if callsign is not None and not isinstance(callsign, str):
            raise ValueError("Некорректный позывной.")

        return cls(
            callsign,
            country,
            _number(row[9]),
            _number(row[7]),
            address,
        )

    @classmethod
    def cast_to_object_list(
        cls,
        rows: Iterable[Sequence[object]],
    ) -> list["Aeroplane"]:
        """Преобразовать список записей OpenSky в список объектов."""

        return [cls.from_state(row) for row in rows]
