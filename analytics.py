from datetime import datetime

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from database import get_connection
from ui.theme import COLORS, apply_chart_theme


def _format_day_label(iso_date: str) -> str:
    """Human-readable label; avoids Plotly parsing '06-04' as year 2006."""
    dt = datetime.strptime(iso_date, "%Y-%m-%d")
    return dt.strftime("%a") + f"<br>{dt.month}/{dt.day}"

STATUS_LABELS = {
    "pending": "Pending",
    "in_progress": "In Progress",
    "completed": "Completed",
    "missed": "Missed",
}

STATUS_COLORS = {
    "pending": "#38bdf8",
    "in_progress": "#818cf8",
    "completed": "#22c55e",
    "missed": "#ef4444",
}


def get_completion_chart():
    conn = get_connection()
    df = pd.read_sql(
        "SELECT status, COUNT(*) AS count FROM tasks GROUP BY status",
        conn,
    )
    conn.close()

    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Task Completion Overview")
        return apply_chart_theme(fig)

    df["label"] = df["status"].map(lambda s: STATUS_LABELS.get(s, s.title()))
    colors = [STATUS_COLORS.get(s, COLORS["accent"]) for s in df["status"]]

    fig = go.Figure(
        go.Pie(
            labels=df["label"],
            values=df["count"],
            hole=0.55,
            marker=dict(colors=colors, line=dict(color=COLORS["bg"], width=2)),
            textinfo="percent+label",
            textfont=dict(size=12),
        )
    )
    fig.update_layout(title="Task Completion Overview", showlegend=True)
    return apply_chart_theme(fig)


def get_priority_bar_chart():
    conn = get_connection()
    df = pd.read_sql(
        """
        SELECT subject, priority_score
        FROM tasks
        WHERE status != 'completed'
        ORDER BY priority_score DESC
        LIMIT 10
        """,
        conn,
    )
    conn.close()

    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Top Tasks by Priority")
        return apply_chart_theme(fig)

    fig = px.bar(
        df,
        x="priority_score",
        y="subject",
        orientation="h",
        title="Top Tasks by Priority",
        color="priority_score",
        color_continuous_scale=["#312e81", "#6366f1", "#a5b4fc"],
    )
    fig.update_layout(
        xaxis_title="Priority Score",
        yaxis_title="",
        coloraxis_showscale=False,
        height=max(280, len(df) * 36),
    )
    fig.update_traces(marker_line_width=0)
    return apply_chart_theme(fig)


def get_weekly_schedule_chart(schedule: dict) -> go.Figure:
    sorted_days = sorted(schedule.keys())
    labels = [_format_day_label(day) for day in sorted_days]
    hours = [sum(session["hours"] for session in schedule[day]) for day in sorted_days]
    total = sum(hours)
    y_max = max(max(hours, default=0), 1) * 1.2 if total > 0 else 6

    fig = go.Figure(
        go.Bar(
            x=labels,
            y=hours,
            marker=dict(
                color=hours if total > 0 else [COLORS["border"]] * len(hours),
                colorscale=[[0, "#312e81"], [0.5, "#6366f1"], [1, "#a5b4fc"]],
                line=dict(width=0),
                showscale=False,
            ),
            text=[f"{h:.1f}h" for h in hours],
            textposition="outside",
        )
    )
    title = "Study Hours - Next 7 Days"
    if total == 0:
        title += " (no blocks yet - add tasks or run the agent)"

    fig.update_layout(
        title=title,
        xaxis_title="",
        yaxis_title="Hours",
        yaxis=dict(range=[0, y_max]),
    )
    fig.update_xaxes(type="category", categoryorder="array", categoryarray=labels)
    fig.add_hline(
        y=6,
        line_dash="dot",
        line_color=COLORS["warning"],
        annotation_text="6h daily cap",
        annotation_position="right",
    )
    return apply_chart_theme(fig)


def get_difficulty_distribution_chart():
    conn = get_connection()
    df = pd.read_sql(
        """
        SELECT difficulty, COUNT(*) AS count
        FROM tasks
        WHERE status != 'completed'
        GROUP BY difficulty
        ORDER BY difficulty
        """,
        conn,
    )
    conn.close()

    if df.empty:
        fig = go.Figure()
        fig.update_layout(title="Difficulty Distribution")
        return apply_chart_theme(fig)

    fig = px.bar(
        df,
        x="difficulty",
        y="count",
        title="Active Tasks by Difficulty",
        labels={"difficulty": "Difficulty (1-5)", "count": "Tasks"},
        color="difficulty",
        color_continuous_scale=["#1e3a5f", "#6366f1", "#c4b5fd"],
    )
    fig.update_layout(coloraxis_showscale=False)
    fig.update_traces(marker_line_width=0)
    return apply_chart_theme(fig)
