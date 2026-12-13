import json
from collections.abc import Iterable
from dataclasses import asdict
from pathlib import Path
from tempfile import NamedTemporaryFile

from src.aeroplane import Aeroplane
from src.file_manager import FileManager, StorageError

DEFAULT_PATH = Path(__file__).resolve().parents[1] / "data" / "aeroplanes.json"


class JSONSaver(FileManager):
    """Хранилище последних известных данных о самолётах."""

    def __init__(self, path: str | Path = DEFAULT_PATH) -> None:
        """Инициализировать хранилище и установить путь к файлу."""

        self._path = Path(path)

    def _read(self) -> list[Aeroplane]:
        """Прочитать JSON-файл и преобразовать записи в объекты самолётов."""

        try:
            data = json.loads(self._path.read_text(encoding="utf-8"))

            if not isinstance(data, list):
                raise ValueError("Ожидался список самолётов.")

            return [Aeroplane(**item) for item in data]

        except FileNotFoundError:
            return []

        except (OSError, ValueError, TypeError, OverflowError) as exc:
            raise StorageError(f"Не удалось прочитать {self._path}: {exc}") from exc

    def _write(self, planes: Iterable[Aeroplane]) -> None:
        """Заменить исходный файл только после успешной записи временного."""

        temp: Path | None = None

        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)

            with NamedTemporaryFile(
                "w",
                dir=self._path.parent,
                encoding="utf-8",
                delete=False,
            ) as file:
                temp = Path(file.name)

                json.dump(
                    [asdict(p) for p in planes],
                    file,
                    ensure_ascii=False,
                    indent=2,
                    allow_nan=False,
                )

            temp.replace(self._path)

        except (OSError, ValueError, TypeError) as exc:
            raise StorageError(f"Не удалось сохранить {self._path}: {exc}") from exc

        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)

    def add_aeroplane(self, plane: Aeroplane) -> None:
        """Добавить один самолёт в JSON-хранилище."""

        self.add_many([plane])

    def add_many(self, planes: Iterable[Aeroplane]) -> None:
        """Обновить записи по ICAO24 за одну операцию записи."""

        records = {p.icao24 or p: p for p in self._read()}

        for plane in planes:
            records[plane.icao24 or plane] = plane

        self._write(records.values())

    def get_aeroplanes(self, country: str | None = None) -> list[Aeroplane]:
        """Получить все самолёты или отфильтровать их по стране регистрации."""

        if country is None:
            return self._read()

        if not country.strip():
            raise ValueError("Введите страну регистрации.")

        name = country.strip().casefold()

        return [p for p in self._read() if p.country.casefold() == name]

    def delete_aeroplane(self, plane: Aeroplane) -> bool:
        """Удалить указанную запись самолёта из JSON-хранилища."""

        records = self._read()

        if plane not in records:
            return False

        records.remove(plane)

        self._write(records)

        return True
