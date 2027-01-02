---
title: Plotter
parent: Settings
layout: setting
section: plotter
settings:
- name: PEN_UP_ANGLE
  since: 2.1.3.2
  brief: 'Servo angle for pen up. Used by the Pen Up menu item and by PEN_CHANGER. Defaults to 90, or 150 with PEN_CHANGER.'
  file: Configuration.h
  type: int
  default: 90
  units: degrees
  disabled: true
  comment: Pen lift servo angles, used by `PEN_UP_DOWN_MENU` and `PEN_CHANGER`
- name: PEN_DOWN_ANGLE
  since: 2.1.3.2
  brief: 'Servo angle for pen down. Used by the Pen Down menu item. Defaults to 50, or 168 with PEN_CHANGER.'
  file: Configuration.h
  type: int
  default: 50
  units: degrees
  disabled: true
  comment: (degrees)
- name: PEN_CHANGER
  since: 2.1.3.2
  brief: 'Change pens automatically from a passive dock on an XY or CoreXY plotter. Tested only in the simulator.'
  file: Configuration.h
  type: switch
  disabled: true
  comment: |-
    Pen Changer for plotters with CoreXY or Cartesian motion

    Pens wait in a passive dock at one side of the machine. The pen lift servo works the latch: lower to pick up a pen, raise all the way to let one go.

    T0-T&lt;n&gt;  Change pens    T-1  Dock the pen    T&lt;n&gt; S1  The carriage holds pen &lt;n&gt;

    - `M218` Set pen tip offsets

    Requires EXTRUDERS 0, a servo, and `SERVO_DELAY` long enough for the lift to move. XY must be homed before pens can be changed. So that G28 can't run into the pens, the dock axis must home away from the dock and home first (`HOME_Y_BEFORE_X` for a Y dock), with no `QUICK_HOME`.
- name: PEN_CHANGER_PENS
  since: 2.1.3.2
  brief: 'Number of pen holders in the dock, from 1 to 16.'
  file: Configuration.h
  type: int
  default: 8
  requires: PEN_CHANGER
- name: PEN_CHANGER_SERVO_NR
  since: 2.1.3.2
  brief: 'Index of the pen-lift servo, which also works the latch.'
  file: Configuration.h
  type: int
  default: 0
  requires: PEN_CHANGER
  comment: Index of the pen lift servo
- name: PEN_CHANGER_ENGAGE_ANGLE
  since: 2.1.3.2
  brief: 'Servo angle that lowers onto a docked pen to latch it. An estimate; set it for your mechanism.'
  file: Configuration.h
  type: int
  default: 168
  units: degrees
  requires: PEN_CHANGER
  comment: (degrees) Lowered, to latch onto a docked pen
- name: PEN_CHANGER_RELEASE_ANGLE
  since: 2.1.3.2
  brief: 'Servo angle, raised all the way, that lets a pen go and passes over docked pens. An estimate; set it for your mechanism.'
  file: Configuration.h
  type: int
  default: 95
  units: degrees
  requires: PEN_CHANGER
  comment: (degrees) Raised all the way, to unlatch
- name: PEN_CHANGER_DOCK_AXIS
  since: 2.1.3.2
  brief: 'The axis that moves into the dock, X or Y.'
  file: Configuration.h
  default: Y
  requires: PEN_CHANGER
  comment: Axis that moves into the dock, X or Y
- name: PEN_CHANGER_DOCK_POS
  since: 2.1.3.2
  brief: 'Carriage position on the dock axis when seated in a holder.'
  file: Configuration.h
  type: int
  default: 0
  units: mm
  requires: PEN_CHANGER
  comment: (mm) Carriage position on DOCK_AXIS when seated in the dock
- name: PEN_CHANGER_SLOT_POS
  since: 2.1.3.2
  brief: 'Position of each pen holder on the other axis, one per pen.'
  file: Configuration.h
  type: int[]
  default: '{ 25, 50, 75, 100, 125, 150, 175, 200 }'
  units: mm
  requires: PEN_CHANGER
  comment: (mm) Pen positions on the other axis
- name: PEN_CHANGER_CLEARANCE
  since: 2.1.3.2
  brief: 'Distance from the dock where the carriage can move along the row without touching docked pens.'
  file: Configuration.h
  type: int
  default: 30
  units: mm
  requires: PEN_CHANGER
  comment: (mm) Distance from the dock where the carriage can pass docked pens
- name: PEN_CHANGER_FEEDRATE
  since: 2.1.3.2
  brief: 'Speed of travel to and from the dock, in mm/min.'
  file: Configuration.h
  type: int
  default: 6000
  units: mm/min
  requires: PEN_CHANGER
  comment: (mm/min) Travel to and from the dock
- name: PEN_CHANGER_DOCK_FEEDRATE
  since: 2.1.3.2
  brief: 'Speed into and out of a holder, in mm/min.'
  file: Configuration.h
  type: int
  default: 1200
  units: mm/min
  requires: PEN_CHANGER
  comment: (mm/min) Into and out of the dock
---

Options for pen plotters: the pen-lift servo angles, and the pen changer, which picks pens up from a dock at one side of an XY or CoreXY plotter.

See [Pen Plotters](/docs/printers/plotters.html) for lifting the pen, and [Pen Changer](/docs/printers/plotters.html#pen-changer) for the dock, its homing requirements, [`T`](/docs/gcode/T-pen-changer.html) and [`M218`](/docs/gcode/M218-pen-changer.html).

{: .warning }
> The pen changer has been tested only in the simulator. The default servo angles and dock dimensions are estimates.
