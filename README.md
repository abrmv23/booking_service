# Лабораторная работа «Три бизнеса, один релиз»

## Вариант 2. «Переговорная на двоих»

Сервис бронирования двух переговорных коворкинга "Маяк" на один день.

Подготовил : Абрамов А.А. 25КНТ-1

## Требования

Для работы проекта требуется:

- Python == 3.12
- fastapi==0.168.5
- uvicorn==0.58.0
- httpx==0.28.1
- pytest==9.2.0
- ruff==0.17.8
- pydantic==2.14.4

## Установка и запуск

```bash
git clone https://github.com/abrmv23/booking_service.git
cd python_project
python3 -m venv .venv
.venv\Scripts\activate.bat  # Linux: source .venv/bin/activate 
pip install -r requirements-dev.txt
python3 -m uvicorn app:app
```
После запуска API доступно по адресу: http://127.0.0.1:8000

Интерактивная документация: http://127.0.0.1:8000/docs

Начальные данные берутся из файла `examples/config.json` (`{"rooms": ["A", "B"]}`), другой путь к файлу можно указать через переменную `APP_CONFIG`.

```bash
APP_CONFIG=/путь/к/config.json python -m uvicorn app:app
```

## Тесты и линтер

```bash
python -m pytest -q
ruff check .
```

## HTTP-запросы

**Создание запроса**

```http
POST /bookings { "id": "b1", "room": "A", "start": 10, "end": 12 }
```

**Ответ:**

Статус: `201`

```json 
{ "id": "b1" }
```

**Просмотр активных запросов**

```http
GET /state
```

**Ответ:**

Статус: `200`

```json 
{ "active_ids": ["b1"] }
```

**Удалить активный запрос**

```http
DELETE /bookings/b1
```

**Ответ:**

Статус: `204`

Бизнес-ошибки возвращаются телом `{"detail":"код_ошибки"}`:

| Код | HTTP | Когда |
| --- | --- | --- |
| `duplicate_id` | `409` | ID уже использовался в успешной брони, даже после отмены |
| `unknown_room` | `404` | Комнаты нет в начальных данных |
| `invalid_interval` | `422` | Нарушено условие `0 <= start < end <= 24` |
| `overlap` | `409` | Интервал пересекается с активной бронью в той же комнате |
| `not_active` | `404` | Отмена брони с несуществующим или неактивным ID |

Проверки при создании брони выполняются в порядке:
`duplicate_id` -> `unknown_room` -> `invalid_interval` -> `overlap`.
Отклонённый запрос не меняет состояние, а его ID остаётся свободным.

## Контрольный сценарий

1. `POST /bookings {"id":"b1","room":"A","start":10,"end":12}` -> `201 {"id":"b1"}`.
2. `POST /bookings {"id":"b2","room":"A","start":11,"end":12}` -> `409 {"detail":"overlap"}`.
3. `POST /bookings {"id":"b3","room":"A","start":12,"end":13}` -> `201 {"id":"b3"}`.
4. `POST /bookings {"id":"b4","room":"B","start":10,"end":12}` -> `201 {"id":"b4"}`.
5. `DELETE /bookings/b1` -> `204`.
6. `POST /bookings {"id":"b5","room":"A","start":10,"end":12}` -> `201 {"id":"b5"}`.
7. `GET /state` -> `200 {"active_ids":["b3","b4","b5"]}`.

## GitHub Actions

Workflow в `.github/workflows/ci.yml` запускается на push и pull_request,
ставит Python 3.12 и зависимости из `requirements-dev.txt`, затем выполняет
`python -m pytest -q` и `ruff check .`.

- [Неудачный запуск](https://github.com/abrmv23/booking_service/actions/runs/51980315082/job/160715028480)
- [Успешный запуск после исправления](https://github.com/abrmv23/booking_service/actions/runs/51983561833/job/160725360457)
