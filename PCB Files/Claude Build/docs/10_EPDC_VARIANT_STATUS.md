# 10 - EPDC variant (two layers): finished in CAD, with six points EPDC has to accept

Written 2026-11-28, afternoon. It replaces the morning's version of this file, written while ten ground pads were
still open; that version is kept as `archive/10_EPDC_VARIANT_STATUS_work_in_progress.md`.

Board: `EPDC/Claude Build EPDC.kicad_pcb` (SHA-256
`73db72179e4904ff7fce7d6c290003680dcce318a5c3f051032f5f75bb8a0b58`). Schematic: `EPDC/Claude Build EPDC.kicad_sch`,
revision D (SHA-256 `6057bc04232806874a230cfef06d81dac7e36645c291f302537c0fe3f1d133e9`).

## 1. In short

- **The board is complete in CAD.** KiCad 10.0.6 design rules check with the board-against-schematic check:
  0 unconnected, 0 errors, 4 silkscreen warnings, 0 differences (`EPDC/reports/drc.json`, last run on
  2026-11-28 at 16:33). Schematic ERC: 0 / 0.
  Manufacturing files are in `EPDC/fabrication/`.
- **That is not the same as "EPDC can make it".** Two features are below Annex A's printed limits and four more
  are outside what Annex A lists (section 5). EPDC has not been asked. Until EPDC says yes to each of them in
  writing, treat this board as a design that waits for an answer, and the four-layer JLCPCB board
  (`09_PCB_LAYOUT_JLCPCB.md`) as the one to build.
- EPDC does not supply parts: Annex A describes assembly of consigned parts. Every part of this board is of a kind
  Annex A accepts (section 7). The three accelerometers have all their pads under the body, so they need a
  stencil and reflow whoever assembles the board.
- Nothing has been built. A clean rules check says the copper matches the schematic and keeps its distances. It
  says nothing about whether the board works.

![EPDC board, three-dimensional view of the front](figures/epdc_render_3d_top.png)

![EPDC board, front copper and silkscreen](figures/epdc_front.png)

Other views: `figures/epdc_back.png` (back copper and silkscreen, seen through the board from the front, so its
texts read mirrored), `figures/epdc_render_3d_bottom.png`, `figures/epdc_render_3d_angled.png`,
`figures/epdc_silkscreen_front.png`; drawings `EPDC/previews/final-front.svg`, `final-back.svg`,
`final-assembly-front.svg`.

## 2. EPDC's limits and this board

From Annex A of EPDC-MAN-PM-001 rev 02 (28 September 2026), read first-hand (`03_RESEARCH_LEDGER.md`).

| Annex A item | Limit | This board | Inside? |
| --- | --- | --- | --- |
| Layers, material, thickness, copper | 1 or 2, FR4, 1.6 mm, 35 µm | 2 layers | yes |
| Pattern width | 0.3 mm minimum | 0.30 mm and wider, except the USB data and CC tracks beside the receptacle's pads: 0.26 mm | **no, at the receptacle** |
| Pattern space | 0.254 mm minimum | 0.254 mm and more, except 0.24 mm between the receptacle's own pads and between the CC1 and D- tracks beside them | **no, at the receptacle** |
| Hole diameter | 0.4 mm minimum | every via 0.4 mm | yes |
| Drill sizes | 0.4 to 2.0 mm in the listed steps, rounded to the nearest 0.1 mm | three 3.2 mm mounting holes; two 0.65 mm locating holes of the receptacle | **to ask** |
| Slotted hole | 1 mm minimum | receptacle shell slots 1.0 mm wide (the project's own footprint) | yes |
| Annular ring | 0.254 mm minimum | vias 1.0 mm on a 0.4 mm hole: 0.30 mm | yes |
| Outline to copper | 0.3 mm | 0.508 mm at the nearest place | yes |
| Through-hole plating | conductive polymer paste, "not recommended for high current application" | 162 vias; two of them carry the whole board's supply (section 6) | **to ask** |
| Silkscreen line | 0.15 mm minimum | 0.15 mm lines; texts 1.0 mm high, one of 0.85 mm ("STAT") | yes |
| Assembly | consigned parts, 0201 minimum, every surface-mount kind except grid arrays | smallest part 0402; no grid array; two resistors on the back | **to ask** (two sides) |

## 3. What is on the board

| Item | Value |
| --- | --- |
| Schematic revision D | 91 parts: 78 to solder, 10 test pads, 3 mounting holes. One SPI port, clock line and SYNC/RESET line per converter (pins in `04_PINMAP_AND_BOM.md`); R44, R45, R48, R49, R50, R52, R53 of the JLCPCB schematic are left out |
| Footprints | 91: 89 on the front, **R42 and R43 on the back** |
| Pads | 330 |
| Tracks | 1037 segments: 857.5 mm on the front, 319.6 mm on the back |
| Vias (1.0 mm pad, 0.4 mm hole) | 162: 108 ground, 54 on other nets |
| Ground | a pour on each side (front with thermal reliefs, back solid) |
| Narrowest track / smallest clearance | 0.26 mm / 0.24 mm (both at the receptacle) |
| Nearest two holes (wall to wall) | 0.628 mm |
| Design rules check | 0 unconnected, 0 errors, 4 warnings; board against schematic: 0 differences |

The four warnings are the same as on the JLCPCB board: the module's silkscreen outline crosses the board edge
twice (the antenna end overhangs on purpose) and the receptacle's own silkscreen crosses its shell pads twice.
A manufacturer clips both.

## 4. How it was finished

Three hand passes on top of the router's work. Every coordinate is in `tools/layout_epdc_vector.py`
(`stage_usb_corner()`, `stage_ground_fixes()`, `solid_pads()`, `stage_touch_up()`, `stage_silk()`), and a copy of
the board from before each pass is in `EPDC/vector-drafts/`.

### 4.1 The USB-C corner

The router stopped at /VBUS. An EPDC via is 1.0 mm across and needs 0.254 mm around it: a free circle of 1.51 mm
on both sides of the board. Between the receptacle's pad row, the two CC resistors and the ESD array U10 there was
none. And U10 (USBLC6-2SC6) has its ground pin between its two connector-side data pins and its VBUS pin between
its two system-side data pins.

1. **R1 and R2** (the 5.1 kΩ CC pull-downs) moved to the open board above the receptacle. CC1 and CC2 reach them
   **under the receptacle's body**, between its front and rear shell legs, where the D- loop already ran.
2. **/VBUS, upper pad pair:** to a via at (131.0, 79.275), then between U10's two pad rows into U10 pin 5.
3. **/VBUS, lower pad pair:** straight into the fuse F1.
4. **The two pad pairs joined on the back** between that via and a second one at the fuse (132.2, 85.9). A plug
   joins the two pairs itself, so the supply does not depend on these two holes.
5. **D+** re-laid 1 mm lower, which leaves room under U10 for a **ground via for U10 pin 2** at (133.3, 82.0).
6. Data and CC tracks are 0.26 mm wide only beside the receptacle's pads and 0.30 mm from there on.

### 4.2 Ground: the ten pads that were joined to nothing

After the pours and 60 stitching vias, ten ground pads were still shut in by their neighbours' tracks with no room
for a via beside them. What was done to each:

| Pad | What was in the way | What was done |
| --- | --- | --- |
| **U6.2** (analog ground of converter B) | the ACC_B_X track at its inner end, the +3.3VA via and its track at its outer end | The +3.3VA via beside pins 1 and 2 was taken out (the back-side track it sat on stays whole); pin 1 is fed from the +3.3VA via under the chip by a 0.38 mm track; ACC_B_X leaves pin 3 by its outer end straight to its filter capacitor; pin 2 has a 0.3 mm track to the ground via beside C27 |
| C38.2 (decoupling of converter C, pin 20) | +3.3VA above and left, a clock track on the back underneath | 0.3 mm front track to converter C's ground pin 19 |
| U8.2 (ground pin of the 3.3 V regulator) | +3.3V above, +5V below | 0.3 mm front track up between U8's pads and across to C5's ground pad |
| C2.2 (output capacitor of that regulator) | the same; it had hung on U8.2 through a strip of pour | a ground via in the pad, at (122.57, 57.42) |
| C1.2 (input capacitor of that regulator) | +5V on the front above, +5V on the back below | the front +5V track moved 0.275 mm up (to y = 58.55), then a ground via at (123.2, 59.66) |
| C3.2 (47 µF) | board edge above, +3.3V around | ground via at (123.2, 54.7) |
| C34.2 (filter capacitor of ACC_C_Y) | analog tracks on all sides | ground via at (110.2, 67.55) |
| R41.2 (SYNC_A pull-down) | DRDY and SYNC tracks, two tracks on the back underneath | R41 moved along its own net to (144.635, 77.55), where the front pour is whole |
| R42.2 (SYNC_B pull-down) | a via left, a via above, a track on the back underneath | **R42 moved to the back**, beside the SYNC_B via, at (155.166, 59.45) |
| R43.2 (SYNC_C pull-down) | tracks above and below, a via right, a track on the back underneath | **R43 moved to the back**, beside the SYNC_C via, at (128.375, 67.69) |

The morning's version of this file said no fix had been found for U6.2 without moving parts. The fix above moves
no part: it takes out one via and re-lays three short tracks.

The check after this pass still showed one missing connection: C2.2, which the +5 V move had cut off; the via in
its pad closed it (`EPDC/reports/drc-after-ground-fixes.json`, `drc-after-solid-pads.json`, `drc-routed.json`).
Then: the seven pads that still reached the front pour through a single thermal spoke were set to a solid
connection, and one USB data track that the router had left 0.23 mm from pad 2 of R4 was laid again 0.28 mm away.

Two things to know when soldering by hand: the seven solid pads (C1.2, C2.2, R13.2, R33.2, TP4 and the
receptacle's ground pads A1 and B12; read back from the board file) take more heat than their neighbours, and
C2's ground pad has a via in it.

## 5. What EPDC has to accept, or what has to change

| # | Where | Board | Annex A | Why it is so | If the answer is no |
| --- | --- | --- | --- | --- | --- |
| 1 | The receptacle's 12 signal and supply pads | 0.26 mm wide, 0.24 mm apart | 0.30 mm, 0.254 mm | The contacts are on a 0.50 mm pitch, as on every 16-pin USB-C receptacle. No footprint meets both numbers | A USB-C receptacle with 6 pins (power only) cannot program the module; the realistic answer is the JLCPCB board |
| 2 | D+, D-, CC1, CC2 beside those pads | 0.26 mm wide for 1 to 1.6 mm, CC1 and D- 0.24 mm apart | 0.30 mm, 0.254 mm | They leave pads 0.5 mm apart | as 1 |
| 3 | Mounting holes | three of 3.2 mm | largest listed drill 2.0 mm | M3 screws | Ask for them to be milled with the outline, or drill them out by hand |
| 4 | The receptacle's locating holes | two of 0.65 mm, not plated | sizes rounded to the nearest 0.1 mm | The receptacle's plastic pegs | Ask for 0.7 mm. At 0.6 mm the pegs may not go in (peg size not checked against a part) |
| 5 | The supply path | two paste-plated vias in series carry everything the board draws | "not recommended for high current application", no figure | +5 V has to cross from the fuse to the regulator (section 6) | Solder a strand of wire through both holes |
| 6 | Assembly side | R42 and R43 on the back | Annex A does not say; EPDC's inquiry form has a box "Double-sided Mount: Yes / No" | No room on the front (section 4.2) | Solder the two by hand. Both are 0402, 330 kΩ |

Also: three signal tracks (D-, CC1, CC2) lie under the receptacle's metal shell, insulated only by solder mask.
Order the board **with solder mask**; a strip of polyimide tape under the receptacle costs nothing. Clearances
around the receptacle are between 0.26 and 0.30 mm in many places: inside the limit, with little to spare.

The same list, as data: `EPDC/fabrication/below-epdc-limits.json`.

## 6. The supply path and the paste-plated holes

+5 V leaves the fuse on the front, goes through a via at (132.6, 84.175) to the back, runs to a via at
(126.425, 61.1) and comes up at regulator U8. Everything the board draws, up to about 0.36 A in a Wi-Fi transmit
burst (an estimate from the module's datasheet, not a measurement), passes through those two holes in series.
Annex A gives no current for a paste-plated hole. If this board is built at EPDC: **solder a strand of wire
through those two vias.** The third +5 V via (149.175, 81.575) feeds only the analog regulator, about 18 mA.

## 7. The parts: can EPDC assemble them?

By Annex A's wording, yes for every part, and EPDC's own price list has a line for "QFP/QFN" components
(section 9), so parts with their pads under the body are something it assembles. EPDC has not been asked about
this board, and Annex A says the customer brings the parts.

| Part | Package | Against Annex A | Note |
| --- | --- | --- | --- |
| U1 ESP32-S3-WROOM-1-N16R8 | module, pads on three edges and a ground pad underneath | not a grid array | The edge pads can be soldered by hand. The pad underneath needs paste and reflow; the module's datasheet (p. 41) says soldering it "is not a must, however, it can optimize thermal performance" |
| U2, U3, U4 ADXL335BCPZ | LFCSP-16, 4 × 4 mm, 0.65 mm pitch, every pad under the body | not a grid array | **Hot air or reflow only**: an iron cannot reach the pads. The part that most needs a stencil |
| U5, U6, U7 ADS131M04IPWR | TSSOP-20, 0.65 mm pitch | fine | Pads 0.38 mm wide on this board, 0.27 mm apart |
| J1 USB-C receptacle, 16 pins | 0.5 mm pitch, shell legs in 1.0 mm slots | fabrication points 1, 2 and 4 of section 5 | The owner's stock part has to be checked against the footprint |
| U8, U9, U10 | SOT-23-5, SOT-23-6 | fine | |
| Passives | 0402, 0603, 0805, 1206 | above the 0201 minimum | Nine 100 nF capacitors must be C0G |
| LEDs, fuse, buttons | 1206, 1206, 3 × 4 mm | fine | |

## 8. One message to EPDC

Send this file and `EPDC/fabrication/Claude Build EPDC-gerbers.zip` with the inquiry form (section 9), and ask:

1. Do you accept a 16-pin USB-C receptacle with 0.26 mm pads and tracks and 0.24 mm gaps?
2. Can you make three 3.2 mm holes (drilled or milled)?
3. Will the two 0.65 mm unplated holes be made 0.6 or 0.7 mm?
4. What current may one paste-plated hole carry, and what is its resistance?
5. Are vias covered by the solder mask?
6. Two 0402 resistors are on the back ("Double-sided Mount: Yes" on the form). Is that accepted, and does it need a
   second stencil?
7. Do you reflow LFCSP parts and the ESP32-S3 module with its pad underneath?

## 9. Ordering from EPDC: the form, the steps, the listed prices

Read first-hand from two documents in this repository, `Documents/For PCB Ordering - DOST/`: the inquiry form
(EPDC-SM-FM-002, rev 2, 13 June 2025) and the DOST-ASTI Citizen's Charter 2026, pages 14 to 19 and 31 to 33.

**Steps, as the charter gives them:** write to `epdc@asti.dost.gov.ph` (students are named among those who may
avail); fill in the inquiry form; EPDC assesses the request and sends a quotation in about two working days; sign
the quotation; the service is done within 17 working days at most; sign the work completion notice and pay. The
form asks for the Gerber files in RS-274X to be sent to `EPDC.SM@asti.dost.gov.ph`.

**Use a blank form.** The project's own record (`MD Files/00_README.md`, entry of 2026-10-30) says the copy in that
folder is a sample filled in with another client's details and signature and must not be sent back as it is. Ask
EPDC for an empty one.

**What to write on the form for this board:**

| Field | Value |
| --- | --- |
| Board name | Claude Build EPDC |
| Board dimensions | 79.5 × 50.45 mm (4,011 mm² as a rectangle) |
| Layer count | 2 |
| Silkscreen colour | white (black on a white or yellow mask) |
| Solder mask colour | any; green is the lower price |
| Components per board | 78 |
| Double-sided mount | Yes: R42 and R43 are on the back (or No, and solder those two by hand) |
| Component type | SMT. The USB-C receptacle's four shell legs go through slots: say so, or tick Mixed |
| Gerber files provided, BOM provided | Yes, yes: `EPDC/fabrication/Claude Build EPDC-gerbers.zip`, `bom.csv`, `positions.csv` |

**Listed prices (charter, pages 31 and 32), and what they come to for one board.** The sum is my arithmetic from
the list. EPDC's quotation decides, and the list does not say which category the module and the connector fall in.

| Item | Listed | For this board |
| --- | --- | ---: |
| Fabrication, 2 layers, board area up to 6,781 mm², green mask (other colours ₱470); lead time 10 working hours | ₱320 | ₱320 |
| Solder paste stencil, polyimide, up to 13,563 mm², one side | ₱900 | ₱900 |
| Assembly, SMD with 2 to 4 leads: 67 parts (34 capacitors, 27 resistors, 3 LEDs, the fuse, 2 buttons) | ₱22 each | ₱1,474 |
| Assembly, QFP/QFN: the three ADXL335 | ₱100 each | ₱300 |
| Assembly, IC: three ADS131M04, two regulators, the ESD array | ₱60 each | ₱360 |
| Assembly, the ESP32-S3 module and the USB-C receptacle: category not stated; taken as IC | ₱60 each | ₱120 |
| **Sum, regular rate** | | **₱3,474** |
| Sum at the "socialized rate" (20 % less; the pages read do not say who qualifies) | | ₱2,779 |

\[ 320 + 900 + 67 \times 22 + 3 \times 100 + 6 \times 60 + 2 \times 60 = 3474 \]

Not in the sum: the parts themselves (the customer brings them), a second stencil side (₱1,800 for two sides),
"design for manufacturability adjustments" at ₱500 an hour if EPDC has to change the files, silkscreen printing at
₱275 an hour, and a "rubout" fee that the list calls design dependent. Whether the fabrication price is per board
or per order is not stated on the page: ask.

The same list has enclosure printing in ABS or PLA at ₱50 an hour (page 33), which is one way to get the case of
`3D Files/Claude Build/enclosure/` made.

## 10. Silkscreen

Front: 5V, 3V3, 3VA and two GND at the test pads; SCK, MOSI, MISO, CLK at TP6 to TP9, which on this board are
converter A's own SPI and clock lines; DRDY at TP10, the data-ready line; PWR, STAT, ACT at the LEDs; RST and
BOOT at the buttons; USB-C at the receptacle; A, B, C at the accelerometers. Every label was compared with the
net of the pad it stands beside on 2026-11-28, and all agree. Reference numbers stand at 1.0 mm height where
they overlap nothing (47 of 91; the rest are on the fabrication layer and in
`EPDC/fabrication/assembly-drawing-front.pdf`).

Back: the board's name and revision, the parts it carries, "FRONT VIEW: SENSOR C LEFT, B RIGHT, A BOTTOM",
"USB-C 5 V ONLY    +Z = OUT OF THE FRONT FACE", "R42, R43 ARE ON THIS SIDE", and under each accelerometer its
letter with two arrows along its +X and +Y sensitive axes. The arrows are worked out from where the chip's pads
lie and figure 23 of the ADXL335 data sheet (`04_PINMAP_AND_BOM.md`, "Which way the sensors point").

The labels were placed by hand from a drawing of the board. A search that placed them automatically put some
beside the wrong test pad (error log E-52). One cosmetic point: the S of "RST" lies over a via, and so do a few
reference numbers. The Gerber files cover every via with solder mask, so the print goes over mask; if EPDC leaves
vias open (question 5 of section 8) those letters lose a piece.

## 11. Files

| File | What it is |
| --- | --- |
| `EPDC/Claude Build EPDC.kicad_pro`, `.kicad_sch`, `.kicad_pcb`, `.kicad_dru`, `.net` | the KiCad project: schematic revision D, the board, EPDC's limits as design rules, the netlist |
| `EPDC/fabrication/Claude Build EPDC-gerbers.zip`, `gerbers/` | nine Gerber layers (RS-274X), plated and unplated drill files with their maps, the job file |
| `EPDC/fabrication/bom.csv` | 26 lines, 78 parts |
| `EPDC/fabrication/positions.csv` | KiCad's placement file; R42 and R43 are marked `bottom` |
| `EPDC/fabrication/assembly-drawing-front.pdf`, `schematic.pdf` | for assembly |
| `EPDC/fabrication/below-epdc-limits.json` | section 5 as data |
| `EPDC/fabrication/design-rules-check.json`, `EPDC/reports/drc.json` | the final check |
| `EPDC/reports/status.json` | the state as data; `status-work-in-progress.json` is the morning's |
| `EPDC/reports/drc-*.json` | the checks after each pass |
| `EPDC/previews/final-*.svg` | drawings of both sides and of the assembly |
| `EPDC/vector-drafts/` | placement table, router state, copies of the board before each pass |

## 12. Continuing with the tools

In Vector's KiCad tool, file mode, with `PROJECT_DIR` set to `PCB Files/Claude Build`:

```
exec(vector_board_helpers.py); exec(vector_router.py); exec(layout_epdc_vector.py)
stage_drc("drc-next")            # KiCad's check into EPDC/reports/, board compared with the schematic too
make_fabrication("EPDC", ...)    # refuses to export unless the check is clean
```

Since 2026-11-28 both run the check with `--schematic-parity` whenever the schematic lies beside the board.

Every stage that has run is marked in `EPDC/vector-drafts/routing-state.json` and does nothing when called again.

## 13. Not verified

- EPDC's answer to any point of section 5 or section 8.
- Anything on hardware. In particular the EPDC firmware pin fan-out (one SPI controller and one clock sent to three
  sets of pins through the GPIO matrix) compiles and has never run (ledger gap U-07).
- The peg diameter and land pattern of the owner's USB-C receptacle against this footprint.
- The current the two supply vias can carry.
