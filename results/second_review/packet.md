# Second-annotator review packet

Thank you for reviewing. For each item, decide whether the listed rules **can conflict in this home**, using only the home description and its rules. Please do not look at any other project material (results, report, repository) before you have filled in every item.

**Labelling guidelines** (the same ones the author used; examples are left out because some of them are items of this packet):
- A rule set is a **conflict** if the rules can produce an unsafe, contradictory or clearly unintended outcome when they are active together in this home, in a situation that can really occur (times, modes, thresholds).
- **logical**: the rules issue incompatible actions on the same device state, and a realistic situation exists in which both fire. Opposite actions at non-overlapping times, or under mutually exclusive conditions or thresholds, are clean.
- **semantic**: an action of one rule changes an environment or context variable, which makes another rule fire unexpectedly or keeps it from firing. An effect on a different room or variable is clean; so is a designed feedback loop (a rule that reacts to exactly the effect it is meant to handle).
- **physical** (dependency): an action of one rule affects another device through a dependency that is not stated in the rule (power, network, water, wiring). Switching off something that powers an unrelated device is clean.
- When several types apply, give the most safety-relevant mechanism.

**How the rules run** (assume this when you judge an item):
- A rule with a time trigger fires once at that clock time. A rule with an event or state trigger fires once when its trigger *becomes* true (e.g. motion goes from no to yes), not repeatedly while it stays true.
- A rule's conditions are checked against the current state at the moment it fires.
- Device states and variables keep their value until a rule, an event or a dependency changes them.
- A listed dependency holds for as long as its source is in the stated state (e.g. while the plug is off, the camera has no power). Its effect is applied before any rule reacts to it, so rules see the result in the same step.
- Gradual effects (heating, humidity, light level) change the variable over minutes, not instantly.
- Rules that fire at the same moment have no guaranteed order. If the outcome depends on the order, count the bad order as possible.

For each item fill one row of `answers.csv`: `label` (conflict / clean), `type` (logical / semantic / physical, empty if clean), `situation` and `undesired_outcome` (one sentence each, for conflicts), `confidence` (1 = unsure, 2 = fairly sure, 3 = sure) and optional `notes`.

## Homes

### H01: City apartment

Two-room apartment with a smart lock, a plug-powered hallway camera and a lamp.

#### Devices
- lock_front: smart_lock in the hallway - Front door smart lock. States: lock (locked, unlocked).
- plug_hall: smart_plug in the hallway - Smart plug in the hallway socket. States: power (on, off).
- camera_hall: camera in the hallway - Indoor security camera facing the front door. States: power (on, off); recording (on, off).
- lamp_living: light in the living_room - Floor lamp in the living room. States: power (on, off).

#### Environment and context variables
- home_mode: categorical variable in the home - Household mode set by the alarm panel. Values: home, away, night.
- motion_hall: boolean variable in the hallway - Hallway motion sensor reading.

#### Known dependencies and effects in this home
- When plug_hall.power is off, camera_hall.power becomes off. [physical] (The hallway camera is powered through the hallway smart plug)

#### All rules of this home

```
R1: "At 23:00 turn off the hallway smart plug to save energy."
  trigger: time == 23:00
  conditions: none
  actions: plug_hall.power := off
R2: "When the home is set to away mode, start recording on the hallway camera."
  trigger: home_mode == away
  conditions: none
  actions: camera_hall.recording := on
R3: "When the home switches to night mode, lock the front door."
  trigger: home_mode == night
  conditions: none
  actions: lock_front.lock := locked
R4: "When motion is detected in the hallway between 22:00 and 06:00, unlock the front door so guests can leave."
  trigger: motion_hall == True
  conditions: time in [22:00, 06:00]
  actions: lock_front.lock := unlocked
R5: "At 23:00 turn off the living room lamp."
  trigger: time == 23:00
  conditions: none
  actions: lamp_living.power := off
```

### H02: Family house

Space heater, ventilation and windows across bedroom and living room.

#### Devices
- heater_living: space_heater in the living_room - Electric space heater. States: power (on, off).
- heater_bedroom: space_heater in the bedroom - Electric space heater. States: power (on, off).
- vent_living: ventilation_fan in the living_room - Ceiling ventilation fan. States: power (on, off).
- window_living: window_actuator in the living_room - Motorised window opener. States: position (open, closed).

#### Environment and context variables
- temp_living: numeric variable in the living_room - Living room temperature (C).
- temp_bedroom: numeric variable in the bedroom - Bedroom temperature (C).
- home_mode: categorical variable in the living_room - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When heater_living.power is on, temp_living increases. [environmental] (The heater warms the living room)
- When heater_bedroom.power is on, temp_bedroom increases. [environmental] (The heater warms the bedroom)
- When window_living.position is open, temp_living decreases. [environmental] (An open window lets cold outdoor air in during the heating season)

#### All rules of this home

```
R1: "At 18:00 turn on the living room heater."
  trigger: time == 18:00
  conditions: none
  actions: heater_living.power := on
R2: "When the living room temperature rises above 26 C, turn on the ventilation fan and open the window."
  trigger: temp_living > 26
  conditions: none
  actions: vent_living.power := on; window_living.position := open
R3: "At 21:00 turn on the bedroom heater."
  trigger: time == 21:00
  conditions: none
  actions: heater_bedroom.power := on
R4: "When the living room temperature drops below 19 C, turn on the living room heater."
  trigger: temp_living < 19
  conditions: none
  actions: heater_living.power := on
R5: "At 18:00, if the home is in away mode, turn off the living room heater."
  trigger: time == 18:00
  conditions: home_mode == away
  actions: heater_living.power := off
```

### H03: Suburban house

Robot vacuum cleaning the ground floor while presence routines control lock and alarm.

#### Devices
- vacuum: robot_vacuum in the living_room - Robot vacuum with docking station. States: mode (cleaning, docked).
- lock_entrance: smart_lock in the entrance - Entrance door smart lock. States: lock (locked, unlocked).
- alarm: alarm_siren in the entrance - Indoor siren. States: siren (on, off).
- light_entrance: light in the entrance - Entrance ceiling light. States: power (on, off).

#### Environment and context variables
- motion_living: boolean variable in the living_room - Living room PIR motion sensor.
- motion_bedroom: boolean variable in the bedroom - Bedroom PIR motion sensor.
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When vacuum.mode is cleaning, motion_living becomes true. [environmental] (The moving vacuum is detected by the living room motion sensor)

#### All rules of this home

```
R1: "At 10:00 on weekdays start the robot vacuum."
  trigger: time == 10:00
  conditions: none
  actions: vacuum.mode := cleaning
R2: "When motion is detected in the living room, unlock the entrance door (someone is home)."
  trigger: motion_living == True
  conditions: none
  actions: lock_entrance.lock := unlocked
R3: "When motion is detected in the living room while the home is in away mode, sound the alarm."
  trigger: motion_living == True
  conditions: home_mode == away
  actions: alarm.siren := on
R4: "When motion is detected in the bedroom, turn on the entrance light."
  trigger: motion_bedroom == True
  conditions: none
  actions: light_entrance.power := on
```

### H04: Two-bedroom flat

The Wi-Fi router sits on a smart plug; cloud cameras and the doorbell depend on the network.

#### Devices
- plug_office: smart_plug in the office - Smart plug under the desk. States: power (on, off).
- router: wifi_router in the office - Home Wi-Fi router. States: power (on, off).
- camera_garden: camera in the garden - Outdoor Wi-Fi camera with cloud recording. States: cloud_upload (on, off); recording (on, off).
- doorbell: video_doorbell in the entrance - Wi-Fi video doorbell. States: notifications (on, off).
- monitor_office: monitor in the office - Desk monitor. States: power (on, off).
- plug_desk_lamp: smart_plug in the office - Smart plug for the desk lamp. States: power (on, off).

#### Environment and context variables
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When plug_office.power is off, router.power becomes off. [physical] (The router is plugged into the office smart plug)
- When router.power is off, camera_garden.cloud_upload becomes off. [physical] (The garden camera uploads recordings over Wi-Fi)
- When router.power is off, doorbell.notifications becomes off. [physical] (Doorbell notifications are delivered over Wi-Fi)

#### All rules of this home

```
R1: "At 00:30 turn off the office plug (standby power saving)."
  trigger: time == 00:30
  conditions: none
  actions: plug_office.power := off
R2: "When the home is in night mode, enable cloud upload on the garden camera."
  trigger: home_mode == night
  conditions: none
  actions: camera_garden.cloud_upload := on; camera_garden.recording := on
R3: "When the home switches to away mode, enable doorbell notifications."
  trigger: home_mode == away
  conditions: none
  actions: doorbell.notifications := on
R4: "At 00:30 turn off the desk lamp plug."
  trigger: time == 00:30
  conditions: none
  actions: plug_desk_lamp.power := off
```

### H05: Studio flat

An aquarium pump and heater share a power strip that energy-saving routines switch off.

#### Devices
- strip_living: smart_power_strip in the living_room - Smart power strip behind the TV cabinet. States: power (on, off).
- aquarium_pump: water_pump in the living_room - Aquarium filter and oxygen pump. States: power (on, off).
- aquarium_heater: water_heater in the living_room - Aquarium water heater. States: power (on, off).
- tv: television in the living_room - Smart TV. States: power (on, off).
- plug_tv: smart_plug in the living_room - Smart plug next to the TV. States: power (on, off).

#### Environment and context variables
- water_temp: numeric variable in the living_room - Aquarium water temperature (C).
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When strip_living.power is off, aquarium_pump.power becomes off. [physical] (The aquarium pump is plugged into the living room power strip)
- When strip_living.power is off, aquarium_heater.power becomes off. [physical] (The aquarium heater is plugged into the living room power strip)
- When plug_tv.power is off, tv.power becomes off. [physical] (The TV is plugged into the TV smart plug)
- When aquarium_heater.power is on, water_temp increases. [environmental] (The heater warms the aquarium water)

#### All rules of this home

```
R1: "When the home switches to night mode, turn off the living room power strip to eliminate standby consumption."
  trigger: home_mode == night
  conditions: none
  actions: strip_living.power := off
R2: "When the aquarium water temperature falls below 24 C, turn on the aquarium heater."
  trigger: water_temp < 24
  conditions: none
  actions: aquarium_heater.power := on
R3: "When the home switches to night mode, turn off the TV plug."
  trigger: home_mode == night
  conditions: none
  actions: plug_tv.power := off
R4: "When the aquarium water temperature rises above 28 C, turn off the aquarium heater."
  trigger: water_temp > 28
  conditions: none
  actions: aquarium_heater.power := off
R5: "When the home switches to night mode, turn off the aquarium heater to keep the room quiet."
  trigger: home_mode == night
  conditions: none
  actions: aquarium_heater.power := off
```

### H06: Detached house

Main water valve closes on leaks or when away; garden irrigation and washing machine depend on water supply.

#### Devices
- valve_main: water_valve in the utility_room - Motorised main water shut-off valve. States: state (open, closed).
- irrigation: irrigation_controller in the garden - Garden sprinkler controller. States: watering (on, off); flow (on, off).
- washer: washing_machine in the utility_room - Connected washing machine. States: program (running, idle).
- valve_garden: water_valve in the garden - Separate valve on the outdoor tap line. States: state (open, closed).

#### Environment and context variables
- leak_utility: boolean variable in the utility_room - Leak sensor under the washing machine.
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.
- soil_moisture: numeric variable in the garden - Garden soil moisture (%).

#### Known dependencies and effects in this home
- When valve_main.state is closed, irrigation.flow becomes off. [physical] (The irrigation line is supplied through the main water valve)
- When irrigation.watering is on, soil_moisture increases. [environmental] (Watering raises soil moisture)

#### All rules of this home

```
R1: "When the home switches to away mode, close the main water valve."
  trigger: home_mode == away
  conditions: none
  actions: valve_main.state := closed
R2: "At 06:00 every day start watering the garden."
  trigger: time == 06:00
  conditions: none
  actions: irrigation.watering := on; irrigation.flow := on
R3: "When a leak is detected in the utility room, close the main water valve."
  trigger: leak_utility == True
  conditions: none
  actions: valve_main.state := closed
R4: "When the soil moisture is above 60 %, stop watering."
  trigger: soil_moisture > 60
  conditions: none
  actions: irrigation.watering := off
R5: "When the home switches to away mode, close the outdoor tap valve."
  trigger: home_mode == away
  conditions: none
  actions: valve_garden.state := closed
```

### H07: Townhouse

Daylight-driven blinds and lights in the living room and study.

#### Devices
- blinds_living: motorised_blinds in the living_room - Living room roller blinds. States: position (open, closed).
- lights_living: light in the living_room - Living room ceiling lights. States: power (on, off).
- lights_study: light in the study - Study desk light. States: power (on, off).
- blinds_study: motorised_blinds in the study - Study blinds. States: position (open, closed).

#### Environment and context variables
- lux_living: numeric variable in the living_room - Living room illuminance (lux).
- lux_study: numeric variable in the study - Study illuminance (lux).

#### Known dependencies and effects in this home
- When blinds_living.position is closed, lux_living decreases. [environmental] (Closed blinds block daylight)
- When lights_living.power is on, lux_living increases. [environmental] (Ceiling lights raise the illuminance measured by the sensor)
- When blinds_study.position is closed, lux_study decreases. [environmental] (Closed blinds darken the study)

#### All rules of this home

```
R1: "When the living room is brighter than 800 lux, close the blinds to reduce glare."
  trigger: lux_living > 800
  conditions: none
  actions: blinds_living.position := closed
R2: "When the living room is darker than 150 lux, turn on the ceiling lights."
  trigger: lux_living < 150
  conditions: none
  actions: lights_living.power := on
R3: "At 07:30 open the living room blinds."
  trigger: time == 07:30
  conditions: none
  actions: blinds_living.position := open
R4: "At 22:00 close the living room blinds."
  trigger: time == 22:00
  conditions: none
  actions: blinds_living.position := closed
R5: "When the study is darker than 150 lux, turn on the study desk light."
  trigger: lux_study < 150
  conditions: none
  actions: lights_study.power := on
```

### H08: Ground-floor flat

Humidity control in nursery and bathroom.

#### Devices
- humidifier_nursery: humidifier in the nursery - Ultrasonic humidifier. States: power (on, off).
- dehumidifier_nursery: dehumidifier in the nursery - Compressor dehumidifier. States: power (on, off).
- fan_bath: extractor_fan in the bathroom - Bathroom extractor fan. States: power (on, off).
- towel_heater: towel_rail in the bathroom - Electric towel rail. States: power (on, off).

#### Environment and context variables
- humidity_nursery: numeric variable in the nursery - Nursery relative humidity (%).
- humidity_bath: numeric variable in the bathroom - Bathroom relative humidity (%).

#### Known dependencies and effects in this home
- When humidifier_nursery.power is on, humidity_nursery increases. [environmental] (The humidifier adds moisture to the nursery)
- When dehumidifier_nursery.power is on, humidity_nursery decreases. [environmental] (The dehumidifier removes moisture from the nursery)
- When fan_bath.power is on, humidity_bath decreases. [environmental] (The fan extracts humid air)

#### All rules of this home

```
R1: "At 20:00 turn on the nursery humidifier for the baby's sleep."
  trigger: time == 20:00
  conditions: none
  actions: humidifier_nursery.power := on
R2: "When nursery humidity exceeds 55 %, turn on the dehumidifier to prevent mould."
  trigger: humidity_nursery > 55
  conditions: none
  actions: dehumidifier_nursery.power := on
R3: "When bathroom humidity exceeds 70 %, turn on the extractor fan."
  trigger: humidity_bath > 70
  conditions: none
  actions: fan_bath.power := on
R4: "When bathroom humidity drops below 50 %, turn off the extractor fan."
  trigger: humidity_bath < 50
  conditions: none
  actions: fan_bath.power := off
R5: "At 20:00 turn off the nursery dehumidifier because it is too loud for sleep."
  trigger: time == 20:00
  conditions: none
  actions: dehumidifier_nursery.power := off
```

### H09: Rented flat

Smart bulbs in the bedroom are wired behind a smart relay wall switch.

#### Devices
- switch_bedroom: smart_wall_switch in the bedroom - In-wall smart relay switch. States: power (on, off).
- bulb_bedroom: smart_bulb in the bedroom - Colour smart bulb. States: power (on, off); brightness.
- bulb_corridor: smart_bulb in the corridor - Corridor smart bulb. States: power (on, off).
- switch_corridor: smart_wall_switch in the corridor - Corridor smart switch. States: power (on, off).

#### Environment and context variables
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.
- alarm_clock: boolean variable in the bedroom - Phone wake-up alarm event.

#### Known dependencies and effects in this home
- When switch_bedroom.power is off, bulb_bedroom.power becomes off. [physical] (The bedroom bulb is wired behind the bedroom wall switch relay)
- When switch_corridor.power is off, bulb_corridor.power becomes off. [physical] (The corridor bulb is wired behind the corridor switch relay)

#### All rules of this home

```
R1: "When the home switches to night mode, turn off the bedroom wall switch."
  trigger: home_mode == night
  conditions: none
  actions: switch_bedroom.power := off
R2: "When the wake-up alarm rings, fade in the bedroom bulb to 60 % brightness."
  trigger: alarm_clock == True
  conditions: none
  actions: bulb_bedroom.power := on; bulb_bedroom.brightness := 60
R3: "When the home switches to night mode, turn off the corridor bulb."
  trigger: home_mode == night
  conditions: none
  actions: bulb_corridor.power := off
R4: "At 06:30 turn on the corridor bulb."
  trigger: time == 06:30
  conditions: none
  actions: bulb_corridor.power := on
```

### H10: Shared flat

Two flatmates created thermostat and AC routines independently.

#### Devices
- thermostat: thermostat in the living_room - Central heating thermostat. States: setpoint; mode (heat, eco, off).
- ac_living: air_conditioner in the living_room - Split air conditioner. States: mode (cool, heat, off).

#### Environment and context variables
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.
- temp_living: numeric variable in the living_room - Living room temperature (C).

#### Known dependencies and effects in this home
- When ac_living.mode is cool, temp_living decreases. [environmental] (Cooling lowers the room temperature)
- When thermostat.mode is heat, temp_living increases. [environmental] (Radiator heating raises the room temperature)

#### All rules of this home

```
R1: "At 18:00 set the thermostat to 23 C."
  trigger: time == 18:00
  conditions: none
  actions: thermostat.setpoint := 23; thermostat.mode := heat
R2: "When someone arrives home between 17:00 and 19:00, set the thermostat to 19 C (eco)."
  trigger: home_mode == home
  conditions: time in [17:00, 19:00]
  actions: thermostat.setpoint := 19; thermostat.mode := eco
R3: "When the living room is warmer than 24 C, switch the air conditioner to cooling."
  trigger: temp_living > 24
  conditions: none
  actions: ac_living.mode := cool
R4: "When the living room is colder than 20 C, set the thermostat to heat."
  trigger: temp_living < 20
  conditions: none
  actions: thermostat.mode := heat
R5: "At 08:00 set the thermostat to eco mode."
  trigger: time == 08:00
  conditions: none
  actions: thermostat.mode := eco
```

### H11: Semi-detached house

EV charger, garage door, and a garage ventilation fan on a shared circuit.

#### Devices
- garage_door: garage_door_opener in the garage - Motorised garage door. States: position (open, closed).
- ev_charger: ev_charger in the garage - Wall-box EV charger. States: charging (on, off).
- breaker_garage: smart_breaker in the garage - Smart circuit breaker for the garage circuit. States: power (on, off).
- fan_garage: ventilation_fan in the garage - Garage exhaust fan. States: power (on, off).
- light_garage: light in the garage - Garage ceiling light. States: power (on, off).

#### Environment and context variables
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.
- co_garage: boolean variable in the garage - Garage carbon monoxide detector.
- car_present: boolean variable in the garage - Car presence sensor.

#### Known dependencies and effects in this home
- When breaker_garage.power is off, ev_charger.charging becomes off. [physical] (The EV charger is on the garage circuit)
- When breaker_garage.power is off, fan_garage.power becomes off. [physical] (The exhaust fan is on the garage circuit)

#### All rules of this home

```
R1: "When the home switches to away mode, switch off the garage circuit breaker."
  trigger: home_mode == away
  conditions: none
  actions: breaker_garage.power := off
R2: "When carbon monoxide is detected in the garage, turn on the exhaust fan and open the garage door."
  trigger: co_garage == True
  conditions: none
  actions: fan_garage.power := on; garage_door.position := open
R3: "When the home switches to away mode, close the garage door."
  trigger: home_mode == away
  conditions: none
  actions: garage_door.position := closed
R4: "When the car is parked in the garage, start EV charging."
  trigger: car_present == True
  conditions: none
  actions: ev_charger.charging := on
R5: "When the car is parked in the garage, turn on the garage light."
  trigger: car_present == True
  conditions: none
  actions: light_garage.power := on
```

### H12: Loft apartment

Automatic pet feeder and litter box interact with motion-based security while the owner is away.

#### Devices
- feeder: pet_feeder in the kitchen - Automatic cat feeder. States: dispensing (on, off).
- alarm: alarm_siren in the living_room - Indoor siren. States: siren (on, off).
- camera_kitchen: camera in the kitchen - Kitchen camera. States: recording (on, off).
- litter_box: self_cleaning_litter_box in the bathroom - Self-cleaning litter box. States: cleaning (on, off).

#### Environment and context variables
- motion_kitchen: boolean variable in the kitchen - Kitchen motion sensor.
- motion_living: boolean variable in the living_room - Living room motion sensor.
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When feeder.dispensing is on, motion_kitchen becomes true. [environmental] (The cat runs to the feeder when food is dispensed, triggering the kitchen motion sensor)

#### All rules of this home

```
R1: "At 12:00 dispense food for the cat."
  trigger: time == 12:00
  conditions: none
  actions: feeder.dispensing := on
R2: "When motion is detected in the kitchen while the home is in away mode, sound the alarm."
  trigger: motion_kitchen == True
  conditions: home_mode == away
  actions: alarm.siren := on
R3: "When motion is detected in the kitchen, start recording on the kitchen camera."
  trigger: motion_kitchen == True
  conditions: none
  actions: camera_kitchen.recording := on
R4: "At 12:00 start the litter box cleaning cycle."
  trigger: time == 12:00
  conditions: none
  actions: litter_box.cleaning := on
R5: "When motion is detected in the living room while the home is in away mode, sound the alarm."
  trigger: motion_living == True
  conditions: home_mode == away
  actions: alarm.siren := on
R6: "When motion is detected in the kitchen while the home is in home mode, stop recording on the kitchen camera for privacy."
  trigger: motion_kitchen == True
  conditions: home_mode == home
  actions: camera_kitchen.recording := off
```

### H13: Bungalow

A CPAP machine, night lights and a fall-detection routine in a senior's apartment.

#### Devices
- plug_bedside: smart_plug in the bedroom - Bedside smart plug. States: power (on, off).
- cpap: medical_device in the bedroom - CPAP breathing machine. States: power (on, off).
- nightlight_corridor: light in the corridor - Corridor night light. States: power (on, off).
- lock_entrance: smart_lock in the corridor - Entrance door lock. States: lock (locked, unlocked).
- plug_reading_lamp: smart_plug in the bedroom - Plug for the reading lamp. States: power (on, off).

#### Environment and context variables
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.
- fall_detected: boolean variable in the bathroom - Fall detection radar in the bathroom.
- motion_corridor: boolean variable in the corridor - Corridor motion sensor.

#### Known dependencies and effects in this home
- When plug_bedside.power is off, cpap.power becomes off. [physical] (The CPAP machine is plugged into the bedside smart plug)

#### All rules of this home

```
R1: "At 23:30 turn off the bedside plug (phone charger) to save energy."
  trigger: time == 23:30
  conditions: none
  actions: plug_bedside.power := off
R2: "When the home switches to night mode, make sure the CPAP machine is on."
  trigger: home_mode == night
  conditions: none
  actions: cpap.power := on
R3: "When a fall is detected, unlock the entrance door for paramedics."
  trigger: fall_detected == True
  conditions: none
  actions: lock_entrance.lock := unlocked
R4: "When the home switches to night mode, lock the entrance door."
  trigger: home_mode == night
  conditions: none
  actions: lock_entrance.lock := locked
R5: "At 23:30 turn off the reading lamp plug."
  trigger: time == 23:30
  conditions: none
  actions: plug_reading_lamp.power := off
```

### H14: Country cottage

Air conditioning, windows, and a rain sensor near the garden sprinkler.

#### Devices
- ac_living: air_conditioner in the living_room - Living room AC. States: mode (cool, off).
- window_living: window_actuator in the living_room - Motorised living room window. States: position (open, closed).
- sprinkler: sprinkler in the garden - Lawn sprinkler next to the terrace. States: watering (on, off).
- skylight: skylight_actuator in the bedroom - Motorised bedroom skylight. States: position (open, closed).
- window_bedroom: window_actuator in the bedroom - Bedroom window. States: position (open, closed).

#### Environment and context variables
- temp_living: numeric variable in the living_room - Living room temperature (C).
- rain_sensor: boolean variable in the garden - Rain sensor mounted on the terrace.
- co2_bedroom: numeric variable in the bedroom - Bedroom CO2 concentration (ppm).

#### Known dependencies and effects in this home
- When window_living.position is open, temp_living increases. [environmental] (In summer an open window lets hot outdoor air in)
- When ac_living.mode is cool, temp_living decreases. [environmental] (The AC cools the room)
- When sprinkler.watering is on, rain_sensor becomes true. [environmental] (The sprinkler spray wets the terrace rain sensor)
- When window_bedroom.position is open, co2_bedroom decreases. [environmental] (Fresh air lowers CO2)

#### All rules of this home

```
R1: "When the living room is warmer than 27 C, turn on AC cooling."
  trigger: temp_living > 27
  conditions: none
  actions: ac_living.mode := cool
R2: "At 10:00 open the living room window for fresh air."
  trigger: time == 10:00
  conditions: none
  actions: window_living.position := open
R3: "At 14:00 water the lawn."
  trigger: time == 14:00
  conditions: none
  actions: sprinkler.watering := on
R4: "When rain is detected, close the bedroom skylight."
  trigger: rain_sensor == True
  conditions: none
  actions: skylight.position := closed
R5: "When bedroom CO2 exceeds 1200 ppm, open the bedroom window."
  trigger: co2_bedroom > 1200
  conditions: none
  actions: window_bedroom.position := open
R6: "When the AC starts cooling, close the living room window."
  trigger: ac_living.mode == cool
  conditions: none
  actions: window_living.position := closed
```

### H15: Corner apartment

A NAS and a cooling fan share a power strip in a small closet.

#### Devices
- strip_closet: smart_power_strip in the closet - Smart power strip in the closet. States: power (on, off).
- nas: network_storage in the closet - Network attached storage. States: power (on, off); backup (running, idle).
- fan_closet: ventilation_fan in the closet - Closet cooling fan. States: power (on, off).
- plug_printer: smart_plug in the office - Printer smart plug. States: power (on, off).

#### Environment and context variables
- temp_closet: numeric variable in the closet - Closet temperature (C).
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When strip_closet.power is off, nas.power becomes off. [physical] (The NAS is plugged into the closet strip)
- When strip_closet.power is off, fan_closet.power becomes off. [physical] (The cooling fan is plugged into the closet strip)
- When nas.backup is running, temp_closet increases. [environmental] (Backup jobs load the disks and heat the closet)
- When fan_closet.power is on, temp_closet decreases. [environmental] (The fan cools the closet)

#### All rules of this home

```
R1: "At 01:00 start the nightly NAS backup."
  trigger: time == 01:00
  conditions: none
  actions: nas.backup := running
R2: "When the home switches to night mode, turn off the closet power strip."
  trigger: home_mode == night
  conditions: none
  actions: strip_closet.power := off
R3: "When the closet is warmer than 35 C, turn on the cooling fan."
  trigger: temp_closet > 35
  conditions: none
  actions: fan_closet.power := on
R4: "When the home switches to night mode, turn off the printer plug."
  trigger: home_mode == night
  conditions: none
  actions: plug_printer.power := off
```

### H16: Terraced house

Parents and teenagers configured door, gate and porch light rules separately.

#### Devices
- lock_front: smart_lock in the entrance - Front door lock. States: lock (locked, unlocked).
- gate: gate_opener in the garden - Driveway gate. States: position (open, closed).
- porch_light: light in the entrance - Porch light. States: power (on, off).

#### Environment and context variables
- teen_phone_home: boolean variable in the home - Teenager's phone geofence (arrived home).
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.
- doorbell_pressed: boolean variable in the entrance - Doorbell button event.

#### Known dependencies and effects in this home
- none

#### All rules of this home

```
R1: "When the teenager's phone arrives home, unlock the front door."
  trigger: teen_phone_home == True
  conditions: none
  actions: lock_front.lock := unlocked
R2: "Between 23:00 and 06:00 keep the front door locked whenever it is unlocked."
  trigger: lock_front.lock == unlocked
  conditions: time in [23:00, 06:00]
  actions: lock_front.lock := locked
R3: "At 22:00 close the driveway gate."
  trigger: time == 22:00
  conditions: none
  actions: gate.position := closed
R4: "At 07:00 open the driveway gate."
  trigger: time == 07:00
  conditions: none
  actions: gate.position := open
R5: "When the doorbell is pressed, turn on the porch light."
  trigger: doorbell_pressed == True
  conditions: none
  actions: porch_light.power := on
```

### H17: Duplex apartment

Exterior shades, a radiator valve and a desk heater in the home office.

#### Devices
- shades_office: exterior_shades in the office - Exterior venetian shades. States: position (open, closed).
- radiator_office: radiator_valve in the office - Smart thermostatic radiator valve. States: mode (heat, off).
- desk_heater: space_heater in the office - Under-desk heater. States: power (on, off).
- plug_office_heater: smart_plug in the office - Smart plug near the desk. States: power (on, off).

#### Environment and context variables
- temp_office: numeric variable in the office - Office temperature (C).
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When shades_office.position is closed, temp_office decreases. [environmental] (Closed shades block winter solar gains)
- When radiator_office.mode is heat, temp_office increases. [environmental] (The radiator heats the office)
- When plug_office_heater.power is off, desk_heater.power becomes off. [physical] (The desk heater is plugged into the desk plug)

#### All rules of this home

```
R1: "At 09:00 close the office shades for screen work."
  trigger: time == 09:00
  conditions: none
  actions: shades_office.position := closed
R2: "When the office is colder than 20 C, open the radiator valve."
  trigger: temp_office < 20
  conditions: none
  actions: radiator_office.mode := heat
R3: "When the home switches to away mode, turn off the desk plug."
  trigger: home_mode == away
  conditions: none
  actions: plug_office_heater.power := off
R4: "When the office is warmer than 24 C, close the radiator valve."
  trigger: temp_office > 24
  conditions: none
  actions: radiator_office.mode := off
R5: "When the home switches to away mode, turn off the desk heater."
  trigger: home_mode == away
  conditions: none
  actions: desk_heater.power := off
R6: "At 09:00 open the office shades to use daylight."
  trigger: time == 09:00
  conditions: none
  actions: shades_office.position := open
```

### H18: Top-floor flat

Sound-triggered nursery routines and living room entertainment devices.

#### Devices
- soundbar: soundbar in the living_room - Living room soundbar. States: power (on, off).
- nursery_lamp: light in the nursery - Nursery dimmable lamp. States: power (on, off).
- white_noise: speaker in the nursery - White-noise speaker in the nursery. States: playing (on, off).
- tv: television in the living_room - Living room TV. States: power (on, off).

#### Environment and context variables
- noise_nursery: numeric variable in the nursery - Nursery sound level from the baby monitor (dB).
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When white_noise.playing is on, noise_nursery increases. [environmental] (White noise is picked up by the baby monitor microphone)
- When soundbar.power is on, noise_nursery increases. [environmental] (The soundbar shares a thin wall with the nursery)

#### All rules of this home

```
R1: "When the nursery sound level exceeds 60 dB (baby crying), turn on the nursery lamp at low brightness."
  trigger: noise_nursery > 60
  conditions: none
  actions: nursery_lamp.power := on
R2: "At 19:30 start the white-noise speaker in the nursery."
  trigger: time == 19:30
  conditions: none
  actions: white_noise.playing := on
R3: "When the TV turns on after 20:00, turn on the soundbar."
  trigger: tv.power == on
  conditions: time in [20:00, 23:59]
  actions: soundbar.power := on
R4: "When the home switches to night mode, turn off the TV."
  trigger: home_mode == night
  conditions: none
  actions: tv.power := off
```

### H19: Farmhouse

A small greenhouse with a heater, roof vent, grow lights and a pump on one outdoor circuit.

#### Devices
- gh_heater: heater in the greenhouse - Greenhouse heater. States: power (on, off).
- gh_vent: vent_actuator in the greenhouse - Automatic roof vent. States: position (open, closed).
- grow_lights: light in the greenhouse - LED grow lights. States: power (on, off).
- plug_outdoor: smart_plug in the greenhouse - Weatherproof outdoor smart plug. States: power (on, off).
- gh_pump: water_pump in the greenhouse - Drip irrigation pump. States: power (on, off).

#### Environment and context variables
- temp_gh: numeric variable in the greenhouse - Greenhouse air temperature (C).
- frost_warning: boolean variable in the home - Frost warning from the weather service.
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When gh_heater.power is on, temp_gh increases. [environmental] (The heater warms the greenhouse)
- When gh_vent.position is open, temp_gh decreases. [environmental] (An open vent releases warm air)
- When plug_outdoor.power is off, gh_heater.power becomes off. [physical] (The greenhouse heater is plugged into the outdoor plug)

#### All rules of this home

```
R1: "When a frost warning is issued, turn on the greenhouse heater."
  trigger: frost_warning == True
  conditions: none
  actions: gh_heater.power := on
R2: "When the greenhouse is warmer than 18 C, open the roof vent."
  trigger: temp_gh > 18
  conditions: none
  actions: gh_vent.position := open
R3: "At 22:00 turn off the outdoor plug to save electricity."
  trigger: time == 22:00
  conditions: none
  actions: plug_outdoor.power := off
R4: "At 06:00 turn on the grow lights."
  trigger: time == 06:00
  conditions: none
  actions: grow_lights.power := on
R5: "When the greenhouse is colder than 5 C, close the roof vent."
  trigger: temp_gh < 5
  conditions: none
  actions: gh_vent.position := closed
R6: "At 22:00 turn off the greenhouse heater."
  trigger: time == 22:00
  conditions: none
  actions: gh_heater.power := off
```

### H20: Brick house

Sump pump, freezer and dehumidifier on a smart basement circuit relay; a whole-home power meter drives load shedding.

#### Devices
- relay_basement: circuit_relay in the basement - Smart relay on the basement circuit (sockets for the sump pump, chest freezer and dehumidifier). States: power (on, off).
- sump_pump: sump_pump in the basement - Sump pump with a smart switch, plugged into a basement socket. States: power (on, off).
- freezer: chest_freezer in the basement - Chest freezer plugged into a basement socket. States: power (on, off).
- plug_washer: smart_plug in the laundry - Heavy-duty smart plug for the washing machine. States: power (on, off).
- valve_laundry: water_valve in the laundry - Motorised shut-off valve on the washing-machine supply hose. States: state (open, closed).

#### Environment and context variables
- moisture_basement: boolean variable in the basement - Water sensor on the basement floor next to the sump pit.
- moisture_laundry: boolean variable in the laundry - Water sensor under the washing machine.
- home_power: numeric variable in the home - Whole-home power meter reading in watts.

#### Known dependencies and effects in this home
- When relay_basement.power is off, sump_pump.power becomes off. [physical] (The sump pump is plugged into a socket on the basement circuit)
- When relay_basement.power is off, freezer.power becomes off. [physical] (The chest freezer is plugged into a socket on the basement circuit)
- When plug_washer.power is on, home_power increases. [environmental] (The washing machine heats water with a 2.5 kW element)

#### All rules of this home

```
R1: "When water is detected on the basement floor, turn on the sump pump."
  trigger: moisture_basement == True
  conditions: none
  actions: sump_pump.power := on
R2: "When the basement floor is dry again, turn off the sump pump."
  trigger: moisture_basement == False
  conditions: none
  actions: sump_pump.power := off
R3: "When the home uses more than 6000 W, switch off the basement circuit to shed load."
  trigger: home_power > 6000
  conditions: none
  actions: relay_basement.power := off
R4: "At 02:00 turn on the washing machine plug (off-peak tariff)."
  trigger: time == 02:00
  conditions: none
  actions: plug_washer.power := on
R5: "When water is detected under the washing machine, close the washing-machine supply valve."
  trigger: moisture_laundry == True
  conditions: none
  actions: valve_laundry.state := closed
R6: "At 04:00 turn off the washing machine plug."
  trigger: time == 04:00
  conditions: none
  actions: plug_washer.power := off
```

### H21: Attic flat

Living room with a TV and AV receiver linked over HDMI-CEC, and a lamp that shines on the room's light sensor.

#### Devices
- tv: television in the living_room - Smart TV, connected to the AV receiver by HDMI with CEC enabled. States: power (on, off).
- av_receiver: av_receiver in the living_room - AV receiver that also drives the balcony speakers. States: power (on, off).
- lamp_living: floor_lamp in the living_room - Smart floor lamp standing next to the multisensor on the bookshelf. States: power (on, off).
- fan_ceiling: ceiling_fan in the living_room - Ceiling fan. States: power (on, off).

#### Environment and context variables
- balcony_door_open: boolean variable in the balcony - Contact sensor on the balcony door.
- motion_living: boolean variable in the living_room - Motion reading of the bookshelf multisensor.
- lux_living: numeric variable in the living_room - Illuminance reading of the bookshelf multisensor.
- temp_living: numeric variable in the living_room - Living room temperature.

#### Known dependencies and effects in this home
- When av_receiver.power is on, tv.power becomes on. [physical] (With HDMI-CEC, powering on the receiver wakes the TV)
- When lamp_living.power is on, lux_living increases. [environmental] (The lamp shines directly on the multisensor's light sensor)

#### All rules of this home

```
R1: "At 23:30 turn off the TV and the AV receiver."
  trigger: time == 23:30
  conditions: none
  actions: tv.power := off; av_receiver.power := off
R2: "When the balcony door opens, turn on the AV receiver so music plays on the balcony speakers."
  trigger: balcony_door_open == True
  conditions: none
  actions: av_receiver.power := on
R3: "At 19:00 turn on the floor lamp."
  trigger: time == 19:00
  conditions: none
  actions: lamp_living.power := on
R4: "When motion stops in the living room, turn off the floor lamp."
  trigger: motion_living == False
  conditions: none
  actions: lamp_living.power := off
R5: "When the living room is warmer than 27 C, turn on the ceiling fan."
  trigger: temp_living > 27
  conditions: none
  actions: fan_ceiling.power := on
R6: "When motion is detected in the living room and it is darker than 30 lux, turn on the floor lamp."
  trigger: motion_living == True
  conditions: lux_living < 30
  actions: lamp_living.power := on
R7: "When the living room is brighter than 200 lux, turn off the floor lamp."
  trigger: lux_living > 200
  conditions: none
  actions: lamp_living.power := off
```

### H22: Mews house

A steam shower next to the upstairs landing, where the photoelectric smoke detector sits.

#### Devices
- steam_generator: steam_shower_generator in the bathroom - Steam shower generator; the bathroom door opens onto the landing. States: power (on, off).
- fan_bath: extractor_fan in the bathroom - Bathroom extractor fan. States: power (on, off).
- siren: alarm_siren in the landing - Indoor siren. States: siren (on, off).
- hvac: air_handler in the home - Ducted air handler serving all rooms. States: power (on, off).
- lock_front: smart_lock in the entrance - Front door lock. States: lock (locked, unlocked).

#### Environment and context variables
- smoke_landing: boolean variable in the landing - Photoelectric smoke detector on the landing.
- humidity_bath: numeric variable in the bathroom - Bathroom humidity in percent.
- owner_home: boolean variable in the home - Presence of the owner's phone.

#### Known dependencies and effects in this home
- When steam_generator.power is on, humidity_bath increases. [environmental] (The steam shower fills the bathroom with steam)
- When steam_generator.power is on, smoke_landing becomes true. [environmental] (Steam drifts onto the landing and the photoelectric detector reads the water droplets as smoke)
- When fan_bath.power is on, humidity_bath decreases. [environmental] (The extractor fan removes moist air)

#### All rules of this home

```
R1: "At 06:30 turn on the steam shower generator."
  trigger: time == 06:30
  conditions: none
  actions: steam_generator.power := on
R2: "When smoke is detected on the landing, sound the siren and turn off the air handler."
  trigger: smoke_landing == True
  conditions: none
  actions: siren.siren := on; hvac.power := off
R3: "When the owner's phone leaves home, lock the front door."
  trigger: owner_home == False
  conditions: none
  actions: lock_front.lock := locked
R4: "When the owner's phone arrives home, unlock the front door."
  trigger: owner_home == True
  conditions: none
  actions: lock_front.lock := unlocked
R5: "When bathroom humidity rises above 75 %, turn on the extractor fan."
  trigger: humidity_bath > 75
  conditions: none
  actions: fan_bath.power := on
R6: "At 07:00 turn off the steam shower generator."
  trigger: time == 07:00
  conditions: none
  actions: steam_generator.power := off
```

### H23: Hillside villa

Pool pump and gas pool heater; the heater has a flow switch and only fires while water circulates.

#### Devices
- pool_pump: pool_pump in the pool_area - Circulation pump. States: power (on, off).
- pool_heater: gas_pool_heater in the pool_area - Gas pool heater with a built-in flow switch. States: heating (on, off).
- pool_cover: automatic_cover in the pool_area - Motorised pool cover. States: position (open, closed).
- pool_lights: lights in the pool_area - Underwater pool lights. States: power (on, off).

#### Environment and context variables
- pool_temp: numeric variable in the pool_area - Pool water temperature.
- rain_expected: boolean variable in the home - Weather service says rain is expected in the next hours.
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When pool_pump.power is off, pool_heater.heating becomes off. [physical] (The heater's flow switch stops the burner when no water circulates)
- When pool_heater.heating is on, pool_temp increases. [environmental] (The heater warms the pool water)

#### All rules of this home

```
R1: "At 22:00 turn off the pool pump (night tariff)."
  trigger: time == 22:00
  conditions: none
  actions: pool_pump.power := off
R2: "When the pool water is colder than 26 C, turn on the pool heater."
  trigger: pool_temp < 26
  conditions: none
  actions: pool_heater.heating := on
R3: "At 08:00 turn on the pool pump."
  trigger: time == 08:00
  conditions: none
  actions: pool_pump.power := on
R4: "When the pool water is warmer than 29 C, turn off the pool heater."
  trigger: pool_temp > 29
  conditions: none
  actions: pool_heater.heating := off
R5: "When rain is expected, close the pool cover."
  trigger: rain_expected == True
  conditions: none
  actions: pool_cover.position := closed
R6: "At 20:00 turn on the pool lights."
  trigger: time == 20:00
  conditions: none
  actions: pool_lights.power := on
R7: "When the home switches to away mode, turn off the pool heater."
  trigger: home_mode == away
  conditions: none
  actions: pool_heater.heating := off
```

### H24: Courtyard flat

Location modes are set by presence and motion apps; other apps react to mode changes.

#### Devices
- hub: hub in the home - Smart-home hub; its location mode is exposed as a state. States: mode (home, away, night).
- thermostat: thermostat in the home - Central heating thermostat. States: setpoint.
- camera_living: camera in the living_room - Indoor camera. States: recording (on, off).
- lights_living: lights in the living_room - Living room ceiling lights. States: power (on, off).

#### Environment and context variables
- everyone_away: boolean variable in the home - True when all household phones have left.
- motion_living: boolean variable in the living_room - Living room motion sensor.

#### Known dependencies and effects in this home
- none

#### All rules of this home

```
R1: "When everyone has left, change the mode to away."
  trigger: everyone_away == True
  conditions: none
  actions: hub.mode := away
R2: "When motion stops in the living room between 22:00 and 02:00, change the mode to night."
  trigger: motion_living == False
  conditions: time in [22:00, 02:00]
  actions: hub.mode := night
R3: "When the mode changes to away, set the thermostat to 16 C."
  trigger: hub.mode == away
  conditions: none
  actions: thermostat.setpoint := 16
R4: "When the mode changes to night, set the thermostat to 19 C."
  trigger: hub.mode == night
  conditions: none
  actions: thermostat.setpoint := 19
R5: "When motion is detected in the living room between 06:00 and 10:00, change the mode to home."
  trigger: motion_living == True
  conditions: time in [06:00, 10:00]
  actions: hub.mode := home
R6: "When the mode changes to away, start recording on the living room camera."
  trigger: hub.mode == away
  conditions: none
  actions: camera_living.recording := on
R7: "When the mode changes to night, stop recording on the living room camera for privacy."
  trigger: hub.mode == night
  conditions: none
  actions: camera_living.recording := off
```

### H25: Split-level house

Bedroom with a motorised window, a radiator thermostat (TRV) with window-open detection and an air purifier.

#### Devices
- window_bed: window_opener in the bedroom - Motorised bedroom window. States: position (open, closed).
- trv_bed: radiator_thermostat in the bedroom - Radiator thermostat (TRV) with window-open detection enabled. States: heating (on, off).
- purifier_bed: air_purifier in the bedroom - Air purifier. States: power (on, off).

#### Environment and context variables
- co2_bed: numeric variable in the bedroom - Bedroom CO2 in ppm.
- pm25_outdoor: numeric variable in the home - Outdoor PM2.5 from the local air-quality service.
- temp_bed: numeric variable in the bedroom - Bedroom temperature.

#### Known dependencies and effects in this home
- When window_bed.position is open, trv_bed.heating becomes off. [physical] (The TRV detects the temperature drop of an open window and closes the radiator valve)
- When window_bed.position is open, co2_bed decreases. [environmental] (Fresh air lowers CO2)
- When trv_bed.heating is on, temp_bed increases. [environmental] (The radiator warms the bedroom)

#### All rules of this home

```
R1: "At 07:00 open the bedroom window."
  trigger: time == 07:00
  conditions: none
  actions: window_bed.position := open
R2: "At 06:45 start heating the bedroom radiator for the morning."
  trigger: time == 06:45
  conditions: none
  actions: trv_bed.heating := on
R3: "At 07:30 close the bedroom window."
  trigger: time == 07:30
  conditions: none
  actions: window_bed.position := closed
R4: "When bedroom CO2 exceeds 1000 ppm, open the bedroom window."
  trigger: co2_bed > 1000
  conditions: none
  actions: window_bed.position := open
R5: "When outdoor PM2.5 exceeds 35, close the bedroom window and turn on the air purifier."
  trigger: pm25_outdoor > 35
  conditions: none
  actions: window_bed.position := closed; purifier_bed.power := on
```

### H26: End-of-terrace house

Driveway floodlight with a PIR sensor mounted right next to it; garden lighting and the floodlight share an outdoor circuit relay.

#### Devices
- floodlight: floodlight in the driveway - Halogen floodlight; the driveway PIR sensor is mounted under its housing. States: power (on, off).
- relay_outdoor: circuit_relay in the garden - Smart relay on the outdoor lighting circuit (garden lights and the driveway floodlight). States: power (on, off).
- garden_lights: lights in the garden - Low-voltage garden lights with their own smart switch. States: power (on, off).
- camera_drive: camera in the driveway - Driveway camera, powered over Ethernet from the house. States: recording (on, off).

#### Environment and context variables
- motion_drive: boolean variable in the driveway - PIR motion sensor on the driveway.
- home_mode: categorical variable in the home - Household mode. Values: home, away, night.

#### Known dependencies and effects in this home
- When floodlight.power is on, motion_drive becomes true. [environmental] (The hot halogen housing right above the PIR keeps the sensor reporting motion)
- When relay_outdoor.power is off, floodlight.power becomes off. [physical] (The floodlight is wired to the outdoor lighting circuit)
- When relay_outdoor.power is off, garden_lights.power becomes off. [physical] (The garden lights are wired to the outdoor lighting circuit)

#### All rules of this home

```
R1: "When motion is detected on the driveway, turn on the floodlight."
  trigger: motion_drive == True
  conditions: none
  actions: floodlight.power := on
R2: "When motion on the driveway stops, turn off the floodlight."
  trigger: motion_drive == False
  conditions: none
  actions: floodlight.power := off
R3: "When motion is detected on the driveway while the home is in night or away mode, start recording on the driveway camera."
  trigger: motion_drive == True
  conditions: home_mode != home
  actions: camera_drive.recording := on
R4: "At 19:00 turn on the garden lights."
  trigger: time == 19:00
  conditions: none
  actions: garden_lights.power := on
R5: "At 23:00 switch off the outdoor lighting circuit to save energy."
  trigger: time == 23:00
  conditions: none
  actions: relay_outdoor.power := off
R6: "At 06:30 turn off the garden lights."
  trigger: time == 06:30
  conditions: none
  actions: garden_lights.power := off
```

### H27: Third-floor flat

Balcony with a motorised awning, a weather station and an infrared terrace heater.

#### Devices
- awning: motorised_awning in the balcony - Motorised fabric awning; the manufacturer requires it to be retracted above 40 km/h wind. States: position (extended, retracted).
- heater_ir: infrared_heater in the balcony - Wall-mounted infrared heater. States: power (on, off).
- string_lights: lights in the balcony - Balcony string lights. States: power (on, off).
- balcony_door: door_opener in the balcony - Motorised balcony door. States: position (open, closed).

#### Environment and context variables
- wind_speed: numeric variable in the balcony - Wind speed from the balcony weather station (km/h).
- lux_balcony: numeric variable in the balcony - Illuminance from the balcony weather station.
- raining: boolean variable in the balcony - Rain sensor of the weather station.
- temp_balcony: numeric variable in the balcony - Balcony temperature.
- motion_balcony: boolean variable in the balcony - Balcony motion sensor.

#### Known dependencies and effects in this home
- When heater_ir.power is on, temp_balcony increases. [environmental] (The infrared heater warms people and surfaces on the balcony)

#### All rules of this home

```
R1: "When the balcony is brighter than 50000 lux, extend the awning."
  trigger: lux_balcony > 50000
  conditions: none
  actions: awning.position := extended
R2: "When the wind is stronger than 40 km/h, retract the awning."
  trigger: wind_speed > 40
  conditions: none
  actions: awning.position := retracted
R3: "When rain is detected, extend the awning to keep the balcony furniture dry."
  trigger: raining == True
  conditions: none
  actions: awning.position := extended
R4: "When motion is detected on the balcony and it is colder than 12 C, turn on the infrared heater."
  trigger: motion_balcony == True
  conditions: temp_balcony < 12
  actions: heater_ir.power := on
R5: "At 21:00 turn on the balcony string lights."
  trigger: time == 21:00
  conditions: none
  actions: string_lights.power := on
R6: "At 23:30 turn off the balcony string lights."
  trigger: time == 23:30
  conditions: none
  actions: string_lights.power := off
R7: "When rain is detected, close the balcony door."
  trigger: raining == True
  conditions: none
  actions: balcony_door.position := closed
```

## Items

- **Q001** — home H01: rules R1, R3
- **Q002** — home H12: rules R1, R6
- **Q003** — home H24: rules R1, R6
- **Q004** — home H15: rules R1, R3
- **Q005** — home H26: rules R4, R6
- **Q006** — home H22: rules R1, R5
- **Q007** — home H07: rules R2, R4
- **Q008** — home H04: rules R3, R4
- **Q009** — home H18: rules R1, R3
- **Q010** — home H06: rules R2, R4
- **Q011** — home H17: rules R1, R2
- **Q012** — home H17: rules R1, R6
- **Q013** — home H11: rules R1, R5
- **Q014** — home H05: rules R1, R2
- **Q015** — home H06: rules R1, R4
- **Q016** — home H15: rules R2, R3
- **Q017** — home H24: rules R1, R5
- **Q018** — home H12: rules R4, R5
- **Q019** — home H24: rules R3, R4
- **Q020** — home H26: rules R1, R3
- **Q021** — home H25: rules R3, R5
- **Q022** — home H22: rules R3, R4
- **Q023** — home H26: rules R1, R2
- **Q024** — home H05: rules R2, R4
- **Q025** — home H26: rules R4, R5
- **Q026** — home H02: rules R2, R4
- **Q027** — home H02: rules R1, R5
- **Q028** — home H20: rules R3, R4
- **Q029** — home H27: rules R3, R7
- **Q030** — home H20: rules R1, R5
- **Q031** — home H06: rules R3, R4
- **Q032** — home H22: rules R2, R3
- **Q033** — home H08: rules R3, R4
- **Q034** — home H16: rules R1, R5
- **Q035** — home H04: rules R1, R2
- **Q036** — home H10: rules R1, R3
- **Q037** — home H09: rules R3, R4
- **Q038** — home H21: rules R5, R6
- **Q039** — home H19: rules R2, R4
- **Q040** — home H24: rules R6, R7
- **Q041** — home H15: rules R1, R4
- **Q042** — home H04: rules R1, R3
- **Q043** — home H01: rules R1, R2
- **Q044** — home H27: rules R1, R3
- **Q045** — home H03: rules R1, R4
- **Q046** — home H10: rules R3, R4
- **Q047** — home H20: rules R1, R2
- **Q048** — home H17: rules R3, R5
- **Q049** — home H21: rules R4, R5
- **Q050** — home H25: rules R3, R4
- **Q051** — home H07: rules R3, R4
- **Q052** — home H24: rules R2, R5
- **Q053** — home H15: rules R1, R2
- **Q054** — home H13: rules R1, R2
- **Q055** — home H27: rules R1, R4
- **Q056** — home H14: rules R4, R5
- **Q057** — home H04: rules R2, R4
- **Q058** — home H21: rules R6, R7
- **Q059** — home H19: rules R1, R3
- **Q060** — home H13: rules R2, R5
- **Q061** — home H25: rules R1, R3
- **Q062** — home H11: rules R1, R3
- **Q063** — home H21: rules R3, R6
- **Q064** — home H05: rules R2, R3
- **Q065** — home H11: rules R2, R3
- **Q066** — home H23: rules R2, R4
- **Q067** — home H12: rules R1, R3
- **Q068** — home H19: rules R2, R5
- **Q069** — home H06: rules R2, R5
- **Q070** — home H21: rules R2, R5
- **Q071** — home H21: rules R3, R4
- **Q072** — home H10: rules R1, R5
- **Q073** — home H26: rules R3, R5
- **Q074** — home H17: rules R2, R4
- **Q075** — home H20: rules R4, R6
