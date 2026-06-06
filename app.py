import pandas as pd
import streamlit as st

from adaptive_agent import AgentRunResult, run_adaptive_agent
from analytics import (
    get_completion_chart,
    get_difficulty_distribution_chart,
    get_priority_bar_chart,
    get_weekly_schedule_chart,
)
from database import (
    add_task,
    clear_future_sessions,
    delete_task,
    get_active_tasks,
    get_agent_logs,
    get_all_tasks,
    get_sessions_for_range,
    init_db,
    refresh_all_priorities,
    save_schedule_sessions,
    update_task_status,
)
from email_alerts import get_default_recipient, get_email_config_status, send_email_alert
from priority_engine import rank_tasks
from recommender import generate_recommendations
from scheduler import generate_schedule
from ui.components import (
    render_agent_status,
    render_agent_trace,
    render_empty_state,
    render_hero,
    render_kpi_row,
    render_recommendation_cards,
    render_schedule_timeline,
    render_sidebar_brand,
    render_task_cards,
)
from ui.theme import inject_global_styles
from utils import STATUS_OPTIONS, format_status_label, today_str, validate_task_input, week_end_str

st.set_page_config(
    page_title="Adaptive Study Planner Agent",
    page_icon="AI",
    layout="wide",
    initial_sidebar_state="expanded",
)


def ensure_agent_run(force: bool = False) -> AgentRunResult:
    """Run agent on first load, or when user clicks Run agent now."""
    if force:
        result = run_adaptive_agent()
        st.session_state["agent_result"] = result
        if result.schedule is not None:
            st.session_state["schedule"] = result.schedule
        return result

    if "agent_result" not in st.session_state:
        result = run_adaptive_agent()
        st.session_state["agent_result"] = result
        if result.schedule is not None:
            st.session_state["schedule"] = result.schedule

    return st.session_state["agent_result"]


def render_sidebar() -> None:
    with st.sidebar:
        render_sidebar_brand()
        st.markdown("##### New task")
        subject = st.text_input("Subject / topic", placeholder="e.g. Operating Systems - Midterm")
        deadline = st.date_input("Deadline")
        difficulty = st.slider("Difficulty", 1, 5, 3, help="1 = easy, 5 = very hard")
        hours = st.number_input(
            "Estimated hours",
            min_value=0.5,
            max_value=20.0,
            value=2.0,
            step=0.5,
        )

        if st.button("Add task", use_container_width=True, type="primary"):
            error = validate_task_input(subject, hours)
            if error:
                st.error(error)
            else:
                add_task(subject.strip(), str(deadline), difficulty, hours)
                st.toast(f"Added: {subject.strip()}")
                st.rerun()

        st.divider()
        st.markdown("##### Agent control")
        if st.button("Run agent now", use_container_width=True, type="primary"):
            result = ensure_agent_run(force=True)
            st.toast(result.summary)
            st.rerun()

        if st.button("Refresh priorities", use_container_width=True):
            refresh_all_priorities()
            st.toast("Priorities updated")
            st.rerun()

        st.divider()
        st.markdown("##### Agent log")
        logs = get_agent_logs(limit=5)
        if logs:
            for entry in logs[:5]:
                st.caption(
                    f"**{entry['action']}** - {entry.get('detail', '')[:60]}"
                )
        else:
            st.caption("No agent runs logged yet.")

        st.caption(
            "Agent runs on load: **observe -> decide -> act**. "
            "Use **Run agent now** to demo for grading."
        )


def compute_dashboard_stats(tasks: list) -> tuple[int, int, int, int, float]:
    total = len(tasks)
    completed = sum(1 for t in tasks if t.status == "completed")
    missed = sum(1 for t in tasks if t.status == "missed")
    active = total - completed
    active_tasks = [t for t in tasks if t.status != "completed"]
    avg_priority = (
        sum(t.priority_score for t in active_tasks) / len(active_tasks) if active_tasks else 0.0
    )
    return total, active, completed, missed, avg_priority


def render_agent_tab(agent_result: AgentRunResult) -> None:
    st.markdown(
        f"""
        <div class="agent-loop-diagram">
            <span class="agent-loop-node">Observe</span>
            <span class="agent-loop-arrow">-></span>
            <span class="agent-loop-node">Decide</span>
            <span class="agent-loop-arrow">-></span>
            <span class="agent-loop-node">Act</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_agent_status(agent_result)

    col_run, col_info = st.columns([1, 2])
    with col_run:
        if st.button("Run full agent cycle", type="primary", use_container_width=True):
            result = ensure_agent_run(force=True)
            if result.schedule:
                st.session_state["schedule"] = result.schedule
            st.toast(result.summary)
            st.rerun()

    with col_info:
        st.markdown(
            """
            **What the agent does (observe -> decide -> act)**
            - **Observe:** finds tasks past deadline still pending, and incomplete past sessions  
            - **Decide:** plans mark-missed, priority recalc, and reschedule  
            - **Act:** applies `urgency * difficulty * hours + missed_penalty`, re-ranks, updates schedule  
            """
        )

    st.markdown("#### Latest decision trace")
    render_agent_trace(agent_result.steps)

    logs = get_agent_logs(limit=20)
    if logs:
        with st.expander("Agent history (database log)", expanded=False):
            st.dataframe(pd.DataFrame(logs), use_container_width=True, hide_index=True)

    if agent_result.schedule and agent_result.rescheduled:
        st.markdown("#### Schedule produced by agent")
        render_schedule_timeline(agent_result.schedule)


def render_tasks_tab() -> None:
    tasks = get_all_tasks()
    col_left, col_right = st.columns([1.35, 1], gap="large")

    with col_left:
        st.markdown("#### Task board")
        render_task_cards(tasks)

    with col_right:
        st.markdown("#### Manage")
        if not tasks:
            render_empty_state("Nothing to manage", "Create a task in the sidebar first.")
            return

        task_options = {f"{t.id} - {t.subject}": t.id for t in tasks}
        selected_label = st.selectbox("Select task", list(task_options.keys()))
        selected_id = task_options[selected_label]
        selected = next(t for t in tasks if t.id == selected_id)

        st.markdown(
            f"""
            **{selected.subject}**  
            Deadline: {selected.deadline} - Priority: {selected.priority_score:.1f}
            """
        )

        new_status = st.selectbox(
            "Status",
            STATUS_OPTIONS,
            index=STATUS_OPTIONS.index(selected.status)
            if selected.status in STATUS_OPTIONS
            else 0,
            format_func=format_status_label,
        )

        c1, c2 = st.columns(2)
        with c1:
            if st.button("Update status", use_container_width=True):
                update_task_status(selected_id, new_status)
                refresh_all_priorities()
                st.toast("Status saved")
                st.rerun()
        with c2:
            if st.button("Mark done", use_container_width=True):
                update_task_status(selected_id, "completed")
                refresh_all_priorities()
                st.toast("Marked completed")
                st.rerun()

        if st.button("Delete task", use_container_width=True, type="primary"):
            delete_task(selected_id)
            st.toast("Task removed")
            st.rerun()


def render_schedule_tab() -> None:
    refresh_all_priorities()
    active_tasks = rank_tasks(get_active_tasks())

    if not active_tasks:
        render_empty_state("No active tasks", "Add tasks with pending or in-progress status to build a schedule.")
        return

    btn_col, _ = st.columns([1, 3])
    with btn_col:
        if st.button("Generate schedule", type="primary", use_container_width=True):
            clear_future_sessions(today_str())
            schedule = generate_schedule(active_tasks)
            save_schedule_sessions(schedule)
            st.session_state["schedule"] = schedule
            st.toast("7-day schedule ready")
            st.rerun()

    schedule = st.session_state.get("schedule")
    if schedule is None:
        schedule = generate_schedule(active_tasks)
        st.session_state["schedule"] = schedule

    st.plotly_chart(get_weekly_schedule_chart(schedule), use_container_width=True)
    st.markdown("#### Daily breakdown")
    render_schedule_timeline(schedule)

    sessions = get_sessions_for_range(today_str(), week_end_str())
    if sessions:
        with st.expander("Saved sessions in database", expanded=False):
            st.dataframe(
                pd.DataFrame(sessions),
                use_container_width=True,
                hide_index=True,
            )


def render_recommendations_tab() -> None:
    refresh_all_priorities()
    tasks = get_active_tasks()
    recommendations = generate_recommendations(tasks)
    st.markdown("#### Personalized study tips")
    render_recommendation_cards(recommendations)

    st.markdown("#### Email alert")
    st.caption(get_email_config_status())
    recipient = st.text_input(
        "Send alert to",
        value=get_default_recipient(),
        placeholder="your-email@example.com",
    )
    if st.button("Send email alert", type="primary", use_container_width=False):
        result = send_email_alert(recipient, tasks, recommendations)
        if result.sent:
            st.success(result.message)
        else:
            st.error(result.message)


def render_analytics_tab() -> None:
    tasks = get_all_tasks()
    if not tasks:
        render_empty_state("No analytics yet", "Add tasks to unlock charts and insights.")
        return

    col1, col2 = st.columns(2, gap="large")
    with col1:
        st.plotly_chart(get_completion_chart(), use_container_width=True)
    with col2:
        st.plotly_chart(get_difficulty_distribution_chart(), use_container_width=True)

    st.plotly_chart(get_priority_bar_chart(), use_container_width=True)


def main() -> None:
    init_db()
    agent_result = ensure_agent_run()
    inject_global_styles()

    render_hero(agent_result)
    tasks = get_all_tasks()
    total, active, completed, missed_count, avg_priority = compute_dashboard_stats(tasks)
    render_kpi_row(total, active, completed, missed_count, avg_priority)

    render_sidebar()

    tab_agent, tab_tasks, tab_schedule, tab_recommendations, tab_analytics = st.tabs(
        ["Agent", "Tasks", "Schedule", "Insights", "Analytics"]
    )

    with tab_agent:
        render_agent_tab(agent_result)
    with tab_tasks:
        render_tasks_tab()
    with tab_schedule:
        render_schedule_tab()
    with tab_recommendations:
        render_recommendations_tab()
    with tab_analytics:
        render_analytics_tab()


if __name__ == "__main__":
    main()
