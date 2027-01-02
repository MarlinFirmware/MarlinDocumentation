---
tag: m0218p
title: "M218: Set Pen Offset"
short_title: Set Pen Offset
brief: Set the tip offset of a pen (plotter pen changer)
author: thinkyhead

parent: G-code Commands
group: calibration
since: 2.1.3.2
requires: PEN_CHANGER
eeprom: true

codes: [ M218 ]
related: [ T0, M500, M503 ]

notes:
- This page describes `M218` in a `PEN_CHANGER` build. For nozzles see [`M218`: Set Hotend Offset](/docs/gcode/M218.html).
- The offset is how far the pen's tip is from where the carriage expects it, in the current units, positive in the + direction of the axis. Marlin shifts the carriage by that much so every pen draws at the same coordinates.
- Changing the offset of the pen on the carriage doesn't move it. The reported position changes instead, so it stays that of the tip.
- Dock moves during a pen change ignore the offsets.
- With no parameters, `M218` lists the offsets of all pens, as `M218 T0 X0.00 Y0.00` and so on.
- If `EEPROM_SETTINGS` is enabled, the offsets are saved with [`M500`](/docs/gcode/M500.html), loaded with [`M501`](/docs/gcode/M501.html), and reset to 0 with [`M502`](/docs/gcode/M502.html). [`M503`](/docs/gcode/M503.html) also lists them.

parameters:

- tag: T
  optional: true
  description: Pen number, from 0 to `PEN_CHANGER_PENS` - 1. The pen on the carriage by default. Without `T` and with no pen on the carriage, `M218` answers `Invalid pen -1`.
  values:
  - tag: pen
    type: int

- tag: X
  optional: true
  description: Pen tip X offset
  values:
  - tag: offset
    type: float

- tag: Y
  optional: true
  description: Pen tip Y offset
  values:
  - tag: offset
    type: float

examples:

- pre: Pen 1 draws 0.4mm to the right of and 0.2mm in front of pen 0. Set its offset and save it.
  code:
  - M218 T1 X0.4 Y-0.2
  - M500

- pre: List the offsets of all pens
  code: M218

---

With [`PEN_CHANGER`](/docs/settings/plotter.html#PEN_CHANGER), `M218` sets the offset of each pen's tip, so that all the pens in the dock draw at the same place. See [Pen Offsets](/docs/printers/plotters.html#pen-offsets) for how to measure them.
