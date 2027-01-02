---
tag: m0665d
title: "M665: Rotary Delta Configuration"
group: calibration
short_title: Rotary Delta Configuration
brief: Set Rotary Delta geometry values (beta)
since: 2.1.3.2
author: ellensp

parent: G-code Commands
requires: ROTARY_DELTA
eeprom: true

notes: |
  - **Beta.** `ROTARY_DELTA` has only been tested in the simulator. If you have a real machine, please [report your results](https://github.com/MarlinFirmware/Marlin/issues/new/choose). See [Rotary Delta printers](/docs/printers/rotary_delta.html).
  - The letters are not the same as `M665` on a linear [Delta](/docs/gcode/M665.html).
  - If any value is unusable, Marlin replies `M665 values out of range` and changes nothing. The new geometry must give a home position above the bed that the arms can reach, the bed center (X0 Y0 Z0) must be in reach, and each arm's home angle (`T` plus its trim) must be above `ROTARY_DELTA_MIN_ANGLE` and below 90°. `U`, `L`, and `R` must be greater than 0, `E` can't be negative, and `S` must be at least 1.
  - Any accepted change marks the machine as not homed. Run `G28` after changing the geometry.
  - Save the values with `M500`.
  - The values in the LCD *Kinematics Settings* menu are not checked this way.

codes: [ M665 ]

parameters:

- tag: H
  optional: true
  description: Height of the arm pivots above the bed, less the distance from the effector's rod joints down to the nozzle (`ROTARY_DELTA_HEIGHT`)
  values:
  - type: float
    tag: linear

- tag: R
  optional: true
  description: Base radius, from the bed center axis to the arm pivots (`ROTARY_DELTA_BASE_RADIUS`)
  values:
  - type: float
    tag: linear

- tag: E
  optional: true
  description: Effector radius, from the effector center to its rod joints (`ROTARY_DELTA_EFFECTOR_RADIUS`)
  values:
  - type: float
    tag: linear

- tag: U
  optional: true
  description: Upper arm length, from the pivot to the rod joints (`ROTARY_DELTA_UPPER_ARM`)
  values:
  - type: float
    tag: linear

- tag: L
  optional: true
  description: Lower arm (rod) length, between joint centers (`ROTARY_DELTA_LOWER_ARM`)
  values:
  - type: float
    tag: linear

- tag: T
  optional: true
  description: Arm angle at the endstops, in degrees (`ROTARY_DELTA_HOME_ANGLE`)
  values:
  - type: float
    tag: degrees

- tag: S
  optional: true
  description: Segments per second (`DEFAULT_SEGMENTS_PER_SECOND`)
  values:
  - type: float
    tag: segments-per-second

- tag: A
  optional: true
  description: Arm A (front left) home angle trim, in degrees
  values:
  - type: float
    tag: degrees

- tag: B
  optional: true
  description: Arm B (front right) home angle trim, in degrees
  values:
  - type: float
    tag: degrees

- tag: C
  optional: true
  description: Arm C (back) home angle trim, in degrees
  values:
  - type: float
    tag: degrees

examples:
- pre: Report the current geometry
  code: M665
- pre: Set the rod length, then home and save
  code:
  - M665 L300
  - G28
  - M500

---

Set the geometry of a Rotary Delta machine, or report it when no parameters are given. The report line looks like
`M665 H350.00 R100.00 E40.00 U120.00 L300.00 T40.00 S200.00 A0.00 B0.00 C0.00`.
