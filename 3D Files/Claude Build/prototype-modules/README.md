---
title: Prototype modules - 3D models of the ESP32-S3 SuperMini and the GY-61
type: folder-readme
project: SHM-Capstone / Claude Build
status: one model downloaded, two plain solids drawn; none compared with a real module
updated: 2026-11-28
tags: [shm-capstone, claude-build, 3d, freecad, prototype, esp32-s3-supermini, gy-61]
---

# Prototype modules

> ICM: L3 reference of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: published sizes of the two modules, one downloaded mesh.  
> **Output**: the models that `PCB Files/Claude Build/Prototype/Proto_Etch.3dshapes/` holds for KiCad.

The hand-etched prototype uses two bought modules. KiCad's library has a 3D model for neither, so their models
live here.

| Module | File here | What it is | Goes to KiCad as |
| --- | --- | --- | --- |
| ESP32-S3 SuperMini | `downloaded/SuperMini_ESP32-S3_TrueSize__easyeda_d18bb1e3ec4a460fa4f37a2388df7c78.obj` | **Downloaded** mesh, detailed, pin labels printed on it. From EasyEDA's public library, user shadowtechdefender, no licence stated: `downloaded/SOURCE.md` | `ESP32-S3_SuperMini.wrl`, the model KiCad shows |
| ESP32-S3 SuperMini | `ESP32-S3_SuperMini.FCStd` | Plain solid drawn in FreeCAD 1.1.4, nine bodies, every size in the sheet `Params` | `ESP32-S3_SuperMini.step`, used when a board is exported as STEP |
| GY-61 (ADXL335) | `GY-61_ADXL335.FCStd` | Plain solid drawn in FreeCAD, six bodies, sizes in `Params` | `GY-61_ADXL335.step`, shown and exported |

**None of the three has been compared with a real module.** They are for seeing which way a module goes and
how much room it takes.

## Why two files for the SuperMini

KiCad's viewer shows a mesh (VRML) with all its detail but cannot write a mesh into a STEP file. Its STEP export
has the option "Substitute similarly named models": for `name.wrl` it takes `name.step` from the same folder.
So the downloaded mesh is what you see, and the plain solid is what an exported board carries into FreeCAD,
for a case for example. Both are in the same frame, so one offset in the footprint serves both.

## The frame

Origin at the centre of pad `TX` (SuperMini) or pad `VCC` (GY-61), on the underside of the module's board.
X toward the other pin row (SuperMini) or along the header (GY-61), Z up. The footprint lifts the model by the
height of what the module stands on: 11.04 mm on socket strips, 2.54 mm on its own header.

## Sizes, and where each came from

ESP32-S3 SuperMini, changed on 2026-11-28 from the first stand-in (22.52 mm long, as sellers print it):

| Size | Value | Source |
| --- | --- | --- |
| Board | 23.5 x 18.0 mm | LCSC's EasyEDA footprint `COMM-SMD_ESP32-S3-SUPERMINI` (body 18.00 x 23.50), the downloaded mesh, espboards.dev. Sellers' listings say 22.52 mm |
| Board thickness | 1.25 mm | The downloaded mesh only |
| Pins | 2 x 9, pitch 2.54 mm, rows 15.24 mm apart, first pin 1.59 mm from the end | LCSC's `COMM-TH_ESP32S3-SUPERMINI`, the owner's footprint, `9veedz/esp32s3supermini`. The mesh draws the rows 15.46 mm apart |
| USB-C shell | 8.92 wide, 8.03 deep, 3.25 high, 1.59 past the board's edge | The downloaded mesh |
| Chip, buttons, LED, antenna, regulator: places and outlines | see `Params` | The downloaded mesh; their heights are typical values, not measured |

GY-61: board 20.3 x 15.7 x 1.6 mm, a 5-pin header at 2.54 mm, two 3 mm holes. From sellers' drawings and one
product photograph. Of the user footprints for this module in EasyEDA's library, the board is drawn between
20.3 and 21.3 mm long and 15.2 and 16.0 mm wide, and always with five pins at 2.54 mm: measure yours.

## Changing a size

Open the `.FCStd` file, change the cell in the sheet `Params` (for example `board_l`), recompute. Every feature
takes its size from that sheet. Then export again: select the bodies, File, Export, STEP, and save over the
file of the same name in `PCB Files/Claude Build/Prototype/Proto_Etch.3dshapes/`. In the PCB editor the 3D
viewer picks it up after a reload of the board.

Tried on 2026-11-28 with the change that mattered: 21 cells of the SuperMini's sheet were changed to the sizes in
the table above, the nine bodies rebuilt without an error and each stayed one valid solid, the extent read back
as 18.0 x 25.09 x 4.50 mm (board plus the connector's overhang), and the STEP file was exported again. The
first stand-in was tested the same way before, with `board_l` changed and put back.

## Making the VRML again

`python "PCB Files/Claude Build/tools/prototype_supermini_model.py"` reads the mesh in `downloaded/`, writes
`ESP32-S3_SuperMini.wrl` and both SuperMini footprints. It needs nothing but Python 3.

## Not done

- A real SuperMini and a real GY-61 laid against a 1 : 1 print.
- A downloaded model of the GY-61 (GrabCAD has some; it wants a sign-in).
- The licence of the downloaded mesh: none is stated at the source.
