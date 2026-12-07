import sqlite3
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory
from contextlib import closing
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from src.api import create_app
from src.database import get_connection
from src.email_service import EmailService


class TestAPI(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.db_path = Path(self.temp_dir.name) / "test.db"

        self.app = create_app(db_path=self.db_path)
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

        self.valid_ticket = {
            "employee_id": 1,
            "category_id": 2,
            "title": "Software problem",
            "description": "Application does not start"
        }

    def count_rows(self, table):
        with closing(get_connection(self.db_path)) as connection:
            return connection.execute(
                f"SELECT COUNT(*) FROM {table}"
            ).fetchone()[0]

    def get_ticket(self, ticket_id):
        with closing(get_connection(self.db_path)) as connection:
            return dict(
                connection.execute(
                    "SELECT * FROM tickets WHERE id = ?",
                    (ticket_id,)
                ).fetchone()
            )

    def create_ticket(self):
        response = self.client.post(
            "/tickets", json=self.valid_ticket
        )

        self.assertEqual(response.status_code, 201)

        return response.get_json()["id"]

    def test_submit_ticket(self):
        response = self.client.post(
            "/tickets", json=self.valid_ticket
        )

        self.assertEqual(response.status_code, 201)

        data = response.get_json()

        self.assertEqual(data["status"], "Open")
        self.assertEqual(data["employee_id"], 1)
        self.assertEqual(data["category_id"], 2)
        self.assertIsNone(data["support_engineer_id"])
        self.assertEqual(self.count_rows("tickets"), 1)

        saved = self.get_ticket(data["id"])

        self.assertEqual(saved["title"], self.valid_ticket["title"])
        self.assertEqual(saved["status"], "Open")

    def test_submit_with_empty_title(self):
        data = dict(self.valid_ticket, title="   ")

        response = self.client.post("/tickets", json=data)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.count_rows("tickets"), 0)

    def test_submit_with_empty_description(self):
        data = dict(self.valid_ticket, description="   ")

        response = self.client.post("/tickets", json=data)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.count_rows("tickets"), 0)

    def test_submit_with_invalid_category(self):
        data = dict(self.valid_ticket, category_id=999)

        response = self.client.post("/tickets", json=data)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.count_rows("tickets"), 0)

    def test_submit_without_category(self):
        data = self.valid_ticket.copy()
        del data["category_id"]

        response = self.client.post("/tickets", json=data)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.count_rows("tickets"), 0)

    def test_submit_with_invalid_employee(self):
        data = dict(self.valid_ticket, employee_id=999)

        response = self.client.post("/tickets", json=data)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.count_rows("tickets"), 0)

    def test_database_error(self):
        with patch(
            "src.api.get_connection",
            side_effect=sqlite3.OperationalError(
                "Simulated database failure"
            )
        ):
            with patch.object(
                self.app.config["EMAIL_SERVICE"],
                "send_notification"
            ) as send_notification:
                response = self.client.post(
                    "/tickets", json=self.valid_ticket
                )

                send_notification.assert_not_called()

        self.assertEqual(response.status_code, 500)
        self.assertEqual(self.count_rows("tickets"), 0)

    def test_email_failure_keeps_ticket(self):
        self.app.config["EMAIL_SERVICE"] = EmailService(fail=True)

        response = self.client.post(
            "/tickets", json=self.valid_ticket
        )

        self.assertEqual(response.status_code, 201)
        self.assertIn("warning", response.get_json())
        self.assertEqual(self.count_rows("tickets"), 1)

        ticket_id = response.get_json()["id"]

        self.assertEqual(
            self.get_ticket(ticket_id)["status"], "Open"
        )

    def test_full_ticket_lifecycle(self):
        ticket_id = self.create_ticket()

        response = self.client.post(
            f"/tickets/{ticket_id}/assign",
            json={"actor_id": 1}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["status"], "InProgress"
        )
        self.assertEqual(
            response.get_json()["support_engineer_id"], 1
        )

        response = self.client.post(
            f"/tickets/{ticket_id}/resolve",
            json={
                "actor_id": 1,
                "resolution": "Reinstalled the software"
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["status"], "Resolved"
        )
        self.assertEqual(self.count_rows("resolutions"), 1)

        response = self.client.post(
            f"/tickets/{ticket_id}/close",
            json={"actor_id": 1}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json()["status"], "Closed"
        )
        self.assertEqual(
            self.get_ticket(ticket_id)["status"], "Closed"
        )

    def test_close_open_ticket(self):
        ticket_id = self.create_ticket()

        response = self.client.post(
            f"/tickets/{ticket_id}/close",
            json={"actor_id": 1}
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            self.get_ticket(ticket_id)["status"], "Open"
        )

    def test_repeated_assignment(self):
        ticket_id = self.create_ticket()

        self.client.post(
            f"/tickets/{ticket_id}/assign",
            json={"actor_id": 1}
        )

        response = self.client.post(
            f"/tickets/{ticket_id}/assign",
            json={"actor_id": 2}
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            self.get_ticket(ticket_id)["support_engineer_id"], 1
        )

    def test_resolve_by_another_engineer(self):
        ticket_id = self.create_ticket()

        self.client.post(
            f"/tickets/{ticket_id}/assign",
            json={"actor_id": 1}
        )

        response = self.client.post(
            f"/tickets/{ticket_id}/resolve",
            json={"actor_id": 2, "resolution": "Problem fixed"}
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.count_rows("resolutions"), 0)
        self.assertEqual(
            self.get_ticket(ticket_id)["status"], "InProgress"
        )

    def test_resolve_without_description(self):
        ticket_id = self.create_ticket()

        self.client.post(
            f"/tickets/{ticket_id}/assign",
            json={"actor_id": 1}
        )

        response = self.client.post(
            f"/tickets/{ticket_id}/resolve",
            json={"actor_id": 1, "resolution": "   "}
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(self.count_rows("resolutions"), 0)
        self.assertEqual(
            self.get_ticket(ticket_id)["status"], "InProgress"
        )

    def test_close_by_another_employee(self):
        ticket_id = self.create_ticket()

        self.client.post(
            f"/tickets/{ticket_id}/assign",
            json={"actor_id": 1}
        )

        self.client.post(
            f"/tickets/{ticket_id}/resolve",
            json={"actor_id": 1, "resolution": "Problem fixed"}
        )

        response = self.client.post(
            f"/tickets/{ticket_id}/close",
            json={"actor_id": 2}
        )

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            self.get_ticket(ticket_id)["status"], "Resolved"
        )

    def test_repeated_closure(self):
        ticket_id = self.create_ticket()

        self.client.post(
            f"/tickets/{ticket_id}/assign",
            json={"actor_id": 1}
        )

        self.client.post(
            f"/tickets/{ticket_id}/resolve",
            json={"actor_id": 1, "resolution": "Problem fixed"}
        )

        self.client.post(
            f"/tickets/{ticket_id}/close",
            json={"actor_id": 1}
        )

        with patch.object(
            self.app.config["EMAIL_SERVICE"],
            "send_notification"
        ) as send_notification:
            response = self.client.post(
                f"/tickets/{ticket_id}/close",
                json={"actor_id": 1}
            )

            send_notification.assert_not_called()

        self.assertEqual(response.status_code, 409)
        self.assertEqual(
            self.get_ticket(ticket_id)["status"], "Closed"
        )

    def test_concurrent_assignment(self):
        ticket_id = self.create_ticket()
        barrier = Barrier(2)

        def assign(engineer_id):
            with self.app.test_client() as client:
                barrier.wait(timeout=5)

                response = client.post(
                    f"/tickets/{ticket_id}/assign",
                    json={"actor_id": engineer_id}
                )

                return engineer_id, response.status_code

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(assign, [1, 2]))

        self.assertEqual(
            sorted(status for _, status in results),
            [200, 409]
        )

        winner = next(
            engineer_id
            for engineer_id, status in results
            if status == 200
        )

        ticket = self.get_ticket(ticket_id)

        self.assertEqual(ticket["status"], "InProgress")
        self.assertEqual(ticket["support_engineer_id"], winner)

    def test_persistence_after_restart(self):
        ticket_id = self.create_ticket()

        restarted_app = create_app(db_path=self.db_path)

        self.assertEqual(
            restarted_app.config["DB_PATH"], self.db_path
        )

        saved = self.get_ticket(ticket_id)

        self.assertEqual(saved["status"], "Open")
        self.assertEqual(saved["title"], self.valid_ticket["title"])
        self.assertEqual(self.count_rows("tickets"), 1)


if __name__ == "__main__":
    unittest.main()
