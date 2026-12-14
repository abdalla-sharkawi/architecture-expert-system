import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Software Architecture Advisor",
    page_icon="🏗️",
    layout="wide",
)

# ---------- 1) Input Features ----------
FEATURES = {
    "team_size": {
        "label": "1. Engineering Team Size",
        "help": "Total number of developers working on the system. Larger teams often need decoupled codebases to avoid merge conflicts.",
        "options": {
            "small": "Small (1–5 developers)",
            "medium": "Medium (6–20 developers)",
            "large": "Large (20+ developers / multiple squads)",
        },
    },
    "traffic": {
        "label": "2. Expected Traffic Volume",
        "help": "Overall request load and concurrency expected in production.",
        "options": {
            "low": "Low / Moderate (internal tools, early-stage apps)",
            "high": "High (consumer-scale traffic, heavy concurrent load)",
        },
    },
    "independent_scaling": {
        "label": "3. Independent Component Scaling",
        "help": "Whether specific modules need to scale independently from the rest of the application.",
        "options": {
            "yes": "Yes — individual services must scale independently",
            "no": "No — scaling the entire app together is sufficient",
        },
    },
    "realtime": {
        "label": "4. Real-Time / Event-Driven Needs",
        "help": "Whether the system relies on instant updates, live notifications, or asynchronous event pipelines.",
        "options": {
            "yes": "Yes — requires low-latency event streams or live updates",
            "no": "No — standard request/response workflows are fine",
        },
    },
    "workload_pattern": {
        "label": "5. Traffic & Workload Pattern",
        "help": "How predictable your traffic is over time. Spiky workloads benefit from pay-per-use infrastructure.",
        "options": {
            "steady": "Steady / Predictable (consistent daily usage)",
            "spiky": "Spiky / Unpredictable (flash sales, bursts, idle periods)",
        },
    },
    "domain_complexity": {
        "label": "6. Business Domain Complexity",
        "help": "Number of distinct business workflows, rules, and bounded contexts.",
        "options": {
            "low": "Low (straightforward CRUD, simple business rules)",
            "high": "High (complex workflows, multiple bounded contexts)",
        },
    },
    "time_to_market": {
        "label": "7. Target Time-to-Market",
        "help": "How urgently the initial version needs to launch.",
        "options": {
            "fast": "Fast (MVP / rapid launch is the top priority)",
            "normal": "Normal (standard timeline with room for upfront design)",
        },
    },
}
ATTRIBUTES = list(FEATURES.keys())

# ---------- 2) Architecture Knowledge for the Lobby ----------
ARCHITECTURES = {
    "Monolith": {
        "icon": "🧱",
        "summary": "One codebase, one deployable unit.",
        "description": "All features live in a single application that
