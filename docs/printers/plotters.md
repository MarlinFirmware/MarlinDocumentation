---
title: Pen Plotters
description: Drawing machines that move a pen over paper. An XY plotter, a hanging plotter (Polargraph), or a pen on a polar machine.
parent: Printer Types
nav_order: 6
toc: true
back_to_top: true
---

# Pen Plotters

A pen plotter draws instead of printing. It moves a pen over a sheet of paper, or a wall, and lifts the pen
between lines. There is no extruder and no heater. Marlin can drive three kinds:

| Type | How it moves | Kinematics option |
|---|---|---|
| [XY plotter](#xy-plotter) | A gantry moves the pen in X and Y, like a Cartesian printer without the hot end. | none (Cartesian) |
| [Hanging plotter](#hanging-plotter-polargraph) | The pen hangs from two belts, one from each top corner of the drawing area. | [`POLARGRAPH`](/docs/settings/polargraph.html#POLARGRAPH) |
| [Polar plotter](#polar-plotter) | The paper turns on a round table while the pen moves along a radius. | [`POLAR`](/docs/settings/polar.html#POLAR) |

All three lift the pen the same way, so that comes first.

You can try all three in the [Marlin Simulator](simulator.html) before building one. The plotter models need
the simulator from Marlin `bugfix-2.1.x`; they are not in a Marlin release yet.

## Lifting the Pen

The pen goes up and down on a servo or a solenoid. Marlin has no "pen" axis for this: your drawing program
sends a G-code command to raise or lower it.

### With a Servo

Set [`NUM_SERVOS`](/docs/settings/servos.html#NUM_SERVOS) to 1 and use [`M280`](/docs/gcode/M280.html):

```gcode
M280 P0 S90   ; pen up
M280 P0 S50   ; pen down
```

These are the angles the "Pen Up" and "Pen Down" menu items use. Find the right angles for your pen holder
by trying a few values. [`PEN_UP_DOWN_MENU`](/docs/settings/polargraph.html#PEN_UP_DOWN_MENU) adds the two
items to the LCD menu. It is in the `POLARGRAPH` part of `Configuration.h`, so on another kind of plotter
define it yourself.

On a hanging plotter, `M280` also takes `T`, the time in milliseconds for the servo to sweep to the new angle
(up to 10000). A slow sweep sets the pen down gently.

### With a Solenoid

Enable [`MANUAL_SOLENOID_CONTROL`](/docs/settings/extruder.html#MANUAL_SOLENOID_CONTROL) and define `SOL0_PIN`
for the pin that drives the solenoid. Then [`M380`](/docs/gcode/M380.html) `S0` switches it on and
[`M381`](/docs/gcode/M381.html) `S0` switches it off. Whether "on" means pen up or pen down depends on your
mechanism.

`MANUAL_SOLENOID_CONTROL` sits inside the parking extruder section of `Configuration.h`, so it does nothing
there unless a parking extruder is enabled. On a plotter, add your own `#define MANUAL_SOLENOID_CONTROL`
outside that section.

### Wait for the Moves to Finish

Marlin runs commands as soon as it reads them, while the moves before them are still waiting in the
planner. A pen command that doesn't wait lifts or drops the pen while the plotter is still busy with
earlier lines. Put [`M400`](/docs/gcode/M400.html) before every pen command:

```gcode
G1 X40 Y40 F3000
M400          ; wait for the line to finish
M280 P0 S90   ; pen up
G4 P150       ; optional: more settle time than SERVO_DELAY
G0 X80 Y10
```

- `M280` waits only in a `POLARGRAPH` build. On an XY or polar plotter it sets the servo angle, pauses for
  [`SERVO_DELAY`](/docs/settings/servos.html#SERVO_DELAY) (300 ms by default), and goes on without waiting
  for the moves ahead of it.
- `M380` and `M381` never wait for moves and have no delay at all, so a solenoid pen can get even further
  out of step.

Without `M400`, the pen goes up or down at the wrong place in the drawing: lines start or stop early or
late, or go missing.

After the pen command, give the pen time to arrive before the next move. For a servo,
[`SERVO_DELAY`](/docs/settings/servos.html#SERVO_DELAY) makes each servo command wait that many
milliseconds. A solenoid has no such delay, so add a short [`G4`](/docs/gcode/G004.html) pause. Set your
drawing program to emit `M400` and any pause around each pen command.

## XY Plotter

[![A simulated XY plotter: a gantry over a sheet of paper, with a servo-lifted pen drawing a spirograph pattern](/assets/images/printers/sim-plotter-xy.jpg){: .framed }](/assets/images/printers/sim-plotter-xy.jpg "An XY plotter, rendered in the Marlin Simulator. A servo lifts the pen between lines."){: .zoom .float-right }

An XY plotter is a [Cartesian](cartesian.html) machine with a pen in place of the hot end. Configure X and Y
as for any Cartesian printer, then remove everything to do with printing:

- Set [`EXTRUDERS`](/docs/settings/extruder.html#EXTRUDERS) to 0.
- Disable the hot end and bed: set the temperature sensors to 0 and turn off the options that need them
  (thermal protection, preheat, PID, filament runout, and so on).
- Cut the per-axis lists, such as `DEFAULT_AXIS_STEPS_PER_UNIT` and `DEFAULT_MAX_FEEDRATE`, to three
  values, X, Y and Z, since there is no E axis.

The [Polargraph example](https://github.com/MarlinFirmware/Configurations/tree/import-2.1.x/config/examples/Polargraph)
already uses `EXTRUDERS 0`, so it shows which options to turn off. Z, if your plotter has it, can lift the
pen in place of a servo.

### More Than One Pen

With `EXTRUDERS 0` there are no tools, so `T0`, `T1` and so on do nothing useful. If you want numbered pens
there is a workaround: set `EXTRUDERS` to the number of pens, enable
[`SINGLENOZZLE`](/docs/settings/extruder.html#SINGLENOZZLE), and set
[`TEMP_SENSOR_0`](/docs/settings/temperature_sensors.html#TEMP_SENSOR_0) to 998, a dummy sensor that always
reads a fixed temperature (`DUMMY_THERMISTOR_998_VALUE`, 25°C by default). With `EXTRUDERS 4`, Marlin then
accepts `T0` to `T3` for four pens. It is a workaround, not a pen-changer feature:
the swap itself is up to you.

## Hanging Plotter (Polargraph)

A hanging plotter, or Polargraph, hangs the pen from two belts over a vertical drawing surface such as a
whiteboard or a wall. The Makelangelo is a well-known example. Marlin moves the pen by letting out or
reeling in each belt.

![Two motors at the top corners of the drawing area, with a belt from each one to the pen](/assets/images/printers/diagram-polargraph.svg){: .framed }

### How It Moves

[![A simulated hanging plotter: two belts from the top corners of a board hold the pen over a spirograph drawing, with a D battery hanging from the other end of each belt](/assets/images/printers/sim-plotter-hanging.jpg){: .framed }](/assets/images/printers/sim-plotter-hanging.jpg "A hanging plotter, rendered in the Marlin Simulator. A D battery on the free end of each belt keeps it taut."){: .zoom .float-right }

- The **X** motor sits at the top left corner of the drawing area and the **Y** motor at the top right. The
  X and Y stepper positions are the lengths of the left and right belts, from motor to pen.
- You give Marlin X and Y positions on the drawing as usual. Marlin works out both belt lengths for every
  short segment of a move.
- Z, if present, is the pen.

The motors' positions come from the edges of the drawing area: the left motor is at
([`X_MIN_POS`](/docs/settings/geometry.html#X_MIN_POS), `Y_MAX_POS`) and the right motor at (`X_MAX_POS`,
`Y_MAX_POS`). So measure the drawing area from the motors: X from the left motor to the right motor, and Y
from the motors down. In the example, `X_MIN_POS -325`, `X_MAX_POS 325`, `Y_MIN_POS -500` and
`Y_MAX_POS 500` put X0 Y0 in the middle of a 650 × 1000mm area with the motors 650mm apart.

### Setting Up Marlin

Start from the [Polargraph example](https://github.com/MarlinFirmware/Configurations/tree/import-2.1.x/config/examples/Polargraph).
Enable [`POLARGRAPH`](/docs/settings/polargraph.html#POLARGRAPH) and set:

| Setting | What it is |
|---|---|
| `X_MIN_POS`, `X_MAX_POS`, `Y_MIN_POS`, `Y_MAX_POS` | The drawing area. The motors are at its top corners. |
| [`POLARGRAPH_MAX_BELT_LEN`](/docs/settings/polargraph.html#POLARGRAPH_MAX_BELT_LEN) | The belt length at full extension. Points farther than this from either motor are out of reach. |
| [`DEFAULT_SEGMENTS_PER_SECOND`](/docs/settings/polargraph.html#DEFAULT_SEGMENTS_PER_SECOND) | How many segments each second of a move is cut into. 5 in the example. |
| [`MANUAL_X_HOME_POS`](/docs/settings/homing.html#MANUAL_X_HOME_POS), `MANUAL_Y_HOME_POS` | Where the pen is after homing. See [Homing](#homing). |
| [`CLASSIC_JERK`](/docs/settings/motion.html#CLASSIC_JERK) | Required. |

[`M665`](/docs/gcode/M665-polargraph.html) changes the drawing area, the belt length and the segment rate
without a rebuild.

The build stops with an error if you combine `POLARGRAPH` with another kinematics option, with Junction
Deviation (enable `CLASSIC_JERK`), or with [Input Shaping](/docs/features/input_shaping.html).

### Homing

Each belt has a switch that trips at full extension. In the example, `X_HOME_DIR` and `Y_HOME_DIR` are 1:
[`G28`](/docs/gcode/G028.html) lets each belt out until its switch trips. With both belts the same length
the pen hangs on the center line, below the motors. Marlin then takes the pen to be at `MANUAL_X_HOME_POS`,
`MANUAL_Y_HOME_POS`.

- `MANUAL_X_HOME_POS` must be 0, the center line. If it isn't defined, Marlin takes home to be at
  `X_MAX_POS`, and every drawing comes out shifted and distorted.

- `MANUAL_Y_HOME_POS` is how far below the top the pen hangs with both belts fully out:

  `MANUAL_Y_HOME_POS = Y_MAX_POS - √(belt² - (width / 2)²)`

  With the example's numbers that is 500 - √(1035² - 325²) = -482.65, the value in the example.

`M665 H` changes only the reach check. It doesn't move the home position, so after changing the belt length
also recalculate `MANUAL_Y_HOME_POS`.

`HOME_AFTER_DEACTIVATE` is enabled in the example, and the motors switch off after
`DEFAULT_STEPPER_TIMEOUT_SEC` (120 seconds) without movement. After that the pen position is lost and the
plotter must home again. To pause a drawing without losing the position, send `M84 S0` beforehand to turn
the timeout off.

### Calibrating

If the motors aren't exactly where the configuration says, drawings come out distorted. When the motors are
farther apart than configured, a square comes out narrower and taller: with the motors 20mm too far apart, a
300mm square drew as 291 × 305mm.

1. Measure the distance between the belt exit points on the two motors.
2. Set the drawing area to match with `M665`. For motors 670mm apart: `M665 L-335 R335`.
3. Work out the true home Y with the formula above: 500 - √(1035² - 335²) = -479.29.
4. Home with `G28`, then tell Marlin the true home position: `G92 X0 Y-479.29`.
5. Draw a test square and measure it.

`G28` still uses `MANUAL_Y_HOME_POS` from the build, so step 4 is needed after every homing. Once the
numbers are right, put the drawing area and `MANUAL_Y_HOME_POS` into the configuration and rebuild.

## Polar Plotter

[![A simulated polar plotter: a pen on an arm over a round sheet of paper on a turning table, with a spirograph drawing](/assets/images/printers/sim-plotter-polar.jpg){: .framed }](/assets/images/printers/sim-plotter-polar.jpg "A polar plotter, rendered in the Marlin Simulator. The table turns while the pen moves along a radius."){: .zoom .float-right }

A [polar](polar.html) machine with a pen draws on a round sheet on a turning table. Set it up as described on
the Polar page, with a pen lift as above. A setup that was tested:

- `X_HOME_DIR 1` and `MANUAL_X_HOME_POS` equal to the radius, so the pen homes at the outer edge.
- `MANUAL_Y_HOME_POS 0`, so the table's index switch is angle 0.
- `QUICK_HOME` disabled. With it enabled, `G28` stopped with a homing failure.

When it homes, the table turns at most 1.5 times the length of the Y axis, read as degrees. With a Y axis
shorter than 240 that is less than a full turn, and the table may not reach its index switch.

## See Also

- [Cartesian](cartesian.html) and [Polar](polar.html) printers
- [Polargraph settings](/docs/settings/polargraph.html), [Kinematics settings](/docs/settings/kinematics.html)
- [`M280`](/docs/gcode/M280.html), [`M380`](/docs/gcode/M380.html), [`M381`](/docs/gcode/M381.html),
  [`M400`](/docs/gcode/M400.html), [`M665`](/docs/gcode/M665-polargraph.html)
- [Printer directory](/docs/appendix/printers/): see the Polargraph example
