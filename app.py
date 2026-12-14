import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Software Architecture Advisor",
    page_icon="🏗️",
    layout="wide",
)

# =====================================================================
# 1) Input features (the 5 driver questions; team and traffic are numeric)
# =====================================================================
FEATURES = {
    "team_size": {
        "label": "Team size (category)",
        "help": "Derived automatically from the number of developers you enter.",
        "options": {
            "small": "Small (1–5 developers)",
            "medium": "Medium (6–20 developers)",
            "large": "Large (20+ developers)",
        },
    },
    "traffic": {
        "label": "Traffic level (category)",
        "help": "Derived automatically from the peak requests per second you enter.",
        "options": {
            "low": "Low (under 100 requests/second)",
            "high": "High (100 requests/second or more)",
        },
    },
    "independent_scaling": {
        "label": "Independent component scaling",
        "help": "Whether specific modules need to scale independently from the rest of the application.",
        "options": {
            "yes": "Yes — individual services must scale independently",
            "no": "No — scaling the entire app together is sufficient",
        },
    },
    "realtime": {
        "label": "Real-time / event-driven needs",
        "help": "Whether the system relies on instant updates, live notifications, or asynchronous event pipelines.",
        "options": {
            "yes": "Yes — requires low-latency event streams or live updates",
            "no": "No — standard request/response workflows are fine",
        },
    },
    "workload_pattern": {
        "label": "Traffic & workload pattern",
        "help": "How predictable your traffic is over time. Spiky workloads benefit from pay-per-use infrastructure.",
        "options": {
            "steady": "Steady / predictable (consistent daily usage)",
            "spiky": "Spiky / unpredictable (flash sales, bursts, idle periods)",
        },
    },
    "domain_complexity": {
        "label": "Business domain complexity",
        "help": "Number of distinct business workflows, rules, and bounded contexts.",
        "options": {
            "low": "Low (straightforward CRUD, simple business rules)",
            "high": "High (complex workflows, multiple bounded contexts)",
        },
    },
    "time_to_market": {
        "label": "Target time-to-market",
        "help": "How urgently the initial version needs to launch.",
        "options": {
            "fast": "Fast (MVP / rapid launch is the top priority)",
            "normal": "Normal (standard timeline with room for upfront design)",
        },
    },
}
ATTRIBUTES = list(FEATURES.keys())
DRIVER_ATTRIBUTES = [a for a in ATTRIBUTES if a not in ("team_size", "traffic")]

# =====================================================================
# 2) Architecture knowledge (used by the Lobby and the Advisor)
# =====================================================================
ARCHITECTURES = {
    "Monolith": {
        "icon": "🧱",
        "summary": "One codebase, one deployable unit.",
        "description": "All features live in a single application that is built and deployed together, usually sharing one database.",
        "best_for": "Small teams, MVPs, and products with modest traffic where speed of delivery matters most.",
        "pros": ["Simple to develop, test, and deploy", "Low operational overhead", "Easy debugging with one process"],
        "cons": ["Code can become tangled as it grows", "Must scale the whole app even if one part is busy", "Long-term changes can slow down"],
        "example": "A small booking website for a clinic, with one codebase and one database.",
    },
    "Modular Monolith": {
        "icon": "🧩",
        "summary": "One deployable unit, with strict internal module boundaries.",
        "description": "The application is still deployed as one unit, but it is divided into well-defined modules that communicate through explicit interfaces and do not reach into each other's data.",
        "best_for": "Growing products and mid-sized teams that want clean structure without the cost of distributed systems.",
        "pros": ["Clear boundaries that keep code maintainable", "Simple deployment, like a monolith", "Easy path to extract services later"],
        "cons": ["Requires discipline to enforce boundaries", "Still scales as a single unit", "One shared database can become a bottleneck"],
        "example": "An e-commerce platform with separate internal modules for catalog, orders, and payments.",
    },
    "Layered": {
        "icon": "🥞",
        "summary": "Code is organized into horizontal layers.",
        "description": "Typically presentation, business logic, and data access layers, where each layer only talks to the one directly below it.",
        "best_for": "Traditional business applications and teams familiar with classic enterprise patterns.",
        "pros": ["Familiar and easy to understand", "Clear separation of concerns", "Works well for simple domains"],
        "cons": ["Layers can become rigid and slow to change", "Business logic may leak across layers", "Limited scalability for complex systems"],
        "example": "An internal HR system with a web UI, a service layer for rules, and a database layer.",
    },
    "Microservices": {
        "icon": "🔀",
        "summary": "Many small services, each independently deployable.",
        "description": "The system is split by business capability. Each service owns its own data, is deployed independently, and communicates over the network, usually through APIs.",
        "best_for": "Large organizations with multiple teams that need independent scaling and release cycles.",
        "pros": ["Teams can deploy independently", "Scale only the services that need it", "Technology choices can differ per service"],
        "cons": ["High operational complexity", "Network failures and distributed data are hard", "Requires mature DevOps and monitoring"],
        "example": "A streaming platform with separate services for accounts, video processing, and recommendations.",
    },
    "Event-Driven": {
        "icon": "📡",
        "summary": "Components communicate by producing and reacting to events.",
        "description": "Services publish events to a message broker (such as Kafka or RabbitMQ), and other services consume them asynchronously. This enables real-time reactions and loose coupling.",
        "best_for": "Real-time systems, notifications, streaming data, and workflows that react to changes as they happen.",
        "pros": ["Loose coupling between producers and consumers", "Supports real-time and asynchronous processing", "Scales well with high event volumes"],
        "cons": ["Harder to trace and debug event flows", "Eventual consistency can confuse users", "Requires careful event design and versioning"],
        "example": "A ride-sharing app where a 'ride requested' event triggers driver matching, pricing, and notifications.",
    },
    "Serverless": {
        "icon": "☁️",
        "summary": "Functions run on managed cloud infrastructure, billed per execution.",
        "description": "Code is split into functions triggered by events or requests. The cloud provider manages servers, scales automatically, and can scale to zero when idle.",
        "best_for": "Spiky or unpredictable workloads, small teams, and teams that want to avoid managing servers.",
        "pros": ["No server management", "Automatic scaling, including to zero", "Pay only for what runs"],
        "cons": ["Vendor lock-in risk", "Cold-start latency", "Harder to test locally and to monitor"],
        "example": "An image-resize service that runs only when users upload photos.",
    },
}

COMPARISON = pd.DataFrame([
    {"Architecture": "Monolith", "Ideal Team": "Small", "Scaling": "Whole app", "Operational Complexity": "Low", "Deployment": "One unit", "Time-to-Market": "Fastest"},
    {"Architecture": "Modular Monolith", "Ideal Team": "Small–Medium", "Scaling": "Whole app", "Operational Complexity": "Low–Medium", "Deployment": "One unit", "Time-to-Market": "Fast"},
    {"Architecture": "Layered", "Ideal Team": "Small–Medium", "Scaling": "Whole app", "Operational Complexity": "Low", "Deployment": "One unit", "Time-to-Market": "Fast"},
    {"Architecture": "Microservices", "Ideal Team": "Large", "Scaling": "Per service", "Operational Complexity": "High", "Deployment": "Many services", "Time-to-Market": "Slower"},
    {"Architecture": "Event-Driven", "Ideal Team": "Medium–Large", "Scaling": "Per consumer", "Operational Complexity": "High", "Deployment": "Services + broker", "Time-to-Market": "Slower"},
    {"Architecture": "Serverless", "Ideal Team": "Small–Medium", "Scaling": "Automatic per function", "Operational Complexity": "Medium", "Deployment": "Cloud functions", "Time-to-Market": "Fast"},
])

# =====================================================================
# 3) Knowledge base
# =====================================================================
@st.cache_data
def load_rules():
    rules = pd.read_csv("architecture_rules_clean.csv", dtype=str)
    rules["priority"] = rules["priority"].astype(int)
    return rules


rules = load_rules()

# =====================================================================
# 4) Inference engine
# =====================================================================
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


def conditions_text(rule):
    parts = [f"`{attr} = {rule[attr]}`" for attr in ATTRIBUTES if rule[attr] != "any"]
    return ", ".join(parts) if parts else "default fallback"


def build_ranking(fired):
    best_per_arch = {}
    for r in fired:  # fired is sorted by priority, so the first match is the best
        best_per_arch.setdefault(r["architecture"], r)
    df = pd.DataFrame([
        {
            "Architecture": arch,
            "Best Priority": int(r["priority"]),
            "Rule": r["rule_id"],
            "Reason": r["reason"],
        }
        for arch, r in best_per_arch.items()
    ])
    return df.sort_values("Best Priority", ascending=False).reset_index(drop=True)


def to_categories(developers, requests_per_second):
    if developers <= 5:
        team = "small"
    elif developers <= 20:
        team = "medium"
    else:
        team = "large"
    traffic = "low" if requests_per_second < 100 else "high"
    return team, traffic


def build_report(meta, facts, fired):
    best = fired[0]
    lines = [
        f"# Architecture Recommendation: {meta['name'] or 'Untitled Project'}",
        "",
        "## Project Description",
        meta["description"] or "_No description provided._",
        "",
        "## Project Profile",
        f"- Number of developers: {meta['developers']}",
        f"- Peak requests per second: {meta['rps']}",
    ]
    for attr in DRIVER_ATTRIBUTES:
        lines.append(f"- {FEATURES[attr]['label']}: {FEATURES[attr]['options'][facts[attr]]}")
    lines += [
        "",
        "## Recommendation",
        f"**{best['architecture']}**",
        "",
        f"Reason: {best['reason']}",
        f"Source: {best['source']}",
        f"Rule: {best['rule_id']} (priority {best['priority']})",
        "",
        "## All Matching Rules",
    ]
    for r in fired:
        lines.append(f"- {r['architecture']} ({r['rule_id']}, priority {r['priority']}): {r['reason']}")
    lines += [
        "",
        "---",
        "This is a rule-based starting point for discussion, not a final architectural decision.",
    ]
    return "\n".join(lines)


# =====================================================================
# 5) Pages
# =====================================================================
def render_lobby():
    st.title("🏗️ Software Architecture Advisor")
    st.markdown(
        "This expert system helps you choose a **software architecture pattern** for your project, "
        "based on your team, traffic, and domain. It applies a knowledge base of rules drawn from "
        "well-known references, and explains every decision it makes."
    )

    c1, c2, c3 = st.columns(3)
    c1.metric("Architecture patterns", len(ARCHITECTURES))
    c2.metric("Decision rules", len(rules))
    c3.metric("Profile questions", len(ATTRIBUTES))

    st.subheader("How it works")
    s1, s2, s3 = st.columns(3)
    s1.markdown("**1. Describe your project**\n\nEnter your team size, traffic, and requirements.")
    s2.markdown("**2. Run the engine**\n\nThe rules that match your profile are identified and ranked by priority.")
    s3.markdown("**3. Understand the result**\n\nSee the recommendation, the reasoning, the alternatives, and download a report.")

    st.subheader("The six architecture patterns")
    st.caption("Expand any pattern to learn what it is, when it fits, and what it costs.")
    for name, info in ARCHITECTURES.items():
        with st.expander(f"{info['icon']} {name}: {info['summary']}"):
            st.markdown(info["description"])
            st.markdown(f"**Best for:** {info['best_for']}")
            left, right = st.columns(2)
            with left:
                st.markdown("**Strengths**")
                for p in info["pros"]:
                    st.markdown(f"- {p}")
            with right:
                st.markdown("**Trade-offs**")
                for c in info["cons"]:
                    st.markdown(f"- {c}")
            st.markdown(f"**Example:** {info['example']}")

    st.subheader("Quick comparison")
    st.dataframe(COMPARISON, hide_index=True, use_container_width=True)


def render_advisor():
    st.title("🔍 Architecture Advisor")
    st.caption("Describe your project, answer the questions, then run the engine.")

    with st.form("advisor_form"):
        st.subheader("1. Project information")
        name = st.text_input("Project name", placeholder="e.g. Campus Food Delivery App")
        description = st.text_area(
            "Describe your project",
            placeholder="What does it do? Who uses it? What is the hardest part?",
            height=110,
        )

        c1, c2 = st.columns(2)
        developers = c1.number_input(
            "Number of developers", min_value=1, max_value=500, value=4, step=1,
            help="Up to 5 is small, 6 to 20 is medium, more than 20 is large.",
        )
        rps = c2.number_input(
            "Expected peak requests per second", min_value=0, max_value=1_000_000, value=20, step=10,
            help="Under 100 is low, 100 or more is high.",
        )

        st.subheader("2. Architecture drivers")
        cols = st.columns(2)
        selections = {}
        for i, attr in enumerate(DRIVER_ATTRIBUTES):
            meta_attr = FEATURES[attr]
            with cols[i % 2]:
                selections[attr] = st.selectbox(
                    label=meta_attr["label"],
                    options=list(meta_attr["options"].keys()),
                    format_func=lambda key, opts=meta_attr["options"]: opts[key],
                    help=meta_attr["help"],
                    key=f"f_{attr}",
                )

        submitted = st.form_submit_button("🔍 Analyze", type="primary", use_container_width=True)

    if submitted:
        team, traffic = to_categories(developers, rps)
        facts = {"team_size": team, "traffic": traffic, **selections}
        meta = {
            "name": name.strip(),
            "description": description.strip(),
            "developers": int(developers),
            "rps": int(rps),
        }
        st.session_state["result"] = {"facts": facts, "fired": infer(facts), "meta": meta}

    result = st.session_state.get("result")
    if result is None:
        st.info("Enter your project information and press **Analyze**.")
        return

    facts, fired, meta = result["facts"], result["fired"], result["meta"]

    st.header(f"📁 {meta['name'] or 'Untitled Project'}")
    if meta["description"]:
        st.markdown(f"> {meta['description']}")

    with st.expander("🔄 How your inputs were interpreted", expanded=True):
        st.table(pd.DataFrame([
            {"Input": "Number of developers", "Your value": meta["developers"],
             "Engine value": f"team_size = {facts['team_size']}"},
            {"Input": "Peak requests per second", "Your value": meta["rps"],
             "Engine value": f"traffic = {facts['traffic']}"},
        ]))

    if not fired:
        st.warning(
            "⚠️ No rule matches this exact profile. Add a rule to "
            "`architecture_rules_clean.csv` that covers this combination."
        )
        return

    best = fired[0]
    info = ARCHITECTURES.get(best["architecture"], {})
    ranking = build_ranking(fired)

    st.success(f"{info.get('icon', '')} **Recommended architecture: {best['architecture']}**")

    m1, m2, m3 = st.columns(3)
    m1.metric("Top priority", int(best["priority"]))
    m2.metric("Matching rules", len(fired))
    m3.metric("Candidate architectures", len(ranking))

    st.markdown(f"**Why this fits:** {best['reason']}")
    st.markdown(f"**Source:** *{best['source']}* · Rule `{best['rule_id']}`")
    if info.get("description"):
        st.markdown(f"**About {best['architecture']}:** {info['description']}")

    st.subheader("Ranked candidates")
    st.dataframe(ranking, hide_index=True, use_container_width=True)
    st.bar_chart(ranking.set_index("Architecture")["Best Priority"])

    with st.expander("🧠 Reasoning trace"):
        st.markdown("**Engine inputs:**")
        for attr in ATTRIBUTES:
            st.markdown(f"- {FEATURES[attr]['label']}: `{facts[attr]}`")
        st.markdown("**Rules that fired (highest priority first):**")
        for r in fired:
            st.markdown(
                f"- `{r['rule_id']}` → **{r['architecture']}** (priority {r['priority']}) "
                f"when {conditions_text(r)}"
            )
        st.markdown(
            "The engine keeps every matching rule and selects the one with the highest priority. "
            "Lower-priority matches are shown as alternatives."
        )

    st.download_button(
        "⬇️ Download report (.md)",
        data=build_report(meta, facts, fired),
        file_name="architecture_report.md",
        mime="text/markdown",
        use_container_width=True,
    )


def render_knowledge_base():
    st.title("📚 Knowledge Base")
    st.caption("The rules the engine uses, from `architecture_rules_clean.csv`.")

    st.subheader("Rules per architecture")
    st.bar_chart(rules["architecture"].value_counts())

    st.subheader("Browse rules")
    all_archs = sorted(rules["architecture"].unique())
    chosen = st.multiselect("Filter by architecture", all_archs, default=all_archs)
    view = rules[rules["architecture"].isin(chosen)] if chosen else rules
    st.dataframe(view, hide_index=True, use_container_width=True)


# =====================================================================
# 6) Navigation
# =====================================================================
page = st.sidebar.radio("Navigate", ["🏠 Lobby", "🔍 Advisor", "📚 Knowledge Base"])
st.sidebar.divider()
st.sidebar.caption("Rule-based expert system · Built with Streamlit")

if page == "🏠 Lobby":
    render_lobby()
elif page == "🔍 Advisor":
    render_advisor()
else:
    render_knowledge_base()
