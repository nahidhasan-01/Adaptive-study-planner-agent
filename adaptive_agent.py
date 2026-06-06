"""
Adaptive Study Planner Agent

Agent loop (project requirements):
  1. Observe - scan overdue sessions AND tasks past deadline still marked pending
  2. Decide  - plan mark-missed, recalculate priorities (with missed_penalty), reschedule
  3. Act     - execute, re-rank tasks, update schedule, log decision trace
"""

from dataclasses import dataclass, field
from typing import Any

from database import (
    clear_future_sessions,
    get_active_tasks,
    get_connection,
    log_agent_actions,
    refresh_all_priorities,
    save_schedule_sessions,
)
from priority_engine import calculate_priority, rank_tasks
from scheduler import generate_schedule
from utils import today_str


@dataclass
class AgentStep:
    phase: str  # observe | decide | act
    action: str
    detail: str


@dataclass
class AgentRunResult:
    missed_sessions: int = 0
    overdue_tasks_marked: int = 0
    tasks_marked_missed: int = 0
    priorities_updated: int = 0
    rescheduled: bool = False
    schedule: dict[str, list[dict[str, Any]]] | None = None
    steps: list[AgentStep] = field(default_factory=list)
    summary: str = "Agent idle - no changes required."

    @property
    def actions_taken(self) -> int:
        return sum(
            1
            for s in self.steps
            if s.phase == "act" and s.action not in ("noop", "complete")
        )

    @property
    def total_interventions(self) -> int:
        return self.missed_sessions + self.overdue_tasks_marked


class StudyPlannerAgent:
    """Autonomous agent: observe -> decide -> act."""

    def __init__(self) -> None:
        self._steps: list[AgentStep] = []
        self._observation: dict[str, Any] = {}

    def _log(self, phase: str, action: str, detail: str) -> None:
        self._steps.append(AgentStep(phase=phase, action=action, detail=detail))

    def observe(self) -> dict[str, Any]:
        """Observe environment: tasks, deadlines, sessions."""
        conn = get_connection()
        today = today_str()

        active_count = conn.execute(
            "SELECT COUNT(*) AS c FROM tasks WHERE status != 'completed'"
        ).fetchone()["c"]

        missed_count = conn.execute(
            "SELECT COUNT(*) AS c FROM tasks WHERE status = 'missed'"
        ).fetchone()["c"]

        overdue_tasks = conn.execute(
            """
            SELECT id, subject, deadline, difficulty, estimated_hours, status
            FROM tasks
            WHERE deadline < ?
              AND status IN ('pending', 'in_progress')
            """,
            (today,),
        ).fetchall()

        overdue_sessions = conn.execute(
            """
            SELECT s.id, s.task_id, t.subject
            FROM study_sessions s
            JOIN tasks t ON t.id = s.task_id
            WHERE s.scheduled_date < ? AND s.completed = 0
            """,
            (today,),
        ).fetchall()

        upcoming_sessions = conn.execute(
            """
            SELECT COUNT(*) AS c FROM study_sessions
            WHERE scheduled_date >= ? AND completed = 0
            """,
            (today,),
        ).fetchone()["c"]

        conn.close()

        overdue_task_rows = [dict(row) for row in overdue_tasks]

        self._observation = {
            "today": today,
            "active_tasks": active_count,
            "missed_tasks": missed_count,
            "overdue_tasks": overdue_task_rows,
            "overdue_task_count": len(overdue_task_rows),
            "overdue_sessions": [dict(row) for row in overdue_sessions],
            "overdue_session_count": len(overdue_sessions),
            "upcoming_sessions": upcoming_sessions,
        }

        self._log(
            "observe",
            "scan_tasks_and_sessions",
            (
                f"{active_count} active task(s); "
                f"{len(overdue_task_rows)} overdue pending task(s); "
                f"{len(overdue_sessions)} incomplete past session(s)"
            ),
        )
        return self._observation

    def decide(self) -> list[str]:
        """Decide which actions to run based on observations."""
        obs = self._observation
        actions: list[str] = []
        needs_adaptation = (
            obs["overdue_task_count"] > 0
            or obs["overdue_session_count"] > 0
            or obs["missed_tasks"] > 0
        )

        if obs["overdue_task_count"] > 0:
            actions.append("mark_overdue_tasks")

        if obs["overdue_session_count"] > 0:
            actions.append("mark_missed_sessions")

        if needs_adaptation or obs["active_tasks"] > 0:
            actions.append("recalculate_priorities")

        if needs_adaptation or (
            obs["active_tasks"] > 0 and obs["upcoming_sessions"] == 0
        ):
            actions.append("reschedule")

        if not actions:
            actions.append("noop")

        self._log("decide", "plan_actions", " -> ".join(actions))
        return actions

    def _act_mark_overdue_tasks(self) -> int:
        """Classify past-deadline pending tasks as missed."""
        conn = get_connection()
        today = today_str()
        overdue = conn.execute(
            """
            SELECT id, subject, deadline
            FROM tasks
            WHERE deadline < ? AND status IN ('pending', 'in_progress')
            """,
            (today,),
        ).fetchall()

        for task in overdue:
            conn.execute(
                "UPDATE tasks SET status = 'missed' WHERE id = ?",
                (task["id"],),
            )

        conn.commit()
        conn.close()

        names = ", ".join(t["subject"] for t in overdue[:3])
        if len(overdue) > 3:
            names += f" (+{len(overdue) - 3} more)"

        self._log(
            "act",
            "mark_overdue_tasks",
            f"Marked {len(overdue)} overdue task(s) as missed: {names or 'none'}",
        )
        return len(overdue)

    def _act_mark_missed_sessions(self) -> int:
        conn = get_connection()
        today = today_str()
        overdue = conn.execute(
            """
            SELECT id, task_id FROM study_sessions
            WHERE scheduled_date < ? AND completed = 0
            """,
            (today,),
        ).fetchall()

        for session in overdue:
            conn.execute(
                "UPDATE tasks SET status = 'missed' WHERE id = ? AND status != 'completed'",
                (session["task_id"],),
            )

        conn.commit()
        conn.close()

        self._log(
            "act",
            "mark_missed_sessions",
            f"Linked {len(overdue)} incomplete past session(s) to missed status",
        )
        return len(overdue)

    def _act_recalculate_priorities(self) -> int:
        conn = get_connection()
        rows = conn.execute(
            """
            SELECT id, deadline, difficulty, estimated_hours, status
            FROM tasks WHERE status != 'completed'
            """
        ).fetchall()

        updated = 0
        for task in rows:
            missed = task["status"] == "missed"
            score = calculate_priority(
                task["deadline"],
                task["difficulty"],
                task["estimated_hours"],
                missed=missed,
            )
            conn.execute(
                "UPDATE tasks SET priority_score = ? WHERE id = ?",
                (score, task["id"]),
            )
            updated += 1

        conn.commit()
        conn.close()

        self._log(
            "act",
            "recalculate_priorities",
            (
                f"Applied P = urgency * difficulty * hours_factor + missed_penalty "
                f"for {updated} task(s)"
            ),
        )
        return updated

    def _act_reschedule(self) -> dict[str, list[dict[str, Any]]]:
        clear_future_sessions(today_str())
        active_tasks = rank_tasks(get_active_tasks())
        schedule = generate_schedule(active_tasks)
        save_schedule_sessions(schedule)

        total_blocks = sum(len(sessions) for sessions in schedule.values())
        self._log(
            "act",
            "reschedule",
            f"Re-ranked tasks and built 7-day plan ({total_blocks} study block(s))",
        )
        return schedule

    def act(self, planned_actions: list[str]) -> tuple[int, int, int, bool, dict | None]:
        missed_sessions = 0
        overdue_marked = 0
        priorities_updated = 0
        rescheduled = False
        schedule = None

        for action in planned_actions:
            if action == "mark_overdue_tasks":
                overdue_marked = self._act_mark_overdue_tasks()
            elif action == "mark_missed_sessions":
                missed_sessions = self._act_mark_missed_sessions()
            elif action == "recalculate_priorities":
                priorities_updated = self._act_recalculate_priorities()
            elif action == "reschedule":
                schedule = self._act_reschedule()
                rescheduled = True
            elif action == "noop":
                self._log("act", "noop", "No intervention needed - workload on track")

        return missed_sessions, overdue_marked, priorities_updated, rescheduled, schedule

    def run(self, persist_log: bool = True) -> AgentRunResult:
        """Full cycle: observe -> decide -> act."""
        self._steps = []
        self.observe()
        planned = self.decide()
        missed, overdue_marked, prio_count, rescheduled, schedule = self.act(planned)

        parts = []
        if overdue_marked:
            parts.append(f"{overdue_marked} overdue task(s) marked missed")
        if missed:
            parts.append(f"{missed} past session(s) flagged")
        if rescheduled:
            parts.append("schedule regenerated")
        elif prio_count and (overdue_marked or missed):
            parts.append("priorities updated")

        if parts:
            summary = "Agent acted: " + "; ".join(parts) + "."
        else:
            summary = "Agent observed your plan - everything is on track."

        result = AgentRunResult(
            missed_sessions=missed,
            overdue_tasks_marked=overdue_marked,
            tasks_marked_missed=overdue_marked + missed,
            priorities_updated=prio_count,
            rescheduled=rescheduled,
            schedule=schedule,
            steps=list(self._steps),
            summary=summary,
        )

        if persist_log:
            log_agent_actions(
                [
                    {
                        "phase": s.phase,
                        "action": s.action,
                        "detail": s.detail,
                        "summary": result.summary,
                    }
                    for s in self._steps
                ]
            )

        return result


def run_adaptive_agent(persist_log: bool = True) -> AgentRunResult:
    return StudyPlannerAgent().run(persist_log=persist_log)


def detect_missed_sessions() -> int:
    conn = get_connection()
    today = today_str()
    missed_sessions = conn.execute(
        """
        SELECT id, task_id FROM study_sessions
        WHERE scheduled_date < ? AND completed = 0
        """,
        (today,),
    ).fetchall()

    for session in missed_sessions:
        conn.execute(
            "UPDATE tasks SET status = 'missed' WHERE id = ? AND status != 'completed'",
            (session["task_id"],),
        )

    conn.commit()
    conn.close()
    return len(missed_sessions)
