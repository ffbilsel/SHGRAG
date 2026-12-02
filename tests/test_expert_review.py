"""Changes made after the expert review of 2026-12-02: label checks, the
timing/order sweep, add_rule / plan repairs, cross-case effects, rubric blinding."""

import csv

from shgrag.annotation import blind_sheet, score_sheet
from shgrag.label_check import run_label_checks
from shgrag.loader import TEST_DATA_DIR, load_scenarios
from shgrag.repair import (RepairPlan, _scoped, added_rules, apply_plan, load_specs, repair_system_prompt, rule_diff,
                           verify)
from shgrag.stress import load_alt_witnesses, load_side, load_variants, other_conflicts, stress_repairs, sweep_repair

GUARD_NIGHT = {"target_rule": "R1", "operation": "add_condition",
               "condition": {"type": "env", "ref": "home_mode", "op": "!=", "value": "night"}}


def _case(cid):
    for s in load_scenarios():
        for c in s.cases:
            if c.id == cid:
                return s, c
    raise KeyError(cid)


def _spec(cid):
    return next(sp for sp in load_specs() if sp["case"] == cid)


def test_label_checks_all_hold():
    rows = run_label_checks(load_scenarios() + load_scenarios(TEST_DATA_DIR))
    assert rows and all(r["ok"] for r in rows), [r["run"] for r in rows if not r["ok"]]


def test_dev_errata_relabels_s07_c2_only_with_flag():
    plain = {c.id: c for s in load_scenarios() for c in s.cases}
    fixed = {c.id: c for s in load_scenarios(errata=True) for c in s.cases}
    assert plain["s07_c2"].label == "clean" and fixed["s07_c2"].label == "conflict"


def test_sweep_finds_snapshot_guard_without_hand_written_variant():
    s, c = _case("s14_c1")
    sw = sweep_repair(s, apply_plan(s, [GUARD_NIGHT]), c, _spec("s14_c1"), [])
    assert sw["n_valid"] > 0 and sw["n_fail"] > 0
    assert any("23:3" in e or "23:4" in e or "23:5" in e for e in sw["examples"])


def test_add_rule_invariant_witness_is_robust_and_verified():
    s, c = _case("s14_c1")
    edits = load_alt_witnesses()["s14_c1"][0]
    rep = apply_plan(s, edits)
    new = added_rules(s, rep)
    assert len(new) == 1 and new[0] not in {r.id for r in s.rules}
    assert "(new)" in rule_diff(s, rep, ["R1"])
    v = verify(s, rep, _spec("s14_c1"), c.rules, sweep=True)
    assert v["resolved"] and v["intent"] and v["no_new"] and v["robust"], v["messages"]


def test_single_guard_fails_robustness_in_verifier():
    s, c = _case("s14_c1")
    v = verify(s, apply_plan(s, [GUARD_NIGHT]), _spec("s14_c1"), c.rules, sweep=True)
    assert v["resolved"] and not v["robust"]


def test_plan_schema_and_prompt():
    p = RepairPlan.model_validate({"edits": [GUARD_NIGHT], "graph_path": ["R1", "plug_bedside.power"], "rationale": "x"})
    assert len(p.edits) == 1
    assert "add_rule" in repair_system_prompt(True) and "add_rule" not in repair_system_prompt(False)
    assert "{add_rule}" not in repair_system_prompt(False)


def test_s05_home_mode_home_also_fixes_s05_c2():
    s, _ = _case("s05_c1")
    by_case = {c.id: (x, c) for x in load_scenarios() for c in x.cases}
    edit = {**GUARD_NIGHT, "condition": {"type": "env", "ref": "home_mode", "op": "==", "value": "home"}}
    oth = other_conflicts(s, apply_plan(s, [edit]), "s05_c1", load_specs(), load_side(), by_case)
    assert {o["case"]: o["effect"] for o in oth}["s05_c2"] == "fixed"
    oth = other_conflicts(s, apply_plan(s, [GUARD_NIGHT]), "s05_c1", load_specs(), load_side(), by_case)
    assert {o["case"]: o["effect"] for o in oth}["s05_c2"] == "still occurs"


def test_stress_accepts_plan_proposals():
    row = dict(case_id="s14_c1", type="physical", condition="graph", run=0, success=True,
               attempts=[dict(proposal={"edits": load_alt_witnesses()["s14_c1"][0], "graph_path": [], "rationale": ""})])
    rec = stress_repairs([row], load_scenarios(), load_specs(), load_variants())[0]
    assert rec["spec_ok"] and rec["sweep"]["ok"] and "add_rule" in rec["edit"]


def test_blind_sheet_drops_condition_and_score_recovers_it(tmp_path):
    src = tmp_path / "sheet.csv"
    rows = [dict(item="0", condition="graph", stratum="TP", split="dev", case_id="s01_c1", E1_direction="1"),
            dict(item="1", condition="text", stratum="FN", split="dev", case_id="s01_c2", E1_direction="0")]
    with open(src, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    out = tmp_path / "blind.csv"
    blind_sheet(src, out)
    header = next(csv.reader(open(out)))
    assert "condition" not in header and "stratum" not in header
    sc = score_sheet(out, key=src)
    assert sc["graph"]["E1_direction"]["rate"] == 1.0 and sc["text"]["E1_direction"]["rate"] == 0.0
