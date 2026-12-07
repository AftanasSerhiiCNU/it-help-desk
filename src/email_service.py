class EmailServiceError(Exception):
    pass


class EmailService:
    def __init__(self, fail=False):
        self.fail = fail

    def send_notification(self, email, ticket_id, status):
        if self.fail:
            raise EmailServiceError("Email notification could not be sent.")

        messages = {
            "Open": "Your ticket has been created.",
            "Resolved": "Your ticket has been resolved.",
            "Closed": "Your ticket has been closed."
        }

        message = messages.get(status)

        if message is None:
            raise EmailServiceError(
                f"No notification defined for status '{status}'."
            )

        print(f"[EmailService] To: {email}")
        print(f"[EmailService] Ticket ID: {ticket_id}")
        print(f"[EmailService] Status: {status}")
        print(f"[EmailService] Message: {message}")

        return True
