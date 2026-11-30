---
title: Step Generation
description: How Marlin's stepper ISR sends steps in bursts (multistepping), how adaptive step smoothing fills in steps at low speeds, and how XY_FREQUENCY_LIMIT slows zigzag infill, with the M201 settings that control each.
parent: Features
nav_order: 8.6
layout: article
toc: true
back_to_top: true
---

# Step Generation

The stepper interrupt turns every planned move into step pulses on the motors. Three settings change how those pulses are produced or limited: multistepping lets the interrupt send several steps per call when the step rate is high, adaptive step smoothing improves timing at low step rates, and the XY frequency limit slows down short zigzag moves that reverse direction too quickly. None of them changes the path a move takes. They change how smoothly and how fast the steps are delivered, and the last one can reduce the speed of a print.

Most users leave these at their defaults. Read this page when you want higher feedrates on a slow board, when multi-axis diagonals sound rough at low speed, or when small zigzag infill shakes the frame.

## When each one applies

- **Multistepping** matters on boards whose step interrupt cannot keep up with the fastest moves. If the interrupt is late, Marlin sends more steps per call.
- **Adaptive step smoothing** matters for multi-axis moves at low step frequencies, where the steps of different axes line up and make a rough sound.
- **XY frequency limit** matters for prints with many short back-and-forth moves, such as sparse infill or fine zigzags, where the frame resonates.

## Multistepping

Multistepping sends steps in bursts to reduce the load on the microcontroller at high step rates, so the printer can run higher feedrates than the board could otherwise sustain. Marlin begins with one step per interrupt. When the interrupt is forced to return before its next step is due, Marlin doubles the number of steps per interrupt, up to the limit you set.

The limit is set by [`MULTISTEPPING_LIMIT`](/docs/settings/motion.html#MULTISTEPPING_LIMIT) in `Configuration_adv.h`. The default is `16`. The value must be a power of two from `1` to `128`; any other value fails the build with the message *"MULTISTEPPING_LIMIT must be 1, 2, 4, 8, 16, 32, 64, or 128."* A limit of `1` turns multistepping off, so the interrupt sends one step per call.

A higher limit allows higher step rates on a slow board, but each burst of steps is delivered at a coarser time resolution. If you raise feedrates and the surface or the sound gets worse, lower the limit, or enable adaptive step smoothing so the steps are placed more evenly.

## Adaptive step smoothing

Adaptive step smoothing ([`ADAPTIVE_STEP_SMOOTHING`](/docs/settings/motion.html#ADAPTIVE_STEP_SMOOTHING)) raises the timing resolution of multi-axis moves at low step frequencies. Without it, the steps of two axes that move at different rates can fall close together, which is heard as a buzz and can leave marks on the surface. The option is off by default. The `Configuration_adv.h` comment describes it as most useful below about 1 kHz on AVR boards and about 10 kHz on 32-bit boards.

Smoothing needs standard motion. It is removed from the build when [`NO_STANDARD_MOTION`](/docs/settings/motion_control.html#NO_STANDARD_MOTION) is enabled. On the [`DWIN_LCD_PROUI`](/docs/settings/lcd.html#DWIN_LCD_PROUI) display, Marlin also builds a toggle for it, so you can switch it on or off from the menu.

## XY frequency limit

Short zigzag moves that change direction very often send the X and Y motors through many quick reversals. That can excite the frame at a frequency it resonates at, and the printer may shake even when the travel speed is modest. [`XY_FREQUENCY_LIMIT`](/docs/settings/motion.html#XY_FREQUENCY_LIMIT) puts a ceiling on how often the X or Y direction may change.

The limit is set in hertz by `XY_FREQUENCY_LIMIT` (the example in `Configuration_adv.h` is `10`). It is off unless you enable it. The planner measures each segment and checks the time between direction changes on X and Y. When a segment would change direction faster than the limit allows, the planner lowers the speed factor for that segment so the direction changes stay within the limit.

The speed factor is never lowered below a floor. [`XY_FREQUENCY_MIN_PERCENT`](/docs/settings/motion.html#XY_FREQUENCY_MIN_PERCENT) sets the floor, with a default of `5` (percent). The floor keeps very short zigzags from being slowed to a crawl. Set it higher if small infill becomes too slow, or lower it if the frame still rings.

Only segments shorter than the interval are checked. A segment that takes longer than the minimum interval is not slowed by this limit.

## Setting it at runtime with M201

[M201](/docs/gcode/M201.html) sets the limits at runtime, and it changes two values that come from the XY frequency limit:

- `M201 F<hertz>` sets the frequency limit. `F0` turns it off until the next change.
- `M201 S<percent>` sets the speed floor, from 1 to 100 percent.

Running `M201` with no parameters reports the current values, including `F` and `S` when `XY_FREQUENCY_LIMIT` is enabled. Changes made with M201 last until the printer restarts, unless you save them with [M500](/docs/gcode/M500.html).

Multistepping and adaptive step smoothing are compile-time options. You cannot change them at runtime, except for the smoothing toggle on the DWIN ProUI display.

## Configure and verify

1. Start from the defaults. Change one option at a time and rebuild.
2. For the frequency limit, enable `XY_FREQUENCY_LIMIT` and set a starting value, then check the value with `M201`.
3. Print a test part with many short zigzags, such as a fine-infill test, at your normal speed. Compare the result with the limit off (`M201 F0`) and on.
4. If the printer runs out of speed on a fast move, check the multistepping limit before you change anything else. A limit that is too low caps the step rate.

## Pitfalls

- **A lower frequency limit slows the print.** Every direction change that falls inside the limit lowers the speed for that segment. A limit that is too strict makes small infill take much longer.
- **Multistepping is not a speed boost by itself.** It only helps when the step interrupt is the bottleneck. Check the motion settings first; see [Motion Limits](/docs/features/motion_limits.html).
- **The changes to M201 are not saved by default.** Use M500 to save them.

## Related

- [Motion Limits](/docs/features/motion_limits.html): acceleration, jerk and feedrate limits, which set how fast the planner asks for steps.
- [Junction Deviation](/docs/features/junction_deviation.html): how the speed at each corner is decided.
- [Input Shaping](/docs/features/input_shaping.html) and [Fixed Time Motion](/docs/features/ft_motion.html): other ways to deal with vibration.
- [M201](/docs/gcode/M201.html): set maximum acceleration and the XY frequency limit.
