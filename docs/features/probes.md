---
title: Bed Probes
description: 'An overview of the bed probes Marlin supports: how each one works, when to use it, and where to find its configuration.'
parent: Features
nav_order: 46
layout: article
toc: true
back_to_top: true
author: perkins
---

A bed probe measures the distance between the nozzle and the bed at several points. Marlin uses those measurements for [Automatic Bed Leveling](/docs/features/auto_bed_leveling.html), [Unified Bed Leveling](/docs/features/unified_bed_leveling.html) and [Bed Tramming](/docs/features/bed_tramming.html). This article describes each probe type, how it works and when to use it. Setup details are in the [Probe Configuration](/docs/configuration/probes.html) guide.

## Choosing a probe

- If you have a **BLTouch** or a clone, use the BLTouch. It is a common choice for most printers.
- If you have a **switch** fixed to the carriage, or an **inductive** sensor, use a fixed probe.
- If you have **no probe**, Marlin can still level the bed by hand. See [Mesh Bed Leveling and Manual Probing](/docs/features/mesh_bed_leveling.html).

Marlin supports only one probe at a time. Choose the type that matches your hardware and enable only that one.

## BLTouch

The BLTouch is a small probe that the controller drives like a servo. A pin extends to touch the bed and then retracts, and the probe reports when the pin makes contact. It is an inexpensive and accurate probe for most printers.

Use the BLTouch if you have one or a clone of it.

To set it up, see the [BLTouch Probe](/docs/features/bltouch.html) article. It covers deploy and stow, voltage and speed modes, and the STOP messages you may see. For the option itself, see [BLTOUCH](/docs/configuration/probes.html#bltouch).

## Fixed switch or inductive probe

A switch or inductive sensor is fixed to the carriage at a set height. It triggers when the nozzle comes close to the bed. It has no moving parts, so there is nothing to deploy or stow.

Use this type if your probe is mounted permanently.

Configuration: [FIX_MOUNTED_PROBE](/docs/configuration/probes.html#fix_mounted_probe).

## Switch on a servo arm

A servo swings a switch arm down to touch the bed and back up when probing is finished. Endstop switches are inexpensive and often come with printer kits, which makes this a popular low-cost option.

Use this type if you have a servo and an endstop switch. The servo must be connected to one of the servo connectors on your board.

Configuration: [Z_ENDSTOP_SERVO_NR](/docs/configuration/probes.html#z_endstop_servo_nr).

## Solenoid-operated switch

A solenoid moves a switch up and down. It is similar to the servo-arm probe, but the solenoid is an on/off device.

Use this type if you have a solenoid and a switch, and your board has a pin to drive the solenoid.

Configuration: [SOLENOID_PROBE](/docs/configuration/probes.html#solenoid_probe).

## Nozzle as probe

The nozzle itself is the probe. The nozzle is mounted on a carriage that closes a switch when it touches the bed.

Use this type only on a printer built to support it.

Configuration: [NOZZLE_AS_PROBE](/docs/configuration/probes.html#nozzle_as_probe).

## Sled probe

A switch is mounted on a sled. The X carriage picks the sled up from a dock at the end of the X axis, uses it to probe, and then returns it to the dock.

Use this type if your printer has a dock for the sled. It is not available on Delta printers.

Configuration: [Z_PROBE_SLED](/docs/configuration/probes.html#z_probe_sled).

## Rack-and-pinion probe

A rack-and-pinion mechanism pushes the probe out and pulls it back using the travel of the X axis. No extra motor is needed.

Use this type on a Cartesian printer with room for the rack.

Configuration: [RACK_AND_PINION_PROBE](/docs/configuration/probes.html#rack_and_pinion_probe).

## Magnetically mounted probe

A magnetically mounted probe, such as Euclid or Klicky, is held on the carriage by a magnet. The printer picks it up from a dock with a fixed sequence of moves, and returns it when probing is finished. Some designs also use a servo to lock and release the probe.

Use this type if you have one of these probes and a dock. The dock positions must be set to match your printer.

Configuration: [MAG_MOUNTED_PROBE](/docs/configuration/probes.html#mag_mounted_probe).

## MagLev V4

The MagLev V4 is released and held by an electromagnet. The printer energizes the magnet to release the probe, and then the probe works like a switch.

Use this type if you have a MagLev V4. The magnet needs an output pin on your board.

Configuration: [MAGLEV4](/docs/configuration/probes.html#maglev4).

## Touch-MI

The Touch-MI is unlocked by a magnet at the edge of the bed. The X axis moves the probe onto the magnet to deploy it, and the probe is stowed again when probing is finished.

Use this type if you have a Touch-MI and the magnet is installed at the edge of your bed.

Configuration: [TOUCH_MI_PROBE](/docs/configuration/probes.html#touch_mi_probe).

## Bed Distance (BD) Sensor

The BD Sensor measures the distance to the bed without touching it. It communicates over I²C.

Use this type if you have a BD Sensor. It needs its own library and wiring, which come with the sensor.

Configuration: [BD_SENSOR](/docs/configuration/probes.html#bd_sensor).

## BIQU MicroProbe

The MicroProbe is a small, solenoid-driven probe. It comes in two versions with different trigger states, so you must select the version you have.

Use this type if you have a BIQU MicroProbe.

Configuration: [BIQU_MICROPROBE_V1 and BIQU_MICROPROBE_V2](/docs/configuration/probes.html#biqu_microprobe).

## No probe

Without a probe, you can still measure the bed by hand. The nozzle moves to each point and waits while you adjust its height with a sheet of paper or a feeler gauge. See [manual probing](/docs/features/mesh_bed_leveling.html).

Configuration: [PROBE_MANUALLY](/docs/configuration/probes.html#probe_manually).

## Related articles

- [Probe Configuration](/docs/configuration/probes.html): pin setup, probe type options, probe offsets and the probing area.
- [Z Offset and Babystepping](/docs/features/z_offset_babystepping.html): set the probe Z offset and tune the first layer.
- [Homing](/docs/features/homing.html): using a probe to home Z.
- [Probe Temperature Compensation](/docs/features/probe_temp_compensation.html): correct probe readings that drift with temperature.
