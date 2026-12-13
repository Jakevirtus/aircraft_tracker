from unittest.mock import Mock, patch

import pytest
import requests

from src.api import NOMINATIM, OPENSKY, AeroplanesAPI
from src.exceptions import APIError, CountryNotFoundError

BOX = [
    {
        "boundingbox": ["36", "44", "-10", "4"],
    }
]


def response(data: object) -> Mock:
    """Создать имитацию успешного ответа API."""

    result = Mock(status_code=200)
    result.json.return_value = data

    return result


@patch("src.api.requests.get")
def test_search(get: Mock) -> None:
    """Проверить получение координат и информации о самолётах."""

    row = [
        "abc123",
        "TEST1",
        "Spain",
        0,
        0,
        1,
        40,
        7500,
        False,
        220,
    ] + [None] * 7

    get.side_effect = [
        response(BOX),
        response({"states": [row]}),
    ]

    api = AeroplanesAPI()

    assert api.get_coordinates(" Spain ") == (36, 44, -10, 4)
    assert api.get_aeroplanes("SPAIN") == [row]

    first, second = get.call_args_list

    assert first.args == (NOMINATIM,)
    assert first.kwargs["params"]["country"] == "spain"

    assert second.args == (OPENSKY,)
    assert second.kwargs["params"] == {
        "lamin": 36,
        "lamax": 44,
        "lomin": -10,
        "lomax": 4,
    }


@patch("src.api.requests.get")
def test_empty_country(get: Mock) -> None:
    """Проверить обработку пустого названия страны."""

    with pytest.raises(ValueError):
        AeroplanesAPI().get_aeroplanes("  ")

    get.assert_not_called()


@patch("src.api.requests.get")
def test_unknown_country(get: Mock) -> None:
    """Проверить обработку несуществующей страны."""

    get.return_value = response([])

    with pytest.raises(CountryNotFoundError):
        AeroplanesAPI().get_aeroplanes("Atlantis")

    get.assert_called_once()


@pytest.mark.parametrize(
    "data",
    [
        {},
        [{}],
        {"boundingbox": []},
        [{"boundingbox": [0, "x", 1, 2]}],
        [{"boundingbox": [0, 91, 1, 2]}],
    ],
)
@patch("src.api.requests.get")
def test_invalid_box(get: Mock, data: object) -> None:
    """Проверить обработку некорректных координат."""

    get.return_value = response(data)

    with pytest.raises(APIError):
        AeroplanesAPI().get_coordinates("Spain")


@pytest.mark.parametrize(
    "states",
    [
        None,
        [],
    ],
)
@patch("src.api.requests.get")
def test_no_planes(get: Mock, states: object) -> None:
    """Проверить ситуацию, когда самолёты отсутствуют."""

    get.side_effect = [
        response(BOX),
        response({"states": states}),
    ]

    assert AeroplanesAPI().get_aeroplanes("Spain") == []


@pytest.mark.parametrize(
    "data",
    [
        {},
        {"states": "error"},
        {"states": [[]]},
    ],
)
@patch("src.api.requests.get")
def test_invalid_states(get: Mock, data: object) -> None:
    """Проверить обработку некорректного ответа OpenSky."""

    get.side_effect = [
        response(BOX),
        response(data),
    ]

    with pytest.raises(APIError, match="OpenSky"):
        AeroplanesAPI().get_aeroplanes("Spain")


@pytest.mark.parametrize(
    "error",
    [
        requests.Timeout(),
        requests.ConnectionError(),
    ],
)
@patch("src.api.requests.get")
def test_network_error(get: Mock, error: Exception) -> None:
    """Проверить обработку сетевых ошибок."""

    get.side_effect = error

    with pytest.raises(APIError):
        AeroplanesAPI().get_coordinates("Spain")


@patch("src.api.requests.get")
def test_limit(get: Mock) -> None:
    """Проверить обработку превышения лимита запросов."""

    get.return_value.status_code = 429

    with pytest.raises(APIError, match="лимит"):
        AeroplanesAPI().get_coordinates("Spain")


@patch("src.api.requests.get")
def test_invalid_json(get: Mock) -> None:
    """Проверить обработку некорректного JSON."""

    get.return_value.json.side_effect = ValueError()

    with pytest.raises(APIError, match="JSON"):
        AeroplanesAPI().get_coordinates("Spain")
