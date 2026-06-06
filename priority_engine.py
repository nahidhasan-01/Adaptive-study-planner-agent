from datetime import datetime
from typing import Any


def calculate_priority(
    deadline: str,
    difficulty: int,
    estimated_hours: float,
    missed: bool = False,
) -> float:
    """Compute priority from urgency, difficulty, workload, and missed penalty."""
    deadline_dt = datetime.strptime(deadline, "%Y-%m-%d")
    days_left = (deadline_dt - datetime.now()).days

    if days_left <= 0:
        urgency = 10.0
    elif days_left <= 3:
        urgency = 8.0
    elif days_left <= 7:
        urgency = 5.0
    else:
        urgency = max(1.0, 10.0 / days_left)

    hours_factor = min(estimated_hours / 2.0, 3.0)
    missed_penalty = 3.0 if missed else 0.0
    score = (urgency * difficulty * hours_factor) + missed_penalty
    return round(score, 2)


def rank_tasks(tasks: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return sorted(tasks, key=lambda task: task["priority_score"], reverse=True)
