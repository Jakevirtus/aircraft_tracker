from abc import ABC, abstractmethod
from functools import lru_cache
from os import getenv
from time import monotonic, sleep

import requests

from src.exceptions import APIError, CountryNotFoundError

Bounds = tuple[float, float, float, float]

NOMINATIM = getenv(
    "NOMINATIM_URL",
    "https://nominatim.openstreetmap.org/search",
)

OPENSKY = "https://opensky-network.org/api/states/all"

USER_AGENT = "AircraftTracker/0.1 (https://github.com/Jakevirtus/aircraft_tracker)"


class AbstractAPI(ABC):
    """Абстрактный класс для взаимодействия с внешними API."""

    @abstractmethod
    def get_coordinates(self, country: str) -> Bounds:
        """Получить географические границы указанной страны."""

    @abstractmethod
    def get_aeroplanes(self, country: str) -> list[list[object]]:
        """Получить информацию о самолётах в пределах указанной страны."""


def _request(url: str, params: dict[str, str | float]) -> object:
    """Выполнить GET-запрос и обработать возможные ошибки."""

    service = "Nominatim" if url == NOMINATIM else "OpenSky"

    try:
        response = requests.get(
            url,
            params=params,
            headers={"User-Agent": USER_AGENT},
            timeout=15,
        )

        if response.status_code == 429:
            raise APIError(f"{service}: превышен лимит запросов. Повторите позже.")

        response.raise_for_status()

        return response.json()

    except requests.Timeout as exc:
        raise APIError(f"{service}: превышено время ожидания.") from exc

    except ValueError as exc:
        raise APIError(f"{service}: некорректный JSON.") from exc

    except requests.RequestException as exc:
        raise APIError(f"{service}: ошибка запроса ({exc}).") from exc


class AeroplanesAPI(AbstractAPI):
    """Класс для получения данных из Nominatim и OpenSky Network."""

    def __init__(self) -> None:
        """Инициализировать клиент API."""

        self._next_request = 0.0

    def get_coordinates(self, country: str) -> Bounds:
        """Получить географические границы страны."""

        if not isinstance(country, str) or not country.strip():
            raise ValueError("Введите название страны.")

        return self._lookup(country.strip().casefold())

    @lru_cache(maxsize=256)
    def _lookup(self, country: str) -> Bounds:
        """Получить и кешировать координаты страны через Nominatim."""

        sleep(max(0.0, self._next_request - monotonic()))
        self._next_request = monotonic() + 1.0

        data = _request(
            NOMINATIM,
            {
                "country": country,
                "format": "jsonv2",
                "limit": "1",
                "featureType": "country",
            },
        )

        if data == []:
            raise CountryNotFoundError(f"Страна «{country}» не найдена.")

        if not isinstance(data, list) or not data or not isinstance(data[0], dict):
            raise APIError("Nominatim: неверный формат ответа.")

        box = data[0].get("boundingbox")

        if not isinstance(box, list) or len(box) != 4 or any(isinstance(v, bool) for v in box):
            raise APIError("Nominatim: неверный формат границ.")

        try:
            south, north, west, east = map(float, box)

        except (ValueError, TypeError, OverflowError) as exc:
            raise APIError("Nominatim: ошибка преобразования координат.") from exc

        if not (-90 <= south < north <= 90 and -180 <= west < east <= 180):
            raise APIError("Nominatim: недопустимые границы.")

        return south, north, west, east

    def get_aeroplanes(self, country: str) -> list[list[object]]:
        """Получить список самолётов через OpenSky Network."""

        south, north, west, east = self.get_coordinates(country)

        data = _request(
            OPENSKY,
            {
                "lamin": south,
                "lamax": north,
                "lomin": west,
                "lomax": east,
            },
        )

        if not isinstance(data, dict) or "states" not in data:
            raise APIError("OpenSky: отсутствует поле states.")

        states = data["states"]

        if states is None:
            return []

        if not isinstance(states, list) or any(not isinstance(row, list) or len(row) < 10 for row in states):
            raise APIError("OpenSky: неверный формат записей.")

        return states
