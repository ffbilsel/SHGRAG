# Blind second-annotator review (advisor review, Nov 2026)

Goal: a second person labels the disputed rule sets and the conflict-like clean cases **without seeing any
model output or the author's label**, and the two annotators then resolve every disagreement.

## Steps

1. `python -m shgrag review-packet` (already run) writes
   - `packet.md`: homes (devices, variables, dependencies, all rules) and the 75 items. **Give this to the annotator.**
   - `answers.csv`: one row per item to fill (label, type, situation, undesired_outcome, confidence 1–3, notes).
     **Give this to the annotator.**
   - `key.json`: author labels and why each item was selected. **Do not give this to the annotator.**
2. The annotator fills `answers.csv` without opening the repository, the report or any result.
3. `python -m shgrag review-compare results/second_review path/to/filled_answers.csv`
   → `agreement.json` (agreement, Cohen's κ, per selection reason) and `disagreements.csv`.
   Test labels are compared with the errata applied; add `--frozen` for the pre-registered labels.
4. Both annotators discuss each row of `disagreements.csv` and fill `final_label`, `final_type`,
   `decision` (`author` / `second` / `new` / `open`) and a one-sentence `reason`.
5. `python -m shgrag review-summary results/second_review` → `summary.md`, the report paragraph on where
   the annotators differed and how the final labels were chosen. Changed labels then go into the scenario
   files (dev) or `errata.yaml` (test, so that the frozen labels stay reported too).

## Item selection (75 items after deduplication; an item can have several reasons)

| Reason | Items | What |
|---|---|---|
| hard | 36 | every clean near-miss case (21 dev, 15 test) |
| scan | 25 | every rule set the whole-home scan flagged that the author adjudicated alone (13 dev, 12 test) |
| contested | 21 | the majority vote of at least one LLM condition disagrees with the author's label (selected with model outputs; none is shown) |
| errata | 2 | the two test labels corrected after the freeze (t03_c2, t07_c4) |
| control | 10 | easy conflict and clean cases, so that the mix of the packet does not give the answer away |

The scenario files are public, so the annotator must be asked not to open the repository before finishing.
