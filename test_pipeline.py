"""Lightweight module tests for the Adaptive Study Planner Agent."""

from datetime import datetime, timedelta

from adaptive_agent import StudyPlannerAgent, detect_missed_sessions, run_adaptive_agent
from database import add_task, get_connection, init_db
from email_alerts import build_alert_body
from priority_engine import calculate_priority, rank_tasks
from recommender import generate_recommendations
from scheduler import MAX_HOURS_PER_DAY, generate_schedule


def test_priority_engine():
    today = datetime.now().date()
    overdue = calculate_priority(str(today - timedelta(days=1)), 3, 2.0)
    urgent = calculate_priority(str(today + timedelta(days=2)), 3, 2.0)
    relaxed = calculate_priority(str(today + timedelta(days=30)), 2, 1.0)
    missed = calculate_priority(str(today + timedelta(days=5)), 3, 2.0, missed=True)

    assert overdue > urgent > relaxed
    assert missed > calculate_priority(str(today + timedelta(days=5)), 3, 2.0)

    ranked = rank_tasks(
        [
            {"priority_score": 5},
            {"priority_score": 20},
            {"priority_score": 10},
        ]
    )
    assert ranked[0]["priority_score"] == 20


def test_scheduler_respects_daily_limit():
    today = datetime.now().date()
    tasks = []
    for i in range(5):
        tasks.append(
            {
                "id": i + 1,
                "subject": f"Subject {i + 1}",
                "deadline": str(today + timedelta(days=10)),
                "estimated_hours": 4.0,
                "status": "pending",
                "priority_score": 10 - i,
            }
        )

    schedule = generate_schedule(tasks)
    for day, sessions in schedule.items():
        total = sum(session["hours"] for session in sessions)
        assert total <= MAX_HOURS_PER_DAY + 0.01


def test_adaptive_agent_marks_missed_sessions():
    init_db()
    conn = get_connection()
    conn.execute("DELETE FROM study_sessions")
    conn.execute("DELETE FROM tasks")
    conn.execute("DELETE FROM agent_logs")
    conn.commit()

    today = datetime.now().date()
    add_task("Physics", str(today + timedelta(days=3)), 4, 3.0)
    task_id = conn.execute("SELECT id FROM tasks").fetchone()["id"]
    conn.execute(
        """
        INSERT INTO study_sessions (task_id, scheduled_date, hours_allocated, completed)
        VALUES (?, ?, ?, 0)
        """,
        (task_id, str(today - timedelta(days=1)), 1.5),
    )
    conn.commit()
    conn.close()

    result = run_adaptive_agent(persist_log=False)
    assert result.missed_sessions == 1
    assert any(s.action == "mark_missed_sessions" for s in result.steps)
    assert any(s.action == "reschedule" for s in result.steps)
    assert result.rescheduled is True

    conn = get_connection()
    status = conn.execute("SELECT status FROM tasks WHERE id = ?", (task_id,)).fetchone()["status"]
    conn.close()
    assert status == "missed"


def test_agent_marks_overdue_pending_tasks():
    init_db()
    conn = get_connection()
    conn.execute("DELETE FROM study_sessions")
    conn.execute("DELETE FROM tasks")
    conn.execute("DELETE FROM agent_logs")
    conn.commit()
    conn.close()

    today = datetime.now().date()
    add_task("OS Homework", str(today - timedelta(days=2)), 4, 3.0)

    result = run_adaptive_agent(persist_log=False)
    assert result.overdue_tasks_marked == 1
    assert any(s.action == "mark_overdue_tasks" for s in result.steps)

    conn = get_connection()
    row = conn.execute("SELECT status, priority_score FROM tasks").fetchone()
    conn.close()
    assert row["status"] == "missed"
    assert row["priority_score"] > 0


def test_agent_observe_decide_act_phases():
    agent = StudyPlannerAgent()
    result = agent.run(persist_log=False)
    phases = {step.phase for step in result.steps}
    assert "observe" in phases
    assert "decide" in phases
    assert "act" in phases


def test_detect_missed_sessions_helper():
    assert detect_missed_sessions() >= 0


def test_recommender_urgent_message():
    today = datetime.now().date()
    tasks = [
        {
            "subject": "Math Exam",
            "deadline": str(today + timedelta(days=1)),
            "status": "pending",
            "difficulty": 3,
            "priority_score": 12,
        }
    ]
    recs = generate_recommendations(tasks)
    assert any("due in" in rec.message.lower() for rec in recs)


def test_email_alert_body_contains_recommendations():
    today = datetime.now().date()
    tasks = [
        {
            "subject": "OS Project",
            "deadline": str(today),
            "status": "missed",
            "difficulty": 5,
            "priority_score": 25,
        }
    ]
    recs = generate_recommendations(tasks)
    body = build_alert_body(tasks, recs)
    assert "Adaptive Study Planner Alert" in body
    assert "OS Project" in body
    assert "MISSED" in body.upper()


if __name__ == "__main__":
    test_priority_engine()
    test_scheduler_respects_daily_limit()
    test_adaptive_agent_marks_missed_sessions()
    test_agent_marks_overdue_pending_tasks()
    test_agent_observe_decide_act_phases()
    test_detect_missed_sessions_helper()
    test_recommender_urgent_message()
    test_email_alert_body_contains_recommendations()
    print("All tests passed.")
