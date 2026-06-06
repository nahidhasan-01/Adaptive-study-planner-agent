import os
import smtplib
import ssl
from dataclasses import dataclass
from email.message import EmailMessage
from typing import Any

from recommender import Recommendation


@dataclass
class EmailAlertResult:
    sent: bool
    message: str


@dataclass
class EmailSettings:
    host: str
    port: int
    username: str
    password: str
    sender: str

    @property
    def configured(self) -> bool:
        return bool(self.host and self.port and self.username and self.password and self.sender)


def get_email_settings() -> EmailSettings:
    username = os.getenv("SMTP_USER", "")
    return EmailSettings(
        host=os.getenv("SMTP_HOST", "smtp.gmail.com"),
        port=int(os.getenv("SMTP_PORT", "587")),
        username=username,
        password=os.getenv("SMTP_PASSWORD", ""),
        sender=os.getenv("SMTP_FROM", username),
    )


def get_default_recipient() -> str:
    return os.getenv("ALERT_EMAIL_TO", "")


def get_email_config_status() -> str:
    settings = get_email_settings()
    if settings.configured:
        return f"Configured for {settings.sender} via {settings.host}:{settings.port}"
    return "Not configured. Set SMTP_USER and SMTP_PASSWORD before sending email alerts."


def build_alert_body(tasks: list[dict[str, Any]], recommendations: list[Recommendation]) -> str:
    lines = [
        "Adaptive Study Planner Alert",
        "",
        "Important recommendations:",
    ]

    if recommendations:
        for rec in recommendations:
            subject = f" [{rec.subject}]" if rec.subject else ""
            lines.append(f"- {rec.level.upper()}{subject}: {rec.message}")
    else:
        lines.append("- No urgent recommendations right now.")

    urgent_tasks = [
        task
        for task in tasks
        if task.get("status") == "missed" or float(task.get("priority_score", 0)) >= 20
    ]

    if urgent_tasks:
        lines.extend(["", "High attention tasks:"])
        for task in urgent_tasks:
            lines.append(
                "- {subject} | deadline: {deadline} | status: {status} | priority: {priority:.1f}".format(
                    subject=task.get("subject", "Unknown task"),
                    deadline=task.get("deadline", "unknown"),
                    status=task.get("status", "unknown"),
                    priority=float(task.get("priority_score", 0)),
                )
            )

    lines.extend(["", "Open the Streamlit app to update your plan."])
    return "\n".join(lines)


def send_email_alert(
    recipient: str,
    tasks: list[dict[str, Any]],
    recommendations: list[Recommendation],
) -> EmailAlertResult:
    recipient = recipient.strip()
    if not recipient:
        return EmailAlertResult(False, "Enter a recipient email address.")

    settings = get_email_settings()
    if not settings.configured:
        return EmailAlertResult(False, get_email_config_status())

    msg = EmailMessage()
    msg["Subject"] = "Adaptive Study Planner Alert"
    msg["From"] = settings.sender
    msg["To"] = recipient
    msg.set_content(build_alert_body(tasks, recommendations))

    try:
        context = ssl.create_default_context()
        with smtplib.SMTP(settings.host, settings.port, timeout=20) as server:
            server.starttls(context=context)
            server.login(settings.username, settings.password)
            server.send_message(msg)
    except Exception as exc:
        return EmailAlertResult(False, f"Email failed: {exc}")

    return EmailAlertResult(True, f"Alert email sent to {recipient}.")
