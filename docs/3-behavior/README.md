# Lab 3 — Behavior

## Sequence diagram: UC1 Submit Ticket

```mermaid
sequenceDiagram
    actor E as Employee
    participant W as WebApp
    participant A as API
    participant D as Database
    participant M as EmailService

    E->>W: Initiate Submit Ticket
    W-->>E: Request ticket details
    E->>W: Submit title, description and category
    W->>A: POST /tickets

    alt Title or description is empty or whitespace-only
        A-->>W: 400 Bad Request
        W-->>E: Show validation error
    else Title and description are valid
        A->>D: Find Category
        D-->>A: Category or not found

        alt Category is missing or does not exist
            A-->>W: 400 Bad Request
            W-->>E: Show category error
        else Category exists
            A->>D: Insert Ticket with Employee, Category and status Open
            D-->>A: Created Ticket or database error

            alt Database error
                A-->>W: 500 Internal Server Error
                W-->>E: Show ticket creation error
            else Ticket saved
                A->>M: Send creation notification
                M-->>A: Sent or failed

                alt Email sent
                    A-->>W: 201 Created, Ticket
                    W-->>E: Show Ticket ID and status
                else Email failed
                    A-->>W: 201 Created, Ticket and warning
                    W-->>E: Show Ticket ID, status and warning
                end
            end
        end
    end
```

How it follows the use case:

| Use case | In the diagram |
|---|---|
| Step 1 | Employee ініціює подання заявки через WebApp. |
| Step 2 | Employee надає назву, опис та категорію; WebApp надсилає POST /tickets до API. |
| Step 3 | API перевіряє назву та опис, після чого перевіряє існування Category у Database. |
| Step 4 | API зберігає Ticket зі статусом Open у Database. |
| Step 5 | API звертається до EmailService для надсилання повідомлення. |
| Step 6 | API повертає 201 Created, а WebApp відображає ідентифікатор та статус заявки. |
| Extension 3a | Гілка alt Title or description is empty or whitespace-only: повертається 400 Bad Request. |
| Extension 3b | Гілка alt Category is missing or does not exist: повертається 400 Bad Request. |
| Extension 4a | Гілка alt Database error: повертається 500 Internal Server Error. |
| Extension 5a | Гілка else Email failed: повертається 201 Created із заявкою та попередженням. |

## State machine: Ticket

```mermaid
stateDiagram-v2
    direction TB

    [*] --> Open : submit / notify employee
    Open --> InProgress : assign [engineer not assigned] / atomically assign engineer
    InProgress --> Resolved : resolve [assigned engineer and valid resolution] / save Resolution and notify employee
    Resolved --> Closed : close [ticket owner] / notify employee
    Closed --> [*]
```

The states are the values of the enumeration in the [class diagram](../2-structure/README.md).

How to read it:

- Ticket створюється зі статусом Open після успішного виконання submit.
- Open переходить у InProgress після призначення SupportEngineer, якщо заявка ще не має призначеного інженера.
- InProgress переходить у Resolved, якщо призначений інженер надав непорожній опис вирішення проблеми. Система зберігає Resolution.
- Resolved переходить у Closed після підтвердження власником заявки.
- Closed є кінцевим станом заявки.

Надсилання електронного повідомлення є допоміжною операцією. Помилка EmailService не скасовує успішно збережену зміну стану.

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the user gets an
error, nothing changes), **ignore** (nothing changes, no error) or **n/a** (the event cannot occur in this state).
No cell stays empty.

| State \ Event | assign | resolve | close |
|---|---|---|---|
| **Open** | → InProgress, якщо інженера ще не призначено; інакше reject | reject | reject |
| **InProgress** | reject | → Resolved, якщо дію виконує призначений інженер і опис вирішення непорожній; інакше reject | reject |
| **Resolved** | reject | reject | → Closed, якщо дію виконує власник заявки; інакше reject |
| **Closed** | reject | reject | reject |

Подія submit не включена до таблиці, оскільки вона створює нову заявку Ticket, а не змінює стан уже наявної заявки.

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | Open × assign | Два інженери можуть одночасно спробувати призначити собі одну заявку, що може спричинити перезапис призначення. | Перевірка та призначення інженера повинні виконуватися атомарно. У State Machine уточнено ефект переходу assign: atomically assign engineer. |
| **F2** | InProgress × resolve | Інженер може спробувати вирішити заявку, призначену іншому інженеру. | Зберегти умову assigned engineer and valid resolution. Якщо умова не виконується, операція відхиляється. |
| **F3** | InProgress × close | Працівник може спробувати закрити заявку до вирішення технічної проблеми. | Відхиляти операцію close для стану InProgress. Закриття дозволено лише зі стану Resolved. |
| **F4** | Closed × close | Повторний запит на закриття може призвести до повторного надсилання електронного повідомлення. | Відхиляти повторне закриття. Стан Closed не має дозволених переходів до інших станів. |

## Tests that follow from the model (optional now — you automate at least one in Lab 5)

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | submit → assign → resolve → close | Closed | The main path |
| TC2 | submit → close | reject, Open | Closing an unresolved ticket |
| TC3 | submit → assign → assign | reject, InProgress | Repeated assignment, BR-4 |
| TC4 | submit → assign → resolve by another engineer | reject, InProgress | Assigned engineer guard, BR-5 |
| TC5 | submit → assign → resolve with empty description | reject, InProgress | Valid resolution guard, BR-5 |
| TC6 | submit → assign → resolve → close by another employee | reject, Resolved | Ticket owner guard, BR-6 |
| TC7 | submit → assign → resolve → close → close | reject, Closed | Repeated closure, BR-7 |
| TC8 | submit → two concurrent assign requests | One assignment succeeds, the other is rejected; InProgress | Atomic assignment, F1 |
