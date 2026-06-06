"""Visual theme: custom CSS and Plotly styling."""

import streamlit as st

COLORS = {
    "bg": "#0f1419",
    "surface": "#1a2332",
    "surface_hover": "#243044",
    "border": "#2d3a4f",
    "text": "#e8edf4",
    "muted": "#8b9cb3",
    "accent": "#6366f1",
    "accent_soft": "rgba(99, 102, 241, 0.15)",
    "success": "#22c55e",
    "warning": "#f59e0b",
    "danger": "#ef4444",
    "info": "#38bdf8",
}

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="DM Sans, system-ui, sans-serif", color=COLORS["text"], size=13),
    title=dict(font=dict(size=16, color=COLORS["text"])),
    margin=dict(l=24, r=24, t=48, b=24),
    colorway=["#6366f1", "#818cf8", "#a5b4fc", "#22c55e", "#f59e0b", "#38bdf8"],
    xaxis=dict(gridcolor=COLORS["border"], linecolor=COLORS["border"], zerolinecolor=COLORS["border"]),
    yaxis=dict(gridcolor=COLORS["border"], linecolor=COLORS["border"], zerolinecolor=COLORS["border"]),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor=COLORS["border"]),
)


def inject_global_styles() -> None:
    c = COLORS
    st.markdown(
        f"""
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;1,9..40,400&display=swap" rel="stylesheet">

        <style>
        :root {{
            --bg: {c["bg"]};
            --surface: {c["surface"]};
            --border: {c["border"]};
            --text: {c["text"]};
            --muted: {c["muted"]};
            --accent: {c["accent"]};
            --accent-soft: {c["accent_soft"]};
        }}

        .stApp {{
            background: linear-gradient(165deg, #0a0e14 0%, {c["bg"]} 40%, #121a26 100%);
            font-family: "DM Sans", system-ui, sans-serif;
        }}

        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, {c["surface"]} 0%, #151d2b 100%);
            border-right: 1px solid {c["border"]};
        }}

        [data-testid="stSidebar"] .stMarkdown h1,
        [data-testid="stSidebar"] .stMarkdown h2,
        [data-testid="stSidebar"] .stMarkdown h3 {{
            color: {c["text"]} !important;
            font-weight: 600;
        }}

        h1, h2, h3, p, label, span {{
            font-family: "DM Sans", system-ui, sans-serif !important;
        }}

        .block-container {{
            padding-top: 1.5rem;
            max-width: 1200px;
        }}

        [data-testid="stMetricValue"] {{
            font-size: 1.75rem !important;
            font-weight: 700 !important;
            color: {c["text"]} !important;
        }}

        [data-testid="stMetricLabel"] {{
            color: {c["muted"]} !important;
            font-size: 0.8rem !important;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }}

        .stTabs [data-baseweb="tab-list"] {{
            gap: 8px;
            background: {c["surface"]};
            border-radius: 12px;
            padding: 6px;
            border: 1px solid {c["border"]};
        }}

        .stTabs [data-baseweb="tab"] {{
            border-radius: 8px;
            color: {c["muted"]};
            font-weight: 500;
            padding: 10px 20px;
        }}

        .stTabs [aria-selected="true"] {{
            background: {c["accent_soft"]} !important;
            color: {c["accent"]} !important;
        }}

        .stButton > button {{
            border-radius: 10px;
            font-weight: 600;
            border: 1px solid {c["border"]};
            background: {c["surface"]};
            color: {c["text"]};
            transition: all 0.15s ease;
        }}

        .stButton > button:hover {{
            border-color: {c["accent"]};
            background: {c["accent_soft"]};
            color: {c["text"]};
        }}

        .stButton > button[kind="primary"] {{
            background: linear-gradient(135deg, {c["accent"]} 0%, #4f46e5 100%);
            border: none;
            color: white;
        }}

        div[data-testid="stExpander"] {{
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-radius: 12px;
        }}

        .stAlert {{
            border-radius: 12px;
            border: 1px solid {c["border"]};
        }}

        #MainMenu, footer, header {{
            visibility: hidden;
        }}

        .hero-wrap {{
            margin-bottom: 1.5rem;
        }}

        .hero-title {{
            font-size: 2rem;
            font-weight: 700;
            color: {c["text"]};
            margin: 0 0 0.35rem 0;
            letter-spacing: -0.02em;
        }}

        .hero-title span {{
            background: linear-gradient(135deg, #a5b4fc, {c["accent"]});
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }}

        .hero-sub {{
            color: {c["muted"]};
            font-size: 0.95rem;
            margin: 0;
        }}

        .kpi-grid {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 14px;
            margin-bottom: 1.5rem;
        }}

        @media (max-width: 900px) {{
            .kpi-grid {{ grid-template-columns: repeat(2, 1fr); }}
        }}

        .kpi-card {{
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-radius: 14px;
            padding: 1.1rem 1.25rem;
            position: relative;
            overflow: hidden;
        }}

        .kpi-card::before {{
            content: "";
            position: absolute;
            top: 0; left: 0; right: 0;
            height: 3px;
            background: var(--kpi-accent, {c["accent"]});
        }}

        .kpi-label {{
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: {c["muted"]};
            margin-bottom: 0.35rem;
        }}

        .kpi-value {{
            font-size: 1.85rem;
            font-weight: 700;
            color: {c["text"]};
            line-height: 1.1;
        }}

        .kpi-hint {{
            font-size: 0.78rem;
            color: {c["muted"]};
            margin-top: 0.35rem;
        }}

        .task-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 14px;
            margin: 1rem 0;
        }}

        .task-card {{
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-radius: 14px;
            padding: 1.15rem 1.2rem;
            transition: border-color 0.15s, transform 0.15s;
        }}

        .task-card:hover {{
            border-color: {c["accent"]};
            transform: translateY(-2px);
        }}

        .task-subject {{
            font-size: 1.05rem;
            font-weight: 600;
            color: {c["text"]};
            margin: 0 0 0.5rem 0;
        }}

        .task-meta {{
            display: flex;
            flex-wrap: wrap;
            gap: 8px;
            margin-bottom: 0.75rem;
        }}

        .pill {{
            font-size: 0.72rem;
            font-weight: 600;
            padding: 4px 10px;
            border-radius: 999px;
            text-transform: uppercase;
            letter-spacing: 0.03em;
        }}

        .pill-pending {{ background: rgba(56, 189, 248, 0.15); color: #38bdf8; }}
        .pill-in_progress {{ background: rgba(99, 102, 241, 0.2); color: #a5b4fc; }}
        .pill-completed {{ background: rgba(34, 197, 94, 0.15); color: #4ade80; }}
        .pill-missed {{ background: rgba(239, 68, 68, 0.15); color: #f87171; }}

        .priority-bar-wrap {{
            margin-top: 0.5rem;
        }}

        .priority-label {{
            display: flex;
            justify-content: space-between;
            font-size: 0.75rem;
            color: {c["muted"]};
            margin-bottom: 4px;
        }}

        .priority-bar {{
            height: 6px;
            background: {c["border"]};
            border-radius: 999px;
            overflow: hidden;
        }}

        .priority-fill {{
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, {c["accent"]}, #818cf8);
        }}

        .rec-card {{
            display: flex;
            gap: 14px;
            align-items: flex-start;
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-left: 4px solid var(--rec-accent);
            border-radius: 12px;
            padding: 1rem 1.15rem;
            margin-bottom: 10px;
        }}

        .rec-icon {{
            font-size: 1.35rem;
            line-height: 1;
        }}

        .rec-body strong {{
            display: block;
            color: {c["text"]};
            font-size: 0.9rem;
            margin-bottom: 4px;
        }}

        .rec-body p {{
            margin: 0;
            color: {c["muted"]};
            font-size: 0.88rem;
            line-height: 1.45;
        }}

        .schedule-row {{
            display: grid;
            grid-template-columns: 100px 1fr;
            gap: 16px;
            align-items: start;
            padding: 12px 0;
            border-bottom: 1px solid {c["border"]};
        }}

        .schedule-row:last-child {{ border-bottom: none; }}

        .schedule-day {{
            font-weight: 700;
            color: {c["accent"]};
            font-size: 0.85rem;
        }}

        .schedule-date {{
            color: {c["muted"]};
            font-size: 0.75rem;
        }}

        .session-chip {{
            display: inline-block;
            background: {c["accent_soft"]};
            border: 1px solid rgba(99, 102, 241, 0.3);
            color: {c["text"]};
            padding: 6px 12px;
            border-radius: 8px;
            font-size: 0.82rem;
            margin: 4px 6px 4px 0;
        }}

        .empty-state {{
            text-align: center;
            padding: 3rem 2rem;
            background: {c["surface"]};
            border: 1px dashed {c["border"]};
            border-radius: 16px;
            color: {c["muted"]};
        }}

        .empty-state .empty-icon {{
            font-size: 2.5rem;
            margin-bottom: 0.75rem;
        }}

        .sidebar-brand {{
            padding: 0.5rem 0 1.25rem 0;
            border-bottom: 1px solid {c["border"]};
            margin-bottom: 1rem;
        }}

        .sidebar-brand h3 {{
            margin: 0;
            font-size: 1.1rem;
            color: {c["text"]} !important;
        }}

        .sidebar-brand p {{
            margin: 0.25rem 0 0 0;
            font-size: 0.78rem;
            color: {c["muted"]} !important;
        }}

        .agent-banner {{
            background: linear-gradient(90deg, rgba(99, 102, 241, 0.15), rgba(56, 189, 248, 0.08));
            border: 1px solid rgba(99, 102, 241, 0.4);
            border-radius: 12px;
            padding: 0.85rem 1.1rem;
            margin-bottom: 1.25rem;
            color: {c["text"]};
            font-size: 0.9rem;
        }}

        .agent-status-card {{
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-radius: 14px;
            padding: 1.1rem 1.25rem;
            margin-bottom: 1rem;
            border-top: 3px solid var(--kpi-accent, {c["accent"]});
        }}

        .agent-status-row {{
            display: flex;
            align-items: center;
            gap: 10px;
            color: {c["text"]};
        }}

        .agent-status-dot {{
            width: 10px;
            height: 10px;
            border-radius: 50%;
            box-shadow: 0 0 8px var(--kpi-accent);
        }}

        .agent-status-summary {{
            margin: 0.5rem 0 0 0;
            color: {c["muted"]};
            font-size: 0.88rem;
        }}

        .agent-trace {{
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-radius: 14px;
            padding: 12px 16px;
        }}

        .agent-step {{
            display: flex;
            gap: 14px;
            padding: 10px 0;
            border-bottom: 1px solid {c["border"]};
        }}

        .agent-step:last-child {{ border-bottom: none; }}

        .agent-step-num {{
            width: 28px;
            height: 28px;
            border-radius: 8px;
            background: {c["accent_soft"]};
            color: {c["accent"]};
            font-weight: 700;
            font-size: 0.8rem;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}

        .agent-step-body strong {{
            display: block;
            color: {c["text"]};
            font-size: 0.88rem;
            margin: 4px 0;
            text-transform: capitalize;
        }}

        .agent-step-body p {{
            margin: 0;
            color: {c["muted"]};
            font-size: 0.82rem;
        }}

        .agent-loop-diagram {{
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 12px;
            flex-wrap: wrap;
            padding: 1rem;
            margin-bottom: 1rem;
            background: {c["surface"]};
            border: 1px solid {c["border"]};
            border-radius: 14px;
        }}

        .agent-loop-node {{
            padding: 8px 16px;
            border-radius: 10px;
            background: {c["accent_soft"]};
            border: 1px solid rgba(99, 102, 241, 0.35);
            color: {c["text"]};
            font-weight: 600;
            font-size: 0.85rem;
        }}

        .agent-loop-arrow {{
            color: {c["muted"]};
            font-size: 1.2rem;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def apply_chart_theme(fig):
    fig.update_layout(**PLOTLY_LAYOUT)
    return fig
