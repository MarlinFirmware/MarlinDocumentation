---
title: Printing & Design Tips
description: Practical advice for getting good prints and strong parts — calibration, choosing a material, and designing parts that suit FDM printing.
parent: Introduction
layout: page
nav_order: 3
toc: true
back_to_top: true
---

# Printing & Design Tips

Marlin moves the printer, but the quality of a part also depends on how well the machine is tuned, which plastic
you print it in, and how the part was designed. This page collects the advice that matters most and points to
the people who have already explained it well. Sources are listed in the [notes](#notes) at the bottom.

## Start with a calibrated printer

A well-designed part can still fail on a printer that over-extrudes or has a bad first layer. Work through
calibration once on a new or rebuilt machine, then again when you change the hotend, extruder or nozzle.

Michael Laws' **[Teaching Tech calibration site](https://teachingtechyt.github.io/calibration.html)** is the
best free walkthrough. It generates test G-code for your printer and explains how to read each result.[^tt-cal]
Each step lines up with a Marlin feature:

| Calibration step | Teaching Tech guide | Marlin page |
|---|---|---|
| Heater stability | [PID Autotune](https://teachingtechyt.github.io/calibration.html#pid) | [PID Tuning](/docs/features/pid_tuning.html) |
| First layer and Z offset | [First Layer](https://teachingtechyt.github.io/calibration.html#firstlayer) | [Bed Tramming](/docs/features/bed_tramming.html), [Z Offset & Babystepping](/docs/features/z_offset_babystepping.html) |
| Extruder steps | [E-steps](https://teachingtechyt.github.io/calibration.html#esteps) | [`M92`](/docs/gcode/M092.html) |
| Flow | [Flow](https://teachingtechyt.github.io/calibration.html#flow) | Slicer setting |
| Temperature | [Temperature](https://teachingtechyt.github.io/calibration.html#temp) | Slicer setting |
| Retraction | [Retraction](https://teachingtechyt.github.io/calibration.html#retraction) | Slicer, or [Firmware Retraction](/docs/features/fwretract.html) |
| Pressure control | [Linear Advance](https://teachingtechyt.github.io/calibration.html#linadv) | [Linear Advance](/docs/features/lin_advance.html) |
| Ringing and speed | [Acceleration](https://teachingtechyt.github.io/calibration.html#accel), [Speed](https://teachingtechyt.github.io/calibration.html#speed) | [Motion Limits](/docs/features/motion_limits.html), [Input Shaping](/docs/features/input_shaping.html) |

{% include video.html id="rp3r921DBGI" title="3D printer calibration revolutionised - Step by step to better print quality" by="Teaching Tech" %}

Save each result with [`M500`](/docs/gcode/M500.html) so it survives a restart. If a test print goes wrong, the
[Teaching Tech troubleshooting guide](https://teachingtechyt.github.io/troubleshooting.html) and Marlin's
[Troubleshooting Tips](/docs/appendix/troubleshooting.html) cover the common faults.

## Choosing a material

Pick the plastic for the job the part has to do: how hot it gets, whether it takes impacts, whether it lives
outdoors. Temperatures below are the ranges Prusa Research gives for its own filaments;[^prusa-mat] always
start from the range printed on your spool.

| Material | Nozzle | Bed | Enclosure | Good for | Watch out for |
|---|---|---|---|---|---|
| **PLA** | 185–235 °C | 50–60 °C | No | Prototypes, stiff parts, most indoor parts. Easiest to print. | Brittle; softens around 60 °C, so not for a hot car or near a motor. |
| **PETG** | 215–270 °C | 70–90 °C | No | Tougher than PLA, handles more heat. Good everyday functional material. | Less stiff than PLA. Strings. Sticks so well to smooth PEI it can tear it — use glue stick as a release layer. |
| **ABS / ASA** | 220–275 °C | 90–110 °C | Recommended | Impact resistance, heat up to about 100 °C. ASA resists UV for outdoor parts. | Warps and cracks without an enclosure. Needs ventilation. |
| **TPU (flexible)** | 220–260 °C | 40–85 °C | No | Tires, feet, gaskets, bumpers, flexible couplings. | Print slowly. A direct-drive extruder handles it far better than a Bowden. |
| **Nylon (PA)** | 240–285 °C | 70–115 °C | Recommended | Tough, low friction, good for gears and wear parts. | Soaks up moisture fast — print from a dry box. Warps. |
| **Polycarbonate (PC)** | 270–275 °C | 100–115 °C | Recommended | Strength and heat resistance. | Needs a hotend and bed that reach these temperatures, and an enclosure. |
| **Fiber-filled (CF/GF)** | 225–290 °C | 40–120 °C | Depends on base plastic | Stiff, dimensionally stable parts. | Abrasive — needs a hardened nozzle. More brittle, weaker between layers. |

CNC Kitchen's tests of PLA, PETG and ASA put numbers on these trade-offs: PLA was the stiffest and strongest
in static tests, PETG was tougher, and ASA took by far the most impact.[^cnck-mat]

**Dry your filament.** Most plastics absorb water from the air. Wet filament pops and hisses at the nozzle, strings,
and makes weak, rough parts. Nylon and TPU need drying almost every time; PLA and PETG benefit too. A filament
dryer or food dehydrator set a little below the plastic's softening point works; a vacuum on its own
doesn't.[^cnck-dry]

**Abrasives wear brass nozzles.** Carbon or glass fiber wears out a brass nozzle quickly, and even some pigments
(glow-in-the-dark, some whites) wear it over time. A worn nozzle causes stringing and gaps. Use a hardened steel or
other wear-resistant nozzle, and re-run [Linear Advance](/docs/features/lin_advance.html) and flow calibration
after the change.[^cnck-nozzle]

**Hotter needs more from the machine.** Materials above about 250 °C need an all-metal hotend, and Marlin's
[`HEATER_0_MAXTEMP`](/docs/settings/temperature.html#HEATER_0_MAXTEMP) must allow the temperature you want.
Marlin won't set a target within [`HOTEND_OVERSHOOT`](/docs/settings/temperature.html#HOTEND_OVERSHOOT)
(15 °C by default) of the maximum. After changing hotend or temperature range, re-tune
[PID](/docs/features/pid_tuning.html) and check that [Thermal Protection](/docs/features/thermal_protection.html)
is still enabled.

{% include video.html id="jN26oXPNZd0" title="Things you should know about your filaments" by="Thomas Sanladerer" %}

Thomas Sanladerer has a video for each common material: [PLA](https://www.youtube.com/watch?v=unmvWkfpmRE),
[PETG](https://www.youtube.com/watch?v=8_adY2K-YIc), [ABS](https://www.youtube.com/watch?v=YCdvL87bv0w), and
[flexibles and nylon](https://www.youtube.com/watch?v=KhYfhACp8tU).[^tom-mat] For more materials see the
[Prusa material guide](https://help.prusa3d.com/filament-material-guide) and the
[Simplify3D materials guide](https://www.simplify3d.com/resources/materials-guide/).

## Designing parts for printing

A printed part is built from stacked layers, and that shapes what prints well and where it is weak.

### Orient for strength

The bond between layers is the weakest direction — often around half the strength of the plastic along a
layer.[^cnck-orient] Turn the part so the main load runs **along** the layers, not across them. A bracket printed
standing up can snap along a layer line under a load it would carry easily if printed lying down. If no
orientation works for every load, tilting the part to around 45° is a good compromise. A slight tilt doesn't help.

{% include video.html id="7aJ4dDyyf20" title="Stop Printing Flat: The 45° Secret for Stronger Parts" by="CNC Kitchen" %}

### Walls before infill

The outer walls carry most of a part's bending load. Adding perimeters makes a part stronger for less plastic
than raising infill: in CNC Kitchen's tests six perimeters matched two perimeters with 100% infill.[^cnck-infill]
For functional parts start with 3–4 perimeters and 15–30% infill, and add walls before infill.

### Overhangs, bridges and holes

- **Overhangs** up to about 45° from vertical print without support. Steeper than that, reorient the part,
  add support, or redesign the face.[^prusa-design][^hubs]
- **Bridges** over short gaps (under about 5 mm) print cleanly. Longer bridges sag.[^hubs]
- **Edges on the bed**: use a 45° chamfer, not a fillet. A fillet turns into a steep overhang at the bottom, and a
  chamfer also hides "elephant's foot."[^prusa-design]
- **Holes** print slightly small, especially vertical ones. Where size matters, print a test piece and adjust the
  model, or print undersize and drill to size.[^hubs] Horizontal holes print better with a pointed "teardrop" top.
- **Thin walls** must be at least one extrusion width (about 0.45 mm with a 0.4 mm nozzle). Design walls in
  multiples of the extrusion width.[^prusa-design]

### Fits and tolerances

Leave clearance between parts that fit together — about 0.3 mm is a good starting point for moving
parts.[^prusa-design] The right value depends on your printer and material, so print a small test piece first.
A press-fit bearing seat that comes out too tight is quicker to fix in a 10-minute test than in a 10-hour part.
Accurate fits also depend on a calibrated printer: check [steps per mm](/docs/gcode/M092.html) and flow before
blaming the model.

### Threads and fasteners

Printed threads wear out. For screws that will be taken out more than a few times, use **heat-set inserts**
(melt them in with a soldering iron) or **captive nuts** in a printed pocket. Make insert holes straight and about
1 mm deeper than the insert.[^cnck-inserts] In CNC Kitchen's tests a heat-set insert resisted torque best, and a nut
pressed into a pocket resisted pull-out best — a nut slid in from the side did worst.[^cnck-threads]

{% include video.html id="2wRc1KbEAU8" title="HELICOIL®, Threaded Insert or Embedded Nut in 3D Prints?" by="CNC Kitchen" %}

### Split big or awkward parts

If a part can't be printed in its strongest orientation without lots of support, split it into pieces that can,
then bolt, pin or glue them back together. Smaller pieces are also quicker to reprint when one breaks.

## Functional and mechanical parts

James Bruton (XRobots) builds walking robots, gearboxes and exoskeletons mostly from printed parts and publishes
the CAD and code on [GitHub](https://github.com/XRobots).[^bruton-gh] His builds show what printed plastic can
do when it's paired with the right hardware.

- **PLA is enough for a lot.** His openDog V3 quadruped is printed entirely in PLA, including its cycloidal
  gearboxes — larger parts at about 15% infill with 3 perimeters, gearbox internals at 4 perimeters and 30–40%
  infill.[^opendog]
- **Buy the parts plastic is bad at.** Shafts turn in ball bearings, not in printed holes. Long structural
  members are carbon-fiber tubes joined by printed parts.[^opendog] Leave plenty of plastic around bearing
  seats — his printed pulleys cracked there until he thickened them.[^bruton-cyc]
- **Spread the load over many teeth.** Small printed gear teeth break under shock. Belts and cycloidal drives
  share the load across many teeth or lobes, which suits plastic.[^bruton-cyc] He has tested printed
  cycloidal, strain-wave and planetary gearboxes side by side.[^bruton-gearbox]
- **Use a different material where it's needed.** A strain-wave gearbox needs a flexible part, so he printed
  that one part in TPU and the rest in PLA.[^bruton-gearbox]
- **Keep heavy parts out of moving limbs.** openDog V3 mounts the knee motor and gearbox at the hip and drives
  the knee through a belt, so the lower leg carries no motor.[^opendog]
- **Test small, then iterate.** He prints a small test piece to check a bearing fit before printing a big
  gearbox housing,[^bruton-gearbox] and openDog has gone through three complete versions.

{% include video.html id="pWMB5VbLb6w" title="Experiments with Cycloidal Drives" by="James Bruton" %}

## More to watch and read

- [Teaching Tech troubleshooting guide](https://teachingtechyt.github.io/troubleshooting.html) — symptoms,
  causes and fixes, with Marlin G-code examples.
- [Designing STRONG parts: tips and tricks](https://www.youtube.com/watch?v=yP7_qZ_Mi78) — Teaching Tech.
- [3D Printing Basics: Common Issues and Solutions](https://toms3d.org/2020/07/07/3d-printing-basics-common-issues-and-solutions/)
  — Thomas Sanladerer.
- [Do you really need to dry your filament?](https://www.youtube.com/watch?v=5CFxT1q6dX8) — Thomas Sanladerer.
- [INFILL pattern and SHELLS](https://www.youtube.com/watch?v=AmEaNAwFSfI) — CNC Kitchen.
- [Modeling with 3D printing in mind](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135)
  — Prusa Knowledge Base.
- [How to design parts for FDM 3D printing](https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/)
  — Protolabs Network (Hubs).
- [Robot Dog V3 - 3D Printed & Open Source](https://www.youtube.com/watch?v=yXA_KeuYpCY) — James Bruton.

## Notes

[^tt-cal]: Michael Laws, [Teaching Tech 3D Printer Calibration](https://teachingtechyt.github.io/calibration.html).
[^prusa-mat]: Prusa Research, [Filament Material Guide](https://help.prusa3d.com/filament-material-guide).
[^cnck-mat]: Stefan Hermann, [Comparing PLA, PETG & ASA](https://www.cnckitchen.com/blog/comparing-pla-petg-amp-asa-feat-prusament), CNC Kitchen.
[^cnck-dry]: Stefan Hermann, [Comparison of filament drying methods](https://www.cnckitchen.com/blog/filament-drying-methods-dehydrator-vacuum-oven-desiccant), CNC Kitchen.
[^cnck-nozzle]: Stefan Hermann, [How much abrasive filaments damage your nozzle](https://www.cnckitchen.com/blog/how-much-abrasive-filaments-damage-your-nozzle), CNC Kitchen.
[^tom-mat]: Thomas Sanladerer, "Things you should know about…" series (2018), [Made with Layers](https://www.youtube.com/watch?v=jN26oXPNZd0) on YouTube.
[^cnck-orient]: Stefan Hermann, [Stop Printing Flat: The 45° Secret for Stronger Parts](https://www.cnckitchen.com/blog/stop-printing-flat-the-45-secret-for-stronger-parts), CNC Kitchen.
[^cnck-infill]: Stefan Hermann, [INFILL pattern and SHELLS](https://www.youtube.com/watch?v=AmEaNAwFSfI), CNC Kitchen.
[^prusa-design]: Prusa Research, [Modeling with 3D printing in mind](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135).
[^hubs]: Protolabs Network, [How to design parts for FDM 3D printing](https://www.hubs.com/knowledge-base/how-design-parts-fdm-3d-printing/).
[^cnck-inserts]: Stefan Hermann, [Tips and tricks for heat-set inserts](https://www.cnckitchen.com/blog/tips-and-tricks-for-heat-set-inserts), CNC Kitchen.
[^cnck-threads]: Stefan Hermann, [Helicoils, Threaded Inserts and Embedded Nuts in 3D Prints](https://www.cnckitchen.com/blog/helicoils-threaded-insets-and-embedded-nuts-in-3d-prints-strength-amp-strength-assessment), CNC Kitchen.
[^bruton-gh]: James Bruton, [XRobots on GitHub](https://github.com/XRobots).
[^opendog]: James Bruton, [openDog V3 README](https://github.com/XRobots/openDogV3) and [Robot Dog V3 - 3D Printed & Open Source #1](https://www.youtube.com/watch?v=yXA_KeuYpCY).
[^bruton-cyc]: James Bruton, [Experiments with Cycloidal Drives](https://www.youtube.com/watch?v=pWMB5VbLb6w).
[^bruton-gearbox]: James Bruton, [Testing: Cycloidal vs Harmonic Drive 3D Printed Reducers](https://www.youtube.com/watch?v=KodT7lQyYkk), [Experimental Harmonic Drive Reducer](https://www.youtube.com/watch?v=QoBgSWkJyM4), and [Building a Quadruped I can Ride on - Gearbox development](https://www.youtube.com/watch?v=bp9HsysRu-M).
