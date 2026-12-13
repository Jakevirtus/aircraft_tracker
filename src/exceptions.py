class APIError(Exception):
    """Ошибка запроса или некорректный ответ сервиса."""


class CountryNotFoundError(APIError):
    """По запросу не найдено ни одной страны."""
