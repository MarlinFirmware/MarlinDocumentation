---
title: Power Monitor
description: "Measure the printer's supply current, voltage and power with analog sensors, read them with M430, and show them on the LCD: wiring, scaling, calibration and troubleshooting."
parent: Features
nav_order: 45
layout: article
toc: true
---

# Power Monitor

The power monitor lets Marlin measure how much current the printer draws, what voltage its supply delivers, and
the power that works out to. You read the values with [`M430`](/docs/gcode/M430.html), and on a menu display you
can also have them shown on the status screen.

It applies when you have added a current sensor or a voltage divider to your electronics and wired its output to
a spare analog input on the controller board. Marlin does not measure anything by itself: with no sensor
connected the readings are meaningless. The feature is useful to spot a failing supply, to watch the load of a
heated bed, or to compare power draw between print profiles. It is a readout only. Nothing in the firmware reacts
to the numbers, so it cannot shut the printer down on overload; for that see
[Power Supply Control](/docs/features/psu_control.html) and [Thermal Protection](/docs/features/thermal_protection.html).

{: .highlight }
> The options are on the [Power](/docs/settings/power.html) settings page, in `Configuration_adv.h`.

## What you can measure

You can enable either sensor or both:

| You enable | You get |
|---|---|
| [`POWER_MONITOR_CURRENT`](/docs/settings/power.html#POWER_MONITOR_CURRENT) | Current in amps, and power in watts (see below). |
| [`POWER_MONITOR_VOLTAGE`](/docs/settings/power.html#POWER_MONITOR_VOLTAGE) | Voltage in volts. |
| Both | Amps, volts, and watts as amps times volts. |

Power in watts needs a current reading. With only the current sensor enabled, Marlin multiplies it by the fixed
value of [`POWER_MONITOR_FIXED_VOLTAGE`](/docs/settings/power.html#POWER_MONITOR_FIXED_VOLTAGE), which you set to
your supply's nominal voltage, so the watts are only as good as that assumption. With only the voltage sensor
enabled there is no power reading.

{: .important }
> A separate option, `I2C_AMMETER`, reads a current sensor over I2C for laser and spindle power. It is a
> different feature, set up in the [CNC settings](/docs/settings/cnc.html#I2C_AMMETER), and is not covered here.

## How it works

{: .framed }
![The power monitor chain: a sensor voltage on an analog pin is averaged, scaled and offset, and becomes amps, volts and watts.](/assets/images/features/power-monitor-chain.svg)

Each sensor produces a small DC voltage that is proportional to what it measures. Marlin samples that voltage
with the analog-to-digital converter as part of its regular temperature-reading cycle, and keeps a running
average of the samples so the number does not jump around. It then converts the averaged voltage into amps or
volts using the scale you configured, and adds the offset.

The conversion depends on the reference voltage of the controller's analog converter (5 V on 8-bit AVR boards,
3.3 V on most 32-bit boards, unless the board's own definition says otherwise). That is why the configuration
comment warns not to apply more than that voltage to the pin.

{: .warning }
> Never feed an analog pin more than the board's ADC reference voltage. A current sensor or divider that can
> output more than 3.3 V on a 3.3 V board can damage the microcontroller. Check your divider with a multimeter
> at the highest current or voltage you expect before connecting it.

## Requirements

- **An analog pin for each enabled sensor.** The build stops with
  `POWER_MONITOR_CURRENT requires a valid POWER_MONITOR_CURRENT_PIN.` or
  `POWER_MONITOR_VOLTAGE requires POWER_MONITOR_VOLTAGE_PIN to be defined.` when the pin is missing.
- **Two different pins** if both sensors are enabled: `POWER_MONITOR_CURRENT_PIN and POWER_MONITOR_VOLTAGE_PIN
  must be different.`
- The pin must be an analog-capable input.
- Most boards do not define these pins. A few define a voltage pin already (for example some TRIGORILLA boards,
  the GMARSH X6 and the GT2560 Rev A, whose pins file also tells you the scale to use). On other boards, define the pin
  yourself in `Configuration_adv.h` or on the command line, choosing a free analog input.

{: .note }
> `pins_BTT_SKR_SE_BX_common.h` defines a pin called `POWER_MONITOR_PIN`, which Marlin does not read. On that
> board you still have to define `POWER_MONITOR_CURRENT_PIN` or `POWER_MONITOR_VOLTAGE_PIN` yourself.

## Configure

1. In `Configuration_adv.h`, enable [`POWER_MONITOR_CURRENT`](/docs/settings/power.html#POWER_MONITOR_CURRENT),
   [`POWER_MONITOR_VOLTAGE`](/docs/settings/power.html#POWER_MONITOR_VOLTAGE) or both.
2. Set the pin for each sensor as described above.
3. Set the scale from your sensor's datasheet or divider ratio:
   - [`POWER_MONITOR_VOLTS_PER_AMP`](/docs/settings/power.html#POWER_MONITOR_VOLTS_PER_AMP): the volts the sensor
     puts on the pin for each amp that flows through it.
   - [`POWER_MONITOR_VOLTS_PER_VOLT`](/docs/settings/power.html#POWER_MONITOR_VOLTS_PER_VOLT): the volts on the pin
     for each volt on the supply. For a resistor divider this is R2 / (R1 + R2).
4. Leave the offsets at 0 for now. [`POWER_MONITOR_CURRENT_OFFSET`](/docs/settings/power.html#POWER_MONITOR_CURRENT_OFFSET)
   (in amps) and [`POWER_MONITOR_VOLTAGE_OFFSET`](/docs/settings/power.html#POWER_MONITOR_VOLTAGE_OFFSET) (in volts)
   are added to the final reading.
5. With a current sensor but no voltage sensor, set
   [`POWER_MONITOR_FIXED_VOLTAGE`](/docs/settings/power.html#POWER_MONITOR_FIXED_VOLTAGE) to your supply voltage
   so the watts make sense.

## Read the values: M430

[`M430`](/docs/gcode/M430.html) with no parameters reports what is enabled, for example:

```
Current: 4.21A  Voltage: 24.03V  Power: 101.17W
```

The line contains only the readings your configuration supports. With a current sensor but no voltage sensor you
get the current and the power computed from `POWER_MONITOR_FIXED_VOLTAGE`.

On a printer with an LCD, `M430` can also switch the display of each reading with a bool parameter:
`I` for current, `V` for voltage and `W` for watts, for example `M430 I1 V1 W1`. When any of these parameters is
given, nothing is reported. A parameter for a reading that is not enabled in the firmware is ignored. The three
display flags are saved with [`M500`](/docs/gcode/M500.html) and loaded with `M501`; see
[EEPROM](/docs/features/eeprom.html).

## On the LCD

With an LCD that has a menu, the **Main Menu** gets a **Power monitor** item. It opens a menu with a toggle for
each reading that is enabled: **Current**, **Voltage** and **Power**. These toggles are the same as `M430 I`,
`V` and `W`.

On graphical displays (the 128x64 class) the enabled readings are drawn at the right end of the status
message line, which becomes six characters shorter to make room. If more than one reading is enabled, the display
shows them one at a time, switching every second. Values under 100 are shown with one decimal place; larger values are
shown as whole numbers. Character LCDs have the menu and `M430`, but the status-screen code that draws the
reading is part of the graphical display driver, so check on your display before relying on it.

## Calibrate

The scale is only as accurate as the numbers you put in. To check it, compare the monitor with a multimeter or
a plug-in power meter:

1. Read the monitor with `M430` with the printer idle, and again with the heated bed on.
2. Compare with the meter at the same moment.
3. If the voltage is wrong by a fixed ratio, correct `POWER_MONITOR_VOLTS_PER_VOLT` or
   `POWER_MONITOR_VOLTS_PER_AMP` by that ratio. A reading that is higher than the meter means the scale value is too small.
4. If the reading is off by a fixed amount even at idle, use the offset.

## Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| Build stops asking for a pin | The board does not define the pin | Define `POWER_MONITOR_CURRENT_PIN` or `POWER_MONITOR_VOLTAGE_PIN`. |
| `M430` is unknown | Neither sensor option is enabled | Enable `POWER_MONITOR_CURRENT` or `POWER_MONITOR_VOLTAGE`. |
| Readings are zero or constant | Wrong pin, a pin that is not an analog input, or the sensor is unpowered | Check the pin with `M43` and the wiring. |
| Voltage reads high or low by a constant ratio | The scale does not match your divider | Correct `POWER_MONITOR_VOLTS_PER_VOLT`. |
| Current reads a non-zero value with the printer idle | Sensor zero-point offset | Use `POWER_MONITOR_CURRENT_OFFSET` with a negative number. |
| `M430 I1` does nothing on the screen | The display has no status-screen support, or the option is off | Use the **Power monitor** menu to see whether the item appears. |
| A display setting returns after `M502` | See the note below | Set it again with `M430`. |

{: .note }
> `M502` resets settings to the firmware defaults, but the code that clears the power monitor display flags
> is not currently active, so those flags keep their last value until you set them again with `M430` and save.

## Related G-codes

- [`M430`](/docs/gcode/M430.html): Power Monitor
- [`M500`](/docs/gcode/M500.html), `M501`, [`M502`](/docs/gcode/M502.html): save, load and reset settings
