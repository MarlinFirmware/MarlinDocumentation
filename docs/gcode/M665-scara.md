---
tag: m0665b
title: "M665: SCARA Configuration"
group: calibration
short_title: SCARA Configuration
brief: Set SCARA geometry values
author: ManuelMcLure

parent: G-code Commands
requires: SCARA|AXEL_TPARA
eeprom: true

notes: |
  - `P`, `T`, and `Z` are not available with `NO_HOME_OFFSETS`.
  - TPARA uses this command too.

codes: [ M665 ]

parameters:

- tag: S
  optional: true
  description: Segments per second
  values:
  - type: float
    tag: segments-per-second

- tag: P
  optional: true
  description: Theta-Psi offset, added to the shoulder (A/X) angle
  values:
  - type: float
    tag: theta-pi-offset

- tag: T
  optional: true
  description: Theta offset, added to the elbow (B/Y) angle
  values:
  - type: float
    tag: theta-offset

- tag: Z
  optional: true
  description: Z home offset, added to Z
  values:
  - type: float
    tag: z-offset

- tag: A
  optional: true
  description: Theta-Psi offset, alias for `P`
  values:
  - type: float
    tag: theta-pi-offset

- tag: X
  optional: true
  description: Theta-Psi offset, alias for `P`
  values:
  - type: float
    tag: theta-pi-offset

- tag: B
  optional: true
  description: Theta offset, alias for `T`
  values:
  - type: float
    tag: theta-offset

- tag: Y
  optional: true
  description: Theta offset, alias for `T`
  values:
  - type: float
    tag: theta-offset

---

Configure SCARA geometry values, or report them when no parameters are given. The report line looks like `M665 S200.00 P0.00 T0.00 Z0.00`. Only one of `A`, `P`, `X` and one of `B`, `T`, `Y` may be given at a time.
