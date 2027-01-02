---
title: Reporting
parent: Settings
layout: setting
section: reporting
settings:
- name: M114_DETAIL
  file: Configuration_adv.h
  type: switch
  disabled: true
  comment: Extra options for the M114 "Current Position" report
- name: M114_REALTIME
  file: Configuration_adv.h
  type: switch
  disabled: true
  comment: Real current position based on forward kinematics
- name: M114_LEGACY
  file: Configuration_adv.h
  type: switch
  disabled: true
  comment: '- `M114` used to synchronize on every call. Enable if needed.'
- name: AUTO_REPORT_FANS
  file: Configuration_adv.h
  type: switch
  disabled: true
  long: Auto-report fan speed with M123 S<seconds>. Requires fans with tachometer pins.
  comment: |-
    Auto-report fan speed with M123 S&lt;seconds&gt;

    Requires fans with tachometer pins
- name: REPORT_FAN_CHANGE
  file: Configuration_adv.h
  type: switch
  disabled: true
  comment: Report the new fan speed when changed by M106 (and others)
- name: FAN_MULTIPLIER
  file: Configuration_adv.h
  type: switch
  disabled: true
  since: 2.1.3.2
  requires: HAS_FAN
  long: 'Add `M106` parameters and LCD items that override the slicer''s part-cooling fan speeds during a print. `M106 L` locks the fans so `M106` and `M107` no longer change them, and `M106 U` unlocks. `M106 R<ratio>` scales the output of all part-cooling fans by 0.1 to 10. Neither setting is saved, both reset at power-up, and the end of a print job unlocks the fans. Not compatible with `LASER_SYNCHRONOUS_M106_M107`. See [Fan lock and multiplier](/docs/features/fans.html#fan-lock-and-multiplier).'
  comment: |-
    Add LCD menu items and M106 parameters to adjust part cooling fans while printing.

    - Lock Fans: Ignore M106 / M107 speed changes (e.g., from the slicer). M106 L locks, M106 U unlocks. The end of a print job also unlocks.
    - Fan Multiplier: Scale all part cooling fan speeds by a factor from 0.1 to 10. M106 R&lt;ratio&gt;.

    Note: These settings are not saved and reset at power-up.
- name: AUTO_REPORT_TEMPERATURES
  file: Configuration_adv.h
  type: switch
  long: It is recommended to enable this feature (along with `EXTENDED_CAPABILITIES_REPORT`) to install the [`M155`](/docs/gcode/M115.html) Auto-Report Temperature command. [`M115`](/docs/gcode/M115.html) tells Marlin to send the current temperature to the host at regular intervals, instead of requiring the host software to send [`M105`](/docs/gcode/M105.html) repeatedly. This saves a space in the command buffer and reduces overhead.
  comment: Auto-report temperatures with M155 S&lt;seconds&gt;
- name: AUTO_REPORT_REDUNDANT
  file: Configuration_adv.h
  type: switch
  disabled: true
  requires: AUTO_REPORT_TEMPERATURES && TEMP_SENSOR_REDUNDANT
  comment: Include the "R" sensor in the auto-report
- name: AUTO_REPORT_POSITION
  file: Configuration_adv.h
  type: switch
  disabled: true
  long: Auto-report position with `M154 S<seconds>`.
  comment: Auto-report position with M154 S&lt;seconds&gt;
- name: AUTO_REPORT_REAL_POSITION
  file: Configuration_adv.h
  type: switch
  disabled: true
  requires: AUTO_REPORT_POSITION
  comment: Auto-report the real position
- name: CAPABILITIES_REPORT
  file: Configuration_adv.h
  type: switch
  comment: '- `M115` Report capabilities. Disable to save ~1150 bytes of flash. Some hosts (and serial TFT displays) rely on this feature.'
- name: EXTENDED_CAPABILITIES_REPORT
  file: Configuration_adv.h
  type: switch
  requires: CAPABILITIES_REPORT
  long: This option adds a list of capabilities to the output of [`M115`](/docs/gcode/M115.html), allowing savvy host software to take advantage of add-ons like `AUTO_REPORT_TEMPERATURES`.
  comment: Include capabilities in M115 output
- name: M115_GEOMETRY_REPORT
  file: Configuration_adv.h
  type: switch
  disabled: true
  requires: CAPABILITIES_REPORT && EXTENDED_CAPABILITIES_REPORT
---

Options in the `reporting` section of the Marlin configuration files.

See [Host Interface](/docs/features/host_interface.html) for how these options work together.
