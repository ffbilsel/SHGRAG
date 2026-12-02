# Proposed decisions for the 4 disagreements (not applied)

The second label set was prepared with Claude's help and with the author's labels visible (see
`../PROVENANCE.md`), so its agreement is an upper bound. The proposals below were written by Claude Code
after a simulator check. **They are suggestions only.** The final label, `decision` and `reason` in
`disagreements.csv` are the author's to fill (`docs/ai_usage.md`: no model output is used as a label).
Each proposal rests on the written execution semantics (`docs/conflict_definitions.md`).

| Item | Rule set | Author | Second | Proposal | Why |
|---|---|---|---|---|---|
| Q020 | t07 R1+R3 | clean (scan, rejected) | conflict / semantic | **second**: conflict, semantic | Simulated: motion in home mode at 20:00 turns the floodlight on, its hot housing keeps `motion_drive` true, and an intruder in night mode at 22:30 does not start the camera (no trigger edge). Control: without the earlier motion, R3 records. The author's note assumed the first motion happened while armed. Situation: "evening motion in home mode, then night or away mode before 23:00"; outcome: "an intruder before 23:00 is not recorded". The hazard needs R1 and R3 and is not t07_c1 (R1+R2). |
| Q050 | t06 R3+R4 | conflict (home conflict, adjudication) | clean | **second**: clean | Simulated: closing the window at 07:30 does not raise CO2 (the home has no "closed → CO2 rises" effect). R4 reopens the window only when the occupants raise CO2 above 1000 ppm, which is R4's purpose (a designed reaction; compare `t06_c3`). The TRV side effect is already the separate home conflict R2+R4. |
| Q036 | s11 R1+R3 | clean (scan, rejected) | conflict / semantic | **author**: clean | The second label needs the room to overshoot from a 23 °C setpoint to above 24 °C. The model's "heating raises the temperature" dependency has no setpoint bound, but a real thermostat stops heating at its setpoint. The disagreement comes from the abstraction, not from the rules. Optional: state the bound in the dependency description. |
| Q017 | t05 R1+R5 | conflict (home conflict, adjudication) | clean | **open, slight lean to second** | Motion between 06:00 and 10:00 in an empty home (pet or intruder) makes R5 set home mode. No rule of this home reacts to home mode: the camera keeps recording and the thermostat stays at 16 °C, so the only effect is a wrong mode label, which R1 does not correct (its trigger is already true). Whether a wrong mode with no consequence in this home is "clearly unintended" is a judgement call. Both annotators were unsure (second: confidence 1). |

Simulation commands: see the session log of 2026-12-02. They use `shgrag.simulate.Simulator` on the scoped rules with the
events described above.

If the proposals are accepted:
- Q020: add a `home_conflicts` entry to `data/test_scenarios/t07_driveway.yaml`. Scan GT is not a frozen case label; record it with `added_by: second_review`.
- Q050 (and Q017 if changed): remove or annotate the adjudicated home conflict in the scenario file.
- Then re-run `scan-report` for the scan scores.
