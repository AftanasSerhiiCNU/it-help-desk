# Lab 5 — Build and check

## What was built

Реалізовано основний сценарій UC1 Submit Ticket системи IT Help Desk — від отримання HTTP-запиту до збереження заявки в базі даних SQLite, а також керування життєвим циклом Ticket.

| File | What it is | Model it follows |
|---|---|---|
| `src/api.py` | REST API, створення заявки, валідація, зміна станів та обробка альтернативних сценаріїв. | Lab 1 — Use Case Specification; Lab 3 — Sequence Diagram; Lab 4 — API container. |
| `src/database.py` | Підключення до SQLite, ініціалізація бази даних та створення демонстраційних записів. | Lab 2 — ERD; Lab 4 — ADR-001. |
| `src/schema.sql` | Структура таблиць, первинні та зовнішні ключі, обмеження цілісності. | Lab 2 — ERD and Mapping Table. |
| `src/state_machine.py` | Централізована таблиця переходів, перевірка умов та допустимості зміни станів. | Lab 2 — TicketStatus; Lab 3 — State Machine and State-event table. |
| `src/email_service.py` | Симуляція надсилання електронних повідомлень та помилок зовнішнього сервісу. | Lab 1 — EmailService; Lab 3 — Sequence Diagram; Lab 4 — External System. |
| `tests/test_state_machine.py` | Модульні тести дозволених і заборонених переходів та їхніх умов. | Lab 3 — State Machine and State-event table. |
| `tests/test_api.py` | Інтеграційні тести API, альтернативних сценаріїв, життєвого циклу та збереження даних. | Lab 1 — Use Case Specification; Lab 3 — Tests TC1–TC8. |
| `requirements.txt` | Залежності програмного застосунку. | Lab 4 — API container technology. |

## How to run it

Requirements:

- Python 3.14 (tested with Python 3.14.9).
- Flask 3.1.3.
- SQLite (provided by the Python sqlite3 module).
- unittest (Python standard library).

All commands must be executed from the repository root.

Create a virtual environment:

```powershell
python -m venv venv
```

Activate the virtual environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Initialize the database:

```powershell
python -m src.database
```

Start the application:

```powershell
python -m src.api
```

The application runs at http://127.0.0.1:5000.

The database and demonstration data are also initialized automatically when the application starts.

Run all automated tests:

```powershell
python -m unittest discover -s tests -v
```

### API endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/tickets` | Створення нової заявки. |
| POST | `/tickets/{id}/assign` | Призначення заявки інженеру. |
| POST | `/tickets/{id}/resolve` | Вирішення технічної проблеми. |
| POST | `/tickets/{id}/close` | Закриття заявки її власником. |

### Successful request — UC1 Submit Ticket

```powershell
$body = @{
    employee_id = 1
    category_id = 2
    title = "Software problem"
    description = "Application does not start"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:5000/tickets" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

HTTP status: **201 Created**

Actual response from the manual test:

```json
{
    "id": 1,
    "employee_id": 1,
    "support_engineer_id": null,
    "category_id": 2,
    "title": "Software problem",
    "description": "Application does not start",
    "created_at": "2026-12-07T17:30:11.774303+00:00",
    "status": "Open"
}
```

The ticket ID and creation date may differ on subsequent runs.

The ticket is stored in the SQLite database. EmailService simulates sending a notification:

```text
[EmailService] To: john@example.com
[EmailService] Ticket ID: 1
[EmailService] Status: Open
[EmailService] Message: Your ticket has been created.
```

### Refused request — Extension 3a

```powershell
$body = @{
    employee_id = 1
    category_id = 2
    title = "   "
    description = "Application does not start"
} | ConvertTo-Json

Invoke-RestMethod `
    -Uri "http://127.0.0.1:5000/tickets" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

HTTP status: **400 Bad Request**

Actual response:

```json
{
    "error": "Title and description must not be empty."
}
```

No new ticket is stored in the database.

### Automated test results

| Test category | Passed | Failed |
|---|---:|---:|
| State Machine | 11 | 0 |
| API integration | 17 | 0 |
| Total | 28 | 0 |

Actual test result:

```text
----------------------------------------------------------------------
Ran 28 tests in 2.078s

OK
```

All eight test scenarios TC1–TC8 from Lab 3 were implemented and passed successfully.

The simulated database failure and EmailService failure were also tested successfully.

### Database persistence and integrity

Після перезапуску застосунку перевірено збереження заявки та результату її вирішення.

| Check | Actual result |
|---|---|
| Number of tickets | 1 |
| Ticket status | Closed |
| Number of resolutions | 1 |
| Resolution description | Reinstalled the software |
| PRAGMA integrity_check | ok |
| PRAGMA foreign_key_check | [] |

Дані залишилися збереженими після перезапуску. Порушень цілісності бази даних та зовнішніх ключів не виявлено.

## The state machine in the code

Усі дозволені переходи визначено у словнику `TRANSITIONS`, а перевірку їхньої допустимості та умов централізовано у функції `transition()` у файлі [src/state_machine.py](../../src/state_machine.py).

```python
TRANSITIONS = {
    (TicketStatus.OPEN, "assign"): TicketStatus.IN_PROGRESS,
    (TicketStatus.IN_PROGRESS, "resolve"): TicketStatus.RESOLVED,
    (TicketStatus.RESOLVED, "close"): TicketStatus.CLOSED
}


def transition(ticket, event, actor_id, resolution=None):
    current_status = ticket["status"]
    next_status = TRANSITIONS.get((current_status, event))

    if next_status is None:
        raise TransitionError(
            f"Event '{event}' is not allowed in state '{current_status}'."
        )
```

The code above is an excerpt from the complete transition function.

Функція transition() також перевіряє умови переходів: відсутність призначеного інженера, відповідність виконавця призначеному інженеру, непорожній опис вирішення та належність заявки працівнику.

Зміна стану та пов'язаних даних виконується у транзакції SQLite у функції `change_ticket_state()` файлу `src/api.py`.

Для атомарного призначення інженера використовується `BEGIN IMMEDIATE`.

## Code against the models

Each row compares one thing in the models with the code. **Convergence** — the code is as designed.
**Divergence** — the code has something the models do not. **Absence** — the models have something the code does not.
Every difference has a decision: fix the code, fix the model, or accept it with a reason.

| # | In the models | In the code | Verdict | Decision |
|---|---|---|---|---|
| 1 | Lab 1 — UC1 Submit Ticket, steps 2–4 and 6: перевірка даних, збереження заявки та повернення результату. | `src/api.py`, `submit_ticket()`: POST /tickets, валідація, INSERT INTO tickets та відповідь 201. | Convergence | Keep. |
| 2 | Lab 1 — Extension 3a: назва та опис не можуть бути порожніми. | `src/api.py`, `submit_ticket()`: перевірка типів та strip(); відповідь 400. | Convergence | Keep. |
| 3 | Lab 1 — Extension 3b: категорія повинна існувати. | `src/api.py`, `submit_ticket()`: перевірка category_id та пошук запису в categories. | Convergence | Keep. |
| 4 | Lab 1 — Extension 4a: помилка бази даних не повинна призводити до створення заявки та надсилання повідомлення. | `src/api.py`, `submit_ticket()`: обробка sqlite3.Error та відповідь 500; `tests/test_api.py`, `test_database_error()`. | Convergence | Keep. |
| 5 | Lab 1 — Extension 5a: помилка EmailService не скасовує створення заявки. | `src/api.py`, `submit_ticket()`: виклик EmailService після завершення транзакції; відповідь 201 із warning. | Convergence | Keep. |
| 6 | Lab 2 — ERD: employees, support_engineers, categories, tickets, resolutions. | `src/schema.sql`: створено всі п'ять таблиць із відповідними назвами та атрибутами. | Convergence | Keep. |
| 7 | Lab 2 — ERD: зв'язки між Ticket, Employee, SupportEngineer, Category та Resolution. | `src/schema.sql`: FOREIGN KEY, NOT NULL та UNIQUE; `src/database.py`: PRAGMA foreign_keys = ON. | Convergence | Keep. |
| 8 | Lab 2 — TicketStatus: Open, InProgress, Resolved, Closed. | `src/state_machine.py`, `TicketStatus`; `src/schema.sql`: CHECK для поля status. | Convergence | Keep. |
| 9 | Lab 3 — State Machine and State-event table: три дозволені переходи та їхні умови. | `src/state_machine.py`, `TRANSITIONS` та `transition()`; `tests/test_state_machine.py`: перевірено всі 12 комбінацій станів і подій. | Convergence | Keep. |
| 10 | Lab 3 — Finding F1 та BR-4: атомарне призначення інженера. | `src/api.py`, `change_ticket_state()`: BEGIN IMMEDIATE; `tests/test_api.py`, `test_concurrent_assignment()`. | Convergence | Keep. |
| 11 | Lab 3 — переходи resolve та close: збереження результату вирішення, зміна статусу та повідомлення працівнику. | `src/api.py`, `change_ticket_state()`: INSERT INTO resolutions, UPDATE tickets та виклик EmailService після транзакції. | Convergence | Keep. |
| 12 | Lab 4 — API container: Python, Flask. | `src/api.py` та `requirements.txt`: реалізація REST API за допомогою Flask. | Convergence | Keep. |
| 13 | Lab 4 — Database container та ADR-001: SQLite. | `src/database.py` та `src/schema.sql`: файл SQLite, модуль sqlite3, транзакції та обмеження цілісності. | Convergence | Keep. |
| 14 | Lab 4 — WebApp container; Lab 3 — взаємодія Employee з WebApp. | Окремий WebApp не реалізовано. API викликається з PowerShell або Flask Test Client. | Absence | Accept. Для перевірки основного сценарію достатньо HTTP-запитів із термінала. |
| 15 | Lab 1 — передумова UC1: Employee авторизований у системі. | `src/api.py`: employee_id та actor_id передаються у JSON-запитах. Автентифікацію та сесії не реалізовано. | Absence | Accept. Для навчальної реалізації використовуються демонстраційні ідентифікатори. Перед реальним використанням необхідно реалізувати автентифікацію та авторизацію. |
| 16 | Lab 4 — зовнішній EmailService та взаємодія через SMTP. | `src/email_service.py`: надсилання повідомлень симулюється через виведення інформації в консоль. | Absence | Accept. Симуляції достатньо для перевірки основного сценарію та обробки помилок без налаштування поштового сервера. |
| 17 | Lab 1 — Use Cases Track Ticket та Browse Tickets. | У `src/api.py` відсутні окремі маршрути для перегляду заявок та їхніх списків. | Absence | Accept. Lab 5 вимагає реалізації основного Use Case, а не всіх сценаріїв системи. |
| 18 | Lab 1 — UC1 не містить окремого альтернативного сценарію для неіснуючого працівника. | `src/api.py`, `submit_ticket()`: додаткова перевірка employee_id та відповідь 400, якщо працівник не існує. | Divergence | Accept. Перевірка необхідна через використання ідентифікатора працівника замість справжньої автентифікації. |

**What the comparison showed.** Порівняння програмного коду з моделями лабораторних робіт №1–4 показало, що основний сценарій UC1 Submit Ticket, структура бази даних, життєвий цикл Ticket та основні бізнес-правила реалізовані відповідно до моделей і підтверджені автоматизованими тестами. Виявлені відмінності пов'язані переважно зі свідомим обмеженням обсягу навчальної реалізації: відсутністю повноцінного вебінтерфейсу, автентифікації, реального поштового сервісу та додаткових сценаріїв перегляду заявок. Усі відмінності проаналізовано та прийнято з відповідним обґрунтуванням.
