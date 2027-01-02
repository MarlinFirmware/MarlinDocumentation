---
title: Stepper Motor Current
description: 'Set stepper motor current from firmware on boards with digital current control: PWM, SPI digipot, DAC and I2C digipot types, M907 and M908, the LCD menus, and what is saved.'
parent: Features
nav_order: 47
layout: article
toc: true
---

# Stepper Motor Current

A stepper driver needs the right current for its motor. Too little and the motor loses steps; too much and the
motor and driver run hot. On most boards you set the current with a small screw on the driver, and Marlin has
nothing to do with it. Some boards instead let the firmware set the current, through a digital potentiometer
("digipot"), a DAC chip or a PWM output that feeds each driver's reference voltage. This page is for those boards.

## Is this for your board?

- **Trinamic drivers (TMC2130, TMC2209 and the like)** set current in milliamps over SPI or UART, with
  [`M906`](/docs/gcode/M906.html). See [Trinamic Drivers](/docs/features/trinamic_drivers.html).
- **Boards with a screw trimmer on each driver** (most RAMPS and 8-bit boards with A4988 or DRV8825) have no
  firmware control. Nothing here applies.
- **Boards with a digipot, DAC or PWM current circuit** are covered below. The board's pins file decides which
  kind you have, and it tells you which option to set.

You cannot turn this feature on for a board that lacks the circuit. The firmware offers
[`M907`](/docs/gcode/M907.html) only when the board defines a digipot select pin, a motor-current PWM pin, a DAC,
or when an I2C digipot is enabled.

## The four kinds

![Four rows showing the option that sets the power-on current, the control hardware, the G-codes that change it while running, and whether the value is saved](/assets/images/features/stepper-current-methods.svg){: .framed }

| Kind | Option | Unit | Boards that use it (per the firmware's own comments) |
|---|---|---|---|
| PWM | [`PWM_MOTOR_CURRENT`](/docs/settings/stepper_motor_current.html#PWM_MOTOR_CURRENT) | milliamps | MINIRAMBO, ULTIMAIN_2 |
| SPI digipot | [`DIGIPOT_MOTOR_CURRENT`](/docs/settings/stepper_motor_current.html#DIGIPOT_MOTOR_CURRENT) | raw value 0-255 | RAMBO, BQ_ZUM_MEGA_3D, SCOOVO_X9H |
| DAC | [`DAC_MOTOR_CURRENT_DEFAULT`](/docs/settings/stepper_motor_current.html#DAC_MOTOR_CURRENT_DEFAULT) | percent of the chip's range | PRINTRBOARD_REVF, RIGIDBOARD_V2 |
| I2C digipot | [`DIGIPOT_I2C_MOTOR_CURRENTS`](/docs/settings/stepper_motor_current.html#DIGIPOT_I2C_MOTOR_CURRENTS) | amps | 5DPRINT, AZTEEG_X3_PRO, AZTEEG_X5_MINI_WIFI, MIGHTYBOARD_REVE |

All of these live in `Configuration_adv.h` in the [Stepper Motor Current](/docs/settings/stepper_motor_current.html)
section. The values are the power-on defaults. The PWM and SPI lists are enabled by uncommenting them; the DAC
and I2C kinds are described below.

{: .note }
> Several boards ship their own default in the board's pins file (RAMBO, for one, defines
> `DIGIPOT_MOTOR_CURRENT { 135,135,135,135,135 }` unless your configuration sets another). Check what your
> board already does before you add a line.

## Configure

### PWM (MINIRAMBO, ULTIMAIN_2)

`PWM_MOTOR_CURRENT { 1300, 1300, 1250 }` gives three values, in milliamps: X and Y together, Z, and the extruder.
Each board sets the PWM range in its pins file, and the firmware converts your milliamps to a duty cycle from that.

### SPI digipot (RAMBO and relatives)

`DIGIPOT_MOTOR_CURRENT { 135,135,135,135,135 }` takes raw values from 0 to 255, not amps. The comment in the file
gives the scale for RAMBO: 135 is about 0.75 A and 185 is about 1 A. The values map to drivers in the order
the board's pins file lists (`DIGIPOT_CHANNELS`: X, Y, Z, E0, E1).

### DAC (RIGIDBOARD_V2, PRINTRBOARD_REVF)

`DAC_MOTOR_CURRENT_DEFAULT { 70, 80, 90, 80 }` sets X, Y, Z and E as a percentage of what the driver circuit can
supply. The board's pins file supplies the DAC details (channel order, sense resistor value, voltage reference),
because they depend on the board's hardware. Unlike the other kinds, the DAC chip has its own memory. On startup
Marlin writes your defaults to the chip only if any of its four channels reads under 1%, so a later change to
`DAC_MOTOR_CURRENT_DEFAULT` does not reach a chip that already holds values. Use `M907` then `M910` to change it.

### I2C digipot (Azteeg X3 Pro and relatives)

Enable the chip your board has, `DIGIPOT_MCP4451` or `DIGIPOT_MCP4018` (not both; the build stops if you enable
both), and the board's pins file must define the `DIGIPOTS_I2C_SDA_*` pins. Then set:

- [`DIGIPOT_I2C_NUM_CHANNELS`](/docs/settings/stepper_motor_current.html#DIGIPOT_I2C_NUM_CHANNELS): the number of
  digipot channels. The file lists 4 for 5DPRINT, 8 for AZTEEG_X3_PRO, and 5 for MKS_SBASE and MIGHTYBOARD_REVE.
- [`DIGIPOT_I2C_MOTOR_CURRENTS`](/docs/settings/stepper_motor_current.html#DIGIPOT_I2C_MOTOR_CURRENTS): one value in
  amps per channel. The number of entries must match the channel count, and they follow the physical drivers, so
  reordering the list changes which driver gets which current.
- [`DIGIPOT_USE_RAW_VALUES`](/docs/settings/stepper_motor_current.html#DIGIPOT_USE_RAW_VALUES): optional. Treat the
  numbers as raw wiper values instead of amps for an A4988-style driver.
- [`DIGIPOT_I2C_ADDRESS_A`](/docs/settings/stepper_motor_current.html#DIGIPOT_I2C_ADDRESS_A) and
  [`DIGIPOT_I2C_ADDRESS_B`](/docs/settings/stepper_motor_current.html#DIGIPOT_I2C_ADDRESS_B): only if your board
  uses addresses other than the defaults. The file's comment lists the common ones (for example `0x2C` and `0x2E`
  for AZTEEG_X3_PRO).

`DIGIPOT_MCP4018` needs the SlowSoftI2CMaster library, as the comment in the file says.

## Change the current while running

[`M907`](/docs/gcode/M907.html) sets current by axis letter. What the number means depends on the kind:

| Kind | Example | Meaning |
|---|---|---|
| PWM | `M907 X1300 Z1300 E1250` or `M907 S1000` | Milliamps. `X`, `Y` and the other axis letters all set the same first channel; `Z` and `E` set theirs. `S` sets every channel. |
| SPI digipot | `M907 X135 Y135 Z135 E135 B135` | Raw 0-255 values. `B` and `C` set E1 and E2. `S` sets all. |
| DAC | `M907 X70 Y70 Z80 E80` or `M907 S70` | Percent. `S` sets all four. |
| I2C digipot | `M907 X1.0 Z0.8` or `M907 S1.0` | Amps. Extra extruders use `B`, `C`, `D` and so on. `S` sets all channels. |

Send `M907` alone on a PWM or SPI board to print the current settings.

[`M908`](/docs/gcode/M908.html) writes the digipot or DAC directly, below the level of axis letters:

- On an SPI digipot, `M908 P<address> S<value>` writes the raw value to that digipot address.
- On a DAC, `M908 P<channel> S<value>` writes the raw DAC value, capped at the chip's maximum.

For the DAC, [`M909`](/docs/gcode/M909.html) prints each channel's percentage and current in amps and
[`M910`](/docs/gcode/M910.html) writes the present values to the DAC chip's own memory.

On the LCD, the PWM kind has a **Drive Strength** menu under **Configuration > Motion** (**Advanced Settings** in 2.1.3.1 and earlier) with an entry for each channel
(100 to 2000 mA). DAC boards have the same menu with a percent for each driver and a **DAC EEPROM Write** item.
SPI and I2C boards have no MarlinUI menu for this.

## What is saved

- **PWM and SPI:** the current values are saved to EEPROM with [`M500`](/docs/gcode/M500.html) and restored at
  startup with the other settings. [`M503`](/docs/gcode/M503.html) reports them as `M907`. After
  [`M502`](/docs/gcode/M502.html) (reset to defaults) they go back to `PWM_MOTOR_CURRENT` or
  `DIGIPOT_MOTOR_CURRENT`.
- **DAC:** the values are not in Marlin's EEPROM. They live in the DAC chip, and `M910` (or the LCD's DAC EEPROM
  Write) commits them.
- **I2C digipot:** `M907` changes are not saved. At the next boot the currents come from
  `DIGIPOT_I2C_MOTOR_CURRENTS`.

See [EEPROM Settings](/docs/features/eeprom.html) for how saving and loading work.

## Where current also changes by itself

- **Mechanical Gantry Calibration.** [`G34`](/docs/gcode/G034-mgc.html) lowers the Z motor current while it presses
  the gantry against the stops. `GANTRY_CALIBRATION_CURRENT` sets that value, and the build stops if the board
  has no adjustable current at all. This works with Trinamic drivers as well as the kinds on this page.

## Check it worked

1. Print the settings: `M907` on PWM and SPI boards, `M909` on a DAC board. The values should match what you set.
2. With the motors powered, measure the driver reference voltage, if your driver specifies one, and compare it with
   the driver's datasheet for your chosen current. The firmware does not measure current.
3. Run a long, fast travel on each axis and listen for skipped steps. Then feel the motor and driver after a
   long print. A motor too hot to touch continuously means the current is high for that motor.

## Pitfalls

- **Units differ by kind.** The same `M907 X1000` means 1000 mA on PWM, a raw value of 1000 (out of the 0-255 range) on an SPI
  digipot, and the 100% maximum on a DAC, whose values are capped. Check the table above first.
- **Changing the config does not change a saved value.** After editing `PWM_MOTOR_CURRENT` or
  `DIGIPOT_MOTOR_CURRENT`, send `M502` and `M500`, or the old EEPROM values stay in force.
- **A DAC chip keeps its own values.** Editing `DAC_MOTOR_CURRENT_DEFAULT` does not affect a chip that already holds
  non-zero values.
- **Do not copy values between boards.** The current for a given number depends on the board's sense resistors and
  reference circuit. 135 on a RAMBO is not 135 on another digipot board.
- **Not all drivers use this.** On Trinamic drivers `M907` is not available; use `M906`.
