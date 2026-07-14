# Feed Parser API

Учебный сервис для обработки фидов туроператоров в форматах CSV и XML.
Программа приводит записи к одному формату, проверяет данные, удаляет дубликаты
по `offer_id` и создает отчеты.

## Как проходит обработка

1. Пользователь загружает один CSV- или XML-файл.
2. `parser.py` читает файл и превращает каждую запись в словарь Python.
3. `normalizer.py` убирает пробелы и преобразует числовые поля:
   количество — в `int`, цену — в `float`.
4. `validator.py` проверяет обязательные поля и допустимые значения.
5. Валидная запись превращается в Pydantic-объект `Offer` — единый DTO.
6. `duplicate_checker.py` оставляет только первую запись с каждым `offer_id`.
7. `report_writer.py` сохраняет валидные, отклоненные записи и общую статистику.

## Структура

| Путь | Назначение |
| --- | --- |
| `src/main.py` | FastAPI-сервер и общая последовательность обработки |
| `src/parser.py` | Универсальный парсер CSV и XML |
| `src/normalizer.py` | Очистка значений и преобразование типов |
| `src/validator.py` | Проверка обязательных полей и бизнес-правил |
| `src/models.py` | Pydantic-модели `Offer`, `UploadResponse`, `ProcessResult` |
| `src/duplicate_checker.py` | Поиск дубликатов строго по `offer_id` |
| `src/report_writer.py` | Запись трех видов отчетов |
| `tests/` | Автоматические тесты всех основных частей |
| `data/` | Небольшие примеры входных CSV и XML |
| `generate_test_data.py` | Генератор больших файлов по 50 000 записей |
| `uploads/` | Загруженные через API файлы |
| `output/` | Результаты обработки |

## Единый DTO Offer

Каждая валидная запись после проверки имеет одинаковые поля:

`source`, `operator`, `offer_id`, `hotel_code`, `hotel_name`, `stars`,
`country`, `region`, `checkin`, `nights`, `board`, `adults`,
`children`, `price`, `currency`.

## Запуск на Windows

В PowerShell из корня проекта:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
uvicorn src.main:app --reload
```

После запуска открыть [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

Порядок действий в Swagger:

1. `POST /upload` — загрузить один файл и скопировать полученный `file_id`.
2. `POST /process/{file_id}` — обработать этот файл.
3. `GET /result/{file_id}` — посмотреть итоговую статистику.
4. `GET /download/{file_type}/{file_id}` — скачать `valid`, `rejected` или
   `summary`.

## Запуск через Docker

```powershell
docker compose up --build
```

Swagger будет доступен по адресу [http://localhost:8000/docs](http://localhost:8000/docs).
Папки `uploads` и `output` подключены как тома, поэтому файлы сохраняются
на компьютере и после остановки контейнера.

## Тесты и покрытие

```powershell
pytest
```

В `pytest.ini` установлен минимальный порог покрытия 70%. Текущая проверка:
25 успешно пройденных тестов и около 88% покрытия папки `src`.

## Генерация больших файлов

```powershell
python generate_test_data.py
```

Команда создаст в `data` отдельные CSV и XML по 50 000 предложений.

## Создаваемые отчеты

- `valid_offers_<file_id>_<имя>.json` — валидные уникальные DTO.
- `rejected_offers_<file_id>_<имя>.csv` — ошибки и дубликаты с причиной.
- `summary_<file_id>_<имя>.json` — количество прочитанных, валидных,
  отклоненных записей и дубликатов.

Подробный разбор исправлений и готовый рассказ для защиты находятся в
`PROJECT_GUIDE.md`.
