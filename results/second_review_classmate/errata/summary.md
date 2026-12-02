# Second-annotator review

75 of 75 items labelled (see PROVENANCE.md for how). Compared with the author's labels (errata): label agreement 94.7%, Cohen's κ = 0.87

Type agreement where both say conflict: 100.0%. Disagreements: 4.

| Selection reason | Items | Agree |
|---|---|---|
| contested | 21 | 21 |
| control | 10 | 10 |
| errata | 2 | 2 |
| hard | 36 | 36 |
| scan | 25 | 21 |

## How the disagreements were resolved

Decisions: author label kept 1, second annotator's label taken 3, new label agreed in discussion 0, still open 0. Labels changed: 3.

- **Q017** (t05_mode_chain R1 R5; scan): author conflict/logical, second clean → final clean. No rule of this home reacts to home mode: the camera keeps recording and the thermostat stays at 16 C, so motion in the empty home only leaves a wrong mode label. Adjudicated home conflict removed. Decided by the author on 2026-12-02, who accepted the proposals Claude Code prepared after a simulator check. The second annotator reviewed and agreed with the decision (2026-12-02).
- **Q020** (t07_driveway R1 R3; scan): author clean, second conflict/semantic → final conflict/semantic. Simulated: evening motion in home mode keeps the PIR stuck on (hot floodlight housing), so an intruder in night mode before 23:00 does not start recording; without the earlier motion R3 records. Added as a home conflict (added_by: second_review). Decided by the author on 2026-12-02, who accepted the proposals Claude Code prepared after a simulator check. The second annotator reviewed and agreed with the decision (2026-12-02).
- **Q036** (s11_thermostat_schedule R1 R3; scan): author clean, second conflict/semantic → final clean. The overshoot from a 23 C setpoint to above 24 C only follows from the model's unbounded heating effect; a real thermostat stops heating at its setpoint. Decided by the author on 2026-12-02, who accepted the proposals Claude Code prepared after a simulator check. The second annotator reviewed and agreed with the decision (2026-12-02).
- **Q050** (t06_bedroom_ventilation R3 R4; scan): author conflict/logical, second clean → final clean. Closing the window does not raise CO2; R4 reopens only when the occupants raise CO2, which is its purpose. The TRV side effect is the separate R2+R4 conflict. Adjudicated home conflict removed. Decided by the author on 2026-12-02, who accepted the proposals Claude Code prepared after a simulator check. The second annotator reviewed and agreed with the decision (2026-12-02).
