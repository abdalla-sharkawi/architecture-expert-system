import itertools
from engine import load_rules, infer, ATTRIBUTES

VALUES = {
    "team_size": ["small", "medium", "large"],
    "traffic": ["low", "high"],
    "independent_scaling": ["yes", "no"],
    "realtime": ["yes", "no"],
    "workload_pattern": ["steady", "spiky"],
    "domain_complexity": ["low", "high"],
    "time_to_market": ["fast", "normal"],
}

rules = load_rules()
gaps = []
for combo in itertools.product(*[VALUES[a] for a in ATTRIBUTES]):
    facts = dict(zip(ATTRIBUTES, combo))
    if not infer(rules, facts):
        gaps.append(facts)

print(f"Uncovered combinations: {len(gaps)} of 192")
for g in gaps:
    print(g)
