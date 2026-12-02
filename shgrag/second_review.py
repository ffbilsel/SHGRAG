"""Blind second-annotator review of disputed labels and hard clean cases.

A second annotator labels a selection of rule sets *without* seeing any model
output, the author's label, justification, situation or clean note. The
packet shows only what the home owner would know: the home's devices,
variables, dependencies and all of its rules.

Items in the packet (deduplicated by home + rule set, shuffled, opaque ids):
  hard      every clean near-miss case (`hard: true`), dev and test
  errata    every test case whose label was corrected after the freeze
  contested every case where the majority vote of at least one LLM condition
            disagrees with the author's label (selected with the model
            outputs, but none of them is shown)
  scan      every rule set the whole-home scan flagged that the author alone
            adjudicated (accepted as a new home conflict or rejected)
  control   a few easy conflict and clean cases, so that the mix of the
            packet does not give the answer away

Files:
  packet.md         what the annotator reads
  answers.csv       what the annotator fills (label, type, situation, outcome, confidence, notes)
  key.json          author labels and selection reasons; NOT for the annotator

`compare` scores a filled answers.csv against the key and writes
`disagreements.csv`: one row per disagreement, with columns the two annotators
fill when they discuss it (final_label, final_type, decision, reason).
`summarize` turns the resolved disagreements into the short report section
asked for by the review (where we differed and how the final label was chosen).
"""

from __future__ import annotations

import csv
import json
import random
from collections import Counter, defaultdict
from pathlib import Path

from .evaluation import majority_vote
from .prompts import _fmt_rule, home_facts_text
from .schema import Scenario

ANSWER_FIELDS = ("label", "type", "situation", "undesired_outcome", "confidence", "notes")
LLM_CONDS = ("text", "text_deps", "graph", "graph_noaffects")

# How rules execute: the same semantics as shgrag/simulate.py and
# docs/conflict_definitions.md, so that annotators, the ground truth and the
# simulator agree on what "R6 closes the window again" means.
SEMANTICS_MD = [
    "**How the rules run** (assume this when you judge an item):",
    "- A rule with a time trigger fires once at that clock time. A rule with an event or state trigger fires once "
    "when its trigger *becomes* true (e.g. motion goes from no to yes), not repeatedly while it stays true.",
    "- A rule's conditions are checked against the current state at the moment it fires.",
    "- Device states and variables keep their value until a rule, an event or a dependency changes them.",
    "- A listed dependency holds for as long as its source is in the stated state (e.g. while the plug is off, the "
    "camera has no power). Its effect is applied before any rule reacts to it, so rules see the result in the same step.",
    "- Gradual effects (heating, humidity, light level) change the variable over minutes, not instantly.",
    "- Rules that fire at the same moment have no guaranteed order. If the outcome depends on the order, count "
    "the bad order as possible.",
]


def _contested(records: list[dict]) -> dict[str, list[str]]:
    """case_id -> LLM conditions whose majority vote disagrees with the author's label."""
    gt = {r["case_id"]: r["gt_label"] == "conflict" for r in records}
    out: dict[str, list[str]] = defaultdict(list)
    for cond in LLM_CONDS:
        recs = [r for r in records if r["condition"] == cond]
        for cid, pred in majority_vote(recs).items():
            if pred != gt[cid]:
                out[cid].append(cond)
    return out


def _load_records(path: Path) -> list[dict]:
    p = Path(path) / "predictions.jsonl"
    return [json.loads(x) for x in open(p)] if p.exists() else []


def select_items(dev: list[Scenario], test: list[Scenario], dev_records: list[dict], test_records: list[dict],
                 errata: dict[str, dict], scan_adjudications: list[dict], n_controls: int = 10, seed: int = 0) -> list[dict]:
    rng = random.Random(seed)
    items: dict[tuple, dict] = {}

    def add(s: Scenario, rules: list[str], reason: str, author: dict) -> None:
        key = (s.id, frozenset(rules))
        it = items.setdefault(key, dict(scenario_id=s.id, split=s.split, rules=sorted(rules), reasons=[], author=author))
        if author.get("errata") and not it["author"].get("errata"):
            it["author"] = {**it["author"], "errata": author["errata"]}
        if reason not in it["reasons"]:
            it["reasons"].append(reason)

    def case_author(c) -> dict:
        return dict(source=f"case {c.id}", label=c.label, type=c.type, hard=c.hard, situation=c.situation,
                    undesired_outcome=c.undesired_outcome, justification=c.justification)

    for split_scen, recs in ((dev, dev_records), (test, test_records)):
        contested = _contested(recs)
        for s in split_scen:
            for c in s.cases:
                if c.hard:
                    add(s, c.rules, "hard", case_author(c))
                if c.id in errata:
                    add(s, c.rules, "errata", {**case_author(c), "errata": errata[c.id]})
                if c.id in contested:
                    add(s, c.rules, "contested:" + "+".join(contested[c.id]), case_author(c))

    by_id = {s.id: s for s in dev + test}
    for a in scan_adjudications:
        s = by_id[a["scenario_id"]]
        rs = frozenset(a["rules"])
        hc = next((h for h in s.home_conflicts if frozenset(h.rules) == rs), None)
        case = next((c for c in s.cases if frozenset(c.rules) == rs), None)
        if case is not None:
            author = case_author(case)
        elif hc is not None:
            author = dict(source=f"home conflict ({hc.added_by})", label="conflict", type=hc.type,
                          situation=hc.situation, undesired_outcome=hc.undesired_outcome, justification=hc.justification)
        else:
            note = s.home_clean_notes.get("+".join(sorted(a["rules"]))) or a.get("already_reviewed_clean") or ""
            author = dict(source="scan adjudication (rejected)", label="clean", type=None, justification=note)
        add(s, list(a["rules"]), "scan", author)

    chosen = {k for k in items}
    pool = [(s, c) for s in dev + test for c in s.cases if not c.hard and (s.id, frozenset(c.rules)) not in chosen]
    pool.sort(key=lambda sc: sc[1].id)
    conflicts = [x for x in pool if x[1].label == "conflict"]
    cleans = [x for x in pool if x[1].label == "clean"]
    for s, c in rng.sample(conflicts, min(n_controls // 2, len(conflicts))) + rng.sample(cleans, min(n_controls - n_controls // 2, len(cleans))):
        add(s, c.rules, "control", case_author(c))

    out = list(items.values())
    rng.shuffle(out)
    for i, it in enumerate(out, 1):
        it["item"] = f"Q{i:03d}"
    return out


def write_packet(items: list[dict], scenarios: list[Scenario], out_dir: Path) -> None:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    by_id = {s.id: s for s in scenarios}
    homes = sorted({it["scenario_id"] for it in items})
    home_label = {sid: f"H{i:02d}" for i, sid in enumerate(homes, 1)}
    lines = [
        "# Second-annotator review packet",
        "",
        "Thank you for reviewing. For each item, decide whether the listed rules **can conflict in this home**, "
        "using only the home description and its rules. Please do not look at any other project material "
        "(results, report, repository) before you have filled in every item.",
        "",
        "**Labelling guidelines** (the same ones the author used; examples are left out because some of them are items "
        "of this packet):",
        "- A rule set is a **conflict** if the rules can produce an unsafe, contradictory or clearly unintended outcome "
        "when they are active together in this home, in a situation that can really occur (times, modes, thresholds).",
        "- **logical**: the rules issue incompatible actions on the same device state, and a realistic situation exists "
        "in which both fire. Opposite actions at non-overlapping times, or under mutually exclusive conditions or "
        "thresholds, are clean.",
        "- **semantic**: an action of one rule changes an environment or context variable, which makes another rule fire "
        "unexpectedly or keeps it from firing. An effect on a different room or variable is clean; so is a designed "
        "feedback loop (a rule that reacts to exactly the effect it is meant to handle).",
        "- **physical** (dependency): an action of one rule affects another device through a dependency that is not "
        "stated in the rule (power, network, water, wiring). Switching off something that powers an unrelated device is clean.",
        "- When several types apply, give the most safety-relevant mechanism.",
        "",
        *SEMANTICS_MD,
        "",
        "For each item fill one row of `answers.csv`: `label` (conflict / clean), `type` (logical / semantic / physical, "
        "empty if clean), `situation` and `undesired_outcome` (one sentence each, for conflicts), `confidence` "
        "(1 = unsure, 2 = fairly sure, 3 = sure) and optional `notes`.",
        "",
        "## Homes",
        "",
    ]
    for sid in homes:
        s = by_id[sid]
        lines += [f"### {home_label[sid]}: {s.name}", "", s.description or "", "",
                  home_facts_text(s).replace("# ", "#### "), "", "#### All rules of this home", "", "```"]
        lines += [_fmt_rule(r) for r in s.rules]
        lines += ["```", ""]
    lines += ["## Items", ""]
    for it in sorted(items, key=lambda x: x["item"]):
        s = by_id[it["scenario_id"]]
        lines.append(f"- **{it['item']}** — home {home_label[it['scenario_id']]}: rules {', '.join(it['rules'])}")
    (out_dir / "packet.md").write_text("\n".join(lines) + "\n")
    with open(out_dir / "answers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item", "home", "rules", *ANSWER_FIELDS])
        w.writeheader()
        for it in sorted(items, key=lambda x: x["item"]):
            w.writerow(dict(item=it["item"], home=home_label[it["scenario_id"]], rules=" ".join(it["rules"]),
                            **{k: "" for k in ANSWER_FIELDS}))
    key = [dict(it, home=home_label[it["scenario_id"]]) for it in items]
    (out_dir / "key.json").write_text(json.dumps(sorted(key, key=lambda x: x["item"]), indent=1, default=str))


def _author_label(it: dict, use_errata: bool, errata: dict[str, dict] | None = None) -> tuple[str, str | None]:
    """Author label of an item; with use_errata, a post-freeze correction wins.

    The correction comes from the key (written when the packet was built) or, for
    errata added after that, from `errata` (case id -> errata entry)."""
    a = it["author"]
    if use_errata:
        e = a.get("errata")
        src = a.get("source", "")
        if e is None and errata and src.startswith("case "):
            e = errata.get(src[len("case "):])
        if e:
            return e["label"], e.get("type")
    return a["label"], a.get("type")


def load_errata(*paths: Path) -> dict[str, dict]:
    """case id -> errata entry, from one or more errata.yaml files (missing files are skipped)."""
    import yaml

    out: dict[str, dict] = {}
    for p in paths:
        p = Path(p)
        if p.exists():
            for e in yaml.safe_load(p.read_text()) or []:
                out[e["case"]] = e
    return out


def _kappa(pairs: list[tuple[str, str]]) -> float | None:
    if not pairs:
        return None
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / n ** 2
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def compare(key_path: Path, answers_path: Path, out_dir: Path, use_errata: bool = True,
            errata: dict[str, dict] | None = None) -> dict:
    key = {k["item"]: k for k in json.loads(Path(key_path).read_text())}
    with open(answers_path, newline="") as f:
        ans = {r["item"]: r for r in csv.DictReader(f)}
    done = [i for i in key if ans.get(i, {}).get("label", "").strip().lower() in ("conflict", "clean")]
    lab_pairs, type_pairs, rows = [], [], []
    by_reason: dict[str, list[bool]] = defaultdict(list)
    for i in sorted(done):
        k, a = key[i], ans[i]
        al, at = _author_label(k, use_errata, errata)
        bl, bt = a["label"].strip().lower(), (a.get("type") or "").strip().lower() or None
        lab_pairs.append((al, bl))
        agree = al == bl and (al == "clean" or at == bt)
        if al == bl == "conflict":
            type_pairs.append((at, bt or ""))
        for r in k["reasons"]:
            by_reason[r.split(":")[0]].append(agree)
        if not agree:
            rows.append(dict(
                item=i, home=k["home"], scenario_id=k["scenario_id"], rules=" ".join(k["rules"]), reasons=" ".join(k["reasons"]),
                author_label=al, author_type=at or "", author_source=k["author"]["source"],
                author_justification=k["author"].get("justification", ""), author_situation=k["author"].get("situation") or "",
                second_label=bl, second_type=bt or "", second_situation=a.get("situation", ""),
                second_outcome=a.get("undesired_outcome", ""), second_confidence=a.get("confidence", ""), second_notes=a.get("notes", ""),
                final_label="", final_type="", decision="", reason="",
            ))
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    if rows:
        with open(out_dir / "disagreements.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    res = dict(
        items=len(key), answered=len(done), labels_from="errata" if use_errata else "frozen",
        label_agreement=sum(a == b for a, b in lab_pairs) / len(lab_pairs) if lab_pairs else None,
        label_kappa=_kappa(lab_pairs),
        type_agreement=sum(a == b for a, b in type_pairs) / len(type_pairs) if type_pairs else None,
        n_disagreements=len(rows),
        agreement_by_reason={r: dict(n=len(v), agree=sum(v)) for r, v in sorted(by_reason.items())},
    )
    (out_dir / "agreement.json").write_text(json.dumps(res, indent=1))
    return res


def summarize(out_dir: Path) -> str:
    """Markdown summary of the resolved disagreements (decision in {author, second, new, open})."""
    out_dir = Path(out_dir)
    agr = json.loads((out_dir / "agreement.json").read_text())
    p = out_dir / "disagreements.csv"
    rows = list(csv.DictReader(open(p, newline=""))) if p.exists() else []
    dec = Counter((r.get("decision") or "open").strip() or "open" for r in rows)
    changed = [r for r in rows if r.get("final_label") and (r["final_label"] != r["author_label"] or (r.get("final_type") or "") != r["author_type"])]

    def pct(x):
        return "–" if x is None else f"{100 * x:.1f}%"

    lines = [
        "# Second-annotator review",
        "",
        f"{agr['answered']} of {agr['items']} items labelled (see PROVENANCE.md for how). "
        f"Compared with the author's labels ({agr['labels_from']}): label agreement {pct(agr['label_agreement'])}, "
        f"Cohen's κ = {agr['label_kappa']:.2f}" if agr["label_kappa"] is not None else "no answers yet",
        "",
        f"Type agreement where both say conflict: {pct(agr['type_agreement'])}. Disagreements: {agr['n_disagreements']}.",
        "",
        "| Selection reason | Items | Agree |",
        "|---|---|---|",
    ]
    for r, v in agr["agreement_by_reason"].items():
        lines.append(f"| {r} | {v['n']} | {v['agree']} |")
    lines += ["", "## How the disagreements were resolved", "",
              f"Decisions: author label kept {dec.get('author', 0)}, second annotator's label taken {dec.get('second', 0)}, "
              f"new label agreed in discussion {dec.get('new', 0)}, still open {dec.get('open', 0)}. "
              f"Labels changed: {len(changed)}.", ""]
    for r in rows:
        fl = r.get("final_label") or "?"
        lines.append(f"- **{r['item']}** ({r['scenario_id']} {r['rules']}; {r['reasons']}): author {r['author_label']}"
                     f"{'/' + r['author_type'] if r['author_type'] else ''}, second {r['second_label']}"
                     f"{'/' + r['second_type'] if r['second_type'] else ''} → final {fl}"
                     f"{'/' + r['final_type'] if r.get('final_type') else ''}. {r.get('reason', '')}")
    text = "\n".join(lines) + "\n"
    (out_dir / "summary.md").write_text(text)
    return text
