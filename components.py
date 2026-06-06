"""HTML component renderers for a polished dashboard UI."""

import html
from typing import Any

import streamlit as st
import streamlit.components.v1 as components

from adaptive_agent import AgentRunResult, AgentStep
from models import Task
from recommender import Recommendation
from ui.theme import COLORS


def _esc(text: str) -> str:
    return html.escape(str(text))


def render_hero(agent_result: AgentRunResult | None) -> None:
    st.markdown(
        """
        <div class="hero-wrap">
            <h1 class="hero-title">Adaptive <span>Study Planner Agent</span></h1>
            <p class="hero-sub">
                Joy Nahid Hasan - 23013102 - Autonomous agent: observe -> decide -> act
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if agent_result and agent_result.actions_taken > 0:
        st.markdown(
            f"""
            <div class="agent-banner">
                <strong>Agent ran:</strong> {_esc(agent_result.summary)}
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_kpi_row(
    total: int,
    active: int,
    completed: int,
    missed: int,
    avg_priority: float,
) -> None:
    """Native Streamlit metrics - avoids raw HTML rendering issues in some Streamlit versions."""
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total tasks", total, help="All subjects in your plan")
    c2.metric("Active", active, help="Pending or in progress")
    c3.metric("Completed", completed, help="Finished work")
    c4.metric("Missed", missed, help="Needs rescheduling", delta=None)

    if total > 0:
        st.caption(f"Average priority score (active): **{avg_priority:.1f}**")


def _priority_width(score: float, max_score: float = 40.0) -> float:
    return min(100.0, (score / max_score) * 100.0)


def render_task_cards(tasks: list[Task]) -> None:
    if not tasks:
        render_empty_state("No tasks yet", "Add your first study task using the sidebar form.")
        return

    max_prio = max(t.priority_score for t in tasks) or 1.0
    cards = ['<div class="task-grid">']
    for task in tasks:
        days = task.days_until_deadline()
        if days < 0:
            deadline_hint = f"{abs(days)}d overdue"
        elif days == 0:
            deadline_hint = "Due today"
        else:
            deadline_hint = f"{days}d left"

        status_class = task.status.replace(" ", "_")
        width = _priority_width(task.priority_score, max(max_prio, 1))

        cards.append(
            f"""
            <div class="task-card">
                <p class="task-subject">{_esc(task.subject)}</p>
                <div class="task-meta">
                    <span class="pill pill-{status_class}">{_esc(task.status.replace("_", " "))}</span>
                    <span class="pill" style="background:rgba(139,156,179,0.15);color:#8b9cb3">
                        Diff {task.difficulty}/5
                    </span>
                    <span class="pill" style="background:rgba(139,156,179,0.15);color:#8b9cb3">
                        {task.estimated_hours:.1f}h
                    </span>
                </div>
                <div style="font-size:0.8rem;color:{COLORS['muted']};margin-bottom:8px">
                    {_esc(task.deadline)} - {_esc(deadline_hint)}
                </div>
                <div class="priority-bar-wrap">
                    <div class="priority-label">
                        <span>Priority</span>
                        <span>{task.priority_score:.1f}</span>
                    </div>
                    <div class="priority-bar">
                        <div class="priority-fill" style="width:{width:.0f}%"></div>
                    </div>
                </div>
            </div>
            """
        )
    cards.append("</div>")
    components.html("".join(cards), height=min(420, 180 + len(tasks) * 140), scrolling=True)


def render_recommendation_cards(recommendations: list[Recommendation]) -> None:
    if not recommendations:
        render_empty_state("No recommendations", "Add tasks to receive personalized study tips.")
        return

    level_styles = {
        "urgent": ("!", COLORS["danger"], "Urgent"),
        "warning": ("?", COLORS["warning"], "Attention"),
        "success": ("OK", COLORS["success"], "On track"),
        "info": ("i", COLORS["info"], "Tip"),
    }

    parts = []
    for rec in recommendations:
        icon, accent, title = level_styles.get(rec.level, level_styles["info"])
        parts.append(
            f"""
            <div class="rec-card" style="--rec-accent: {accent}">
                <span class="rec-icon">{icon}</span>
                <div class="rec-body">
                    <strong>{_esc(title)}</strong>
                    <p>{_esc(rec.message)}</p>
                </div>
            </div>
            """
        )
    components.html("".join(parts), height=min(520, 80 + len(recommendations) * 88), scrolling=True)


def _day_label(iso_date: str) -> str:
    from datetime import datetime

    dt = datetime.strptime(iso_date, "%Y-%m-%d")
    return dt.strftime("%a %b %d")


def render_schedule_timeline(schedule: dict[str, list[dict[str, Any]]]) -> None:
    if not schedule:
        render_empty_state("Empty schedule", "Generate a schedule to see your 7-day study plan.")
        return

    rows = []
    for day in sorted(schedule.keys()):
        sessions = schedule[day]
        total = sum(s["hours"] for s in sessions)
        day_label = _day_label(day)
        chips = (
            "".join(
                f'<span class="session-chip">{_esc(s["task"])} - {s["hours"]:.1f}h</span>'
                for s in sessions
            )
            or f'<span style="color:{COLORS["muted"]};font-size:0.85rem">Rest day</span>'
        )
        rows.append(
            f"""
            <div class="schedule-row">
                <div>
                    <div class="schedule-day">{_esc(day_label)}</div>
                    <div class="schedule-date">{_esc(day)}</div>
                    <div style="font-size:0.75rem;color:{COLORS['muted']};margin-top:4px">{total:.1f}h total</div>
                </div>
                <div>{chips}</div>
            </div>
            """
        )

    components.html(
        f'<div style="background:{COLORS["surface"]};border:1px solid {COLORS["border"]};'
        f'border-radius:14px;padding:8px 16px">{"".join(rows)}</div>',
        height=min(480, 120 + len(schedule) * 72),
        scrolling=True,
    )


def render_empty_state(title: str, subtitle: str) -> None:
    st.markdown(
        f"""
        <div class="empty-state">
            <div class="empty-icon">Study</div>
            <strong style="color:{COLORS['text']};display:block;margin-bottom:6px">{_esc(title)}</strong>
            {_esc(subtitle)}
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand() -> None:
    st.markdown(
        """
        <div class="sidebar-brand">
            <h3>Study Planner</h3>
            <p>Autonomous agent monitors &amp; reschedules</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _phase_icon(phase: str) -> str:
    return {"observe": "OBS", "perceive": "OBS", "decide": "DEC", "act": "ACT"}.get(phase, "-")


def render_agent_trace(steps: list[AgentStep]) -> None:
    if not steps:
        render_empty_state("No agent run yet", "Click Run Agent to start the observe -> decide -> act loop.")
        return

    rows = []
    for i, step in enumerate(steps, start=1):
        rows.append(
            f"""
            <div class="agent-step">
                <div class="agent-step-num">{i}</div>
                <div class="agent-step-body">
                    <span class="agent-phase pill pill-in_progress">{_phase_icon(step.phase)} {_esc(step.phase)}</span>
                    <strong>{_esc(step.action.replace("_", " "))}</strong>
                    <p>{_esc(step.detail)}</p>
                </div>
            </div>
            """
        )

    components.html(
        f'<div class="agent-trace">{"".join(rows)}</div>',
        height=min(400, 60 + len(steps) * 72),
        scrolling=len(steps) > 4,
    )


def render_agent_status(result: AgentRunResult) -> None:
    status = "active" if result.actions_taken > 0 else "idle"
    accent = COLORS["success"] if status == "idle" else COLORS["accent"]
    st.markdown(
        f"""
        <div class="agent-status-card" style="--kpi-accent:{accent}">
            <div class="agent-status-row">
                <span class="agent-status-dot" style="background:{accent}"></span>
                <strong>Agent status: {_esc(status.upper())}</strong>
            </div>
            <p class="agent-status-summary">{_esc(result.summary)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cols = st.columns(4)
    metrics = [
        ("Overdue tasks fixed", result.overdue_tasks_marked),
        ("Missed sessions", result.missed_sessions),
        ("Priorities updated", result.priorities_updated),
        ("Rescheduled", "Yes" if result.rescheduled else "No"),
    ]
    for col, (label, value) in zip(cols, metrics):
        col.metric(label, value)
