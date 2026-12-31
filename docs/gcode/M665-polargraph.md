---
tag: m0665c
title: "M665: Polargraph Configuration"
group: calibration
short_title: Polargraph Configuration
brief: Set Polargraph drawing area, belt length and segment rate
author: thinkyhead

parent: G-code Commands
requires: POLARGRAPH
eeprom: true

notes: |
  - The motors are at the top corners of the drawing area, (`L`,`T`) and (`R`,`T`). The defaults come from `X_MIN_POS`, `X_MAX_POS`, `Y_MIN_POS` and `Y_MAX_POS`.
  - `H` is used only to check whether a point is in reach. It doesn't change the position set by `G28`, which comes from `MANUAL_Y_HOME_POS`.
  - After changing `L`, `R` or `T`, home with `G28` and set the true home position with `G92`. See [Calibrating](/docs/printers/plotters.html#calibrating).

codes: [ M665 ]
related: [ G28, G92, M500 ]

parameters:

- tag: S
  optional: true
  description: Segments per second
  values:
  - type: float
    tag: segments-per-second

- tag: L
  optional: true
  description: Left edge of the drawing area (minimum X), where the left motor is
  values:
  - type: float
    tag: linear

- tag: R
  optional: true
  description: Right edge of the drawing area (maximum X), where the right motor is
  values:
  - type: float
    tag: linear

- tag: T
  optional: true
  description: Top edge of the drawing area (maximum Y), the height of the motors
  values:
  - type: float
    tag: linear

- tag: B
  optional: true
  description: Bottom edge of the drawing area (minimum Y)
  values:
  - type: float
    tag: linear

- tag: H
  optional: true
  description: Maximum belt length, the belt length at full extension
  values:
  - type: float
    tag: linear

examples:
- pre: Set the motors 670mm apart, centered on X0
  code: M665 L-335 R335
- pre: Report the current settings
  code: M665

---

Set the geometry of a [hanging plotter (Polargraph)](/docs/printers/plotters.html#hanging-plotter-polargraph), or report it when no parameters are given. The report line looks like `M665 S5.00 L-325.00 R325.00 T500.00 B-500.00 H1035.00`.
