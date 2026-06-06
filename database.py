import sqlite3
from typing import Any

from models import Task
from priority_engine import calculate_priority

DB_PATH = "study_planner.db"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            deadline TEXT NOT NULL,
            difficulty INTEGER DEFAULT 3,
            estimated_hours REAL DEFAULT 2.0,
            status TEXT DEFAULT 'pending',
            priority_score REAL DEFAULT 0.0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            task_id INTEGER NOT NULL,
            scheduled_date TEXT NOT NULL,
            hours_allocated REAL NOT NULL,
            completed INTEGER DEFAULT 0,
            FOREIGN KEY (task_id) REFERENCES tasks(id) ON DELETE CASCADE
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS agent_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_at TEXT DEFAULT CURRENT_TIMESTAMP,
            phase TEXT NOT NULL,
            action TEXT NOT NULL,
            detail TEXT,
            summary TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def add_task(
    subject: str,
    deadline: str,
    difficulty: int,
    estimated_hours: float,
) -> None:
    score = calculate_priority(deadline, difficulty, estimated_hours)
    conn = get_connection()
    conn.execute(
        """
        INSERT INTO tasks (subject, deadline, difficulty, estimated_hours, priority_score)
        VALUES (?, ?, ?, ?, ?)
        """,
        (subject, deadline, difficulty, estimated_hours, score),
    )
    conn.commit()
    conn.close()


def delete_task(task_id: int) -> None:
    conn = get_connection()
    conn.execute("DELETE FROM study_sessions WHERE task_id = ?", (task_id,))
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()


def update_task_status(task_id: int, status: str) -> None:
    conn = get_connection()
    conn.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
    conn.commit()
    conn.close()


def get_all_tasks() -> list[Task]:
    conn = get_connection()
    rows = conn.execute("SELECT * FROM tasks ORDER BY priority_score DESC").fetchall()
    conn.close()
    return [Task.from_row(tuple(row)) for row in rows]


def get_active_tasks() -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM tasks WHERE status != 'completed' ORDER BY priority_score DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def refresh_all_priorities() -> None:
    conn = get_connection()
    tasks = conn.execute(
        "SELECT id, deadline, difficulty, estimated_hours, status FROM tasks WHERE status != ?",
        ("completed",),
    ).fetchall()
    for task in tasks:
        score = calculate_priority(
            task["deadline"],
            task["difficulty"],
            task["estimated_hours"],
            missed=(task["status"] == "missed"),
        )
        conn.execute(
            "UPDATE tasks SET priority_score = ? WHERE id = ?",
            (score, task["id"]),
        )
    conn.commit()
    conn.close()


def clear_future_sessions(from_date: str) -> None:
    conn = get_connection()
    conn.execute(
        "DELETE FROM study_sessions WHERE scheduled_date >= ? AND completed = 0",
        (from_date,),
    )
    conn.commit()
    conn.close()


def save_schedule_sessions(schedule: dict[str, list[dict[str, Any]]]) -> None:
    conn = get_connection()
    task_lookup = {
        row["subject"]: row["id"]
        for row in conn.execute("SELECT id, subject FROM tasks").fetchall()
    }
    for day, sessions in schedule.items():
        for session in sessions:
            task_id = task_lookup.get(session["task"])
            if task_id is None:
                continue
            conn.execute(
                """
                INSERT INTO study_sessions (task_id, scheduled_date, hours_allocated, completed)
                VALUES (?, ?, ?, 0)
                """,
                (task_id, day, session["hours"]),
            )
    conn.commit()
    conn.close()


def log_agent_actions(steps: list[dict[str, Any]]) -> None:
    """Persist agent decision trace for the Agent dashboard tab."""
    conn = get_connection()
    for step in steps:
        conn.execute(
            """
            INSERT INTO agent_logs (phase, action, detail, summary)
            VALUES (?, ?, ?, ?)
            """,
            (
                step["phase"],
                step["action"],
                step.get("detail", ""),
                step.get("summary", ""),
            ),
        )
    conn.commit()
    conn.close()


def get_agent_logs(limit: int = 30) -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT id, run_at, phase, action, detail, summary
        FROM agent_logs
        ORDER BY id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_sessions_for_range(start_date: str, end_date: str) -> list[dict[str, Any]]:
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT s.id, s.task_id, t.subject, s.scheduled_date, s.hours_allocated, s.completed
        FROM study_sessions s
        JOIN tasks t ON t.id = s.task_id
        WHERE s.scheduled_date BETWEEN ? AND ?
        ORDER BY s.scheduled_date, s.id
        """,
        (start_date, end_date),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]
