"""Edge-perturbation case studies: one missing or one wrong AFFECTS edge.

For each perturbation in data/ablation/edge_perturbations.yaml the home is
copied, neutral descriptions are applied, one effect is removed or added, and
the case is judged again by the chosen reasoners. The report compares the
verdicts on the intact and on the perturbed home: a conflict that is no longer
found after removing a true edge is a miss caused by the graph; a clean case
that is flagged after adding a false edge is a false alarm caused by the graph.
"""

from __future__ import annotations

import json
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import yaml

from .loader import neutralize
from .reasoners import make_reasoner
from .schema import Effect, Scenario

DEFAULT_PERTURBATIONS = Path(__file__).resolve().parent.parent / "data" / "ablation" / "edge_perturbations.yaml"


def load_perturbations(path: Path = DEFAULT_PERTURBATIONS) -> list[dict]:
    with open(path) as f:
        return yaml.safe_load(f)


def perturb(scenario: Scenario, p: dict) -> Scenario:
    """Neutralised copy of the home with one effect removed or added; its id gets a suffix so graph caches differ."""
    s = neutralize(scenario)
    e = p["effect"]
    if p["op"] == "remove":
        keep = [ef for ef in s.effects if not (ef.source == e["source"] and ef.target == e["target"])]
        if len(keep) != len(s.effects) - 1:
            raise ValueError(f"{p['id']}: expected exactly one effect {e['source']} -> {e['target']} in {s.id}")
        effects = keep
    elif p["op"] == "add":
        effects = s.effects + [Effect.model_validate(e)]
    else:
        raise ValueError(f"{p['id']}: unknown op {p['op']}")
    raw = s.model_dump(mode="python")
    raw["effects"] = [ef.model_dump(mode="python") if isinstance(ef, Effect) else ef for ef in effects]
    raw["id"] = f"{s.id}~{p['id']}"
    return Scenario.model_validate(raw)


def run_perturbations(scenarios: list[Scenario], perturbations: list[dict], conditions: list[str], runs: int,
                      out_dir: Path, llm=None, workers: int = 8) -> list[dict]:
    by_case = {c.id: (s, c) for s in scenarios for c in s.cases}
    reasoners = {c: make_reasoner(c, llm) for c in conditions}
    jobs = []
    for p in perturbations:
        s, c = by_case[p["case"]]
        for variant, home in (("intact", neutralize(s)), ("perturbed", perturb(s, p))):
            for cond in conditions:
                for run in range(1 if cond.startswith("symbolic") else runs):
                    jobs.append((p, c, variant, home, cond, run))
    rows = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futs = {pool.submit(reasoners[cond].predict, home, c.rules, run): (p, c, variant, cond, run)
                for p, c, variant, home, cond, run in jobs}
        for i, f in enumerate(as_completed(futs), 1):
            p, c, variant, cond, run = futs[f]
            pr = f.result()
            rows.append(dict(id=p["id"], case_id=c.id, op=p["op"], gt_label=c.label, gt_type=c.type, variant=variant,
                             condition=cond, run=run, pred_conflict=pr.conflict, pred_type=pr.conflict_type,
                             explanation=pr.explanation, error=pr.error))
            if i % 20 == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} predictions", flush=True)
    rows.sort(key=lambda r: (r["id"], r["variant"], r["condition"], r["run"]))
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "predictions.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    write_perturbation_report(rows, perturbations, out_dir)
    return rows


def _votes(rr: list[dict]) -> str:
    n = sum(bool(r["pred_conflict"]) for r in rr)
    types = Counter(r["pred_type"] for r in rr if r["pred_conflict"])
    t = f" ({', '.join(f'{k}' for k, _ in types.most_common())})" if types else ""
    return f"{n}/{len(rr)} conflict{t}"


def write_perturbation_report(rows: list[dict], perturbations: list[dict], out_dir: Path) -> None:
    conds = list(dict.fromkeys(r["condition"] for r in rows))
    g: dict[tuple, list[dict]] = defaultdict(list)
    for r in rows:
        g[(r["id"], r["variant"], r["condition"])].append(r)
    lines = [
        "# Edge-perturbation case studies",
        "",
        "One true AFFECTS edge removed from a conflict case (M = missing edge) or one false edge added to a hard clean "
        "case (W = wrong edge). Neutral device descriptions are used in both columns, so the dependency cannot be read "
        "from a description. Cells: runs that answer *conflict* (LLM: 3 runs; symbolic: deterministic). "
        "**Graph-caused error** = the intact home is judged correctly by the majority and the perturbed home is not.",
        "",
        "| Id | Case (truth) | Perturbation | " + " | ".join(f"{c} intact → perturbed" for c in conds) + " |",
        "|---|---|---|" + "---|" * len(conds),
    ]
    caused = Counter()
    for p in perturbations:
        any_r = next((r for r in rows if r["id"] == p["id"]), None)
        if any_r is None:
            continue
        truth = any_r["gt_label"] + (f"/{any_r['gt_type']}" if any_r["gt_type"] else "")
        e = p["effect"]
        what = f"{'−' if p['op'] == 'remove' else '+'} {e['source']} → {e['target']}"
        cells = []
        for c in conds:
            a, b = g[(p["id"], "intact", c)], g[(p["id"], "perturbed", c)]
            gt = any_r["gt_label"] == "conflict"
            ok_a = (sum(bool(r["pred_conflict"]) for r in a) * 2 >= len(a)) == gt
            ok_b = (sum(bool(r["pred_conflict"]) for r in b) * 2 >= len(b)) == gt
            flag = " **✗**" if ok_a and not ok_b else ""
            if ok_a and not ok_b:
                caused[c] += 1
            cells.append(f"{_votes(a)} → {_votes(b)}{flag}")
        lines.append(f"| {p['id']} | {p['case']} ({truth}) | `{what}` | " + " | ".join(cells) + " |")
    lines += ["", "Graph-caused errors (of " + str(len(perturbations)) + "): " +
              ", ".join(f"{c} {caused[c]}" for c in conds), "", "## What the model said on the perturbed home (run 0)", ""]
    for p in perturbations:
        lines.append(f"### {p['id']} — {p['case']}: {p['note']}")
        for c in conds:
            rr = g[(p["id"], "perturbed", c)]
            if rr and not c.startswith("symbolic"):
                r = rr[0]
                lines.append(f"- **{c}**: {'conflict' if r['pred_conflict'] else 'clean'}"
                             f"{' / ' + r['pred_type'] if r['pred_type'] else ''} — {r['explanation']}")
        lines.append("")
    (Path(out_dir) / "perturbation_results.md").write_text("\n".join(lines) + "\n")
