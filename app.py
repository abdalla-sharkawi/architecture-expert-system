import pandas as pd
import streamlit as st

st.set_page_config(page_title="Software Architecture Advisor", page_icon="🏗️", layout="wide")

# =====================================================================
# 0) Inference engine (inlined so the app has no local imports)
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
# 1) Language selector and helpers
# =====================================================================
LANG_CHOICE = st.sidebar.radio("Language / اللغة", ["English", "العربية"], horizontal=True)
LANG = "ar" if LANG_CHOICE == "العربية" else "en"

if LANG == "ar":
    st.markdown(
        """
        <style>
        .stApp, .stMarkdown, label, p, li, h1, h2, h3 {direction: rtl; text-align: right;}
        [data-testid="stMarkdownContainer"] code {
            direction: ltr; unicode-bidi: isolate; display: inline-block;
        }
        [data-testid="stMarkdownContainer"] bdi {unicode-bidi: isolate;}
        </style>
        """,
        unsafe_allow_html=True,
    )


def T(en, ar):
    """Return the text in the active language."""
    return ar if LANG == "ar" else en


def pick(pair):
    """Pick the English or Arabic item from an (en, ar) tuple."""
    return pair[1] if LANG == "ar" else pair[0]


# =====================================================================
# 2) Input features (keys match the columns in architecture_rules_clean.csv)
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
# 3) Architecture knowledge (both languages)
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
        "icon": "🧱",
        "en": {
            "summary": "One codebase, one deployable unit.",
            "description": "All features live in one application, built and deployed together, usually with one database.",
            "best_for": "Small teams, MVPs, and products with modest traffic.",
            "pros": ["Simple to build, test, and deploy", "Low operational overhead", "Easy to debug"],
            "cons": ["Code can become tangled as it grows", "The whole app scales together", "Changes slow down over time"],
            "example": "A clinic booking website with one codebase and one database.",
            "team": "Small", "ops": "Low", "speed": "Fastest",
        },
        "ar": {
            "summary": "قاعدة كود واحدة ووحدة نشر واحدة.",
            "description": "كل الميزات موجودة في تطبيق واحد يُبنى وينشر معاً، وغالباً بقاعدة بيانات واحدة.",
            "best_for": "الفرق الصغيرة، والنسخ الأولية (MVP)، والمنتجات ذات الحمل المعتدل.",
            "pros": ["بسيط في البناء والاختبار والنشر", "تكلفة تشغيل منخفضة", "سهولة تتبع الأخطاء"],
            "cons": ["قد يصبح الكود متشابكاً مع النمو", "يتوسع التطبيق كله معاً", "تتباطأ التغييرات مع الوقت"],
            "example": "موقع حجز لعيادة بقاعدة كود واحدة وقاعدة بيانات واحدة.",
            "team": "صغير", "ops": "منخفض", "speed": "الأسرع",
        },
    },
    "Modular Monolith": {
        "icon": "🧩",
        "en": {
            "summary": "One deployable unit with strict internal module boundaries.",
            "description": "Deployed as one unit, but divided into modules that talk through clear interfaces and never touch each other's data directly.",
            "best_for": "Growing products and mid-sized teams that want structure without distributed-system costs.",
            "pros": ["Clear boundaries keep code maintainable", "Still simple to deploy", "Easy to split into services later"],
            "cons": ["Needs discipline to keep boundaries", "Still scales as one unit", "A shared database can become a bottleneck"],
            "example": "An e-commerce platform with separate internal modules for catalog, orders, and payments.",
            "team": "Small–Medium", "ops": "Low–Medium", "speed": "Fast",
        },
        "ar": {
            "summary": "وحدة نشر واحدة مع حدود واضحة بين الوحدات الداخلية.",
            "description": "يُنشر التطبيق كوحدة واحدة، لكنه مقسم إلى وحدات تتواصل عبر واجهات واضحة ولا تصل إلى بيانات بعضها مباشرة.",
            "best_for": "المنتجات المتنامية والفرق المتوسطة التي تريد تنظيماً دون تكلفة الأنظمة الموزعة.",
            "pros": ["الحدود الواضحة تحافظ على سهولة الصيانة", "ما زال النشر بسيطاً", "سهولة فصل الوحدات إلى خدمات لاحقاً"],
            "cons": ["يحتاج انضباطاً للحفاظ على الحدود", "ما زال يتوسع كوحدة واحدة", "قاعدة البيانات المشتركة قد تصبح عنق زجاجة"],
            "example": "منصة تجارة إلكترونية بوحدات داخلية منفصلة للكتالوج والطلبات والدفع.",
            "team": "صغير–متوسط", "ops": "منخفض–متوسط", "speed": "سريع",
        },
    },
    "Layered": {
        "icon": "🥞",
        "en": {
            "summary": "Code organized into horizontal layers.",
            "description": "Typically presentation, business logic, and data access. Each layer only talks to the one directly below it.",
            "best_for": "Traditional business applications and teams familiar with classic enterprise patterns.",
            "pros": ["Familiar and easy to understand", "Clear separation of concerns", "Works well for simple domains"],
            "cons": ["Layers can become rigid", "Business logic can leak across layers", "Limited scalability for complex systems"],
            "example": "An internal HR system with a web UI, a rules layer, and a database layer.",
            "team": "Small–Medium", "ops": "Low", "speed": "Fast",
        },
        "ar": {
            "summary": "الكود منظم في طبقات أفقية.",
            "description": "عادةً طبقة العرض، وطبقة منطق العمل، وطبقة الوصول إلى البيانات. كل طبقة تتعامل فقط مع الطبقة التي تحتها مباشرة.",
            "best_for": "تطبيقات الأعمال التقليدية والفرق المعتادة على الأنماط المؤسسية الكلاسيكية.",
            "pros": ["مألوفة وسهلة الفهم", "فصل واضح للمسؤوليات", "مناسبة للمجالات البسيطة"],
            "cons": ["قد تصبح الطبقات جامدة", "قد يتسرب منطق العمل بين الطبقات", "قابلية توسع محدودة للأنظمة المعقدة"],
            "example": "نظام موارد بشرية داخلي بواجهة ويب، وطبقة قواعد، وطبقة بيانات.",
            "team": "صغير–متوسط", "ops": "منخفض", "speed": "سريع",
        },
    },
    "Microservices": {
        "icon": "🔀",
        "en": {
            "summary": "Many small services, each independently deployable.",
            "description": "The system is split by business capability. Each service owns its data, deploys on its own, and talks over the network through APIs.",
            "best_for": "Large organizations with several teams that need independent scaling and release cycles.",
            "pros": ["Teams deploy independently", "Scale only the services that need it", "Each service can use its own technology"],
            "cons": ["High operational complexity", "Network failures and distributed data are hard", "Needs mature DevOps and monitoring"],
            "example": "A streaming platform with separate services for accounts, video processing, and recommendations.",
            "team": "Large", "ops": "High", "speed": "Slower",
        },
        "ar": {
            "summary": "خدمات صغيرة كثيرة، وكل منها قابل للنشر بشكل مستقل.",
            "description": "يُقسم النظام حسب القدرات التجارية. تملك كل خدمة بياناتها، وتُنشر بشكل مستقل، وتتواصل عبر الشبكة من خلال واجهات برمجية.",
            "best_for": "المؤسسات الكبيرة ذات الفرق المتعددة التي تحتاج توسعاً ودورات إطلاق مستقلة.",
            "pros": ["كل فريق ينشر بشكل مستقل", "توسيع الخدمات التي تحتاجه فقط", "يمكن لكل خدمة أن تستخدم تقنيتها الخاصة"],
            "cons": ["تعقيد تشغيلي عالٍ", "أعطال الشبكة والبيانات الموزعة صعبة", "يحتاج إلى DevOps ومراقبة ناضجة"],
            "example": "منصة بث بخدمات منفصلة للحسابات ومعالجة الفيديو والتوصيات.",
            "team": "كبير", "ops": "مرتفع", "speed": "أبطأ",
        },
    },
    "Event-Driven": {
        "icon": "📡",
        "en": {
            "summary": "Components communicate by producing and reacting to events.",
            "description": "Services publish events to a message broker (such as Kafka or RabbitMQ), and others consume them asynchronously. This allows real-time reactions and loose coupling.",
            "best_for": "Real-time systems, notifications, streaming data, and workflows that react to changes.",
            "pros": ["Loose coupling between components", "Supports real-time and async processing", "Handles high event volumes well"],
            "cons": ["Event flows are harder to trace", "Eventual consistency can confuse users", "Needs careful event design and versioning"],
            "example": "A ride-sharing app where a 'ride requested' event triggers driver matching, pricing, and notifications.",
            "team": "Medium–Large", "ops": "High", "speed": "Slower",
        },
        "ar": {
            "summary": "المكونات تتواصل عبر إنتاج الأحداث والتفاعل معها.",
            "description": "تنشر الخدمات أحداثاً إلى وسيط رسائل (مثل Kafka أو RabbitMQ)، وتستهلكها خدمات أخرى بشكل غير متزامن. هذا يتيح ردود فعل فورية وترابطاً ضعيفاً بين المكونات.",
            "best_for": "الأنظمة الفورية، والإشعارات، وتدفق البيانات، وسير العمل الذي يتفاعل مع التغييرات.",
            "pros": ["ترابط ضعيف بين المكونات", "يدعم المعالجة الفورية وغير المتزامنة", "يتعامل مع أحجام كبيرة من الأحداث"],
            "cons": ["تتبع تدفق الأحداث أصعب", "الاتساق المتأخر قد يربك المستخدم", "يحتاج تصميماً دقيقاً للأحداث وإصداراتها"],
            "example": "تطبيق نقل يُطلق حدث 'طلب رحلة' يشغّل مطابقة السائق والتسعير والإشعارات.",
            "team": "متوسط–كبير", "ops": "مرتفع", "speed": "أبطأ",
        },
    },
    "Serverless": {
        "icon": "☁️",
        "en": {
            "summary": "Functions run on managed cloud infrastructure, billed per execution.",
            "description": "Code is split into functions triggered by events or requests. The provider manages servers, scales automatically, and can scale to zero when idle.",
            "best_for": "Spiky or unpredictable workloads, small teams, and teams that want to avoid managing servers.",
            "pros": ["No server management", "Automatic scaling, even to zero", "You pay only for what runs"],
            "cons": ["Risk of vendor lock-in", "Cold-start delays", "Harder to test locally and monitor"],
            "example": "An image-resize function that runs only when users upload photos.",
            "team": "Small–Medium", "ops": "Medium", "speed": "Fast",
        },
        "ar": {
            "summary": "الدوال تعمل على بنية سحابية مُدارة، وتُحاسب حسب كل تنفيذ.",
            "description": "يُقسم الكود إلى دوال تُشغَّل بالأحداث أو الطلبات. يدير المزود الخوادم، ويتوسع تلقائياً، ويمكن أن يصل إلى الصفر عند الخمول.",
            "best_for": "الأحمال المتقطعة أو غير المتوقعة، والفرق الصغيرة، والفرق التي تريد تجنب إدارة الخوادم.",
            "pros": ["لا حاجة لإدارة الخوادم", "توسع تلقائي حتى الصفر", "تدفع فقط مقابل ما يعمل"],
            "cons": ["خطر الارتباط بمزود واحد", "تأخير بدء التشغيل (Cold Start)", "اختبار ومراقبة محلية أصعب"],
            "example": "دالة لتصغير الصور تعمل فقط عندما يرفع المستخدمون صوراً.",
            "team": "صغير–متوسط", "ops": "متوسط", "speed": "سريع",
        },
    },
}

SIMPLE = {
    "Monolith": {
        "en": {
            "one_line": "Everything lives in one app, built and deployed together.",
            "analogy": "Like one restaurant where the kitchen, the bar, and the bakery share one room. Easy to run when small, but crowded when busy.",
        },
        "ar": {
            "one_line": "كل شيء موجود في تطبيق واحد يُبنى وينشر معاً.",
            "analogy": "مثل مطعم واحد تعمل فيه المطبخ والبار والمخبز داخل غرفة واحدة. سهل الإدارة عندما يكون صغيراً، لكنه يزدحم عندما يكثر الزبائن.",
        },
    },
    "Modular Monolith": {
        "en": {
            "one_line": "Still one app, but split into separate rooms with clear doors between them.",
            "analogy": "Like one building with separate rooms for the kitchen, bar, and bakery. Each room has its own job and does not walk into the others' space.",
        },
        "ar": {
            "one_line": "ما زال تطبيقاً واحداً، لكنه مقسم إلى أقسام منفصلة لها حدود واضحة.",
            "analogy": "مثل مبنى واحد فيه غرف منفصلة للمطبخ والبار والمخبز. لكل غرفة عملها الخاص، ولا تدخل إلى مساحة الغرف الأخرى.",
        },
    },
    "Layered": {
        "en": {
            "one_line": "Work is organized in floors: each floor only talks to the floor below it.",
            "analogy": "Like a company with a reception floor, a managers floor, and a storage floor. Requests go down one floor at a time, and answers come back up.",
        },
        "ar": {
            "one_line": "العمل منظم في طوابق: كل طابق يتعامل فقط مع الطابق الذي تحته.",
            "analogy": "مثل شركة فيها طابق للاستقبال، وطابق للمديرين، وطابق للمستودع. الطلبات تنزل طابقاً بعد طابق، والردود تصعد بالترتيب.",
        },
    },
    "Microservices": {
        "en": {
            "one_line": "The app is cut into many small services, and each one runs on its own.",
            "analogy": "Like a shopping mall with many independent shops. If the bakery gets busy, you add bakers without touching the pharmacy. But the shops must coordinate, which takes effort.",
        },
        "ar": {
            "one_line": "يُقسم التطبيق إلى خدمات صغيرة كثيرة، وكل خدمة تعمل بشكل مستقل.",
            "analogy": "مثل مجمع تجاري فيه محلات مستقلة. إذا ازدحم المخبز تضيف خبازين دون أن تمس الصيدلية. لكن المحلات تحتاج إلى تنسيق، وهذا يتطلب جهداً.",
        },
    },
    "Event-Driven": {
        "en": {
            "one_line": "Parts of the app announce what happened, and interested parts react on their own.",
            "analogy": "Like a notice board in an office. Someone posts 'the order is ready', and whoever needs to know reacts. Nobody has to wait for anyone else.",
        },
        "ar": {
            "one_line": "أجزاء التطبيق تعلن ما حدث، والأجزاء المهتمة تتفاعل معه من تلقاء نفسها.",
            "analogy": "مثل لوحة إعلانات في مكتب. أحدهم يعلّق 'الطلب جاهز'، ومن يحتاج الخبر يتصرف بناءً عليه. لا أحد ينتظر أحداً.",
        },
    },
    "Serverless": {
        "en": {
            "one_line": "You run no servers. Small pieces of code run only when needed, and you pay per use.",
            "analogy": "Like calling a taxi instead of owning a car. You pay only for each trip, and the company takes care of the vehicle.",
        },
        "ar": {
            "one_line": "لا تشغّل أي خوادم. قطع صغيرة من الكود تعمل فقط عند الحاجة، وتدفع حسب الاستخدام.",
            "analogy": "مثل طلب سيارة أجرة بدلاً من امتلاك سيارة. تدفع فقط مقابل كل رحلة، والشركة تتولى الصيانة.",
        },
    },
}

DIAGRAMS = {
    "Monolith": 'digraph G { rankdir=LR; node [shape=box, style=rounded];'
                ' subgraph cluster_app { label="One deployable app"; UI; Orders; Catalog; }'
                ' DB [shape=cylinder, label="One database"];'
                ' UI -> Orders; UI -> Catalog; Orders -> DB; Catalog -> DB; }',
    "Modular Monolith": 'digraph G { rankdir=LR; node [shape=box, style=rounded];'
                ' subgraph cluster_app { label="One deployable app"; Catalog; Orders; Payments; }'
                ' Orders -> Payments [label="public API"]; Catalog -> Orders [label="public API"]; }',
    "Layered": 'digraph G { rankdir=TB; node [shape=box, style=rounded];'
               ' DB [shape=cylinder]; Presentation -> Business -> Data -> DB; }',
    "Microservices": 'digraph G { rankdir=LR; node [shape=box, style=rounded];'
                     ' GW [label="API Gateway"]; GW -> Accounts; GW -> Video; GW -> Recs;'
                     ' Accounts -> DB1 [label="own DB"]; Video -> DB2 [label="own DB"]; Recs -> DB3 [label="own DB"]; }',
    "Event-Driven": 'digraph G { rankdir=LR; node [shape=box, style=rounded];'
                    ' Producer -> Broker [label="publish event"];'
                    ' Broker -> Matching [label="subscribe"]; Broker -> Pricing; Broker -> Notify; }',
    "Serverless": 'digraph G { rankdir=LR; node [shape=box, style=rounded];'
                  ' Request -> Func1 [label="trigger"]; Func1 -> Storage [shape=cylinder];'
                  ' Upload -> Func2 [label="trigger"]; }',
}


def arch_name(name):
    return f"{name} ({ARCH_AR_NAME[name]})" if LANG == "ar" else name


def arch_text(name, key):
    return ARCH[name][LANG][key]


def simple_text(name):
    return SIMPLE[name][LANG]


# =====================================================================
# 4) Example projects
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
            if isinstance(value, tuple):  # (English, Arabic) text pair
                value = pick(value)
            st.session_state[key] = value


# =====================================================================
# 5) Knowledge base
# =====================================================================
@st.cache_data
def get_rules():
    return load_rules()


rules = get_rules()


# =====================================================================
# 6) Analysis helpers
# =====================================================================
def what_if(facts, best_arch):
    """Single-attribute changes that would change the top recommendation."""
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


def build_report(meta, facts, fired):
    best = fired[0]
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
        f"**{best['architecture']}**",
        "",
        f"{T('Reason', 'السبب')}: {best['reason']}",
        f"{T('Source', 'المرجع')}: {best['source']}",
        f"{T('Rule', 'القاعدة')}: {best['rule_id']} ({T('priority', 'الأولوية')} {best['priority']})",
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
    st.title("🏗️ " + T("Software Architecture Advisor", "مستشار البنية البرمجية"))
    st.markdown(
        T(
            "This expert system helps you choose a **software architecture** for your project. "
            "It applies rules drawn from well-known references, and explains every decision it makes.",
            "هذا النظام الخبير يساعدك على اختيار **البنية البرمجية** المناسبة لمشروعك. "
            "يطبّق قواعد مستخلصة من مراجع معروفة في هندسة البرمجيات، ويشرح كل قرار يتخذه.",
        )
    )

    c1, c2, c3 = st.columns(3)
    c1.metric(T("Architecture patterns", "أنماط معمارية"), len(ARCH))
    c2.metric(T("Decision rules", "قواعد القرار"), len(rules))
    c3.metric(T("Questions to answer", "أسئلة للإجابة"), len(ATTRIBUTES))

    st.subheader(T("How to use it", "طريقة الاستخدام"))
    s1, s2, s3 = st.columns(3)
    s1.markdown(T(
        "**1. Describe your project**\n\nEnter the team size, expected load, and key requirements.",
        "**1. صف مشروعك**\n\nأدخل حجم الفريق والحمل المتوقع والمتطلبات الأساسية.",
    ))
    s2.markdown(T(
        "**2. Run the analysis**\n\nThe engine finds every rule that matches and ranks them by priority.",
        "**2. شغّل التحليل**\n\nيبحث المحرك عن كل قاعدة منطبقة ويرتبها حسب الأولوية.",
    ))
    s3.markdown(T(
        "**3. Understand the result**\n\nSee the reasoning, what would change it, and download a report.",
        "**3. افهم النتيجة**\n\nشاهد التعليل، وما الذي يمكن أن يغيّرها، وحمّل تقريراً.",
    ))

    st.subheader(T("The six architecture patterns", "الأنماط المعمارية الستة"))
    st.caption(T("Expand any pattern to see what it is, when it fits, and its trade-offs.",
                 "افتح أي نمط لتعرف ما هو، ومتى يناسب، وما هي مقايضاته."))
    for name in ARCH:
        with st.expander(f"{ARCH[name]['icon']} {arch_name(name)}: {arch_text(name, 'summary')}"):
            st.info(f"💡 {simple_text(name)['one_line']}\n\n🔍 {simple_text(name)['analogy']}")
            st.graphviz_chart(DIAGRAMS[name])
            st.markdown(arch_text(name, "description"))
            st.markdown(f"**{T('Best for', 'الأنسب لـ')}:** {arch_text(name, 'best_for')}")
            left, right = st.columns(2)
            with left:
                st.markdown(f"**{T('Strengths', 'المزايا')}**")
                for p in arch_text(name, "pros"):
                    st.markdown(f"- {p}")
            with right:
                st.markdown(f"**{T('Trade-offs', 'المقايضات')}**")
                for c in arch_text(name, "cons"):
                    st.markdown(f"- {c}")
            st.markdown(f"**{T('Example', 'مثال')}:** {arch_text(name, 'example')}")

    st.subheader(T("Compare two patterns", "قارن بين نمطين"))
    names = list(ARCH.keys())
    a, b = st.columns(2)
    first = a.selectbox(T("First pattern", "النمط الأول"), names, index=0, format_func=arch_name, key="cmp_a")
    second = b.selectbox(T("Second pattern", "النمط الثاني"), names, index=2, format_func=arch_name, key="cmp_b")
    ca, cb = st.columns(2)
    for col, arch in ((ca, first), (cb, second)):
        with col:
            st.markdown(f"### {ARCH[arch]['icon']} {arch_name(arch)}")
            st.markdown(f"- **{T('Ideal team', 'الفريق المناسب')}:** {arch_text(arch, 'team')}")
            st.markdown(f"- **{T('Operational complexity', 'تعقيد التشغيل')}:** {arch_text(arch, 'ops')}")
            st.markdown(f"- **{T('Speed to market', 'سرعة الإطلاق')}:** {arch_text(arch, 'speed')}")
            st.markdown(f"- **{T('Best for', 'الأنسب لـ')}:** {arch_text(arch, 'best_for')}")


def render_advisor():
    st.title("🔍 " + T("Architecture Advisor", "مستشار البنية البرمجية"))
    st.info(T(
        "**Step 1:** Load an example or type your project details.  "
        "**Step 2:** Answer the architecture questions.  "
        "**Step 3:** Press Analyze to see the result below.",
        "**الخطوة 1:** حمّل مثالاً جاهزاً أو اكتب تفاصيل مشروعك.  "
        "**الخطوة 2:** أجب عن أسئلة البنية.  "
        "**الخطوة 3:** اضغط تحليل لرؤية النتيجة بالأسفل.",
    ))

    st.selectbox(
        T("Load an example project (optional)", "حمّل مشروعاً نموذجياً (اختياري)"),
        options=list(range(len(PRESETS))),
        format_func=lambda i: pick(PRESETS[i]["label"]),
        key="preset_idx",
        on_change=apply_preset,
    )

    with st.form("advisor_form"):
        st.subheader(T("Step 1: Project information", "الخطوة 1: معلومات المشروع"))
        name = st.text_input(T("Project name", "اسم المشروع"), key="in_name",
                             placeholder=T("e.g. Campus Food Delivery", "مثال: تطبيق توصيل طعام للجامعة"))
        description = st.text_area(T("Describe your project", "صف مشروعك"), key="in_desc", height=100,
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

        st.subheader(T("Step 2: Architecture drivers", "الخطوة 2: محركات القرار المعماري"))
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

        submitted = st.form_submit_button("🔍 " + T("Analyze", "تحليل"), type="primary", use_container_width=True)

    if submitted:
        team, traffic = to_categories(developers, rps)
        facts = {"team_size": team, "traffic": traffic, **selections}
        meta = {"name": name.strip(), "description": description.strip(),
                "developers": int(developers), "rps": int(rps)}
        st.session_state["result"] = {"facts": facts, "fired": infer(rules, facts), "meta": meta}

    result = st.session_state.get("result")
    if result is None:
        st.caption(T("Your result will appear here after you press Analyze.",
                     "ستظهر النتيجة هنا بعد الضغط على تحليل."))
        return

    facts, fired, meta = result["facts"], result["fired"], result["meta"]

    st.divider()
    st.header("📁 " + (meta["name"] or T("Untitled Project", "مشروع بدون اسم")))
    if meta["description"]:
        st.markdown(f"> {meta['description']}")

    with st.expander(T("🔄 How your inputs were interpreted", "🔄 كيف فُسِّرت مدخلاتك"), expanded=False):
        st.table(pd.DataFrame([
            {T("Your input", "مدخلك"): f"{meta['developers']} {T('developers', 'مطوراً')}",
             T("Category used", "الفئة المستخدمة"): pick(FEATURES["team_size"]["options"][facts["team_size"]])},
            {T("Your input", "مدخلك"): f"{meta['rps']} {T('req/s', 'طلب/ث')}",
             T("Category used", "الفئة المستخدمة"): pick(FEATURES["traffic"]["options"][facts["traffic"]])},
        ]))

    if not fired:
        st.warning(T(
            "⚠️ No rule matches this profile. Add a rule to architecture_rules_clean.csv that covers it.",
            "⚠️ لا توجد قاعدة تنطبق على هذا الملف. أضف قاعدة في architecture_rules_clean.csv تغطيه.",
        ))
        return

    best = fired[0]
    arch = best["architecture"]
    ranking, rcols = build_ranking(fired)

    st.success(f"{ARCH[arch]['icon']} **{T('Recommended architecture', 'البنية الموصى بها')}: {arch_name(arch)}**")

    st.info(
        f"**💡 {T('In simple words', 'بكلمات بسيطة')}:** {simple_text(arch)['one_line']}\n\n"
        f"**🔍 {T('Think of it like', 'تخيله كأنه')}:** {simple_text(arch)['analogy']}"
    )

    m1, m2, m3 = st.columns(3)
    m1.metric(T("Top priority", "أعلى أولوية"), int(best["priority"]))
    m2.metric(T("Matching rules", "القواعد المنطبقة"), len(fired))
    m3.metric(T("Candidate architectures", "البنى المرشحة"), len(ranking))

    st.markdown(f"**{T('Why this fits', 'لماذا تناسب')}:** {best['reason']}")
    st.markdown(f"**{T('Source', 'المرجع')}:** *{best['source']}* · {T('Rule', 'القاعدة')} `{best['rule_id']}`")
    st.markdown(f"**{T('About this pattern', 'عن هذا النمط')}:** {arch_text(arch, 'description')}")
    st.markdown(f"**{T('Best for', 'الأنسب لـ')}:** {arch_text(arch, 'best_for')}")
    st.graphviz_chart(DIAGRAMS[arch])

    st.subheader(T("Ranked candidates", "ترتيب البنى المرشحة"))
    st.dataframe(ranking, hide_index=True, use_container_width=True)
    st.bar_chart(ranking.set_index(rcols[0])[rcols[1]])

    st.subheader(T("🧭 What would change this recommendation?", "🧭 ماذا يغيّر هذه التوصية؟"))
    st.caption(T(
        "Each line shows one change to your answers that would lead the engine to a different architecture.",
        "كل سطر يعرض تغييراً واحداً في إجاباتك قد يقود المحرك إلى بنية مختلفة.",
    ))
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

    st.subheader(T("✅ Next steps for your team", "✅ الخطوات التالية لفريقك"))
    steps_en = [
        "Write the decision and its reasons in an Architecture Decision Record (ADR).",
        "Validate the assumptions about team size and traffic with real numbers.",
        "Prototype the riskiest part before committing to the full architecture.",
        "Revisit the decision when the team or traffic changes significantly.",
    ]
    steps_ar = [
        "وثّق القرار وأسبابه في سجل قرار معماري (ADR).",
        "تحقق من الافتراضات حول حجم الفريق والحمل بأرقام حقيقية.",
        "جرّب نموذجاً أولياً للجزء الأكثر خطورة قبل الالتزام بالبنية كاملة.",
        "أعد النظر في القرار عند تغيّر الفريق أو الحمل بشكل كبير.",
    ]
    for s in (steps_ar if LANG == "ar" else steps_en):
        st.markdown(f"- {s}")

    with st.expander("🧠 " + T("Reasoning trace", "تتبع الاستدلال")):
        st.markdown(f"**{T('Engine inputs', 'مدخلات المحرك')}:**")
        for attr in ATTRIBUTES:
            st.markdown(f"- {pick(FEATURES[attr]['label'])}: `{facts[attr]}`")
        st.markdown(f"**{T('Rules that fired (highest priority first)', 'القواعد المنطبقة (الأعلى أولوية أولاً)')}:**")
        for r in fired:
            st.markdown(
                f"- `{r['rule_id']}` → **{arch_name(r['architecture'])}** "
                f"({T('priority', 'الأولوية')} {r['priority']}) {T('when', 'عندما')} {conditions_text(r)}"
            )

    st.download_button(
        "⬇️ " + T("Download report (.md)", "تحميل التقرير (.md)"),
        data=build_report(meta, facts, fired),
        file_name="architecture_report.md",
        mime="text/markdown",
        use_container_width=True,
    )


def render_knowledge_base():
    st.title("📚 " + T("Knowledge Base", "قاعدة المعرفة"))
    st.caption(T("The rules the engine uses, from architecture_rules_clean.csv.",
                 "القواعد التي يستخدمها المحرك من ملف architecture_rules_clean.csv."))

    st.subheader(T("Rules per architecture", "عدد القواعد لكل نمط"))
    st.bar_chart(rules["architecture"].value_counts())

    st.subheader(T("Browse rules", "استعراض القواعد"))
    all_archs = sorted(rules["architecture"].unique())
    chosen = st.multiselect(T("Filter by architecture", "فلترة حسب النمط"), all_archs, default=all_archs)
    view = rules[rules["architecture"].isin(chosen)] if chosen else rules
    st.dataframe(view, hide_index=True, use_container_width=True)

    st.download_button(
        "⬇️ " + T("Export rules (.csv)", "تصدير القواعد (.csv)"),
        data=view.to_csv(index=False).encode("utf-8-sig"),
        file_name="architecture_rules_export.csv",
        mime="text/csv",
    )


def render_glossary():
    st.title("❓ " + T("Glossary", "المصطلحات"))
    terms = [
        ("Monolith", "تطبيق متكامل", "One application deployed as a single unit.", "تطبيق واحد يُنشر كوحدة واحدة."),
        ("Modular Monolith", "تطبيق واحد معياري", "A monolith with strict internal module boundaries.", "تطبيق واحد بحدود صارمة بين وحداته الداخلية."),
        ("Microservices", "خدمات مصغّرة", "Small independent services, each owning its data.", "خدمات صغيرة مستقلة، كل منها يملك بياناته."),
        ("Event-Driven", "معتمدة على الأحداث", "Components communicate by publishing and consuming events.", "المكونات تتواصل بنشر الأحداث واستهلاكها."),
        ("Serverless", "بلا خوادم", "Cloud functions that run on demand and are billed per execution.", "دوال سحابية تعمل عند الطلب وتُحاسب حسب كل تنفيذ."),
        ("Layered", "طبقات", "Code split into horizontal layers, each using the one below it.", "كود مقسم إلى طبقات أفقية، كل طبقة تستخدم التي تحتها."),
        ("Bounded context", "السياق المحدود", "A boundary inside which one business model is consistent (from Domain-Driven Design).", "حد داخله يكون نموذج العمل متسقاً (من التصميم الموجّه بالمجال DDD)."),
        ("Event broker", "وسيط الأحداث", "A system such as Kafka or RabbitMQ that routes events between services.", "نظام مثل Kafka أو RabbitMQ ينقل الأحداث بين الخدمات."),
        ("Cold start", "بدء بارد", "Delay when a serverless function runs after being idle.", "تأخير عندما تعمل دالة بلا خوادم بعد فترة خمول."),
        ("ADR", "سجل القرار المعماري", "Architecture Decision Record: a short document explaining one decision and why.", "وثيقة قصيرة تشرح قراراً معمارياً واحداً ولماذا اتُخذ."),
        ("Rule-based expert system", "نظام خبير قائم على القواعد", "A program that reasons with if-then rules written from expert knowledge.", "برنامج يستدل بقواعد 'إذا-فإن' مكتوبة من معرفة الخبراء."),
        ("Priority", "الأولوية", "When several rules match, the one with the highest priority wins.", "عند انطباق عدة قواعد، تفوز القاعدة ذات الأولوية الأعلى."),
    ]
    for en_term, ar_term, en_def, ar_def in terms:
        st.markdown(f"**{T(en_term, ar_term)}**")
        st.markdown(T(en_def, ar_def))
        st.markdown("---")


# =====================================================================
# 8) Navigation
# =====================================================================
PAGES = [
    T("🏠 Home", "🏠 الرئيسية"),
    T("🔍 Advisor", "🔍 المستشار"),
    T("📚 Knowledge Base", "📚 قاعدة المعرفة"),
    T("❓ Glossary", "❓ المصطلحات"),
]
choice = st.sidebar.radio(T("Navigate", "التنقل"), PAGES)
st.sidebar.divider()
st.sidebar.caption(T("Rule-based expert system · Built with Streamlit",
                     "نظام خبير قائم على القواعد · مبني بـ Streamlit"))

page = PAGES.index(choice)
if page == 0:
    render_home()
elif page == 1:
    render_advisor()
elif page == 2:
    render_knowledge_base()
else:
    render_glossary()
