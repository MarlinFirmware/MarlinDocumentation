---
title: Rotary Delta
description: "Delta robots: three motors on a fixed base each swing an arm, and rods from the arms carry the nozzle. Beta support."
parent: Printer Types
nav_order: 3.5
toc: true
back_to_top: true
---

# Rotary Delta Printers

**Beta.** Rotary Delta support is new in Marlin 2.1.3.2 and has only been tested in the simulator. Nobody has
run it on a real machine yet. If you build or convert one, please tell us how it went by
[opening an issue](https://github.com/MarlinFirmware/Marlin/issues/new/choose) or posting on the Marlin Discord,
with your configuration and what worked or didn't.
{: .warning }

A rotary delta is a "delta robot." Three motors sit on a fixed base above the bed, and each one turns an upper
arm up and down. A pair of parallel rods (the lower arm) joins the end of each upper arm to the effector that
carries the nozzle. Turning the three arms together moves the nozzle anywhere in the space under the base,
and the parallel rods keep the effector level. It works like a linear [Delta](delta.html), except that each
tower's sliding carriage is replaced by a swinging arm.

## How a Rotary Delta Moves

The arms are placed like the towers of a linear delta:

| Arm | Position | Stepper |
|-----|----------|---------|
| A | Front left | X |
| B | Front right | Y |
| C | Back | Z |

Since the motors turn arms, the X, Y, and Z steppers move in **degrees**, not millimeters:
steps/unit (`DEFAULT_AXIS_STEPS_PER_UNIT`, [`M92`](/docs/gcode/M092.html)) is in steps per degree, max feedrate
in °/s, max acceleration in °/s², and jerk in °/s. Arm angles are measured from horizontal, with positive angles
above it. G-code positions are still in millimeters at the nozzle. Marlin cuts every move into short segments
(`M665 S` segments per second) and works out the three arm angles for each one.

Like other machines that need this conversion, a rotary delta needs `CLASSIC_JERK`. Marlin stops the build with
an error without it. See [Motion limits on non-Cartesian machines](/docs/settings/kinematics.html#motion-limits-on-non-cartesian-machines).

## Homing

Each arm homes **upward** to a MAX endstop, so `X_HOME_DIR`, `Y_HOME_DIR`, and `Z_HOME_DIR` must all be 1.
[`G28`](/docs/gcode/G028.html) always homes all three arms together, at the Z homing feedrate, then homes each
arm on its own. At home every arm is at the home angle (`M665 T`) plus its own trim (`M665 A`, `B`, `C`), and
the nozzle is above the bed center, at a height that comes from the arm geometry.

Changing the geometry with `M665` marks the machine as not homed, so run `G28` again after any change.

## Configuration

Enable `ROTARY_DELTA` in `Configuration.h` (it is disabled by default) and set the geometry. All of the options
are described on the [Rotary Delta settings](/docs/settings/rotary_delta.html) page.

| Setting | M665 | What it is |
|---------|------|------------|
| `ROTARY_DELTA_HEIGHT` | `H` | Height of the arm pivots above the bed, less the distance from the effector's rod joints down to the nozzle (mm) |
| `ROTARY_DELTA_BASE_RADIUS` | `R` | Distance from the bed center axis to the arm pivots (mm) |
| `ROTARY_DELTA_EFFECTOR_RADIUS` | `E` | Distance from the effector center to its rod joints (mm) |
| `ROTARY_DELTA_UPPER_ARM` | `U` | Length of the upper arms, from the pivot to the rod joints (mm) |
| `ROTARY_DELTA_LOWER_ARM` | `L` | Length of the rods, between joint centers (mm) |
| `ROTARY_DELTA_HOME_ANGLE` | `T` | Arm angle at the endstops (°) |
| `ROTARY_DELTA_ANGLE_TRIM` | `A` `B` `C` | Added to the home angle of each arm (°) |
| `DEFAULT_SEGMENTS_PER_SECOND` | `S` | Segments per second |
| `ROTARY_DELTA_MIN_ANGLE` | | The lowest angle the arms may turn to (°) |
| `PRINTABLE_RADIUS` | | Radius of the area the nozzle may move in (mm) |

The bed center must be at X0 Y0: set `X_MIN_POS` and `Y_MIN_POS` to `-PRINTABLE_RADIUS` and `X_MAX_POS` and
`Y_MAX_POS` to `PRINTABLE_RADIUS`.

Use [`M665`](/docs/gcode/M665-rotary-delta.html) to change the geometry while the machine runs, and
[`M500`](/docs/gcode/M500.html) to save it. Note that the `M665` letters are not the same as on a linear delta.

### What the build refuses

Marlin stops the build with an error if `ROTARY_DELTA` is combined with any of these:

- Another kinematic type (`DELTA`, `SCARA`, `COREXY`, etc.), or more or fewer than three axes.
- Any axis homing to MIN. All three arms home to MAX.
- `BABYSTEPPING`.
- More than one hotend with hotend offsets.
- `INDIVIDUAL_AXIS_HOMING_MENU`.
- `AUTO_BED_LEVELING_UBL` or `MESH_BED_LEVELING`. Use `AUTO_BED_LEVELING_BILINEAR`, `AUTO_BED_LEVELING_LINEAR`,
  or `AUTO_BED_LEVELING_3POINT`. With a grid, `GRID_MAX_POINTS_X` and `GRID_MAX_POINTS_Y` must be odd.
- `X_DUAL_ENDSTOPS`, `Y_DUAL_ENDSTOPS`, or `Z_MULTI_ENDSTOPS`.
- `FT_MOTION` or Input Shaping.
- `SENSORLESS_PROBING` or `Z_PROBE_SLED`.
- `DISABLE_X`, `DISABLE_Y`, or `DISABLE_Z` (the arms may fall when the motors are off).
- `STEALTHCHOP_XY` without `STEALTHCHOP_Z`, or the other way round.
- `SENSORLESS_HOMING` without StallGuard on all three arm drivers, or without both `STEALTHCHOP_XY` and `STEALTHCHOP_Z`.
- Junction Deviation instead of `CLASSIC_JERK`.

It also checks the geometry: `ROTARY_DELTA_MIN_ANGLE` must be below `ROTARY_DELTA_HOME_ANGLE`, both must be from
-90° to 90°, `ROTARY_DELTA_EFFECTOR_RADIUS` must be less than the base radius plus the upper arm, and
`ROTARY_DELTA_LOWER_ARM` must be longer than `ROTARY_DELTA_UPPER_ARM`.

Every build with `ROTARY_DELTA` also shows a warning that the feature is in beta and asks you to report your results.

## Known Limits

These are known issues in the beta:

- A move the arms can't reach is skipped, with no message. For example, `G1 X50` right after `G28` does nothing,
  because the arms are at the top of their travel and can't reach out that far at that height.
- If an arc (`G2`/`G3`) goes out of reach, the arms stop at their limits, but the position Marlin reports is wrong
  until the next move that is in reach.
- Geometry changed from the LCD (*Configuration* > *Motion* > *Kinematics Settings*: Height, Home Angle, and
  the arm trims) is not checked the way `M665` values are, so the LCD can set values that don't work.

## Example Configurations

- [IcePick Delta](https://github.com/MarlinFirmware/Configurations/tree/bugfix-2.1.x/config/examples/RotaryDelta/IcePick).
  This configuration has not been run on a real IcePick Delta.
- [Rotary Delta](https://github.com/MarlinFirmware/Configurations/tree/bugfix-2.1.x/config/examples/Simulator/Rotary%20Delta)
  for the [Marlin Simulator](simulator.html).

## Related

- [`M665`: Rotary Delta Configuration](/docs/gcode/M665-rotary-delta.html)
- [Rotary Delta settings](/docs/settings/rotary_delta.html)
- [Delta printers](delta.html)
- [Kinematics settings](/docs/settings/kinematics.html)
