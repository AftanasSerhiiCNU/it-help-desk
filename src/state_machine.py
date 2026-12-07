from enum import StrEnum


class TicketStatus(StrEnum):
    OPEN = "Open"
    IN_PROGRESS = "InProgress"
    RESOLVED = "Resolved"
    CLOSED = "Closed"


class TransitionError(ValueError):
    pass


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

    if event == "assign" and ticket["support_engineer_id"] is not None:
        raise TransitionError("Ticket already has an assigned engineer.")

    if event == "resolve":
        if ticket["support_engineer_id"] != actor_id:
            raise TransitionError("Only the assigned engineer can resolve the ticket.")

        if not isinstance(resolution, str) or not resolution.strip():
            raise TransitionError("Resolution description must not be empty.")

    if event == "close" and ticket["employee_id"] != actor_id:
        raise TransitionError("Only the ticket owner can close the ticket.")

    return next_status.value
