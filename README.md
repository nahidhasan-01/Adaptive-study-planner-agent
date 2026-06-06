# Adaptive Study Planner Agent

An intelligent Streamlit application with an **autonomous adaptive agent** that perceives your study data, decides what to fix, and acts by updating priorities and rescheduling missed work.

**Student:** Joy Nahid Hasan  
**ID:** 23013102

## Features

- **Adaptive Study Planner Agent** (`adaptive_agent.py`) - Autonomous loop:
  1. **Observe** - Scan tasks past deadline still pending, and incomplete past sessions
  2. **Decide** - Plan mark-missed, priority recalc (`urgency * difficulty * hours + missed_penalty`), reschedule
  3. **Act** - Execute, re-rank tasks, update schedule, log to `agent_logs`
- **Task management** - Add, update, complete, and delete study tasks
- **Priority engine** - Scores tasks by deadline urgency, difficulty, and workload
- **Weekly scheduler** - Distributes study blocks across 7 days (max 6 hours/day)
- **Recommendations** - Context-aware study suggestions
- **Analytics dashboard** - Plotly charts for completion, priority, and workload

## Setup

```bash
cd adaptive_study_planner
pip install -r requirements.txt
streamlit run app.py
```

The app opens at [http://localhost:8501](http://localhost:8501).

## Email Alerts

The Insights tab can send the current urgent recommendations by email. Configure SMTP before starting the app.

PowerShell example:

```powershell
$env:SMTP_HOST="smtp.gmail.com"
$env:SMTP_PORT="587"
$env:SMTP_USER="your-email@gmail.com"
$env:SMTP_PASSWORD="your-gmail-app-password"
$env:ALERT_EMAIL_TO="receiver@example.com"
python -m streamlit run app.py
```

For Gmail, use an app password instead of your normal account password.

## Project Structure

```
app.py              # Main dashboard (Streamlit + custom UI layer)
email_alerts.py     # SMTP email alert sender
ui/
  theme.py          # Dark theme CSS, Plotly styling
  components.py     # Card layouts, KPIs, timeline HTML
database.py         # SQLite schema and queries
models.py           # Task data model
priority_engine.py  # Priority scoring logic
scheduler.py        # 7-day schedule generator
adaptive_agent.py   # Missed session detection
recommender.py      # Study recommendations
analytics.py        # Themed Plotly charts
utils.py            # Shared helpers
requirements.txt
```

## Module Overview

| Module | Purpose |
|--------|---------|
| `database.py` | SQLite tables for tasks and study sessions |
| `email_alerts.py` | Sends recommendation alerts with SMTP settings |
| `priority_engine.py` | Computes and ranks task priority scores |
| `scheduler.py` | Allocates study hours by priority and deadline |
| `adaptive_agent.py` | `StudyPlannerAgent`: observe -> decide -> act; auto-runs on load |
| `recommender.py` | Generates urgency and workload tips |
| `analytics.py` | Builds dashboard visualizations |

## Usage Tips

1. Add tasks from the sidebar with subject, deadline, difficulty, and hours.
2. Open the **Agent** tab to see the decision trace and run the agent manually.
3. The agent runs automatically on each page load (detect -> reschedule if needed).
4. Open **Schedule** to view or regenerate the 7-day plan.
5. Check **Insights** for urgent or difficult tasks.
6. Use **Analytics** to track completion and priority distribution.

## Notes

- The SQLite database (`study_planner.db`) is created automatically on first run.
- Past incomplete sessions are marked as missed when the app loads.
