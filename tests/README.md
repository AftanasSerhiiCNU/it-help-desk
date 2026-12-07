# Tests

Автоматизоване тестування системи IT Help Desk за допомогою стандартного модуля unittest.

## Test files

| File | Type | Number of tests |
|---|---|---:|
| `test_state_machine.py` | Unit Testing | 11 |
| `test_api.py` | Integration Testing | 17 |
| Total | | 28 |

## Test coverage

- Основний сценарій UC1 Submit Ticket.
- Альтернативні сценарії 3a, 3b, 4a та 5a.
- Усі 12 комбінацій State-event table.
- Бізнес-правила BR-1 — BR-7.
- Тестові сценарії TC1 — TC8 з Lab 3.
- Одночасне призначення заявки двома інженерами.
- Збереження даних після повторної ініціалізації застосунку.
- Обробка помилок Database та EmailService.

## Run tests

Виконувати з кореневої папки репозиторію:

```powershell
python -m unittest discover -s tests -v
```

## Results

```text
----------------------------------------------------------------------
Ran 28 tests in 2.078s

OK
```

Усі 28 автоматизованих тестів пройшли успішно.

Для інтеграційного тестування використовуються окремі тимчасові бази даних SQLite, які автоматично видаляються після завершення тестів. Основна база даних застосунку не змінюється.

Детальні результати: [Lab 5 — Build and check](../docs/5-build/README.md).
