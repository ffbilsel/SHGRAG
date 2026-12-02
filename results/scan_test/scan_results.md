# Whole-home scan results

Each reasoner sees all rules of a home and must list every conflicting rule set and its type. A prediction counts as correct when it names the same rule set as a ground-truth conflict (a pair inside a ground-truth triple also counts). Ground truth = conflict cases + `home_conflicts`. LLM runs are pooled; CIs resample homes.

Homes: 8 · ground-truth conflicts (minimal sets): 20 · rule pairs in these homes: 139

| Condition | Precision | Recall | F1 | Typed recall | Logical / semantic / physical recall | FP per home | FP on labelled clean pairs | API/format errors |
|---|---|---|---|---|---|---|---|---|
| text | 78.8 [64, 100] | 68.3 [45, 92] | 73.2 [57, 88] | 53.3 | 100 / 24 / 86 | 0.46 | 5 | 0 |
| text_deps | 91.7 [85, 100] | 91.7 [80, 100] | 91.7 [86, 97] | 90.0 | 100 / 76 / 100 | 0.21 | 0 | 0 |
| graph | 89.2 [79, 100] | 96.7 [88, 100] | 92.8 [86, 98] | 95.0 | 100 / 90 / 100 | 0.29 | 1 | 0 |
| graph_noaffects | 80.0 [70, 93] | 80.0 [64, 96] | 80.0 [69, 90] | 75.0 | 100 / 48 / 95 | 0.50 | 2 | 0 |
| symbolic | 81.0 [68, 100] | 85.0 [70, 100] | 82.9 [75, 94] | 70.0 | 100 / 86 / 71 | 0.50 | 1 | 0 |

## Misses and false positives per home (all runs)

### text
- t01_basement_sump: missed R3+R4; FP –
- t02_media_room: missed R3+R7, R6+R7; FP R3+R4, R4+R5, R5+R6
- t03_steam_shower: missed R1+R2, R1+R5; FP –
- t05_mode_chain: missed –; FP R3+R4, R6+R7
- t06_bedroom_ventilation: missed –; FP R3+R4
- t07_driveway: missed R1+R2, R1+R3, R4+R5; FP –

### text_deps
- t02_media_room: missed –; FP R1+R2
- t03_steam_shower: missed R1+R5; FP –
- t05_mode_chain: missed –; FP R1+R2+R7
- t06_bedroom_ventilation: missed –; FP R3+R4
- t07_driveway: missed R1+R3; FP –

### graph
- t02_media_room: missed –; FP R1+R2
- t03_steam_shower: missed R1+R5; FP –
- t05_mode_chain: missed –; FP R1+R2+R7, R1+R5, R6+R7
- t06_bedroom_ventilation: missed –; FP R3+R4

### graph_noaffects
- t01_basement_sump: missed R3+R4; FP –
- t02_media_room: missed –; FP R1+R2, R3+R4
- t03_steam_shower: missed R1+R5; FP –
- t05_mode_chain: missed –; FP R1+R2+R7, R1+R5, R6+R7
- t06_bedroom_ventilation: missed R2+R4; FP R3+R4
- t07_driveway: missed R1+R2, R1+R3; FP R3+R5

### symbolic
- t02_media_room: missed –; FP R3+R4, R3+R6
- t05_mode_chain: missed –; FP R1+R5
- t06_bedroom_ventilation: missed R1+R2; FP R3+R4
- t07_driveway: missed R1+R2, R4+R5; FP –

