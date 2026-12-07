import sqlite3
from contextlib import closing
from datetime import datetime, timezone

from flask import Flask, request, jsonify

from src.database import DB_PATH, get_connection, init_db, seed_data
from src.state_machine import TicketStatus, transition, TransitionError
from src.email_service import EmailService, EmailServiceError


def create_app(db_path=DB_PATH, email_service=None):
    app = Flask(__name__)

    app.config["DB_PATH"] = db_path
    app.config["EMAIL_SERVICE"] = (
        email_service if email_service is not None else EmailService()
    )

    init_db(db_path)
    seed_data(db_path)

    @app.post("/tickets")
    def submit_ticket():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify(error="Request body must be a JSON object."), 400

        title = data.get("title")
        description = data.get("description")
        employee_id = data.get("employee_id")
        category_id = data.get("category_id")

        if (
            not isinstance(title, str)
            or not title.strip()
            or not isinstance(description, str)
            or not description.strip()
        ):
            return jsonify(
                error="Title and description must not be empty."
            ), 400

        if type(employee_id) is not int or employee_id <= 0:
            return jsonify(error="Invalid employee ID."), 400

        if type(category_id) is not int or category_id <= 0:
            return jsonify(error="Invalid category ID."), 400

        try:
            with closing(
                get_connection(app.config["DB_PATH"])
            ) as connection:
                with connection:
                    employee = connection.execute(
                        "SELECT * FROM employees WHERE id = ?",
                        (employee_id,)
                    ).fetchone()

                    if employee is None:
                        return jsonify(
                            error="Employee does not exist."
                        ), 400

                    category = connection.execute(
                        "SELECT * FROM categories WHERE id = ?",
                        (category_id,)
                    ).fetchone()

                    if category is None:
                        return jsonify(
                            error="Category does not exist."
                        ), 400

                    created_at = datetime.now(timezone.utc).isoformat()

                    cursor = connection.execute(
                        """
                        INSERT INTO tickets
                        (
                            employee_id,
                            category_id,
                            title,
                            description,
                            created_at,
                            status
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            employee_id,
                            category_id,
                            title.strip(),
                            description.strip(),
                            created_at,
                            TicketStatus.OPEN.value
                        )
                    )

                    ticket_id = cursor.lastrowid

                    ticket = dict(
                        connection.execute(
                            "SELECT * FROM tickets WHERE id = ?",
                            (ticket_id,)
                        ).fetchone()
                    )

        except sqlite3.Error:
            app.logger.exception("Ticket creation failed.")
            return jsonify(error="Could not save the ticket."), 500

        try:
            app.config["EMAIL_SERVICE"].send_notification(
                employee["email"],
                ticket_id,
                TicketStatus.OPEN.value
            )

        except EmailServiceError as error:
            ticket["warning"] = str(error)

        return jsonify(ticket), 201

    @app.post("/tickets/<int:ticket_id>/<event>")
    def change_ticket_state(ticket_id, event):
        if event not in ("assign", "resolve", "close"):
            return jsonify(error="Unknown ticket event."), 404

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify(error="Request body must be a JSON object."), 400

        actor_id = data.get("actor_id")
        resolution = data.get("resolution")

        if type(actor_id) is not int or actor_id <= 0:
            return jsonify(error="Invalid actor ID."), 400

        try:
            with closing(
                get_connection(app.config["DB_PATH"])
            ) as connection:
                with connection:
                    connection.execute("BEGIN IMMEDIATE")

                    ticket = connection.execute(
                        "SELECT * FROM tickets WHERE id = ?",
                        (ticket_id,)
                    ).fetchone()

                    if ticket is None:
                        return jsonify(error="Ticket does not exist."), 404

                    if event in ("assign", "resolve"):
                        actor = connection.execute(
                            "SELECT * FROM support_engineers WHERE id = ?",
                            (actor_id,)
                        ).fetchone()
                    else:
                        actor = connection.execute(
                            "SELECT * FROM employees WHERE id = ?",
                            (actor_id,)
                        ).fetchone()

                    if actor is None:
                        return jsonify(error="Actor does not exist."), 400

                    next_status = transition(
                        ticket, event, actor_id, resolution
                    )

                    if event == "assign":
                        connection.execute(
                            """
                            UPDATE tickets
                            SET support_engineer_id = ?
                            WHERE id = ?
                            """,
                            (actor_id, ticket_id)
                        )

                    if event == "resolve":
                        connection.execute(
                            """
                            INSERT INTO resolutions
                            (ticket_id, description, resolved_at)
                            VALUES (?, ?, ?)
                            """,
                            (
                                ticket_id,
                                resolution.strip(),
                                datetime.now(timezone.utc).isoformat()
                            )
                        )

                    connection.execute(
                        """
                        UPDATE tickets
                        SET status = ?
                        WHERE id = ?
                        """,
                        (next_status, ticket_id)
                    )

                    employee = connection.execute(
                        "SELECT * FROM employees WHERE id = ?",
                        (ticket["employee_id"],)
                    ).fetchone()

                    updated_ticket = dict(
                        connection.execute(
                            "SELECT * FROM tickets WHERE id = ?",
                            (ticket_id,)
                        ).fetchone()
                    )

        except TransitionError as error:
            return jsonify(error=str(error)), 409

        except sqlite3.Error:
            app.logger.exception("Ticket transition failed.")
            return jsonify(error="Could not update the ticket."), 500

        if event in ("resolve", "close"):
            try:
                app.config["EMAIL_SERVICE"].send_notification(
                    employee["email"],
                    ticket_id,
                    next_status
                )

            except EmailServiceError as error:
                updated_ticket["warning"] = str(error)

        return jsonify(updated_ticket), 200

    return app

if __name__ == "__main__":
    app = create_app()
    app.run(host="127.0.0.1", port=5000)
