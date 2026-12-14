import itertools
import pytest
from engine import load_rules, infer, to_categories, ATTRIBUTES

VALUES = {
    "team_size": ["small", "medium", "large"],
    "traffic": ["low", "high"],
    "independent_scaling": ["yes", "no"],
    "realtime": ["yes", "no"],
    "workload_pattern": ["steady", "spiky"],
    "domain_complexity": ["low", "high"],
    "time_to_market": ["fast", "normal"],
}
RULES = load_rules()


def test_every_combination_has_a_recommendation():
    count = 0
    for combo in itertools.product(*[VALUES[a] for a in ATTRIBUTES]):
        facts = dict(zip(ATTRIBUTES, combo))
        fired = infer(RULES, facts)
        assert fired, f"No rule matched: {facts}"
        assert fired[0]["priority"] >= fired[-1]["priority"]  # sorted correctly
        count += 1
    assert count == 192


@pytest.mark.parametrize("developers, expected", [
    (1, "small"), (5, "small"), (6, "medium"), (20, "medium"), (21, "large"), (10_000, "large"),
])
def test_team_boundaries(developers, expected):
    assert to_categories(developers, 0)[0] == expected


@pytest.mark.parametrize("rps, expected", [
    (0, "low"), (99, "low"), (100, "high"), (1_000_000, "high"),
])
def test_traffic_boundaries(rps, expected):
    assert to_categories(1, rps)[1] == expected


def test_extreme_inputs_do_not_crash():
    team, traffic = to_categories(500, 1_000_000)
    assert (team, traffic) == ("large", "high")
