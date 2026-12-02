"""Build the two packages sent to outside reviewers.

  SHGRAG_second_annotator.zip  packet.md + answers.csv (no key, no labels, no model output)
  SHGRAG_rubric_raters.zip     blinded rubric sheets + guidelines + home descriptions

The rubric sheets show the author's labels, so a person who does both must
return answers.csv before receiving the rubric package.

Usage: python scripts/build_share_packages.py OUT_DIR
"""

from __future__ import annotations

import csv
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shgrag.annotation import blind_sheet  # noqa: E402
from shgrag.loader import TEST_DATA_DIR, load_scenarios  # noqa: E402
from shgrag.prompts import _fmt_rule, home_facts_text  # noqa: E402

SHEETS = ["rubric_dev", "rubric_test", "rubric_dev_repairs", "rubric_dev_repair_variants", "rubric_dev_repair_variants_plan"]

ANNOTATOR_README = """Second-annotator review
=======================

Files
  packet.md    the homes (devices, variables, dependencies, all rules), the labelling guidelines,
               how the rules run, and the 75 items
  answers.csv  one row per item; fill: label, type, situation, undesired_outcome, confidence, notes

Please
  - Read the guidelines and "How the rules run" at the top of packet.md first.
  - Label each item using only packet.md. Do not open the project's repository, report, poster
    or any results until you have filled every row (the repository is public; it contains the
    author's labels).
  - Work on your own; do not ask the author about individual items until you are done.
  - Return the filled answers.csv. Keep the file name and the item column unchanged.

Afterwards the two annotators discuss every item on which they disagree.
"""

RATER_README = """Expert rubric: explanations and repairs
=======================================

If you are also the second annotator, finish and return answers.csv from the other package
FIRST: these sheets show the author's labels.

Files
  annotation_guidelines.md   criteria, scale (1 / 0 / NA) and anchor examples. Read first.
  conflict_definitions.md    conflict types and "Execution semantics" (how the rules run)
  homes.md                   every home referenced by the sheets (case s17_c1 -> home s17)
  rubric_dev.csv             {rubric_dev} detection outputs (dev homes): fill E1-E5, E4b and R1-R4
  rubric_test.csv            {rubric_test} detection outputs (test homes): same columns
  rubric_dev_repairs.csv     {rubric_dev_repairs} structured repairs with the simulator's verdict: fill R1-R4
                             (E columns are NA)
  rubric_dev_repair_variants.csv       {rubric_dev_repair_variants} repairs from the first repair run
  rubric_dev_repair_variants_plan.csv  {rubric_dev_repair_variants_plan} repairs from the second run (one or two edits,
                                       new rules allowed)
                             Both list repairs that passed the simulator but fail a later check
                             (column "failing"; "other_conflicts" says whether the repair also
                             fixes another conflict of the home). Fill:
                               X1_acceptable  1 = the repaired behaviour in the failing
                                              situation is acceptable for the home owner
                                              (a reasonable trade-off), 0 = the repair keeps
                                              the hazard or loses a rule's purpose
                               X2_better_repair  free text: a repair you would prefer, if any

Notes
  - Rows are shuffled and the system condition is removed. Some evidence lines mention graph
    edges ("AFFECTS"); please ignore that and judge the content.
  - Use notes for every 0 and for anything unclear. Mark hardware repairs with "hardware".
  - Keep the item column unchanged and return the CSV files.
"""


def homes_md(case_ids: set[str]) -> str:
    scen = {s.id: s for s in load_scenarios() + load_scenarios(TEST_DATA_DIR)}
    need = {cid.split("_c")[0] for cid in case_ids}
    lines = ["# Homes referenced in the rubric sheets", "",
             "Each sheet row has a `case_id` such as `s17_c1`: the home is the part before `_c` (here `s17`). "
             "Judge E4 (\"no assumption\") against the facts listed here.", ""]
    for sid in sorted(scen):
        pre = sid.split("_")[0]
        if pre not in need:
            continue
        s = scen[sid]
        lines += [f"## {pre}: {s.name}", "", s.description or "", "", home_facts_text(s).replace("# ", "### "), "",
                  "### All rules of this home", "", "```", *[_fmt_rule(x) for x in s.rules], "```", ""]
    return "\n".join(lines) + "\n"


def _zip(src: Path, dst: Path) -> None:
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(src.iterdir()):
            z.write(f, f.name)


def main(out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        a, r = Path(tmp) / "a", Path(tmp) / "r"
        a.mkdir()
        r.mkdir()
        for f in ("packet.md", "answers.csv"):
            shutil.copy(ROOT / "results" / "second_review" / f, a / f)
        (a / "README.txt").write_text(ANNOTATOR_README)
        counts, cases = {}, set()
        for name in SHEETS:
            counts[name] = blind_sheet(ROOT / "results" / "annotation" / f"{name}.csv", r / f"{name}.csv")
            cases |= {row["case_id"] for row in csv.DictReader(open(r / f"{name}.csv", newline=""))}
        shutil.copy(ROOT / "docs" / "annotation_guidelines.md", r)
        shutil.copy(ROOT / "docs" / "conflict_definitions.md", r)
        (r / "homes.md").write_text(homes_md(cases))
        (r / "README.txt").write_text(RATER_README.format(**counts))
        _zip(a, out / "SHGRAG_second_annotator.zip")
        _zip(r, out / "SHGRAG_rubric_raters.zip")
    print(f"-> {out}/SHGRAG_second_annotator.zip, {out}/SHGRAG_rubric_raters.zip ({counts})")


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "share")
