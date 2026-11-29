# 10 - EPDC variant (two layers): status, findings and what is left

> **Superseded on 2026-11-28 (afternoon).** This is the morning's version, kept as a record: the board was
> finished later the same day (`../10_EPDC_VARIANT_STATUS.md`). Its pictures are now
> `../figures/archive/epdc_work_in_progress_front.png` and `epdc_work_in_progress_back.png`, its drawings
> `EPDC/previews/earlier/work-in-progress-front.svg` and `-back.svg`, its state file
> `EPDC/reports/status-work-in-progress.json`. The text below is unchanged.

Written 2026-11-28. Board: `EPDC/Claude Build EPDC.kicad_pcb` (SHA-256
`2aafd0776387fe7e2fc35fe41d5d9c4e4190599ea52869a12402e33b9875122f`). Schematic: `EPDC/Claude Build EPDC.kicad_sch`,
revision D.

## 1. In short

- **The EPDC board is not finished and must not be sent for fabrication.** Its title block and a text on the board
  say so. There are no Gerber files for it.
- The schematic for it is finished (ERC: 0 errors, 0 warnings).
- On the board every net except ground is routed inside EPDC's limits, with one exception that the USB-C receptacle
  forces (section 5). **Ten ground pads are still joined to nothing.** For nine of them a fix is worked out below;
  for one, the analog ground pin of converter B, none was found without moving parts.
- My recommendation: **build the first hardware on the four-layer JLCPCB board**, which is finished
  (`09_PCB_LAYOUT_JLCPCB.md`). An EPDC board of this circuit is possible, but it needs a placement made for two
  layers from the start, and four answers from EPDC (section 7).

![EPDC board, front copper, work in progress](figures/epdc_work_in_progress.png)

Front copper as it stands. The back is in `figures/epdc_work_in_progress_back.png`.

## 2. EPDC's limits and the rules of this board

From Annex A of EPDC-MAN-PM-001 rev 02 (28 September 2026), read first-hand (`03_RESEARCH_LEDGER.md`).

| Annex A item | Limit | This board |
| --- | --- | --- |
| Layers, material, thickness, copper | 1 or 2, FR4, 1.6 mm, 35 µm | 2 layers |
| Pattern width | 0.3 mm minimum | 0.30 mm everywhere except the USB data and CC tracks beside the receptacle's pads: 0.26 mm |
| Pattern space | 0.254 mm minimum | 0.254 mm rule; 0.24 mm between the receptacle's own pads; one spot of 0.23 mm (section 5) |
| Hole diameter | 0.4 mm minimum | every via 0.4 mm; receptacle's two locating holes 0.65 mm |
| Drill sizes | 0.4 to 2.0 mm in the listed steps | **three 3.2 mm mounting holes are not in the list** |
| Slotted hole | 1 mm minimum | receptacle shell slots 1.0 mm wide (project footprint) |
| Annular ring | 0.254 mm minimum | vias 1.0 mm on a 0.4 mm hole: 0.30 mm |
| Outline to copper | 0.3 mm | 0.5 mm |
| Through-hole plating | conductive polymer paste, "not recommended for high current application" | 159 vias; **two of them carry the whole board's supply** (section 6) |
| Silkscreen line | 0.15 mm minimum | not finished |
| Assembly | 0201 minimum, everything except grid arrays | all parts qualify; smallest is 0402; three LFCSP-16 sensors have pads under the body |

## 3. What exists

| Item | Value |
| --- | --- |
| Schematic revision D | 91 parts. One SPI port, clock line and SYNC/RESET line per converter (pins in `04_PINMAP_AND_BOM.md`); R44, R45, R48, R49, R50, R52, R53 left out |
| Footprints placed | 91, all on the front |
| Tracks | 1042 segments: 855.4 mm on the front, 318.2 mm on the back |
| Vias | 159: 96 from routing, 3 in the USB-C corner, 60 ground stitching |
| Ground | a pour on each side (front with thermal reliefs, back solid) |
| Nets complete | 64 of 65 (all but GND) |
| KiCad 10.0.6 design rules check | 0 clearance or width errors; 9 missing connections, all in GND; 10 "thermal relief incomplete" errors; silkscreen warnings (silkscreen is not done) |

Reports: `EPDC/reports/status.json`, `EPDC/reports/drc-after-stitch.json`.

## 4. The USB-C corner (finished by hand on 2026-11-28)

The router stopped at /VBUS. The reason is geometric. An EPDC via is 1.0 mm across and needs 0.254 mm around it:
a free circle of 1.51 mm on both sides of the board. Between the receptacle's pad row, the two CC resistors and the
ESD array U10 there was no such circle. And U10 (USBLC6-2SC6) has its ground pin between its two connector-side data
pins and its VBUS pin between its two system-side data pins: each is shut in by the data tracks and can only be
reached from the middle of the chip, by one track, or from the other side of the board.

What was done (`stage_usb_corner()` in `tools/layout_epdc_vector.py` holds every coordinate):

1. **R1 and R2** (the 5.1 kΩ CC pull-downs) moved out of the corner to the open board above the receptacle, at
   (126.96, 75.3) and (125.19, 74.1). CC1 and CC2 reach them **under the receptacle's body**, between its front and
   rear shell legs. The D- loop that joins the two D- pads already ran there. The resistors' ground pads go
   straight to the shell legs.
2. **/VBUS, upper pad pair:** to a via at (131.0, 79.275), then between U10's two pad rows into U10 pin 5.
3. **/VBUS, lower pad pair:** straight into the fuse F1.
4. **The two pad pairs joined on the back** between that via and a second one at the fuse (132.2, 85.9). A plug joins
   the two pairs itself, so this path is a second one in parallel: the supply does not depend on these two holes.
5. **D+** re-laid 1 mm lower, which leaves room under U10 for a **ground via for U10 pin 2** at (133.3, 82.0).
6. Data and CC tracks are 0.26 mm wide only beside the receptacle's pads and 0.30 mm from there on.

A VBUS track under the receptacle was looked at and rejected: it does not fit between the CC2 pad and the
receptacle's locating hole inside the rules, and a supply track under a grounded metal shell is a poor idea anyway.

Open points of this corner:
- Three signal tracks (D-, CC1, CC2) lie under the receptacle's metal shell, insulated only by solder mask. Order
  the board **with solder mask**; a strip of polyimide tape under the receptacle costs nothing.
- Clearances here are between 0.26 and 0.30 mm in many places: inside the limit, with little to spare.

## 5. Below EPDC's limits: must be accepted by EPDC or changed

| Where | Board | Limit | Why |
| --- | --- | --- | --- |
| The receptacle's 12 signal and supply pads | 0.26 mm wide, 0.24 mm apart | 0.30 mm, 0.254 mm | The contacts are on a 0.50 mm pitch: every 16-pin USB-C receptacle is. No footprint can meet both numbers |
| D+, D-, CC1, CC2 beside those pads | 0.26 mm wide for 1 to 1.6 mm | 0.30 mm | They leave pads 0.5 mm apart |
| One USB data track and pad R4.2 | 0.23 mm apart | 0.254 mm | Left by the router under the relaxed rule for USB nets; can be moved 0.03 mm |
| Mounting holes | 3.2 mm | largest listed drill 2.0 mm | For M3 screws. EPDC may mill them with the outline tool; otherwise they are drilled out by hand |

## 6. The supply path and the paste-plated holes

+5V leaves the fuse on the front, goes through a via at (132.6, 84.175) to the back, runs to a via at
(126.425, 61.1) and comes up at regulator U8. Everything the board draws, up to about 0.36 A in a Wi-Fi transmit
burst, passes through those two holes in series. Annex A says the plating paste is "not recommended for high current
application" and gives no figure. If this board is ever built at EPDC: **solder a strand of wire through those two
vias**, or have the +5V track re-laid on the front first. The third +5V via (149.175, 81.575) feeds only the analog
regulator, about 18 mA.

## 7. Ground: the ten pads that are joined to nothing

How this list was made: the filled copper was read out of KiCad (`export_geometry()` in
`tools/vector_board_helpers.py`), and pads, vias, tracks and pour pieces were grouped by what touches what.
One large group holds 80 ground pads and 104 vias. Nine small groups hold the rest. KiCad's own check counts the
same nine.

Why it happens: a ground pad on this board is surrounded by the tracks of its neighbours, the front pour cannot
get to it, and a via beside it does not fit. On the four-layer board a 0.6 mm via reaches the ground plane right at
each pad. Coordinates are board millimetres.

| Pad | Shut in by | Fix worked out, **not applied** |
| --- | --- | --- |
| C38.2 (decoupling of U7 pin 20) | +3.3VA track above and left, C38.1 right, a clock track on the back underneath | Front track 0.3 mm to U7 pin 19, a ground pin 1.3 mm away: (122.92, 62.0), (122.55, 62.29), (122.12, 63.06), (121.7, 63.05). Passes U7 pad 20 and C39.1 at 0.27 mm |
| C2.2 and U8.2 (output capacitor and ground pin of the 3.3 V regulator) | +3.3V above, +5V below | Front track 0.4 mm from U8.2 up between U8's pads 4 and 5 and across to C5.2: (125.3, 59.34), (125.3, 58.25), (126.75, 58.25), (127.4, 57.6), (127.62, 57.6) |
| C1.2 (input capacitor of that regulator) | +5V on the front above (y = 58.825), +5V on the back below (y = 60.775) | Move the front +5V track 0.27 mm up, to y = 58.55; then a via at about (123.2, 59.66). The window is 0.2 mm tall |
| C3.2 (47 µF) | board edge above, +3.3V around | Via at about (123.2, 54.7), left of the pad |
| C34.2 (filter capacitor of ACC_C_Y) | analog tracks on all sides | Via beside the pad in its own patch of pour, at about (110.2, 67.55); 2.6 mm² of room |
| R41.2 (SYNC_A pull-down) | DRDY and SYNC tracks; two tracks on the back underneath | Move R41 to (144.635, 77.55), turned 0°, against the SYNC_A track where the pour is whole |
| R42.2 (SYNC_B pull-down) | a via left, a via above, a track on the back underneath | No place on the front. On the **back**, beside the SYNC_B via, centred (155.17, 59.45) |
| R43.2 (SYNC_C pull-down) | tracks above and below, a via right, a track on the back underneath | No place on the front in any size up to 1206. On the **back**, beside the SYNC_C via, centred (128.375, 67.69) |
| **U6.2 (analog ground of converter B)** | the ACC_B_X track passes its inner end; the +3.3VA via and its track to C27 stand 1.2 mm from its outer end | **None found.** C27, that via and the ACC_B_X escape have to be placed again around converter B |

Why none of it was applied: with U6.2 open the board stays unfinished whatever else is done, two of the fixes put a
part on the back of a board that is otherwise assembled from one side, and that is a decision for the owner.

Also open: ten pads reach the front pour through one thermal spoke where the rules ask for two (C1.2, C2.2, C27.2,
R13.2, R33.2, TP4, U6.2, U8.2 and the receptacle's two upper ground pads). Setting those pads to a solid connection
ends it.

## 8. What finishing it takes

1. **Ask EPDC** (one message, with this file):
   a. Do you accept a USB-C receptacle with 0.26 mm pads and 0.24 mm gaps?
   b. Can you make 3.2 mm holes?
   c. What current may one plated hole carry, and what is its resistance?
   d. Are vias covered by the solder mask?
2. If the answers allow it, either
   - **repair this layout:** apply the nine fixes above, re-place C27 and the supply via at converter B, set the
     ten pads to solid, run the silkscreen stage, check, export; about a day of work with the tools here; or
   - **lay it out again for two layers** (the better board): leave a 1.5 mm lane beside every converter for ground
     vias, put the three SYNC pull-downs and the CC resistors where pour is, bring +5V to U8 on the front. The
     outline may have to grow, or small passives go to the back.
3. Either way: design rules check with the board-against-schematic check, then Gerber RS-274X and drill files.

## 9. Continuing with the tools

In Vector's KiCad tool, file mode, with `PROJECT_DIR` set to this project:

```
exec(vector_board_helpers.py); exec(vector_router.py); exec(layout_epdc_vector.py)
stage_drc("drc-next")            # KiCad's check into EPDC/reports/
export_geometry(P["board"], P["drafts"] / "copper-geometry.json")   # filled copper, pads, courtyards, edge
```

`stage_usb_corner()` lays the corner of section 4 again from its table. `stage_stitch()`, `stage_zones()` and
`stage_silk()` exist and work as on the JLCPCB board. A copy of the board from before the hand work is
`EPDC/vector-drafts/before-usb-corner.kicad_pcb`.

## 10. Files

| File | What it is |
| --- | --- |
| `EPDC/Claude Build EPDC.kicad_sch`, `.net` | schematic revision D and its netlist |
| `EPDC/Claude Build EPDC.kicad_pcb` | the unfinished board |
| `EPDC/Claude Build EPDC.kicad_pro`, `.kicad_dru` | EPDC's limits as design rules |
| `EPDC/reports/status.json`, `drc-after-stitch.json`, `erc.json` | state, checks |
| `EPDC/previews/work-in-progress-front.svg`, `-back.svg` | drawings of both copper layers |
| `EPDC/vector-drafts/` | placement table, router state, copies of earlier stages, the copper read-out |
| `EPDC/fabrication/` | empty on purpose |
