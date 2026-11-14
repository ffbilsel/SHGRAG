"""Blind second-annotator packet and agreement scoring."""

import csv
import json

from shgrag.loader import DEFAULT_DATA_DIR, load_scenarios
from shgrag.second_review import compare, select_items, summarize, write_packet


def _items(tmp_path):
    dev = load_scenarios()
    test = load_scenarios(DEFAULT_DATA_DIR.parent / "test_scenarios")
    items = select_items(dev, test, [], [], {}, [], n_controls=4)
    write_packet(items, dev + test, tmp_path)
    return dev + test, items


def test_packet_contains_every_hard_case_and_no_labels(tmp_path):
    scen, items = _items(tmp_path)
    n_hard = sum(c.hard for s in scen for c in s.cases)
    assert sum("hard" in it["reasons"] for it in items) == n_hard
    packet = (tmp_path / "packet.md").read_text()
    for s in scen:
        for c in s.cases:
            assert c.justification not in packet
            assert c.id not in packet


def _answer(tmp_path, flip: int = 0):
    key = json.loads((tmp_path / "key.json").read_text())
    rows = list(csv.DictReader(open(tmp_path / "answers.csv")))
    by = {k["item"]: k for k in key}
    for i, r in enumerate(rows):
        a = by[r["item"]]["author"]
        r["label"], r["type"] = a["label"], a.get("type") or ""
        if i < flip:
            r["label"], r["type"] = ("clean", "") if a["label"] == "conflict" else ("conflict", "logical")
    out = tmp_path / "filled.csv"
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    return out


def test_identical_answers_give_kappa_one(tmp_path):
    _items(tmp_path)
    res = compare(tmp_path / "key.json", _answer(tmp_path), tmp_path)
    assert res["label_kappa"] == 1.0 and res["n_disagreements"] == 0


def test_disagreements_are_listed_for_resolution(tmp_path):
    _items(tmp_path)
    res = compare(tmp_path / "key.json", _answer(tmp_path, flip=3), tmp_path)
    assert res["n_disagreements"] == 3 and res["label_kappa"] < 1
    rows = list(csv.DictReader(open(tmp_path / "disagreements.csv")))
    assert {"final_label", "decision", "reason"} <= set(rows[0])
    assert "still open 3" in summarize(tmp_path)
