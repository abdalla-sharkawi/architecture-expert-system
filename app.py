import pandas as pd
import streamlit as st

st.set_page_config(page_title="اختيار البنية البرمجية", page_icon="🏗️", layout="centered")

# ---------- 1) الخصائص وقيمها الممكنة ----------
OPTIONS = {
    "team_size":           ["small", "medium", "large"],
    "traffic":             ["low", "high"],
    "independent_scaling": ["yes", "no"],
    "realtime":            ["yes", "no"],
    "workload_pattern":    ["steady", "spiky"],
    "domain_complexity":   ["low", "high"],
    "time_to_market":      ["fast", "normal"],
}
ATTRIBUTES = list(OPTIONS.keys())

LABELS = {
    "team_size":           "حجم الفريق",
    "traffic":             "حجم الحمل",
    "independent_scaling": "يحتاج توسعاً مستقلاً",
    "realtime":            "يحتاج وقتاً فعلياً",
    "workload_pattern":    "نمط الحمل",
    "domain_complexity":   "تعقيد المجال",
    "time_to_market":      "سرعة الإطلاق",
}

# ---------- 2) تحميل القواعد (مرة واحدة وتُخزَّن في الذاكرة) ----------
@st.cache_data
def load_rules():
    rules = pd.read_csv("architecture_rules_clean.csv", dtype=str)
    rules["priority"] = rules["priority"].astype(int)
    return rules

rules = load_rules()

# ---------- 3) المطابقة والاستنتاج ----------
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

# ---------- 4) واجهة المستخدم ----------
st.title("🏗️ نظام اختيار البنية البرمجية")
st.write("أجب عن الأسئلة التالية عن مشروعك، ثم اضغط الزر للحصول على التوصية.")

facts = {}
col1, col2 = st.columns(2)
for i, attr in enumerate(ATTRIBUTES):
    container = col1 if i % 2 == 0 else col2
    with container:
        facts[attr] = st.selectbox(LABELS[attr], OPTIONS[attr], key=attr)

if st.button("احسب التوصية", type="primary", use_container_width=True):
    fired = infer(facts)

    if not fired:
        st.warning("⚠️ لا توجد قاعدة تنطبق على هذه الحالة. أضف قاعدة جديدة إلى الملف.")
    else:
        best = fired[0]
        st.success(f"✅ البنية المقترحة: **{best['architecture']}**")
        st.write(f"**السبب:** {best['reason']}")
        st.write(f"**المرجع:** {best['source']}")
        st.caption(f"القاعدة {best['rule_id']}، الأولوية {best['priority']}")

        if len(fired) > 1:
            st.markdown("**قواعد أخرى انطبقت على الحالة:**")
            for r in fired[1:]:
                st.write(f"- **{r['architecture']}** ({r['rule_id']}، الأولوية {r['priority']}): {r['reason']}")

# ---------- 5) عرض قاعدة المعرفة ----------
with st.expander("📚 عرض جميع القواعد"):
    st.dataframe(rules, use_container_width=True)
