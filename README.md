
# IT Help Desk

IT Help Desk — це система реєстрації та обробки заявок на технічну підтримку працівників організації.
Системою користуються працівники, які повідомляють про технічні проблеми, та інженери технічної підтримки, які займаються їх вирішенням.
Без централізованої системи працівники повідомляють про проблеми через електронну пошту, телефон або месенджери, через що заявки можуть губитися, а їхній статус залишається невідомим.
IT Help Desk забезпечує централізоване зберігання заявок, контроль їхнього опрацювання та інформування користувачів про зміни статусу.

| Characteristic | Value |
|---|---|
| **Author** | Serhii Aftanas, ІПЗ-31 |
| **Roles** | Employee, SupportEngineer |
| **Main use case** | Submit Ticket |
| **Entity with a life cycle** | Ticket: Open → InProgress → Resolved → Closed |
| **External system** | EmailService |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | one sequence diagram; one state machine with its state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | the code of the main use case, and the code compared with the models | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

| # | Rule |
|---|---|
| BR-1 | Кожна заявка повинна містити непорожню назву та опис технічної проблеми. |
| BR-2 | Кожна нова заявка створюється зі статусом Open. |
| BR-3 | Кожна заявка повинна належати рівно одній наявній категорії.
| BR-4 | Заявку у стані Open може призначити собі лише один інженер. Перевірка та призначення виконуються атомарно. |
| BR-5 | Вирішити заявку може лише призначений інженер, надавши непорожній опис вирішення проблеми. |
| BR-6 | Закрити заявку може лише її власник, якщо заявка перебуває у стані Resolved. |
| BR-7 | Заявка у стані Closed не може переходити до інших станів. |

## How to run

Для запуску проєкту необхідно встановити Python 3.14.

Створення віртуального середовища:

```powershell
python -m venv venv
```

Активація віртуального середовища:

```powershell
.\venv\Scripts\Activate.ps1
```

Встановлення залежностей:

```powershell
python -m pip install -r requirements.txt
```

Запуск застосунку:

```powershell
python -m src.api
```

REST API доступний за адресою http://127.0.0.1:5000.

База даних SQLite та демонстраційні записи створюються автоматично під час запуску застосунку.

## Testing

Запуск автоматизованих тестів:

```powershell
python -m unittest discover -s tests -v
```

Результати тестування:

- State Machine — 11/11.
- API integration — 17/17.
- Загальний результат — 28/28.

Детальна інструкція запуску, приклади HTTP-запитів, результати тестування та порівняння програмного коду з моделями наведені в [Lab 5 — Build and check](docs/5-build/README.md).
