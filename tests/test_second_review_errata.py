"""Errata must reach the second-review comparison (key.json may predate them)."""
import csv
import json

from shgrag.second_review import _author_label, compare


def _key(errata=None):
    a = dict(source="case t07_c4", label="clean", type=None)
    if errata:
        a["errata"] = errata
    return dict(item="Q001", home="H01", scenario_id="t07", rules=["R4", "R5"], reasons=["hard"], author=a)


E = dict(case="t07_c4", label="conflict", type="physical")


def test_author_label_uses_external_errata():
    assert _author_label(_key(), True, {"t07_c4": E}) == ("conflict", "physical")
    assert _author_label(_key(), False, {"t07_c4": E}) == ("clean", None)
    assert _author_label(_key(E), True) == ("conflict", "physical")


def test_compare_applies_errata(tmp_path):
    (tmp_path / "key.json").write_text(json.dumps([_key()]))
    with open(tmp_path / "answers.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item", "label", "type"])
        w.writeheader()
        w.writerow(dict(item="Q001", label="conflict", type="physical"))
    frozen = compare(tmp_path / "key.json", tmp_path / "answers.csv", tmp_path / "f", use_errata=False, errata={"t07_c4": E})
    fixed = compare(tmp_path / "key.json", tmp_path / "answers.csv", tmp_path / "e", use_errata=True, errata={"t07_c4": E})
    assert frozen["n_disagreements"] == 1 and fixed["n_disagreements"] == 0
