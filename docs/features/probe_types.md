---
title: Other Probe Types
description: 'Probe types other than BLTouch: MagLev V4, Touch-MI, BD Sensor, BIQU MicroProbe, sled, rack-and-pinion and magnetically mounted probes.'
parent: Features
nav_order: 45
layout: article
toc: true
back_to_top: true
author: perkins
---

Marlin supports several probes beyond the switch and BLTouch types. This article covers the types that need a few extra settings or that move into position on their own. For the simpler types, see [Probe Configuration](/docs/configuration/probes.html). For the BLTouch, see the [BLTouch Probe](/docs/features/bltouch.html) article.

## When this applies

Use this article if your probe is one of these:

- A **MagLev V4** probe, released by an electromagnet.
- A **Touch-MI** probe, unlocked by a magnet at the edge of the bed.
- A **Bed Distance (BD) Sensor**, a non-contact sensor.
- A **BIQU MicroProbe**.
- A **sled** probe that the X carriage picks up from a dock.
- A **rack-and-pinion** probe that is pushed out and pulled back by X travel.
- A **magnetically mounted** probe such as Euclid or Klicky.

## Choose one probe type

Enable only one probe type in `Configuration.h`. If you enable more than one, the build stops with an error message.

## How the probe is moved

Some probes must be moved into position before they can probe, and returned afterward. Marlin does this for you using the settings for your probe type. Some types need no movement at all.

## MagLev V4

- Enable `MAGLEV4`.
- Set `MAGLEV_TRIGGER_PIN` to the pin that powers the probe's magnet. The build fails without it.
- `MAGLEV_TRIGGER_DELAY` sets how long the magnet is energized to release the probe. The default is 15. Do not raise it without checking the probe's documentation, because a longer pulse can overheat the coil.
- Requires `Z_SAFE_HOMING`.

## Touch-MI

- Enable `TOUCH_MI_PROBE`.
- Requires `Z_SAFE_HOMING`, `BABYSTEPPING` with `BABYSTEP_ZPROBE_OFFSET`, and `Z_AFTER_PROBING` turned off.
- Set `TOUCH_MI_RETRACT_Z` to the height the probe rises to when stowed. The default is 0.5.
- Set `Z_CLEARANCE_FOR_HOMING` to 10 or more.
- By default the magnet is on the left side of the bed. For a magnet on the right, set `TOUCH_MI_DEPLOY_XPOS`, for example `(X_MAX_BED + 2)`.
- Set `TOUCH_MI_MANUAL_DEPLOY` if you prefer to deploy the probe by hand, using a prompt on the display.

## BD Sensor

- Enable `BD_SENSOR`.
- The sensor needs its own library and a connection to the I²C port. Follow the instructions that come with the sensor.
- `BD_SENSOR_PROBE_NO_STOP` lets the printer probe without stopping at each point.

## BIQU MicroProbe

- Enable `BIQU_MICROPROBE_V1` or `BIQU_MICROPROBE_V2`, matching your probe version.
- Requires `PROBE_ENABLE_DISABLE` and a `PROBE_ENABLE_PIN` defined for your board.
- Set `Z_MIN_PROBE_ENDSTOP_HIT_STATE` to match your version. V1 is `HIGH`, and V2 is `LOW`. If you have enabled `INVERTED_PROBE_STATE`, reverse both values.

## Sled

- Enable `Z_PROBE_SLED`.
- Not available on delta printers.
- `SLED_DOCKING_OFFSET` sets how far past `X_MAX_POS` the X axis travels to pick up the sled. The default is 0. If the sled does not reliably attach, try a small positive value.

## Rack-and-pinion

- Enable `RACK_AND_PINION_PROBE`.
- Set `Z_PROBE_DEPLOY_X`, where the probe is pushed out, and `Z_PROBE_RETRACT_X`, where it is pulled back. Both are required.

## Magnetically mounted

- Enable `MAG_MOUNTED_PROBE`.
- Set `PROBE_DEPLOY_FEEDRATE` and `PROBE_STOW_FEEDRATE`. Both default to 133 mm/s.
- The deploy and stow moves depend on your dock. Copy the example configuration for your printer, and adjust the `MAG_MOUNTED_DEPLOY_` and `MAG_MOUNTED_STOW_` positions to match your dock. Do not use the defaults as they are.
- If your probe uses a servo to lock and release, set `MAG_MOUNTED_PROBE_SERVO_NR` and `MAG_MOUNTED_PROBE_SERVO_ANGLES`.
- Requires `Z_SAFE_HOMING` if the probe is also used to home Z.

## Error messages

| Message | Cause | Fix |
|---|---|---|
| `Please enable only one probe option` | More than one probe type is enabled | Keep one probe type enabled |
| `MAGLEV4 requires MAGLEV_TRIGGER_PIN to be defined.` | The trigger pin is not set | Define `MAGLEV_TRIGGER_PIN` |
| `MAGLEV4 requires Z_SAFE_HOMING.` | `Z_SAFE_HOMING` is off | Enable `Z_SAFE_HOMING` |
| `TOUCH_MI_PROBE requires Z_SAFE_HOMING.` | `Z_SAFE_HOMING` is off | Enable `Z_SAFE_HOMING` |
| `TOUCH_MI_PROBE requires TOUCH_MI_RETRACT_Z.` | `TOUCH_MI_RETRACT_Z` is not set | Define it |
| `TOUCH_MI_PROBE requires Z_AFTER_PROBING to be disabled.` | `Z_AFTER_PROBING` is on | Turn it off |
| `TOUCH_MI_PROBE requires Z_CLEARANCE_FOR_HOMING >= 10.` | Clearance is too small | Set `Z_CLEARANCE_FOR_HOMING` to 10 or more |
| `TOUCH_MI_PROBE requires BABYSTEPPING with BABYSTEP_ZPROBE_OFFSET.` | Babystepping is not set up | Enable both options |
| `BIQU MicroProbe requires PROBE_ENABLE_DISABLE.` | The enable option is off | Enable `PROBE_ENABLE_DISABLE` |
| `BIQU MicroProbe requires a PROBE_ENABLE_PIN.` | The pin is not defined | Define `PROBE_ENABLE_PIN` for your board |
| `RACK_AND_PINION_PROBE requires Z_PROBE_DEPLOY_X and Z_PROBE_RETRACT_X.` | One or both positions are missing | Define both |
| `You cannot use Z_PROBE_SLED with DELTA.` | A sled was enabled on a delta printer | Use a different probe type |
| `MAG_MOUNTED_PROBE requires Z_SAFE_HOMING if it's being used to home Z.` | The probe homes Z without `Z_SAFE_HOMING` | Enable `Z_SAFE_HOMING` |

## Pitfalls

- Probes that move along X (sled, rack-and-pinion, Touch-MI) depend on accurate `X_MIN_POS` and `X_MAX_POS`. If those are wrong, the probe will deploy in the wrong place. See [Homing](/docs/features/homing.html).
- Measure `NOZZLE_TO_PROBE_OFFSET` again after you change any deploy or stow position. See [Z Offset and Babystepping](/docs/features/z_offset_babystepping.html).
- All settings for these probes are listed on the [probes settings page](/docs/settings/probes.html).
