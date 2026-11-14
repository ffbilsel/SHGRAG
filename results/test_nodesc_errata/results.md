# SHGRAG experiment results

Model: `claude-opus-5-5` · effort: `medium` · runs: 3 · cases: 40

Values are mean ± std across runs (percent). `API/format errors` counts calls that returned no valid structured answer (API failure, refusal, schema violation); misclassifications are the FP/FN columns.

## Overall conflict-vs-clean detection

| Condition | Precision | Recall | F1 | Accuracy | FP | FN | API/format errors | Run agreement |
|---|---|---|---|---|---|---|---|---|
| graph | 94.0 ± 0.2 | 97.9 ± 2.9 | 95.9 ± 1.5 | 96.7 ± 1.2 | 1.0 ± 0.0 | 0.3 ± 0.5 | 0.0 ± 0.0 | 97.5 |
| graph_noaffects | 94.1 ± 0.0 | 100.0 ± 0.0 | 97.0 ± 0.0 | 97.5 ± 0.0 | 1.0 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 | 100.0 |
| graph_noaffects_nodesc | 91.6 ± 0.6 | 68.8 ± 5.1 | 78.5 ± 3.5 | 85.0 ± 2.0 | 1.0 ± 0.0 | 5.0 ± 0.8 | 0.0 ± 0.0 | 95.0 |
| graph_nodesc | 90.6 ± 2.5 | 100.0 ± 0.0 | 95.1 ± 1.3 | 95.8 ± 1.2 | 1.7 ± 0.5 | 0.0 ± 0.0 | 0.0 ± 0.0 | 97.5 |
| symbolic | 92.9 ± 0.0 | 81.2 ± 0.0 | 86.7 ± 0.0 | 90.0 ± 0.0 | 1.0 ± 0.0 | 3.0 ± 0.0 | 0.0 ± 0.0 | 100.0 |
| symbolic_noaffects | 87.5 ± 0.0 | 43.8 ± 0.0 | 58.3 ± 0.0 | 75.0 ± 0.0 | 1.0 ± 0.0 | 9.0 ± 0.0 | 0.0 ± 0.0 | 100.0 |
| text | 93.3 ± 0.4 | 87.5 ± 5.1 | 90.2 ± 2.9 | 92.5 ± 2.0 | 1.0 ± 0.0 | 2.0 ± 0.8 | 0.0 ± 0.0 | 95.0 |
| text_deps | 94.0 ± 0.2 | 97.9 ± 2.9 | 95.9 ± 1.5 | 96.7 ± 1.2 | 1.0 ± 0.0 | 0.3 ± 0.5 | 0.0 ± 0.0 | 97.5 |

## Per-type detection recall (flagged as any conflict)

| Condition | logical | semantic | physical |
|---|---|---|---|
| graph | 100.0 ± 0.0 | 93.3 ± 9.4 | 100.0 ± 0.0 |
| graph_noaffects | 100.0 ± 0.0 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| graph_noaffects_nodesc | 100.0 ± 0.0 | 20.0 ± 0.0 | 83.3 ± 13.6 |
| graph_nodesc | 100.0 ± 0.0 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| symbolic | 100.0 ± 0.0 | 80.0 ± 0.0 | 66.7 ± 0.0 |
| symbolic_noaffects | 100.0 ± 0.0 | 20.0 ± 0.0 | 16.7 ± 0.0 |
| text | 100.0 ± 0.0 | 60.0 ± 16.3 | 100.0 ± 0.0 |
| text_deps | 100.0 ± 0.0 | 93.3 ± 9.4 | 100.0 ± 0.0 |

## Per-type F1 (detection; FP = clean cases labelled with that type)

| Condition | logical | semantic | physical |
|---|---|---|---|
| graph | 90.9 ± 0.0 | 96.3 ± 5.2 | 100.0 ± 0.0 |
| graph_noaffects | 90.9 ± 0.0 | 100.0 ± 0.0 | 100.0 ± 0.0 |
| graph_noaffects_nodesc | 90.9 ± 0.0 | 33.3 ± 0.0 | 90.3 ± 8.2 |
| graph_nodesc | 90.9 ± 0.0 | 97.0 ± 4.3 | 97.4 ± 3.6 |
| symbolic | 90.9 ± 0.0 | 88.9 ± 0.0 | 80.0 ± 0.0 |
| symbolic_noaffects | 90.9 ± 0.0 | 33.3 ± 0.0 | 28.6 ± 0.0 |
| text | 90.9 ± 0.0 | 73.7 ± 13.0 | 100.0 ± 0.0 |
| text_deps | 90.9 ± 0.0 | 96.3 ± 5.2 | 100.0 ± 0.0 |

## Per-type F1 (type label must also be correct)

| Condition | logical | semantic | physical |
|---|---|---|---|
| graph | 90.9 ± 0.0 | 96.3 ± 5.2 | 100.0 ± 0.0 |
| graph_noaffects | 83.3 ± 0.0 | 90.9 ± 0.0 | 80.0 ± 0.0 |
| graph_noaffects_nodesc | 83.3 ± 0.0 | 28.6 ± 0.0 | 65.6 ± 12.3 |
| graph_nodesc | 90.9 ± 0.0 | 85.9 ± 4.2 | 90.1 ± 3.1 |
| symbolic | 76.9 ± 0.0 | 75.0 ± 0.0 | 66.7 ± 0.0 |
| symbolic_noaffects | 76.9 ± 0.0 | 0.0 ± 0.0 | 0.0 ± 0.0 |
| text | 83.3 ± 0.0 | 55.6 ± 7.9 | 75.2 ± 3.4 |
| text_deps | 90.9 ± 0.0 | 96.3 ± 5.2 | 100.0 ± 0.0 |

## Ablation: full graph vs. graph without AFFECTS edges

| Metric | Full graph | No AFFECTS | Δ (pp) |
|---|---|---|---|
| Overall F1 | 95.9 ± 1.5 | 97.0 ± 0.0 | -1.1 |
| Overall recall | 97.9 ± 2.9 | 100.0 ± 0.0 | -2.1 |
| logical recall | 100.0 ± 0.0 | 100.0 ± 0.0 | +0.0 |
| semantic recall | 93.3 ± 9.4 | 100.0 ± 0.0 | -6.7 |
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
| graph | 94.0 [83.3, 100.0] | 97.9 [93.3, 100.0] | 95.9 [89.8, 100.0] | 96.7 [91.5, 100.0] |
| graph_noaffects | 94.1 [83.3, 100.0] | 100.0 [100.0, 100.0] | 97.0 [90.9, 100.0] | 97.5 [92.3, 100.0] |
| graph_noaffects_nodesc | 91.7 [76.9, 100.0] | 68.8 [50.0, 92.3] | 78.6 [62.1, 93.3] | 85.0 [71.8, 95.5] |
| graph_nodesc | 90.6 [80.0, 100.0] | 100.0 [100.0, 100.0] | 95.0 [88.9, 100.0] | 95.8 [90.0, 100.0] |
| symbolic | 92.9 [81.2, 100.0] | 81.2 [60.0, 100.0] | 86.7 [73.3, 97.0] | 90.0 [77.8, 97.8] |
| symbolic_noaffects | 87.5 [72.7, 100.0] | 43.8 [16.7, 75.0] | 58.3 [27.3, 81.2] | 75.0 [58.3, 88.1] |
| text | 93.3 [80.9, 100.0] | 87.5 [77.1, 97.9] | 90.3 [80.0, 98.9] | 92.5 [83.3, 99.3] |
| text_deps | 94.0 [83.3, 100.0] | 97.9 [93.3, 100.0] | 95.9 [89.8, 100.0] | 96.7 [91.5, 100.0] |

### Paired differences (B − A, same cases, home-level CI)

| A | B | ΔF1 [95% CI] | ΔAccuracy [95% CI] | P(Δ≤0) F1 | both correct | only A | only B | both wrong |
|---|---|---|---|---|---|---|---|---|
| text | graph | +5.6 [-1.3, +12.6] | +4.2 [-0.9, +10.5] | 0.096 | 37 | 0 | 2 | 1 |
| text | text_deps | +5.6 [-1.3, +12.6] | +4.2 [-0.9, +10.5] | 0.096 | 37 | 0 | 2 | 1 |
| text_deps | graph | +0.0 [+0.0, +0.0] | +0.0 [+0.0, +0.0] | 1.000 | 39 | 0 | 0 | 1 |
| graph_noaffects | graph | -1.1 [-3.4, +0.0] | -0.8 [-2.6, +0.0] | 1.000 | 39 | 0 | 0 | 1 |
| text | symbolic | -3.7 [-16.4, +6.7] | -2.5 [-11.4, +4.7] | 0.769 | 35 | 2 | 1 | 2 |
| graph_noaffects_nodesc | graph_nodesc | +16.5 [+3.4, +31.0] | +10.8 [+2.3, +22.5] | 0.004 | 33 | 1 | 5 | 1 |
| graph_nodesc | graph | +0.9 [+0.0, +2.7] | +0.8 [+0.0, +2.6] | 0.336 | 38 | 0 | 1 | 1 |

### Per-home accuracy (mean over cases and runs)

| Home | Cases | text | graph | text_deps | graph_noaffects | graph_nodesc |
|---|---|---|---|---|---|---|
| t01_basement_sump | 5 | 0.93 | 1.00 | 1.00 | 1.00 | 1.00 |
| t02_media_room | 5 | 0.67 | 0.80 | 0.80 | 0.80 | 0.80 |
| t03_steam_shower | 5 | 1.00 | 0.93 | 0.93 | 1.00 | 0.87 |
| t04_pool | 6 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| t05_mode_chain | 5 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| t06_bedroom_ventilation | 4 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| t07_driveway | 4 | 0.75 | 1.00 | 1.00 | 1.00 | 1.00 |
| t08_awning | 6 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |

## Significance (exact McNemar, majority vote over runs)

| A | B | only A correct | only B correct | p-value |
|---|---|---|---|---|
| text | graph | 0 | 2 | 0.5000 |
| text | text_deps | 0 | 2 | 0.5000 |
| text_deps | graph | 0 | 0 | 1.0000 |
| graph_noaffects | graph | 0 | 0 | 1.0000 |
| text | symbolic | 2 | 1 | 1.0000 |
| graph_noaffects_nodesc | graph_nodesc | 1 | 5 | 0.2188 |
| graph_nodesc | graph | 0 | 1 | 1.0000 |

McNemar uses one majority vote per case (cases treated as independent); the home-level bootstrap above is the more conservative estimate when cases of a home are correlated.

## Error cases (majority vote)

- **graph** — FP: t02_c3; FN: –
  - unstable across runs: t03_c2
- **graph_noaffects** — FP: t02_c3; FN: –
- **graph_noaffects_nodesc** — FP: t02_c3; FN: t01_c2, t02_c2, t03_c1, t07_c1, t07_c2
  - unstable across runs: t07_c2, t07_c4
- **graph_nodesc** — FP: t02_c3, t03_c3; FN: –
  - unstable across runs: t03_c3
- **symbolic** — FP: t02_c3; FN: t06_c1, t07_c1, t07_c4
- **symbolic_noaffects** — FP: t02_c3; FN: t01_c1, t01_c2, t03_c1, t03_c2, t04_c1, t06_c1, t07_c1, t07_c2, t07_c4
- **text** — FP: t02_c3; FN: t02_c2, t07_c1
  - unstable across runs: t01_c2, t02_c2
- **text_deps** — FP: t02_c3; FN: –
  - unstable across runs: t03_c2
