---
title: Enclosure for the hand-etched prototype (FreeCAD)
type: folder-readme
project: SHM-Capstone / Claude Build
status: modelled and checked for collisions; not sliced, not printed
updated: 2026-11-29
tags: [shm-capstone, claude-build, enclosure, freecad, 3d-print, prototype]
---

# Enclosure for the Claude Build prototype (board revision P3)

> ICM: L3 reference and L4 artifacts of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: the routed prototype board as a STEP model (`SHM_Prototype_P3_board_assembly.step`, exported from
> `PCB Files/Claude Build/Prototype/`), the largest USB-C plug body, M3 screws.  
> **Output**: `SHM_Prototype_Enclosure.FCStd` (the editable model), `export/` (STEP) and `export/print/` (STL, 3MF).

A two-part printable case in the board's own shield shape: a **base** the board is screwed onto and a **lid**.
Four M3 screws go through the lid, the board and into the base, so one set of screws clamps everything and
nothing can rattle. Modelled in FreeCAD 1.1.4 on 2026-11-29 by Claude (AI assistant) through Vector, as two Part
Design bodies driven by one spreadsheet (`Params`).

**State: a geometrically checked model. It has not been sliced and not been printed.** Fits, tolerances and print
quality are unknown until one is made.

![Closed, from the USB end](renders/prototype_enclosure_closed.png)
![Seen from above](renders/prototype_enclosure_top.png)
![Base with the board](renders/prototype_enclosure_base_with_board.png)
![Lid lifted](renders/prototype_enclosure_exploded.png)

## What it is

| Feature | How it is made | Number |
| --- | --- | --- |
| Shape | The board's twelve-sided outline with a gap all round; the top edge cut at 45 degrees | gap 0.6 mm, wall 2.4 mm, body 78 x 65 x 31.5 mm, with the ears 98 x 75 mm |
| Base | Floor, a low wall with a lip the lid fits over, four bosses the board rests on, three ears | floor 3 mm, board 6.5 mm above the floor, ears 14 mm wide with 4.5 mm holes |
| Lid | Top, walls, four posts that press on the board | top 2.4 mm, 18 mm of room above the board |
| Screws | Four M3 x 30 (pan head or countersunk) through lid post and board hole into the base boss, where they cut their own thread | clearance hole 3.4 mm with a 1.5 mm countersink, pilot hole 2.8 mm x 8.8 mm deep, about 8 mm of thread in the boss, 0.7 mm of floor left under the hole |
| USB-C | A window in the wall at the USB end, its two lower corners cut at 45 degrees | 13.5 x 9.0 mm: 0.52 mm round the largest plug body (12.35 x 6.5 mm) |
| Vents | Five chevron slots in the top, over the controller, pointing toward +Y; five slots low in the tail wall | out: 154 mm2; in: 72 mm2, plus what the USB window leaves |
| LEDs | A tube from the lid down to each LED, closed at the top by a 0.4 mm skin, with a ring sunk round it | tube bore 3.6 mm, ends 11 mm above the board. In a dark or opaque plastic drill the skin out with a 3 mm bit, or set `led_skin` to 0 |
| Marks, sunk 0.6 mm into the lid | A, B, C over the three sensors; STATUS and ACT; "+X" and "+Y" with arrows; SHM-P3 | the node frame of the configuration: X to the right, Y toward the USB end, Z out of the lid |
| Plastic | base 18.15 cm3, lid 22.50 cm3 | about 23 g and 29 g if printed solid in PETG (1.27 g/cm3 assumed) |

## Heat: what the vents and the colour are for

Estimates, with their assumptions. Nothing here was measured.

| Source | Heat | Assumption |
| --- | --- | --- |
| The electronics | about 0.5 W | the SuperMini with Wi-Fi on, about 100 mA from 5 V on average; the three sensors together take about 1 mA |
| Sun on the lid, light grey or white | about 1.3 W | 1000 W/m2 on the 42 cm2 top, 30 % absorbed |
| Sun on the lid, black | about 3.8 W | the same, 90 % absorbed |

- The case has about 162 cm2 of outer surface. With 10 W/m2K to still air (assumed), 0.5 W warms a closed case by
  about 3 K. The electronics alone are not the problem.
- Full sun on a black lid brings in seven times that. **Print the lid in a light colour, and in PETG or ASA, not
  PLA**: PLA softens near 60 C, which a dark part in the sun reaches.
- The vents let the air that the lid heats leave at the top and be replaced from the tail. Outlet over the
  controller, the one part that makes heat; inlet at the far end so that the air passes through the whole case.
- The sensors sit away from the controller: A and B on the wings, C in the tail, all below the controller's level.
  An ADXL335's zero point moves by about 1 mg per kelvin (data sheet, typical): slow warming shifts the offset,
  not the frequencies that are read from the spectrum.
- **The vents make the case open to rain and dust.** It is a case for fair weather and the bench. For rain it
  needs a cover or an outer box.

## What was checked, and what was not

| Check | Result |
| --- | --- |
| Solid overlap between base, lid and each of the board's 19 parts | 0 mm3 everywhere |
| Controller (top of its USB-C shell) to the lid's inside | 2.47 mm |
| Wing sensors to the walls | 2.46 mm |
| Sensor C to the tail posts | 2.58 mm |
| LED tip to the mouth of its tube | 0.7 mm, with the LED standing as drawn (tip 10.3 mm above the board) |
| Header pins under the board (4.4 mm long as drawn, untrimmed) to the floor | 2.1 mm |
| Largest USB-C plug body on the socket's axis, pushed home | 0.52 mm clear of the lid, 0 mm3 overlap. The socket's face is 4.8 mm inside the outer wall |
| Faces flatter than 45 degrees when printed as below | Lid: the 0.6 mm sunk marks, the sill of the USB window (a 10.5 mm bridge) and the ends of the five inlet slots (1.8 mm bridges). Base: none |
| Parameter change: headroom 20, wall 2.8, gap 0.8, board 7.5 mm above the floor, four chevrons | rebuilt without error to 79.2 x 66.2 x 34.5 mm; the original values restored and the model has the same volumes as before |
| Stiffness of the board on its four screws (rough estimate) | first bending mode in the order of 1 kHz (a simply supported 60 x 46 mm plate of 1.6 mm FR-4 carrying 12 g), far above the 50 Hz the sensors pass |

Not checked: any slicer, any print; whether your cable's plug fits the window; whether an M3 screw cuts a good
thread in a 2.8 mm hole in your plastic (drill the pilot to suit); the real height of the parts on a board that
has not been built. **For measuring, the case must sit rigidly on the structure.** A case that can rock, or a
soft pad under it, adds a resonance of its own to every record. The base is flat underneath for a clamp or
adhesive, and the three ears take M4 screws or ties.

## Printing (suggested, not tried)

| Part | File | Lay it |
| --- | --- | --- |
| Base | `export/print/SHM_Prototype_Enclosure_base.3mf` (or `.stl`) | floor on the bed, as exported |
| Lid | `export/print/SHM_Prototype_Enclosure_lid_top_face_down.3mf` (or `.stl`) | top face on the bed, as exported: the marks, the countersinks and the LED windows print first |

No supports should be needed. 0.2 mm layers, three perimeters; the LED windows are two layers thick. Material:
PETG or ASA, light in colour.

## Putting it together

1. Board into the base, onto the four bosses, parts up, USB-C toward the end without the tail ear.
2. Lid on: it fits over the base's lip one way only.
3. Four M3 x 30 through the lid. Turn each in gently the first time: it cuts its thread in the boss. Snug, not
   tight.
4. For bench work without the lid, four M3 x 8 hold the board on the bosses (a longer screw would reach the
   bottom of the 8.8 mm pilot hole).

## Changing it

Every size is a named value in the spreadsheet `Params` of the FreeCAD file: the board's outline and holes
(`board_w`, `board_h`, `corner_cut`, `tail_w`, `hole_top_x`, ...), the case (`gap`, `wall`, `floor_t`,
`standoff_h`, `headroom`, `lid_t`), the openings (`usb_w`, `usb_h`, `vent_count`, `vent_pitch`, `intake_count`),
the LED windows (`led_skin`, `led_bore_d`) and the marks. Change a value there and recompute; the sketches
follow. The board model in the file is a reference imported from KiCad's STEP export: export it again after a
change to the board.

## Files

| File | What it is |
| --- | --- |
| `SHM_Prototype_Enclosure.FCStd` | The model: `Params`, bodies `Base` and `Lid`, the board as reference |
| `SHM_Prototype_P3_board_assembly.step` | The board with its parts, from `kicad-cli pcb export step`, origin at the board's centre |
| `export/SHM_Prototype_Enclosure_base.step`, `..._lid.step` | The two parts as solids |
| `export/SHM_Prototype_Enclosure_assembly_with_board.step` | Both parts and the board |
| `export/print/` | STL and 3MF of both parts, in printing position |
| `renders/` | Six pictures from FreeCAD |
