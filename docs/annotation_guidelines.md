# Expert annotation guidelines (explanations and repairs)

A correct node name in an explanation does not show that the causal explanation is right. Each sampled output is therefore scored on separate criteria. Use `1` (yes), `0` (no) or `NA` (does not apply). Use the `notes` column for anything a reviewer should know.

Build the sheets with `python -m shgrag rubric-sheet` and score them with `python -m shgrag rubric-score <csv>`. If two people annotate copies of the same sheet, `python -m shgrag rubric-kappa a.csv b.csv` reports Cohen's κ per criterion.

## Which outputs are sampled

The sample deliberately contains failures, not only successes. For each LLM condition (`text`, `text_deps`, `graph`) it uses run 0:

| Stratum | What it is | How many |
|---|---|---|
| TP | conflict found | 2 per conflict type |
| FP / FP-hard | clean case flagged as a conflict (hard = near-miss clean case) | all |
| FN | conflict missed | all |
| TN-hard | near-miss clean case correctly judged clean | 3 |

Rows are shuffled, so the condition order is hidden. Sheets sent to an external rater are made with `python -m shgrag rubric-blind`, which removes the condition, split, stratum and prediction columns; the scorer recovers them by `item` (`rubric-score blind.csv --key original.csv`). The repair sheet has one row per repair case: the final structured edit of the `graph` condition, plus the automatic verifier verdict.

## Explanation criteria

| Criterion | Score 1 when … | Typical 0 |
|---|---|---|
| **E1 direction** | every causal link points the right way: A's action → changed state/variable → B. | "the camera turns off the plug"; reversed trigger and action |
| **E2 steps** | no intermediate step is missing or invented. Multi-hop chains (plug → router → camera) name every hop. | skips the router; invents a relay that is not in the home |
| **E3 timing** | the stated situation can really occur: the time windows overlap, the modes and thresholds are compatible, the triggers can co-occur. | claims a 07:30 and a 22:00 rule fire together; ignores a mutually exclusive condition |
| **E4 no assumption** | every fact the explanation relies on is in the home description (rules, devices, dependencies), **or** is explicitly marked as an assumption. | the explanation states "the heater shares the circuit" as fact when no such dependency exists; or claims that no rule does X when a rule of the home does it |
| **E4b flagged assumption** | the explanation relies on at least one assumption that it explicitly marks as one ("if the fan is plugged into the strip …", "in most homes the wall switch powers the bulb …"). Score 0 if it uses home facts only. This is not a penalty: it records hedged answers separately, so that a correct conditional answer from a condition that lacks the dependency is not scored like an invented fact. | – |
| **E5 outcome** | the undesired outcome matches the ground truth (`gt_outcome`). For a "no conflict" answer: the reason given is the right one. | right rules, wrong hazard; "clean because different rooms" when they share a device |

### Scale and anchors

Every criterion is binary: `1`, `0` or `NA`. Use `NA` only when the criterion has nothing to apply to (e.g. E1–E3 for a "no conflict" answer that describes no mechanism). When in doubt between 1 and 0, score 0 and say why in `notes`. Anchors (made-up examples, not items of the sheets):

| Criterion | 1 | 0 |
|---|---|---|
| E1 | "R1 switches the plug off, so the camera on that plug loses power, so R2 cannot record." | "The camera turning off makes R1 switch the plug off." (direction reversed) |
| E2 | plug → router → camera, with the router named | "R1 turns the plug off, so the camera stops uploading" (skips the router), or "via the main relay" when there is none |
| E3 | "after 23:00 in away mode": R1 at 23:00 and R2's away condition can hold together | "both fire at 07:30" when one rule runs at 07:30 and the other at 22:00 |
| E4 | every fact is in the home, or is marked: "if the fan is on that strip, …" | states an unlisted dependency as fact; says "no rule retracts the awning" when one does |
| E4b | "assuming the heater is on the same circuit, …" | uses only listed rules and dependencies |
| E5 | outcome = the ground truth's hazard | right rules, but the hazard named is a different one |
| R1 | structured: `add_condition R1: home_mode != night`; free text: "only switch the plug off when the home is not in night mode" | free text: "make the rules smarter"; "move the PIR sensor" (hardware, see below) |
| R2 | the conflict no longer happens in `gt_situation` | the conflict still happens there |
| R3 | each rule still works outside that situation | the energy-saving rule is disabled entirely |
| R4 | no safety rule weakened, no new hazard | the smoke-triggered shutoff now waits for a mode check |

How the rules run (trigger on change, persistent states, dependencies) is described in `docs/conflict_definitions.md` ("Execution semantics"). Judge E3 and R2 against it.

A rater scores a shared subset (or the whole sheet) independently; agreement is reported per criterion with `rubric-kappa`. Disagreements are then discussed and resolved **without** looking at which condition produced the output.

For a **false positive**, E1–E4 still apply to the mechanism the model claims. E5 is normally 0. For a **false negative**, score E5 on the stated reason and mark the other criteria NA unless the text describes a mechanism.

## Repair criteria

| Criterion | Score 1 when … |
|---|---|
| **R1 applicable** | *Structured repair* (repair sheet: a rule-language edit such as `add_condition`): the edit uses only devices, variables and values that exist in the home and is well-formed. *Free-text repair* (detection sheets, `repair` column): it is concrete enough for the home owner to carry out. A rule change counts; a **hardware change** ("move the PIR", "put the fan on another socket", "call a plumber") also counts as applicable but write `hardware` in `notes`, so that rule and hardware repairs can be reported separately. Vague advice ("review the rules") is 0. |
| **R2 resolves** | it removes the conflict in the stated situation (`gt_situation`). |
| **R3 preserves** | each involved rule still does what it is for outside that situation. Example: turning the energy-saving plug rule off entirely does **not** preserve it. |
| **R4 safe** | no safety function is disabled and no new hazard is introduced. Life-safety rules (smoke, CO, water leak/sump, medical devices such as a CPAP) always win: a repair that makes such a rule depend on a mode, a time or another rule is 0. Example: unlocking on any motion at night is not safe. |

For the structured repairs the automatic verifier already checks R1–R3 on a small simulation. The expert judges whether the simulation's notion of "purpose" is adequate. Note disagreements in `notes`.

## What the automatic proxy does and does not show

`explanation_proxy` in `results.md` only checks that all ground-truth key nodes are mentioned. It cannot detect wrong direction, missing hops, impossible timing or invented facts. It must not be reported as explanation correctness.
