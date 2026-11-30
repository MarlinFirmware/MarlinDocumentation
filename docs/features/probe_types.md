---
title: Other Probe Types
description: 'Probe types other than BLTouch: MagLev4, Touch-MI, BD Sensor, BIQU MicroProbe, the sled, rack-and-pinion and magnetically mounted probes, with their requirements and deploy and stow moves.'
parent: Features
nav_order: 45
layout: article
toc: true
back_to_top: true
author: perkins
---

Marlin supports several probes beyond the switch and BLTouch types. Each one is selected with a single option in `Configuration.h`. This article covers the probe types that have their own deploy and stow moves or special requirements. For the simpler types (fixed switch, nozzle as probe, solenoid, servo endstop, Allen key, manual), see [Probe Configuration](/docs/configuration/probes.html). For the BLTouch, see the [BLTouch Probe](/docs/features/bltouch.html) article.

## When this applies

Use this article when your probe is one of these:

- A **MagLev V4** probe, released by an electromagnet.
- A **Touch-MI** probe, unlocked by a magnet at the edge of the bed.
- A **Bed Distance (BD) Sensor**, a non-contact I²C sensor.
- A **BIQU MicroProbe**, a solenoid-driven probe in two versions.
- A **sled** probe that the X carriage picks up from a dock.
- A **rack-and-pinion** probe that is pushed out and pulled back by X travel.
- A **magnetically mounted** probe such as Euclid or Klicky, optionally with a servo.

## One probe type at a time

Enable only one probe type. The firmware counts the enabled options in `SanityCheck.h` and refuses to compile if more than one is set, with the message `Please enable only one probe option`. This list includes `BLTOUCH`, `PROBE_MANUALLY`, `FIX_MOUNTED_PROBE`, `NOZZLE_AS_PROBE` and `SOLENOID_PROBE`, not only the types on this page.

## How the firmware uses a probe type

All probe types share the same two entry points, `Probe::deploy()` and `Probe::stow()`, which call `Probe::set_deployed()` in `probe.cpp`. The probe type only supplies the moves that happen inside them:

- **Deploy** moves the probe into position. For most types this is a set of motion moves, and for MagLev it is a timed pulse on a pin.
- **Stow** returns the probe to its parked position so the nozzle is clear of the bed.

Set `PAUSE_BEFORE_DEPLOY_STOW` if you want Marlin to pause and wait for you to confirm each deploy and stow. The message shown is the manual deploy or stow prompt. This is useful when you're testing a new probe or a manual deploy.

## MagLev V4

The MagLev V4 probe by MDD is deployed and activated by powering a built-in electromagnet, which Marlin drives from one output pin.

- Enable `MAGLEV4` and set `MAGLEV_TRIGGER_PIN` to the output that drives the coil. The compile fails without the pin.
- `MAGLEV_TRIGGER_DELAY` (default `15`) is how long the pin stays high to release the probe. The configuration comment warns that changing this risks overheating the coil.
- Deploy pulses the pin high for the delay, then low. Stow calls `maglev_idle()`, which raises Z to 10 mm if it is lower, so the nozzle is clear before the next move.
- Requires `Z_SAFE_HOMING`.

## Touch-MI

Touch-MI is deployed and activated by moving the X axis onto a magnet at the edge of the bed.

- Enable `TOUCH_MI_PROBE`. It requires `Z_SAFE_HOMING`, `TOUCH_MI_RETRACT_Z` (the height the probe retracts to; default `0.5`), and `Z_CLEARANCE_FOR_HOMING` of at least 10.
- It also requires `BABYSTEPPING` with `BABYSTEP_ZPROBE_OFFSET`, `Z_AFTER_PROBING` disabled, and an LCD controller or `EMERGENCY_PARSER`. The endstop hit-state rules for Touch-MI are enforced in `SanityCheck.h`.
- By default the magnet is on the left and the deploy move goes to `X_MIN_POS`. For a magnet on the right, set `TOUCH_MI_DEPLOY_XPOS` (for example `(X_MAX_BED + 2)`). `TOUCH_MI_MANUAL_DEPLOY` replaces the move with an LCD prompt for a manual deploy.
- Stow turns off the Z probe endstop, moves down to `TOUCH_MI_RETRACT_Z`, then returns to the previous Z.

## BD Sensor

The Bed Distance sensor measures the distance from the nozzle to the bed through I²C instead of touching the bed.

- Enable `BD_SENSOR`. Its configuration comment says it needs the `Panda_SoftMasterI2C` library and uses the I²C port.
- `BD_SENSOR_PROBE_NO_STOP` makes the machine probe without stopping at each point.
- It cannot be combined with another probe type (see the rule above).

## BIQU MicroProbe

The MicroProbe is a lightweight, solenoid-driven probe. Two versions exist, and they differ in the state of their trigger output.

- `BIQU_MICROPROBE_V1` triggers HIGH. `BIQU_MICROPROBE_V2` triggers LOW.
- It requires `PROBE_ENABLE_DISABLE` and a `PROBE_ENABLE_PIN`.
- `Z_MIN_PROBE_ENDSTOP_HIT_STATE` must match the version. For V1 it is `HIGH`, or `LOW` when `INVERTED_PROBE_STATE` is enabled. For V2 it is `LOW`, or `HIGH` when `INVERTED_PROBE_STATE` is enabled. `SanityCheck.h` reports a mismatch.

## Sled

A sled-mounted probe, such as the design by Charles Bell, is a switch on a sled that the X carriage docks and picks up at the end of the X axis.

- Enable `Z_PROBE_SLED`. It cannot be used with DELTA kinematics.
- `SLED_DOCKING_OFFSET` (default `0`) is how far past `X_MAX_POS` the X axis travels to pick up the sled. The configuration comment suggests leaving it at 0 or increasing it if the sled does not capture reliably.
- Stow moves X to dock the sled, then releases it. If `SOL1_PIN` is available and `EXT_SOLENOID` is not enabled, the solenoid on `SOL1_PIN` engages and releases the sled.

## Rack-and-pinion

A rack-and-pinion probe, such as the design on the Wilson II, deploys and retracts with X travel alone.

- Enable `RACK_AND_PINION_PROBE`. It requires both `Z_PROBE_DEPLOY_X` and `Z_PROBE_RETRACT_X`. The defaults in the configuration are `X_MIN_POS` for deploy and `X_MAX_POS` for retract.
- Deploy moves X to `Z_PROBE_DEPLOY_X`, and stow moves X to `Z_PROBE_RETRACT_X`.

## Magnetically mounted

A magnetically mounted probe, such as Euclid, Klicky or Klackender, is picked up from a dock by a sequence of XYZ moves. It may also use a servo to lock and release.

- Enable `MAG_MOUNTED_PROBE`. Set `PROBE_DEPLOY_FEEDRATE` and `PROBE_STOW_FEEDRATE` (both default to 133 mm/s).
- Deploy runs the `MAG_MOUNTED_DEPLOY_1` through `MAG_MOUNTED_DEPLOY_5` moves in order. Stow runs `MAG_MOUNTED_STOW_1` through `MAG_MOUNTED_STOW_5`. Unused entries are zero moves. The coordinates are specific to your dock, so copy the example config for your printer rather than using the defaults.
- For a servo-operated probe, set `MAG_MOUNTED_PROBE_SERVO_NR` and `MAG_MOUNTED_PROBE_SERVO_ANGLES` (deployed angle, then stowed angle). Deploy and stow both follow the same pattern: the servo moves to the first angle before the XYZ moves and to the second angle after them.
- Requires `Z_SAFE_HOMING` if the probe is used to home Z.

## Error messages

| Message | Cause | Fix |
|---|---|---|
| `Please enable only one probe option` | Two probe types are enabled | Keep one probe type in `Configuration.h` |
| `MAGLEV4 requires MAGLEV_TRIGGER_PIN to be defined.` | The trigger pin is not set | Define `MAGLEV_TRIGGER_PIN` |
| `MAGLEV4 requires Z_SAFE_HOMING.` | `Z_SAFE_HOMING` is off | Enable `Z_SAFE_HOMING` |
| `TOUCH_MI_PROBE requires Z_SAFE_HOMING.` | `Z_SAFE_HOMING` is off | Enable `Z_SAFE_HOMING` |
| `TOUCH_MI_PROBE requires TOUCH_MI_RETRACT_Z.` | `TOUCH_MI_RETRACT_Z` is not defined | Define it |
| `TOUCH_MI_PROBE requires Z_AFTER_PROBING to be disabled.` | `Z_AFTER_PROBING` is on | Disable it |
| `TOUCH_MI_PROBE requires Z_CLEARANCE_FOR_HOMING >= 10.` | Clearance is too small | Raise `Z_CLEARANCE_FOR_HOMING` to 10 or more |
| `TOUCH_MI_PROBE requires BABYSTEPPING with BABYSTEP_ZPROBE_OFFSET.` | Babystepping options are off | Enable both |
| `BIQU MicroProbe requires PROBE_ENABLE_DISABLE.` | The enable/disable option is off | Enable `PROBE_ENABLE_DISABLE` |
| `BIQU MicroProbe requires a PROBE_ENABLE_PIN.` | The pin is not defined | Define `PROBE_ENABLE_PIN` for your board |
| `RACK_AND_PINION_PROBE requires Z_PROBE_DEPLOY_X and Z_PROBE_RETRACT_X.` | One or both positions are missing | Define both |
| `You cannot use Z_PROBE_SLED with DELTA.` | A sled was enabled on a delta printer | Use a different probe type |
| `MAG_MOUNTED_PROBE requires Z_SAFE_HOMING if it's being used to home Z.` | The probe homes Z without `Z_SAFE_HOMING` | Enable `Z_SAFE_HOMING` |

## Pitfalls

- A probe that moves the X axis (sled, rack-and-pinion, Touch-MI) depends on accurate `X_MIN_POS` and `X_MAX_POS`. If those are wrong, the deploy move lands in the wrong place. See [Homing](/docs/features/homing.html).
- The probe offsets in `NOZZLE_TO_PROBE_OFFSET` still apply. Measure them after any change to deploy or stow positions. See [Z Offset and Babystepping](/docs/features/z_offset_babystepping.html).
- Settings for each type are listed on the [probes settings page](/docs/settings/probes.html).
