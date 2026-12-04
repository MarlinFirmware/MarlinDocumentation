---
title: Pins
description: "How Marlin assigns pins to a board, how to override or disable them from configuration, which pins Marlin sets for you, and every pin the firmware uses."
layout: article
parent: Appendix
nav_order: 45
toc: true
---

# Pins

A *pin* is a connection on the controller board that Marlin reads or drives: a stepper's STEP signal, a heater's output, an endstop's input, a fan, a display line. Every function Marlin supports is wired to a pin by name in the firmware. Almost all of those names end in `_PIN` (`X_STEP_PIN`, `FAN0_PIN`, `FIL_RUNOUT_PIN`). A few do not, such as the display's `BTN_ENC`.

This page explains how the names get their values, how you can change them, and lists every pin Marlin uses. You rarely need to touch a pin for a stock board. You need this page when you add something the board did not plan for (a second filament sensor, a fan on a spare output), when you rewire, or when the build stops with a message that a pin is missing.

## How pins are defined

### The board decides

The `MOTHERBOARD` setting in `Configuration.h` names your controller board. Marlin uses that name to include a *pins file*, a header in the firmware's `src/pins/` folder named after the board family and model (for example `pins_RAMPS.h` or `pins_BTT_SKR_V1_4.h`). That file assigns a number or port name to each pin the board has:

```cpp
#define X_STEP_PIN    54
#define FAN0_PIN       9
```

How a pin is written depends on the board's processor. AVR and some 32-bit boards use plain numbers, STM32 boards use port names such as `PA5`, and LPC boards use `P2_04`. Analog inputs (the `TEMP_*_PIN` thermistor inputs, for example) use analog input numbers or port names that the board's hardware accepts for analog reading. The board's own documentation, and its pins file, tell you which header position corresponds to which name.

### What the board leaves out

After the board's pins file, Marlin reads `pins_postprocess.h`. It does three kinds of work:

- **Fills in missing pins** with `-1`, "no pin", so the rest of the firmware can test for them.
- **Works out pins from other pins** (see [Auto-assigned pins](#auto-assigned-pins) below).
- **Removes pins that your configuration makes meaningless**, such as the chip-select pin of a stepper driver that is not an SPI driver.

### Disabling a pin with -1

A pin whose value is `-1` does not exist as far as Marlin is concerned. Marlin's `PIN_EXISTS` test, which every feature that needs a pin uses, means "defined and not negative". So `-1` is how you turn a pin off:

```cpp
#define FAN1_PIN  -1   // Marlin ignores this fan output
```

Use it to free an output the board gives a default job (a fan, an LED) so you can use the pin for something else. It also silences a feature that would otherwise try to use a pin your board does not have. If a feature that you enabled requires a pin and the pin is `-1`, the build stops with a message that names the missing pin. The *Required Pins* section on each [feature page](/docs/features/index.html) lists those.

### Overriding a pin from configuration

Many pins can be set in `Configuration.h` or `Configuration_adv.h`. Where an option is listed there with its own `#define`, that is the supported way to point the feature at a different pin:

```cpp
#define FIL_RUNOUT_PIN  PC15    // use this input for the runout sensor
```

Marlin's board files guard many such pins (fans, runout sensors, power-supply control, case light, RGB and NeoPixel outputs, servo outputs, probe inputs) so your definition wins. In the reference below, pins marked **Configuration** are the ones that the example configuration files list. They are safe to set that way.

A pin that the board's pins file defines unconditionally cannot be overridden from configuration. The stepper pins and the pins of the main heaters and thermistors are usually defined that way. To change one, edit the board's pins file. The Marlin project aims to make most pins that people need to move overridable. If a pin ought to be overridable and is not, [open an issue](https://github.com/MarlinFirmware/Marlin/issues) and it will be considered case by case. If you only want to remap a part-cooling fan, use the [`PART_COOLING_FAN#_PIN`](#PART_COOLING_FAN0_PIN) options.

{: .important }
Check a pin against the board before you use it. Marlin does not know what else is wired to a pin; two functions on one pin is a wiring fault. A few of those combinations are caught at build time (a controller fan and a part-cooling fan on the same pin, for example), but most are not.

### Auto-assigned pins

`pins_postprocess.h` assigns these when the board's file does not:

- **Extra steppers.** A second X, Y or Z motor, a third or fourth Z, and the extra axes (I, J, K, U, V, W) take the STEP, DIR, ENABLE, microstep, chip-select and serial pins of the next unused extruder driver socket. Marlin stops with "No E stepper plug left" if there are not enough sockets. It does not use a socket for an axis that is chained to another driver.
- **Sensorless homing.** When an axis homes by StallGuard, its endstop pin comes from the `DIAG` pin of the driver socket in use.
- **Endstops.** A board that has a single `STOP` connector per axis gets it assigned to `MIN` or `MAX`, whichever the axis homes toward.
- **Filament sensor.** `FIL_RUNOUT1_PIN` is an alias of `FIL_RUNOUT_PIN`. Pins above `NUM_RUNOUT_SENSORS` are removed.
- **Fans.** Every `FAN#_PIN` that the board lacks is set to `-1`. Each `PART_COOLING_FAN#_PIN` defaults to the matching `FAN#_PIN`.
- **Software serial.** When only the TX pin of a UART-driven stepper driver is defined, the RX pin uses the same pin.
- **Display and temperature.** `NEOPIXEL_PIN` comes from the display or the board's NeoPixel connector, if there is one. `TEMP_SOC_PIN` comes from the processor's internal temperature channel.
- **Missing pins.** Pins such as `SD_DETECT_PIN`, the stepper microstep pins and the `FAN#_PIN` outputs are set to `-1` when the board has none.

### Finding out what a pin does

- The *Pin* column of the tables below says what the firmware does with it.
- Turn on `PINS_DEBUGGING` and use [`M43`](/docs/gcode/M043.html) to list every pin the firmware configured with its current state, or to watch one pin change.
- [`M42`](/docs/gcode/M042.html) sets a pin to a state. Marlin refuses to touch pins that it lists as sensitive (pins it uses itself, such as endstops, driver enable and chip-select lines) unless you add `I` to the command.

How to read the tables: <code>‹axis›</code> stands for each of `X`, `Y`, `Z`, `I`, `J`, `K`, `U`, `V`, `W`, `X2`, `Y2`, `Z2`, `Z3`, `Z4` and `E0` to `E7`. Not all of those exist on every machine. Expand the list under a row to see every name that row covers.

{% for group in site.data.pins.groups %}
## {{ group.title }}
{: #{{ group.id }} }

{% if group.intro %}{{ group.intro | markdownify }}{% endif %}

<table class="pin-table">
  <thead><tr><th>Pin</th><th>Purpose</th><th>Notes</th></tr></thead>
  <tbody>
{%- for p in group.pins %}
  {%- assign names = p.names | pin_names %}
    <tr>
      <td>
        <code>{{ p.names | pin_label | escape }}</code>
        {%- if p.config %}<br><span class="pin-config">Configuration</span>{% endif %}
        {%- if names.size > 1 %}
        <details><summary>{{ names.size }} names</summary>{% for n in names %}<span id="{{ n }}"></span>{{ n | setting_links }}{% unless forloop.last %}, {% endunless %}{% endfor %}</details>
        {%- else %}<span id="{{ names[0] }}"></span>
        {%- endif %}
      </td>
      <td>{{ p.what | markdownify | remove: '<p>' | remove: '</p>' }}</td>
      <td>
        {%- if p.needs %}<p><strong>Required:</strong> {{ p.needs | setting_links }}</p>{% endif %}
        {%- if p.auto %}<p><strong>Auto:</strong> {{ p.auto | setting_links }}</p>{% endif %}
        {%- if p.see %}<p><a href="{{ p.see[1] | relative_url }}">{{ p.see[0] }}</a></p>{% endif %}
      </td>
    </tr>
{%- endfor %}
  </tbody>
</table>
{% endfor %}
