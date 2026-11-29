---
title: SHM node enclosure (FreeCAD)
type: folder-readme
project: SHM-Capstone / Claude Build
status: modelled and checked for interference; not sliced, not printed
updated: 2026-11-28
tags: [shm-capstone, claude-build, enclosure, freecad, 3d-print]
---

# Enclosure for the Claude Build node

> ICM: L3 reference and L4 artifacts of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: both boards as STEP models (`reference/`), the plug size of a USB-C cable, M3 screws.  
> **Output**: `SHM_Node_Enclosure.FCStd` (the editable model) and `export/` (STEP, STL, 3MF).

A two-part printable case for either board: a **base** the board sits in and a **lid**, held together by three
M3 screws that also clamp the board. Modelled in FreeCAD 1.1.4 on 2026-11-28 by Claude (AI assistant) through
Vector, as two Part Design bodies driven by one spreadsheet.

**State: a geometrically checked model. It has not been sliced and not been printed.** Fits, tolerances and print
quality are unknown until one is made.

![Closed case](renders/enclosure_closed.png)
![Base with the board](renders/enclosure_base_with_board.png)
![Seen from above: the marks on the lid](renders/enclosure_top.png)

## What it is

| Feature | How it is made | Number |
| --- | --- | --- |
| Shape | Follows the board's T outline with a gap all round | gap 1.2 mm, wall 2.4 mm |
| Base | Floor, wall, three bosses the board rests on, three ears | floor 3 mm, board 4 mm above the floor, ears with 4.5 mm holes |
| Lid | Top, a skirt that laps over the outside of the base wall, three posts that press on the board | top 2 mm, 5.5 mm of room above the board, lap 2 mm high |
| Screws | Three M3 × 14 through lid post, board hole and into the base boss, where they cut their own thread | clearance hole 3.4 mm, pilot hole 2.8 mm × 6 mm deep, about 4.9 mm of thread in the boss |
| Buttons | A 2.2 mm hole over RESET and over BOOT: press with a pin | - |
| LEDs | A 2.0 mm hole over each of the three | - |
| Marks, sunk 0.6 mm into the lid | A, B, C over the three accelerometers; "+X" with an arrow and "+Y" with an arrow | the node frame of the firmware: X to the right, Y toward the antenna, Z out of the lid |
| USB-C | An opening for a plug body up to 12.35 × 6.5 mm with 0.6 mm around it | see "The cable bay" |
| Overall size | with the ears | 112.6 × 78.2 × 16.1 mm (the lid alone 89.6 × 66.7 mm) |
| Plastic | base 16.19 cm³, lid 13.65 cm³ | about 21 g and 17 g if printed solid in PETG (1.27 g/cm³ assumed) |

The board lies in the base with its parts up. The same base takes both boards. The lid differs: on the EPDC board
the RESET button and two LEDs are in other places, so there is a second lid.

## The cable bay

The USB-C socket faces left out of the stem, under the left wing. A plug body of the largest size passes
0.65 mm from the wing's board edge: no printed wall fits there. So under the left wing the case is cut flush with
the board edge and left open as a bay for the cable. The lid carries a 1 mm rib over the board edge and the base
has its wall under it; 0.3 mm slits remain. **The case is therefore not sealed.** It keeps dust and fingers off the
board; rain needs a bag or an outer box.

A later board revision with J1 moved 3 mm or more toward the lower lobe would allow a closed wall
(`PCB Files/Claude Build/docs/09_PCB_LAYOUT_JLCPCB.md`, "USB plug clearance").

## What was checked, and what was not

| Check | Result |
| --- | --- |
| Solid overlap between base, lid and the board's STEP model (JLCPCB and EPDC) | 0 mm³ |
| Largest plug body against lid, base and board | 0.55, 0.60 and 0.65 mm clear |
| Top of the USB-C shell | 3.3 mm above the board, 2.2 mm under the lid |
| ESP32-S3 module to the walls | 1.25 mm |
| Nearest part to the lid's rib (R33) | 0.85 mm |
| Buttons to the lid's inside | 3.5 mm: the pin holes are needed |
| Faces steeper than 45° when printed as below | none, apart from the 0.6 mm sunk marks |
| Parameter change: the EPDC lid's values entered, rebuilt, exported, then the JLCPCB values restored | rebuilt without error; restored model has the same volume as before |

Not checked: any slicer, any print; whether a real cable fits the bay; how stiff the case is. **For measuring, the
case must sit rigidly on the structure.** A case that can rock or a soft pad under it adds a resonance of its own
to every record. The base is flat underneath for a clamp or adhesive, and the three ears take M4 screws or ties.
The first resonance of board and case was neither calculated nor measured.

## Printing (suggested, not tried)

| Part | File | Lay it |
| --- | --- | --- |
| Base | `export/print/SHM_Node_Enclosure_base.3mf` (or `.stl`) | floor on the bed |
| Lid for the JLCPCB board | `export/print/SHM_Node_Enclosure_lid_JLCPCB.3mf` (or `.stl`) | upside down, top face on the bed |
| Lid for the EPDC board | `export/print/SHM_Node_Enclosure_lid_EPDC.3mf` (or `.stl`) | the same |

No supports should be needed. Material: PETG or ASA, because the node sits in the sun; PLA softens at about 60 °C.
A 0.4 mm nozzle, 0.2 mm layers and three or more wall lines suit the 2.4 mm walls. Units in the files are
millimetres.

To buy: three M3 × 14 screws (countersunk heads sit in the lid's 1.5 mm chamfers; pan heads stand proud), and
whatever fixes the ears.

Without a printer: DOST-ASTI EPDC lists enclosure printing in ABS or PLA at ₱50 an hour (Citizen's Charter 2026,
page 33, in `Documents/For PCB Ordering - DOST/`). Of those two take ABS for outdoor use.

## Changing it

Open `SHM_Node_Enclosure.FCStd` in FreeCAD 1.1 and edit the spreadsheet `Params`; the model rebuilds. Negative
lengths must be typed as an expression, for example `=-22.9 mm` (as plain text they are stored as text).
Positions are in the model's own frame: X to the right, Y toward the antenna, origin on the board's axis of
symmetry at the middle line of the wings, Z up from the underside of the base.

| Group | Names in `Params` | Now |
| --- | --- | --- |
| Board outline | `board_wing_tip`, `board_wing_r`, `board_antenna_top`, `board_stem_half`, `board_lobe_bottom`, `pcb_t` | 39.75, 10.65, 16.8, 16.85, 39.8, 1.6 mm |
| Mounting holes | `h1_x`, `h1_y`, `h2_x`, `h2_y`, `h3_x`, `h3_y` | (-22.9, 6.2), (22.9, -6.2), (-5.7, -34.3) mm |
| USB-C | `usb_axis_y`, `usb_axis_h`, `usb_plug_h`, `usb_margin` | 17.475, 1.7, 6.5, 0.6 mm |
| Buttons | `sw1_x`, `sw1_y`, `sw2_x`, `sw2_y`, `button_hole_d` | (-11.7, -1.0), (12.0, -5.4), 2.2 mm |
| LEDs | `led1_x`, `led1_y`, `led2_x`, `led2_y`, `led3_x`, `led3_y`, `led_hole_d` | (-10.3, -24.0), (12.15, 9.0), (12.15, 4.7), 2.0 mm |
| Shell | `gap`, `wall`, `floor_t`, `standoff_h`, `headroom`, `lid_t` | 1.2, 2.4, 3.0, 4.0, 5.5, 2.0 mm |
| Joint | `split_above_pcb`, `seam_gap`, `lap_h`, `lap_t`, `lap_clear`, `rib_t`, `bay_slit` | 0.1, 0.25, 2.0, 1.2, 0.25, 1.0, 0.3 mm |
| Screws | `boss_d`, `pilot_d`, `pilot_depth`, `post_d`, `screw_clear_d`, `csk` | 7.0, 2.8, 6.0, 6.0, 3.4, 1.5 mm |
| Ears | `ear_w`, `ear_reach`, `ear_hole_d` | 12.0, 7.0, 4.5 mm |
| Marks | `mark_depth`, `letter_size`, `axis_text_size`, `axis_mark_x`, `axis_mark_y`, `sensor_a_x` … `sensor_c_y` | 0.6, 6.0, 5.0 mm; places of the marks |

For the EPDC lid set `sw1_x` = 13.1, `sw1_y` = 7.0, `led2_x` = 21.1, `led2_y` = 6.2, `led3_x` = 21.1,
`led3_y` = 8.6, `led_hole_d` = 1.6 (all mm), export the lid, and put the JLCPCB values back.

Features, in order. Base: `BaseShell`, `BaseCavity`, `BoardEdgeSlot`, `Bosses`, `PilotHoles`, `UsbNotchBase`,
`MountingEars`, `EarHoles`. Lid: `LidShell`, `SkirtPocket`, `LidCavity`, `ClampPosts`, `ScrewHoles`,
`ScrewCountersinks`, `UsbNotchLid`, `ButtonHoles`, `LedHoles`, `MarkSensorA`, `MarkSensorB`, `MarkSensorC`,
`MarkAxisX`, `MarkAxisY`. The marks are text shapes in Arial Bold.

## Files

| File | What it is |
| --- | --- |
| `SHM_Node_Enclosure.FCStd` | the FreeCAD model: spreadsheet `Params`, bodies `Base` and `Lid`, the JLCPCB board as a reference shape |
| `SHM_Node_Enclosure.*.FCBak` | FreeCAD's own backup copies; can be deleted |
| `export/SHM_Node_Enclosure_base.step`, `_lid_JLCPCB.step`, `_lid_EPDC.step` | the parts as solids, for other CAD programs |
| `export/SHM_Node_Enclosure_assembly_JLCPCB.step` | base, lid and the JLCPCB board together |
| `export/print/*.3mf`, `*.stl` | the three parts for a slicer |
| `renders/*.png` | seven pictures: closed, base with board, lid see-through, lid underside, USB side, top, top with the EPDC lid |
| `reference/Claude Build JLCPCB board.step`, `Claude Build EPDC board.step` | the boards as exported from KiCad |
| `reference/board-measurements.json`, `footprint-boxes.json` | the numbers measured from those models |

History: made in `PCB Files/Claude Build/enclosure/` and moved here on 2026-11-28, because the repository keeps
its three-dimensional models in `3D Files/`.
