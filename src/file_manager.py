from abc import ABC, abstractmethod
from collections.abc import Iterable

from src.aeroplane import Aeroplane


class StorageError(Exception):
    """Ошибка чтения или записи данных хранилища."""


class FileManager(ABC):
    """Общий интерфейс хранилища самолётов."""

    @abstractmethod
    def add_aeroplane(self, plane: Aeroplane) -> None:
        """Добавить или обновить самолёт."""

    @abstractmethod
    def add_many(self, planes: Iterable[Aeroplane]) -> None:
        """Добавить или обновить несколько самолётов."""

    @abstractmethod
    def get_aeroplanes(self, country: str | None = None) -> list[Aeroplane]:
        """Получить все записи или отобрать их по стране регистрации."""

    @abstractmethod
    def delete_aeroplane(self, plane: Aeroplane) -> bool:
        """Удалить указанную запись и сообщить, найдена ли она."""
