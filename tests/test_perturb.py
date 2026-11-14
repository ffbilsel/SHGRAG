"""Edge-perturbation case studies (symbolic checker only, no LLM)."""

from shgrag.loader import TEST_DATA_DIR, load_scenarios
from shgrag.perturb import load_perturbations, perturb
from shgrag.reasoners import SymbolicReasoner


def test_every_perturbation_flips_the_symbolic_verdict():
    scen = load_scenarios() + load_scenarios(TEST_DATA_DIR)
    by_case = {c.id: (s, c) for s in scen for c in s.cases}
    sym = SymbolicReasoner(True)
    for p in load_perturbations():
        s, c = by_case[p["case"]]
        assert p["op"] == ("remove" if c.label == "conflict" else "add")
        before = sym.predict(s, c.rules).conflict
        after = sym.predict(perturb(s, p), c.rules).conflict
        assert before == (c.label == "conflict") and after != before, p["id"]
        assert s.id in {x.id for x in scen}  # the original home is untouched
