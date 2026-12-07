# Source code

Програмна реалізація системи IT Help Desk.

## Structure

| File | Description |
|---|---|
| `__init__.py` | Ініціалізація пакета Python. |
| `api.py` | REST API для створення заявок та керування їхнім життєвим циклом. |
| `database.py` | Підключення до SQLite, створення таблиць та демонстраційних записів. |
| `schema.sql` | SQL-схема бази даних відповідно до ERD. |
| `state_machine.py` | Централізована логіка переходів між станами Ticket. |
| `email_service.py` | Симуляція зовнішньої системи EmailService. |

## API endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tickets` | Створення заявки. |
| POST | `/tickets/{id}/assign` | Призначення заявки інженеру. |
| POST | `/tickets/{id}/resolve` | Вирішення заявки. |
| POST | `/tickets/{id}/close` | Закриття заявки. |

## Technologies

- Python 3.14.
- Flask 3.1.3.
- SQLite.

## Run

Виконувати з кореневої папки репозиторію:

```powershell
python -m src.api
```

База даних `help_desk.db` створюється автоматично та не зберігається в Git.

Детальна документація: [Lab 5 — Build and check](../docs/5-build/README.md).
