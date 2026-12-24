---
title: Multi-Material Units (MMU)
description: How Marlin works with a Prusa MMU2, MMU2S or MMU3 multi-material unit, what the firmware requires, how tool changes and the T? / Tx / Tc commands behave, and what the MMU error messages mean.
parent: Features
nav_order: 44
layout: article
toc: true
back_to_top: true
author: perkins
---

A multi-material unit (MMU) is an external box that feeds several spools of filament into one extruder. The slicer
selects a spool with a `T` command, and the unit moves the chosen filament into place. Marlin supports the Průša MMU2,
MMU2S and MMU3, and the EXTENDABLE_EMU_MMU2 and EXTENDABLE_EMU_MMU2S modes for compatible units with more filament
slots. This page covers the Průša family. The Chameleon and the single-multiplexer MMU1 are selected in the same
[`MMU_MODEL`](/docs/settings/multi_material.html#MMU_MODEL) option but are not described here yet.

Use an MMU when you want several colors or materials in one print and you accept the extra time each change takes.
If your printer has more than one hotend or a single-nozzle toolhead, see [Multiple Extruders and Tool Changing](/docs/features/multi_extruder.html) instead. If it swaps whole toolheads in and out of docks, see [Tool Changers](/docs/features/tool_changers.html).

## Requirements

Marlin checks these at build time in `SanityCheck.h`, and the build stops with an `#error` when one is missing:

- **Model.** Select the unit with `MMU_MODEL` in `Configuration.h`, for example `PRUSA_MMU3`. The options that follow are set in `Configuration_adv.h`.
- **Five extruders.** `EXTRUDERS` must be 5 for the PRUSA_MMU2, PRUSA_MMU2S and PRUSA_MMU3 models. The extendable modes allow up to 15.
- **Nozzle park.** `NOZZLE_PARK_FEATURE` must be enabled, so the head can be parked if the unit fails.
- **One runout sensor.** `NUM_RUNOUT_SENSORS` must be 1.
- **MMU2S and MMU3.** `FILAMENT_RUNOUT_SENSOR` must be enabled.
- **MMU3.** Also requires `ADVANCED_PAUSE_FEATURE`, an LCD with MarlinUI, `MMU_MENUS` and `EEPROM_SETTINGS`.
- **Serial port.** The unit talks to the board on `MMU_SERIAL_PORT` at `MMU_BAUD` (default 115200). That port must not be the same as `SERIAL_PORT`, `LCD_SERIAL_PORT` or `RS485_SERIAL_PORT`.
- **Mechanical switching nozzle.** `MECHANICAL_SWITCHING_NOZZLE` cannot be combined with PRUSA_MMU2, PRUSA_MMU2S or PRUSA_MMU3.

The MMU3 firmware is version 3.x.x, as the `MMU_MODEL` comment in `Configuration.h` states. The MMU2 family also checks
the unit's firmware build number and reports a mismatch.

## Required Pins

- [`MMU_RST_PIN`](/docs/appendix/pins.html#MMU_RST_PIN) is an optional output that resets the unit. When the board defines it, the MMU menu shows a reset command.
- [`FIL_RUNOUT_PIN`](/docs/appendix/pins.html#FIL_RUNOUT_PIN) is required for the MMU2S and MMU3, because they need `FILAMENT_RUNOUT_SENSOR`. With an MMU, `NUM_RUNOUT_SENSORS` must be 1.

The unit's data lines are a serial port (`MMU_SERIAL_PORT`), not a pin.
The [Pins](/docs/appendix/pins.html) appendix explains how a board assigns pins, how to override one in `Configuration.h` or `Configuration_adv.h`, and how `-1` turns one off.

## How a tool change works

When a slicer or a person sends `T0` through `T4`, Marlin hands the request to the MMU driver instead of moving a
stepper for an extruder change. The two families differ in the details.

**MMU2 and MMU2S.** If `MMU_IR_UNLOAD_MOVE` is enabled and filament is still seen at the extruder, Marlin first pulls it
back. It then sends the unit a command for the new slot and loads the filament to the extruder gears. Only when the
filament has reached the gears does Marlin make the new slot the active extruder and re-enable its stepper.

**MMU3.** When no print is running, Marlin unloads the current filament first. During the change Marlin waits for the
planner to empty and blocks the runout sensor, so a spool that looks empty does not start a second change. Then it loads
the new filament to the extruder.

The active slot is reported by `get_current_tool()`, and -1 means no tool is loaded.

### Special commands: T?, Tx and Tc

Some slicer profiles do not load the nozzle on the first `T` command. Marlin accepts three special forms:

| Command | What it does |
|---|---|
| `T?` | Load the filament all the way to the nozzle. On MMU3 Marlin first waits for the hotend to reach 100 °C. |
| `Tx` | Load the filament to the extruder gears only. It does not load to the nozzle. |
| `Tc` | Finish a load that `Tx` started: wait for the hotend, then load to the nozzle. On MMU3 the wait is for 100 °C. |

With `MMU_MENUS` enabled, `T?` and `Tx` first show an LCD menu so you can choose which filament slot to load.

A typical sequence is `T2`, `Tx` before heating (so the filament is already at the gears), then `M104` and `Tc` once the
hotend is ready. The [T? and Tx/Tc page](/docs/gcode/T-mmu2.html) has the full examples, and the
[T command](/docs/gcode/T.html) describes the plain tool change.

## Filament change and runout

Without `MMU_MENUS`, M600 always runs the standard filament-change sequence. With `MMU_MENUS` and the unit enabled, M600
uses the MMU's own menu instead, and the standard sequence is used only when the MMU is off.

`MMU2_FILAMENT_RUNOUT_SCRIPT` (MMU2 family) is the G-code that runs when the filament runout is reported. It defaults to
`M600`. The build stops if `ADVANCED_PAUSE_FEATURE` is disabled while the script contains `M600`.

## Configuration

Set these in `Configuration_adv.h` after choosing the model. The [Multi-Material settings](/docs/settings/multi_material.html)
page has every option with its comment.

- `MMU_SERIAL_PORT`, `MMU_BAUD`: the port and speed the unit uses. Pick a serial port the host connection does not use.
- `MMU_RST_PIN`: optional hardware reset line for the unit.
- `MMU_MENUS`: adds MMU actions to the LCD. Required for MMU3.
- `MMU2_MODE_12V`: enable only when the MMU2 has 12 V stepper motors (MMU2 firmware 1.0.2 and later).
- `MMU2_FILAMENTCHANGE_EJECT_FEED`: how far the MMU2 family feeds filament out during an eject.
- `MMU2_EXTRUDER_SENSOR`: optional idler sensor for the MMU2 that lets loading retry until the filament reaches the gears. It requires `FILAMENT_RUNOUT_SENSOR` and an LCD.
- `MMU2_C0_RETRY`: how many times the MMU2S tries the load before giving up.
- `MMU3_MAX_RETRIES`: retries for each MMU3 operation.
- `MMU3_SPOOL_JOIN_CONSUMES_ALL_FILAMENT` (experimental, off by default): switches filament only after the current spool is fully used. The source warns that this can leave filament between the gears and the PTFE tube, which can cause later load failures.
- `MMU2_LOAD_TO_NOZZLE_SEQUENCE`, `MMU3_LOAD_TO_NOZZLE_SEQUENCE`, `MMU2_RAMMING_SEQUENCE`, `MMU3_RAMMING_SEQUENCE`: the feed sequences. MMU2 values are in mm/min and MMU3 values are in mm/s, so do not copy one family's sequence into the other.

{: .warning }
> Change the load and ramming sequences only after a working setup is confirmed. A wrong feed length can leave filament
> stuck in the PTFE tube or the hotend.

## Verifying the setup

1. Build with the MMU model and confirm the build passes `SanityCheck.h`.
2. With the printer idle, send `T1` and then `T0`. The unit should move the filament each time and the printer should report the new active tool.
3. Send `T?` on a hot nozzle and check that the filament reaches the nozzle and extrudes as expected.
4. Run one short test print that changes tools, and check the first layer on each filament.

## Troubleshooting

| Symptom | Likely causes | What to do |
|---|---|---|
| Build stops with "requires NOZZLE_PARK_FEATURE" or "require exactly 5 EXTRUDERS" | A required option is missing | Enable the named option, or set `EXTRUDERS` to 5. |
| Build stops with "MMU3 requires MMU_MENUS" or a similar message | MMU3 needs its LCD menu and EEPROM support | Enable the named option. |
| Tool change never completes | Wrong serial port or baud rate; unit firmware not running | Check `MMU_SERIAL_PORT`, `MMU_BAUD` and the unit's firmware version. |
| Unit reports a firmware version mismatch (MMU2) | Unit firmware older than Marlin expects | Update the unit's firmware, or set `MMU2_MODE_12V` only if the hardware matches. |
| Filament loads to the gears but not the nozzle | `T?` or `Tc` was not sent, or the hotend is below the load temperature | Heat the nozzle and send `Tc`, or use `T?`. |
| Filament slips or jams between the gears and the hotend | Load sequence does not match the tube length or the extruder | Check the sequences and the PTFE tube length, and test any change on a spare length of filament. |

## Pitfalls

- `T` commands are not the same as the M704–M709 commands. Those control the MMU directly: M704 preloads filament, M705 ejects it, M706 cuts it, M707 and M708 read and write MMU registers, and M709 powers or resets the unit. See the [M704](/docs/gcode/M704.html) to [M709](/docs/gcode/M709.html) pages.
- The MMU2 family and MMU3 are not interchangeable. A configuration that builds for one still needs the other's firmware and sequences.

## Videos and guides

{% include video.html id="nf7TexBAR80" title="Prusa MMU2S On Any Printer Running Marlin" by="Chris Riley (2019)" %}
