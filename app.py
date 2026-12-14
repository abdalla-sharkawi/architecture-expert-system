from pathlib import Path
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="Software Architecture Advisor",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# =====================================================================
# 0) Blueprint Lobby Theme, Glass Cards & Interactive Particle Overlay
# =====================================================================
BLUEPRINT_BG_SVG = (
    "data:image/svg+xml;utf8,"
    "<svg xmlns='http://www.w3.org/2000/svg' width='1600' height='900' viewBox='0 0 1600 900'>"
    "<defs>"
    "<radialGradient id='bg' cx='50%' cy='45%' r='70%'>"
    "<stop offset='0%' stop-color='%2310233f'/>"
    "<stop offset='55%' stop-color='%230b172b'/>"
    "<stop offset='100%' stop-color='%23060d1a'/>"
    "</radialGradient>"
    "<pattern id='grid' width='40' height='40' patternUnits='userSpaceOnUse'>"
    "<path d='M 40 0 L 0 0 0 40' fill='none' stroke='%2338bdf8' stroke-opacity='0.055' stroke-width='1'/>"
    "</pattern>"
    "</defs>"
    "<rect width='1600' height='900' fill='url(%23bg)'/>"
    "<rect width='1600' height='900' fill='url(%23grid)'/>"
    # Top-Right Isometric Architecture Cluster
    "<g stroke='%2338bdf8' stroke-opacity='0.22' stroke-width='1.4' fill='%230f2544' fill-opacity='0.35'>"
    "<polygon points='1360,120 1410,95 1460,120 1410,145'/>"
    "<polygon points='1360,120 1410,145 1410,195 1360,170'/>"
    "<polygon points='1460,120 1410,145 1410,195 1460,170'/>"
    "<ellipse cx='1310' cy='90' rx='28' ry='12'/>"
    "<path d='M1282,90 L1282,135 A28,12 0 0,0 1338,135 L1338,90'/>"
    "<polygon points='1490,70 1530,50 1570,70 1530,90'/>"
    "<polygon points='1490,70 1530,90 1530,140 1490,120'/>"
    "<polygon points='1570,70 1530,90 1530,140 1570,120'/>"
    "<polygon points='1480,220 1520,200 1560,220 1520,240'/>"
    "<polygon points='1480,220 1520,240 1520,285 1480,265'/>"
    "<polygon points='1560,220 1520,240 1520,285 1560,265'/>"
    "<line x1='1338' y1='115' x2='1365' y2='130'/>"
    "<line x1='1460' y1='120' x2='1490' y2='105'/>"
    "<line x1='1445' y1='175' x2='1485' y2='215'/>"
    "<line x1='1360' y1='150' x2='1250' y2='150' stroke-dasharray='5,5'/>"
    "<circle cx='1245' cy='150' r='7'/><circle cx='1205' cy='115' r='7'/><circle cx='1205' cy='185' r='7'/>"
    "<line x1='1212' y1='120' x2='1239' y2='145'/><line x1='1212' y1='180' x2='1239' y2='155'/>"
    "<polygon points='1390,265 1435,240 1480,265 1435,290' fill='none'/>"
    "<line x1='1390' y1='265' x2='1480' y2='265'/><line x1='1435' y1='240' x2='1435' y2='290'/>"
    "</g>"
    # Bottom-Left Isometric Architecture Cluster
    "<g stroke='%2338bdf8' stroke-opacity='0.22' stroke-width='1.4' fill='%230f2544' fill-opacity='0.35'>"
    "<ellipse cx='160' cy='610' rx='28' ry='12'/>"
    "<path d='M132,610 L132,655 A28,12 0 0,0 188,655 L188,610'/>"
    "<polygon points='185,730 230,708 275,730 230,752'/>"
    "<polygon points='185,730 230,752 230,805 185,783'/>"
    "<polygon points='275,730 230,752 230,805 275,783'/>"
    "<polygon points='95,795 130,778 165,795 130,812'/>"
    "<polygon points='95,795 130,812 130,855 95,838'/>"
    "<polygon points='165,795 130,812 130,855 165,838'/>"
    "<polygon points='340,815 385,793 430,815 385,837'/>"
    "<polygon points='340,815 385,837 385,882 340,860'/>"
    "<polygon points='430,815 385,837 385,882 430,860'/>"
    "<polygon points='290,645 345,615 400,645 345,675' fill='none'/>"
    "<line x1='290' y1='645' x2='400' y2='645'/><line x1='345' y1='615' x2='345' y2='675'/>"
    "<circle cx='290' cy='645' r='6'/><circle cx='400' cy='645' r='6'/>"
    "<circle cx='345' cy='615' r='6'/><circle cx='345' cy='675' r='6'/>"
    "<line x1='160' y1='668' x2='205' y2='718'/>"
    "<line x1='165' y1='810' x2='188' y2='782'/>"
    "<line x1='275' y1='775' x2='342' y2='815'/>"
    "<line x1='255' y1='720' x2='315' y2='665'/>"
    "</g>"
    "</svg>"
)


def inject_lobby_theme(is_rtl: bool):
    rtl_css = """
        .stMainBlockContainer, .stMainBlockContainer p, .stMainBlockContainer label,
        .stMainBlockContainer h1, .stMainBlockContainer h2, .stMainBlockContainer h3,
        .stMainBlockContainer h4, .stMainBlockContainer li {
            direction: rtl;
            text-align: right;
        }
        [data-testid="stSidebar"] [data-testid="stExpander"],
        [data-testid="stSidebar"] .sidebar-rec-card {
            direction: rtl;
            text-align: right;
        }
        [data-testid="stMarkdownContainer"] code, .ltr-keep {
            direction: ltr !important;
            unicode-bidi: isolate;
        }
    """ if is_rtl else ""

    st.markdown(
        f"""
        <style>
        /* Full-screen isometric blueprint backdrop */
        [data-testid="stAppViewContainer"] {{
            background-color: #081224 !important;
            background-image: url("{BLUEPRINT_BG_SVG}") !important;
            background-size: cover !important;
            background-position: center center !important;
            background-attachment: fixed !important;
        }}
        [data-testid="stHeader"] {{
            background: transparent !important;
        }}

        /* Sleek dark translucent sidebar */
        [data-testid="stSidebar"] {{
            background: linear-gradient(180deg, rgba(11, 22, 41, 0.94) 0%, rgba(8, 17, 33, 0.96) 100%) !important;
            backdrop-filter: blur(18px);
            border-inline-end: 1px solid rgba(56, 189, 248, 0.18);
        }}
        [data-testid="stSidebar"] * {{
            color: #e2e8f0;
        }}

        /* Hide all default radio circles and raw inputs in the sidebar */
        [data-testid="stSidebar"] label[data-baseweb="radio"] > input[type="radio"] {{
            display: none !important;
        }}
        [data-testid="stSidebar"] label[data-baseweb="radio"] > div:first-of-type:not(:last-of-type) {{
            display: none !important;
        }}

        /* Language Segmented Pill Toggle */
        [data-testid="stSidebar"] div[role="radiogroup"][aria-label*="Language"] {{
            display: flex !important;
            flex-direction: row !important;
            gap: 0.45rem !important;
            direction: ltr !important;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"][aria-label*="Language"] > label[data-baseweb="radio"] {{
            flex: 1 !important;
            display: flex !important;
            justify-content: center !important;
            align-items: center !important;
            background: rgba(23, 37, 64, 0.85) !important;
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
            border-radius: 8px !important;
            padding: 0.38rem 0.5rem !important;
            margin: 0 !important;
            cursor: pointer !important;
            transition: all 0.2s ease !important;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"][aria-label*="Language"] > label[data-baseweb="radio"]:has(input:checked) {{
            background: rgba(30, 58, 95, 0.95) !important;
            border-color: #38bdf8 !important;
            box-shadow: 0 0 12px rgba(56, 189, 248, 0.25) !important;
        }}

        /* Sidebar Navigation Pills with Glowing Cyan Active State */
        [data-testid="stSidebar"] div[role="radiogroup"][aria-label="Navigation"] {{
            display: flex !important;
            flex-direction: column !important;
            gap: 0.4rem !important;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"][aria-label="Navigation"] > label[data-baseweb="radio"] {{
            width: 100% !important;
            display: flex !important;
            align-items: center !important;
            background: rgba(15, 28, 50, 0.35) !important;
            border: 1px solid transparent !important;
            border-radius: 10px !important;
            padding: 0.6rem 0.9rem !important;
            margin: 0 !important;
            cursor: pointer !important;
            transition: all 0.2s ease !important;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"][aria-label="Navigation"] > label[data-baseweb="radio"]:hover {{
            background: rgba(30, 41, 59, 0.65) !important;
            border-color: rgba(56, 189, 248, 0.28) !important;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"][aria-label="Navigation"] > label[data-baseweb="radio"]:has(input:checked) {{
            background: linear-gradient(90deg, rgba(14, 165, 233, 0.28) 0%, rgba(56, 189, 248, 0.08) 100%) !important;
            border: 1px solid #38bdf8 !important;
            box-shadow: 0 0 18px rgba(56, 189, 248, 0.32), inset 0 0 10px rgba(56, 189, 248, 0.14) !important;
        }}
        [data-testid="stSidebar"] div[role="radiogroup"][aria-label="Navigation"] > label[data-baseweb="radio"]:has(input:checked) p {{
            color: #38bdf8 !important;
            font-weight: 700 !important;
        }}

        /* Home-Only Hero Banner Card */
        .lobby-hero {{
            background: linear-gradient(135deg, rgba(22, 38, 66, 0.78) 0%, rgba(14, 26, 48, 0.86) 100%);
            border: 1px solid rgba(56, 189, 248, 0.28);
            border-radius: 16px;
            padding: 1.35rem 1.75rem;
            margin-bottom: 1.1rem;
            backdrop-filter: blur(14px);
            box-shadow: 0 10px 30px rgba(2, 6, 23, 0.45);
        }}
        .lobby-hero-title {{
            font-size: 1.72rem;
            font-weight: 700;
            color: #f8fafc;
            margin: 0 0 0.3rem 0;
            letter-spacing: -0.01em;
        }}
        .lobby-hero-title span.cyan-icon {{
            color: #38bdf8;
            margin-inline-end: 0.45rem;
        }}
        .lobby-hero-sub {{
            font-size: 0.96rem;
            color: #94a3b8;
            margin: 0;
        }}

        /* Compact Header for Inner Pages */
        .page-sub-header {{
            margin: 0.1rem 0 1rem 0;
            padding-bottom: 0.65rem;
            border-bottom: 1px solid rgba(56, 189, 248, 0.18);
        }}
        .page-sub-title {{
            font-size: 1.48rem;
            font-weight: 700;
            color: #f8fafc;
            margin: 0 0 0.2rem 0;
        }}
        .page-sub-title span {{
            color: #38bdf8;
            margin-inline-end: 0.45rem;
        }}
        .page-sub-desc {{
            font-size: 0.92rem;
            color: #94a3b8;
            margin: 0;
        }}

        /* 3 Centered KPI Cards (Home Only) */
        .kpi-card {{
            background: linear-gradient(180deg, rgba(22, 38, 66, 0.72) 0%, rgba(13, 24, 44, 0.84) 100%);
            border: 1px solid rgba(56, 189, 248, 0.24);
            border-radius: 14px;
            padding: 1.15rem 1rem;
            text-align: center !important;
            backdrop-filter: blur(12px);
            margin-bottom: 1.1rem;
            transition: transform 0.2s ease, border-color 0.2s ease;
        }}
        .kpi-card:hover {{
            transform: translateY(-2px);
            border-color: rgba(56, 189, 248, 0.55);
        }}
        .kpi-num {{
            font-size: 2.25rem;
            font-weight: 800;
            color: #38bdf8;
            line-height: 1.15;
            text-align: center !important;
            text-shadow: 0 0 18px rgba(56, 189, 248, 0.25);
        }}
        .kpi-label {{
            font-size: 0.92rem;
            color: #cbd5e1;
            margin-top: 0.3rem;
            text-align: center !important;
        }}

        /* Glassmorphic Form Container */
        div[data-testid="stForm"] {{
            background: linear-gradient(180deg, rgba(18, 32, 58, 0.78) 0%, rgba(12, 23, 43, 0.88) 100%) !important;
            border: 1px solid rgba(56, 189, 248, 0.25) !important;
            border-radius: 16px !important;
            padding: 1.4rem 1.6rem 1.5rem 1.6rem !important;
            backdrop-filter: blur(14px);
            box-shadow: 0 12px 32px rgba(2, 6, 23, 0.45);
        }}
        .section-step-title {{
            font-size: 1.12rem;
            font-weight: 700;
            color: #f8fafc;
            margin: 0.2rem 0 0.85rem 0;
        }}
        .section-step-title span {{
            color: #38bdf8;
            margin-inline-end: 0.4rem;
        }}

        div[data-testid="stTextInput"] input,
        div[data-testid="stNumberInput"] input,
        div[data-testid="stTextArea"] textarea {{
            background-color: rgba(24, 41, 72, 0.85) !important;
            color: #f8fafc !important;
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
            border-radius: 8px !important;
        }}
        div[data-baseweb="select"] > div {{
            background-color: rgba(24, 41, 72, 0.85) !important;
            color: #f8fafc !important;
            border: 1px solid rgba(148, 163, 184, 0.28) !important;
            border-radius: 8px !important;
        }}

        /* Vibrant Cyan Primary & Submit Buttons */
        div[data-testid="stFormSubmitButton"] > button,
        div[data-testid="stButton"] > button[kind="primary"] {{
            background: linear-gradient(90deg, #38bdf8 0%, #0ea5e9 100%) !important;
            color: #051b2c !important;
            font-weight: 700 !important;
            font-size: 1.02rem !important;
            border: none !important;
            border-radius: 10px !important;
            padding: 0.65rem 1.2rem !important;
            margin-top: 0.4rem !important;
            box-shadow: 0 4px 20px rgba(14, 165, 233, 0.35) !important;
            transition: all 0.2s ease !important;
        }}
        div[data-testid="stFormSubmitButton"] > button:hover,
        div[data-testid="stButton"] > button[kind="primary"]:hover {{
            filter: brightness(1.08);
            transform: translateY(-1px);
            box-shadow: 0 6px 24px rgba(56, 189, 248, 0.5) !important;
        }}
        div[data-testid="stFormSubmitButton"] > button p,
        div[data-testid="stButton"] > button[kind="primary"] p {{
            color: #051b2c !important;
            font-weight: 700 !important;
        }}

        /* Emerald Recommendation Card */
        .rec-emerald-card {{
            background: linear-gradient(135deg, rgba(6, 78, 59, 0.62) 0%, rgba(13, 44, 54, 0.82) 100%);
            border: 1px solid rgba(52, 211, 153, 0.48);
            border-radius: 16px;
            padding: 1.35rem 1.6rem;
            margin-top: 1.1rem;
            margin-bottom: 1.1rem;
            backdrop-filter: blur(14px);
            box-shadow: 0 12px 32px rgba(2, 6, 23, 0.45);
        }}
        .rec-header-row {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 0.55rem;
        }}
        .rec-title {{
            font-size: 1.22rem;
            font-weight: 700;
            color: #34d399;
        }}
        .rec-priority {{
            font-size: 1.02rem;
            font-weight: 600;
            color: #e2e8f0;
            background: rgba(15, 23, 42, 0.5);
            padding: 0.22rem 0.75rem;
            border-radius: 999px;
            border: 1px solid rgba(52, 211, 153, 0.35);
        }}
        .rec-reason {{
            font-size: 0.98rem;
            color: #f1f5f9;
            margin-bottom: 0.85rem;
            line-height: 1.5;
        }}
        .whatif-row {{
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 0.75rem;
            padding-top: 0.75rem;
            border-top: 1px solid rgba(148, 163, 184, 0.18);
        }}
        .whatif-label {{
            font-size: 0.9rem;
            font-weight: 600;
            color: #cbd5e1;
        }}
        .whatif-chip {{
            display: inline-block;
            background: rgba(30, 41, 59, 0.75);
            border: 1px solid rgba(148, 163, 184, 0.32);
            color: #e2e8f0;
            font-size: 0.82rem;
            padding: 0.25rem 0.7rem;
            border-radius: 7px;
        }}

        /* General Glass Cards */
        .ui-card {{
            background: rgba(18, 32, 58, 0.74);
            border: 1px solid rgba(56, 189, 248, 0.24);
            border-radius: 14px;
            padding: 1.15rem 1.3rem;
            margin-bottom: 0.95rem;
            backdrop-filter: blur(12px);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }}
        .ui-card:hover {{
            border-color: rgba(56, 189, 248, 0.55);
            transform: translateY(-2px);
        }}
        .ui-card h4 {{
            color: #f8fafc;
            margin: 0.1rem 0 0.45rem 0;
            font-size: 1.06rem;
        }}
        .ui-card p {{
            color: #cbd5e1;
            font-size: 0.9rem;
            margin: 0.2rem 0;
            line-height: 1.45;
        }}
        .ui-badge {{
            display: inline-block;
            padding: 0.18rem 0.6rem;
            border-radius: 999px;
            font-size: 0.76rem;
            font-weight: 700;
            background: rgba(56, 189, 248, 0.16);
            color: #38bdf8;
            border: 1px solid rgba(56, 189, 248, 0.35);
            margin-bottom: 0.4rem;
        }}

        /* Sidebar Bottom Recommended Card */
        .sidebar-rec-card {{
            background: linear-gradient(135deg, rgba(20, 38, 68, 0.88), rgba(14, 27, 50, 0.95));
            border: 1px solid rgba(56, 189, 248, 0.38);
            border-radius: 12px;
            padding: 0.85rem 1rem;
            margin-top: 0.6rem;
            margin-bottom: 0.6rem;
        }}
        .sidebar-rec-kicker {{
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            color: #94a3b8;
            margin-bottom: 0.3rem;
        }}
        .sidebar-rec-value {{
            font-size: 1.02rem;
            font-weight: 700;
            color: #38bdf8;
            line-height: 1.35;
        }}
        {rtl_css}
        </style>
        """,
        unsafe_allow_html=True,
    )

    components.html(
        """
        <script>
        (function() {
            try {
                const doc = window.parent.document;
                const win = window.parent;
                if (doc.getElementById("arch-subtle-canvas")) return;
                const canvas = doc.createElement("canvas");
                canvas.id = "arch-subtle-canvas";
                Object.assign(canvas.style, {
                    position: "fixed", top: "0", left: "0",
                    width: "100vw", height: "100vh",
                    zIndex: "0", pointerEvents: "none"
                });
                doc.body.prepend(canvas);
                const ctx = canvas.getContext("2d");
                let w = canvas.width = win.innerWidth;
                let h = canvas.height = win.innerHeight;
                const mouse = { x: null, y: null };
                const ripples = [];
                win.addEventListener("resize", () => { w = canvas.width = win.innerWidth; h = canvas.height = win.innerHeight; });
                doc.addEventListener("mousemove", (e) => { mouse.x = e.clientX; mouse.y = e.clientY; });
                doc.addEventListener("click", (e) => { ripples.push({ x: e.clientX, y: e.clientY, r: 5, a: 0.5 }); });
                const pts = Array.from({ length: 38 }, () => ({
                    x: Math.random() * w, y: Math.random() * h,
                    vx: (Math.random() - 0.5) * 0.4, vy: (Math.random() - 0.5) * 0.4
                }));
                function loop() {
                    ctx.clearRect(0, 0, w, h);
                    for (let i = ripples.length - 1; i >= 0; i--) {
                        const rp = ripples[i];
                        ctx.beginPath();
                        ctx.arc(rp.x, rp.y, rp.r, 0, Math.PI * 2);
                        ctx.strokeStyle = `rgba(56, 189, 248, ${rp.a})`;
                        ctx.lineWidth = 1.4;
                        ctx.stroke();
                        rp.r += 3; rp.a -= 0.016;
                        if (rp.a <= 0) ripples.splice(i, 1);
                    }
                    for (let i = 0; i < pts.length; i++) {
                        const p = pts[i];
                        p.x += p.vx; p.y += p.vy;
                        if (p.x < 0 || p.x > w) p.vx *= -1;
                        if (p.y < 0 || p.y > h) p.vy *= -1;
                        if (mouse.x !== null) {
                            const d = Math.hypot(mouse.x - p.x, mouse.y - p.y);
                            if (d < 135) {
                                ctx.beginPath();
                                ctx.moveTo(p.x, p.y);
                                ctx.lineTo(mouse.x, mouse.y);
                                ctx.strokeStyle = `rgba(56, 189, 248, ${(1 - d / 135) * 0.32})`;
                                ctx.lineWidth = 1;
                                ctx.stroke();
                            }
                        }
                        ctx.beginPath();
                        ctx.arc(p.x, p.y, 1.8, 0, Math.PI * 2);
                        ctx.fillStyle = "rgba(56, 189, 248, 0.45)";
                        ctx.fill();
                    }
                    win.requestAnimationFrame(loop);
                }
                loop();
            } catch (e) {}
        })();
        </script>
        """,
        height=0,
        width=0,
    )


# =====================================================================
# 1) Inference Engine
# =====================================================================
ATTRIBUTES = [
    "team_size", "traffic", "independent_scaling", "realtime",
    "workload_pattern", "domain_complexity", "time_to_market",
]


def load_rules(path="architecture_rules_clean.csv"):
    csv_path = Path(path)
    if not csv_path.exists():
        csv_path = Path(__file__).resolve().parent / path
    rules = (
        pd.read_csv(csv_path, dtype=str)
        .dropna(how="all")
        .fillna("")
        .apply(lambda col: col.str.strip())
    )
    rules["priority"] = rules["priority"].astype(int)
    return rules


def rule_matches(rule, facts):
    for attr in ATTRIBUTES:
        condition = rule[attr]
        if condition != "any" and facts.get(attr) != condition:
            return False
    return True


def specificity(rule):
    return sum(rule[a] != "any" for a in ATTRIBUTES)


def infer(rules, facts):
    fired = [r for _, r in rules.iterrows() if rule_matches(r, facts)]
    fired.sort(key=lambda r: (r["priority"], specificity(r)), reverse=True)
    return fired


def to_categories(developers, rps):
    if developers <= 5:
        team = "small"
    elif developers <= 20:
        team = "medium"
    else:
        team = "large"
    traffic = "low" if rps < 100 else "high"
    return team, traffic


# =====================================================================
# 2) Sidebar Brand Header & Language Selector
# =====================================================================
st.sidebar.markdown(
    """
    <div style="display:flex; align-items:center; gap:0.55rem; padding:0.2rem 0 0.6rem 0;">
        <span style="font-size:1.45rem; color:#38bdf8; line-height:1;">◈</span>
        <span style="font-size:1.18rem; font-weight:700; color:#f8fafc;">Architecture Advisor</span>
    </div>
    """,
    unsafe_allow_html=True,
)
LANG_CHOICE = st.sidebar.radio("Language / اللغة:", ["English", "العربية"], horizontal=True)
LANG = "ar" if LANG_CHOICE == "العربية" else "en"

inject_lobby_theme(LANG == "ar")


def T(en, ar):
    return ar if LANG == "ar" else en


def pick(pair):
    return pair[1] if LANG == "ar" else pair[0]


# =====================================================================
# 3) Input Features & Drivers
# =====================================================================
FEATURES = {
    "team_size": {
        "label": ("Team size (category)", "حجم الفريق (فئة)"),
        "help": ("Derived from the number of developers.", "يُحسب تلقائياً من عدد المطورين."),
        "options": {
            "small": ("Small (1–5 developers)", "صغير (1–5 مطورين)"),
            "medium": ("Medium (6–20 developers)", "متوسط (6–20 مطوراً)"),
            "large": ("Large (20+ developers)", "كبير (أكثر من 20 مطوراً)"),
        },
    },
    "traffic": {
        "label": ("Traffic level (category)", "مستوى الحمل (فئة)"),
        "help": ("Derived from peak requests per second.", "يُحسب تلقائياً من الطلبات في الثانية."),
        "options": {
            "low": ("Low (< 100 req/s)", "منخفض (< 100 طلب/ث)"),
            "high": ("High (≥ 100 req/s)", "مرتفع (≥ 100 طلب/ث)"),
        },
    },
    "independent_scaling": {
        "label": ("Independent component scaling", "توسع مستقل للمكونات"),
        "help": ("Do heavy modules need to scale independently?", "هل تحتاج بعض الوحدات للتوسع بشكل مستقل؟"),
        "options": {
            "yes": ("Yes", "نعم"),
            "no": ("No", "لا"),
        },
    },
    "realtime": {
        "label": ("Real-time needs", "تحديثات فورية (Real-time)"),
        "help": ("Live updates, chat, or streaming events.", "تحديثات حية، دردشة، أو تدفق أحداث."),
        "options": {
            "yes": ("Yes", "نعم"),
            "no": ("No", "لا"),
        },
    },
    "workload_pattern": {
        "label": ("Traffic pattern", "نمط الحمل"),
        "help": ("Steady traffic or sudden bursts/spikes?", "حمل ثابت أم متقطع ومفاجئ؟"),
        "options": {
            "steady": ("Steady", "ثابت"),
            "spiky": ("Spiky", "متقطع (Spiky)"),
        },
    },
    "domain_complexity": {
        "label": ("Business complexity", "تعقيد منطق العمل"),
        "help": ("Simple CRUD vs. complex multi-workflow rules.", "قواعد بسيطة أم سير عمل معقد؟"),
        "options": {
            "low": ("Low", "منخفض"),
            "high": ("High", "مرتفع"),
        },
    },
    "time_to_market": {
        "label": ("Launch urgency", "سرعة الإطلاق"),
        "help": ("Fast MVP launch or standard timeline?", "إطلاق سريع (MVP) أم جدول اعتيادي؟"),
        "options": {
            "fast": ("Fast (MVP)", "سريع (MVP)"),
            "normal": ("Normal", "عادي"),
        },
    },
}
DRIVER_ATTRIBUTES = [a for a in ATTRIBUTES if a not in ("team_size", "traffic")]

# =====================================================================
# 4) Complete A-to-Z Architecture Knowledge Base
# =====================================================================
ARCH_AR_NAME = {
    "Monolith": "تطبيق متكامل واحد",
    "Modular Monolith": "تطبيق واحد معياري",
    "Layered": "طبقات متراصّة",
    "Microservices": "خدمات مصغّرة مستقلة",
    "Event-Driven": "معتمدة على الأحداث",
    "Serverless": "بلا خوادم",
}

ARCH = {
    "Monolith": {
        "icon": "▣",
        "en": {
            "summary": "One codebase, one deployable unit.",
            "description": "All features live inside a single unified application, built and deployed together with one shared database.",
            "how_it_works": "Every request enters the same server process, executes function calls in memory, and uses one central database.",
            "components": ["Unified Web/API Server", "Internal Business Modules", "Single Relational Database"],
            "tech_stack": "Django / Flask, Laravel, Ruby on Rails, ASP.NET Core + PostgreSQL",
            "best_for": "Small teams, MVPs, prototypes, and products with modest, predictable traffic.",
            "when_to_avoid": "When teams exceed 15–20 developers or heavy modules need independent scaling.",
            "steps_to_build": [
                "Set up a single Git repository and unified folder structure.",
                "Connect one central relational database (e.g., PostgreSQL).",
                "Build core features end-to-end and deploy as one container or server.",
                "Add automated tests before considering splitting any module later.",
            ],
            "pros": ["Simple to build, test, and deploy", "Zero network latency between modules", "Low operational cost"],
            "cons": ["Code can become tangled as it grows", "The whole app scales together", "Single point of failure"],
            "example": "A clinic booking website with one codebase and one database.",
            "team": "Small (1–5)", "ops": "Low", "speed": "Fastest",
        },
        "ar": {
            "summary": "قاعدة كود واحدة ووحدة نشر واحدة.",
            "description": "كل ميزات النظام تعيش داخل تطبيق واحد يُبنى ويُنشر ككتلة واحدة مع قاعدة بيانات مشتركة.",
            "how_it_works": "كل طلب يدخل إلى نفس الخادم، وتُستدعى الدوال مباشرة في الذاكرة دون اتصال شبكي بين الأجزاء.",
            "components": ["خادم ويب/API موحد", "وحدات منطق العمل الداخلية", "قاعدة بيانات مركزية واحدة"],
            "tech_stack": "Django / Flask, Laravel, ASP.NET Core + PostgreSQL / MySQL",
            "best_for": "الفرق الصغيرة، والنسخ الأولية (MVP)، والمشاريع ذات الحمل المعتدل.",
            "when_to_avoid": "عندما يكبر الفريق لأكثر من 15-20 مطوراً أو عندما يحتاج جزء ثقيل للتوسع لوحده.",
            "steps_to_build": [
                "أنشئ مستودع كود واحد (Single Repository) بهيكلة مجلدات واضحة.",
                "اربط التطبيق بقاعدة بيانات علائقية واحدة.",
                "طوّر الميزات الأساسية وانشرها على خادم أو حاوية واحدة.",
                "أضف اختبارات آلية لحماية الكود مع نمو المشروع.",
            ],
            "pros": ["بسيط وسريع في البناء والاختبار والنشر", "لا يوجد تأخير شبكة بين المكونات", "تكلفة تشغيل منخفضة"],
            "cons": ["قد يتشابك الكود مع كبر المشروع", "يتوسع التطبيق بالكامل كوحدة واحدة", "عطل واحد قد يوقف النظام"],
            "example": "موقع حجز مواعيد لعيادة بقاعدة كود واحدة وقاعدة بيانات واحدة.",
            "team": "صغير (1–5)", "ops": "منخفض", "speed": "الأسرع",
        },
    },
    "Modular Monolith": {
        "icon": "⊞",
        "en": {
            "summary": "One deployable unit with strict internal module boundaries.",
            "description": "Deployed as one unit, but strictly divided into independent business modules that communicate only through public interfaces.",
            "how_it_works": "Modules live in the same process for fast execution, while architectural rules enforce clean boundaries.",
            "components": ["Isolated Domain Modules", "Public Internal Contracts/APIs", "Logically Partitioned Schemas"],
            "tech_stack": "Spring Modulith, .NET Modular Monolith, NestJS, Django Apps",
            "best_for": "Growing products and mid-sized teams wanting structure without distributed-system overhead.",
            "when_to_avoid": "When different components require completely different tech stacks or independent scaling.",
            "steps_to_build": [
                "Divide the domain into bounded contexts (e.g., Users, Orders, Billing).",
                "Forbid direct database joins across different modules.",
                "Expose clear internal service interfaces between modules.",
                "Keep deployment unified until scaling bottlenecks actually appear.",
            ],
            "pros": ["Clear boundaries keep code maintainable", "Simple single-pipeline deployment", "Easy split to Microservices"],
            "cons": ["Requires strict team discipline", "Still scales as a single unit", "Shared runtime resources"],
            "example": "An e-commerce platform with isolated internal modules for catalog, orders, and payments.",
            "team": "Small–Medium (5–20)", "ops": "Low–Medium", "speed": "Fast",
        },
        "ar": {
            "summary": "وحدة نشر واحدة مع حدود صارمة بين الوحدات الداخلية.",
            "description": "يُنشر التطبيق كوحدة واحدة، لكنه مقسم بدقة إلى وحدات أعمال مستقلة تتواصل عبر واجهات برمجية داخلية محددة.",
            "how_it_works": "تعمل الوحدات داخل نفس الخادم بسرعة عالية، لكن القواعد المعمارية تمنع التشابك لتسهيل الفصل مستقبلاً.",
            "components": ["وحدات مجال معزولة (Domain Modules)", "واجهات تواصل داخلية واضحة", "جداول بيانات مقسمة منطقياً"],
            "tech_stack": "Spring Modulith, .NET Core, NestJS, Django Apps",
            "best_for": "المنتجات المتنامية والفرق المتوسطة التي تريد تنظيماً قوياً دون تعقيد الأنظمة الموزعة.",
            "when_to_avoid": "عندما تحتاج أجزاء النظام للغات برمجة مختلفة أو توسع مستقل على خوادم منفصلة.",
            "steps_to_build": [
                "قسّم النظام حسب مجالات العمل (المستخدمون، الطلبات، الفوترة).",
                "امنع الاستعلام المباشر (Direct Joins) بين جداول الوحدات المختلفة.",
                "اجعل التواصل بين الوحدات عبر دوال أو واجهات عامة محددة فقط.",
                "حافظ على النشر الموحد حتى تظهر حاجة حقيقية لفصل إحدى الوحدات.",
            ],
            "pros": ["حدود واضحة تمنع فوضى الكود", "سهولة النشر والاختبار كوحدة واحدة", "أسهل نقطة انطلاق للخدمات المصغرة"],
            "cons": ["يحتاج انضباطاً هندسياً من الفريق", "ما زال يتوسع ككتلة واحدة", "موارد الخادم مشتركة"],
            "example": "منصة تجارة إلكترونية بوحدات داخلية معزولة للكتالوج والطلبات والدفع.",
            "team": "صغير–متوسط (5–20)", "ops": "منخفض–متوسط", "speed": "سريع",
        },
    },
    "Layered": {
        "icon": "☰",
        "en": {
            "summary": "Code organized into horizontal technical layers.",
            "description": "Typically split into Presentation (UI), Business Logic, and Data Access layers.",
            "how_it_works": "A user request enters Presentation, passes validation in Business, executes queries in Data, and returns.",
            "components": ["Presentation Layer", "Business Logic Layer", "Data Access Layer", "Database"],
            "tech_stack": "ASP.NET MVC, Spring Boot, Java EE, Classic Enterprise Web Apps",
            "best_for": "Traditional business/CRUD applications and teams familiar with classic enterprise patterns.",
            "when_to_avoid": "In highly complex, real-time, or rapidly evolving domains where changes cut across every layer.",
            "steps_to_build": [
                "Separate project folders into UI/Controllers, Services, and Repositories.",
                "Ensure controllers never write raw SQL queries directly.",
                "Centralize validation and business calculations in the Service layer.",
                "Use DTOs (Data Transfer Objects) to pass data cleanly between layers.",
            ],
            "pros": ["Universally familiar and easy to learn", "Clear separation of concerns", "Fast CRUD scaffolding"],
            "cons": ["Can turn into rigid pass-through layers", "Database-centric design", "Harder to scale independently"],
            "example": "An internal HR & payroll system with a web UI, rules layer, and SQL database.",
            "team": "Small–Medium", "ops": "Low", "speed": "Fast",
        },
        "ar": {
            "summary": "الكود منظم في طبقات تقنية أفقية.",
            "description": "يُقسّم النظام عادةً إلى طبقة العرض (UI)، وطبقة منطق العمل (Business)، وطبقة الوصول للبيانات (Data).",
            "how_it_works": "يصل الطلب لطبقة العرض، ثم يمر عبر قواعد التحقق في طبقة المنطق، ثم يُترجم لاستعلامات في طبقة البيانات.",
            "components": ["طبقة العرض (Controllers/UI)", "طبقة منطق العمل (Services)", "طبقة البيانات (Repositories)", "قاعدة البيانات"],
            "tech_stack": "ASP.NET MVC, Spring Boot, Laravel, Classic Web Apps",
            "best_for": "تطبيقات الأعمال التقليدية (CRUD) والأنظمة الإدارية والفرق المعتادة على الأنماط الكلاسيكية.",
            "when_to_avoid": "في الأنظمة شديدة التعقيد أو التفاعلية اللحظية حيث يتطلب كل تعديل تغيير جميع الطبقات معاً.",
            "steps_to_build": [
                "قسّم المشروع إلى 3 مجلدات رئيسية: واجهات، خدمات، ومستودعات بيانات.",
                "امنع كتابة استعلامات قاعدة البيانات داخل طبقة العرض نهائياً.",
                "ضع كل الحسابات والشروط في طبقة الخدمات (Business Layer).",
                "استخدم كائنات نقل البيانات (DTOs) لتمرير المعلومات بأمان بين الطبقات.",
            ],
            "pros": ["مألوفة وسهلة الفهم لأي مطور", "فصل واضح للمسؤوليات التقنية", "ممتازة لبناء الأنظمة الإدارية بسرعة"],
            "cons": ["قد تصبح الطبقات جامدة", "تركز على شكل البيانات أكثر من منطق العمل", "قابلية توسع محدودة"],
            "example": "نظام موارد بشرية داخلي بواجهة ويب، وطبقة قواعد، وقاعدة بيانات.",
            "team": "صغير–متوسط", "ops": "منخفض", "speed": "سريع",
        },
    },
    "Microservices": {
        "icon": "❖",
        "en": {
            "summary": "Many small autonomous services, each independently deployable.",
            "description": "Decomposed by business capability; each service owns its private database and deploys independently.",
            "how_it_works": "An API Gateway routes client requests to specialized services that scale horizontally on their own.",
            "components": ["API Gateway", "Autonomous Services", "Database-per-Service", "Orchestrator & Monitoring"],
            "tech_stack": "Docker, Kubernetes, Go / Node.js / Spring Boot, gRPC / REST",
            "best_for": "Large organizations with multiple teams needing independent scaling, resilience, and release cycles.",
            "when_to_avoid": "Small teams or early startups where DevOps overhead will slow down development.",
            "steps_to_build": [
                "Identify clear business boundaries so services don't tightly couple.",
                "Give each service its own separate database.",
                "Put an API Gateway in front for authentication and routing.",
                "Set up centralized logging, distributed tracing, and CI/CD pipelines.",
            ],
            "pros": ["Teams deploy independently", "Scale only high-load services", "Fault isolation & polyglot freedom"],
            "cons": ["High DevOps complexity", "Network latency & distributed data", "Requires mature monitoring"],
            "example": "A streaming platform with separate services for accounts, video encoding, and recommendations.",
            "team": "Large (20+)", "ops": "High", "speed": "Slower initially",
        },
        "ar": {
            "summary": "خدمات صغيرة مستقلة، كل منها يُبنى ويُنشر ويتوسع لوحده.",
            "description": "يُقسّم النظام حسب القدرات التجارية؛ تملك كل خدمة قاعدة بياناتها الخاصة وتُنشر بشكل مستقل تماماً.",
            "how_it_works": "تستقبل بوابة (API Gateway) طلبات المستخدم وتوزعها على الخدمات المتخصصة لتتوسع كل خدمة حسب ضغطها.",
            "components": ["بوابة API Gateway", "خدمات مستقلة مصغرة", "قاعدة بيانات لكل خدمة", "نظام حاويات ومراقبة"],
            "tech_stack": "Docker, Kubernetes, FastAPI / Node.js / Go, REST / gRPC",
            "best_for": "المؤسسات الكبيرة والفرق المتعددة التي تحتاج توسعاً مستقلاً ودورات إطلاق سريعة لكل فريق.",
            "when_to_avoid": "الفرق الصغيرة أو المشاريع الناشئة في بدايتها لأن تعقيد البنية التحتية سيبطئ الإنجاز.",
            "steps_to_build": [
                "حدد حدود الخدمات بدقة لتقليل الاعتماد المتبادل بينها.",
                "خصص قاعدة بيانات مستقلة لكل خدمة (Database per Service).",
                "أضف بوابة API Gateway لإدارة التوجيه والحماية.",
                "جهّز نظام مراقبة مركزي (Logging & Tracing) لتتبع الطلبات عبر الخدمات.",
            ],
            "pros": ["كل فريق ينشر تحديثاته باستقلالية تامة", "توسيع الأجزاء المضغوطة فقط", "عزل الأعطال وحرية اختيار التقنية"],
            "cons": ["تعقيد تشغيلي عالٍ جداً (DevOps)", "صعوبة إدارة البيانات الموزعة وتأخير الشبكة", "تحتاج خبرة مراقبة متقدمة"],
            "example": "منصة بث فيديو بخدمات منفصلة للحسابات ومعالجة الفيديو والتوصيات.",
            "team": "كبير (+20)", "ops": "مرتفع", "speed": "أبطأ في البداية",
        },
    },
    "Event-Driven": {
        "icon": "⚡",
        "en": {
            "summary": "Components communicate asynchronously by producing and reacting to events.",
            "description": "Producers emit events to a central event broker without knowing who listens; consumers react in real time.",
            "how_it_works": "Events are published to a broker (Kafka/RabbitMQ) and picked up simultaneously by downstream consumers.",
            "components": ["Event Producers", "Message Broker / Event Bus", "Async Consumers", "Schema Registry"],
            "tech_stack": "Apache Kafka, RabbitMQ, Redis Streams, WebSockets, AWS EventBridge",
            "best_for": "Real-time systems, live notifications, IoT/telemetry streams, and decoupled async workflows.",
            "when_to_avoid": "Simple request/response CRUD apps where immediate synchronous answers are required everywhere.",
            "steps_to_build": [
                "Define clear, immutable event schemas (e.g., RideRequested).",
                "Deploy a reliable message broker like RabbitMQ or Apache Kafka.",
                "Make consumers idempotent so duplicate messages never corrupt data.",
                "Implement dead-letter queues (DLQ) to catch and retry failed events.",
            ],
            "pros": ["Extreme loose coupling", "Real-time responsiveness & high throughput", "Easy to add new consumers"],
            "cons": ["Eventual consistency requires UX handling", "Harder to trace async flows", "Event versioning overhead"],
            "example": "A ride-sharing app where 'RideRequested' triggers driver matching, pricing, and push alerts.",
            "team": "Medium–Large", "ops": "High", "speed": "Slower",
        },
        "ar": {
            "summary": "المكونات تتواصل بشكل غير متزامن عبر إنتاج الأحداث والتفاعل معها.",
            "description": "تقوم المكونات بنشر أحداث إلى وسيط رسائل مركزي دون معرفة المستمعين، وتقوم الخدمات المهتمة بالتفاعل لحظياً.",
            "how_it_works": "عند وقوع أي تغيير، يُرسل الحدث إلى وسيط (Kafka أو RabbitMQ) فتلتقطه عدة خدمات في نفس اللحظة.",
            "components": ["منتجو الأحداث (Producers)", "وسيط الرسائل (Event Broker)", "مستهلكو الأحداث", "سجل هيكلة الأحداث"],
            "tech_stack": "Apache Kafka, RabbitMQ, Redis Streams, WebSockets",
            "best_for": "الأنظمة الفورية، الإشعارات الحية، تدفق البيانات الضخمة، وسير العمل المتعدد الخطوات.",
            "when_to_avoid": "التطبيقات البسيطة التي تعتمد على طلب ورد مباشر وفوري في كل خطوة.",
            "steps_to_build": [
                "صمم صيغة واضحة وثابتة للأحداث (مثل OrderCreated).",
                "شغّل وسيط رسائل موثوق مثل RabbitMQ أو Kafka.",
                "اجعل المستهلكين يتحملون تكرار الرسائل (Idempotent) دون أخطاء.",
                "أضف طابور للأحداث الفاشلة (Dead-Letter Queue) لإعادة المحاولة بأمان.",
            ],
            "pros": ["فصل تام ومرونة عالية بين المكونات", "استجابة فورية وقدرة هائلة على المعالجة", "سهولة إضافة ميزات جديدة"],
            "cons": ["الاتساق المتأخر يحتاج معالجة بالواجهة", "تتبع الأخطاء عبر الأحداث أصعب", "إدارة إصدارات الأحداث"],
            "example": "تطبيق توصيل يطلق حدث 'طلب رحلة' فيشغّل مطابقة السائق والتسعير والإشعارات معاً.",
            "team": "متوسط–كبير", "ops": "مرتفع", "speed": "أبطأ",
        },
    },
    "Serverless": {
        "icon": "☁",
        "en": {
            "summary": "Stateless functions run on managed cloud infrastructure, billed per execution.",
            "description": "Application logic is written as small event-triggered functions (FaaS) that auto-scale to zero when idle.",
            "how_it_works": "An HTTP request or upload wakes up an isolated cloud function, executes for milliseconds, and shuts down.",
            "components": ["Cloud Functions (FaaS)", "API Gateway / Event Triggers", "Managed Cloud Storage & DB"],
            "tech_stack": "AWS Lambda, Google Cloud Functions, Cloudflare Workers, Vercel Functions",
            "best_for": "Spiky/unpredictable traffic, background file/image processing, webhooks, and lean teams.",
            "when_to_avoid": "Long-running heavy computations or constant high-throughput workloads.",
            "steps_to_build": [
                "Break tasks into small, stateless, single-purpose functions.",
                "Configure triggers (HTTP endpoints, storage uploads, or cron schedules).",
                "Use managed cloud databases designed for serverless connections.",
                "Optimize bundle sizes to minimize cold-start latency.",
            ],
            "pros": ["Zero server maintenance", "Auto-scales from zero instantly", "Pay-per-millisecond cost model"],
            "cons": ["Cloud vendor lock-in", "Cold-start latency on idle functions", "Execution time limits"],
            "example": "An image-resize pipeline that triggers automatically whenever a user uploads a photo.",
            "team": "Small–Medium", "ops": "Medium", "speed": "Fast",
        },
        "ar": {
            "summary": "دوال برمجية تعمل على السحابة عند الطلب وتُحاسب بالمللي ثانية.",
            "description": "يُكتب الكود كدوال صغيرة مستقلة (FaaS) تُشغَّل عند وقوع حدث معين ويتوقف الاستهلاك عند الخمول.",
            "how_it_works": "عند وصول طلب أو رفع ملف، يشغّل المزود السحابي الدالة فوراً وينفذ المهمة خلال أجزاء من الثانية.",
            "components": ["دوال سحابية (Cloud Functions)", "مشغّلات الأحداث (Triggers)", "قواعد بيانات وتخزين سحابي"],
            "tech_stack": "AWS Lambda, Google Cloud Functions, Cloudflare Workers, Vercel",
            "best_for": "الأحمال المتقطعة والمفاجئة، معالجة الصور والملفات، والفرق الصغيرة التي لا تريد إدارة خوادم.",
            "when_to_avoid": "العمليات الطويلة جداً أو الأنظمة ذات الحمل الثابت المرتفع طوال اليوم.",
            "steps_to_build": [
                "قسّم المهام إلى دوال صغيرة مستقلة بدون حالة داخلية (Stateless).",
                "اربط كل دالة بالمشغّل المناسب (رابط HTTP أو رفع ملف أو مؤقت زمني).",
                "استخدم قواعد بيانات سحابية تدعم الاتصالات السريعة المتعددة.",
                "قلّل حجم المكتبات داخل الدالة لتسريع وقت الإقلاع (Cold Start).",
            ],
            "pros": ["لا حاجة لإدارة أو صيانة أي خوادم", "توسع تلقائي فوري من الصفر إلى الآلاف", "تدفع فقط مقابل الاستخدام الفعلي"],
            "cons": ["الارتباط بمزود سحابة محدد", "تأخير الإقلاع البارد (Cold Start)", "حد أقصى لمدة تنفيذ الدالة الواحدة"],
            "example": "دالة لتصغير الصور تعمل تلقائياً فقط لحظة رفع المستخدم لصورة جديدة.",
            "team": "صغير–متوسط", "ops": "متوسط", "speed": "سريع",
        },
    },
}

SIMPLE = {
    "Monolith": {
        "en": {"one_line": "Everything lives in one app, built and deployed together.",
               "analogy": "Like one restaurant where kitchen, counter, and bakery share one room."},
        "ar": {"one_line": "كل شيء موجود في تطبيق واحد يُبنى ويُنشر معاً.",
               "analogy": "مثل مطعم واحد يضم المطبخ والكاشير والمخبز في غرفة واحدة."},
    },
    "Modular Monolith": {
        "en": {"one_line": "Still one app, but split into separate rooms with clear doors between them.",
               "analogy": "Like one building with separate rooms for kitchen, counter, and bakery."},
        "ar": {"one_line": "ما زال تطبيقاً واحداً، لكنه مقسم إلى غرف منفصلة بحدود وأبواب واضحة.",
               "analogy": "مثل مبنى واحد فيه غرف مستقلة للمطبخ والمخبز؛ كل غرفة لها نظامها."},
    },
    "Layered": {
        "en": {"one_line": "Work is organized in floors: each floor only talks to the floor below it.",
               "analogy": "Like an office building with reception on floor 1, managers on floor 2, archives on 3."},
        "ar": {"one_line": "العمل منظم في طوابق: كل طابق يتعامل فقط مع الطابق الذي تحته.",
               "analogy": "مثل شركة فيها طابق للاستقبال، وطابق للمديرين، وطابق للمستودع."},
    },
    "Microservices": {
        "en": {"one_line": "The app is cut into many small services, and each one runs on its own.",
               "analogy": "Like a shopping mall with independent shops scaling independently."},
        "ar": {"one_line": "يُقسّم التطبيق إلى خدمات صغيرة مستقلة، كل خدمة تعمل وتكبر لوحدها.",
               "analogy": "مثل مجمع تجاري فيه محلات مستقلة؛ إذا ازدحم المخبز تضيف خبازين لوحده."},
    },
    "Event-Driven": {
        "en": {"one_line": "Parts of the app announce what happened, and interested parts react on their own.",
               "analogy": "Like a live radio broadcast: someone announces 'order ready' and listeners react."},
        "ar": {"one_line": "أجزاء التطبيق تعلن ما حدث، والأجزاء المهتمة تتفاعل معه فوراً.",
               "analogy": "مثل إذاعة داخلية: أحدهم يعلن 'الطلب جاهز'، وكل قسم معني يتحرك فوراً."},
    },
    "Serverless": {
        "en": {"one_line": "You manage zero servers. Small functions wake up on demand and bill per use.",
               "analogy": "Like calling a taxi instead of owning a car: pay only per ride."},
        "ar": {"one_line": "لا تدير أي خوادم؛ دوال صغيرة تعمل فقط لحظة الحاجة وتدفع بقدر الاستخدام.",
               "analogy": "مثل طلب تاكسي عند الحاجة بدلاً من شراء سيارة؛ تدفع مقابل كل مشوار فقط."},
    },
}

DIAGRAMS = {
    "Monolith": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#162642", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"]; subgraph cluster_app { label="One Deployable App"; fontcolor="#38bdf8"; color="#38bdf8"; UI; Orders; Catalog; } DB [shape=cylinder, label="Single Database"]; UI -> Orders; UI -> Catalog; Orders -> DB; Catalog -> DB; }',
    "Modular Monolith": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#162642", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"]; subgraph cluster_app { label="One Deployable App"; fontcolor="#38bdf8"; color="#38bdf8"; Catalog; Orders; Payments; } Orders -> Payments [label="public API"]; Catalog -> Orders [label="public API"]; }',
    "Layered": 'digraph G { rankdir=TB; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#162642", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"]; DB [shape=cylinder, label="Database"]; Presentation -> Business -> Data -> DB; }',
    "Microservices": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#162642", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"]; GW [label="API Gateway", fillcolor="#0284c7"]; GW -> Accounts; GW -> Video; GW -> Recs; Accounts -> DB1 [label="own DB"]; Video -> DB2 [label="own DB"]; Recs -> DB3 [label="own DB"]; }',
    "Event-Driven": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#162642", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"]; Producer -> Broker [label="publish event"]; Broker [fillcolor="#4f46e5", label="Event Broker"]; Broker -> Matching [label="subscribe"]; Broker -> Pricing; Broker -> Notify; }',
    "Serverless": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#162642", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"]; Storage [shape=cylinder, label="Cloud Storage"]; Request -> Func1 [label="trigger"]; Func1 -> Storage; Upload -> Func2 [label="trigger"]; }',
}


def arch_name(name):
    return f"{name} ({ARCH_AR_NAME[name]})" if LANG == "ar" and name in ARCH_AR_NAME else name


def arch_text(name, key):
    return ARCH[name][LANG][key]


def simple_text(name):
    return SIMPLE[name][LANG]


# =====================================================================
# 5) Example Presets (Safe Callback)
# =====================================================================
PRESETS = [
    {"label": ("— Choose an example project —", "— اختر مشروعاً نموذجياً —"), "values": None},
    {
        "label": ("Online Store & Telehealth (Mid-size)", "متجر إلكتروني ومنصة صحية"),
        "values": {
            "in_name": ("Online Store & Telehealth", "متجر إلكتروني ومنصة صحية"),
            "in_dev": 12, "in_rps": 250,
            "f_independent_scaling": "yes", "f_realtime": "yes",
            "f_workload_pattern": "spiky", "f_domain_complexity": "high", "f_time_to_market": "normal",
        },
    },
    {
        "label": ("Clinic booking website (MVP)", "موقع حجز عيادة (نسخة أولية)"),
        "values": {
            "in_name": ("Clinic Booking", "حجز العيادة"),
            "in_dev": 3, "in_rps": 10,
            "f_independent_scaling": "no", "f_realtime": "no",
            "f_workload_pattern": "steady", "f_domain_complexity": "low", "f_time_to_market": "fast",
        },
    },
    {
        "label": ("Image resize service (Serverless)", "خدمة تصغير الصور"),
        "values": {
            "in_name": ("Image Resizer", "مصغّر الصور"),
            "in_dev": 4, "in_rps": 300,
            "f_independent_scaling": "yes", "f_realtime": "no",
            "f_workload_pattern": "spiky", "f_domain_complexity": "low", "f_time_to_market": "fast",
        },
    },
    {
        "label": ("Stock trading platform (Enterprise)", "منصة تداول أسهم"),
        "values": {
            "in_name": ("Trading Platform", "منصة التداول"),
            "in_dev": 35, "in_rps": 800,
            "f_independent_scaling": "yes", "f_realtime": "yes",
            "f_workload_pattern": "steady", "f_domain_complexity": "high", "f_time_to_market": "normal",
        },
    },
]


def apply_preset():
    idx = st.session_state.get("preset_idx")
    if not isinstance(idx, int) or not (0 <= idx < len(PRESETS)):
        return
    values = PRESETS[idx].get("values")
    if isinstance(values, dict):
        for key, value in values.items():
            if isinstance(value, tuple):
                value = pick(value)
            st.session_state[key] = value


# =====================================================================
# 6) Knowledge Base & Reasoning Helpers
# =====================================================================
@st.cache_data
def get_rules():
    return load_rules()


rules = get_rules()


def what_if(facts, best_arch):
    changes = []
    for attr in ATTRIBUTES:
        for value in FEATURES[attr]["options"]:
            if value == facts[attr]:
                continue
            trial = {**facts, attr: value}
            fired = infer(rules, trial)
            if fired and fired[0]["architecture"] != best_arch:
                changes.append((attr, value, fired[0]["architecture"]))
    return changes


def build_ranking(fired):
    best_per_arch = {}
    for r in fired:
        best_per_arch.setdefault(r["architecture"], r)
    cols = [T("Architecture", "المعمارية"), T("Priority", "الأولوية"), T("Rule", "القاعدة"), T("Reason", "السبب")]
    df = pd.DataFrame(
        [[arch_name(arch), int(r["priority"]), r["rule_id"], r["reason"]] for arch, r in best_per_arch.items()],
        columns=cols,
    )
    return df.sort_values(cols[1], ascending=False).reset_index(drop=True), cols


def conditions_text(rule):
    parts = [f"{attr} = {rule[attr]}" for attr in ATTRIBUTES if rule[attr] != "any"]
    return ", ".join(parts) if parts else T("default fallback", "قاعدة احتياطية")


def build_inference_diagram(facts, fired):
    facts_lines = "\\n".join([f"{k} = {v}" for k, v in facts.items()])
    best_arch = fired[0]["architecture"]
    dot = [
        'digraph Inference {',
        '  rankdir=TB; bgcolor="transparent";',
        '  node [shape=box, style="rounded,filled", fontname="Sans-Serif", fontsize=11];',
        '  edge [color="#64748b", penwidth=1.4];',
        f'  facts [label="1. Input Facts\\n{facts_lines}", fillcolor="#0f172a", fontcolor="#e2e8f0", color="#38bdf8"];',
    ]
    for idx, r in enumerate(fired[:6]):
        is_winner = idx == 0
        fill = "#065f46" if is_winner else "#162642"
        border = "#34d399" if is_winner else "#38bdf8"
        tag = " [WINNER]" if is_winner else ""
        label = f"Rule {r['rule_id']}{tag}\\nP:{r['priority']} | S:{specificity(r)} -> {r['architecture']}"
        dot.append(f'  r_{idx} [label="{label}", fillcolor="{fill}", fontcolor="#ffffff", color="{border}"];')
        dot.append(f'  facts -> r_{idx}; r_{idx} -> resolver;')
    dot.append('  resolver [label="3. Conflict Resolution (Priority + Specificity)", fillcolor="#1e1b4b", fontcolor="#e0e7ff", color="#818cf8"];')
    dot.append(f'  decision [label="4. Recommended: {best_arch}", fillcolor="#0284c7", fontcolor="#ffffff", color="#7dd3fc", penwidth=2.2];')
    dot.append('  resolver -> decision; }')
    return "\n".join(dot)


def build_report(meta, facts, fired):
    best = fired[0]
    arch = best["architecture"]
    lines = [
        f"# {T('Architecture Recommendation', 'توصية البنية البرمجية')}: {meta['name'] or T('Untitled Project', 'مشروع بدون اسم')}",
        "",
        f"## {T('Project Profile', 'ملف المشروع')}",
        f"- {T('Number of developers', 'عدد المطورين')}: {meta['developers']}",
        f"- {T('Peak requests per second', 'أقصى عدد طلبات في الثانية')}: {meta['rps']}",
    ]
    for attr in DRIVER_ATTRIBUTES:
        lines.append(f"- {pick(FEATURES[attr]['label'])}: {pick(FEATURES[attr]['options'][facts[attr]])}")
    lines += [
        "",
        f"## {T('Recommendation', 'التوصية')}",
        f"**{arch}**",
        f"- **{T('Reason', 'السبب')}:** {best['reason']}",
        f"- **{T('Source', 'المرجع')}:** {best['source']}",
        f"- **{T('Rule', 'القاعدة')}:** {best['rule_id']} ({T('priority', 'الأولوية')} {best['priority']})",
    ]
    if arch in ARCH:
        lines += [
            f"- **{T('How it works', 'كيف تعمل')}:** {arch_text(arch, 'how_it_works')}",
            f"- **{T('Recommended Tech Stack', 'التقنيات المقترحة')}:** {arch_text(arch, 'tech_stack')}",
        ]
    lines += ["", f"## {T('All Matching Rules', 'كل القواعد المنطبقة')}"]
    for r in fired:
        lines.append(f"- {r['architecture']} ({r['rule_id']}, {T('priority', 'الأولوية')} {r['priority']}): {r['reason']}")
    return "\n".join(lines)


# =====================================================================
# 7) Navigation List & Safe Callback
# =====================================================================
PAGES = [
    "⌂   Home (الرئيسية)",
    "▶   Advisor (المستشار)",
    "▤   Project Idea & A–Z Guide",
    "⛁   Knowledge Base (قاعدة المعرفة)",
    "ⓘ   Glossary (قاموس المصطلحات)",
]
st.session_state.setdefault("nav_choice", PAGES[0])


def _open_advisor():
    st.session_state["nav_choice"] = PAGES[1]


# =====================================================================
# 8) Headers & Distinct Page Views
# =====================================================================
def render_lobby_header():
    """Shown ONLY on the Home page."""
    st.markdown(
        f"""
        <div class="lobby-hero">
            <div class="lobby-hero-title">
                <span class="cyan-icon">◈</span>Software Architecture Advisor | مستشار البنية البرمجية
            </div>
            <p class="lobby-hero-sub">
                {T(
                    "An interactive rule-based expert system for software architecture selection",
                    "نظام خبير تفاعلي قائم على القواعد لاختيار البنية البرمجية الأنسب وشرح مسار القرار"
                )}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3 = st.columns(3)
    with k1:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-num">{len(ARCH)}</div>'
            f'<div class="kpi-label">{T("Architecture Patterns", "الأنماط المعمارية")}</div></div>',
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-num">{len(rules)}</div>'
            f'<div class="kpi-label">{T("Decision Rules", "قواعد القرار")}</div></div>',
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f'<div class="kpi-card"><div class="kpi-num">{len(ATTRIBUTES)}</div>'
            f'<div class="kpi-label">{T("Evaluation Attributes", "معايير التقييم")}</div></div>',
            unsafe_allow_html=True,
        )


def render_page_header(icon: str, title: str, subtitle: str):
    """Compact header for inner pages (Advisor, Project Idea, Knowledge Base, Glossary)."""
    st.markdown(
        f"""
        <div class="page-sub-header">
            <div class="page-sub-title"><span>{icon}</span>{title}</div>
            <p class="page-sub-desc">{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_home():
    """Lobby Introduction Page (Only page with Hero Banner + 3 KPI Cards)."""
    render_lobby_header()

    st.markdown(
        f"""<div class="ui-card">
        <span class="ui-badge">{T("WELCOME · EXPERT SYSTEM OVERVIEW", "مرحباً بك · نظرة عامة")}</span>
        <h4>{T("What Does Software Architecture Advisor Do?", "ما هو مستشار البنية البرمجية؟")}</h4>
        <p>{T(
            "Choosing the right software architecture early prevents costly rewrites and over-engineering. "
            "This rule-based expert system evaluates your team size, traffic load, and technical drivers against proven software engineering heuristics to recommend the best architecture—complete with priority reasoning, What-If sensitivity checks, and an A–Z implementation guide.",
            "يساعدك هذا النظام الخبير على اختيار البنية البرمجية الأنسب لمشروعك قبل البدء بالبرمجة، من خلال تحليل حجم الفريق، ومستوى الحمل، والمتطلبات التقنية ومطابقتها مع قواعد هندسة البرمجيات الموثقة مع شرح كامل من الألف إلى الياء."
        )}</p>
        </div>""",
        unsafe_allow_html=True,
    )

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(
            f"""<div class="ui-card">
            <span class="ui-badge">01 · {T("INPUTS", "المدخلات")}</span>
            <h4>{T("Describe Your Project", "صف مشروعك")}</h4>
            <p>{T("Enter developers count, peak RPS, and 5 key architecture drivers.", "أدخل عدد المطورين، والطلبات في الثانية، و5 محركات معمارية.")}</p>
            </div>""",
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f"""<div class="ui-card">
            <span class="ui-badge">02 · {T("REASONING", "الاستدلال")}</span>
            <h4>{T("Rule-Based Inference", "محرك القواعد والأولويات")}</h4>
            <p>{T("Forward-chaining matches IF-THEN rules and resolves conflicts by Priority & Specificity.", "يطابق المحرك الحقائق مع قاعدة المعرفة ويرتب النتائج حسب الأولوية والتخصيص.")}</p>
            </div>""",
            unsafe_allow_html=True,
        )
    with c3:
        st.markdown(
            f"""<div class="ui-card">
            <span class="ui-badge">03 · {T("EXPLANATION", "التفسير")}</span>
            <h4>{T("Blueprints & A–Z Guide", "المخططات والدليل الكامل")}</h4>
            <p>{T("View the architecture diagram, What-If flips, and full A–Z build steps.", "استعرض مخطط البنية، وتحليل ماذا لو، وخطوات التنفيذ من الألف للياء.")}</p>
            </div>""",
            unsafe_allow_html=True,
        )

    st.button(
        "▶  " + T("Open Architecture Advisor", "ابدأ التحليل في المستشار"),
        type="primary",
        use_container_width=True,
        on_click=_open_advisor,
    )


def render_advisor():
    """Interactive Architecture Advisor Tool."""
    render_page_header(
        "▶",
        T("Architecture Advisor | مستشار البنية البرمجية", "مستشار البنية البرمجية | Architecture Advisor"),
        T("Enter your project parameters below to get a rule-based architecture recommendation.",
          "أدخل بيانات مشروعك بالأسفل للحصول على التوصية المعمارية المناسبة مع التعليل."),
    )

    st.session_state.setdefault("preset_idx", 0)
    st.selectbox(
        T("Load an example project preset (optional)", "حمّل مشروعاً نموذجياً جاهزاً (اختياري)"),
        options=list(range(len(PRESETS))),
        format_func=lambda i: pick(PRESETS[i]["label"]) if isinstance(i, int) and 0 <= i < len(PRESETS) else "",
        key="preset_idx",
        on_change=apply_preset,
    )

    st.session_state.setdefault("in_name", "Online Store & Telehealth" if LANG == "en" else "متجر إلكتروني ومنصة صحية")
    st.session_state.setdefault("in_dev", 12)
    st.session_state.setdefault("in_rps", 250)

    with st.form("lobby_advisor_form"):
        st.markdown(
            f'<div class="section-step-title"><span>▶</span>'
            f'{T("Step 1: Project Information & Architecture Drivers", "الخطوة 1: معلومات المشروع ومحركات القرار المعماري")}</div>',
            unsafe_allow_html=True,
        )

        r1_c1, r1_c2, r1_c3 = st.columns([1.2, 1, 1])
        name = r1_c1.text_input(T("Project name", "اسم المشروع"), key="in_name")
        developers = r1_c2.number_input(
            T("Number of developers", "عدد المطورين"),
            min_value=1, max_value=500, step=1, key="in_dev",
            help=T("1–5 = small, 6–20 = medium, 20+ = large.", "1–5 = صغير، 6–20 = متوسط، +20 = كبير."),
        )
        rps = r1_c3.number_input(
            T("Peak requests per second", "أقصى عدد طلبات في الثانية"),
            min_value=0, max_value=1_000_000, step=10, key="in_rps",
            help=T("< 100 = low, ≥ 100 = high.", "< 100 = منخفض، ≥ 100 = مرتفع."),
        )

        d_cols = st.columns(5)
        selections = {}
        for i, attr in enumerate(DRIVER_ATTRIBUTES):
            meta_attr = FEATURES[attr]
            with d_cols[i]:
                selections[attr] = st.selectbox(
                    pick(meta_attr["label"]),
                    options=list(meta_attr["options"].keys()),
                    format_func=lambda k, m=meta_attr: pick(m["options"][k]),
                    help=pick(meta_attr["help"]),
                    key=f"f_{attr}",
                )

        submitted = st.form_submit_button(
            "▶  " + T("Analyze Architecture", "تحليل البنية البرمجية"),
            use_container_width=True,
        )

    if submitted:
        team, traffic = to_categories(developers, rps)
        facts = {"team_size": team, "traffic": traffic, **selections}
        meta = {"name": name.strip(), "description": "", "developers": int(developers), "rps": int(rps)}
        st.session_state["result"] = {"facts": facts, "fired": infer(rules, facts), "meta": meta}
        st.rerun()

    result = st.session_state.get("result")
    if result is None:
        st.caption(
            T(
                "Click '▶ Analyze Architecture' above to generate the recommendation, live blueprint, and sidebar A–Z guide.",
                "اضغط على '▶ تحليل البنية البرمجية' بالأعلى لعرض التوصية والمخطط وشرح السايد بار من الألف للياء.",
            )
        )
        return

    facts, fired, meta = result["facts"], result["fired"], result["meta"]
    if not fired:
        st.warning(T("No rule matches this profile.", "لا توجد قاعدة تنطبق على هذا الملف."))
        return

    best = fired[0]
    arch = best["architecture"]
    ranking, _ = build_ranking(fired)
    changes = what_if(facts, arch)
    arch_icon = ARCH[arch]["icon"] if arch in ARCH else "❖"

    if changes:
        chips_html = "".join(
            f'<span class="whatif-chip">{pick(FEATURES[a]["label"])}: {pick(FEATURES[a]["options"][v])} → <strong>{arch_name(na)}</strong></span>'
            for a, v, na in changes[:3]
        )
    else:
        chips_html = f'<span class="whatif-chip">{T("Stable across all single-attribute changes", "التوصية مستقرة")}</span>'

    st.markdown(
        f"""
        <div class="rec-emerald-card">
            <div class="rec-header-row">
                <div class="rec-title">{arch_icon} {T('Recommended Architecture', 'البنية الموصى بها')}: {arch_name(arch)}</div>
                <div class="rec-priority">{T('Priority', 'الأولوية')}: {best['priority']}</div>
            </div>
            <div class="rec-reason">
                <strong>{T('Reason', 'السبب')}:</strong> {best['reason']}<br/>
                <span style="color:#94a3b8; font-size:0.88rem;">
                    {T('Source', 'المرجع')}: <em>{best['source']}</em> · {T('Rule', 'القاعدة')}: <code>{best['rule_id']}</code>
                </span>
            </div>
            <div class="whatif-row">
                <span class="whatif-label">{T('What-If analysis:', 'تحليل ماذا لو:')}</span>
                {chips_html}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_bp, tab_inf, tab_atoz, tab_rank = st.tabs([
        "❖ " + T("Architecture Blueprint", "مخطط البنية المعمارية"),
        "⑂ " + T("Inference Diagram", "مخطط الاستدلال"),
        "▤ " + T("Complete Guide (A–Z)", "الشرح الكامل (من الألف للياء)"),
        "⊞ " + T("Ranked Candidates & Trace", "المرشحون وتتبع القواعد"),
    ])

    with tab_bp:
        if arch in DIAGRAMS:
            c_diag, c_info = st.columns([1.4, 1])
            with c_diag:
                st.graphviz_chart(DIAGRAMS[arch], use_container_width=True)
            with c_info:
                st.markdown(
                    f"""<div class="ui-card">
                    <span class="ui-badge">{T("PATTERN SUMMARY", "ملخص النمط")}</span>
                    <p><strong>{T("In simple words", "بكلمات بسيطة")}:</strong> {simple_text(arch)['one_line']}</p>
                    <p><strong>{T("Analogy", "تشبيه مبسط")}:</strong> {simple_text(arch)['analogy']}</p>
                    <p><strong>{T("Tech Stack", "التقنيات المقترحة")}:</strong> <code>{arch_text(arch, 'tech_stack')}</code></p>
                    </div>""",
                    unsafe_allow_html=True,
                )

    with tab_inf:
        st.caption(T(
            "Visualizes how your inputs triggered matching rules, resolved priority conflicts, and produced the final decision.",
            "يوضح بصرياً كيف أدت مدخلاتك إلى تفعيل القواعد وحل التعارض بالأولوية للوصول للقرار النهائي.",
        ))
        st.graphviz_chart(build_inference_diagram(facts, fired), use_container_width=True)

    with tab_atoz:
        if arch in ARCH:
            st.markdown(f"### {arch_icon} {arch_name(arch)} — {T('From A to Z', 'من الألف إلى الياء')}")
            st.markdown(f"**1. {T('Core Concept', 'الفكرة الأساسية')}:** {arch_text(arch, 'description')}")
            st.markdown(f"**2. {T('How It Works', 'آلية العمل')}:** {arch_text(arch, 'how_it_works')}")
            c_left, c_right = st.columns(2)
            with c_left:
                st.markdown(f"**3. {T('Main Components', 'المكونات الرئيسية')}:**")
                for comp in arch_text(arch, "components"):
                    st.markdown(f"- {comp}")
                st.markdown(f"**4. {T('Tech Stack', 'التقنيات')}:** `{arch_text(arch, 'tech_stack')}`")
                st.markdown(f"**5. {T('Strengths', 'المزايا')}:**")
                for p in arch_text(arch, "pros"):
                    st.markdown(f"- {p}")
            with c_right:
                st.markdown(f"**6. {T('Implementation Roadmap', 'خطوات التنفيذ')}:**")
                for idx_s, step in enumerate(arch_text(arch, "steps_to_build"), 1):
                    st.markdown(f"{idx_s}. {step}")
                st.markdown(f"**7. {T('Trade-offs', 'العيوب والمقايضات')}:**")
                for c in arch_text(arch, "cons"):
                    st.markdown(f"- {c}")
            st.markdown(f"**8. {T('When to Use', 'متى تستخدمها')}:** {arch_text(arch, 'best_for')}")
            st.markdown(f"**9. {T('When to Avoid', 'متى تتجنبها')}:** {arch_text(arch, 'when_to_avoid')}")

    with tab_rank:
        st.dataframe(ranking, hide_index=True, use_container_width=True)
        st.markdown(f"**{T('Fired Rules Trace', 'تتبع القواعد المنطبقة')}:**")
        for r in fired:
            st.markdown(
                f"- `{r['rule_id']}` → **{arch_name(r['architecture'])}** "
                f"({T('priority', 'الأولوية')} {r['priority']}) {T('when', 'عندما')} {conditions_text(r)}"
            )

    st.download_button(
        "⬇  " + T("Download Architecture Decision Report (.md)", "تحميل تقرير القرار المعماري (.md)"),
        data=build_report(meta, facts, fired),
        file_name="architecture_report.md",
        mime="text/markdown",
        use_container_width=True,
    )


def render_encyclopedia_and_idea():
    render_page_header(
        "▤",
        T("Project Idea & A–Z Architecture Guide", "فكرة المشروع ودليل المعماريات الشامل"),
        T("Understand the expert system design and explore every software architecture from A to Z.",
          "تعرف على فكرة النظام الخبير وتصفح شرح جميع الأنماط المعمارية الستة من الألف إلى الياء."),
    )
    st.markdown(
        f"""<div class="ui-card">
        <span class="ui-badge">{T("PROJECT CONCEPT", "فكرة المشروع")}</span>
        <h4>{T("Why this Expert System exists", "لماذا بنينا هذا النظام الخبير؟")}</h4>
        <p>{T(
            "Choosing the wrong software architecture early on either over-engineers a simple MVP (wasting months on Microservices) or creates a tangled Monolith that cannot scale. "
            "This project encodes proven software engineering heuristics (Fowler, Newman, DDD) into an explainable Rule-Based Expert System.",
            "اختيار بنية برمجية خاطئة في بداية المشروع يؤدي إما إلى تعقيد مفرط لنسخة أولية بسيطة أو إلى تطبيق متشابك يصعب توسيعه لاحقاً. "
            "يقوم هذا المشروع بتحويل خبرات وقواعد هندسة البرمجيات الموثقة إلى نظام خبير ذكي يرشح البنية الأنسب ويشرح سبب القرار."
        )}</p>
        </div>""",
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="section-step-title"><span>⑂</span>{T("Expert System Inference Architecture", "مخطط عمل محرك الاستدلال في المشروع")}</div>',
        unsafe_allow_html=True,
    )
    system_dot = (
        'digraph System { rankdir=LR; bgcolor="transparent"; '
        'node [shape=box, style="rounded,filled", fillcolor="#162642", fontcolor="#f8fafc", color="#38bdf8"]; '
        'edge [color="#94a3b8", fontcolor="#cbd5e1"]; '
        'User [label="User Inputs (7 Attributes)"]; '
        'KB [shape=cylinder, label="Knowledge Base (rules.csv)"]; '
        'Engine [fillcolor="#1e1b4b", label="Inference Engine (Match + Priority)"]; '
        'Explain [fillcolor="#0284c7", label="Explanation Facility (Graph + What-If + A-Z)"]; '
        'User -> Engine; KB -> Engine; Engine -> Explain; }'
    )
    st.graphviz_chart(system_dot, use_container_width=True)

    st.markdown(
        f'<div class="section-step-title"><span>❖</span>{T("All Six Architectures — Complete A–Z Encyclopedia", "شرح جميع البنى المعمارية الست — من الألف إلى الياء")}</div>',
        unsafe_allow_html=True,
    )
    summary_rows = []
    for name in ARCH:
        summary_rows.append({
            T("Architecture", "المعمارية"): f"{ARCH[name]['icon']} {arch_name(name)}",
            T("Core Role", "الوظيفة الأساسية"): arch_text(name, "summary"),
            T("Ideal Team", "الفريق المناسب"): arch_text(name, "team"),
            T("Ops Complexity", "تعقيد التشغيل"): arch_text(name, "ops"),
            T("Popular Tech", "أشهر التقنيات"): arch_text(name, "tech_stack"),
        })
    st.dataframe(pd.DataFrame(summary_rows), hide_index=True, use_container_width=True)

    for name in ARCH:
        with st.expander(f"{ARCH[name]['icon']} {arch_name(name)} — {arch_text(name, 'summary')}", expanded=False):
            st.graphviz_chart(DIAGRAMS[name], use_container_width=True)
            st.markdown(f"**1. {T('What it is', 'ما هي هذه المعمارية')}:** {arch_text(name, 'description')}")
            st.markdown(f"**2. {T('How it works', 'كيف تعمل بالتفصيل')}:** {arch_text(name, 'how_it_works')}")
            col1, col2 = st.columns(2)
            with col1:
                st.markdown(f"**3. {T('Key Components', 'المكونات الأساسية')}:**")
                for item in arch_text(name, "components"):
                    st.markdown(f"- {item}")
                st.markdown(f"**4. {T('Strengths', 'المزايا')}:**")
                for p in arch_text(name, "pros"):
                    st.markdown(f"- {p}")
            with col2:
                st.markdown(f"**5. {T('Step-by-Step Build Guide', 'خطوات البناء من الصفر')}:**")
                for i, step in enumerate(arch_text(name, "steps_to_build"), 1):
                    st.markdown(f"{i}. {step}")
                st.markdown(f"**6. {T('Trade-offs', 'العيوب والمقايضات')}:**")
                for c in arch_text(name, "cons"):
                    st.markdown(f"- {c}")
            st.markdown(f"**7. {T('Best For', 'الأنسب لـ')}:** {arch_text(name, 'best_for')}")
            st.markdown(f"**8. {T('When to Avoid', 'متى تتجنبها')}:** {arch_text(name, 'when_to_avoid')}")


def render_knowledge_base():
    render_page_header(
        "⛁",
        T("Knowledge Base | قاعدة المعرفة", "قاعدة المعرفة | Knowledge Base"),
        T("Inspect, filter, and export the declarative IF-THEN rules from architecture_rules_clean.csv.",
          "استعرض وفلتر وصدّر قواعد القرار المخزنة في ملف architecture_rules_clean.csv."),
    )
    st.bar_chart(rules["architecture"].value_counts())
    all_archs = sorted(rules["architecture"].unique())
    chosen = st.multiselect(T("Filter by architecture", "فلترة حسب النمط"), all_archs, default=all_archs)
    view = rules[rules["architecture"].isin(chosen)] if chosen else rules
    st.dataframe(view, hide_index=True, use_container_width=True)
    st.download_button(
        "⬇  " + T("Export rules (.csv)", "تصدير القواعد (.csv)"),
        data=view.to_csv(index=False).encode("utf-8-sig"),
        file_name="architecture_rules_export.csv",
        mime="text/csv",
    )


def render_glossary():
    render_page_header(
        "ⓘ",
        T("Glossary | قاموس المصطلحات", "قاموس المصطلحات | Glossary"),
        T("Key software architecture and rule-based expert system terms.",
          "أهم مصطلحات هندسة البرمجيات والنظم الخبيرة القائمة على القواعد."),
    )
    terms = [
        ("Monolith", "تطبيق متكامل", "One application deployed as a single unit.", "تطبيق واحد يُنشر كوحدة واحدة."),
        ("Modular Monolith", "تطبيق واحد معياري", "A monolith with strict internal module boundaries.", "تطبيق واحد بحدود صارمة بين وحداته الداخلية."),
        ("Microservices", "خدمات مصغّرة", "Small independent services, each owning its data.", "خدمات صغيرة مستقلة، كل منها يملك بياناته."),
        ("Event-Driven", "معتمدة على الأحداث", "Components communicate by publishing and consuming events.", "المكونات تتواصل بنشر الأحداث واستهلاكها."),
        ("Serverless", "بلا خوادم", "Cloud functions that run on demand and are billed per execution.", "دوال سحابية تعمل عند الطلب وتُحاسب حسب كل تنفيذ."),
        ("Layered", "طبقات", "Code split into horizontal layers, each using the one below it.", "كود مقسم إلى طبقات أفقية، كل طبقة تستخدم التي تحتها."),
        ("Inference Engine", "محرك الاستدلال", "The core reasoning component that matches facts against IF-THEN rules.", "المكون الأساسي الذي يطابق المعطيات مع القواعد لاستنتاج القرار."),
        ("Priority & Specificity", "الأولوية والتخصيص", "Conflict resolution criteria when multiple rules match simultaneously.", "معايير حل التعارض عند انطباق أكثر من قاعدة في نفس الوقت."),
    ]
    for en_term, ar_term, en_def, ar_def in terms:
        st.markdown(
            f'<div class="ui-card"><strong>{T(en_term, ar_term)}</strong><br/>'
            f'<span style="color:#cbd5e1;">{T(en_def, ar_def)}</span></div>',
            unsafe_allow_html=True,
        )


# =====================================================================
# 9) Navigation & Bottom Sidebar Recommended Architecture Card
# =====================================================================
choice = st.sidebar.radio("Navigation", PAGES, key="nav_choice", label_visibility="collapsed")

st.sidebar.markdown("<div style='height: 1.5rem;'></div>", unsafe_allow_html=True)

active_result = st.session_state.get("result")
if active_result and active_result.get("fired"):
    rec_arch = active_result["fired"][0]["architecture"]
    rec_icon = ARCH[rec_arch]["icon"] if rec_arch in ARCH else "❖"
    rec_ar = ARCH_AR_NAME.get(rec_arch, "")
    st.sidebar.markdown(
        f"""
        <div class="sidebar-rec-card">
            <div class="sidebar-rec-kicker">{T("RECOMMENDED ARCHITECTURE", "البنية الموصى بها")}</div>
            <div class="sidebar-rec-value">{rec_icon} {rec_arch}<br/>
            <span style="font-size:0.88rem; color:#cbd5e1; font-weight:500;">({rec_ar})</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if rec_arch in ARCH:
        with st.sidebar.expander("▤  " + T("Full A–Z Guide", "شرح كامل من الألف للياء"), expanded=False):
            st.markdown(f"**{T('What it is', 'ما هي')}:** {arch_text(rec_arch, 'description')}")
            st.markdown(f"**{T('How it works', 'كيف تعمل')}:** {arch_text(rec_arch, 'how_it_works')}")
            st.markdown(f"**{T('Components', 'المكونات')}:**")
            for comp in arch_text(rec_arch, "components"):
                st.markdown(f"- {comp}")
            st.markdown(f"**{T('Tech Stack', 'التقنيات')}:** `{arch_text(rec_arch, 'tech_stack')}`")
            st.markdown(f"**{T('Build Steps', 'خطوات التنفيذ')}:**")
            for idx_s, step in enumerate(arch_text(rec_arch, "steps_to_build"), 1):
                st.markdown(f"{idx_s}. {step}")
else:
    st.sidebar.markdown(
        f"""
        <div class="sidebar-rec-card">
            <div class="sidebar-rec-kicker">{T("RECOMMENDED ARCHITECTURE", "البنية الموصى بها")}</div>
            <div style="font-size:0.85rem; color:#94a3b8;">
                {T("Open Advisor and press '▶ Analyze Architecture' to unlock your recommendation & A–Z guide.",
                   "افتح المستشار واضغط '▶ تحليل البنية البرمجية' لعرض التوصية وشرحها من الألف للياء.")}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

page = PAGES.index(choice)
if page == 0:
    render_home()
elif page == 1:
    render_advisor()
elif page == 2:
    render_encyclopedia_and_idea()
elif page == 3:
    render_knowledge_base()
else:
    render_glossary()
