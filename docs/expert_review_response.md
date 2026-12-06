# Response to the expert review of 2026-12-02

The reviewer saw only the rubric sheets and the second-annotator packet, not the code. This file records, point by point, what already existed, what was changed and what is still open. Do not send it to the second annotator or to the rubric raters: it names labels and model errors.

## Concern 1: execution semantics
- **Existed:** `shgrag/simulate.py` already implemented triggers that fire on change, conditions checked when a rule fires, persistent states and dependencies that hold while their source is active. The semantics were written down only in that file's opening comment.
- **Changed:** they are now in `docs/conflict_definitions.md` ("Execution semantics"), in the packet's guidelines ("How the rules run"), in the rubric guidelines, and in the final report (Execution Semantics section).
- **Labels:** `s17_c1` was checked in the simulator: R1 unlocks once and R2 relocks once, with no oscillation. Its wording is now "locked out". `s08_c1` also drops the oscillation claim, because no rule reopens the blinds.
- **Simulator label checks** (`python -m shgrag label-check`, `data/label_checks.yaml`, report `results/label_checks/label_checks.md`; 11 of 11 runs as expected):
  - `t01_c2`: the washer alone stays below 6000 W; the conflict needs more than 3.5 kW of other load. Test errata, wording only.
  - `t05_c1`: night overwrites away only if motion stops after the phones leave. Test errata, wording only.
  - `s15_c5`: while the AC is already cooling, R6 does not fire. The wording now names both bad outcomes. Label unchanged.
  - `s07_c2`: R4 does not fire when the soil is already above 60 %. Moved to a new dev errata file (`data/scenarios/errata.yaml`), clean → conflict. Dev results with the errata are in `results/main_errata`. text_deps F1 goes from 97.7 to 98.9 and text from 85.8 to 87.2, while graph drops from 98.1 to 97.7 (graph mostly called the case clean).

## Concern 2: information vs. representation
- **Existed:** text_deps is the information-matched control, and the report treats text_deps vs. graph as the main comparison. Exact McNemar tests and 8-home cluster-bootstrap CIs are in `results/test/results.md`. The symbolic baseline (`results/symbolic`, plus the symbolic row in `results/test`) scores test F1 85.7, against 91.3 for text_deps and graph and 82.7 for text.
- **Changed:** rubric criterion E4 now penalises only *unflagged* assumptions. A new criterion, E4b, records answers that rest on a flagged assumption, so a correct conditional answer from `text` (such as `s10_c1`) can be reported separately.
- **Not done:** a separate information-adjusted score for `text`. E4b records hedged answers, and text_deps remains the information-matched control.

## Concern 3: ground-truth labels
- **Existed:** the `t07_c4` and `t03_c2` corrections are in `data/test_scenarios/errata.yaml`. Results are reported with and without the errata.
- **t02_c3:** considered and kept clean, with the reason recorded as a comment in the errata. It is in the blind packet, so the second annotator decides.
- **Packet:** the line "Many items are deliberately close calls." is removed.
- **Adjudication:** the process in `results/second_review/README.md` resolves every disagreement between the two annotators, not only items the system got wrong, and the discussion uses no system outputs.
- **Open:** the consistency of the harmless/unintended line (`s13_c2` vs. `s08_c1`/`s18_c1`) is left to the second annotator's labels.

## Concern 4: repair checking
- **Existed:** `results/repair_stress` re-simulates every verified repair against held-out timing variants and finds the snapshot-guard failures (`s01_c1`, `s05_c1`, `s14_c1`). The two-edit witnesses (`add_action R2: plug := on`) are the invariant-rule repair the reviewer proposes.
- **Changed:** the `s05_c1` intent variant "R1 still saves standby power on an away night" is now a trade-off. Saving there *is* the `s05_c2` conflict, so the `home_mode == home` repair is no longer counted as an intent loss. The stress test was re-run (headline numbers unchanged: that repair still fails the later-night-mode hazard variant).
- **Safety:** rubric R4 now states that life-safety rules (smoke, CO, leak/sump, CPAP) always win.
- **Timing/order sweep** (`shgrag/sweep.py`): it moves every external event across the run window, switches context variables late and tries every firing order. A variant counts only if the hazard comes from the rules. Seeded only with the spec's hazard runs, the sweep marks 67 % (83/123) of the old verified repairs as robust and catches the timing failures of s01, s03, s05, s12 and s14 with no hand-written variant. It misses s16_c2, where the hazard needs a numeric starting state, and the s13 feeder repair, which exploits the model's instantaneous dependency.
- **Other conflicts of the home:** `repair-stress` re-checks every repair against the home's other conflicts (`data/repair/side_cases.yaml`). The three text_deps `home_mode == home` repairs of s05_c1 show up as "fixed s05_c2".
- **`add_rule` operator and plan mode** (`repair --plan`): the execution semantics are in the prompt, a proposal may have one or two edits, `add_rule` is allowed, and the verifier requires the sweep. Results in `results/repair_plan` and `results/repair_plan_stress`:
  - Verified success is 86 % (old run: 91 %).
  - 99 % of verified repairs pass every non-trade-off held-out variant (old: 60 %), and 76 % pass every variant (old: 33 %).
  - 48 of 116 repairs use two edits; 6 use `add_rule`.
  - s15_c2 and s19_c1 are not repaired in any run.
  - Hand-made `add_rule` witnesses (`alt_witnesses`) pass the sweep for s01_c1, s05_c1 and s14_c1.
- **Expert sheet:** the plan-mode repairs that fail a variant are in `rubric_dev_repair_variants_plan.csv` (12 rows).

## Concern 5: rubric
- **Changed:** binary scale with a written NA rule, plus an anchor table for every criterion (`docs/annotation_guidelines.md`). R1 now has separate definitions for structured and free-text repairs, and hardware repairs are marked `hardware` in the notes. The sheets sent to raters are blinded with `python -m shgrag rubric-blind`, which removes condition, split, stratum and prediction; scoring recovers them with `rubric-score blind.csv --key original.csv`.
- **Known hallucination:** the `t08_c5` graph explanation says "no rule retracts the awning in high wind", but R2 of that home does exactly that. This is an E4 = 0 example. It is not pre-filled in the sheet, so the raters score it blind.

## Smaller points
- **Self-evaluation:** the automatic repair verdict (`auto_verdict`) comes from the deterministic simulator, not from the LLM. The LLM-judge rubric files (`*_llmjudge_pilot.csv`) are a pilot; the report must name the judge model and must not use them as expert scores.
- **The second annotator must be a person:** `answers.csv` is filled by a human who has not seen the system, the repository or the report.

## Returned sheets (2026-12-02)
- The second label set and the five rubric sheets came back from Bünyamin Tokdemir (computer engineering, İTÜ), prepared **with Claude as an assistant**. They are stored in `results/second_review_classmate/` and `results/annotation/classmate/`, each with a `PROVENANCE.md`. The author states (2026-12-02) that the annotator did not see the author's labels when labelling; the rows as first returned carried the note `[Claude, LLM-filled; author labels were visible]`, which is recorded in `PROVENANCE.md`. The rubric sheets show the ground truth by design.
- A bug kept the errata out of the comparison: `key.json` predates them. It is fixed, and `compare` now reads the current errata files. With the errata: 94.7 % label agreement, κ = 0.87, 4 disagreements, all on scan rule sets. The author accepted the proposed decisions in `results/second_review_classmate/errata/decision_proposals.md`: Q036 keeps the author's label; Q020, Q017 and Q050 take the second label. In the test scan ground truth, `t07` R1+R3 is added (`added_by: second_review`) and the adjudicated `t05` R1+R5 and `t06` R3+R4 are removed; with errata the conflict count goes from 21 to 20.
- The rubric fill catches the `t08_c5` hallucination (E4 = 0) and the flagged assumption in `s10_c1` (E4b = 1). Agreement with the Sonnet pilot is low (κ 0–0.47 per criterion).
- **Limitation (stated in the final report):** the review is one AI-assisted person on 75 selected items, a consistency check rather than an independent multi-annotator study.
