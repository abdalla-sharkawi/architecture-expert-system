import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Software Architecture Advisor | Rule-Based Expert System",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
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

# ---------- 2) Architecture Knowledge Cards ----------
ARCHITECTURE_DETAILS = {
    "Monolith": {
        "description": "All features live in a single unified codebase and deployable unit, sharing one database and runtime.",
        "pros": "Fastest development speed, simple local debugging, easy end-to-end testing, and low DevOps overhead.",
        "cons": "Harder to scale individual components independently; large teams can run into merge conflicts over time.",
        "stack": "Django / FastAPI, ASP.NET Core, Ruby on Rails, Laravel + PostgreSQL",
    },
    "Modular Monolith": {
        "description": "A single deployable application strictly organized into isolated, well-bounded internal modules with clear interfaces.",
        "pros": "Combines monolith deployment simplicity with clean domain boundaries, making future microservice extraction easy.",
        "cons": "Requires strong architectural discipline so modules do not bypass boundaries and share database tables directly.",
        "stack": "ASP.NET Core (Vertical Slices), Spring Modulith, NestJS, Django Apps + PostgreSQL",
    },
    "Microservices": {
        "description": "The system is split into small, independently deployable services organized around business capabilities, each owning its data.",
        "pros": "Independent scaling, fault isolation, technology flexibility per service, and autonomous multi-team development.",
        "cons": "High operational complexity (distributed tracing, network latency, eventual consistency, Kubernetes/orchestration).",
        "stack": "Docker, Kubernetes, gRPC / REST, API Gateway, RabbitMQ / Kafka + Polyglot DBs",
    },
    "Event-Driven": {
        "description": "Components communicate asynchronously by producing and consuming events through a central message broker or event stream.",
        "pros": "Handles real-time data pipelines, decouples producers from consumers, and absorbs sudden traffic bursts smoothly.",
        "cons": "Debugging distributed event flows is harder; requires idempotency and schema versioning.",
        "stack": "Apache Kafka, RabbitMQ, AWS EventBridge, Redis Streams, Flink / Spark Streaming",
    },
    "Serverless": {
        "description": "Application logic runs as stateless, ephemeral functions triggered by HTTP requests or cloud events, scaling automatically to zero.",
        "pros": "Zero server management, automatic elasticity for spiky traffic, and pay-per-execution pricing.",
        "cons": "Cold-start latency, vendor lock-in, and execution time limits for long-running tasks.",
        "stack": "AWS Lambda, Azure Functions, Google Cloud Functions, Cloudflare Workers + DynamoDB",
    },
    "Layered": {
        "description": "Code is separated into horizontal technical tiers—typically Presentation, Business Logic, and Data Access layers.",
        "pros": "Familiar structure, easy to onboard developers, and ideal for straightforward CRUD applications.",
        "cons": "Changes often cut across all layers simultaneously, which can become rigid as business logic grows complex.",
        "stack": "ASP.NET MVC, Spring Boot, Express.js + Relational Database (PostgreSQL / SQL Server)",
    },
}


# ---------- 3) Load Knowledge Base (Cached) ----------
@st.cache_data
def load_rules():
    rules = pd.read_csv("architecture_rules_clean.csv", dtype=str)
    rules["priority"] = rules["priority"].astype(int)
    return rules


rules = load_rules()


# ---------- 4) Inference Engine ----------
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


# ---------- 5) Sidebar Controls ----------
with st.sidebar:
    st.header("⚙️ Project Parameters")
    st.caption("Configure your project constraints below. Hover over `?` for guidance.")

    facts = {}
    for attr in ATTRIBUTES:
        meta = FEATURES[attr]
        facts[attr] = st.selectbox(
            label=meta["label"],
            options=list(meta["options"].keys()),
            format_func=lambda key, opts=meta["options"]: opts[key],
            help=meta["help"],
            key=attr,
        )

    st.divider()
    st.info(f"📚 Loaded **{len(rules)}** expert rules from knowledge base.")


# ---------- 6) Full-Screen Main Workspace ----------
st.title("🏗️ Software Architecture Advisor: Rule-Based Expert System")
st.markdown(
    "This rule-based expert system evaluates your engineering constraints from the sidebar and infers the "
    "best-fit **software architecture pattern** using priority-weighted forward chaining."
)

fired = infer(facts)

if not fired:
    st.warning(
        "⚠️ **No matching rule found** for this exact combination of inputs. "
        "Consider adding a fallback rule (`priority = 1`, all `any`) to `architecture_rules_clean.csv`."
    )
else:
    best = fired[0]
    arch_name = best["architecture"]
    details = ARCHITECTURE_DETAILS.get(arch_name, {})

    # Top Recommendation Banner & Metrics
    st.success(f"✅ **Recommended Architecture:** {arch_name}")

    m1, m2, m3 = st.columns(3)
    m1.metric("Winning Rule", best["rule_id"])
    m2.metric("Priority Weight", best["priority"])
    m3.metric("Total Matching Rules", len(fired))

    # Two-Column Explanation & Architecture Blueprint
    left_col, right_col = st.columns([1.1, 1])

    with left_col:
        st.subheader("🧠 Inference Explanation")
        st.markdown(f"**Why this fits:** {best['reason']}")
        st.markdown(f"**Triggered Conditions:** {format_triggered_conditions(best)}")
        st.markdown(f"**Authoritative Source:** *{best['source']}*")

        if len(fired) > 1:
            st.markdown("---")
            st.markdown("**Alternative Matching Rules (Lower Priority):**")
            for r in fired[1:]:
                st.markdown(
                    f"- **{r['architecture']}** (`{r['rule_id']}`, Priority `{r['priority']}`): "
                    f"{r['reason']} *(Matched: {format_triggered_conditions(r)})*"
                )

    with right_col:
        st.subheader(f"📐 {arch_name} Blueprint")
        if details:
            st.markdown(f"**Overview:** {details['description']}")
            st.markdown(f"**Strengths:** {details['pros']}")
            st.markdown(f"**Trade-offs:** {details['cons']}")
            st.markdown(f"**Typical Tech Stack:** `{details['stack']}`")

# ---------- 7) Knowledge Base Inspector ----------
st.divider()
with st.expander("📚 Inspect Full Knowledge Base (`architecture_rules_clean.csv`)", expanded=False):
    st.dataframe(rules, use_container_width=True, hide_index=True)
