---
title: Claude Build Prototype - hand-etched module board
type: folder-readme
project: SHM-Capstone / Claude Build
status: revision P3 routed and checked in KiCad (0 unconnected, 0 rule violations); files for the laser and for toner transfer exported; nothing built
updated: 2026-11-29
tags: [shm-capstone, claude-build, pcb, kicad, prototype, esp32-s3-supermini, gy-61, adxl335, single-layer, hand-etch]
---

# Claude Build Prototype - module board for a hand-etched single layer

> ICM: L3 reference of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: the owner's request of 2026-11-29: route the board he had outlined and placed, keep his arrangement
> (controller at the top, a sensor on each wing, one in the tail), make it symmetric, change pins where the layout
> gains from it, and give it an enclosure and its own configuration.  
> **Output**: schematic and board at revision P3, the prints for etching in `fabrication/`, the enclosure in
> `3D Files/Claude Build/enclosure-prototype/`, the pin configuration and a bring-up sketch in
> `Code Files/Claude Build/firmware/SHM_Claude_Prototype/`.

An ESP32-S3 SuperMini reads three GY-61 (ADXL335) modules on nine of its own analogue inputs. It is a concept
test for the method, not the instrument: the boards meant for fabrication are in `../JLCPCB/` and `../EPDC/`.

**Nothing in this folder has been built or measured.** The checks below are KiCad's rule checks, a comparison of
board and schematic, calculations and pictures.

![The board with its modules, as KiCad draws it](renders/p3_board_top.png)

The picture shows a solder mask and a printed legend because KiCad draws them. The etched board is bare copper
on one side and bare laminate on the other.

![The copper as it will look on the board](renders/p3_copper_as_it_looks_on_the_board.png)

## Status

| Part | State |
| --- | --- |
| Schematic, revision P3 | **Checked.** ERC 0 errors, 0 warnings (KiCad 10.0.6). 16 parts, 21 nets. SHA-256 `3943f097affac23aa76acd0e341263d89242bb105453327c028b4ca9f0a8e1d9` |
| Board, revision P3 | **Routed and checked.** One copper layer (B.Cu), 62 track segments, 433.8 mm of track, a ground pour, no wire bridge. KiCad's design rules check: 0 unconnected, 0 errors, 0 warnings; board against schematic: 0 differences. SHA-256 `9013a405ad2d3f9a0eaa09f86029f9fd412a938afbcd7c030320a3e79c44890e` |
| Pictures for the laser (the owner's method) | In `fabrication/laser/`: negative, flipped, on the laser's 0.05 mm grid. Not burned, not etched |
| Prints for toner transfer | Exported at 1 : 1 in `fabrication/`. Not printed, not etched |
| Enclosure | Modelled and checked for collisions in FreeCAD: `3D Files/Claude Build/enclosure-prototype/`. Not printed |
| Configuration and bring-up sketch | `Code Files/Claude Build/firmware/SHM_Claude_Prototype/`: compiles for the SuperMini. Not run on hardware |
| Measuring firmware for this board | **Not written.** See "Firmware" below |
| The owner's own layout | Kept as he left it in `archive/owner-layout-2026-11-29/` |

## What changed from the owner's sketch, and why

![The owner's outline and placement](renders/owner_layout_before_p3.png)

Kept: the shield shape (wide top, 45 degree shoulders, a tail), the controller at the top centre with its USB-C
port at the top edge, sensor A on the left wing, B on the right wing, C in the tail, a hole in each top corner
and two in the tail. Changed:

| Change | Reason |
| --- | --- |
| Smaller and exactly mirror-symmetric: 72 x 59 mm instead of about 84.5 x 72 mm | Every part sits on a 2.54 mm grid about the centre line. The tracks left no reason for the empty margin |
| The two wing sensors sit lower, beside the last three pins of each row | The analogue inputs that work with Wi-Fi are IO1 to IO10, and IO5-IO7 and IO8-IO10 are the last three pins on each side. Each wing sensor now joins its pins by three straight tracks of 7.6 mm |
| Sensor C is turned round: its header is at the tail end, its body lies toward the controller | Its three signals and its supply come down between the controller's two pin rows in a fixed order (Z, Y, X, supply). Only this way round does the header (GND, Z, Y, X, VCC) meet them in that order. The other way a track must cross: a wire bridge |
| New pin assignment (schematic P3) | So that no track crosses another. See "Pin map" |
| JP1 is three copper pads joined with solder, on the copper side under the controller, not a pin header | The 5 V and 3.3 V pins are both on the controller's right row. A header in between would need its tracks to cross the ground pin's track |
| TP3 (3.3 V test pin) is gone | 3.3 V is shut in between the controller's pin rows: no way out on one layer without a wire bridge. The 3.3 V pad of JP1 is the probe point |
| The LEDs have their legs spread to 5.08 mm | The supply rail to sensor A, and the ground rail to sensor B, pass between the two pads of an LED |

## The board

![Outline and holes, with dimensions](renders/p3_outline_dimensions.png)

| Item | Value |
| --- | --- |
| Outline | 72.0 x 59.0 mm, twelve straight cuts, mirror-symmetric. From the board's centre (KiCad x 91.44, y 115.94): corners at (+-28, +29.5), (+-36, +21.5), (+-36, -2.5), (+-18, -20.5), (+-18, -25.5), (+-14, -29.5) mm, +y toward the USB-C end |
| Mounting holes | Four of 3.2 mm (M3) at (+-30, +22) and (+-12.5, -24) mm from the centre |
| Pad holes | 41 of 1.0 mm |
| Copper | One layer, B.Cu. Tracks 1.2 mm (signals, and ground or supply where two pads leave no more room) and 1.5 mm (supplies). Every bend is 45 degrees |
| Ground | Every ground pad is joined by a track. The pour fills what is left and keeps 0.8 mm from other copper |
| Smallest gaps | 0.70 mm between the three solder-bridge pads (on purpose: solder must cross it); 0.74 mm between neighbouring pads of one header, and between a ground track and a pad at each wing header; 0.8 mm or more elsewhere |
| Copper to the edge | 2.0 mm (the pour) and 2.15 mm (the supply track along the top) |
| Marks in the copper | A, B, C beside the sensors and P3 for the revision, readable from the copper side |
| On the User.Drawings layer | The outline's dimensions, the centre line and the hole centres |

The rules are the project's own, unchanged: tracks 1.0 mm or wider, gaps 0.6 mm or more, copper 2.0 mm from the
edge (Board Setup).

## What is on it

| Ref | Part | Footprint in `Proto_Etch.pretty` | Side |
| --- | --- | --- | --- |
| U1 | ESP32-S3 SuperMini (ESP32-S3FH4R2: 4 MB flash, 2 MB PSRAM), 2 x 9 pins, on two 1x9 socket strips | `ESP32-S3_SuperMini_Socket_Etch` | parts side |
| M1, M2, M3 | GY-61 modules (ADXL335): sensors A (left wing), B (right wing), C (tail), soldered in on their own headers | `GY-61_ADXL335_Soldered_Etch` | parts side |
| JP1 | Solder bridge of three pads: picks the sensor supply VS | `SolderJumper_3_P2.54mm_HandEtch` (new) | copper side |
| C1 | 10 uF 25 V electrolytic, 5 mm can, on VS | `CP_Radial_D5.0mm_P2.54mm_Etch` | parts side, plus toward the right |
| D1, D2 | 3 mm LEDs, STATUS (left) and ACT (right), legs spread to 5.08 mm, cathode outward | `LED_D3.0mm_P5.08mm_Etch` (new) | parts side |
| R1, R2 | 1 k, 0805 | `R_0805_HandEtch` | copper side |
| TP1, TP2 | One header pin each: VS (left) and GND (right) | `TestPin_1x01_D2.8mm_Etch` | parts side |
| H1 to H4 | M3 mounting holes | KiCad `MountingHole_3.2mm_M3` | - |

Pads carry the labels printed on the modules: a pad named `8` on U1 is GPIO8, and the pads of a GY-61 are
`VCC`, `X`, `Y`, `Z`, `GND`.

## Pin map (revision P3)

Seen from the parts side with the USB-C port at the top.

| U1 left column, top to bottom | Net | U1 right column, top to bottom | Net |
| --- | --- | --- | --- |
| TX (GPIO43) | free | 5V | +5V, to pad 3 of JP1 |
| RX (GPIO44) | free | GND | GND |
| 1 | CX: sensor C, X | 3V3 | +3V3, to pad 1 of JP1 |
| 2 | CY | 13 | free |
| 3 | LED_STATUS, through R1 to D1 | 12 | LED_ACT, through R2 to D2 |
| 4 | CZ | 11 | free |
| 5 | AX: sensor A, X | 10 | BZ |
| 6 | AY | 9 | BY |
| 7 | AZ | 8 | BX: sensor B, X |

All nine sensor nets are on ADC1 (GPIO1 to GPIO10), which keeps working while Wi-Fi runs. GPIO3 is a strapping
pin (JTAG source): the chip reads it only when the eFuse STRAP_JTAG_SEL has been burned, which is not the
default. That is how a web search reported Espressif's datasheet on 2026-11-29; the datasheet itself was not
opened. An LED and 1 k to ground there do not change how the chip starts.

The same table as code: `Code Files/Claude Build/firmware/SHM_Claude_Prototype/board_prototype.h`.

## The sensor supply: solder bridge JP1

Three pads in a column on the copper side, under the controller: 5 V at the top (toward the USB end), VS in the
middle, 3.3 V at the bottom.

| Bridge | VS | When |
| --- | --- | --- |
| middle to bottom (pads 2-1) | 3.3 V from the SuperMini | Safe for any GY-61. Start here |
| middle to top (pads 2-3) | 5 V from USB | Only if every module carries its own 3.3 V regulator (a three-legged part marked 662K). The ADXL335 itself must never see more than 3.6 V |

**Bridge one side only.** All three pads joined would tie 5 V to the 3.3 V rail and can destroy the SuperMini.
The gap is 0.7 mm: a blob of solder crosses it, a cut-off resistor leg makes it certain. To change over, remove
the first bridge before making the second.

Why both exist: the ADXL335's output follows its supply, so noise on the supply is noise on the signal. From
5 V the module's regulator stands between the sensor and the SuperMini's supply, which dips each time the radio
transmits. From 3.3 V nothing stands between them. Trying both is one of the things this board is for.

## Making it

Two ways. The owner's is the first. The first version of this section (2026-11-29) described only the toner
print and said "not mirrored". That holds for toner transfer. **For the laser the picture is a negative and is
flipped**, as below.

### With black paint and the DAJA DJ6 laser (the owner's method)

The laser burns the paint away where the copper has to go; the paint that stays protects the copper in the ferric
chloride. So the picture is a negative (black = burned = no copper), and because the copper is on the underside it
is flipped left to right. Both are already done in the files.

| File in `fabrication/laser/` | Use |
| --- | --- |
| `Prototype_P3_laser_burn_copper_side_72.0x59.0mm_508dpi.png` | **The picture to burn.** 1,440 x 1,180 points, one for each 0.05 mm step of the laser. Black is burned. Already flipped: on the screen, and afterwards on the copper, the letters A, B, C and P3 read normally |
| `Prototype_P3_laser_burn_copper_side_72.0x59.0mm_300dpi.png` | The same at 300 DPI, the resolution of the owner's earlier files |
| `Prototype_P3_laser_burn_preview.png` | The same enlarged, for looking at |
| `Laser_test_coupon_40.0x24.0mm_508dpi.png` | A test piece to burn and etch before the board: gaps of 0.2 to 1.0 mm, copper lines of 0.3 to 1.5 mm, three pads, and crosses 30.00 mm apart across and 15.00 mm apart down for checking the scale |
| `Laser_vector_test_30.0x15.0mm.dxf` | A test piece for the laser program's path mode (see below) |
| `source-plots/` | KiCad's plots the pictures were made from, and the legend as seen from the parts side (`F_SilkS_top_view.svg`, not flipped) |
| `daja-dj6-study/` | What was found out about the laser: its working area, its step, its language, its maker's program |

In the laser's program: load the picture, **do not flip it and do not invert it**, choose Black and white, and set
the size to exactly 72 x 59 mm (the coupon: 40 x 24 mm). At that size one point of the picture is one step of the
laser. The picture comes straight from the saved board, to scale: it does not pass through FlatCAM or Inkscape.

What the picture holds: inside the outline, everything that is not copper is black. Outside the outline it is
white, so **the outer edge of the burned 2 mm band is the cut line**. Every pad has a 0.35 mm dot burned out of
its middle and every mounting hole a copper dot in its middle: they centre the drill. The burned area is about
1,130 mm2, a third of the board.

The laser reports a working area of 80 x 75 mm. Lay the board with its 72 mm along the 80 mm.

1. Burn the coupon on a painted offcut, clean it, etch it. Note the narrowest gap that etched open and the
   narrowest line that survived, and measure the crosses. The board needs gaps of 0.7 mm and lines of 1.2 mm.
   If the burned lines come out wider or narrower than drawn, say by how much: the picture can be made again
   with that allowance.
2. Burn the board.
3. Clean off the soot. Wipe, do not soak: alcohol softens some spray paints.
4. Cut and grind to the outer edge of the burned band. The two inside corners where the shoulders meet the tail
   are 135 degrees.
5. Etch, then take the paint off.
6. Drill 41 holes of 1.0 mm and four of 3.2 mm.

**A faster way, to be tried.** The laser's Windows program (v2.2.0) also opens DXF files and follows them as
paths ("Outline") instead of burning line by line. `Laser_vector_test_30.0x15.0mm.dxf` is a test for that, in
millimetres: a rectangle of 30.00 x 15.00 mm, a letter F (it shows a flip), pairs of lines 0.10 to 0.50 mm apart,
and four small blocks of lines at 0.10, 0.15, 0.20 and 0.30 mm pitch (they show which pitch clears the paint).
The file was read with the program's own DXF library. The program itself was not run and nothing was burned. If
paths burn cleanly, the isolation paths of this board can be made as a DXF; FlatCAM can also save its isolation
geometry as DXF (File, Export, Export DXF).

### With toner transfer or a film

Files in `fabrication/`, all at 1 : 1 on A4. Print at 100 % ("actual size"), then measure the outline on the
paper: 72.0 mm wide, 59.0 mm tall.

| File | Use |
| --- | --- |
| `Prototype_P3_copper_toner_transfer_1to1.pdf` | The copper for toner transfer, or for a film laid print side down. **Not mirrored: the transfer mirrors it.** On the paper the letters A, B, C, P3 must look mirrored; on the copper they read normally |
| `Prototype_P3_copper_as_seen_on_the_board_1to1.pdf` | The same copper as it looks on the finished board, for comparing |
| `Prototype_P3_outline_and_drill_drawing_1to1.pdf` | Outline with dimensions, centre line and hole centres |
| `Prototype_P3_assembly_drawing_1to1.pdf` | Where each part goes, parts side |
| `Prototype_P3_parts_side_legend_1to1.pdf` | The legend alone, should you want to transfer it onto the parts side (mirror it yourself for that) |

Etch, drill and cut as above. The copper ends 2 mm inside the outline all the way round: grind until 2 mm of bare
board is left beside the copper.

### Assembly, either way

1. Solder the copper side first: R1, R2, then the one solder bridge of JP1.
2. Then the parts side, low parts first: TP1, TP2, the two socket strips (plug the SuperMini in while soldering,
   to hold them square), C1 (plus toward the right, the square pad), D1 and D2 (cathode, the flat side, outward
   on the square pad; tip about 10 mm above the board, for the enclosure's windows), then the three GY-61.
3. First power-up: plug the SuperMini in and connect USB. Measure against TP2 (GND): 5 V on the top pad of
   JP1, 3.3 V on its bottom pad, and at TP1 (VS) the voltage of the side you bridged.

## What was checked, and what was not

| Check | Result |
| --- | --- |
| KiCad electrical rules check, schematic P3 | 0 errors, 0 warnings |
| KiCad design rules check with all zones filled | 0 unconnected, 0 errors, 0 warnings (`Claude Build Prototype-drc.json`) |
| Board against schematic | 0 differences (nets, footprints, fields) |
| Every connection made by a track, not by the pour | Yes: 0 open with the pour ignored |
| Bends | 45 degrees everywhere (each track's bends were listed when it was laid) |
| Polarity as placed | D1, D2: pad 1 (square) is the cathode and is on GND. C1: pad 1 (square) is plus and is on VS. Compared with the footprints, which were drawn here |
| Supply tracks (estimate) | From JP1 to the farthest pad of VS: 16.9 milliohm. Ground by tracks alone, controller to sensor A: 39.7 milliohm; the pour lowers it. Assumed current 20 mA at most: under 1 mV. A 1.2 mm track of 35 um copper carries about 2.7 A for a 10 K rise by the IPC-2221 chart formula |
| One LED switching (estimate) | 1.3 mA through at most 46 milliohm of shared ground: about 60 uV, or 0.2 mg at 330 mV/g. Below one converter step (2.3 mg) |

Not checked, and to be checked on the real parts:

- **The footprints against real modules.** Pin order and row spacing come from drawings and other people's
  footprints, not from a module measured here. See the next section.
- **The direction of each sensor's axes.** The configuration assumes the GY-61's +Y points to its header and its
  +X to its GND pin. The bring-up sketch shows in a minute whether that is so.
- **Radio range.** The SuperMini's antenna end is 2.4 mm (seen from above) from sensor C's module and stands
  11 mm above four tracks. The pour is kept out from under it. Expect less range than a bare module; not measured.
- **Radio pickup on the analogue tracks.** Sensor C's three tracks run 40 mm under the controller. Compare the
  noise with Wi-Fi on and off.
- Whether paint, laser and etching hold 0.7 mm gaps over the whole board. Burn and etch the test coupon first.

## Check on the real parts before etching

1. **The SuperMini has 2 x 9 pins and "ESP32-S3" on the chip.** The ESP32-C3 SuperMini looks alike, has 2 x 8
   pins and only five analogue inputs that work with Wi-Fi: it cannot read nine axes.
2. Row spacing 15.24 mm, pin pitch 2.54 mm, and the labels in the order of the table above.
3. Board length: 23.5 mm by LCSC's EasyEDA footprint, the downloaded model, espboards.dev and the two
   footprints; 22.5 mm in sellers' listings. The footprint is drawn at 23.5 x 18 mm with the USB-C shell 1.6 mm
   past the edge. Only the drawn outline, the courtyard and the 3D model depend on it, not the pads.
4. Each GY-61: the header reads VCC, X-OUT, Y-OUT, Z-OUT, GND; seen from the component side with the header on
   the right, VCC is at the top; the board is about 20.3 x 15.7 mm; is there a part marked 662K?
5. The axis arrows printed on the module. The footprint draws the usual ones on the F.Fab layer: +Y toward the
   header, +X toward the GND pin, +Z up.
6. Lay the three GY-61 and the SuperMini on the 1 : 1 assembly drawing: sensor C's body ends 2.4 mm from the
   SuperMini and 1.2 mm from C1's can.

## Firmware

`Code Files/Claude Build/firmware/SHM_Claude_Prototype/` holds this board's configuration
(`board_prototype.h`: pins, ADC channels, where each sensor points, nominal scale) and a bring-up sketch that
blinks the LEDs, prints the nine readings and says which way is up for each sensor. It compiles (326,247 bytes,
ESP32 core 3.3.5, 4 MB flash setting). It has not run on a board.

The measuring firmware in `Code Files/Claude Build/firmware/SHM_Claude/` is for the fabricated boards and does
not run on a SuperMini as it is written:

| | Needs (read in the source) | SuperMini has |
| --- | --- | --- |
| PSRAM | 200,000 records x 32 bytes = 6.4 MB for the raw buffer, plus the working arrays (`session.cpp` line 425, `config.h` line 20) | 2 MB |
| Flash | a 16 MB layout: 3 MB program, 12.9 MiB file system (`partitions.csv`); a session's raw file is about 5.8 MB | 4 MB |

The program itself is about 1.1 MB and would fit. What does not fit is keeping ten minutes of raw samples. A
prototype build that analyses one 60 s window at a time (about 216 kB for nine axes) and keeps results instead
of raw data fits with room to spare. It also needs a new front end, because this board has no ADS131M04: the
nine axes come from the ESP32-S3's own 12-bit converter. **That build is not written.**

## What the prototype can and cannot show

Estimates, with their assumptions. To be measured on the bench.

- Resolution: 12 bits over about 3.1 V is 0.757 mV per step; at 330 mV per g (the ADXL335 at 3.3 V) one step is
  2.3 mg.
- Sensor noise in the 50 Hz band the module's 0.1 uF capacitors set: 1.3 mg rms on X and Y, 2.7 mg rms on Z,
  from the data sheet's typical densities (150 and 300 ug per root Hz).
- Converter noise: assumed 3 mV rms per reading. Read 7,812 times a second per axis and filtered to 48 Hz by the
  firmware's existing decimator, that is about 1 mg rms. The 3 mV is an assumption, not a figure from Espressif.
- Together about 1.7 mg rms (X, Y) and 2.9 mg rms (Z). A steady tone of about 0.2 mg would stand seven times
  above that floor in one 60 s window.
- So: enough to see whether the method finds a frequency on a shaken beam or on a bridge under traffic. Not
  enough for a quiet bridge, and not a substitute for the 24-bit converters of the fabricated board.
- LEDs: (3.3 V - 2.0 V) / 1 k = 1.3 mA for a red one, visible indoors. Green or blue (about 3.0 V) get 0.3 mA.
  For daylight use 330 ohm: about 3.9 mA with a red LED.
- C1 is 10 uF, not more, because a USB device may present no more than 10 uF to the port at plug-in (USB 2.0,
  as I remember section 7.2.4.1; not opened again for this document). The SuperMini's own capacitors add to it.
- A GY-61 held only by its header is a small cantilever. With an ideal clamp its first bending frequency is
  about 2.4 kHz (FR-4, 1.6 mm, 18.9 mm long), far above the 50 Hz band. A drop of glue or a spacer under the
  free end costs nothing.

## 3D models

| Part | What KiCad shows | Where it came from |
| --- | --- | --- |
| ESP32-S3 SuperMini | `Proto_Etch.3dshapes/ESP32-S3_SuperMini.wrl`: a detailed model, with the pin labels printed on it | **Downloaded** on 2026-11-28 from EasyEDA's public library: the model "SuperMini ESP32-S3_TrueSize" of the user shadowtechdefender. **No licence is stated there**: credit the author where a picture of it is printed. The file as downloaded and the note on it: `3D Files/Claude Build/prototype-modules/downloaded/` |
| The same, when the board is exported as STEP | `Proto_Etch.3dshapes/ESP32-S3_SuperMini.step`: a plain solid of the same size | Drawn in FreeCAD (`3D Files/Claude Build/prototype-modules/ESP32-S3_SuperMini.FCStd`). A mesh cannot go into a STEP file; with "Substitute similarly named models" ticked in File, Export, STEP, KiCad takes this file instead. Tried with `kicad-cli pcb export step --subst-models`: the module's nine solids are in the result |
| GY-61 | `Proto_Etch.3dshapes/GY-61_ADXL335.step`: a stand-in, right in size, plain in detail | Drawn in FreeCAD (`GY-61_ADXL335.FCStd` in the same folder). No GY-61 model could be downloaded without an account |
| Everything else | KiCad's own library models | `${KICAD10_3DMODEL_DIR}` |

![The downloaded SuperMini model on its sockets](renders/supermini_downloaded_model_closeup.png)

How the downloaded model was fitted: `../tools/prototype_supermini_model.py` turns and moves the mesh into the
footprint's frame (origin at pad `TX`, on the underside of the module's board) and writes the two SuperMini
footprints. In KiCad's 3D view the header pins come up through the model's holes and each printed label stands
at the pad of that name. The model's two rows are 15.46 mm apart where every footprint source says 15.24 mm, so
it sits centred, each row 0.11 mm outside its pads. Neither the model nor the footprint has been compared with
a real module.

The owner thought an S3 SuperMini model was already on the PC. Both drives were searched by file name, by the
header of every STEP file and by the contents of every zip archive (`work/model-search/SEARCH_RESULT.md` at the
repository root):

- The SuperMini models on the PC are of the ESP32-**C3** SuperMini (2 x 8 pins), GrabCAD downloads in
  `D:\KiCad things\3D Models\`. There is no ESP32-S3 SuperMini model and no GY-61 model.
- Two older boards (`D:\KiCad things\FCS\DMS - PCB\`) name
  `D:/JCTalosig/KiCAD/3D Models/ESP32/ESP32 S3 Supermini/ESP32S3 Super Mini.step`. That folder is gone, and no
  file of that name is on either drive.

To use another model, for the GY-61 above all: download it (GrabCAD has several, with a sign-in), save it into
`Proto_Etch.3dshapes/`, and say so. A downloaded model has its own origin, so it sits off the pads until its
offset and rotation are set in the footprint; I set them. The stand-ins have their origin at pad `TX`
(SuperMini) and pad `VCC` (GY-61), on the underside of the module's board.

Added for P3: `LED_D3.0mm_P5.08mm_Etch` shows KiCad's 3 mm LED standing 2 mm off the board between its two pads
(the model's legs are not bent out, the real ones are). `SolderJumper_3_P2.54mm_HandEtch` has no model: it is
bare copper.

## Files

| File | What it is |
| --- | --- |
| `Claude Build Prototype.kicad_pro` | The project, with the hand-etch rules (not changed for P3) |
| `Claude Build Prototype.kicad_sch` | Schematic, revision P3 |
| `Claude Build Prototype.kicad_pcb` | The board, revision P3: routed, pour filled |
| `Claude Build Prototype.net` | Netlist exported from the schematic |
| `Claude Build Prototype-erc.json`, `Claude Build Prototype-drc.json` | KiCad's checks of schematic and board as delivered |
| `fabrication/` | The five prints at 1 : 1 for toner transfer |
| `fabrication/laser/` | The pictures for the owner's paint-and-laser method, two test pieces, and the study of the DAJA DJ6 |
| `gerbers/` | Gerber and drill files the owner plotted himself on 2026-11-29. Their copper and outline are the same as a fresh plot of the saved board, line for line except the date |
| `Proto_Modules.kicad_sym`, `sym-lib-table` | Symbols of the SuperMini and the GY-61 |
| `Proto_Etch.pretty/`, `fp-lib-table` | The ten hand-etch footprints (two new for P3; the 2.54 mm LED and the 1x3 header are no longer on the board) |
| `Proto_Etch.3dshapes/` | The module models |
| `renders/` | `p3_*.png`: the board at P3; `owner_layout_before_p3.png`: the owner's layout; `prototype_parts_*.png`: the board at P2 |
| `vector-drafts/` | Every draft of schematic and board with its check |
| `archive/owner-layout-2026-11-29/` | Board, schematic, project and footprints as they were before P3 |
| `archive/devkitc-routed-draft/` | The retired DevKitC-1 version |

## History

| Revision | Date | What |
| --- | --- | --- |
| P1, P2 | 2026-11-28 | Schematic and footprints; parts placed for the owner to lay out. P2 moved the controller from a DevKitC-1 to the SuperMini |
| owner's layout | 2026-11-28/29 | Outline and placement by the owner, no tracks |
| P3 | 2026-11-29 | Pins reassigned to follow the board, JP1 as a solder bridge, TP3 removed, LEDs on 5.08 mm; symmetric outline, placement on a grid, routed on one layer with a ground pour; prints, enclosure and configuration |
| P3, files for the laser | 2026-11-29 | The board itself unchanged. Pictures for the owner's paint-and-laser method, two test pieces, the DAJA DJ6 studied without sending it anything |
