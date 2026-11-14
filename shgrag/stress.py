"""Held-out stress check of verified repairs.

The repair loop accepts an edit when the hazard and intent runs of
data/repair/repair_cases.yaml pass. Those runs were also the verifier's
feedback, so passing them says little about situations they do not cover.
This module re-checks every verified repair, after the fact and without any
LLM call, against

  * the *current* hazard/intent runs of the case (relevant for older repair
    runs that were verified against an earlier, smaller spec), and
  * the held-out condition variants of data/repair/intent_variants.yaml,
    which were never shown to the LLM or the verifier.

A hazard variant passes when the conflict no longer occurs; an intent variant
passes when the rule still does what it is for. Variants marked
`new_requirement` fail on the original rules too and are reported apart;
variants marked `trade_off` can pull against another variant of the same
case, so their failures go to the expert sheet rather than counting as plain
errors.
"""

from __future__ import annotations

import csv
import json
from collections import defaultdict
from pathlib import Path

import yaml

from .repair import RepairProposal, _scoped, apply_edit, load_specs, verify
from .schema import Scenario
from .simulate import check

DEFAULT_VARIANTS = Path(__file__).resolve().parent.parent / "data" / "repair" / "intent_variants.yaml"


def load_variants(path: Path = DEFAULT_VARIANTS) -> dict[str, list[dict]]:
    with open(path) as f:
        return {x["case"]: x["variants"] for x in yaml.safe_load(f)}


def load_witnesses(path: Path = DEFAULT_VARIANTS) -> dict[str, list[dict]]:
    with open(path) as f:
        return {x["case"]: x["witness"] for x in yaml.safe_load(f) if x.get("witness")}


def apply_edits(scenario: Scenario, edits: list[dict]) -> Scenario:
    for e in edits:
        scenario = apply_edit(scenario, RepairProposal.model_validate({"graph_path": [], "rationale": "", **e}))
    return scenario


def _with_base(spec: dict, run: dict) -> dict:
    base = spec.get("base_init") or {}
    return {**run, "init": {**base, **(run.get("init") or {})}}


def _passes(scoped: Scenario, run: dict, kind: str, dyn: dict) -> bool:
    holds = check(scoped, run, dyn)[0]
    return not holds if kind == "hazard" else holds


def sanity_check_variants(scenarios: list[Scenario], specs: list[dict], variants: dict[str, list[dict]],
                          witnesses: dict[str, list[dict]] | None = None) -> list[str]:
    """Hazard variants must occur on the original rules; intent variants must pass there unless `new_requirement`.
    A case's witness edits must pass its spec runs, the whole-home re-check and every non-trade-off variant."""
    by_case = {c.id: (s, c) for s in scenarios for c in s.cases}
    spec_by = {sp["case"]: sp for sp in specs}
    problems = []
    for cid, vs in variants.items():
        if cid not in spec_by:
            problems.append(f"{cid}: variants for a case that is not in the repair benchmark")
            continue
        s, c = by_case[cid]
        sp = spec_by[cid]
        scoped = _scoped(s, c.rules)
        sources = {ef.source for ef in s.effects}
        for v in vs:
            run = _with_base(sp, v)
            missing = sorted(sources - set(run["init"]))
            if missing:
                problems.append(f"{cid}: variant '{v['name']}' does not set effect sources {missing} in init")
                continue
            holds = check(scoped, run, sp.get("dynamics") or {})[0]
            if v["kind"] == "hazard" and not holds:
                problems.append(f"{cid}: hazard variant '{v['name']}' does not occur on the original rules")
            if v["kind"] == "intent" and not holds and not v.get("new_requirement"):
                problems.append(f"{cid}: intent variant '{v['name']}' fails on the original rules (mark it new_requirement?)")
            if v["kind"] == "intent" and holds and v.get("new_requirement"):
                problems.append(f"{cid}: variant '{v['name']}' is marked new_requirement but passes on the original rules")
    for cid, edits in (witnesses or {}).items():
        s, c = by_case[cid]
        sp = spec_by[cid]
        try:
            rep = apply_edits(s, edits)
        except ValueError as e:
            problems.append(f"{cid}: witness does not apply ({e})")
            continue
        v = verify(s, rep, sp, c.rules)
        if not (v["resolved"] and v["intent"] and v["no_new"]):
            problems.append(f"{cid}: witness fails the spec runs: {v['messages'][:1]}")
        scoped = _scoped(rep, c.rules)
        for x in variants.get(cid, []):
            if not x.get("trade_off") and not _passes(scoped, _with_base(sp, x), x["kind"], sp.get("dynamics") or {}):
                problems.append(f"{cid}: witness fails variant '{x['name']}'")
    return problems


def edit_text(p: dict) -> str:
    op, rule = p.get("operation", "?"), p.get("target_rule", "?")
    c, t, a = p.get("condition"), p.get("trigger"), p.get("action")
    if c:
        what = f"{c['start']}–{c['end']}" if c.get("type") == "time_range" else f"{c.get('ref')} {c.get('op') or '=='} {c.get('value')}"
    elif t:
        what = f"time == {t.get('at')}" if t.get("type") == "time" else f"{t.get('ref')} {t.get('op') or '=='} {t.get('value')}"
    elif a:
        what = f"{a.get('ref')} := {a.get('value')}"
    else:
        what = p.get("old_ref", "")
    return f"{op} {rule}: {what}"


def _key(p: dict) -> str:
    """Normalised edit, so that e.g. env/state typing or value case does not split identical repairs."""
    def norm(d):
        if not d:
            return None
        return {k: str(v).lower() for k, v in d.items() if k != "type" or v == "time_range"}
    return json.dumps([p.get("target_rule"), p.get("operation"), norm(p.get("condition")), norm(p.get("trigger")),
                       norm(p.get("action")), p.get("old_ref")], sort_keys=True)


def stress_repairs(rows: list[dict], scenarios: list[Scenario], specs: list[dict] | None = None,
                   variants: dict[str, list[dict]] | None = None) -> list[dict]:
    """One record per verified repair (success=True) with the outcome of every current spec run and variant."""
    specs = specs if specs is not None else load_specs()
    variants = variants if variants is not None else load_variants()
    by_case = {c.id: (s, c) for s in scenarios for c in s.cases}
    spec_by = {sp["case"]: sp for sp in specs}
    out = []
    for r in rows:
        if not r["success"] or r["case_id"] not in spec_by:
            continue
        s, c = by_case[r["case_id"]]
        sp = spec_by[r["case_id"]]
        dyn = sp.get("dynamics") or {}
        prop = r["attempts"][-1]["proposal"]
        repaired = _scoped(apply_edit(s, RepairProposal.model_validate(prop)), c.rules)
        spec_runs = []
        for kind in ("hazard", "intent"):
            for run in sp[kind]:
                spec_runs.append(dict(kind=kind, name=run["name"], new_requirement=bool(run.get("new_requirement")),
                                      passed=_passes(repaired, _with_base(sp, run), kind, dyn)))
        var_runs = [dict(kind=v["kind"], name=v["name"], new_requirement=bool(v.get("new_requirement")),
                         trade_off=bool(v.get("trade_off")), note=v.get("note", ""),
                         passed=_passes(repaired, _with_base(sp, v), v["kind"], dyn))
                    for v in variants.get(r["case_id"], [])]
        out.append(dict(case_id=r["case_id"], type=r["type"], condition=r["condition"], run=r["run"],
                        edit=edit_text(prop), edit_key=_key(prop), spec_runs=spec_runs, variants=var_runs,
                        spec_ok=all(x["passed"] for x in spec_runs),
                        variants_ok=all(x["passed"] for x in var_runs if not x["new_requirement"])))
    return out


def _pct(n: int, d: int) -> str:
    return f"{100 * n / d:.0f}% ({n}/{d})" if d else "–"


def write_stress_report(recs: list[dict], out: Path, title: str, source: str,
                        witnesses: dict[str, list[dict]] | None = None) -> None:
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "stress_results.jsonl", "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    conds = [c for c in ("text", "text_deps", "graph") if any(r["condition"] == c for r in recs)]
    lines = [
        f"# {title}",
        "",
        f"Source: {source}. Every verified repair (success = true) is re-simulated, without any LLM call, against the "
        "current hazard/intent runs of `data/repair/repair_cases.yaml` and the held-out condition variants of "
        "`data/repair/intent_variants.yaml` (never shown to the LLM or the verifier). Variants were written after reading "
        "the repairs, to probe them: this is a stress test, not a blind benchmark.",
        "",
        "| Condition | Verified repairs | Pass current spec runs | Pass all held-out variants | Hazard variants passed | Intent variants passed |",
        "|---|---|---|---|---|---|",
    ]
    for c in conds:
        rr = [r for r in recs if r["condition"] == c]
        hz = [v for r in rr for v in r["variants"] if v["kind"] == "hazard"]
        it = [v for r in rr for v in r["variants"] if v["kind"] == "intent" and not v["new_requirement"]]
        lines.append(f"| {c} | {len(rr)} | {_pct(sum(r['spec_ok'] for r in rr), len(rr))} | "
                     f"{_pct(sum(r['variants_ok'] for r in rr), len(rr))} | {_pct(sum(v['passed'] for v in hz), len(hz))} | "
                     f"{_pct(sum(v['passed'] for v in it), len(it))} |")
    rr = recs
    strict = [r for r in rr if all(v["passed"] for v in r["variants"] if not v["new_requirement"] and not v["trade_off"])]
    lines += ["", f"All conditions: {_pct(sum(r['variants_ok'] for r in rr), len(rr))} of verified repairs pass every "
              f"held-out variant ({_pct(len(strict), len(rr))} when the trade-off variants ⚖ are left out); "
              f"{_pct(sum(r['spec_ok'] and r['variants_ok'] for r in rr), len(rr))} pass both the current "
              "spec runs and every variant."]
    if witnesses:
        lines += ["", "## Two-edit witnesses", "",
                  "The loop allows one edit per proposal. For these cases an edit to each rule passes the spec runs, the "
                  "whole-home re-check and every non-trade-off variant (checked by `repair-stress`):", ""]
        for cid, edits in sorted(witnesses.items()):
            lines.append(f"- **{cid}**: " + " + ".join(f"`{edit_text(e)}`" for e in edits))
    lines += ["", "## Distinct repairs", "",
              "✓ = passes, ✗ = fails (hazard: the conflict still occurs; intent: the rule loses its purpose). "
              "⚖ = trade-off variant (see its note).", ""]
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in recs:
        groups[(r["case_id"], r["edit_key"])].append(r)
    for (cid, _), g in sorted(groups.items()):
        r0 = g[0]
        who = ", ".join(sorted(f"{x['condition']}#{x['run']}" for x in g))
        lines.append(f"### {cid} ({r0['type']}) — `{r0['edit']}`")
        lines.append(f"Proposed by {len(g)} run(s): {who}")
        lines.append("")
        for x in r0["spec_runs"]:
            if not x["passed"]:
                lines.append(f"- ✗ current spec {x['kind']} run: {x['name']}")
        for v in r0["variants"]:
            mark = "✓" if v["passed"] else "✗"
            tag = " ⚖" if v["trade_off"] else ""
            nr = " (new requirement)" if v["new_requirement"] else ""
            lines.append(f"- {mark}{tag} {v['kind']} variant: {v['name']}{nr}" + (f" — {v['note']}" if v["note"] and not v["passed"] else ""))
        if not r0["variants"] and all(x["passed"] for x in r0["spec_runs"]):
            lines.append("- (no held-out variant for this case)")
        lines.append("")
    (out / "stress_results.md").write_text("\n".join(lines) + "\n")


def write_stress_sheet(recs: list[dict], scenarios: list[Scenario], out: Path, source: str) -> list[dict]:
    """Expert sheet: one row per distinct repair that fails a current spec run or a held-out variant.

    X1_acceptable: 1 = the repaired behaviour in the failing situation(s) is acceptable for the home owner
                   (e.g. a reasonable trade-off), 0 = the repair loses a rule's purpose or keeps the hazard.
    X2_better_repair: free text, a repair the expert would prefer (if any)."""
    by_case = {c.id: (s, c) for s in scenarios for c in s.cases}
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for r in recs:
        groups[(r["case_id"], r["edit_key"])].append(r)
    rows = []
    for (cid, _), g in sorted(groups.items()):
        r0 = g[0]
        fails = [f"spec {x['kind']}: {x['name']}" for x in r0["spec_runs"] if not x["passed"]]
        fails += [f"variant {v['kind']}{' (trade-off)' if v['trade_off'] else ''}: {v['name']}"
                  for v in r0["variants"] if not v["passed"] and not v["new_requirement"]]
        if not fails:
            continue
        s, c = by_case[cid]
        rows.append(dict(
            source=source, case_id=cid, type=c.type, rules=" | ".join(f"{rid}: {s.rule(rid).text}" for rid in c.rules),
            gt_situation=c.situation, gt_outcome=c.undesired_outcome, repair=r0["edit"],
            proposed_by=", ".join(sorted(f"{x['condition']}#{x['run']}" for x in g)),
            failing=" | ".join(fails), X1_acceptable="", X2_better_repair="", notes="",
        ))
    for i, row in enumerate(rows):
        row["item"] = i
    out = Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if rows:
        with open(out, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    return rows
