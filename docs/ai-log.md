# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — 05.12.2026

| | |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | Requested a check of the created files and their content for correctness and compliance with requirements. |
| **What I accepted** | I accepted the items that, in my opinion, were better suited for the project's implementation and met the requirements. |
| **What I rejected, and why** | No examples available |

<!-- Copy the block above for Lab 2, Lab 3, Lab 4 and Lab 5. -->

## Lab 2 — 06.12.2026

| | |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | Requested assistance with reviewing project files for correctness and compliance with the laboratory requirements. |
| **What I accepted** | I accepted the items that, in my opinion, were better suited for the project's implementation and met the requirements. |
| **What I rejected, and why** | No suggestions were rejected |

<!-- Copy the block above for Lab 2, Lab 3, Lab 4 and Lab 5. -->

## Lab 3 — 06.12.2026

| | |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | Requested assistance with reviewing the sequence diagram, state machine, state-event table, findings, and test scenarios for correctness and compliance with the laboratory requirements. |
| **What I accepted** | Accepted the proposed sequence diagram, state transitions, guards, effects, business rules, and solutions to potential system behavior issues. Verified both diagrams using Mermaid Live Editor. |
| **What I rejected, and why** | No suggestions were rejected. |

## Lab 4 — 07.12.2026

| | |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | Requested assistance with reviewing the C4 architecture model, selecting container technologies, defining container responsibilities, and audit an architecture decision record. |
| **What I accepted** | The revised Structurizr DSL model, container technologies, relationships, and document ADR-001 regarding the use of SQLite have been accepted. |
| **What I rejected, and why** | No architectural suggestions were rejected. |

## Lab 5 — Build and check

Date: 07.12.2026

| Tool | What I asked | What I accepted | What I rejected, and why |
|---|---|---|---|
| ChatGPT | Help implement the SQLite database according to the ERD from Lab 2. | SQL schema, database initialization, foreign key constraints and demonstration data. | No suggestions rejected. |
| ChatGPT | Help implement the centralized State Machine according to Lab 3. | TicketStatus enumeration, TRANSITIONS dictionary, transition function and guard conditions. | No suggestions rejected. |
| ChatGPT | Help implement the REST API and UC1 Submit Ticket with alternative scenarios. | Flask application, request validation, SQLite transactions, HTTP responses and EmailService simulation. | The initial PowerShell verification command failed because of nested quotation marks. Interactive Python verification was used instead. |
| ChatGPT | Help implement ticket assignment, resolution and closure. | Centralized transition validation, BEGIN IMMEDIATE for atomic assignment and transactional updates. | No suggestions rejected. |
| ChatGPT | Help create automated tests for the application. | Unit and integration tests, temporary SQLite databases, simulated failures and concurrent assignment testing. | No suggestions rejected. |
| ChatGPT | Help compare the implementation with the models from Labs 1–4 and prepare the documentation. | Comparison table, documented differences, justified decisions, execution instructions and test results. | No suggestions rejected. |

The proposed implementation was executed and verified locally. All 28 automated tests passed successfully. Database persistence and integrity were also verified after restarting the application.
