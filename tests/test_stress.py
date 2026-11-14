"""Held-out condition variants for verified repairs (no LLM)."""

from shgrag.loader import load_scenarios
from shgrag.repair import load_specs
from shgrag.stress import (apply_edits, load_variants, load_witnesses, sanity_check_variants, stress_repairs,
                           _passes, _with_base)
from shgrag.repair import _scoped


def _setup():
    scenarios = load_scenarios()
    return scenarios, load_specs(), load_variants(), load_witnesses()


def test_variants_are_sound_on_original_rules_and_witnesses_pass():
    scenarios, specs, variants, witnesses = _setup()
    assert sanity_check_variants(scenarios, specs, variants, witnesses) == []
    assert set(variants) <= {sp["case"] for sp in specs}


def _row(case_id, proposal, cond="graph"):
    return dict(case_id=case_id, type="physical", condition=cond, run=0, success=True,
                attempts=[dict(proposal={"graph_path": [], "rationale": "", **proposal})])


def test_single_guard_misses_later_mode_switch_but_two_edit_witness_does_not():
    scenarios, specs, variants, witnesses = _setup()
    guard = {"target_rule": "R1", "operation": "add_condition",
             "condition": {"type": "env", "ref": "home_mode", "op": "!=", "value": "away"}}
    rec = stress_repairs([_row("s01_c1", guard)], scenarios, specs, variants)[0]
    assert rec["spec_ok"]  # passes what the verifier checked
    hz = [v for v in rec["variants"] if v["kind"] == "hazard"]
    assert hz and not hz[0]["passed"]  # but the conflict returns when the home goes away after 23:00

    s = next(s for s in scenarios if s.id.startswith("s01"))
    c = next(c for c in s.cases if c.id == "s01_c1")
    sp = next(sp for sp in specs if sp["case"] == "s01_c1")
    rep = _scoped(apply_edits(s, witnesses["s01_c1"]), c.rules)
    assert all(_passes(rep, _with_base(sp, v), v["kind"], {}) for v in variants["s01_c1"])


def test_unsuccessful_rows_are_skipped():
    scenarios, specs, variants, _ = _setup()
    row = _row("s01_c1", {"target_rule": "R1", "operation": "add_condition",
                          "condition": {"type": "env", "ref": "home_mode", "op": "!=", "value": "away"}})
    row["success"] = False
    assert stress_repairs([row], scenarios, specs, variants) == []
