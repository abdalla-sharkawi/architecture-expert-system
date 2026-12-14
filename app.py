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
# 0) Interactive Animated Background + Clean UI Styling
# =====================================================================
def inject_interactive_theme(is_rtl: bool):
    rtl_css = """
        .stApp, .stMarkdown, label, p, li, h1, h2, h3, h4 {
            direction: rtl;
            text-align: right;
        }
        [data-testid="stMarkdownContainer"] code {
            direction: ltr;
            unicode-bidi: isolate;
            display: inline-block;
        }
        [data-testid="stMarkdownContainer"] bdi {
            unicode-bidi: isolate;
        }
    """ if is_rtl else ""

    st.markdown(
        f"""
        <style>
        /* Keep main app transparent so the interactive canvas shines through */
        [data-testid="stAppViewContainer"] {{
            background: transparent !important;
        }}
        [data-testid="stHeader"] {{
            background: rgba(15, 23, 42, 0.35) !important;
            backdrop-filter: blur(10px);
        }}
        [data-testid="stSidebar"] {{
            background: rgba(15, 23, 42, 0.78) !important;
            backdrop-filter: blur(14px);
            border-inline-end: 1px solid rgba(56, 189, 248, 0.22);
        }}

        /* Sleek glass cards & badges */
        .ui-card {{
            background: rgba(30, 41, 59, 0.52);
            border: 1px solid rgba(56, 189, 248, 0.25);
            border-radius: 14px;
            padding: 1.1rem 1.25rem;
            margin-bottom: 0.9rem;
            backdrop-filter: blur(10px);
            transition: transform 0.2s ease, border-color 0.2s ease;
        }}
        .ui-card:hover {{
            border-color: rgba(56, 189, 248, 0.65);
            transform: translateY(-2px);
        }}
        .ui-badge {{
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            font-size: 0.8rem;
            font-weight: 600;
            background: rgba(14, 165, 233, 0.18);
            color: #38bdf8;
            border: 1px solid rgba(56, 189, 248, 0.35);
            margin-bottom: 0.4rem;
        }}
        .sidebar-rec-box {{
            background: linear-gradient(135deg, rgba(14, 165, 233, 0.22), rgba(99, 102, 241, 0.22));
            border: 1px solid rgba(56, 189, 248, 0.5);
            border-radius: 12px;
            padding: 0.85rem 1rem;
            margin: 0.5rem 0 0.75rem 0;
        }}
        .sidebar-rec-title {{
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #7dd3fc;
            margin-bottom: 0.25rem;
        }}
        .sidebar-rec-name {{
            font-size: 1.08rem;
            font-weight: 700;
            color: #f8fafc;
        }}
        div[data-testid="stMetric"] {{
            background: rgba(30, 41, 59, 0.48);
            border: 1px solid rgba(148, 163, 184, 0.2);
            border-radius: 12px;
            padding: 0.75rem 1rem;
            backdrop-filter: blur(8px);
        }}
        {rtl_css}
        </style>
        """,
        unsafe_allow_html=True,
    )

    # Interactive HTML5 Canvas injected into parent window (mouse move + click burst)
    components.html(
        """
        <script>
        (function() {
            try {
                const doc = window.parent.document;
                const win = window.parent;
                if (doc.getElementById("interactive-arch-bg")) return;

                const canvas = doc.createElement("canvas");
                canvas.id = "interactive-arch-bg";
                Object.assign(canvas.style, {
                    position: "fixed",
                    top: "0",
                    left: "0",
                    width: "100vw",
                    height: "100vh",
                    zIndex: "0",
                    pointerEvents: "none"
                });
                doc.body.prepend(canvas);

                const ctx = canvas.getContext("2d");
                let width = canvas.width = win.innerWidth;
                let height = canvas.height = win.innerHeight;

                const mouse = { x: null, y: null, radius: 150 };
                const pulses = [];

                win.addEventListener("resize", () => {
                    width = canvas.width = win.innerWidth;
                    height = canvas.height = win.innerHeight;
                });

                doc.addEventListener("mousemove", (e) => {
                    mouse.x = e.clientX;
                    mouse.y = e.clientY;
                });

                doc.addEventListener("mouseleave", () => {
                    mouse.x = null;
                    mouse.y = null;
                });

                doc.addEventListener("click", (e) => {
                    pulses.push({ x: e.clientX, y: e.clientY, r: 6, alpha: 0.65 });
                });

                const count = Math.min(75, Math.floor((width * height) / 17000));
                const particles = Array.from({ length: count }, () => ({
                    x: Math.random() * width,
                    y: Math.random() * height,
                    vx: (Math.random() - 0.5) * 0.65,
                    vy: (Math.random() - 0.5) * 0.65,
                    size: Math.random() * 2.2 + 1.2
                }));

                function isDarkTheme() {
                    const bg = win.getComputedStyle(doc.body).backgroundColor;
                    const match = bg.match(/\\d+/g);
                    if (!match) return true;
                    const brightness = (Number(match[0]) * 299 + Number(match[1]) * 587 + Number(match[2]) * 114) / 1000;
                    return brightness < 128;
                }

                function animate() {
                    ctx.clearRect(0, 0, width, height);
                    const dark = isDarkTheme();
                    const nodeColor = dark ? "rgba(56, 189, 248, 0.72)" : "rgba(2, 132, 199, 0.55)";
                    const lineRGB = dark ? "56, 189, 248" : "3, 105, 161";
                    const mouseRGB = dark ? "129, 140, 248" : "79, 70, 229";

                    // Click ripple waves
                    for (let i = pulses.length - 1; i >= 0; i--) {
                        const p = pulses[i];
                        ctx.beginPath();
                        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
                        ctx.strokeStyle = `rgba(${mouseRGB}, ${p.alpha})`;
                        ctx.lineWidth = 1.6;
                        ctx.stroke();
                        p.r += 3.5;
                        p.alpha -= 0.018;
                        if (p.alpha <= 0) pulses.splice(i, 1);
                    }

                    // Update & draw nodes
                    for (let i = 0; i < particles.length; i++) {
                        const p = particles[i];
                        p.x += p.vx;
                        p.y += p.vy;

                        if (p.x < 0 || p.x > width) p.vx *= -1;
                        if (p.y < 0 || p.y > height) p.vy *= -1;

                        // Gentle magnetic attraction/repulsion around cursor
                        if (mouse.x !== null && mouse.y !== null) {
                            const dx = mouse.x - p.x;
                            const dy = mouse.y - p.y;
                            const dist = Math.hypot(dx, dy);
                            if (dist < mouse.radius && dist > 1) {
                                const force = (mouse.radius - dist) / mouse.radius;
                                p.x -= (dx / dist) * force * 1.4;
                                p.y -= (dy / dist) * force * 1.4;

                                ctx.beginPath();
                                ctx.moveTo(p.x, p.y);
                                ctx.lineTo(mouse.x, mouse.y);
                                ctx.strokeStyle = `rgba(${mouseRGB}, ${force * 0.45})`;
                                ctx.lineWidth = 1.1;
                                ctx.stroke();
                            }
                        }

                        ctx.beginPath();
                        ctx.arc(p.x, p.y, p.size, 0, Math.PI * 2);
                        ctx.fillStyle = nodeColor;
                        ctx.fill();

                        for (let j = i + 1; j < particles.length; j++) {
                            const p2 = particles[j];
                            const d = Math.hypot(p.x - p2.x, p.y - p2.y);
                            if (d < 125) {
                                ctx.beginPath();
                                ctx.moveTo(p.x, p.y);
                                ctx.lineTo(p2.x, p2.y);
                                ctx.strokeStyle = `rgba(${lineRGB}, ${(1 - d / 125) * 0.24})`;
                                ctx.lineWidth = 0.85;
                                ctx.stroke();
                            }
                        }
                    }

                    win.requestAnimationFrame(animate);
                }

                animate();
            } catch (err) {
                console.warn("Interactive canvas skipped:", err);
            }
        })();
        </script>
        """,
        height=0,
        width=0,
    )


# =====================================================================
# 1) Inference engine
# =====================================================================
ATTRIBUTES = [
    "team_size", "traffic", "independent_scaling", "realtime",
    "workload_pattern", "domain_complexity", "time_to_market",
]


def load_rules(path="architecture_rules_clean.csv"):
    rules = pd.read_csv(path, dtype=str).apply(lambda col: col.str.strip())
    rules["priority"] = rules["priority"].astype(int)
    return rules


def rule_matches(rule, facts):
    for attr in ATTRIBUTES:
        condition = rule[attr]
        if condition != "any" and facts.get(attr) != condition:
            return False
    return True


def specificity(rule):
    """Number of conditions a rule checks. Used as a tie-breaker."""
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
# 2) Language selector and helpers
# =====================================================================
st.sidebar.markdown("### ◈ Architecture Advisor")
LANG_CHOICE = st.sidebar.radio("Language / اللغة", ["English", "العربية"], horizontal=True)
LANG = "ar" if LANG_CHOICE == "العربية" else "en"

inject_interactive_theme(LANG == "ar")


def T(en, ar):
    return ar if LANG == "ar" else en


def pick(pair):
    return pair[1] if LANG == "ar" else pair[0]


# =====================================================================
# 3) Input features
# =====================================================================
FEATURES = {
    "team_size": {
        "label": ("Team size (category)", "حجم الفريق (فئة)"),
        "help": ("Derived from the number of developers you enter.", "يُحسب تلقائياً من عدد المطورين الذي تدخله."),
        "options": {
            "small": ("Small (1–5 developers)", "صغير (1–5 مطورين)"),
            "medium": ("Medium (6–20 developers)", "متوسط (6–20 مطوراً)"),
            "large": ("Large (20+ developers)", "كبير (أكثر من 20 مطوراً)"),
        },
    },
    "traffic": {
        "label": ("Traffic level (category)", "مستوى الحمل (فئة)"),
        "help": ("Derived from the peak requests per second you enter.", "يُحسب تلقائياً من عدد الطلبات في الثانية."),
        "options": {
            "low": ("Low (under 100 requests/second)", "منخفض (أقل من 100 طلب/ثانية)"),
            "high": ("High (100 requests/second or more)", "مرتفع (100 طلب/ثانية أو أكثر)"),
        },
    },
    "independent_scaling": {
        "label": ("Independent component scaling", "هل تحتاج توسعاً مستقلاً لكل جزء؟"),
        "help": (
            "Do some modules need to scale independently from the rest? Example: video processing vs. the login page.",
            "هل تحتاج بعض الأجزاء إلى التوسع بشكل مستقل عن باقي التطبيق؟ مثال: معالجة الفيديو مقابل صفحة تسجيل الدخول.",
        ),
        "options": {
            "yes": ("Yes — parts must scale independently", "نعم — يجب أن تتوسع الأجزاء بشكل مستقل"),
            "no": ("No — scaling the whole app together is enough", "لا — توسيع التطبيق ككل يكفي"),
        },
    },
    "realtime": {
        "label": ("Real-time / event-driven needs", "هل تحتاج تحديثات فورية؟"),
        "help": (
            "Live updates, chat, notifications, or streaming data.",
            "تحديثات حية، أو دردشة، أو إشعارات فورية، أو بيانات متدفقة.",
        ),
        "options": {
            "yes": ("Yes — low-latency updates or event streams", "نعم — تحديثات بزمن استجابة منخفض أو تدفق أحداث"),
            "no": ("No — normal request/response is fine", "لا — الطلب والاستجابة العاديان يكفيان"),
        },
    },
    "workload_pattern": {
        "label": ("Traffic pattern", "نمط الحمل"),
        "help": (
            "Is your traffic steady, or does it spike (sales, bursts, idle periods)?",
            "هل الحمل ثابت أم يرتفع فجأة (تخفيضات، ذروات، فترات خمول)؟",
        ),
        "options": {
            "steady": ("Steady and predictable", "ثابت ويمكن التنبؤ به"),
            "spiky": ("Spiky and unpredictable", "متقطع وغير متوقع"),
        },
    },
    "domain_complexity": {
        "label": ("Business complexity", "تعقيد منطق العمل"),
        "help": (
            "How many different business rules and workflows does the system have?",
            "كم عدد قواعد العمل وسير العمليات المختلفة في النظام؟",
        ),
        "options": {
            "low": ("Low (simple data entry and rules)", "منخفض (إدخال بيانات وقواعد بسيطة)"),
            "high": ("High (many workflows and rules)", "مرتفع (سير عمل وقواعد كثيرة)"),
        },
    },
    "time_to_market": {
        "label": ("Launch urgency", "أولوية سرعة الإطلاق"),
        "help": ("How quickly does the first version need to ship?", "ما مدى سرعة الحاجة إلى إطلاق النسخة الأولى؟"),
        "options": {
            "fast": ("Fast (MVP, launch ASAP)", "سريع (نسخة أولية، إطلاق في أقرب وقت)"),
            "normal": ("Normal (standard timeline)", "عادي (جدول زمني اعتيادي)"),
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
            "description": "All features (UI, business logic, data access) live inside a single unified application, built and deployed together with one shared database.",
            "how_it_works": "Every request enters the same server process, executes function calls in memory, reads/writes to a single database, and returns a response without network hops between modules.",
            "components": ["Unified Web/API Server", "Internal Business Modules", "Single Relational Database"],
            "tech_stack": "Django / Flask, Laravel, Ruby on Rails, ASP.NET Core + PostgreSQL",
            "best_for": "Small teams, MVPs, prototypes, and products with modest, predictable traffic.",
            "when_to_avoid": "When teams exceed 15–20 developers working on the same files or when heavy modules need independent scaling.",
            "steps_to_build": [
                "Set up a single Git repository and unified folder structure.",
                "Connect one central relational database (e.g., PostgreSQL).",
                "Build core features end-to-end and deploy as one container or server.",
                "Add automated tests before considering splitting any module later.",
            ],
            "pros": ["Simple to build, test, and deploy", "Zero network latency between modules", "Low operational & hosting cost"],
            "cons": ["Code can become tangled as it grows", "The whole app scales together", "One memory leak can crash everything"],
            "example": "A clinic booking website with one codebase and one database.",
            "team": "Small (1–5)", "ops": "Low", "speed": "Fastest",
        },
        "ar": {
            "summary": "قاعدة كود واحدة ووحدة نشر واحدة.",
            "description": "كل ميزات النظام (الواجهة، منطق العمل، والوصول للبيانات) تعيش داخل تطبيق واحد يُبنى ويُنشر ككتلة واحدة مع قاعدة بيانات مشتركة.",
            "how_it_works": "كل طلب يدخل إلى نفس الخادم، وتُستدعى الدوال مباشرة في الذاكرة دون اتصال شبكي بين الأجزاء، ثم يُحفظ التعديل في قاعدة بيانات واحدة.",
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
            "pros": ["بسيط وسريع في البناء والاختبار والنشر", "لا يوجد تأخير شبكة بين المكونات", "تكلفة تشغيل واستضافة منخفضة"],
            "cons": ["قد يتشابك الكود مع كبر المشروع", "يتوسع التطبيق بالكامل كوحدة واحدة", "عطل في جزء واحد قد يوقف النظام كله"],
            "example": "موقع حجز مواعيد لعيادة بقاعدة كود واحدة وقاعدة بيانات واحدة.",
            "team": "صغير (1–5)", "ops": "منخفض", "speed": "الأسرع",
        },
    },
    "Modular Monolith": {
        "icon": "⊞",
        "en": {
            "summary": "One deployable unit with strict internal module boundaries.",
            "description": "Deployed as one unit, but strictly divided into independent business modules that communicate only through public interfaces and never touch each other's database tables directly.",
            "how_it_works": "Modules (like Catalog, Orders, Payments) live in the same process for fast execution, but architectural rules enforce clean boundaries so any module can be extracted into a microservice later.",
            "components": ["Isolated Domain Modules", "Public Internal Contracts/APIs", "Logically Partitioned Database Schemas"],
            "tech_stack": "Spring Modulith, .NET Modular Monolith, NestJS, Django Apps",
            "best_for": "Growing products and mid-sized teams that want clean architecture without distributed-system overhead.",
            "when_to_avoid": "When different components require completely different tech stacks or independent hardware scaling.",
            "steps_to_build": [
                "Divide the domain into bounded contexts (e.g., Users, Orders, Billing).",
                "Forbid direct database joins across different modules.",
                "Expose clear internal service interfaces between modules.",
                "Keep deployment unified until scaling bottlenecks actually appear.",
            ],
            "pros": ["Clear boundaries keep code maintainable", "Simple single-pipeline deployment", "Easy migration path to Microservices"],
            "cons": ["Requires strict team discipline", "Still scales as a single unit", "Shared runtime resources"],
            "example": "An e-commerce platform with isolated internal modules for catalog, orders, and payments.",
            "team": "Small–Medium (5–20)", "ops": "Low–Medium", "speed": "Fast",
        },
        "ar": {
            "summary": "وحدة نشر واحدة مع حدود صارمة بين الوحدات الداخلية.",
            "description": "يُنشر التطبيق كوحدة واحدة، لكنه مقسم بدقة إلى وحدات أعمال مستقلة تتواصل عبر واجهات برمجية داخلية محددة ولا تلمس جداول بيانات بعضها مباشرة.",
            "how_it_works": "تعمل الوحدات (مثل الكتالوج، الطلبات، الدفع) داخل نفس الخادم بسرعة عالية، لكن القواعد المعمارية تمنع التشابك بحيث يسهل فصل أي وحدة مستقبلاً.",
            "components": ["وحدات مجال معزولة (Domain Modules)", "واجهات تواصل داخلية واضحة", "جداول بيانات مقسمة منطقياً لكل وحدة"],
            "tech_stack": "Spring Modulith, .NET Core, NestJS, Django Apps",
            "best_for": "المنتجات المتنامية والفرق المتوسطة التي تريد تنظيماً قوياً دون تعقيد الأنظمة الموزعة.",
            "when_to_avoid": "عندما تحتاج أجزاء النظام للغات برمجة مختلفة أو توسع مستقل على خوادم منفصلة.",
            "steps_to_build": [
                "قسّم النظام حسب مجالات العمل (المستخدمون، الطلبات، الفوترة).",
                "امنع الاستعلام المباشر (Direct Joins) بين جداول الوحدات المختلفة.",
                "اجعل التواصل بين الوحدات عبر دوال أو واجهات عامة محددة فقط.",
                "حافظ على النشر الموحد حتى تظهر حاجة حقيقية لفصل إحدى الوحدات.",
            ],
            "pros": ["حدود واضحة تمنع فوضى الكود", "سهولة النشر والاختبار كوحدة واحدة", "أسهل نقطة انطلاق للتحول للخدمات المصغرة لاحقاً"],
            "cons": ["يحتاج انضباطاً هندسياً من الفريق", "ما زال يتوسع ككتلة واحدة", "موارد الخادم مشتركة بين الوحدات"],
            "example": "منصة تجارة إلكترونية بوحدات داخلية معزولة للكتالوج والطلبات والدفع.",
            "team": "صغير–متوسط (5–20)", "ops": "منخفض–متوسط", "speed": "سريع",
        },
    },
    "Layered": {
        "icon": "☰",
        "en": {
            "summary": "Code organized into horizontal technical layers.",
            "description": "Typically split into Presentation (UI), Business Logic, and Data Access layers. Each layer communicates strictly with the layer directly beneath it.",
            "how_it_works": "A user request enters the Presentation layer, passes validation and rules in the Business layer, executes queries in the Data layer, and bubbles the response back up.",
            "components": ["Presentation Layer (Controllers/UI)", "Business Logic Layer (Services)", "Data Access Layer (Repositories)", "Database"],
            "tech_stack": "ASP.NET MVC, Spring Boot, Java EE, Classic Enterprise Web Apps",
            "best_for": "Traditional business/CRUD applications and teams familiar with classic enterprise patterns.",
            "when_to_avoid": "In highly complex, real-time, or rapidly evolving domains where changes cut across every layer.",
            "steps_to_build": [
                "Separate project folders into UI/Controllers, Services, and Repositories.",
                "Ensure controllers never write raw SQL queries directly.",
                "Centralize validation and business calculations in the Service layer.",
                "Use DTOs (Data Transfer Objects) to pass data cleanly between layers.",
            ],
            "pros": ["Universally familiar and easy to learn", "Clear separation of technical concerns", "Fast to scaffold for standard CRUD apps"],
            "cons": ["Can turn into rigid 'sinkhole' pass-through layers", "Database-centric rather than business-centric", "Harder to scale independently"],
            "example": "An internal HR & payroll system with a web UI, rules layer, and SQL database.",
            "team": "Small–Medium", "ops": "Low", "speed": "Fast",
        },
        "ar": {
            "summary": "الكود منظم في طبقات تقنية أفقية.",
            "description": "يُقسّم النظام عادةً إلى طبقة العرض (UI)، وطبقة منطق العمل (Business)، وطبقة الوصول للبيانات (Data). كل طبقة تتعامل فقط مع الطبقة التي تحتها مباشرة.",
            "how_it_works": "يصل الطلب لطبقة العرض، ثم يمر عبر قواعد التحقق في طبقة المنطق، ثم يُترجم لاستعلامات في طبقة البيانات، وتعود النتيجة بنفس الترتيب.",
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
            "cons": ["قد تصبح الطبقات جامدة وتمرر البيانات دون فائدة", "تركز على شكل البيانات أكثر من منطق العمل", "قابلية توسع محدودة للأنظمة الضخمة"],
            "example": "نظام موارد بشرية داخلي بواجهة ويب، وطبقة قواعد، وقاعدة بيانات.",
            "team": "صغير–متوسط", "ops": "منخفض", "speed": "سريع",
        },
    },
    "Microservices": {
        "icon": "❖",
        "en": {
            "summary": "Many small autonomous services, each independently deployable.",
            "description": "The system is decomposed by business capability. Each microservice owns its private database, deploys independently, and communicates over the network via APIs.",
            "how_it_works": "An API Gateway routes incoming client requests to specialized services (e.g., Auth, Video, Billing). Each service scales horizontally on its own based on its specific load.",
            "components": ["API Gateway", "Autonomous Services", "Database-per-Service", "Container Orchestrator & Monitoring"],
            "tech_stack": "Docker, Kubernetes, Go / Node.js / Spring Boot, gRPC / REST",
            "best_for": "Large organizations with multiple teams needing independent scaling, resilience, and release cycles.",
            "when_to_avoid": "Small teams, early-stage startups, or simple apps where DevOps overhead will slow down development.",
            "steps_to_build": [
                "Identify clear business boundaries so services don't constantly depend on each other.",
                "Give each service its own separate database.",
                "Put an API Gateway in front for authentication and routing.",
                "Set up centralized logging, distributed tracing, and CI/CD pipelines.",
            ],
            "pros": ["Teams deploy independently at high velocity", "Scale only high-load services", "Fault isolation & polyglot tech freedom"],
            "cons": ["High DevOps & operational complexity", "Network latency & distributed transactions", "Requires mature monitoring"],
            "example": "A streaming platform with separate services for accounts, video encoding, and recommendations.",
            "team": "Large (20+)", "ops": "High", "speed": "Slower initially",
        },
        "ar": {
            "summary": "خدمات صغيرة مستقلة، كل منها يُبنى ويُنشر ويتوسع لوحده.",
            "description": "يُقسّم النظام حسب القدرات التجارية. تملك كل خدمة قاعدة بياناتها الخاصة، وتُنشر بشكل مستقل تماماً، وتتواصل عبر الشبكة من خلال واجهات برمجية (APIs).",
            "how_it_works": "تستقبل بوابة (API Gateway) طلبات المستخدم وتوزعها على الخدمات المتخصصة (حسابات، فيديو، دفع). يمكن مضاعفة خوادم خدمة واحدة دون المساس بالباقي.",
            "components": ["بوابة API Gateway", "خدمات مستقلة مصغرة", "قاعدة بيانات خاصة لكل خدمة", "نظام إدارة حاويات ومراقبة"],
            "tech_stack": "Docker, Kubernetes, FastAPI / Node.js / Go, REST / gRPC",
            "best_for": "المؤسسات الكبيرة والفرق المتعددة التي تحتاج توسعاً مستقلاً ودورات إطلاق سريعة لكل فريق.",
            "when_to_avoid": "الفرق الصغيرة أو المشاريع الناشئة في بدايتها لأن تعقيد البنية التحتية سيبطئ الإنجاز.",
            "steps_to_build": [
                "حدد حدود الخدمات بدقة لتقليل الاعتماد المتبادل بينها.",
                "خصص قاعدة بيانات مستقلة لكل خدمة (Database per Service).",
                "أضف بوابة API Gateway لإدارة التوجيه والحماية.",
                "جهّز نظام مراقبة مركزي (Logging & Tracing) لتتبع الطلبات عبر الخدمات.",
            ],
            "pros": ["كل فريق ينشر تحديثاته باستقلالية تامة", "توسيع الأجزاء المضغوطة فقط لتوفير الموارد", "عزل الأعطال وحرية اختيار التقنية لكل خدمة"],
            "cons": ["تعقيد تشغيلي عالٍ جداً (DevOps)", "صعوبة إدارة البيانات الموزعة وتأخير الشبكة", "تحتاج خبرة متقدمة في المراقبة والبنية السحابية"],
            "example": "منصة بث فيديو بخدمات منفصلة للحسابات ومعالجة الفيديو والتوصيات.",
            "team": "كبير (+20)", "ops": "مرتفع", "speed": "أبطأ في البداية",
        },
    },
    "Event-Driven": {
        "icon": "⚡",
        "en": {
            "summary": "Components communicate asynchronously by producing and reacting to events.",
            "description": "Producers emit events (e.g., 'OrderPlaced') to a central event broker without knowing who listens. Consumers subscribe and react asynchronously in real time.",
            "how_it_works": "When an action happens, an event message is published to a broker (Kafka/RabbitMQ). Multiple downstream services pick it up simultaneously to update analytics, send alerts, or trigger workflows.",
            "components": ["Event Producers", "Message Broker / Event Bus", "Asynchronous Consumers", "Event Schema Registry"],
            "tech_stack": "Apache Kafka, RabbitMQ, Redis Streams, WebSockets, AWS EventBridge",
            "best_for": "Real-time systems, live notifications, IoT/telemetry streams, and decoupled multi-step workflows.",
            "when_to_avoid": "Simple request/response CRUD apps where immediate synchronous answers are required everywhere.",
            "steps_to_build": [
                "Define clear, immutable event schemas (e.g., RideRequested, PaymentSucceeded).",
                "Deploy a reliable message broker like RabbitMQ or Apache Kafka.",
                "Make consumers idempotent so duplicate messages never corrupt data.",
                "Implement dead-letter queues (DLQ) to catch and retry failed events.",
            ],
            "pros": ["Extreme loose coupling between services", "Real-time responsiveness & high throughput", "Easily add new consumers without changing producers"],
            "cons": ["Eventual consistency requires UX handling", "Harder to trace and debug async flows", "Requires careful event versioning"],
            "example": "A ride-sharing app where 'RideRequested' triggers driver matching, dynamic pricing, and push alerts.",
            "team": "Medium–Large", "ops": "High", "speed": "Slower",
        },
        "ar": {
            "summary": "المكونات تتواصل بشكل غير متزامن عبر إنتاج الأحداث والتفاعل معها.",
            "description": "تقوم المكونات بنشر أحداث (مثل 'تم إنشاء طلب') إلى وسيط رسائل مركزي دون معرفة من سيستمع إليها، وتقوم الخدمات المهتمة بالتفاعل مع الحدث لحظياً.",
            "how_it_works": "عند وقوع أي تغيير، يُرسل الحدث إلى وسيط (مثل Kafka أو RabbitMQ)، فتلتقطه عدة خدمات في نفس اللحظة لإرسال إشعار، تحديث الإحصائيات، أو بدء عملية شحن.",
            "components": ["منتجو الأحداث (Producers)", "وسيط الرسائل (Event Broker)", "مستهلكو الأحداث (Consumers)", "سجل هيكلة الأحداث"],
            "tech_stack": "Apache Kafka, RabbitMQ, Redis Streams, WebSockets",
            "best_for": "الأنظمة الفورية، الإشعارات الحية، تدفق البيانات الضخمة، وسير العمل المتعدد الخطوات.",
            "when_to_avoid": "التطبيقات البسيطة التي تعتمد على طلب ورد مباشر وفوري في كل خطوة.",
            "steps_to_build": [
                "صمم صيغة واضحة وثابتة للأحداث (مثل OrderCreated).",
                "شغّل وسيط رسائل موثوق مثل RabbitMQ أو Kafka.",
                "اجعل المستهلكين يتحملون تكرار الرسائل (Idempotent) دون أخطاء.",
                "أضف طابور للأحداث الفاشلة (Dead-Letter Queue) لإعادة المحاولة بأمان.",
            ],
            "pros": ["فصل تام ومرونة عالية بين المكونات", "استجابة فورية وقدرة هائلة على معالجة الأحداث", "سهولة إضافة ميزات جديدة بالاستماع للأحداث الحالية"],
            "cons": ["الاتساق المتأخر (Eventual Consistency) يحتاج معالجة بالواجهة", "تتبع الأخطاء عبر الأحداث أصعب", "يتطلب إدارة دقيقة لإصدارات الأحداث"],
            "example": "تطبيق توصيل يطلق حدث 'طلب رحلة' فيشغّل مطابقة السائق والتسعير والإشعارات معاً.",
            "team": "متوسط–كبير", "ops": "مرتفع", "speed": "أبطأ",
        },
    },
    "Serverless": {
        "icon": "☁",
        "en": {
            "summary": "Stateless functions run on managed cloud infrastructure, billed per execution.",
            "description": "Application logic is written as small event-triggered functions (FaaS). The cloud provider handles provisioning, auto-scaling, and scales down to zero when idle.",
            "how_it_works": "An HTTP request, file upload, or scheduled timer wakes up an isolated cloud function, executes your code for milliseconds, and shuts down—charging only for exact compute time.",
            "components": ["Cloud Functions (FaaS)", "API Gateway / Event Triggers", "Managed Cloud Storage & DB"],
            "tech_stack": "AWS Lambda, Google Cloud Functions, Cloudflare Workers, Vercel Functions",
            "best_for": "Spiky/unpredictable traffic, background file/image processing, webhooks, and lean teams.",
            "when_to_avoid": "Long-running heavy computations, constant high-throughput workloads, or strict low-latency without cold starts.",
            "steps_to_build": [
                "Break tasks into small, stateless, single-purpose functions.",
                "Configure triggers (HTTP endpoints, storage uploads, or cron schedules).",
                "Use managed cloud databases/services designed for serverless connections.",
                "Optimize bundle sizes to minimize cold-start latency.",
            ],
            "pros": ["Zero server maintenance", "Auto-scales from zero to thousands instantly", "Pay-per-millisecond cost model"],
            "cons": ["Cloud vendor lock-in", "Cold-start latency on idle functions", "Execution time limits & local testing friction"],
            "example": "An image-resize pipeline that triggers automatically whenever a user uploads a photo.",
            "team": "Small–Medium", "ops": "Medium", "speed": "Fast",
        },
        "ar": {
            "summary": "دوال برمجية تعمل على السحابة عند الطلب وتُحاسب بالمللي ثانية.",
            "description": "يُكتب الكود كدوال صغيرة مستقلة (FaaS) تُشغَّل عند وقوع حدث معين. يتولى مزود السحابة إدارة الخوادم والتوسع التلقائي، ويتوقف الاستهلاك تماماً عند الخمول.",
            "how_it_works": "عند وصول طلب أو رفع ملف، يقوم المزود السحابي بتشغيل الدالة فوراً، تنفيذ المهمة خلال أجزاء من الثانية، ثم إيقافها لتدفع فقط مقابل وقت التنفيذ الفعلي.",
            "components": ["دوال سحابية (Cloud Functions)", "مشغّلات الأحداث (Triggers)", "قواعد بيانات وتخزين سحابي مُدار"],
            "tech_stack": "AWS Lambda, Google Cloud Functions, Cloudflare Workers, Vercel",
            "best_for": "الأحمال المتقطعة والمفاجئة، معالجة الصور والملفات، والفرق الصغيرة التي لا تريد إدارة خوادم.",
            "when_to_avoid": "العمليات الطويلة جداً أو الأنظمة ذات الحمل الثابت المرتفع طوال اليوم (حيث تصبح الخوادم العادية أرخص).",
            "steps_to_build": [
                "قسّم المهام إلى دوال صغيرة مستقلة بدون حالة داخلية (Stateless).",
                "اربط كل دالة بالمشغّل المناسب (رابط HTTP أو رفع ملف أو مؤقت زمني).",
                "استخدم قواعد بيانات سحابية تدعم الاتصالات السريعة المتعددة.",
                "قلّل حجم المكتبات داخل الدالة لتسريع وقت الإقلاع (Cold Start).",
            ],
            "pros": ["لا حاجة لإدارة أو صيانة أي خوادم", "توسع تلقائي فوري من الصفر إلى الآلاف", "تدفع فقط مقابل الاستخدام الفعلي"],
            "cons": ["الارتباط بمزود سحابة محدد (Vendor Lock-in)", "تأخير الإقلاع البارد (Cold Start) بعد الخمول", "حد أقصى لمدة تنفيذ الدالة الواحدة"],
            "example": "دالة لتصغير الصور تعمل تلقائياً فقط لحظة رفع المستخدم لصورة جديدة.",
            "team": "صغير–متوسط", "ops": "متوسط", "speed": "سريع",
        },
    },
}

SIMPLE = {
    "Monolith": {
        "en": {
            "one_line": "Everything lives in one app, built and deployed together.",
            "analogy": "Like one restaurant where the kitchen, counter, and bakery share one room. Fast and easy when small, crowded when busy.",
        },
        "ar": {
            "one_line": "كل شيء موجود في تطبيق واحد يُبنى ويُنشر معاً.",
            "analogy": "مثل مطعم واحد يضم المطبخ والكاشير والمخبز في غرفة واحدة؛ سهل الإدارة وسريع عندما يكون صغيراً.",
        },
    },
    "Modular Monolith": {
        "en": {
            "one_line": "Still one app, but split into separate rooms with clear doors between them.",
            "analogy": "Like one building with separate rooms for the kitchen, counter, and bakery. Each room has clear rules and never invades the others.",
        },
        "ar": {
            "one_line": "ما زال تطبيقاً واحداً، لكنه مقسم إلى غرف منفصلة بحدود وأبواب واضحة.",
            "analogy": "مثل مبنى واحد فيه غرف مستقلة للمطبخ والمخبز؛ كل غرفة لها نظامها ولا تتدخل في عمل الأخرى.",
        },
    },
    "Layered": {
        "en": {
            "one_line": "Work is organized in floors: each floor only talks to the floor below it.",
            "analogy": "Like an office building with reception on floor 1, managers on floor 2, and archives on floor 3.",
        },
        "ar": {
            "one_line": "العمل منظم في طوابق: كل طابق يتعامل فقط مع الطابق الذي تحته.",
            "analogy": "مثل شركة فيها طابق للاستقبال، وطابق للمديرين، وطابق للمستودع؛ الطلبات تنزل بالترتيب وتصعد بالترتيب.",
        },
    },
    "Microservices": {
        "en": {
            "one_line": "The app is cut into many small services, and each one runs on its own.",
            "analogy": "Like a shopping mall with independent shops. If the bakery gets busy, you add bakers without touching the pharmacy.",
        },
        "ar": {
            "one_line": "يُقسّم التطبيق إلى خدمات صغيرة مستقلة، كل خدمة تعمل وتكبر لوحدها.",
            "analogy": "مثل مجمع تجاري فيه محلات مستقلة؛ إذا ازدحم المخبز تضيف خبازين دون أن تؤثر على الصيدلية.",
        },
    },
    "Event-Driven": {
        "en": {
            "one_line": "Parts of the app announce what happened, and interested parts react on their own.",
            "analogy": "Like a live radio broadcast: someone announces 'order ready', and everyone who cares acts immediately without waiting.",
        },
        "ar": {
            "one_line": "أجزاء التطبيق تعلن ما حدث، والأجزاء المهتمة تتفاعل معه فوراً من تلقاء نفسها.",
            "analogy": "مثل إذاعة داخلية: أحدهم يعلن 'الطلب جاهز'، وكل قسم معني يتحرك فوراً دون أن ينتظر أحداً.",
        },
    },
    "Serverless": {
        "en": {
            "one_line": "You manage zero servers. Small functions wake up on demand and bill per use.",
            "analogy": "Like calling a taxi instead of owning a car: you pay only for each ride, and someone else maintains the vehicle.",
        },
        "ar": {
            "one_line": "لا تدير أي خوادم؛ دوال صغيرة تعمل فقط لحظة الحاجة وتدفع بقدر الاستخدام.",
            "analogy": "مثل طلب تاكسي عند الحاجة بدلاً من شراء سيارة؛ تدفع مقابل كل مشوار فقط دون تكاليف صيانة.",
        },
    },
}

DIAGRAMS = {
    "Monolith": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#1e293b", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"];'
                ' subgraph cluster_app { label="One Deployable App"; fontcolor="#38bdf8"; color="#38bdf8"; UI; Orders; Catalog; }'
                ' DB [shape=cylinder, label="Single Database"];'
                ' UI -> Orders; UI -> Catalog; Orders -> DB; Catalog -> DB; }',
    "Modular Monolith": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#1e293b", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"];'
                ' subgraph cluster_app { label="One Deployable App"; fontcolor="#38bdf8"; color="#38bdf8"; Catalog; Orders; Payments; }'
                ' Orders -> Payments [label="public API"]; Catalog -> Orders [label="public API"]; }',
    "Layered": 'digraph G { rankdir=TB; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#1e293b", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"];'
               ' DB [shape=cylinder, label="Database"]; Presentation -> Business -> Data -> DB; }',
    "Microservices": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#1e293b", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"];'
                     ' GW [label="API Gateway", fillcolor="#0284c7"]; GW -> Accounts; GW -> Video; GW -> Recs;'
                     ' Accounts -> DB1 [label="own DB"]; Video -> DB2 [label="own DB"]; Recs -> DB3 [label="own DB"]; }',
    "Event-Driven": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#1e293b", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"];'
                    ' Producer -> Broker [label="publish event"]; Broker [fillcolor="#4f46e5", label="Event Broker"];'
                    ' Broker -> Matching [label="subscribe"]; Broker -> Pricing; Broker -> Notify; }',
    "Serverless": 'digraph G { rankdir=LR; bgcolor="transparent"; node [shape=box, style="rounded,filled", fillcolor="#1e293b", fontcolor="#f8fafc", color="#38bdf8"]; edge [color="#94a3b8", fontcolor="#cbd5e1"];'
                  ' Storage [shape=cylinder, label="Cloud Storage"]; Request -> Func1 [label="trigger"]; Func1 -> Storage;'
                  ' Upload -> Func2 [label="trigger"]; }',
}


def arch_name(name):
    return f"{name} ({ARCH_AR_NAME[name]})" if LANG == "ar" else name


def arch_text(name, key):
    return ARCH[name][LANG][key]


def simple_text(name):
    return SIMPLE[name][LANG]


# =====================================================================
# 5) Example projects
# =====================================================================
PRESETS = [
    {"label": ("— Choose an example —", "— اختر مثالاً —"), "values": None},
    {
        "label": ("Clinic booking website", "موقع حجز عيادة"),
        "values": {
            "in_name": ("Clinic Booking", "حجز العيادة"),
            "in_desc": ("A small website where patients book appointments.", "موقع صغير يحجز فيه المرضى مواعيدهم."),
            "in_dev": 3, "in_rps": 10,
            "f_independent_scaling": "no", "f_realtime": "no",
            "f_workload_pattern": "steady", "f_domain_complexity": "low", "f_time_to_market": "fast",
        },
    },
    {
        "label": ("Mid-size e-commerce store", "متجر إلكتروني متوسط"),
        "values": {
            "in_name": ("Online Store", "متجر إلكتروني"),
            "in_desc": ("Catalog, cart, orders, and payments for a growing shop.", "كتالوج وسلة ومشتريات ودفع لمتجر متنامٍ."),
            "in_dev": 12, "in_rps": 250,
            "f_independent_scaling": "no", "f_realtime": "no",
            "f_workload_pattern": "steady", "f_domain_complexity": "high", "f_time_to_market": "normal",
        },
    },
    {
        "label": ("Image resize service", "خدمة تصغير الصور"),
        "values": {
            "in_name": ("Image Resizer", "مصغّر الصور"),
            "in_desc": ("Resizes user uploads. Traffic jumps during events.", "يصغّر الصور المرفوعة. الحمل يرتفع أثناء الفعاليات."),
            "in_dev": 4, "in_rps": 300,
            "f_independent_scaling": "yes", "f_realtime": "no",
            "f_workload_pattern": "spiky", "f_domain_complexity": "low", "f_time_to_market": "fast",
        },
    },
    {
        "label": ("Stock trading platform", "منصة تداول أسهم"),
        "values": {
            "in_name": ("Trading Platform", "منصة التداول"),
            "in_desc": ("Live prices, orders, and alerts for many users.", "أسعار حية وطلبات وتنبيهات لعدد كبير من المستخدمين."),
            "in_dev": 35, "in_rps": 800,
            "f_independent_scaling": "yes", "f_realtime": "yes",
            "f_workload_pattern": "steady", "f_domain_complexity": "high", "f_time_to_market": "normal",
        },
    },
]


def apply_preset():
    idx = st.session_state.get("preset_idx", 0)
    values = PRESETS[idx]["values"]
    if values:
        for key, value in values.items():
            if isinstance(value, tuple):
                value = pick(value)
            st.session_state[key] = value


# =====================================================================
# 6) Knowledge base & Analysis helpers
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
    """Generates a visual Graphviz inference flow diagram from inputs to final decision."""
    facts_lines = "\\n".join([f"{k} = {v}" for k, v in facts.items()])
    best_arch = fired[0]["architecture"]

    dot = [
        'digraph Inference {',
        '  rankdir=TB;',
        '  bgcolor="transparent";',
        '  node [shape=box, style="rounded,filled", fontname="Sans-Serif", fontsize=11];',
        '  edge [color="#64748b", penwidth=1.4];',
        f'  facts [label="1. Input Facts\\n----------------\\n{facts_lines}", fillcolor="#0f172a", fontcolor="#e2e8f0", color="#38bdf8"];',
    ]

    shown_rules = fired[:6]
    for idx, r in enumerate(shown_rules):
        is_winner = idx == 0
        fill = "#15803d" if is_winner else "#1e293b"
        border = "#4ade80" if is_winner else "#475569"
        tag = " [WINNER]" if is_winner else ""
        label = f"Rule {r['rule_id']}{tag}\\nPriority: {r['priority']} | Spec: {specificity(r)}\\n-> {r['architecture']}"
        dot.append(f'  r_{idx} [label="{label}", fillcolor="{fill}", fontcolor="#ffffff", color="{border}"];')
        dot.append(f'  facts -> r_{idx};')
        dot.append(f'  r_{idx} -> resolver;')

    dot.append(
        '  resolver [label="3. Conflict Resolution\\n(Sort by Highest Priority + Specificity)", '
        'fillcolor="#312e81", fontcolor="#e0e7ff", color="#818cf8"];'
    )
    dot.append(
        f'  decision [label="4. Recommended Architecture\\n★ {best_arch} ★", '
        f'fillcolor="#0284c7", fontcolor="#ffffff", color="#7dd3fc", penwidth=2.2];'
    )
    dot.append('  resolver -> decision;')
    dot.append('}')
    return "\n".join(dot)


def build_report(meta, facts, fired):
    best = fired[0]
    arch = best["architecture"]
    lines = [
        f"# {T('Architecture Recommendation', 'توصية البنية البرمجية')}: {meta['name'] or T('Untitled Project', 'مشروع بدون اسم')}",
        "",
        f"## {T('Project Description', 'وصف المشروع')}",
        meta["description"] or T("_No description provided._", "_لم يُقدَّم وصف._"),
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
        "",
        f"- **{T('Reason', 'السبب')}:** {best['reason']}",
        f"- **{T('Source', 'المرجع')}:** {best['source']}",
        f"- **{T('Rule', 'القاعدة')}:** {best['rule_id']} ({T('priority', 'الأولوية')} {best['priority']})",
        f"- **{T('How it works', 'كيف تعمل')}:** {arch_text(arch, 'how_it_works')}",
        f"- **{T('Recommended Tech Stack', 'التقنيات المقترحة')}:** {arch_text(arch, 'tech_stack')}",
        "",
        f"## {T('All Matching Rules', 'كل القواعد المنطبقة')}",
    ]
    for r in fired:
        lines.append(f"- {r['architecture']} ({r['rule_id']}, {T('priority', 'الأولوية')} {r['priority']}): {r['reason']}")
    lines += [
        "",
        "---",
        T(
            "This is a rule-based starting point for discussion, not a final architectural decision.",
            "هذه نقطة بداية للنقاش قائمة على القواعد، وليست قراراً معمارياً نهائياً.",
        ),
    ]
    return "\n".join(lines)


# =====================================================================
# 7) Pages
# =====================================================================
def render_home():
    st.title("◈ " + T("Software Architecture Advisor", "مستشار البنية البرمجية"))
    st.markdown(
        T(
            "An interactive **rule-based expert system** that helps software teams select the right architecture, "
            "explains the reasoning chain visually, and provides a full A-to-Z implementation guide.",
            "**نظام خبير تفاعلي قائم على القواعد** يساعد فرق التطوير على اختيار البنية البرمجية الأنسب، "
            "ويشرح مسار الاستدلال بمخطط واضح، ويقدم دليلاً شاملاً من الألف إلى الياء للتنفيذ.",
        )
    )

    c1, c2, c3 = st.columns(3)
    c1.metric(T("Architecture patterns", "الأنماط المعمارية"), len(ARCH))
    c2.metric(T("Decision rules", "قواعد القرار"), len(rules))
    c3.metric(T("Evaluation attributes", "معايير التقييم"), len(ATTRIBUTES))

    st.subheader("▸ " + T("How to use it", "طريقة الاستخدام"))
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown(
            f"""<div class="ui-card">
            <span class="ui-badge">01</span>
            <h4>{T("Describe your project", "صف مشروعك")}</h4>
            <p>{T("Enter team size, expected load, and key technical drivers.", "أدخل حجم الفريق والحمل المتوقع والمتطلبات التقنية الأساسية.")}</p>
            </div>""",
            unsafe_allow_html=True,
        )
    with s2:
        st.markdown(
            f"""<div class="ui-card">
            <span class="ui-badge">02</span>
            <h4>{T("Inspect Inference Flow", "شاهد مخطط الاستدلال")}</h4>
            <p>{T("The engine matches rules, resolves conflicts by priority, and maps the decision.", "يطابق المحرك القواعد، ويحل التعارض حسب الأولوية، ويرسم مسار القرار.")}</p>
            </div>""",
            unsafe_allow_html=True,
        )
    with s3:
        st.markdown(
            f"""<div class="ui-card">
            <span class="ui-badge">03</span>
            <h4>{T("Explore A–Z Guide", "استعرض الدليل الكامل")}</h4>
            <p>{T("Review the full A–Z guide in the sidebar, test what-if changes, and export a report.", "اقرأ شرح المعمارية من الألف للياء في السايد بار، وجرّب السيناريوهات البديلة.")}</p>
            </div>""",
            unsafe_allow_html=True,
        )

    st.subheader("▸ " + T("Compare two patterns side-by-side", "مقارنة سريعة بين نمطين"))
    names = list(ARCH.keys())
    a, b = st.columns(2)
    first = a.selectbox(T("First pattern", "النمط الأول"), names, index=0, format_func=arch_name, key="cmp_a")
    second = b.selectbox(T("Second pattern", "النمط الثاني"), names, index=3, format_func=arch_name, key="cmp_b")
    ca, cb = st.columns(2)
    for col, arch in ((ca, first), (cb, second)):
        with col:
            st.markdown(
                f"""<div class="ui-card">
                <h4>{ARCH[arch]['icon']} {arch_name(arch)}</h4>
                <p><strong>{T('Ideal team', 'الفريق المناسب')}:</strong> {arch_text(arch, 'team')}</p>
                <p><strong>{T('Operational complexity', 'تعقيد التشغيل')}:</strong> {arch_text(arch, 'ops')}</p>
                <p><strong>{T('Speed to market', 'سرعة الإطلاق')}:</strong> {arch_text(arch, 'speed')}</p>
                <p><strong>{T('Tech stack', 'أمثلة تقنية')}:</strong> <code>{arch_text(arch, 'tech_stack')}</code></p>
                </div>""",
                unsafe_allow_html=True,
            )


def render_advisor():
    st.title("◈ " + T("Architecture Advisor", "مستشار البنية البرمجية"))
    st.info(T(
        "**Step 1:** Load an example or type your project details.  "
        "**Step 2:** Answer the architecture questions.  "
        "**Step 3:** Press Analyze to view the Inference Diagram & A–Z Guide.",
        "**الخطوة 1:** حمّل مثالاً جاهزاً أو اكتب تفاصيل مشروعك.  "
        "**الخطوة 2:** أجب عن أسئلة البنية.  "
        "**الخطوة 3:** اضغط تحليل لرؤية مخطط الاستدلال والشرح من الألف للياء.",
    ))

    st.selectbox(
        T("Load an example project (optional)", "حمّل مشروعاً نموذجياً (اختياري)"),
        options=list(range(len(PRESETS))),
        format_func=lambda i: pick(PRESETS[i]["label"]),
        key="preset_idx",
        on_change=apply_preset,
    )

    with st.form("advisor_form"):
        st.subheader("▸ " + T("Step 1: Project information", "الخطوة 1: معلومات المشروع"))
        name = st.text_input(T("Project name", "اسم المشروع"), key="in_name",
                             placeholder=T("e.g. Campus Food Delivery", "مثال: تطبيق توصيل طعام للجامعة"))
        description = st.text_area(T("Describe your project", "صف مشروعك"), key="in_desc", height=95,
                                   placeholder=T("What does it do? Who uses it?", "ماذا يفعل؟ ومن يستخدمه؟"))
        st.session_state.setdefault("in_dev", 4)
        st.session_state.setdefault("in_rps", 20)
        c1, c2 = st.columns(2)
        developers = c1.number_input(T("Number of developers", "عدد المطورين"), min_value=1, max_value=500,
                                     step=1, key="in_dev",
                                     help=T("Up to 5 = small, 6–20 = medium, more than 20 = large.",
                                            "حتى 5 = صغير، 6–20 = متوسط، أكثر من 20 = كبير."))
        rps = c2.number_input(T("Peak requests per second", "أقصى عدد طلبات في الثانية"), min_value=0,
                              max_value=1_000_000, step=10, key="in_rps",
                              help=T("Under 100 = low, 100 or more = high.", "أقل من 100 = منخفض، 100 أو أكثر = مرتفع."))

        st.subheader("▸ " + T("Step 2: Architecture drivers", "الخطوة 2: محركات القرار المعماري"))
        cols = st.columns(2)
        selections = {}
        for i, attr in enumerate(DRIVER_ATTRIBUTES):
            meta_attr = FEATURES[attr]
            with cols[i % 2]:
                selections[attr] = st.selectbox(
                    pick(meta_attr["label"]),
                    options=list(meta_attr["options"].keys()),
                    format_func=lambda k, m=meta_attr: pick(m["options"][k]),
                    help=pick(meta_attr["help"]),
                    key=f"f_{attr}",
                )

        submitted = st.form_submit_button("▸ " + T("Analyze Architecture", "تحليل البنية البرمجية"),
                                          type="primary", use_container_width=True)

    if submitted:
        team, traffic = to_categories(developers, rps)
        facts = {"team_size": team, "traffic": traffic, **selections}
        meta = {"name": name.strip(), "description": description.strip(),
                "developers": int(developers), "rps": int(rps)}
        st.session_state["result"] = {"facts": facts, "fired": infer(rules, facts), "meta": meta}
        st.rerun()

    result = st.session_state.get("result")
    if result is None:
        st.caption(T("Your result, inference diagram, and sidebar A–Z guide will appear after pressing Analyze.",
                     "ستظهر النتيجة، ومخطط الاستدلال، وشرح السايد بار من الألف للياء بعد الضغط على تحليل."))
        return

    facts, fired, meta = result["facts"], result["fired"], result["meta"]

    st.divider()
    st.header("◈ " + (meta["name"] or T("Untitled Project", "مشروع بدون اسم")))
    if meta["description"]:
        st.markdown(f"> {meta['description']}")

    if not fired:
        st.warning(T(
            "No rule matches this profile. Add a rule to architecture_rules_clean.csv that covers it.",
            "لا توجد قاعدة تنطبق على هذا الملف. أضف قاعدة في architecture_rules_clean.csv تغطيه.",
        ))
        return

    best = fired[0]
    arch = best["architecture"]
    ranking, rcols = build_ranking(fired)

    st.success(f"{ARCH[arch]['icon']} **{T('Recommended architecture', 'البنية الموصى بها')}: {arch_name(arch)}**")

    st.info(
        f"**{T('In simple words', 'بكلمات بسيطة')}:** {simple_text(arch)['one_line']}\n\n"
        f"**{T('Analogy', 'تشبيه مبسط')}:** {simple_text(arch)['analogy']}"
    )

    m1, m2, m3 = st.columns(3)
    m1.metric(T("Top priority", "أعلى أولوية"), int(best["priority"]))
    m2.metric(T("Matching rules", "القواعد المنطبقة"), len(fired))
    m3.metric(T("Candidate architectures", "البنى المرشحة"), len(ranking))

    # Tabs for Architecture Diagram vs Inference Diagram vs A-to-Z Guide
    tab_inf, tab_arch, tab_atoz = st.tabs([
        "⑂ " + T("Inference Diagram", "مخطط الاستدلال"),
        "❖ " + T("Architecture Blueprint", "مخطط البنية المعمارية"),
        "📖 " + T("Complete Guide (A–Z)", "الشرح الكامل (من الألف للياء)"),
    ])

    with tab_inf:
        st.caption(T(
            "Visualizes how your inputs triggered matching rules, resolved priority conflicts, and produced the final recommendation.",
            "يوضح بصرياً كيف أدت مدخلاتك إلى تفعيل القواعد، وحل التعارض بالأولوية، والوصول للتوصية النهائية.",
        ))
        st.graphviz_chart(build_inference_diagram(facts, fired), use_container_width=True)

    with tab_arch:
        st.markdown(f"**{T('Why this fits', 'لماذا تناسب مشروعك')}:** {best['reason']}")
        st.markdown(f"**{T('Source', 'المرجع')}:** *{best['source']}* · {T('Rule', 'القاعدة')} `{best['rule_id']}`")
        st.graphviz_chart(DIAGRAMS[arch], use_container_width=True)

    with tab_atoz:
        st.markdown(f"### {ARCH[arch]['icon']} {arch_name(arch)} — {T('From A to Z', 'من الألف إلى الياء')}")
        st.markdown(f"**1. {T('Core Concept', 'الفكرة الأساسية')}:** {arch_text(arch, 'description')}")
        st.markdown(f"**2. {T('How It Works Under the Hood', 'آلية العمل خطوة بخطوة')}:** {arch_text(arch, 'how_it_works')}")
        c_left, c_right = st.columns(2)
        with c_left:
            st.markdown(f"**3. {T('Main Components', 'المكونات الرئيسية')}:**")
            for comp in arch_text(arch, "components"):
                st.markdown(f"- {comp}")
            st.markdown(f"**4. {T('Recommended Tech Stack', 'أشهر التقنيات المستخدمة')}:**\n`{arch_text(arch, 'tech_stack')}`")
        with c_right:
            st.markdown(f"**5. {T('Implementation Roadmap', 'خطوات التنفيذ العملية')}:**")
            for idx_s, step in enumerate(arch_text(arch, "steps_to_build"), 1):
                st.markdown(f"{idx_s}. {step}")
        st.markdown(f"**6. {T('When to Use', 'متى تستخدمها')}:** {arch_text(arch, 'best_for')}")
        st.markdown(f"**7. {T('When to Avoid', 'متى تتجنبها')}:** {arch_text(arch, 'when_to_avoid')}")

    st.subheader("▸ " + T("Ranked candidates", "ترتيب البنى المرشحة"))
    st.dataframe(ranking, hide_index=True, use_container_width=True)
    st.bar_chart(ranking.set_index(rcols[0])[rcols[1]])

    st.subheader("▸ " + T("What would change this recommendation?", "ماذا يغيّر هذه التوصية؟"))
    changes = what_if(facts, arch)
    if not changes:
        st.info(T("No single change would alter this result. The recommendation is stable.",
                  "لا يوجد تغيير واحد يغيّر هذه النتيجة. التوصية مستقرة."))
    else:
        for attr, value, new_arch in changes[:8]:
            st.markdown(
                f"- {T('If', 'إذا أصبح')} **{pick(FEATURES[attr]['label'])}** = "
                f"*{pick(FEATURES[attr]['options'][value])}* → **{arch_name(new_arch)}**"
            )

    with st.expander("▸ " + T("Detailed Reasoning Trace & Input Mapping", "تتبع الاستدلال التفصيلي وتفسير المدخلات")):
        st.table(pd.DataFrame([
            {T("Your input", "مدخلك"): f"{meta['developers']} {T('developers', 'مطوراً')}",
             T("Category used", "الفئة المستخدمة"): pick(FEATURES["team_size"]["options"][facts["team_size"]])},
            {T("Your input", "مدخلك"): f"{meta['rps']} {T('req/s', 'طلب/ث')}",
             T("Category used", "الفئة المستخدمة"): pick(FEATURES["traffic"]["options"][facts["traffic"]])},
        ]))
        for r in fired:
            st.markdown(
                f"- `{r['rule_id']}` → **{arch_name(r['architecture'])}** "
                f"({T('priority', 'الأولوية')} {r['priority']}) {T('when', 'عندما')} {conditions_text(r)}"
            )

    st.download_button(
        "⬇ " + T("Download full report (.md)", "تحميل التقرير الشامل (.md)"),
        data=build_report(meta, facts, fired),
        file_name="architecture_report.md",
        mime="text/markdown",
        use_container_width=True,
    )


def render_encyclopedia_and_idea():
    st.title("📖 " + T("Project Idea & All Architectures (A–Z)", "فكرة المشروع ودليل المعماريات الشامل"))

    # Section 1: Project Idea & Expert System Architecture
    st.markdown(
        f"""<div class="ui-card">
        <span class="ui-badge">{T("PROJECT CONCEPT", "فكرة المشروع")}</span>
        <h3>{T("Why this Expert System exists", "لماذا بنينا هذا النظام الخبير؟")}</h3>
        <p>{T(
            "Choosing the wrong software architecture early on either over-engineers a simple MVP (wasting months on Microservices) or creates a tangled Monolith that cannot scale. "
            "This project encodes proven software engineering heuristics (from Martin Fowler, Sam Newman, and Domain-Driven Design) into an explainable Rule-Based Expert System.",
            "اختيار بنية برمجية خاطئة في بداية المشروع يؤدي إما إلى تعقيد مفرط لنسخة أولية بسيطة (مثل بناء Microservices لفريق صغير) أو إلى تطبيق متشابك يصعب توسيعه لاحقاً. "
            "يقوم هذا المشروع بتحويل خبرات وقواعد هندسة البرمجيات الموثقة إلى نظام خبير ذكي يرشح البنية الأنسب ويشرح سبب القرار بشفافية كاملة."
        )}</p>
        </div>""",
        unsafe_allow_html=True,
    )

    st.subheader("⑂ " + T("How the Inference Engine Works", "مخطط عمل محرك الاستدلال في المشروع"))
    system_dot = """
    digraph System {
        rankdir=LR;
        bgcolor="transparent";
        node [shape=box, style="rounded,filled", fillcolor="#1e293b", fontcolor="#f8fafc", color="#38bdf8"];
        edge [color="#94a3b8", fontcolor="#cbd5e1"];
        User [label="User Inputs\\n(7 Attributes)"];
        KB [shape=cylinder, label="Knowledge Base\\n(rules.csv)"];
        Engine [fillcolor="#312e81", label="Inference Engine\\n(Match + Priority Sort)"];
        Explain [fillcolor="#0284c7", label="Explanation Facility\\n(Inference Diagram + What-If + A-Z)"];
        User -> Engine [label="Facts"];
        KB -> Engine [label="IF-THEN Rules"];
        Engine -> Explain [label="Ranked Decisions"];
    }
    """
    st.graphviz_chart(system_dot, use_container_width=True)

    st.divider()
    st.subheader("❖ " + T("All Six Recommended Architectures — From A to Z", "شرح جميع البنى المعمارية الست — من الألف إلى الياء"))
    st.caption(T(
        "Select any architecture below or browse all six patterns to see what each one does, its structure, tech stack, and step-by-step build guide.",
        "اختر أي معمارية أو تصفح الأنماط الستة لمعرفة وظيفتها، مكوناتها، تقنياتها، وخطوات بنائها من الألف إلى الياء.",
    ))

    # Summary comparison table of all 6 architectures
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

    # Detailed A-to-Z cards for every architecture
    for name in ARCH:
        with st.expander(f"{ARCH[name]['icon']} {arch_name(name)} — {arch_text(name, 'summary')}", expanded=False):
            st.info(f"**{T('Simple Analogy', 'التشبيه المبسط')}:** {simple_text(name)['analogy']}")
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
            st.markdown(f"**9. {T('Real-World Example', 'مثال واقعي')}:** {arch_text(name, 'example')}")


def render_knowledge_base():
    st.title("⊞ " + T("Knowledge Base", "قاعدة المعرفة"))
    st.caption(T("The rules the engine uses, loaded from architecture_rules_clean.csv.",
                 "القواعد التي يستخدمها المحرك من ملف architecture_rules_clean.csv."))

    st.subheader("▸ " + T("Rules per architecture", "توزيع القواعد لكل نمط معماري"))
    st.bar_chart(rules["architecture"].value_counts())

    st.subheader("▸ " + T("Browse & filter rules", "استعراض وفلترة القواعد"))
    all_archs = sorted(rules["architecture"].unique())
    chosen = st.multiselect(T("Filter by architecture", "فلترة حسب النمط"), all_archs, default=all_archs)
    view = rules[rules["architecture"].isin(chosen)] if chosen else rules
    st.dataframe(view, hide_index=True, use_container_width=True)

    st.download_button(
        "⬇ " + T("Export rules (.csv)", "تصدير القواعد (.csv)"),
        data=view.to_csv(index=False).encode("utf-8-sig"),
        file_name="architecture_rules_export.csv",
        mime="text/csv",
    )


def render_glossary():
    st.title("? " + T("Glossary", "قاموس المصطلحات"))
    terms = [
        ("Monolith", "تطبيق متكامل", "One application deployed as a single unit.", "تطبيق واحد يُنشر كوحدة واحدة."),
        ("Modular Monolith", "تطبيق واحد معياري", "A monolith with strict internal module boundaries.", "تطبيق واحد بحدود صارمة بين وحداته الداخلية."),
        ("Microservices", "خدمات مصغّرة", "Small independent services, each owning its data.", "خدمات صغيرة مستقلة، كل منها يملك بياناته."),
        ("Event-Driven", "معتمدة على الأحداث", "Components communicate by publishing and consuming events.", "المكونات تتواصل بنشر الأحداث واستهلاكها."),
        ("Serverless", "بلا خوادم", "Cloud functions that run on demand and are billed per execution.", "دوال سحابية تعمل عند الطلب وتُحاسب حسب كل تنفيذ."),
        ("Layered", "طبقات", "Code split into horizontal layers, each using the one below it.", "كود مقسم إلى طبقات أفقية، كل طبقة تستخدم التي تحتها."),
        ("Bounded context", "السياق المحدود", "A boundary inside which one business model is consistent (DDD).", "حد داخله يكون نموذج العمل متسقاً (من التصميم الموجّه بالمجال)."),
        ("Event broker", "وسيط الأحداث", "A system such as Kafka or RabbitMQ that routes events between services.", "نظام مثل Kafka أو RabbitMQ ينقل الأحداث بين الخدمات."),
        ("Cold start", "بدء بارد", "Delay when a serverless function runs after being idle.", "تأخير عندما تعمل دالة بلا خوادم بعد فترة خمول."),
        ("ADR", "سجل القرار المعماري", "Architecture Decision Record: a short document explaining one decision and why.", "وثيقة قصيرة تشرح قراراً معمارياً واحداً ولماذا اتُخذ."),
        ("Inference Engine", "محرك الاستدلال", "The core reasoning component that matches facts against IF-THEN rules.", "المكون الأساسي الذي يطابق المعطيات مع القواعد لاستنتاج القرار."),
        ("Priority & Specificity", "الأولوية والتخصيص", "Conflict resolution criteria when multiple rules match simultaneously.", "معايير حل التعارض عند انطباق أكثر من قاعدة في نفس الوقت."),
    ]
    for en_term, ar_term, en_def, ar_def in terms:
        st.markdown(f"**{T(en_term, ar_term)}**")
        st.markdown(T(en_def, ar_def))
        st.markdown("---")


# =====================================================================
# 8) Navigation + Dynamic Sidebar A-to-Z Recommendation Panel
# =====================================================================
PAGES = [
    T("◈ Home", "◈ الرئيسية"),
    T("▸ Advisor", "▸ المستشار"),
    T("📖 Project Idea & A–Z Guide", "📖 فكرة المشروع ودليل المعماريات"),
    T("⊞ Knowledge Base", "⊞ قاعدة المعرفة"),
    T("? Glossary", "? المصطلحات"),
]
choice = st.sidebar.radio(T("Navigation", "التنقل"), PAGES)

st.sidebar.divider()

# Dynamic Sidebar Section: Explains the Recommended Architecture from A to Z
active_result = st.session_state.get("result")
if active_result and active_result.get("fired"):
    rec_arch = active_result["fired"][0]["architecture"]
    st.sidebar.markdown(
        f"""<div class="sidebar-rec-box">
            <div class="sidebar-rec-title">{T("Recommended Architecture", "البنية الموصى بها حالياً")}</div>
            <div class="sidebar-rec-name">{ARCH[rec_arch]['icon']} {arch_name(rec_arch)}</div>
        </div>""",
        unsafe_allow_html=True,
    )
    with st.sidebar.expander("📖 " + T("Full A–Z Guide", "شرح كامل من الألف للياء"), expanded=True):
        st.markdown(f"**{T('What it is', 'ما هي')}:**\n{arch_text(rec_arch, 'description')}")
        st.markdown(f"**{T('How it works', 'كيف تعمل')}:**\n{arch_text(rec_arch, 'how_it_works')}")
        st.markdown(f"**{T('Components', 'المكونات')}:**")
        for comp in arch_text(rec_arch, "components"):
            st.markdown(f"- {comp}")
        st.markdown(f"**{T('Tech Stack', 'التقنيات')}:**\n`{arch_text(rec_arch, 'tech_stack')}`")
        st.markdown(f"**{T('Build Steps', 'خطوات التنفيذ')}:**")
        for idx_s, step in enumerate(arch_text(rec_arch, "steps_to_build"), 1):
            st.markdown(f"{idx_s}. {step}")
        st.markdown(f"**{T('Avoid when', 'تجنبها عند')}:**\n{arch_text(rec_arch, 'when_to_avoid')}")
else:
    st.sidebar.info(
        T(
            "Run an analysis in the **Advisor** tab to unlock the full A–Z guide for your recommended architecture right here.",
            "شغّل التحليل في صفحة **المستشار** ليظهر لك هنا شرح البنية الموصى بها من الألف للياء.",
        )
    )

st.sidebar.divider()
st.sidebar.caption(T("Rule-based Expert System · Interactive UI", "نظام خبير قائم على القواعد · واجهة تفاعلية"))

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
