# What the VeSync app has

This page compares the firmware with the VeSync app 6.0.30 for Android. It shows
the app features that the firmware does not have yet, and the app action to
record for each one. The list comes from the code of the app. Nothing on this
page was tested on a device.

The app sends commands to the VeSync cloud, not to the MCU. Thus the code of the
app does not show the bytes on the UART. A feature can come into the firmware
only after a capture shows these bytes.

**To help:** find your model, record the UART while you do the action in the app,
and open an issue with the file. [Capturing UART](./capturing-uart.md) tells you
how. The command names below are the names in the code of the app. They help to
find the correct action.

"Not certain" means that the code does not show if the app offers the feature on
that model.

## All models

| App feature | Status |
|---|---|
| Timer in single minutes | The slider has steps of 30 minutes on most models. On the Superior 6000S, it has steps of 1 hour (15 minutes in the `_dev` configs). On the other models, the action `number.set_value` sets any minute. On the LV131 and LV131S (C3 configs), the number `Timer (min)` sets any minute up to 12 hours, and the timer button has steps of 30 minutes up to 2 hours, then steps of 1 hour. No capture is necessary |
| Update of the MCU firmware (`updateFirmwareV2`, plugin `mcuFw`) | Record it if the app offers an update for the MCU. The VeSync server selects the models |
| Filter reset | Reset the filter in the app. No capture shows this command on the Core 600S, EverestAir and Sprout: there, the button resets only the filter data on the ESP. The EverestAir also gets the new percentage for its panel |
| Error codes (`errorCode`, `device_error_code`) | Record the UART while the app shows an error. This needs a unit with a real fault. The LV600S and the Classic 300S show the fault code. The Vital 100S and Vital 200S show a sensor error only. The EverestAir and Sprout have the same entity, but no capture of them contains this status byte. On the Core 300S, 400S and 600S the Error entity always shows `Ok`. The other models show nothing |

## Air purifiers

### Core

| Model | App feature | Record this |
|---|---|---|
| 200S, 300S, 400S | Pollen mode | `setPurifierMode {mode: pollen}`. Japanese version only |
| 200S | Display Options: the display when the purifier is turned on | `setDisplayMode {display_forever}`: Previous Settings (`true`) and Turn On Every Time (`false`); then turn the purifier off and on with the display off. Not on the Japanese and C202S-WUSR versions |
| 200S, 400S, 600S | Plasma (ionizer) | `setPlasma {plasma_state}`, on and off. Units with a plasma button only. The Core 300S has it |
| 300S | Room size of more than 50 m² | `setAutoPreference`, efficient, with the largest size. The app goes to 98 to 110 m², by version |
| 400S | Room size | The same, with the smallest and the largest size (56 to 180 m², by version). No capture shows the [factor](../LEVOIT_UART.md#room-size-encoding) of this model |
| 300S, 400S | Time that stays at high speed for the room size | `efficient_mode_time_remain`: record while Auto with Room Size runs at high speed. No known byte of the status has it |

### Vital

| Model | App feature | Record this |
|---|---|---|
| 100S, 200S | DIY speed, 1 to 10 | `setPurifierMode {workMode: diy}`, then `setLevel {diySpeedLevel}` with 1, 5 and 10. US versions only |
| 100S, 200S, Pet Pro | Sensor calibration | `setSenorCalibrationStatus`, until the app says that it is complete. The app shows the progress in percent on the 100S and 200S: look for a value that counts down. US versions only on the 100S and 200S |
| 100S | Custom sleep: type (default or custom), cleaning before bed, white noise, during sleep, after wake-up | `setSleepPreference`, one change of each value. The Vital 200S has these settings. No capture shows that the 100S reports them |
| 100S | Room size of more than 55 m² | `setAutoPreference`, efficient, with the largest size. The app goes to 103 m² on the US versions |
| Pet Pro | Filter cover open | `filterOpenState`: open the cover |
| Pet Pro | Motion Recognition: count of the day | Move in front of the unit while you record, and see if the count in the app goes up. Not known: if the MCU reports motion at all |

### EverestAir

| App feature | Record this |
|---|---|
| Routines: arrive home, good night | `setPurifierRoutine {routineType, runSeconds}`, each one on and off |
| Air quality in percent | `AQPercent`: record the status in clean air and in smoke. On the Vital 200S, status tag `0x0A` has it |
| Dark or lit room | `environmentLightState`: cover the light sensor, then uncover it |

### Sprout

| App feature | Record this |
|---|---|
| Lamp switch and lamp type | `setLampSwitch {lampSwitch}`, then change the lamp type. Not certain which units show it |
| Baby sleep | A schedule or timer with the Baby sleep action. The app has no switch for it |
| Power-up sound | `setPowerSoundSwitch {powerSoundSwitch}`. European version |
| Scene Mode | Start a scene and record until it ends. In a second run, pause it, continue it, change its time, purification, light and sound, and finish it; then accept the prompt to resume. US version. Not known: if the MCU gets a scene command, or only the usual fan, light and sound commands |
| Light and sound course of a scene | Run a scene with the light on Dimming, one with Wake-up Light and one with diminishing sound, each to its end. US version |
| Sleep & Wake, with snooze | Set a wake-up time a few minutes ahead and record until it runs, then start the sleep-aid by hand. With snooze on, tap the top button during the wake-up and wait 5 minutes. US version |

The firmware plays up to six white noise sounds. The repository contains no sound
files. Refer to [Audio Files](../devices/levoit-sprout/README.md#audio-files). No
capture is necessary.

### Eleva 300X

| App feature | Record this |
|---|---|
| Care level: Daily Comfort, Focused Care, Advanced Care | `setHealthProtect {group}`: tap the three cards on the Auto tab, one after the other. Probably key `01` of the block `02 21 55`, which the firmware only sends back |
| Message after an automatic change of speed or power | `healthProtectEvent`: with Dynamic Manual, then Dynamic Sleep on and a low speed, hold smoke at the sensor until the app shows the message, then let the air clear. Probably key `09` of the same block |
| Cancel of an automatic speed increase | `cancelLevelUp {type}`: record while the purifier has increased its speed |

## Humidifiers

| Model | App feature | Record this |
|---|---|---|
| LV600S | Warm mist in Sleep | `setVirtualLevel`, type `warm`, in Sleep. The firmware sends warm mist in Manual and Humidity only |
| LV600S | Humidity above the target | `humidity_high`: record while the humidity is above the target |
| LV600S, OasisMist 450S, Classic 300S | "Time to Clean!" message | `setClearEnable`, on and off, and `resetClearAction` when the message shows. Not certain which units have it |
| Superior 6000S | Calibration of the humidity sensor | `setSensorCalibrationValue`, type `humidity`, then `resetSensor` |
| Superior 6000S | Humidity from an external sensor | `bindSensorToGateway` |
| Superior 6000S | Days until the wick filter change | `filterRemainDay`. The firmware has the percentage |
| Superior 6000S | Drying paused | `dryingState` = 2 |
| Superior 6000S | Power off or humidify after drying | `setDryingMode`, field `afterDryState`, each choice |
| Superior 6000S | Power button during drying | Press the power button in the app while the drying runs. The app then sends `setDryingMode {dryingLevel: 0}`, not `setSwitch` |
| Superior 6000S | "Highest setting" prompt | `maxLevelNotify`: record in Humidity mode while the app asks to turn on the highest setting |
| Superior 6000S | Water pump cleaning | `setWaterPump`. Not certain |
| OasisMist 450S | Sleep mode | `setHumidityMode`, mode `sleep`. Two US versions only (`LV450S_US`, `LV450S_6L_WUS`) |
| Classic 300S | Colour night light | `setLightStatus` with `red`, `green` and `blue`. One European version only (`Classic300S_OFL_EU`) |

On the Superior 6000S in Humidity mode with the Fan preference, a new mist level
selects Manual here. The app keeps the mode.

## In the `_dev` configs until the next release

These features are in the firmware, but only the `_dev` configs contain them now:

- Core 300S: Plasma.
- Core 600S: room size of more than 147 m², and the time that stays at high speed for the room size.
- Vital 200S: white noise in the custom sleep settings.
- Superior 6000S: remaining drying time, timer steps of 15 minutes, and a timer of more than 12 hours.
- Vital Pet Pro: Auto Clean, the duration of the running self clean, and the time that a paused self clean had run.

## What Home Assistant does

The firmware does not contain these app features, because Home Assistant or
ESPHome has them:

- **Schedules, away periods, scenes, sunrise and sunset:** automations.
- **Display times and automatic child lock:** an automation on the Display or
  Child Lock switch.
- **Charts, weekly data and run time:** history, long-term statistics and the
  History Stats helper.
- **Reminders and notifications:** an automation on the filter, water, tank or
  error entity.
- **Cleaned air:** an integral of the Current CADR sensor.
- **Days until the filter change:** a template sensor on the filter percentage.
- **Date of the last filter reset:** the history of the filter percentage.
- **Run time of the pre-filter and carbon filter:** helpers and automations.
- **White noise timer on the Sprout:** a timer that sets the sound to Off.
- **Outdoor temperature and air quality:** a weather or air quality integration.
- **Wi-Fi signal:** the `wifi_signal` sensor of ESPHome.
- **Wi-Fi name and MAC address:** the `wifi_info` text sensors of ESPHome.
- **Time zone of the device:** the time zone of Home Assistant.
- **Update of the Wi-Fi module:** an ESPHome update. It does not change the MCU
  firmware.

## Levoit devices without support

The app also contains these Levoit devices. This project has no configuration
for them. A name is given only if the app or this project shows it.

| Type | Model numbers |
|---|---|
| Humidifiers | Classic 200S, LUH-D301S (Dual 200S), LUH-A603S, LUH-O601S, LUH-M101S, LUH-M102S, LUH-N411S, LUH-N451S, LUH-N611S, LUH-N651S, LEH-S451S, LEH-E601S, LEH-B381S, LAP-SNOW-BALL01S, AirHumidifier455, AirHumidifier550, AirHumidifier850 |
| Air purifiers | LAP-C312S, LAP-C342S, LAP-C511S, LAP-C512S, LAP-C541S, LAP-C542S, LAP-P201S, LV-RH131S (the app puts it in one group with the LV131S; it is not known if the LV131S configuration fits), LV-H133S |
| Fans | LTF-F361S, LTF-F362S, LTF-F422S, LTF-F461S, LPF-R382S, LPF-R432S |
| Dehumidifier | LDH-H321S |
| HVAC filters | LHF-R021, LHF-R031, LHF-R041, LHF-R081 |
| Sensors | LAQ-C311S, LAQ-C321S, LTM-AS041S, LTM-S041S (type not certain) |
| Thermostat | LTM-A401S |
| Water softener | LUH-WS301 |

The Dual 200S is planned ([#66](https://github.com/tuct/levoit/issues/66)). To
add a device, refer to [Adding a new device](./adding-a-new-device.md).
