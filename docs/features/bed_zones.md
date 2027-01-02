---
title: Bed Heating Zones
description: "Split a large heated bed into independently heated zones with BED_ZONES: wiring, configuration, selecting zones with M142, per-zone PID tuning and what the reports show."
parent: Features
nav_order: 21.5
layout: article
toc: true
---

# Bed Heating Zones

A large bed with one heater takes a long time and a lot of power to heat, even when the print covers only a
corner of it. A bed built from several heaters, each with its own thermistor, can heat only the part under the
print, and each part can be tuned and protected on its own. `BED_ZONES` lets Marlin run a bed like that.

Bed zones fit best on:

- **Large-format printers** whose beds are made of several heater pads or have several heating circuits.
- **Beds that heat unevenly**, such as a bed whose edges lose heat faster than its center, where each area needs its own control loop.
- **Printers that mostly print small parts** on a big bed, to save heat-up time and power.

A normal bed with one heater and one thermistor gains nothing from this feature.

{: .warning }
> Bed zones were added in Marlin 2.1.3.2 and have been tested in the simulator only. They have not been tested on
> real hardware yet. Check every zone's wiring and thermal protection carefully before leaving a zoned bed unattended.

## Requirements

- A heated bed with a thermistor (`TEMP_SENSOR_BED`). Other bed sensor types aren't supported.
- For every zone after the first: a spare **heater output** (for example an unused hotend heater output, or an
  external MOSFET driven by a spare pin) and a spare **thermistor input**. The first zone uses the board's normal bed
  heater and bed thermistor.
- Heater outputs rated for each zone's current. A pad that draws more than the output can handle needs an external
  MOSFET or solid-state relay.
- From 2 to 16 zones.

The build stops with an error if `BED_ZONES` is combined with:

- `PELTIER_BED`.
- These displays, which control the bed heater directly: JyersUI (`DWIN_CREALITY_LCD_JYERSUI`), ProUI
  (`DWIN_LCD_PROUI`), Sovol SV06 RTS (`SOVOL_SV06_RTS`), Creality RTS (`CREALITY_RTS`), DGUS displays (classic and
  `DGUS_LCD_UI_RELOADED`), and the MKS LVGL UI (`TFT_LVGL_UI`).

## How it works

Each zone is its own heater: it has its own target temperature, its own PID loop (or bang-bang control without
`PIDTEMPBED`), and its own thermal protection.

- **Thermal protection** runs for every zone. MAXTEMP, MINTEMP, thermal runaway and the heating watchdog are checked
  per zone using the normal bed settings (`BED_MAXTEMP`, `BED_MINTEMP`, `THERMAL_PROTECTION_BED_PERIOD` and so on). A
  fault in one zone halts the printer like any bed fault. Most faults name the zone on the serial port, for example
  `Bed zone 2 MAXTEMP` or `Bed zone 1 heating failed`. Thermal runaway doesn't say which zone it was. See [Thermal Protection](/docs/features/thermal_protection.html).
- **Active zones.** One set of zones is *active*. Bed commands that don't name a zone (`M140 S60`, `M190 S60`,
  LCD preheat) apply to the active zones only. Pick the active zones with [`M142`](/docs/gcode/M142.html).
- **Features that heat the bed on their own**, such as [`G26`](/docs/gcode/G026.html), [`G76`](/docs/gcode/G076.html) and
  probe preheating, heat the active zones too. Marlin doesn't know where each zone sits on the bed, so it can't pick the
  zone under the probe. When one of these features, or the LCD Cooldown item, switches the bed off, every zone is
  switched off.
- **Waiting.** [`M190`](/docs/gcode/M190.html) waits only for the zones it set, comparing each zone with its own target and
  ignoring zones that are off.
- **Reports.** Hosts see one bed temperature, `B:`, which is the hottest active zone, so they keep working. The
  individual zones are reported as extra fields (see [Check the zones](#check-the-zones)).

## Configure

Enable `BED_ZONES` in `Configuration_adv.h` and set its options. The full list is on the
[Temperature settings page](/docs/settings/temperature.html#BED_ZONES).

1. Set [`BED_ZONES_COUNT`](/docs/settings/temperature.html#BED_ZONES_COUNT) to the number of zones. Zones are numbered
   from 0. A count of 1 builds, but it is just a normal bed without any zone features.
2. List one heater output per zone in [`BED_ZONE_HEATER_PINS`](/docs/settings/temperature.html#BED_ZONE_HEATER_PINS). The
   first entry must be `HEATER_BED_PIN`. All zones use the `HEATER_BED_INVERTING` setting.
3. List one thermistor input per zone in [`BED_ZONE_SENSOR_PINS`](/docs/settings/temperature.html#BED_ZONE_SENSOR_PINS). The
   first entry must be `TEMP_BED_PIN`.
4. If a zone has a different thermistor from the bed's, set its type with
   [`BED_ZONE_SENSOR_TYPE_<n>`](/docs/settings/temperature.html#BED_ZONE_SENSOR_TYPE_N). Zones without one use `TEMP_SENSOR_BED`.
5. Optionally, define presets of zones in [`BED_ZONE_MASKS`](/docs/settings/temperature.html#BED_ZONE_MASKS) and set
   [`BED_ZONE_MASK_COUNT`](/docs/settings/temperature.html#BED_ZONE_MASK_COUNT) to how many there are. Preset 0 is the
   active set at power-on. Without presets, all zones are active at power-on.
6. With `PIDTEMPBED`, optionally give each zone starting PID values in
   [`BED_ZONE_PID_VALUES`](/docs/settings/temperature.html#BED_ZONE_PID_VALUES). Without it, every zone starts with
   `DEFAULT_BED_KP`, `DEFAULT_BED_KI` and `DEFAULT_BED_KD`.

Both pin lists, and the preset list, must have exactly as many entries as their count, or the build stops with an
error saying which list is wrong.

### Zone masks

A *mask* is a number where bit *n* selects zone *n*. Write it in binary to see which zones it selects, reading from
the right:

| Mask (binary) | Decimal | Zones |
|---------------|---------|-------|
| `0b0001`      | 1       | 0     |
| `0b0011`      | 3       | 0 and 1 |
| `0b0101`      | 5       | 0 and 2 |
| `0b1111`      | 15      | 0, 1, 2 and 3 |

`BED_ZONE_MASKS` can use the `0b` form. G-code parameters take the decimal value, for example `M142 K5`.

For a 4 × 4 grid numbered row by row (zones 0 to 15), the example in `Configuration_adv.h` defines one preset for the
outer ring of zones (`0b1111100110011111`) and one for the 2 × 2 center (`0b0000011001100000`).

## Use

| Task | G-code |
|------|--------|
| Show the active zones | `M142` |
| Make zones 0 and 1 active | `M142 K3` |
| Make preset 1 active | `M142 P1` |
| Heat the active zones to 60°C | `M140 S60` |
| Heat zone 2 only | `M140 S60 A2` |
| Heat zones 0 and 2 and wait for them | `M190 S60 K5` |
| Turn off the whole bed | `M140 S0` |
| Turn off zone 2 only | `M140 S0 A2` |

Changing the active zones with `M142` doesn't change any zone's target. A zone you heated keeps heating until you set
its target to 0. `M140 S0` turns off every zone, active or not, so normal end G-code turns off the whole bed.

In a slicer's start G-code, put `M142` before the bed heating commands, so the same G-code heats the right zones
whatever was active before. For example, for a print that fits on the front half of the bed:

```gcode
M142 K3      ; front two zones
M190 S60     ; heat them and wait
```

On the LCD, the Temperature and Tune menus have a **Bed Zone _n_** item for each zone, and preheating sets the active
zones. On a touch display, tapping the bed on the status screen sets the active zones.

## Tune each zone

With `PIDTEMPBED`, each zone has its own PID values. Tune one zone at a time, at the temperature you print at:

```gcode
M303 E-1 A1 C8 S60 U1   ; tune zone 1 and use the result
M500                    ; save
```

[`M303`](/docs/gcode/M303.html) reports the result as `M304 A1 P… I… D…`. Set values by hand with
[`M304 A<zone> P… I… D…`](/docs/gcode/M304.html). `M304` with no parameters lists every zone. With `PID_EDIT_MENU` and
`PID_AUTOTUNE_MENU`, **Configuration > Temperature > Heater Tuning** has **Zone _n_ PID-P/I/D** and **Autotune Zone _n_**
items.

For how to judge a result and the test conditions, see [PID Temperature Control](/docs/features/pid_tuning.html).

## Check the zones

With more than one zone, [`M105`](/docs/gcode/M105.html) adds a temperature and target for every zone, then a power value
for every zone:

```
ok T:21.50 /0.00 B:41.20 /60.00 BZ0:21.30 /0.00 BZ1:41.20 /60.00 @:0 B@:127 BZ0@:0 BZ1@:127
```

- `B:` is the hottest active zone, with the highest target among the active zones.
- `B@:` is the highest power of any zone.
- `BZ<n>:` and `BZ<n>@:` are zone *n*'s temperature, target and power. Zones 10 to 15 are written `BZA` to `BZF`.

Heat each zone alone (`M140 S50 A<n>`) and check that the matching `BZ<n>` rises and that no other zone does. A zone
whose temperature doesn't move has its heater or thermistor on the wrong pin, or the two swapped with another zone's.

With `EXTENDED_CAPABILITIES_REPORT`, [`M115`](/docs/gcode/M115.html) reports `Cap:BED_ZONES:<count>`, so a host can tell
that the `BZ<n>` fields are present.

## Saved settings

With `EEPROM_SETTINGS`, [`M500`](/docs/gcode/M500.html) saves the active zones and every zone's PID values,
[`M501`](/docs/gcode/M501.html) loads them, and [`M502`](/docs/gcode/M502.html) resets them to preset 0 and the configured PID
values. [`M503`](/docs/gcode/M503.html) reports them as `M142 K<mask>` and one `M304 A<zone>` line per zone.

Enabling `BED_ZONES` (or changing the number of zones) changes the layout of the saved settings, so the first start
with the new firmware can't read the old settings and uses the configured defaults instead. Check your settings,
then save them again with `M500`.

## Errors

| Message | Cause | Fix |
|---------|-------|-----|
| `?No bed zone A<n>` | `A` names a zone that doesn't exist. | Zones are numbered from 0 to `BED_ZONES_COUNT` − 1. |
| `?K selects no bed zones` / `?No bed zones selected` | The mask has no bits for existing zones. | Use a mask below 2<sup>count</sup>. |
| `?No bed zone preset P<n>` / `?No bed zone presets` | `M142 P` names a preset that isn't defined. | Presets are numbered from 0. Define them in `BED_ZONE_MASKS`. |
| `Bed zone <n> MAXTEMP`, `Bed zone <n> MINTEMP` (zones 1 and up), `Bed zone <n> heating failed` | A thermal fault in that zone, followed by the normal bed error. The printer halts. | See [Thermal Protection](/docs/features/thermal_protection.html), and check that zone's heater and thermistor wiring. |
