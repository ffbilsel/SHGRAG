# SHGRAG experiment results

Model: `claude-opus-5-5` · effort: `medium` · runs: 3 · cases: 40

Values are mean ± std across runs (percent). `API/format errors` counts calls that returned no valid structured answer (API failure, refusal, schema violation); misclassifications are the FP/FN columns.

## Overall conflict-vs-clean detection

| Condition | Precision | Recall | F1 | Accuracy | FP | FN | API/format errors | Run agreement |
|---|---|---|---|---|---|---|---|---|
| graph | 84.1 ± 2.4 | 100.0 ± 0.0 | 91.3 ± 1.4 | 93.3 ± 1.2 | 2.7 ± 0.5 | 0.0 ± 0.0 | 0.0 ± 0.0 | 97.5 |
| graph_noaffects | 82.4 ± 0.0 | 100.0 ± 0.0 | 90.3 ± 0.0 | 92.5 ± 0.0 | 3.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 100.0 |
| graph_noaffects_nodesc | 77.9 ± 2.9 | 66.7 ± 3.4 | 71.8 ± 2.0 | 81.7 ± 1.2 | 2.7 ± 0.5 | 4.7 ± 0.5 | 0.0 ± 0.0 | 95.0 |
| graph_nodesc | 79.3 ± 2.2 | 100.0 ± 0.0 | 88.4 ± 1.3 | 90.8 ± 1.2 | 3.7 ± 0.5 | 0.0 ± 0.0 | 0.0 ± 0.0 | 97.5 |
| symbolic | 85.7 ± 0.0 | 85.7 ± 0.0 | 85.7 ± 0.0 | 90.0 ± 0.0 | 2.0 ± 0.0 | 2.0 ± 0.0 | 0.0 ± 0.0 | 100.0 |
| symbolic_noaffects | 87.5 ± 0.0 | 50.0 ± 0.0 | 63.6 ± 0.0 | 80.0 ± 0.0 | 1.0 ± 0.0 | 7.0 ± 0.0 | 0.0 ± 0.0 | 100.0 |
| text | 79.9 ± 1.1 | 85.7 ± 5.8 | 82.7 ± 3.3 | 87.5 ± 2.0 | 3.0 ± 0.0 | 2.0 ± 0.8 | 0.0 ± 0.0 | 95.0 |
| text_deps | 84.1 ± 2.4 | 100.0 ± 0.0 | 91.3 ± 1.4 | 93.3 ± 1.2 | 2.7 ± 0.5 | 0.0 ± 0.0 | 0.0 ± 0.0 | 97.5 |

## Per-type detection recall (flagged as any conflict)

| Condition | logical | semantic | physical |
|---|---|---|---|
| graph | 100.0 ± 0.0 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| graph_noaffects | 100.0 ± 0.0 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| graph_noaffects_nodesc | 100.0 ± 0.0 | 0.0 ± 0.0 | 86.7 ± 9.4 |
| graph_nodesc | 100.0 ± 0.0 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| symbolic | 100.0 ± 0.0 | 75.0 ± 0.0 | 80.0 ± 0.0 |
| symbolic_noaffects | 100.0 ± 0.0 | 25.0 ± 0.0 | 20.0 ± 0.0 |
| text | 100.0 ± 0.0 | 50.0 ± 20.4 | 100.0 ± 0.0 |
| text_deps | 100.0 ± 0.0 | 100.0 ± 0.0 | 100.0 ± 0.0 |

## Per-type F1 (detection; FP = clean cases labelled with that type)

| Condition | logical | semantic | physical |
|---|---|---|---|
| graph | 90.9 ± 0.0 | 92.6 ± 5.2 | 90.9 ± 0.0 |
| graph_noaffects | 90.9 ± 0.0 | 88.9 ± 0.0 | 90.9 ± 0.0 |
| graph_noaffects_nodesc | 90.9 ± 0.0 | 0.0 ± 0.0 | 86.6 ± 4.7 |
| graph_nodesc | 90.9 ± 0.0 | 85.9 ± 4.2 | 88.4 ± 3.6 |
| symbolic | 90.9 ± 0.0 | 75.0 ± 0.0 | 88.9 ± 0.0 |
| symbolic_noaffects | 90.9 ± 0.0 | 40.0 ± 0.0 | 33.3 ± 0.0 |
| text | 90.9 ± 0.0 | 55.2 ± 17.1 | 90.9 ± 0.0 |
| text_deps | 90.9 ± 0.0 | 92.6 ± 5.2 | 90.9 ± 0.0 |

## Per-type F1 (type label must also be correct)

| Condition | logical | semantic | physical |
|---|---|---|---|
| graph | 90.9 ± 0.0 | 92.6 ± 5.2 | 90.9 ± 0.0 |
| graph_noaffects | 83.3 ± 0.0 | 80.0 ± 0.0 | 66.7 ± 0.0 |
| graph_noaffects_nodesc | 83.3 ± 0.0 | 0.0 ± 0.0 | 57.9 ± 6.8 |
| graph_nodesc | 90.9 ± 0.0 | 72.2 ± 3.9 | 81.2 ± 3.0 |
| symbolic | 76.9 ± 0.0 | 57.1 ± 0.0 | 75.0 ± 0.0 |
| symbolic_noaffects | 76.9 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| text | 83.3 ± 0.0 | 35.7 ± 10.1 | 62.2 ± 3.1 |
| text_deps | 90.9 ± 0.0 | 92.6 ± 5.2 | 90.9 ± 0.0 |

## Ablation: full graph vs. graph without AFFECTS edges

| Metric | Full graph | No AFFECTS | Δ (pp) |
|---|---|---|---|
| Overall F1 | 91.3 ± 1.4 | 90.3 ± 0.0 | +1.0 |
| Overall recall | 100.0 ± 0.0 | 100.0 ± 0.0 | +0.0 |
| logical recall | 100.0 ± 0.0 | 100.0 ± 0.0 | +0.0 |
| semantic recall | 100.0 ± 0.0 | 100.0 ± 0.0 | +0.0 |
| physical recall | 100.0 ± 0.0 | 100.0 ± 0.0 | +0.0 |

## Explanation grounding (automatic proxy)

Share of correctly flagged conflicts whose explanation/evidence mentions all ground-truth key nodes. This proxy only checks that key nodes are named; it does not show that direction, steps or timing are right. The expert rubric is built with `python -m shgrag rubric-sheet` (docs/annotation_guidelines.md).

| Condition | Grounded |
|---|---|
| graph | 100.0 ± 0.0 |
| graph_noaffects | 97.6 ± 3.4 |
| graph_noaffects_nodesc | 89.3 ± 0.5 |
| graph_nodesc | 100.0 ± 0.0 |
| symbolic | 66.7 ± 0.0 |
| symbolic_noaffects | 71.4 ± 0.0 |
| text | 91.6 ± 0.6 |
| text_deps | 100.0 ± 0.0 |

## Home-level 95% confidence intervals (cluster bootstrap over 8 homes, 5000 resamples)

Whole homes are resampled with all their cases and runs, so cases of one home and repeated runs are not treated as independent samples. Values pool all runs.

| Condition | Precision | Recall | F1 | Accuracy |
|---|---|---|---|---|
| graph | 84.0 [72.4, 95.7] | 100.0 [100.0, 100.0] | 91.3 [84.0, 97.8] | 93.3 [86.8, 98.5] |
| graph_noaffects | 82.4 [70.0, 94.1] | 100.0 [100.0, 100.0] | 90.3 [82.4, 97.0] | 92.5 [85.0, 97.8] |
| graph_noaffects_nodesc | 77.8 [52.8, 95.2] | 66.7 [40.5, 91.7] | 71.8 [46.7, 92.9] | 81.7 [66.7, 95.1] |
| graph_nodesc | 79.2 [63.2, 94.1] | 100.0 [100.0, 100.0] | 88.4 [77.4, 97.0] | 90.8 [81.2, 97.7] |
| symbolic | 85.7 [71.4, 100.0] | 85.7 [68.8, 100.0] | 85.7 [75.0, 96.3] | 90.0 [81.1, 97.6] |
| symbolic_noaffects | 87.5 [72.7, 100.0] | 50.0 [20.0, 78.6] | 63.6 [33.3, 82.8] | 80.0 [68.3, 90.2] |
| text | 80.0 [64.0, 93.8] | 85.7 [71.8, 97.9] | 82.8 [69.0, 96.3] | 87.5 [75.4, 97.5] |
| text_deps | 84.0 [72.4, 95.7] | 100.0 [100.0, 100.0] | 91.3 [84.0, 97.8] | 93.3 [86.8, 98.5] |

### Paired differences (B − A, same cases, home-level CI)

| A | B | ΔF1 [95% CI] | ΔAccuracy [95% CI] | P(Δ≤0) F1 | both correct | only A | only B | both wrong |
|---|---|---|---|---|---|---|---|---|
| text | graph | +8.5 [+2.2, +16.1] | +5.8 [+1.5, +11.4] | 0.004 | 35 | 0 | 2 | 3 |
| text | text_deps | +8.5 [+2.2, +16.1] | +5.8 [+1.5, +11.4] | 0.004 | 35 | 0 | 2 | 3 |
| text_deps | graph | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 1.000 | 37 | 0 | 0 | 3 |
| graph_noaffects | graph | +1.0 [+0.0, +3.2] | +0.8 [+0.0, +2.6] | 0.336 | 37 | 0 | 0 | 3 |
| text | symbolic | +3.0 [-9.8, +12.5] | +2.5 [-5.7, +10.3] | 0.313 | 34 | 1 | 2 | 3 |
| graph_noaffects_nodesc | graph_nodesc | +16.6 [+3.7, +33.5] | +9.2 [+2.3, +17.5] | 0.004 | 31 | 1 | 5 | 3 |
| graph_nodesc | graph | +2.9 [+0.0, +8.9] | +2.5 [+0.0, +7.7] | 0.336 | 36 | 0 | 1 | 3 |

### Per-home accuracy (mean over cases and runs)

| Home | Cases | text | graph | text_deps | graph_noaffects | graph_nodesc |
|---|---|---|---|---|---|---|
| t01_basement_sump | 5 | 0.93 | 1.00 | 1.00 | 1.00 | 1.00 |
| t02_media_room | 5 | 0.67 | 0.80 | 0.80 | 0.80 | 0.80 |
| t03_steam_shower | 5 | 0.80 | 0.87 | 0.87 | 0.80 | 0.67 |
| t04_pool | 6 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| t05_mode_chain | 5 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| t06_bedroom_ventilation | 4 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| t07_driveway | 4 | 0.50 | 0.75 | 0.75 | 0.75 | 0.75 |
| t08_awning | 6 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

## Significance (exact McNemar, majority vote over runs)

| A | B | only A correct | only B correct | p-value |
|---|---|---|---|---|
| text | graph | 0 | 2 | 0.5000 |
| text | text_deps | 0 | 2 | 0.5000 |
| text_deps | graph | 0 | 0 | 1.0000 |
| graph_noaffects | graph | 0 | 0 | 1.0000 |
| text | symbolic | 1 | 2 | 1.0000 |
| graph_noaffects_nodesc | graph_nodesc | 1 | 5 | 0.2188 |
| graph_nodesc | graph | 0 | 1 | 1.0000 |

McNemar uses one majority vote per case (cases treated as independent); the home-level bootstrap above is the more conservative estimate when cases of a home are correlated.

## Error cases (majority vote)

- **graph** — FP: t02_c3, t03_c2, t07_c4; FN: –
  - unstable across runs: t03_c2
- **graph_noaffects** — FP: t02_c3, t03_c2, t07_c4; FN: –
- **graph_noaffects_nodesc** — FP: t02_c3, t03_c2, t07_c4; FN: t01_c2, t02_c2, t03_c1, t07_c1, t07_c2
  - unstable across runs: t07_c2, t07_c4
- **graph_nodesc** — FP: t02_c3, t03_c2, t03_c3, t07_c4; FN: –
  - unstable across runs: t03_c3
- **symbolic** — FP: t02_c3, t03_c2; FN: t06_c1, t07_c1
- **symbolic_noaffects** — FP: t02_c3; FN: t01_c1, t01_c2, t03_c1, t04_c1, t06_c1, t07_c1, t07_c2
- **text** — FP: t02_c3, t03_c2, t07_c4; FN: t02_c2, t07_c1
  - unstable across runs: t01_c2, t02_c2
- **text_deps** — FP: t02_c3, t03_c2, t07_c4; FN: –
  - unstable across runs: t03_c2
