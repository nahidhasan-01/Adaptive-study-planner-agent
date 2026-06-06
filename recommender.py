from dataclasses import dataclass
from datetime import datetime
from typing import Any


@dataclass
class Recommendation:
    level: str  # urgent, warning, success, info
    message: str
    subject: str | None = None


def generate_recommendations(tasks: list[dict[str, Any]]) -> list[Recommendation]:
    recommendations: list[Recommendation] = []
    today = datetime.now().date()

    for task in tasks:
        if task["status"] == "completed":
            continue

        subject = task["subject"]
        deadline_dt = datetime.strptime(task["deadline"], "%Y-%m-%d").date()
        days_left = (deadline_dt - today).days

        if task["status"] == "missed":
            recommendations.append(
                Recommendation(
                    level="urgent",
                    subject=subject,
                    message=f"'{subject}' was missed. Reschedule immediately and block extra study time.",
                )
            )
        elif days_left < 0:
            recommendations.append(
                Recommendation(
                    level="urgent",
                    subject=subject,
                    message=f"'{subject}' is overdue by {abs(days_left)} day(s). Complete it today if possible.",
                )
            )
        elif days_left <= 2 and task["status"] == "pending":
            recommendations.append(
                Recommendation(
                    level="warning",
                    subject=subject,
                    message=f"'{subject}' is due in {days_left} day(s). Start a focused session now.",
                )
            )
        elif task["difficulty"] >= 4 and days_left <= 5:
            recommendations.append(
                Recommendation(
                    level="info",
                    subject=subject,
                    message=f"'{subject}' is high difficulty - split into shorter sessions across the week.",
                )
            )
        elif task["priority_score"] >= 20:
            recommendations.append(
                Recommendation(
                    level="warning",
                    subject=subject,
                    message=f"'{subject}' has a high priority score ({task['priority_score']:.1f}). Schedule it early.",
                )
            )

    if not recommendations:
        recommendations.append(
            Recommendation(
                level="success",
                message="All tasks are on track. Keep your current rhythm.",
            )
        )

    return recommendations
