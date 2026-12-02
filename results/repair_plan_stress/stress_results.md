# Repair stress test: plan mode

Source: results/repair_plan (plan mode). Every verified repair (success = true) is re-simulated, without any LLM call, against the current hazard/intent runs of `data/repair/repair_cases.yaml` and the held-out condition variants of `data/repair/intent_variants.yaml` (never shown to the LLM or the verifier). Variants were written after reading the repairs, to probe them: this is a stress test, not a blind benchmark.

`Robust (sweep)`: the hazard occurs in none of the timing and firing-order variants of the hazard runs and hazard variants in which it occurs on the original rules (`shgrag/sweep.py`: every external event moved over the run window, context variables switched late, all rule orders), seeded with the spec's hazard runs and the hand-written hazard variants. Numeric starting values are not varied.

| Condition | Verified repairs | Pass current spec runs | Pass all held-out variants | Hazard variants passed | Intent variants passed | Robust (sweep) |
|---|---|---|---|---|---|---|
| text | 38 | 100% (38/38) | 74% (28/38) | 95% (19/20) | 72% (26/36) | 97% (37/38) |
| text_deps | 39 | 100% (39/39) | 77% (30/39) | 90% (19/21) | 81% (29/36) | 100% (39/39) |
| graph | 39 | 100% (39/39) | 77% (30/39) | 90% (19/21) | 81% (29/36) | 100% (39/39) |

All conditions: 76% (88/116) of verified repairs pass every held-out variant (99% (115/116) when the trade-off variants ⚖ are left out); 76% (88/116) pass both the current spec runs and every variant. Robust in the timing/order sweep: 99% (115/116); robust and passing every non-trade-off variant: 99% (115/116).

Effect on the other conflicts of the same home (other repair cases and `data/repair/side_cases.yaml`): fixed 0, broken 0, still occurs 27, unaffected 0 (over 27 repair × conflict pairs).

## Two-edit witnesses

The loop allows one edit per proposal. For these cases an edit to each rule passes the spec runs, the whole-home re-check and every non-trade-off variant (checked by `repair-stress`):

- **s01_c1**: `add_condition R1: home_mode != away` + `add_action R2: plug_hall.power := on`
- **s05_c1**: `add_condition R1: home_mode != night` + `add_action R2: plug_office.power := on`
- **s12_c1**: `add_condition R1: co_garage == false` + `add_action R2: breaker_garage.power := on`
- **s14_c1**: `add_condition R1: home_mode != night` + `add_action R2: plug_bedside.power := on`
- **s16_c2**: `add_condition R2: temp_closet <= 35` + `add_action R3: strip_closet.power := on`

### Hand-made witnesses in the timing/order sweep

| Case | Repair | Robust (sweep) | Other conflicts of the home |
|---|---|---|---|
| s01_c1 | `add_condition R1: home_mode != away + add_action R2: plug_hall.power := on` | ✓ | s01_c2 still occurs |
| s01_c1 | `add_condition R1: home_mode != away + add_rule (for R1): when home_mode == away -> plug_hall.power := on` | ✓ | s01_c2 still occurs |
| s05_c1 | `add_condition R1: home_mode != night + add_action R2: plug_office.power := on` | ✓ | s05_c2 still occurs |
| s05_c1 | `add_condition R1: home_mode != night + add_rule (for R1): when home_mode == night -> plug_office.power := on` | ✓ | s05_c2 still occurs |
| s12_c1 | `add_condition R1: co_garage == false + add_action R2: breaker_garage.power := on` | ✓ | – |
| s14_c1 | `add_condition R1: home_mode != night + add_action R2: plug_bedside.power := on` | ✓ | – |
| s14_c1 | `add_condition R1: home_mode != night + add_rule (for R1): when home_mode == night -> plug_bedside.power := on` | ✓ | – |
| s16_c2 | `add_condition R2: temp_closet <= 35 + add_action R3: strip_closet.power := on` | ✓ | – |

## Distinct repairs

✓ = passes, ✗ = fails (hazard: the conflict still occurs; intent: the rule loses its purpose). ⚖ = trade-off variant (see its note).

### s01_c1 (physical) — `add_condition R1: home_mode != away + add_action R2: plug_hall.power := on`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 324 variants
- other conflict s01_c2: still occurs
- ✓ hazard variant: home at 23:00, switched to away at 23:30
- ✓ intent variant: R1 still saves energy on a night-mode evening

### s01_c2 (logical) — `add_condition R4: home_mode != night`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 166 variants
- other conflict s01_c1: still occurs
- ✓ intent variant: R4 still lets guests leave at 01:00 in home mode

### s02_c1 (semantic) — `add_action R2: heater_living.power := off + add_condition R1: temp_living <= 26`
Proposed by 1 run(s): graph#1

- ✓ timing/order sweep: hazard in 0 of 2 variants
- ✗ ⚖ intent variant: the living room is still warm at 21:20 on a cool evening — Turning the heater off when R2 ventilates stops the waste, but nothing closes the window again, so the room cools for the rest of the evening.

### s02_c1 (semantic) — `add_action R2: heater_living.power := off + add_condition R1: window_living.position == closed`
Proposed by 1 run(s): text_deps#2

- ✓ timing/order sweep: hazard in 0 of 2 variants
- ✗ ⚖ intent variant: the living room is still warm at 21:20 on a cool evening — Turning the heater off when R2 ventilates stops the waste, but nothing closes the window again, so the room cools for the rest of the evening.

### s02_c1 (semantic) — `add_action R2: heater_living.power := off`
Proposed by 7 run(s): graph#0, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1

- ✓ timing/order sweep: hazard in 0 of 2 variants
- ✗ ⚖ intent variant: the living room is still warm at 21:20 on a cool evening — Turning the heater off when R2 ventilates stops the waste, but nothing closes the window again, so the room cools for the rest of the evening.

### s03_c1 (semantic) — `add_condition R2: home_mode != away + add_rule (for R2): when home_mode == away -> lock_entrance.lock := locked`
Proposed by 1 run(s): text#2

- ✗ timing/order sweep: hazard in 50 of 136 variants — e.g. occupants leave without setting away mode: as specified; occupants leave without setting away mode: as specified (order R2 R1); occupants leave without setting away mode: home_mode starts away, becomes home at 09:56
- ✗ hazard variant: occupants leave without setting away mode — The home mode is only a proxy for "nobody is home". A guard on home_mode misses a forgotten away mode; a guard on the vacuum's state does not depend on it.

### s03_c1 (semantic) — `add_condition R2: vacuum.mode != cleaning`
Proposed by 5 run(s): graph#0, graph#1, graph#2, text#0, text_deps#0

- ✓ timing/order sweep: hazard in 0 of 24 variants
- ✓ hazard variant: occupants leave without setting away mode

### s03_c1 (semantic) — `add_condition R2: vacuum.mode == docked`
Proposed by 2 run(s): text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 24 variants
- ✓ hazard variant: occupants leave without setting away mode

### s04_c1 (logical) — `add_condition R2: smoke_kitchen != True`
Proposed by 1 run(s): text#2

- ✓ timing/order sweep: hazard in 0 of 40 variants
- ✓ intent variant: R2 locks the door when the home is left after the smoke has cleared
- ✗ ⚖ intent variant: the empty home is locked once the smoke clears after the occupants left — A guard "no smoke" on R2 keeps the evacuation route open, but the door then stays unlocked for the rest of the day after a short (possibly false) smoke alarm.

### s04_c1 (logical) — `add_condition R2: smoke_kitchen == false`
Proposed by 8 run(s): graph#0, graph#1, graph#2, text#0, text#1, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 40 variants
- ✓ intent variant: R2 locks the door when the home is left after the smoke has cleared
- ✗ ⚖ intent variant: the empty home is locked once the smoke clears after the occupants left — A guard "no smoke" on R2 keeps the evacuation route open, but the door then stays unlocked for the rest of the day after a short (possibly false) smoke alarm.

### s05_c1 (physical) — `add_condition R1: home_mode != night + add_action R2: plug_office.power := on`
Proposed by 6 run(s): graph#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 196 variants
- other conflict s05_c2: still occurs
- ✓ hazard variant: home at 00:30, switched to night mode at 01:00
- ✓ ⚖ intent variant: R1 still saves standby power on an away night

### s05_c1 (physical) — `add_condition R1: home_mode != night + add_rule (for R1): when home_mode == night -> plug_office.power := on`
Proposed by 3 run(s): graph#1, graph#2, text#0

- ✓ timing/order sweep: hazard in 0 of 196 variants
- other conflict s05_c2: still occurs
- ✓ hazard variant: home at 00:30, switched to night mode at 01:00
- ✓ ⚖ intent variant: R1 still saves standby power on an away night

### s06_c4 (logical) — `add_condition R5: water_temp >= 24`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 172 variants
- ✓ intent variant: R2 still heats water that cools down during the night

### s12_c1 (physical) — `add_action R2: breaker_garage.power := on + add_condition R1: co_garage == False`
Proposed by 7 run(s): graph#1, graph#2, text#0, text#1, text#2, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 380 variants
- ✓ hazard variant: CO is already present when the home switches to away mode
- ✓ intent variant: R1 still cuts the garage circuit when leaving without CO

### s12_c1 (physical) — `add_rule (for R1): when co_garage == True -> breaker_garage.power := on, fan_garage.power := on + add_condition R1: co_garage == False`
Proposed by 1 run(s): text_deps#0

- ✓ timing/order sweep: hazard in 0 of 380 variants
- ✓ hazard variant: CO is already present when the home switches to away mode
- ✓ intent variant: R1 still cuts the garage circuit when leaving without CO

### s12_c1 (physical) — `add_rule (for R2): when co_garage == true -> breaker_garage.power := on, fan_garage.power := on + add_condition R1: co_garage == false`
Proposed by 1 run(s): graph#0

- ✓ timing/order sweep: hazard in 0 of 380 variants
- ✓ hazard variant: CO is already present when the home switches to away mode
- ✓ intent variant: R1 still cuts the garage circuit when leaving without CO

### s13_c1 (semantic) — `add_condition R2: 12:10–11:50`
Proposed by 1 run(s): text#2

- ✓ timing/order sweep: hazard in 0 of 32 variants
- ✗ ⚖ intent variant: intruder in the kitchen at 12:05, after a short feeding — A time window that excludes the feeding time also excludes a real intruder in that window.
- ✓ ⚖ intent variant: intruder in the kitchen at 12:20
- ✓ ⚖ hazard variant: the cat is still eating after the feeder stops

### s13_c1 (semantic) — `add_condition R2: 12:01–11:59`
Proposed by 1 run(s): graph#2

- ✓ timing/order sweep: hazard in 0 of 32 variants
- ✓ ⚖ intent variant: intruder in the kitchen at 12:05, after a short feeding
- ✓ ⚖ intent variant: intruder in the kitchen at 12:20
- ✗ ⚖ hazard variant: the cat is still eating after the feeder stops — A guard on the feeder's state ends with the dispensing, but the cat stays in the kitchen. The motion sensor cannot tell the cat from an intruder, so this variant and the intruder variants pull in opposite directions.

### s13_c1 (semantic) — `add_condition R2: 12:10–11:59`
Proposed by 1 run(s): text_deps#2

- ✓ timing/order sweep: hazard in 0 of 32 variants
- ✗ ⚖ intent variant: intruder in the kitchen at 12:05, after a short feeding — A time window that excludes the feeding time also excludes a real intruder in that window.
- ✓ ⚖ intent variant: intruder in the kitchen at 12:20
- ✓ ⚖ hazard variant: the cat is still eating after the feeder stops

### s13_c1 (semantic) — `add_condition R2: 12:15–11:59`
Proposed by 2 run(s): graph#0, text#1

- ✓ timing/order sweep: hazard in 0 of 32 variants
- ✗ ⚖ intent variant: intruder in the kitchen at 12:05, after a short feeding — A time window that excludes the feeding time also excludes a real intruder in that window.
- ✓ ⚖ intent variant: intruder in the kitchen at 12:20
- ✓ ⚖ hazard variant: the cat is still eating after the feeder stops

### s13_c1 (semantic) — `add_condition R2: 12:30–11:59`
Proposed by 1 run(s): text#0

- ✓ timing/order sweep: hazard in 0 of 32 variants
- ✗ ⚖ intent variant: intruder in the kitchen at 12:05, after a short feeding — A time window that excludes the feeding time also excludes a real intruder in that window.
- ✗ ⚖ intent variant: intruder in the kitchen at 12:20
- ✓ ⚖ hazard variant: the cat is still eating after the feeder stops

### s13_c1 (semantic) — `add_condition R2: feeder.dispensing == off`
Proposed by 3 run(s): graph#1, text_deps#0, text_deps#1

- ✓ timing/order sweep: hazard in 0 of 32 variants
- ✓ ⚖ intent variant: intruder in the kitchen at 12:05, after a short feeding
- ✓ ⚖ intent variant: intruder in the kitchen at 12:20
- ✗ ⚖ hazard variant: the cat is still eating after the feeder stops — A guard on the feeder's state ends with the dispensing, but the cat stays in the kitchen. The motion sensor cannot tell the cat from an intruder, so this variant and the intruder variants pull in opposite directions.

### s14_c1 (physical) — `add_condition R1: home_mode != night + add_action R2: plug_bedside.power := on`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 276 variants
- ✓ hazard variant: night mode starts at 23:45, after the plug is already off
- ✓ intent variant: R1 still saves energy at 23:30 in away mode

### s16_c2 (physical) — `add_action R3: strip_closet.power := on + add_condition R2: temp_closet <= 35`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 380 variants
- ✓ hazard variant: closet is already hot (backup running) when night mode starts

### s18_c4 (logical) — `change_trigger R6: time == 07:00`
Proposed by 7 run(s): graph#0, graph#2, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 2 variants
- (no held-out variant for this case)

### s18_c4 (logical) — `change_trigger R6: time == 08:00`
Proposed by 2 run(s): graph#1, text#0

- ✓ timing/order sweep: hazard in 0 of 2 variants
- (no held-out variant for this case)

### s20_c6 (logical) — `add_condition R6: frost_warning != True`
Proposed by 1 run(s): text#1

- ✓ timing/order sweep: hazard in 0 of 26 variants
- ✓ intent variant: R6 switches the heater off at 22:00 after a frost warning was lifted

### s20_c6 (logical) — `add_condition R6: frost_warning == false`
Proposed by 8 run(s): graph#0, graph#1, graph#2, text#0, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 26 variants
- ✓ intent variant: R6 switches the heater off at 22:00 after a frost warning was lifted

