# Aircraft Tracker

![Python](https://img.shields.io/badge/Python-3.13-blue)
![Poetry](https://img.shields.io/badge/Poetry-2.x-blueviolet)
![Code style](https://img.shields.io/badge/Code%20style-Black-black)

Консольное приложение на Python для поиска самолётов в районе выбранной страны.
Оно получает границы через Nominatim, загружает данные OpenSky Network
и сохраняет последние известные сведения о каждом самолёте в JSON.

## Установка и запуск

Понадобятся Python 3.13, Poetry 2.x и Git. Для загрузки новых данных нужен интернет.

```bash
git clone --branch feature/aircraft_tracker https://github.com/Jakevirtus/aircraft_tracker.git
cd aircraft_tracker
poetry install
poetry run python main.py
```

## Меню

```text
1. Загрузить данные по стране
2. Показать текущий список
3. Топ по высоте
4. Топ по скорости
5. Фильтр по странам регистрации
6. Фильтр по высоте
7. Просмотреть сохранённые записи
8. Удалить запись из хранилища
9. Обновить данные текущей страны
0. Выход
```

## Пример работы

1. Выберите `1` и введите `Spain`, чтобы загрузить самолёты в районе Испании.
2. Выберите `3` и введите `5`, чтобы увидеть пять самолётов с наибольшей известной высотой.
3. Выберите `5` и введите `France, United States`, чтобы отобрать самолёты по стране регистрации.
4. Выберите `6` и по очереди введите `5000` и `10000`. Обе границы входят в диапазон.

Каждый фильтр применяется к полному списку последней успешной загрузки.
Названия стран регистрации вводятся на английском языке, регистр не важен.
В топ попадают только записи с известным значением выбранного параметра.
Результаты выводятся по 20 строк. Нажмите Enter для продолжения или `0` для возврата в меню.

## Данные и ограничения

| Поле | Значение |
|---|---|
| `icao24` | Идентификатор самолёта |
| `callsign` | Позывной |
| `country` | Страна регистрации |
| `altitude` | Барометрическая высота в метрах |
| `speed` | Путевая скорость в м/с |

Поиск охватывает прямоугольник вокруг страны, поэтому в результатах могут
встречаться самолёты над соседними территориями. Страна регистрации
может отличаться от страны поиска. Пропущенные измерения выводятся как «нет данных».

Файл `data/aeroplanes.json` создаётся при первом сохранении непустого списка.
При совпадении ICAO24 запись обновляется. Самолёты, которые не попали
в новый ответ, остаются в файле. Сохранённые данные можно просматривать без интернета.

Удаление требует подтверждения словом `да` и затрагивает только хранилище.
Если самолёт снова попадёт в ответ API, программа сохранит его повторно.

## Архитектура

| Модуль | Назначение |
|---|---|
| `main.py` | Запуск приложения и консольное меню |
| `src/api.py` | Интерфейс AbstractAPI и клиент AeroplanesAPI на базе Requests |
| `src/aeroplane.py` | Модель Aeroplane, проверка данных и сравнение самолётов |
| `src/file_manager.py` | Интерфейс FileManager и исключение StorageError |
| `src/json_saver.py` | Чтение JSON и сохранение через временный файл |
| `src/utils.py` | Фильтрация, сортировка и выбор топ-N |
| `src/exceptions.py` | Исключения внешних API |

Функция `user_interaction()` создаёт `AeroplanesAPI` и `JSONSaver` и передаёт их
в `run_menu(api, storage)`. Меню работает через интерфейсы `AbstractAPI` и `FileManager`.
Для подключения другого хранилища реализуйте методы `add_aeroplane()`,
`add_many()`, `get_aeroplanes()` и `delete_aeroplane()` и передайте экземпляр в `run_menu()`.

## Тестирование и качество кода

```bash
poetry check
poetry run black --check src tests main.py
poetry run isort --check-only src tests main.py
poetry run flake8 src tests main.py
poetry run mypy src tests main.py
poetry run pytest --cov=src --cov=main --cov-report=term-missing
```

На коммите `d14865e` прошли 76 тестов. Покрытие строк составило 100% (314 из 314).
Минимальный порог проекта составляет 70%. Тесты имитируют HTTP-запросы
и используют временные файлы для проверки хранилища.

Для создания отчёта `htmlcov/index.html` выполните команду

```bash
poetry run pytest --cov=src --cov=main --cov-report=html
```

## Источники данных

- [OpenSky Network REST API](https://openskynetwork.github.io/opensky-api/rest.html)
- [Nominatim Search API](https://nominatim.org/release-docs/develop/api/Search/)
- [Правила использования Nominatim](https://operations.osmfoundation.org/policies/nominatim/)
- Географические данные © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)

Клиент кеширует координаты стран и выдерживает интервал не менее одной секунды
между запросами к Nominatim в рамках одного экземпляра приложения.

## Автор

Александр Лебедев · [Jakevirtus](https://github.com/Jakevirtus)
