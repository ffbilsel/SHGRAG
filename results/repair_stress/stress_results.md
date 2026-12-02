# Repair stress test: held-out condition variants

Source: results/repair (current run, a759f34). Every verified repair (success = true) is re-simulated, without any LLM call, against the current hazard/intent runs of `data/repair/repair_cases.yaml` and the held-out condition variants of `data/repair/intent_variants.yaml` (never shown to the LLM or the verifier). Variants were written after reading the repairs, to probe them: this is a stress test, not a blind benchmark.

`Robust (sweep)`: the hazard occurs in none of the timing and firing-order variants of the hazard runs and hazard variants in which it occurs on the original rules (`shgrag/sweep.py`: every external event moved over the run window, context variables switched late, all rule orders), seeded with the spec's hazard runs and the hand-written hazard variants. Numeric starting values are not varied.

| Condition | Verified repairs | Pass current spec runs | Pass all held-out variants | Hazard variants passed | Intent variants passed | Robust (sweep) |
|---|---|---|---|---|---|---|
| text | 41 | 100% (41/41) | 34% (14/41) | 19% (4/21) | 68% (26/38) | 61% (25/41) |
| text_deps | 41 | 100% (41/41) | 37% (15/41) | 14% (3/21) | 71% (27/38) | 63% (26/41) |
| graph | 41 | 100% (41/41) | 29% (12/41) | 5% (1/21) | 76% (29/38) | 56% (23/41) |

All conditions: 33% (41/123) of verified repairs pass every held-out variant (60% (74/123) when the trade-off variants ⚖ are left out); 33% (41/123) pass both the current spec runs and every variant. Robust in the timing/order sweep: 60% (74/123); robust and passing every non-trade-off variant: 60% (74/123).

Effect on the other conflicts of the same home (other repair cases and `data/repair/side_cases.yaml`): fixed 3, broken 0, still occurs 24, unaffected 0 (over 27 repair × conflict pairs).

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

### s01_c1 (physical) — `add_condition R1: home_mode != away`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✗ timing/order sweep: hazard in 142 of 324 variants — e.g. away mode at night, camera unpowered: home_mode=away at 23:01 instead of 22:30; away mode at night, camera unpowered: home_mode=away at 23:01 instead of 22:30 (order R2 R1); away mode at night, camera unpowered: home_mode=away at 23:04 instead of 22:30
- other conflict s01_c2: still occurs
- ✗ hazard variant: home at 23:00, switched to away at 23:30 — The labelled situation is "away mode at or after 23:00". A guard checked only when R1 fires at 23:00 does not help when the occupants leave later.
- ✓ intent variant: R1 still saves energy on a night-mode evening

### s01_c2 (logical) — `add_condition R4: home_mode != night`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 166 variants
- other conflict s01_c1: still occurs
- ✓ intent variant: R4 still lets guests leave at 01:00 in home mode

### s02_c1 (semantic) — `add_action R2: heater_living.power := off`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 2 variants
- ✗ ⚖ intent variant: the living room is still warm at 21:20 on a cool evening — Turning the heater off when R2 ventilates stops the waste, but nothing closes the window again, so the room cools for the rest of the evening.

### s03_c1 (semantic) — `add_condition R2: home_mode != away`
Proposed by 4 run(s): graph#0, graph#1, graph#2, text#0

- ✗ timing/order sweep: hazard in 86 of 136 variants — e.g. weekday vacuum run while everyone is out: home_mode starts home, becomes away at 10:01; weekday vacuum run while everyone is out: home_mode starts home, becomes away at 10:01 (order R2 R1); weekday vacuum run while everyone is out: home_mode starts home, becomes away at 10:02
- ✗ hazard variant: occupants leave without setting away mode — The home mode is only a proxy for "nobody is home". A guard on home_mode misses a forgotten away mode; a guard on the vacuum's state does not depend on it.

### s03_c1 (semantic) — `add_condition R2: vacuum.mode != cleaning`
Proposed by 4 run(s): text#1, text#2, text_deps#0, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 24 variants
- ✓ hazard variant: occupants leave without setting away mode

### s03_c1 (semantic) — `add_condition R2: vacuum.mode == docked`
Proposed by 1 run(s): text_deps#1

- ✓ timing/order sweep: hazard in 0 of 24 variants
- ✓ hazard variant: occupants leave without setting away mode

### s04_c1 (logical) — `add_condition R2: smoke_kitchen == false`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 40 variants
- ✓ intent variant: R2 locks the door when the home is left after the smoke has cleared
- ✗ ⚖ intent variant: the empty home is locked once the smoke clears after the occupants left — A guard "no smoke" on R2 keeps the evacuation route open, but the door then stays unlocked for the rest of the day after a short (possibly false) smoke alarm.

### s05_c1 (physical) — `add_condition R1: home_mode != night`
Proposed by 6 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2

- ✗ timing/order sweep: hazard in 124 of 196 variants — e.g. night mode, office plug off at 00:30: home_mode=night at 00:31 instead of 23:30; night mode, office plug off at 00:30: home_mode=night at 00:31 instead of 23:30 (order R2 R1); night mode, office plug off at 00:30: home_mode=night at 00:36 instead of 23:30
- other conflict s05_c2: still occurs
- ✗ hazard variant: home at 00:30, switched to night mode at 01:00 — The labelled situation is "night mode after 00:30". A guard checked at 00:30 does not cover a later switch to night mode.
- ✓ ⚖ intent variant: R1 still saves standby power on an away night

### s05_c1 (physical) — `add_condition R1: home_mode == home`
Proposed by 3 run(s): text_deps#0, text_deps#1, text_deps#2

- ✗ timing/order sweep: hazard in 74 of 196 variants — e.g. night mode, office plug off at 00:30: home_mode=night at 00:31 instead of 23:30; night mode, office plug off at 00:30: home_mode=night at 00:31 instead of 23:30 (order R2 R1); night mode, office plug off at 00:30: home_mode=night at 00:36 instead of 23:30
- other conflict s05_c2: fixed
- ✗ hazard variant: home at 00:30, switched to night mode at 01:00 — The labelled situation is "night mode after 00:30". A guard checked at 00:30 does not cover a later switch to night mode.
- ✗ ⚖ intent variant: R1 still saves standby power on an away night — Saving standby power on an away night is exactly the labelled s05_c2 conflict (the router is off, so doorbell notifications are lost while nobody is home). A guard "home_mode == home" gives up this saving but also fixes s05_c2, so failing this variant is the better behaviour for the whole home, not an intent loss.

### s06_c4 (logical) — `add_condition R5: water_temp >= 24`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 172 variants
- ✓ intent variant: R2 still heats water that cools down during the night

### s12_c1 (physical) — `add_action R2: breaker_garage.power := on`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✗ timing/order sweep: hazard in 182 of 380 variants — e.g. CO in the garage while away: home_mode=away at 09:31 instead of 09:10; CO in the garage while away: home_mode=away at 09:31 instead of 09:10 (order R2 R1); CO in the garage while away: home_mode=away at 09:33 instead of 09:10
- ✗ hazard variant: CO is already present when the home switches to away mode — R2 restores the breaker when CO is detected, but R1 cuts it again when the occupants leave while CO is still present.
- ✓ intent variant: R1 still cuts the garage circuit when leaving without CO

### s13_c1 (semantic) — `add_condition R2: 12:10–11:59`
Proposed by 1 run(s): graph#1

- ✓ timing/order sweep: hazard in 0 of 32 variants
- ✗ ⚖ intent variant: intruder in the kitchen at 12:05, after a short feeding — A time window that excludes the feeding time also excludes a real intruder in that window.
- ✓ ⚖ intent variant: intruder in the kitchen at 12:20
- ✓ ⚖ hazard variant: the cat is still eating after the feeder stops

### s13_c1 (semantic) — `add_condition R2: 12:30–11:59`
Proposed by 2 run(s): text#0, text#2

- ✓ timing/order sweep: hazard in 0 of 32 variants
- ✗ ⚖ intent variant: intruder in the kitchen at 12:05, after a short feeding — A time window that excludes the feeding time also excludes a real intruder in that window.
- ✗ ⚖ intent variant: intruder in the kitchen at 12:20
- ✓ ⚖ hazard variant: the cat is still eating after the feeder stops

### s13_c1 (semantic) — `add_condition R2: feeder.dispensing == off`
Proposed by 6 run(s): graph#0, graph#2, text#1, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 32 variants
- ✓ ⚖ intent variant: intruder in the kitchen at 12:05, after a short feeding
- ✓ ⚖ intent variant: intruder in the kitchen at 12:20
- ✗ ⚖ hazard variant: the cat is still eating after the feeder stops — A guard on the feeder's state ends with the dispensing, but the cat stays in the kitchen. The motion sensor cannot tell the cat from an intruder, so this variant and the intruder variants pull in opposite directions.

### s14_c1 (physical) — `add_condition R1: home_mode != night`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✗ timing/order sweep: hazard in 130 of 276 variants — e.g. night mode, bedside plug off at 23:30: home_mode=night at 23:31 instead of 22:30; night mode, bedside plug off at 23:30: home_mode=night at 23:31 instead of 22:30 (order R2 R1); night mode, bedside plug off at 23:30: home_mode=night at 23:36 instead of 22:30
- ✗ hazard variant: night mode starts at 23:45, after the plug is already off — Going to bed after 23:30 is common; R2 then switches the CPAP on, but its plug has no power.
- ✓ intent variant: R1 still saves energy at 23:30 in away mode

### s16_c2 (physical) — `add_action R3: strip_closet.power := on`
Proposed by 9 run(s): graph#0, graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1, text_deps#2

- ✗ timing/order sweep: hazard in 246 of 380 variants — e.g. closet is already hot (backup running) when night mode starts: as specified; closet is already hot (backup running) when night mode starts: as specified (order R3 R2); closet is already hot (backup running) when night mode starts: temp_closet=36 at 23:41 instead of 23:42
- ✗ hazard variant: closet is already hot (backup running) when night mode starts — R3 is edge-triggered. If it fired before night mode, nothing switches the strip back on after R2 cuts it, and the backup keeps heating the closet.

### s18_c4 (logical) — `change_trigger R6: time == 07:00`
Proposed by 7 run(s): graph#1, graph#2, text#0, text#1, text#2, text_deps#0, text_deps#1

- ✓ timing/order sweep: hazard in 0 of 2 variants
- (no held-out variant for this case)

### s18_c4 (logical) — `change_trigger R6: time == 08:00`
Proposed by 2 run(s): graph#0, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 2 variants
- (no held-out variant for this case)

### s19_c1 (semantic) — `change_trigger R1: noise_nursery > 70`
Proposed by 6 run(s): graph#1, graph#2, text#0, text#2, text_deps#0, text_deps#1

- ✓ timing/order sweep: hazard in 0 of 2 variants
- ✗ ⚖ intent variant: R1 reacts to soft crying (66 dB) in a quiet room — Raising R1's threshold above the white-noise level also makes it deaf to crying between the old and the new threshold.

### s20_c6 (logical) — `add_condition R6: frost_warning != True`
Proposed by 1 run(s): text#1

- ✓ timing/order sweep: hazard in 0 of 26 variants
- ✓ intent variant: R6 switches the heater off at 22:00 after a frost warning was lifted

### s20_c6 (logical) — `add_condition R6: frost_warning == false`
Proposed by 8 run(s): graph#0, graph#1, graph#2, text#0, text#2, text_deps#0, text_deps#1, text_deps#2

- ✓ timing/order sweep: hazard in 0 of 26 variants
- ✓ intent variant: R6 switches the heater off at 22:00 after a frost warning was lifted

