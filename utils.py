from datetime import datetime, timedelta

STATUS_OPTIONS = ["pending", "in_progress", "completed", "missed"]


def format_status_label(status: str) -> str:
    return status.replace("_", " ").title()


def today_str() -> str:
    return str(datetime.now().date())


def week_end_str() -> str:
    return str(datetime.now().date() + timedelta(days=6))


def validate_task_input(subject: str, estimated_hours: float) -> str | None:
    if not subject.strip():
        return "Subject is required."
    if estimated_hours <= 0:
        return "Estimated hours must be greater than zero."
    return None
