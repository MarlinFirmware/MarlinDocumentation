---
tag: t0002
title: "T0-T15: Change Pen"
short_title: Change Pen
brief: Put back the held pen and pick up another one (plotter pen changer)
author: thinkyhead

parent: G-code Commands
group: control
since: 2.1.3.2
requires: PEN_CHANGER

codes: [ T0, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, T11, T12, T13, T14, T15 ]
related: [ M218, M280, G28 ]

notes:
- This page describes `T` in a `PEN_CHANGER` build. For extruders and other tools see [`T0-T7`: Select or Report Tool](/docs/gcode/T.html).
- The pen changer has been tested only in the simulator. See [Pen Changer](/docs/printers/plotters.html#pen-changer).
- X and Y must be homed before a pen change, or `T` answers `Home XY before changing pens`. `S1` needs no homing.
- The pen stays up after a change. Lower it with [`M280`](/docs/gcode/M280.html) and `PEN_DOWN_ANGLE`.
- Marlin assumes no pen at power-up. If one is already on the carriage, tell Marlin with `T<n> S1`.
- If a move is cut short (for example by [`M410`](/docs/gcode/M410.html)), Marlin answers `Pen change stopped. Check the carriage, then set the pen with T<n> S1`.
- The number of pens is `PEN_CHANGER_PENS` (1 to 16). A pen number outside -1 to `PEN_CHANGER_PENS` - 1 gives `Invalid pen <n>`.

parameters:

- tag: S
  optional: true
  description: With `S1`, don't move. Only record which pen the carriage holds, keeping the position that of the new pen's tip.
  values:
  - tag: 1
    type: bool

examples:

- pre: Change to pen 3, then lower it at the start of the next line
  code:
  - T3
  - G0 X40 Y60
  - M280 P0 S168

- pre: Put the pen back in the dock and leave the carriage empty
  code: T-1

- pre: Report the pen on the carriage
  code: T
  post: "Marlin replies `echo:Active Pen: 3`, or `-1` when the carriage is empty."

- pre: Pen 2 was put on the carriage by hand
  code: T2 S1

---

With [`PEN_CHANGER`](/docs/settings/plotter.html#PEN_CHANGER), `T` changes the pen on a plotter's carriage. `T<n>` waits for the moves ahead of it to finish, raises the pen to `PEN_UP_ANGLE`, puts the held pen back in its holder, picks up pen `<n>`, and returns with the pen raised to where the tip was before the change (or to the edge of the dock area if that point is inside it). If pen `<n>` is already on the carriage, it only reports it. `T-1` puts the pen back and leaves the carriage empty, and `T` alone reports the pen on the carriage.

See [Pen Changer](/docs/printers/plotters.html#pen-changer) for the setup and the sequence of moves.
