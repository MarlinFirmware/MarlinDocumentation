---
title: Temperature Sensors
description: "Choosing and wiring Marlin's temperature sensors: thermistors, SPI RTD and thermocouple boards, analog thermocouple amplifiers, pullup resistors, and the chamber, board, probe and redundant sensors."
parent: Features
nav_order: 20.5
layout: article
toc: true
---

# Temperature Sensors

Marlin reads every heater and temperature sensor in the printer, and every safety check in [Thermal Protection](/docs/features/thermal_protection.html) depends on those readings being right. This page explains the kinds of sensor Marlin supports, how each one is chosen and wired, and where the sensor options live. Options themselves are listed in the [Temperature Sensors settings](/docs/settings/temperature_sensors.html).

## When this applies

Every printer needs at least one hotend sensor and one bed sensor if it has a heated bed. A sensor is required for every heater that Marlin controls. You choose the sensors in `Configuration.h` with `TEMP_SENSOR_0` (and `TEMP_SENSOR_1` and up for more hotends), `TEMP_SENSOR_BED`, and the optional sensors described below.

## The kinds of sensor

Marlin supports three families. Each one is selected with a sensor number, and the number tells Marlin how to convert the sensor's signal into a temperature.

- **Thermistors** are resistors whose resistance drops as they heat up. Most hotends and beds use a thermistor. Marlin has a built-in table for each common type, selected by a number such as `1` (100kΩ EPCOS) or `5` (100kΩ ATC Semitec 104GT-2). The [Thermistor Types appendix](/docs/appendix/thermistors.html) lists the numbers. If your sensor is not on the list, use a table that matches it closely, or use a custom sensor (`1000`) and enter its values in `Configuration_adv.h`.
- **SPI boards** read a sensor through a small board on the SPI bus. Three are supported: the MAX31865 for RTD sensors (Pt100 or Pt1000), and the MAX31855 and MAX6675 for thermocouples. They are selected with the sensor numbers `-5`, `-3` and `-2`.
- **Analog thermocouple amplifiers** turn a thermocouple's small voltage into a reading the board's ADC can measure. Marlin supports the ADS1118 (`-18`), AD8495 (`-4`) and AD595 (`-1`).

Two special values exist for development. `998` and `999` are dummy sensors that always report 25 °C or 100 °C. Never use them on a printer that runs unattended.

## Pullup resistors

A thermistor forms a voltage divider with a pullup resistor, and the pullup value must match the table you chose. The standard value is **4.7kΩ**, and most table numbers assume it. A few hotend sensors are designed for a **1kΩ** pullup, and their table numbers say so (for example, `110` is a Pt100 with a 1kΩ pullup). Using a table with the wrong pullup gives readings that are consistently wrong, so check the board's schematic or the sensor maker's notes before you change anything.

A custom sensor (`1000`) takes its pullup from `HOTEND0_PULLUP_RESISTOR_OHMS` (and the same setting for each hotend), together with its resistance at 25 °C and its beta value, in `Configuration_adv.h`.

## Wiring SPI and thermocouple sensors

SPI boards need a chip-select pin for each sensor, and Marlin will not build without it. The pin is defined in your board's pins file as `TEMP_0_CS_PIN` (and `TEMP_1_CS_PIN`, `TEMP_2_CS_PIN` for the other sensors).

Marlin uses the board's hardware SPI bus by default. If you also define the sensor's clock and data pins (`TEMP_n_SCK_PIN`, `TEMP_n_MISO_PIN`, and `TEMP_n_MOSI_PIN`), Marlin switches that sensor to software SPI on those pins. A MAX31865 on software SPI also needs its `TEMP_n_MOSI_PIN`, or the build stops. To keep hardware SPI even when those pins are defined, enable the `TEMP_SENSOR_n_FORCE_HW_SPI` option for that sensor.

SPI boards can only be used for the hotend sensors `TEMP_SENSOR_0` to `TEMP_SENSOR_2` and the bed sensor. They cannot be used for the chamber, board, probe or cooler sensors.

### MAX31865 (RTD)

An RTD sensor changes resistance with temperature in a known way. For the MAX31865 you tell Marlin three things, for each sensor that uses it:

- The sensor's nominal resistance, `MAX31865_SENSOR_OHMS_n`: `100` for a Pt100, `1000` for a Pt1000.
- The reference resistor on the board, `MAX31865_CALIBRATION_OHMS_n`. Most breakout boards use a 430Ω reference for a Pt100 and 4300Ω for a Pt1000. Check your board's marking.
- The number of wires, `MAX31865_SENSOR_WIRES_n` (2 to 4). Use the wire count that matches how the sensor is connected. For a 2-wire sensor, set `MAX31865_WIRE_OHMS_n` to the resistance of the leads so the reading is corrected for them.

The `_n` suffix is the sensor number: `0`, `1`, `2`, or `BED`.

### Thermocouples (MAX31855 and MAX6675)

A thermocouple needs no extra configuration beyond the sensor number and its chip-select pin. The MAX6675 reads 0 °C to 700 °C; the MAX31855 reads –200 °C to 700 °C.

Marlin tolerates a few bad readings in a row. If the reading has a fault more than `THERMOCOUPLE_MAX_ERRORS` times in a row (default `15`), Marlin prints a fault message on the serial port and treats the reading as over-temperature, which triggers a MAXTEMP error and shuts the heaters down. A single noisy reading does not stop the print. The fault message names the cause the chip reports. For the MAX31855 this is an open circuit or a short to ground or to VCC. For the MAX31865 it is an RTD threshold, a reference voltage or an under/over-voltage fault.

## Optional sensors

Besides the hotends and the bed, Marlin can read these sensors. Each is selected with its own `TEMP_SENSOR_` option, and each uses the same thermistor table numbers as the hotends unless the sensor maker specifies otherwise.

- **Chamber** (`TEMP_SENSOR_CHAMBER`): for an enclosed printer, to show and monitor the air temperature in the enclosure. The `M191` wait uses it. See the [Temperature Sensors settings](/docs/settings/temperature_sensors.html).
- **Board** (`TEMP_SENSOR_BOARD`): reads the controller board's own temperature, for monitoring the electronics. It needs a board that has a dedicated pin for this sensor.
- **Probe** (`TEMP_SENSOR_PROBE`): a temperature sensor in a probe, used by [Probe Temperature Compensation](/docs/features/probe_temp_compensation.html).
- **Cooler** (`TEMP_SENSOR_COOLER`): the cold side of a cooler, for the cooler controls described in the [Fans](/docs/features/fans.html) article.
- **SoC** (`TEMP_SENSOR_SOC`): the processor's internal temperature sensor, on boards that support it. It cannot be used for a hotend.

## Redundant sensor

A redundant sensor checks another sensor. Set `TEMP_SENSOR_REDUNDANT` to an unused sensor, then name the sensor it protects with `TEMP_SENSOR_REDUNDANT_SOURCE` (the sensor that gives the second reading) and `TEMP_SENSOR_REDUNDANT_TARGET` (the sensor it checks). If the two readings differ by more than `TEMP_SENSOR_REDUNDANT_MAX_DIFF` (default `10` °C), the print is aborted.

The redundant sensor's own normal job stops while it is used this way. Selecting the bed as the source, for example, disables the bed heating and monitoring. A redundant MAX thermocouple as the source needs its chip-select pin, like any other SPI sensor.

## Checking your sensors

Once the firmware is running, check each sensor before you trust it:

1. Send `M105` and confirm each heater reports a plausible temperature. The room temperature should be close to every sensor when the printer is cold.
2. Heat the hotend to about 150 °C and confirm the reading rises smoothly. A reading that jumps, or that stays fixed, points to wiring or a wrong table.
3. For SPI sensors, watch the serial port for the fault messages above while you check the wiring.

Don't rely on the dummy sensors (`998` and `999`) for any of these checks. They always report the same value, so they cannot show a fault.

## Pitfalls

- **Wrong table, wrong readings.** A table for a 4.7kΩ pullup on a 1kΩ divider reads far too cold or too hot, and PID tuning then looks wrong. Match the table, the pullup and the sensor.
- **MAX31865 wire count.** Setting 2 wires for a 4-wire sensor (or the reverse) gives a steady offset in the reading. Use the wiring you actually have.
- **Missing chip-select pin.** An SPI sensor with no `TEMP_n_CS_PIN` stops the build with an error. The pin belongs in the board's pins file, not in `Configuration.h`.
- **Sensors on the wrong slot.** SPI boards cannot be used for the chamber, board, probe or cooler sensors.

## Related settings and G-codes

- [Temperature Sensors settings](/docs/settings/temperature_sensors.html): sensor numbers, MAX31865 values and redundant sensors.
- [Temperature settings](/docs/settings/temperature.html): pullup resistors, MINTEMP and MAXTEMP, and the thermocouple options.
- [Thermistor Types](/docs/appendix/thermistors.html): the table numbers for each sensor type.
- [Thermal Protection](/docs/features/thermal_protection.html): what the heater safety checks do with a bad reading.
- [PID Temperature Control](/docs/features/pid_tuning.html): tune the heaters once the sensors read correctly.
- G-codes: [M105](/docs/gcode/M105.html) reports the sensor temperatures.
