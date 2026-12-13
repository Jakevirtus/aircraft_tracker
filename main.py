from src.aeroplane import Aeroplane
from src.api import AbstractAPI, AeroplanesAPI
from src.exceptions import APIError
from src.file_manager import FileManager, StorageError
from src.json_saver import JSONSaver
from src.utils import filter_aeroplanes, get_aeroplanes_by_altitude, get_top_aeroplanes, sort_aeroplanes

MENU = """
1. Загрузить данные по стране
2. Показать текущий список
3. Топ по высоте
4. Топ по скорости
5. Фильтр по странам регистрации
6. Фильтр по высоте
7. Просмотреть сохранённые записи
8. Удалить запись из хранилища
9. Обновить данные текущей страны
0. Выход"""


def positive_int(prompt: str) -> int:
    """Получить положительное целое число от пользователя."""

    try:
        number = int(input(prompt))
    except ValueError:
        number = 0

    if number <= 0:
        raise ValueError("Введите целое число больше нуля.")

    return number


def measurement(value: float | None, unit: str) -> str:
    """Подготовить числовое значение с единицей измерения."""

    return "нет данных" if value is None else f"{value:.2f} {unit}"


def show(planes: list[Aeroplane]) -> None:
    """Вывести информацию о самолётах с постраничной навигацией."""

    print(f"Всего записей: {len(planes)}")

    for i, p in enumerate(planes, 1):
        if i > 1 and (i - 1) % 20 == 0:
            if input("Enter — дальше, 0 — остановить вывод: ").strip() == "0":
                break

        print(
            f"{i}. {p.callsign or 'Без позывного'} | ICAO24 {p.icao24 or '—'} | {p.country} | "
            f"{measurement(p.altitude, 'м')} | {measurement(p.speed, 'м/с')}"
        )


def select_planes(choice: str, planes: list[Aeroplane]) -> list[Aeroplane]:
    """Применить выбранный пользователем способ обработки данных."""

    if choice == "3":
        return get_top_aeroplanes(
            planes,
            positive_int("Сколько самолётов показать? "),
        )

    if choice == "4":
        n = positive_int("Сколько самолётов показать? ")

        return sort_aeroplanes(
            (p for p in planes if p.speed is not None),
            "speed",
        )[:n]

    if choice == "5":
        return filter_aeroplanes(
            planes,
            input("Страны через запятую (France, United States): "),
        )

    if choice == "6":
        try:
            low = float(input("Высота от, м: ").replace(",", "."))
            high = float(input("Высота до, м: ").replace(",", "."))

        except ValueError as exc:
            raise ValueError("Введите высоту числом.") from exc

        return get_aeroplanes_by_altitude(planes, low, high)

    return planes


def archive(storage: FileManager, delete: bool) -> None:
    """Просмотреть сохранённые записи или удалить выбранный самолёт."""

    records = storage.get_aeroplanes()

    show(records)

    if not delete or not records:
        return

    number = positive_int("Номер записи для удаления: ")

    if number > len(records):
        raise ValueError("Такой записи нет.")

    plane = records[number - 1]

    show([plane])

    if input("Удалить эту запись из хранилища? (да/нет): ").strip().casefold() == "да":
        print("Запись удалена." if storage.delete_aeroplane(plane) else "Запись уже изменилась.")


def load(
    api: AbstractAPI,
    storage: FileManager,
    country: str,
) -> list[Aeroplane]:
    """Загрузить информацию о самолётах и передать её в хранилище."""

    planes = Aeroplane.cast_to_object_list(api.get_aeroplanes(country))

    print(f"Получено самолётов: {len(planes)}")

    if planes:
        try:
            storage.add_many(planes)

        except StorageError as exc:
            print(f"Данные доступны только в текущем списке. {exc}")

    return planes


def menu_choice(country: str, count: int) -> str:
    """Показать главное меню и получить выбор пользователя."""

    print(MENU)

    print(f"Текущий запрос: {country or 'нет'} | Самолётов: {count}")

    choice = input("Выберите пункт: ").strip()

    if choice not in tuple("0123456789"):
        raise ValueError("Нет такого пункта.")

    return choice


def user_interaction() -> None:
    """Организовать взаимодействие пользователя с программой."""

    run_menu(AeroplanesAPI(), JSONSaver())


def run_menu(api: AbstractAPI, storage: FileManager) -> None:
    """Запустить меню с переданными источником данных и хранилищем."""

    country = ""
    planes: list[Aeroplane] = []

    print("Aircraft Tracker | OpenSky Network | © OpenStreetMap contributors")

    while True:
        try:
            choice = menu_choice(country, len(planes))

            if choice == "0":
                return

            if choice in ("7", "8"):
                archive(storage, choice == "8")

            elif choice == "1":
                name = input("Страна поиска (например, Spain): ").strip()

                planes = load(api, storage, name)
                country = name

            elif not country:
                print("Сначала выберите пункт 1.")

            elif choice == "9":
                planes = load(api, storage, country)

            else:
                show(select_planes(choice, planes))

        except (APIError, StorageError, ValueError) as exc:
            print(f"Ошибка: {exc}")

        except (EOFError, KeyboardInterrupt):
            print("\nРабота завершена.")
            return


if __name__ == "__main__":
    user_interaction()
