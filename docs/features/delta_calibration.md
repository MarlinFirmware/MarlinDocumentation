---
title: Delta Calibration
description: How G33 calibrates a delta printer's height, endstops, radius and tower angles, with or without a probe, and how to read its results.
parent: Features
nav_order: 45
layout: article
toc: true
back_to_top: true
author: perkins
---

A delta printer moves its nozzle with three towers. Small build errors in the arm length, the tower positions or the
endstops make a flat move come out curved, and circles come out as ovals. Delta calibration measures those errors
and corrects them. This page explains the calibration routine, [`G33`](/docs/gcode/G033.html), and how to run it. The
settings it changes are listed in the [Delta settings](/docs/settings/delta.html).

## When this applies

Use calibration on a delta printer, and again after you change the arms, the towers, the endstops or the carriages.
Run it before you level the bed with a mesh. A mesh hides a bad geometry in the middle of the bed and makes the
edges worse.

Requirements, from the firmware's build checks:

- `DELTA` kinematics, with [`DELTA_AUTO_CALIBRATION`](/docs/settings/delta.html#DELTA_AUTO_CALIBRATION) enabled.
- A bed probe, **or** an LCD controller. Without a probe, Marlin uses the LCD for a paper test at each point. A build with
  neither stops with an error.
- [`DELTA_CALIBRATION_MENU`](/docs/settings/delta.html#DELTA_CALIBRATION_MENU) is optional. It adds calibration items to the
  LCD menu, and it needs an LCD controller.
- The [`DELTA_CALIBRATION_LEAST_SQUARES`](/docs/settings/delta.html#DELTA_CALIBRATION_LEAST_SQUARES) option is also optional.
  It adds the `L` parameter to `G33`.

## What calibration changes

`G33` solves for these values and writes them to the delta settings:

- **Height**: the nozzle height above the bed when the carriages are homed.
- **Endstop trims** (`Ex`, `Ey`, `Ez`): a separate height offset for each tower's endstop.
- **Radius**: the distance from the center to the tower arm joints.
- **Tower angles** (`Tx`, `Ty`, `Tz`): a small rotation for each tower. You can skip these with the `T` parameter.

Each pass of `G33` does three things: it probes a set of points, it works out how far each setting is off, and it
adjusts the settings. Then it homes the printer and repeats.

![Top view of the bed with three tower points A, B and C, three points halfway between the towers, and a center point](/assets/images/printers/diagram-delta-calibration-points.svg){: .framed }

## The probe pattern

The `P` parameter sets how many points `G33` probes. The more points, the more the average evens out errors, and the
longer the run takes.

- **P0**: no probing. Marlin only normalizes the existing endstop and tower-angle values.
- **P1**: the center only. Marlin sets the height and nothing else.
- **P2**: the center and the three towers, four points in total. Marlin sets the height, endstops and radius. With `T`,
  it probes the center and the three points between the towers instead.
- **P3**: the center, the three towers and the three points between them. Marlin sets every value, including the tower
  angles unless you use `T`.
- **P4 to P10**: more points around the radius, with intermediate points between them. The default is **P4**
  ([`DELTA_CALIBRATION_DEFAULT_POINTS`](/docs/settings/delta.html#DELTA_CALIBRATION_DEFAULT_POINTS)), which probes 16
  points.

The points lie on a circle of radius `PRINTABLE_RADIUS` minus `PROBING_MARGIN` (140 mm minus 10 mm by default). If the
probe has an XY offset, the circle is smaller so every point still lands on the bed.

{: .important }
> **Choose the pattern by how you calibrate.** With a probe, P4 is a sensible default. Without a probe, each point is a
> manual paper test on the LCD, so P4 means 16 stops. Choosing P2 or P3 keeps the run short. Choosing a higher P gives a
> steadier result but takes longer.

## Running it with a probe

1. Make sure the probe is set up and triggers correctly. Use [`M119`](/docs/gcode/M119.html) to check the endstop
   states.
2. Heat the bed and the hotend to the temperatures you print at. Both expand when hot, and the calibration should
   measure the printer as it prints.
3. Send `G33`. Marlin homes first, then probes, and it reports each pass on the serial console and the LCD status line.
4. Let it run until it reports `Calibration OK`.
5. Save the result with [`M500`](/docs/gcode/M500.html), or copy the values into `Configuration.h`.

## Running it without a probe

Without a probe, `G33` moves the nozzle over each point and shows `Delta Calibration in progress` on the LCD. Use a sheet of
paper to set the nozzle height at that point, the way you would set a manual mesh:

1. Move the nozzle down with the LCD's Z move screen until the paper drags slightly.
2. Select the continue action on the LCD. Marlin records the height and moves to the next point.
3. When the run ends, save with `M500`.

If your printer has an LCD but no probe, you do the same steps for every point, so pick a smaller `P` for a shorter run.

## LCD menu

With [`DELTA_CALIBRATION_MENU`](/docs/settings/delta.html#DELTA_CALIBRATION_MENU) enabled, the Delta Calibration menu has:

- **Auto Home**: home the printer.
- **Calibrate X**, **Calibrate Y**, **Calibrate Z**, and **Calibrate Center**: move the nozzle over a tower or the center,
  so you can check the height by hand. These items appear once all axes are homed.
- **Auto Calibration**: run `G33` from the menu. With EEPROM settings enabled, Store and Load items are listed too.
- **Delta Settings**: edit the height, endstop trims, radius, tower angles and diagonal rod by hand.

## Checking the result

A run ends in one of three ways:

- `Calibration OK` with a standard deviation: the points agree within the precision you asked for, or the
  results stopped improving. Marlin prints the final values and says to save them.
- `No convergence` after 31 passes: the results kept moving. Look at the probe readings, then run again.
- `End DRY-RUN`: you ran with `V0`. Marlin did not change any setting.

To check the values afterward, read them with [`M665`](/docs/gcode/M665.html) (geometry) and
[`M666`](/docs/gcode/M666.html) (endstop trims). Then run `G33` again. A second run with the same settings should report
a standard deviation that is close to the first one. A large change means the first run did not settle.

The `F` parameter forces a number of passes even if the results look good, and `C` sets the precision to stop at. Leave
them at their defaults unless you have a reason to change them.

## Messages

| Message | Cause | What to do |
|---|---|---|
| `(P)oints implausible (0-10).` | `P` is outside the range. | Use a value from 0 to 10. |
| `(C)alibration precision implausible (>=0).` | `C` is negative. | Use 0 or a positive value. |
| `(F)orce iteration implausible (0-30).` | `F` is outside the range. | Use a value from 0 to 30. |
| `(V)erbose level implausible (0-3).` | `V` is outside the range. | Use a value from 0 to 3. |
| `Correct delta settings with M665 and M666` | A point gave no probe reading, so the run stopped. | Check the probe triggers at every point (see `M119`), and check the probe's Z offset and its height above the bed. The message names the settings, but the usual cause is a failed probe. |
| `Least-squares solution failed` | Only with `L`. The readings could not be solved for the factors you asked for. | Check the readings, then run again. Drop `L` to use the default method. |
| `No convergence` | The results kept changing for 31 passes. | Check the probe readings for one bad point, then run again. |

## Pitfalls

- **`G33` clears the bed mesh** when it runs with `P2` or higher, on a build with bed leveling. The new geometry makes
  the old mesh invalid. Run [`G29`](/docs/gcode/G029.html) again after calibration. `P0` and `P1` keep the mesh.
- **Editing the delta settings in the LCD also clears the mesh**, for the same reason.
- **Calibrate first, then level.** On a delta, the geometry comes first. Use [bed leveling](/docs/features/auto_bed_leveling.html)
  or a [mesh](/docs/features/mesh_bed_leveling.html) only after the geometry is right.
- **Set the probe offset before you calibrate.** A probe XY offset also shrinks the probing circle, so the points
  move with it.
- **Skip the tower angles with `T`** if you only want height, endstops and radius.

## See also

- [`G33`](/docs/gcode/G033.html): every parameter of the command
- [Delta printers](/docs/printers/delta.html): the geometry the settings describe
- [Delta settings](/docs/settings/delta.html) and [Probe settings](/docs/settings/probes.html)
- [Homing](/docs/features/homing.html): how the carriages are homed before each pass
- [BLTouch Probe](/docs/features/bltouch.html) and [Probe configuration](/docs/configuration/probes.html): the probe types G33 can use
