---
title: Rotary Delta
parent: Settings
layout: setting
section: rotary delta
settings:
- name: ROTARY_DELTA
  file: Configuration.h
  type: switch
  disabled: true
  since: 2.1.3.2
  brief: Rotary Delta (delta robot) kinematics. Beta, tested only in the simulator.
  comment: |-
    Rotary Delta kinematics - BETA

    Tested only in the simulator so far. Use with caution and test thoroughly.

    A "delta robot". Three motors on a fixed base above the bed each turn an upper arm. A pair of parallel rods (the lower arm) joins each upper arm to the effector.

    The arms are placed like the towers of a DELTA: A at the front left, B at the front right, C at the back. Each arm homes upward to a MAX endstop.

    The A, B, and C steppers turn in degrees, so `DEFAULT_AXIS_STEPS_PER_UNIT` is in steps/°, `DEFAULT_MAX_FEEDRATE` is in °/s, `DEFAULT_MAX_ACCELERATION` is in °/s², and so on for XYZ. Arm angles are measured from horizontal, with positive angles above it.

    - `G28` homes all three arms at the Z homing feedrate.
- name: DEFAULT_SEGMENTS_PER_SECOND
  file: Configuration.h
  type: int
  default: 200
  requires: ROTARY_DELTA
  comment: Make straight lines from many short moves (linear interpolation). This is a trade-off between visible corners (not enough segments) and processor overload (too many expensive trigonometry calls).
- name: PRINTABLE_RADIUS
  file: Configuration.h
  type: float
  default: 90.0
  units: mm
  requires: ROTARY_DELTA
  comment: Radius of the area the nozzle may move in
- name: ROTARY_DELTA_BASE_RADIUS
  file: Configuration.h
  type: float
  default: 100.0
  units: mm
  requires: ROTARY_DELTA
  comment: Distance from the bed center axis to the arm pivots. Set with M665 R.
- name: ROTARY_DELTA_EFFECTOR_RADIUS
  file: Configuration.h
  type: float
  default: 40.0
  units: mm
  requires: ROTARY_DELTA
  comment: Distance from the effector center to its rod joints. Set with M665 E.
- name: ROTARY_DELTA_UPPER_ARM
  file: Configuration.h
  type: float
  default: 120.0
  units: mm
  requires: ROTARY_DELTA
  comment: Length of the upper arms, from the pivot to the rod joints. Set with M665 U.
- name: ROTARY_DELTA_LOWER_ARM
  file: Configuration.h
  type: float
  default: 300.0
  units: mm
  requires: ROTARY_DELTA
  comment: Length of the rods, between joint centers. Set with M665 L.
- name: ROTARY_DELTA_HEIGHT
  file: Configuration.h
  type: float
  default: 350.0
  units: mm
  requires: ROTARY_DELTA
  comment: Height of the arm pivots above the bed, less the distance from the effector's rod joints down to the nozzle. Set with M665 H.
- name: ROTARY_DELTA_HOME_ANGLE
  file: Configuration.h
  type: float
  default: 40.0
  units: °
  requires: ROTARY_DELTA
  comment: Arm angle at the endstops. Set with M665 T.
- name: ROTARY_DELTA_ANGLE_TRIM
  file: Configuration.h
  type: float[]
  default: '{ 0.0, 0.0, 0.0 }'
  units: °
  requires: ROTARY_DELTA
  comment: Added to the home angle of each arm. Set with M665 A B C.
- name: ROTARY_DELTA_MIN_ANGLE
  file: Configuration.h
  type: float
  default: -75.0
  units: °
  requires: ROTARY_DELTA
  comment: The lowest angle the arms may turn to
---

Options in the `rotary delta` section of the Marlin configuration files.

**Beta.** `ROTARY_DELTA` is new in Marlin 2.1.3.2 and has only been tested in the simulator. If you have a real machine, please [report your results](https://github.com/MarlinFirmware/Marlin/issues/new/choose). See [Rotary Delta printers](/docs/printers/rotary_delta.html) for how the machine moves and homes, the options the build refuses, and the known limits.
{: .warning }

The X, Y, and Z steppers turn arms A (front left), B (front right), and C (back), so their steps/unit, feedrate, acceleration, and jerk are in degrees. G-code positions stay in millimeters. Each arm homes upward to a MAX endstop, and `CLASSIC_JERK` is required. The geometry can be changed with [`M665`](/docs/gcode/M665-rotary-delta.html) and saved with `M500`.
