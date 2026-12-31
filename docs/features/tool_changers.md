---
title: Tool Changers
description: "Set up a docked-toolhead tool changer in Marlin: how the servo, magnetic and electromagnetic switching toolheads differ, how Marlin moves in and out of the docks, the dock geometry options, hotend offsets and how to commission one."
parent: Features
nav_order: 31.5
layout: article
toc: true
---

# Tool Changers

A tool changer keeps a whole toolhead in a dock for each tool. To change tools the carriage drives to the dock of
the tool it holds, lets go of it, drives to the dock of the next tool, and picks that one up. Idle tools sit in
their docks, cold or on standby, and never touch the print. Marlin supports three kinds, each with its own option:

| Option | How the tool is held | Typical hardware |
|---|---|---|
| [`SWITCHING_TOOLHEAD`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD) | A servo locks and unlocks the coupling | E3D Tool Changer |
| [`MAGNETIC_SWITCHING_TOOLHEAD`](/docs/settings/extruder.html#MAGNETIC_SWITCHING_TOOLHEAD) | Permanent magnets; the carriage's own moves couple and release | Magnetic docks |
| [`ELECTROMAGNETIC_SWITCHING_TOOLHEAD`](/docs/settings/extruder.html#ELECTROMAGNETIC_SWITCHING_TOOLHEAD) | An electromagnet switched by Marlin | CoreXY and H-bot machines with more than two tools |

This page explains how Marlin moves in each case, how to describe the docks, what the hotend offsets mean, and how to
bring a new machine up safely. For the tool change steps shared by every multi-tool printer (filament swap, Z raise,
hooks) and for calibrating the offset between nozzles, see
[Multiple Extruders and Tool Changing](/docs/features/multi_extruder.html).

## Is this the feature you want?

Several Marlin features change "tools" in very different ways. A tool changer is the one where *the whole toolhead*
is picked up and put down.

| Setup | What changes tools | Where idle tools wait | Option |
|---|---|---|---|
| **Tool changer** (this page) | The carriage drops one toolhead in a dock and picks up another | In docks, along one edge of Y | `SWITCHING_TOOLHEAD`, `MAGNETIC_SWITCHING_TOOLHEAD`, `ELECTROMAGNETIC_SWITCHING_TOOLHEAD` |
| Several hotends on one carriage | Nothing moves; the hotends are permanently mounted side by side | On the carriage | [`EXTRUDERS`](/docs/settings/extruder.html#EXTRUDERS) 2 or more |
| Switching nozzle or extruder | A servo lifts the idle nozzle, or selects which filament one drive gear pushes | On the carriage | [`SWITCHING_NOZZLE`](/docs/settings/extruder.html#SWITCHING_NOZZLE), [`SWITCHING_EXTRUDER`](/docs/settings/extruder.html#SWITCHING_EXTRUDER) |
| Parking extruder | The carriage couples to one of two tools parked at the two ends of X | At the left and right ends of X | [`PARKING_EXTRUDER`](/docs/settings/extruder.html#PARKING_EXTRUDER), [`MAGNETIC_PARKING_EXTRUDER`](/docs/settings/extruder.html#MAGNETIC_PARKING_EXTRUDER) |
| IDEX | Two X carriages, each with its own motor and hotend | Parked at the ends of X | [`DUAL_X_CARRIAGE`](/docs/settings/idex.html#DUAL_X_CARRIAGE) |
| MMU | A box selects the filament for a single nozzle | There is only one nozzle | [`MMU_MODEL`](/docs/settings/multi_material.html#MMU_MODEL) |

The parking extruder is the closest relative: it also parks tools and couples to them. It has exactly two tools
parked at the *ends of X*, while a tool changer has any number of tools in docks along *Y*. Both are described in
[Multiple Extruders and Tool Changing](/docs/features/multi_extruder.html#parking-and-docking-toolheads), IDEX in
[its own section](/docs/features/multi_extruder.html#independent-dual-x-carriages-idex) there, and the MMU on
[Multi-Material Units](/docs/features/multi_material.html).

Enable only one of these. The build stops with "Please select only one of SINGLENOZZLE, DUAL_X_CARRIAGE,
PARKING_EXTRUDER, MAGNETIC_PARKING_EXTRUDER, SWITCHING_TOOLHEAD, MAGNETIC_SWITCHING_TOOLHEAD, or
ELECTROMAGNETIC_SWITCHING_TOOLHEAD." if you enable two.

## Requirements

- [`EXTRUDERS`](/docs/settings/extruder.html#EXTRUDERS) set to the number of tools, and one hotend (heater and
  temperature sensor) per tool.
- [`SWITCHING_TOOLHEAD_X_POS`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_X_POS) with exactly one X position
  per tool, or the build stops with "SWITCHING_TOOLHEAD_X_POS must be an array EXTRUDERS long."
- [`TOOLCHANGE_ZRAISE`](/docs/settings/tool_change.html#TOOLCHANGE_ZRAISE) defined (it is, at 2 mm, by default).
- Servo variant: at least two extruders, [`SWITCHING_TOOLHEAD_SERVO_NR`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_SERVO_NR),
  and enough [`NUM_SERVOS`](/docs/settings/servos.html#NUM_SERVOS) to include that servo.
- Magnetic and electromagnetic variants: `SWITCHING_TOOLHEAD_Y_POS`, `SWITCHING_TOOLHEAD_X_POS` and
  `SWITCHING_TOOLHEAD_Y_CLEAR` must all be defined.
- Magnetic variant: [`SWITCHING_TOOLHEAD_X_SECURITY`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_X_SECURITY)
  with one value per tool.
- Electromagnetic variant: a `SOL0_PIN` on the board (see [Solenoids](/docs/features/accessories.html#solenoids)),
  [`SWITCHING_TOOLHEAD_Z_HOP`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Z_HOP), and no
  [`EXT_SOLENOID`](/docs/settings/extruder.html#EXT_SOLENOID), which uses the same pins.
- All axes homed. A `T` command sent before homing switches tools but moves nothing.

## The dock geometry

All three variants describe the docks with the same few numbers. Distances are in millimeters.

![Top view of three tool docks along the back edge, with Y_POS, Y_SECURITY and Y_CLEAR measured from the dock toward the work area](/assets/images/features/tool-changer-docks.svg){: .framed }

| Option | Meaning |
|---|---|
| [`SWITCHING_TOOLHEAD_X_POS`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_X_POS) | One X position per tool, `{ T0, T1, ... }`: where that tool's dock is |
| [`SWITCHING_TOOLHEAD_Y_POS`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Y_POS) | The Y position at which a tool is seated in its dock; the same for every dock |
| [`SWITCHING_TOOLHEAD_Y_SECURITY`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Y_SECURITY) | How far in front of the dock the carriage stops before it makes the final approach |
| [`SWITCHING_TOOLHEAD_Y_CLEAR`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Y_CLEAR) | How far from the dock the carriage must be before it may travel along X past the other tools |
| [`SWITCHING_TOOLHEAD_Y_RELEASE`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Y_RELEASE) | Magnetic variant only: how far the carriage backs away to break the magnet's grip |
| [`SWITCHING_TOOLHEAD_X_SECURITY`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_X_SECURITY) | Magnetic variant only: one X position per tool, where the tool is slid sideways to and from its dock |
| [`SWITCHING_TOOLHEAD_Z_POS`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Z_POS) | Servo variant only, optional: the Z height of the docks, for machines where the toolhead moves in Z ([below](#dock-height-and-vertical-docking)) |
| [`SWITCHING_TOOLHEAD_Z_CLEAR`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Z_CLEAR) | Servo variant only, optional: lower the tools into the docks from above; the height above the docks for free X travel |

### Docks at either end of Y

The docks may be at the front (low Y) or the back (high Y) of the machine. You don't set the side: Marlin works it
out from [`SWITCHING_TOOLHEAD_Y_POS`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Y_POS). If that value is in the
lower half of the Y travel (between `Y_MIN_POS` and `Y_MAX_POS`), the docks are at the front; otherwise they are at
the back.

`Y_SECURITY`, `Y_CLEAR` and `Y_RELEASE` are always **distances from the dock toward the work area**, so they are
positive numbers whichever side the docks are on. With docks at the back and `Y_POS` 235, a `Y_SECURITY` of 10
means Y 225; with docks at the front and `Y_POS` 5, the same 10 means Y 15.

## What happens during a change

[![A simulated tool changer: four tools in docks at the rear and a vase printed in four color bands](/assets/images/printers/sim-toolchanger.jpg){: .framed }](/assets/images/printers/sim-toolchanger.jpg "A four-tool changer with rear docks, rendered in the Marlin Simulator. Each tool printed one color band of the vase."){: .zoom .float-right }

Every `T` command that selects a different tool goes through the same outline, and the dock moves come in the
middle. (The same-tool case does nothing; Marlin ignores it on the magnetic variant and otherwise skips the swap
moves.)

1. If Z raise is enabled, Marlin lifts Z by [`TOOLCHANGE_ZRAISE`](/docs/settings/tool_change.html#TOOLCHANGE_ZRAISE)
   (limited by the Z soft endstop), and does the filament retract if
   [`TOOLCHANGE_FILAMENT_SWAP`](/docs/settings/tool_change.html#TOOLCHANGE_FILAMENT_SWAP) is on.
2. The dock sequence for your variant, below.
3. The new tool becomes active and Marlin shifts the coordinates by the difference between the two tools' hotend
   offsets ([below](#hotend-offsets)).
4. The carriage returns to where it was, X and Y first and then Z.
5. Marlin runs [`EVENT_GCODE_TOOLCHANGE_T<n>`](/docs/settings/tool_change.html#EVENT_GCODE_TOOLCHANGE_T0), if
   you defined one for the new tool.

{: .warning }
> The dock moves start from wherever the carriage is. The servo variant begins with an X move at the current Y.
> The magnetic variant moves Y to its clear line first, and the electromagnetic variant moves X and Y together.
> Keep the carriage out of the dock zone, and Z high enough, whenever you send a `T` command by hand.

### Servo lock: `SWITCHING_TOOLHEAD`

The carriage locks its toolhead with a servo, set by
[`SWITCHING_TOOLHEAD_SERVO_NR`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_SERVO_NR) and
[`SWITCHING_TOOLHEAD_SERVO_ANGLES`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_SERVO_ANGLES), which lists
the **lock** angle first and the **unlock** angle second. Marlin locks the servo at start-up.

1. Move X (fast) to the dock X of the tool being put away.
2. Move Y (slowly) to `Y_POS` plus `Y_SECURITY`, measured toward the work area.
3. Unlock the servo and wait half a second.
4. Move Y (slowly) to `Y_POS`: the tool slides into its dock. Wait 0.2 s.
5. Back off by `Y_CLEAR`, still slowly. The carriage is now free of the tool.
6. Move X (fast) to the dock X of the new tool.
7. Move Y (slowly) to `Y_POS` plus `Y_SECURITY`, then to `Y_POS`: the carriage slides onto the new tool. Wait 0.2 s.
8. Lock the servo and wait half a second.
9. Back off by `Y_CLEAR`.

With [`TOOL_SENSOR`](/docs/settings/tool_change.html#TOOL_SENSOR), see [Tool sensors](#tool-sensors) below.

#### Dock height and vertical docking

The sequence above leaves Z where it is, which suits a machine whose bed moves in Z. If the **toolhead** moves in Z
and the docks are at a fixed height (for example, a Cartesian machine with a fixed bed), set the dock height with
[`SWITCHING_TOOLHEAD_Z_POS`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Z_POS). Leave it disabled if the bed
moves in Z. These two options exist only for the servo variant; defining either one with the magnetic or
electromagnetic variant stops the build.

With `Z_POS`, after step 1 the carriage moves Y to `Y_POS` plus `Y_CLEAR` (clear of the docks), then moves Z to the
dock height, and only then approaches the dock. The rest of the sequence runs at that height. When the change is done
the carriage returns to the print in X and Y at the dock height, then moves Z back down.

[`SWITCHING_TOOLHEAD_Z_CLEAR`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Z_CLEAR) switches to **vertical
docking**: the tools are lowered into the docks from above instead of slid in along Y. It requires `Z_POS`. The moves
are then:

1. Move X (fast) to the dock X of the tool being put away, then Y to `Y_POS` plus `Y_CLEAR`.
2. Move Z to `Z_POS` plus `Z_CLEAR`, then Y to `Y_POS`: the tool is above its dock.
3. Lower Z (slowly) to `Z_POS`: the tool drops into its dock.
4. Unlock the servo, wait, then rise slowly by `Z_CLEAR`.
5. Move X (fast) to the dock X of the new tool, over the docks at `Z_POS` plus `Z_CLEAR`.
6. Lower Z (slowly) to `Z_POS`, wait 0.2 s, lock the servo and wait half a second.
7. Rise by `Z_CLEAR`, lifting the new tool out of its dock, then back off by `Y_CLEAR`.

`Y_SECURITY` is not used in vertical docking. `Z_CLEAR` must be enough for a held tool to pass over the parked tools.

Like `X_POS` and `Y_POS`, `Z_POS` is a carriage position: Marlin adds the active tool's `HOTEND_OFFSET_Z` to it, so
measure it with `T0`. The build checks the values: `Z_POS` must lie between `Z_MIN_POS` and `Z_MAX_POS`, `Z_CLEAR`
must be greater than 0, and `Z_POS` plus `Z_CLEAR` must not exceed `Z_MAX_POS`. The dock moves themselves are not
clamped to the soft endstops, so these build checks are the only protection.

### Magnetic: `MAGNETIC_SWITCHING_TOOLHEAD`

There is no lock. The magnets hold a tool to the carriage and to its dock, and the carriage frees a tool by sliding
it sideways and pulling it away. That is what `Y_RELEASE` and `X_SECURITY` describe. Marlin runs the moves with
the axis speeds scaled to a fraction of the maximum feedrate; the approach and slide are the slowest.

1. Move Y to `Y_POS` plus `Y_CLEAR` (the corridor in front of the docks).
2. Move X to the old tool's `X_SECURITY` value, then Y to `Y_POS`.
3. Move X to the old tool's dock X at a quarter of the maximum X speed: the tool slides into its dock.
4. Move Y to `Y_POS` plus `Y_RELEASE` at a tenth of the maximum Y speed, which breaks the magnet's grip, and then
   to `Y_POS` plus `Y_SECURITY` at full Y speed.
5. Move X to the new tool's dock X.
6. Move Y to `Y_POS` plus `Y_RELEASE`, then to `Y_POS` at a fifth of the maximum speed: the carriage meets the new
   tool and its magnets engage.
7. With [`PRIME_BEFORE_REMOVE`](/docs/settings/extruder.html#PRIME_BEFORE_REMOVE), the new tool extrudes
   [`SWITCHING_TOOLHEAD_PRIME_MM`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_PRIME_MM) at
   [`SWITCHING_TOOLHEAD_PRIME_FEEDRATE`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_PRIME_FEEDRATE) and
   retracts [`SWITCHING_TOOLHEAD_RETRACT_MM`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_RETRACT_MM) at
   [`SWITCHING_TOOLHEAD_RETRACT_FEEDRATE`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_RETRACT_FEEDRATE)
   while it is still in the dock. Without it Marlin waits 0.1 s for the coupling to settle.
8. Slide the tool sideways out of the dock to the new tool's `X_SECURITY` value, slowly.
9. Back off to `Y_POS` plus `Y_CLEAR`.

When the change is done, if the carriage's old position was inside the dock zone (within `Y_CLEAR` of the dock),
Marlin first moves X to `X_MIN_POS` and then returns, instead of heading straight back.

Pick each `X_SECURITY` so that sliding a tool that far does not reach the next dock. If it does, the build prints
the warning "SWITCHING_TOOLHEAD_X_SECURITY slides a tool as far as the next dock." Marlin doesn't know how wide a
tool is, so the check is only the worst case.

### Electromagnet: `ELECTROMAGNETIC_SWITCHING_TOOLHEAD`

An electromagnet on `SOL0_PIN` holds the active tool to the carriage. Marlin turns it on at start-up. A change turns it
off at one dock and on at the next. Because there is a single magnet, this variant supports more than two tools and
is meant for CoreXY and H-bot machines. The moves are:

1. Raise Z by [`SWITCHING_TOOLHEAD_Z_HOP`](/docs/settings/extruder.html#SWITCHING_TOOLHEAD_Z_HOP). (This is in
   addition to `TOOLCHANGE_ZRAISE`.)
2. Move X to the old tool's dock X and Y to `Y_POS` plus `Y_CLEAR`.
3. Move Y slowly to `Y_POS`: the tool is against its dock.
4. Switch the magnet off.
5. Back off slowly by `Y_CLEAR`, then move X to the new tool's dock X.
6. Move Y slowly to `Y_POS`.
7. Switch the magnet on.
8. Back off by `Y_CLEAR`, which pulls the new tool out of its dock.
9. Adjust Z for the difference between the two tools' Z offsets.

There is no `Y_SECURITY` here; `Y_CLEAR` is the distance the carriage backs off.

### Tool sensors

[`TOOL_SENSOR`](/docs/settings/tool_change.html#TOOL_SENSOR) lets a toolhead report whether it is on the carriage.
Give each tool a pin, `TOOL_SENSOR1_PIN` onward, wired as an input with a pull-up. Marlin expects the pin of the
tool it believes it holds, and *only* that pin, to read high. If it sees anything else several times in a row
(about 50 ms), it halts with **"Tool Sensor error"**.

Only the servo variant calls the sensor routines around the dock moves. At power-up Marlin checks for tool 0; if
it isn't there it unlocks the servo and waits until it is, then locks. During a change it checks after the old
tool is dropped and again before it locks the new one, so a missing tool stops the machine before the lock closes
on nothing.

## Hotend offsets

On a tool changer each tool is a separate toolhead, and its nozzle is not exactly where `T0`'s is. The offset of a
tool (`HOTEND_OFFSET_X`, `HOTEND_OFFSET_Y`, `HOTEND_OFFSET_Z`, or [`M218`](/docs/gcode/M218.html)) is where its nozzle
tip is relative to `T0`'s. `T0`'s offset is 0. After the dock moves Marlin shifts the coordinates by the new tool's offset
less the old tool's, so the new nozzle prints where the old one would have.

- **X and Y**: a tool whose nozzle sits 0.3 mm further right than `T0`'s has `X 0.3`.
- **Z**: a **longer** tool has its tip *lower*, so its offset is **negative**. A tool 20 mm longer than `T0` has
  `HOTEND_OFFSET_Z -20`.

Calibrate the offsets as described in [Multiple Extruders and Tool Changing](/docs/features/multi_extruder.html#calibrating).

### Do offsets apply to the dock positions?

Yes, on all three variants. Marlin adds the active tool's hotend offset to the dock positions:

| Variant | Offsets and the dock positions |
|---|---|
| `SWITCHING_TOOLHEAD` | **Added** to `X_POS`, `Y_POS` and, if set, `Z_POS` |
| `MAGNETIC_SWITCHING_TOOLHEAD` | **Added** to `X_POS`, `X_SECURITY` and `Y_POS` |
| `ELECTROMAGNETIC_SWITCHING_TOOLHEAD` | **Added** to `X_POS` and `Y_POS` for the whole change |

So all dock positions are **carriage** positions: measure them with `T0` selected, and they stay right whichever
tool is on the carriage.

{: .warning }
> **Changed in `bugfix-2.1.x` on 2026-12-08** ([Marlin PR #26956](https://github.com/MarlinFirmware/Marlin/pull/26956)).
> Before that, the servo and magnetic variants used the dock positions as given, without the active tool's offset.
> If any tool other than `T0` has an X or Y hotend offset, re-check `SWITCHING_TOOLHEAD_X_POS`, `SWITCHING_TOOLHEAD_Y_POS`
> (and `SWITCHING_TOOLHEAD_X_SECURITY` on the magnetic variant) after updating. Machines without X or Y offsets are
> not affected. This change has been tested in the Marlin simulator only, not yet on a printer.

Check with the commissioning steps below, not just by reading the numbers.

## Settings that apply to a change

- **Z raise.** [`TOOLCHANGE_ZRAISE`](/docs/settings/tool_change.html#TOOLCHANGE_ZRAISE) is the lift before the dock
  moves, set in `Configuration_adv.h` and adjustable at run time with [`M217`](/docs/gcode/M217.html) `Z`. The
  servo variant refuses a negative value at build time.
- **Event G-code.** [`EVENT_GCODE_TOOLCHANGE_T0`](/docs/settings/tool_change.html#EVENT_GCODE_TOOLCHANGE_T0) (`_T1`
  and so on) run after the change for the new tool, and `EVENT_GCODE_PARK_T0` ... run for the old tool before it.
  They are skipped when the change makes no moves (unhomed, or `T n S1`) unless
  [`EVENT_GCODE_TOOLCHANGE_ALWAYS_RUN`](/docs/settings/tool_change.html#EVENT_GCODE_TOOLCHANGE_ALWAYS_RUN) is set.
  See [Custom Commands](/docs/features/custom_commands.html).
- **Bed leveling.** On a machine with more than one hotend, Marlin suspends bed leveling for the duration of the
  change and restores it afterward. Applying an X or Y offset while leveling is active would otherwise re-level the
  position at a different XY, and Z would drift with every change.
- **`TOOLCHANGE_PARK`.** Leave it off. The docks already define where the carriage goes, and the generic park adds
  a trip across the bed to every change.

## Commissioning

The carriage drives fast into hardware that is fixed to the frame, so don't send a first `T1` on a loaded machine.

{: .warning }
> Run the moves by hand before the first real change: with the docks removed, or with the motors at low current
> ([`M907`](/docs/gcode/M907.html) or the driver's current setting), so a wrong position stalls a motor instead of
> breaking a coupling.

1. **Dry-run the configuration in the [Simulator](/docs/printers/simulator.html).** It has a Toolchanger model in
   the Viewport that draws the printer from your configuration, with the docks at either end of Y and all three
   variants, and moves tools as the firmware's change does. Its `GET /view` reply reports `colliding` and
   `collisions` when a held tool overlaps a parked one. See the simulator project's documentation for its agent
   interface.
2. **Home, then check each dock by hand.** For each tool, send plain `G1` moves to its `X_POS` and `Y_POS`, then
   to `Y_POS` plus `Y_SECURITY` and `Y_CLEAR`, slowly. Confirm that the carriage reaches the dock where the coupling
   meets, and that nothing is in the way at the `Y_CLEAR` distance.
3. **Watch the log.** Marlin can print each position as it makes a tool change. This is a compile-time switch:
   uncomment `//#define DEBUG_TOOL_CHANGE` near the top of `Marlin/src/module/tool_change.cpp` and rebuild. The
   log then prints every step and position. (`M111 S32` is a different switch; it needs
   `DEBUG_LEVELING_FEATURE` and doesn't turn on this log.)
4. **First change at low speed.** Send `T1`, then `T0`, with your hand near the power switch. Check Z for the
   difference between the tools' offsets. Add a thin sheet of paper under each nozzle in turn, as in
   [calibrating](/docs/features/multi_extruder.html#calibrating).
5. **Save** the offsets with [`M500`](/docs/gcode/M500.html) once they are right.

## Troubleshooting

| Symptom | Likely cause | What to check |
|---|---|---|
| "Tool Sensor error" | The expected sensor pin is not reading high alone | Sensor wiring and pull-up, `TOOL_SENSOR1_PIN` onward in tool order; that the tool is fully seated |
| Docks seem mirrored | `Y_POS` is in the wrong half of the Y travel | `Y_POS` against `Y_MIN_POS` and `Y_MAX_POS` ([above](#docks-at-either-end-of-y)) |
| Z is wrong after a change | Z offset sign or value | A longer tool has a *negative* `HOTEND_OFFSET_Z`; check with `M218` |
| Z creeps down or up over many changes with leveling on | Offsets with leveling active | Needs the fix in Marlin PR #28995, merged to `bugfix-2.1.x` on 2026-12-07; releases before that lack it |
| Build error: "SWITCHING_TOOLHEAD_X_POS must be an array EXTRUDERS long." | Wrong number of dock X values | One value per tool |
| Build error: "SWITCHING_TOOLHEAD_Z_POS and SWITCHING_TOOLHEAD_Z_CLEAR are only for SWITCHING_TOOLHEAD." | Dock Z options set with the magnetic or electromagnetic variant | Remove them; only the servo variant uses them |
| Build error: "SWITCHING_TOOLHEAD_Z_CLEAR requires SWITCHING_TOOLHEAD_Z_POS." | Vertical docking without a dock height | Define `SWITCHING_TOOLHEAD_Z_POS` |
| Build error: "SWITCHING_TOOLHEAD_Z_POS is out of bounds (Z_MIN_POS, Z_MAX_POS)." | Dock height outside the Z travel | `Z_POS` against `Z_MIN_POS` and `Z_MAX_POS` |
| Build error: "SWITCHING_TOOLHEAD_Z_CLEAR must be greater than 0." | Zero or negative `Z_CLEAR` | A positive height that lets a held tool pass over the parked ones |
| Build error: "SWITCHING_TOOLHEAD_Z_POS + SWITCHING_TOOLHEAD_Z_CLEAR must be less than or equal to Z_MAX_POS." | Vertical docking would rise above the Z travel | Lower `Z_POS` or `Z_CLEAR` |
| Tool docks at the wrong place only for some tools | Dock positions now include the hotend offset (since 2026-12-08) | Re-measure the dock positions with `T0` ([above](#do-offsets-apply-to-the-dock-positions)) |
