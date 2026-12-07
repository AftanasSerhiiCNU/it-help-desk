import unittest

from src.state_machine import transition, TransitionError


class TestStateMachine(unittest.TestCase):

    def setUp(self):
        self.ticket = {
            "status": "Open",
            "employee_id": 1,
            "support_engineer_id": None
        }

    def test_assign_open_ticket(self):
        result = transition(self.ticket, "assign", 1)
        self.assertEqual(result, "InProgress")

    def test_close_open_ticket(self):
        with self.assertRaises(TransitionError):
            transition(self.ticket, "close", 1)

    def test_assign_already_assigned_ticket(self):
        self.ticket["status"] = "InProgress"
        self.ticket["support_engineer_id"] = 1

        with self.assertRaises(TransitionError):
            transition(self.ticket, "assign", 2)

    def test_assign_guard(self):
        self.ticket["support_engineer_id"] = 1

        with self.assertRaises(TransitionError):
            transition(self.ticket, "assign", 2)

    def test_resolve_assigned_ticket(self):
        self.ticket["status"] = "InProgress"
        self.ticket["support_engineer_id"] = 1

        result = transition(
            self.ticket, "resolve", 1, "Problem fixed"
        )

        self.assertEqual(result, "Resolved")

    def test_resolve_by_another_engineer(self):
        self.ticket["status"] = "InProgress"
        self.ticket["support_engineer_id"] = 1

        with self.assertRaises(TransitionError):
            transition(
                self.ticket, "resolve", 2, "Problem fixed"
            )

    def test_resolve_with_empty_description(self):
        self.ticket["status"] = "InProgress"
        self.ticket["support_engineer_id"] = 1

        with self.assertRaises(TransitionError):
            transition(self.ticket, "resolve", 1, "   ")

    def test_close_resolved_ticket(self):
        self.ticket["status"] = "Resolved"

        result = transition(self.ticket, "close", 1)

        self.assertEqual(result, "Closed")

    def test_close_by_another_employee(self):
        self.ticket["status"] = "Resolved"

        with self.assertRaises(TransitionError):
            transition(self.ticket, "close", 2)

    def test_closed_ticket_rejects_all_events(self):
        self.ticket["status"] = "Closed"

        for event in ("assign", "resolve", "close"):
            with self.subTest(event=event):
                with self.assertRaises(TransitionError):
                    transition(
                        self.ticket, event, 1, "Problem fixed"
                    )

    def test_state_event_table(self):
        allowed = {
            ("Open", "assign"): "InProgress",
            ("InProgress", "resolve"): "Resolved",
            ("Resolved", "close"): "Closed"
        }

        for status in ("Open", "InProgress", "Resolved", "Closed"):
            for event in ("assign", "resolve", "close"):
                with self.subTest(status=status, event=event):
                    ticket = {
                        "status": status,
                        "employee_id": 1,
                        "support_engineer_id": (
                            None if status == "Open" else 1
                        )
                    }

                    expected = allowed.get((status, event))

                    if expected is None:
                        with self.assertRaises(TransitionError):
                            transition(
                                ticket, event, 1, "Problem fixed"
                            )
                    else:
                        self.assertEqual(
                            transition(
                                ticket, event, 1, "Problem fixed"
                            ),
                            expected
                        )


if __name__ == "__main__":
    unittest.main()
