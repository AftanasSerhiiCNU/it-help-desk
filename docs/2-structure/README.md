# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR

    class Employee {
        name
        email
        department
    }

    class SupportEngineer {
        name
        email
        specialization
    }

    class Ticket {
        title
        description
        createdAt
        status : TicketStatus
    }

    class Category {
        name
        description
    }

    class Resolution {
        description
        resolvedAt
    }

    class TicketStatus {
        <<enumeration>>
        Open
        InProgress
        Resolved
        Closed
    }

    Employee "1" -- "0..*" Ticket : submits
    SupportEngineer "0..1" -- "0..*" Ticket : handles
    Category "1" -- "0..*" Ticket : classifies
    Ticket "1" -- "0..1" Resolution : has
    Ticket ..> TicketStatus
```

How to read it:

- Employee може подати будь-яку кількість Ticket; кожна Ticket належить рівно одному Employee.
- SupportEngineer може опрацьовувати будь-яку кількість Ticket; кожна Ticket може бути не призначена або призначена одному SupportEngineer.
- Category може містити будь-яку кількість Ticket; кожна Ticket належить рівно одній Category.
- Ticket може мати один Resolution або не мати його; кожен Resolution належить рівно одній Ticket.

A rule that the diagram cannot show: кожна нова Ticket повинна створюватися зі статусом Open (BR-2).


## ERD

```mermaid
erDiagram
    employees ||--o{ tickets : submits
    support_engineers |o--o{ tickets : handles
    categories ||--o{ tickets : classifies
    tickets ||--o| resolutions : has

    employees {
        integer id PK
        text name
        text email UK
        text department
    }

    support_engineers {
        integer id PK
        text name
        text email UK
        text specialization
    }

    categories {
        integer id PK
        text name
        text description
    }

    tickets {
        integer id PK
        integer employee_id FK
        integer support_engineer_id FK "nullable"
        integer category_id FK
        text title
        text description
        text created_at
        text status
    }

    resolutions {
        integer id PK
        integer ticket_id FK, UK "NOT NULL"
        text description
        text resolved_at
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| Class `Employee` | Table `employees` | Клас перетворюється на таблицю, назва записується у множині та нижньому регістрі. |
| Class `SupportEngineer` | Table `support_engineers` | Назва класу перетворюється на назву таблиці у форматі snake_case. |
| Class `Ticket` | Table `tickets` | Клас перетворюється на таблицю з первинним ключем. |
| Class `Category` | Table `categories` | Клас перетворюється на таблицю. |
| Class `Resolution` | Table `resolutions` | Клас перетворюється на таблицю. |
| `Employee "1" -- "0..*" Ticket` | `tickets.employee_id` FK | Зв'язок один до багатьох: зовнішній ключ розміщується на стороні багатьох. |
| `SupportEngineer "0..1" -- "0..*" Ticket` | `tickets.support_engineer_id` FK | Необов'язковий зв'язок: зовнішній ключ може містити NULL. |
| `Category "1" -- "0..*" Ticket` | `tickets.category_id` FK | Зв'язок один до багатьох: кожна заявка належить одній категорії. |
| `Ticket "1" -- "0..1" Resolution` | `resolutions.ticket_id` FK, UK | Необов'язковий зв'язок один до одного: зовнішній ключ має обмеження UNIQUE. |
| `TicketStatus` enumeration | `tickets.status` | Перелік станів зберігається як текстове поле з обмеженим набором допустимих значень. |
| Attribute `createdAt` | `tickets.created_at` | Назва атрибута перетворюється з camelCase у snake_case. |
| Attribute `resolvedAt` | `resolutions.resolved_at` | Назва атрибута перетворюється з camelCase у snake_case. |

**A rule the ERD cannot express — and where it will be enforced:**

- BR-1: Кожна заявка повинна містити непорожню назву та опис технічної проблеми. Це правило забезпечуватиметься перевіркою вхідних даних у програмному коді та обмеженнями CHECK у базі даних.
- BR-2: Кожна нова заявка створюється зі статусом Open. Це правило забезпечуватиметься програмним кодом під час створення заявки.
- Допустимі значення статусу заявки обмежуються переліком TicketStatus: Open, InProgress, Resolved, Closed. Це обмеження забезпечуватиметься за допомогою CHECK у базі даних.

