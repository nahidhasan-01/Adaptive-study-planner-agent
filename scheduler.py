from datetime import datetime, timedelta
from typing import Any

MAX_HOURS_PER_DAY = 6.0
SCHEDULE_DAYS = 7


def generate_schedule(tasks: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    """Assign study blocks across the next week, highest priority first."""
    today = datetime.now().date()
    schedule: dict[str, list[dict[str, Any]]] = {}
    daily_used: dict[str, float] = {}

    for offset in range(SCHEDULE_DAYS):
        day = str(today + timedelta(days=offset))
        schedule[day] = []
        daily_used[day] = 0.0

    active_tasks = [
        task
        for task in tasks
        if task["status"] not in ("completed",)
    ]

    today_str = str(today)

    for task in active_tasks:
        remaining_hours = float(task["estimated_hours"])
        deadline = task["deadline"]
        # Missed/overdue work still gets catch-up slots after the deadline
        allow_past_deadline = task["status"] == "missed" or deadline < today_str

        for offset in range(SCHEDULE_DAYS):
            day = str(today + timedelta(days=offset))
            if day > deadline and not allow_past_deadline:
                break

            available = MAX_HOURS_PER_DAY - daily_used[day]
            if available <= 0:
                continue

            allocated = min(remaining_hours, available)
            if allocated <= 0:
                continue

            schedule[day].append(
                {
                    "task": task["subject"],
                    "task_id": task["id"],
                    "hours": round(allocated, 2),
                    "priority_score": task["priority_score"],
                }
            )
            daily_used[day] += allocated
            remaining_hours -= allocated

            if remaining_hours <= 0:
                break

    return schedule
