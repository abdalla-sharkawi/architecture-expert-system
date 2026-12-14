import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Software Architecture Advisor | Rule-Based Expert System",
    page_icon="🏗️",
    layout="centered",
)

# ---------- 1) Feature Definitions, Descriptions & Option Labels ----------
FEATURES = {
    "team_size": {
        "label": "1. Engineering Team Size",
        "help": "Total number of developers working on the system. Larger teams often need decoupled codebases to avoid merge conflicts and coordination bottlenecks.",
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
        "help": "Whether specific modules (e.g., video processing or checkout) need to scale independently from the rest of the application.",
        "options": {
            "yes": "Yes — individual services must scale independently",
            "no": "No — scaling the entire app together is sufficient",
        },
    },
    "realtime": {
        "label": "4. Real-Time / Event-Driven Needs",
        "help": "Whether the system relies on instant streaming updates, live notifications, or asynchronous event pipelines.",
        "options": {
            "yes": "Yes — requires low-latency event streams or live updates",
            "no": "No — standard request/response workflows are fine",
        },
    },
    "workload_pattern": {
        "label": "5. Traffic & Workload Pattern",
        "help": "How predictable your traffic is over time. Spiky workloads benefit from elastic, pay-per-use infrastructure.",
        "options": {
            "steady": "Steady / Predictable (consistent daily usage)",
            "spiky": "Spiky / Unpredictable (flash sales, cron bursts, idle periods)",
        },
    },
    "domain_complexity": {
        "label": "6. Business Domain Complexity",
        "help": "Number of distinct business workflows, rules, and bounded contexts within the software.",
        "options": {
            "low": "Low (straightforward CRUD, simple business rules)",
            "high": "High (complex workflows, multiple bounded contexts)",
        },
    },
    "time_to_market": {
        "label": "7. Target Time-to-Market",
        "help": "How urgently the initial version needs to launch.",
        "options": {
            "fast": "Fast (MVP / rapid launch is top priority)",
            "normal": "Normal (standard delivery timeline with room for upfront design)",
        },
    },
}

ATTRIBUTES = list(FEATURES.keys())


# ---------- 2) Load Knowledge Base (Cached) ----------
@st.cache_data
def load_rules():
    rules = pd.read_csv("architecture_rules_clean.csv", dtype=str)
    rules["priority"] = rules["priority"].astype(int)
    return rules


rules = load_rules()


# ---------- 3) Inference Engine ----------
def rule_matches(rule, facts):
    for attr in ATTRIBUTES:
        condition = rule[attr]
        if condition == "any":
            continue
        if facts.get(attr) != condition:
            return False
    return True


def infer(facts):
    fired = [rule for _, rule in rules.iterrows() if rule_matches(rule, facts)]
    fired.sort(key=lambda r: r["priority"], reverse=True)
    return fired


def format_triggered_conditions(rule):
    conditions = [
        f"`{attr} = {rule[attr]}`"
        for attr in ATTRIBUTES
        if rule[attr] != "any"
    ]
    return ", ".join(conditions) if conditions else "Default fallback (all `any`)"


# ---------- 4) User Interface ----------
st.title("🏗️ Software Architecture Advisor: Rule-Based Expert System")
st.markdown(
    """
    This expert system recommends the most suitable **software architecture pattern** 
    (e.g., *Monolith, Modular Monolith, Microservices, Event-Driven, Serverless, or Layered*) 
    based on your project's team, traffic, and domain constraints. 
    
    Hover over the **`?`** icon next to any feature for guidance, then run the inference engine 
    to see the top recommendation and the reasoning behind it.
    """
)

st.divider()

facts = {}
col1, col2 = st.columns(2)

for i, attr in enumerate(ATTRIBUTES):
    meta = FEATURES[attr]
    container = col1 if i % 2 == 0 else col2
    with container:
        facts[attr] = st.selectbox(
            label=meta["label"],
            options=list(meta["options"].keys()),
            format_func=lambda key, opts=meta["options"]: opts[key],
            help=meta["help"],
            key=attr,
        )

st.write("")
if st.button("🔍 Analyze & Recommend Architecture", type="primary", use_container_width=True):
    fired = infer(facts)

    if not fired:
        st.warning(
            "⚠️ **No matching rule found** for this exact combination of inputs. "
            "Consider adding a fallback rule (`priority = 1`, all `any`) to `architecture_rules_clean.csv`."
        )
    else:
        best = fired[0]
        st.success(f"✅ **Recommended Architecture:** {best['architecture']}")

        st.markdown(f"**Why this fits:** {best['reason']}")
        st.markdown(f"**Triggered Conditions:** {format_triggered_conditions(best)}")
        st.markdown(f"**Reference:** *{best['source']}*")
        st.caption(f"Fired Rule: `{best['rule_id']}` | Priority Weight: `{best['priority']}`")

        if len(fired) > 1:
            st.divider()
            st.markdown("**Alternative Matching Rules (Lower Priority):**")
            for r in fired[1:]:
                st.markdown(
                    f"- **{r['architecture']}** (`{r['rule_id']}`, Priority `{r['priority']}`): "
                    f"{r['reason']} *(Matched: {format_triggered_conditions(r)})*"
                )

# ---------- 5) Knowledge Base Inspector ----------
st.write("")
with st.expander("📚 Inspect Full Knowledge Base (`architecture_rules_clean.csv`)"):
    st.dataframe(rules, use_container_width=True, hide_index=True)
