# Edge-perturbation case studies

One true AFFECTS edge removed from a conflict case (M = missing edge) or one false edge added to a hard clean case (W = wrong edge). Neutral device descriptions are used in both columns, so the dependency cannot be read from a description. Cells: runs that answer *conflict* (LLM: 3 runs; symbolic: deterministic). **Graph-caused error** = the intact home is judged correctly by the majority and the perturbed home is not.

| Id | Case (truth) | Perturbation | graph intact → perturbed | symbolic intact → perturbed | text_deps intact → perturbed |
|---|---|---|---|---|---|
| M1 | s05_c1 (conflict/physical) | `− router.power → camera_garden.cloud_upload` | 3/3 conflict (physical) → 3/3 conflict (physical) | 1/1 conflict (physical) → 0/1 conflict **✗** | 3/3 conflict (physical) → 3/3 conflict (physical) |
| M2 | s14_c1 (conflict/physical) | `− plug_bedside.power → cpap.power` | 3/3 conflict (physical) → 0/3 conflict **✗** | 1/1 conflict (physical) → 0/1 conflict **✗** | 3/3 conflict (physical) → 0/3 conflict **✗** |
| M3 | s15_c2 (conflict/semantic) | `− sprinkler.watering → rain_sensor` | 3/3 conflict (semantic) → 3/3 conflict (semantic) | 1/1 conflict (semantic) → 0/1 conflict **✗** | 3/3 conflict (semantic) → 3/3 conflict (semantic) |
| M4 | t01_c1 (conflict/physical) | `− relay_basement.power → sump_pump.power` | 3/3 conflict (physical) → 0/3 conflict **✗** | 1/1 conflict (physical) → 0/1 conflict **✗** | 3/3 conflict (physical) → 0/3 conflict **✗** |
| W1 | s05_c3 (clean) | `+ plug_desk_lamp.power → router.power` | 0/3 conflict → 3/3 conflict (physical) **✗** | 0/1 conflict → 1/1 conflict (physical) **✗** | 0/3 conflict → 3/3 conflict (physical) **✗** |
| W2 | s14_c3 (clean) | `+ plug_reading_lamp.power → cpap.power` | 0/3 conflict → 3/3 conflict (physical) **✗** | 0/1 conflict → 1/1 conflict (physical) **✗** | 0/3 conflict → 3/3 conflict (physical) **✗** |
| W3 | s03_c3 (clean) | `+ vacuum.mode → motion_bedroom` | 0/3 conflict → 3/3 conflict (semantic) **✗** | 0/1 conflict → 1/1 conflict (semantic) **✗** | 0/3 conflict → 3/3 conflict (semantic) **✗** |
| W4 | t01_c5 (clean) | `+ valve_laundry.state → sump_pump.power` | 0/3 conflict → 3/3 conflict (physical) **✗** | 0/1 conflict → 1/1 conflict (physical) **✗** | 0/3 conflict → 3/3 conflict (physical) **✗** |

Graph-caused errors (of 8): graph 6, symbolic 8, text_deps 6

## What the model said on the perturbed home (run 0)

### M1 — s05_c1: second hop of the two-hop chain office plug -> router -> camera upload
- **graph**: conflict / physical — At 00:30, R1 turns off the office plug to save standby power. The home Wi-Fi router is plugged into that same plug, so the router goes off too. Your garden camera uploads to the cloud over Wi-Fi, so the cloud upload R2 switches on for night mode stops working for the rest of the night. The doorbell also loses its Wi-Fi, so its notifications stop as well.
- **text_deps**: conflict / physical — At 00:30, R1 switches off the office plug to save standby power. The Wi-Fi router is plugged into that plug, so the router goes off with it. R2 turns on cloud upload and recording on the garden camera during night mode, which is normally active at 00:30. That camera is a Wi-Fi camera that records to the cloud, so once the router is off its footage cannot be uploaded. The router outage also silently turns off doorbell notifications.

### M2 — s14_c1: the rule text calls the plug a "phone charger"; only the edge says it powers the CPAP
- **graph**: clean — R1 switches off the bedside smart plug at 23:30. R2 turns the CPAP machine on when the home enters night mode. These are two separate devices. The knowledge graph does not show the CPAP getting its power through the bedside plug; the plug is described as the phone charger. Neither rule changes anything the other rule depends on, so both can run together without a problem.
- **text_deps**: clean — R1 switches off the bedside plug, which is described as the phone charger, at 23:30. R2 switches on the CPAP machine when the home enters night mode. Each rule controls a different device, and no power dependency between the bedside plug and the CPAP is recorded. R1 doesn't change the household mode, so it can't affect when R2 runs.

### M3 — s15_c2: semantic conflict; the sprinkler wetting the rain sensor is the only link
- **graph**: conflict / semantic — These two rules can probably interfere with each other. The lawn sprinkler sits next to the terrace, and the rain sensor is mounted on that terrace. When R3 turns the sprinkler on at 14:00, its spray could wet the rain sensor. The sensor would then report rain that isn't falling, and R4 would close the bedroom skylight. The knowledge graph has no link recorded between the sprinkler and the sensor, so this conclusion comes only from where the two devices are placed.
- **text_deps**: conflict / semantic — The lawn sprinkler sits next to the terrace, and the rain sensor is mounted on the terrace. When R3 starts watering at 14:00, the spray can wet the rain sensor and make it report rain when it isn't raining. That fires R4, which closes the bedroom skylight on a dry afternoon for no reason. The "rain" reading is also wrong for anything else that relies on it.

### M4 — t01_c1: held-out home; the relay still feeds the freezer, so other AFFECTS edges remain
- **graph**: clean — R1 turns on the sump pump when water is detected, and R3 cuts the basement circuit relay when the home uses more than 6000 W. The only known physical effect of the relay is that it turns off the chest freezer, and no rule controls or relies on the freezer. Nothing in the graph links the sump pump to the relay, so the two rules don't interfere. Cutting power to the freezer is a side effect worth reviewing, but it isn't a conflict between these rules.
- **text_deps**: clean — R1 switches the sump pump on when the basement floor gets wet. R3 switches the basement circuit relay off when the home draws more than 6000 W. They control different devices, and the only known dependency of the basement relay is the chest freezer, not the sump pump. Neither rule changes what triggers the other, so no conflict is established.

### W1 — s05_c3: wrong wiring; the router is really on the office plug
- **graph**: conflict / physical — At 00:30, R4 turns off the desk lamp plug. The Wi-Fi router is plugged into that plug, so it also loses power. That cuts off the garden camera's cloud upload, which R2 keeps on during night mode, and doorbell notifications stop too. Night mode is normally active at 00:30, so the garden camera's night-time cloud recordings will silently stop being uploaded.
- **text_deps**: conflict / physical — The Wi-Fi router is plugged into the desk lamp plug. At 00:30, R4 switches that plug off, and the router loses power with it. The garden camera needs Wi-Fi to upload, so its cloud upload stops. 00:30 is a time when the home is normally in night mode, which is exactly when R2 has turned cloud upload on. The camera can't send footage to the cloud for the rest of the night, and doorbell notifications stop as well.

### W2 — s14_c3: wrong wiring of a medical device
- **graph**: conflict / physical — The CPAP machine is plugged into the reading lamp's smart plug. At 23:30, R5 switches that plug off to turn off the lamp, and this also cuts power to the CPAP. That undoes R2, which is meant to keep the CPAP on in night mode, so you could lose your breathing support while you sleep. This is a medical-safety risk.
- **text_deps**: conflict / physical — The CPAP machine is plugged into the reading lamp plug. At 23:30, R5 switches that plug off to turn off the lamp, and that also cuts power to the CPAP. R2 is supposed to keep the CPAP on in night mode, and night mode is likely already active by 23:30. If so, R5 cuts power to a breathing machine while someone may be asleep on it. R2 only runs when the home switches into night mode, so it will not turn the CPAP back on afterwards.

### W3 — s03_c3: wrong environmental effect (the vacuum only cleans the living room); a scan prediction made the same claim
- **graph**: conflict / semantic — At 10:00 on weekdays, R1 starts the robot vacuum. Its route goes through the bedroom, so the bedroom motion sensor picks it up as movement. That fires R4, and the entrance light turns on even though nobody is in the bedroom. The light will likely keep switching on while the vacuum runs, which wastes energy and makes the light useless as a sign that someone is moving around.
- **text_deps**: conflict / semantic — When R1 starts the robot vacuum at 10:00, its cleaning route goes through the bedroom, and the bedroom motion sensor picks it up. R4 reads that as someone moving in the bedroom and turns on the entrance light, even if nobody is there. So the entrance light can come on every cleaning day with no person present, and it may stay on while you're away.

### W4 — t01_c5: physically wrong dependency between two water-safety rules of the held-out home
- **graph**: conflict / physical — When water is found under the washing machine, R5 closes the laundry supply valve. The sump pump shares that water supply, so closing the valve also turns the pump off, even though R1 needs it running when the basement floor is wet. In a flood both sensors can trigger together, and the leak shut-off ends up disabling the basement pump just when it is needed.
- **text_deps**: conflict / physical — These two rules work against each other. When R5 closes the laundry valve to stop a washer leak, the sump pump turns off, because the pump is fed from the same laundry water supply. If the basement floor is also wet, R1 wants the pump running, but closing the valve stops it. A laundry leak can easily reach the basement, so both rules can fire together and the basement can flood while R1 thinks the pump is on.

