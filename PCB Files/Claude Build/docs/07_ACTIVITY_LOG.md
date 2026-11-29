# 07 - Activity log

Everything done on `PCB Files/Claude Build`, in order. Stages A to G happened on 2026-11-27 (Asia/Manila),
stages H to M on 2026-11-27 and the morning of 2026-11-28, stages N to V on the afternoon and evening of
2026-11-28, stages W to Z on the night of 2026-11-28, and stages AA and AB on the morning of 2026-11-29, in one long working session with Vector driving
KiCad 10.0.6 and FreeCAD 1.1.4.
Author: Claude (AI assistant).

> The project was called "Claude Opus Build" until the owner asked for the name "Claude Build"; the old name was
> replaced throughout this file on 2026-11-28. Stages A to G describe one project folder with one schematic. Those
> files are now in `docs/archive/single_project_stage/` (the schematic drafts as `schematic_drafts/draft-N`).

Entries marked **(record)** are rebuilt from the earlier logs in this folder, the session's own summary and
file timestamps, because the working memory of the tool was compacted between stages. Entries marked
**(direct)** were written straight after doing the work.

## Where things stand (2026-11-29, morning)

| Item | State |
| --- | --- |
| JLCPCB board (4 layers) | **Complete in CAD**, unchanged since 16:34: 0 unconnected, 0 errors, 4 warnings (silkscreen), 0 differences against the schematic. Not built |
| EPDC board (2 layers) | **Complete in CAD**, unchanged since 16:33. **Six points need EPDC's acceptance** (`10_EPDC_VARIANT_STATUS.md`). Not built |
| Prototype (one layer, etched by hand) | **Routed and checked, revision P3 (2026-11-29).** ESP32-S3 SuperMini and three GY-61 modules on a symmetric shield outline of 72 x 59 mm after the owner's sketch. Schematic P3: ERC 0 errors, 0 warnings. Board: 16 footprints, 62 track segments on B.Cu, a ground pour, no wire bridge; design rules check 0 unconnected, 0 errors, 0 warnings; 0 differences against the schematic. Pictures for the owner's paint-and-laser method in `../Prototype/fabrication/laser/` (negative, flipped, one point per 0.05 mm), prints for toner transfer in `../Prototype/fabrication/`. `../Prototype/README.md`. Not burned, not etched |
| The owner's DAJA DJ6 laser | **Studied without sending it anything (2026-11-29).** Its own language at 921,600 baud, not GRBL; area 80 x 75 mm, step 0.05 mm; its maker's program reads DXF and follows paths. Firmware neither copied nor changed. `../Prototype/fabrication/laser/daja-dj6-study/DAJA_DJ6_STUDY.md` |
| This laptop | **A USB worm is running on it** (found 2026-11-29, not removed): `../Prototype/fabrication/laser/daja-dj6-study/USB_WORM_FOUND_ON_THIS_LAPTOP.md` |
| Enclosure | The node's: as on 2026-11-28, `3D Files/Claude Build/enclosure/`. **New on 2026-11-29: a case for the prototype**, `3D Files/Claude Build/enclosure-prototype/`: modelled, 0 mm3 of overlap with the board's model. Not printed |
| Module models | A downloaded mesh of the SuperMini and two plain FreeCAD solids. `3D Files/Claude Build/prototype-modules/` |
| Simulations | Seven with graphs (`06`), and a simulator program (`08`, section 7) |
| Firmware | Version 0.4.0 for the two fabricated boards, unchanged. For the prototype: its configuration and a bring-up sketch (`Code Files/Claude Build/firmware/SHM_Claude_Prototype/`, compiles, not run). **No measuring build for the prototype** |
| Android app | **SPAN 0.2.0, run on one phone on 2026-11-28** (Infinix X6851B, Android 14) with its built-in simulated node: map clone of a bridge, free 3D view, a simulated session, the VIBE assistant's listening loop and spoken answers. Never with a real node; nobody has yet said "Hey VIBE" to it. `Code Files/Claude Build/android_app/docs/PHONE_TEST_LOG.md` |
| Paper | **Version 4** (a rewrite, 105 pages, 2026-11-29): `Documents/The Real Research Paper/Claude Paper/SHM_Research_Claude_Revision_v4_Rewrite.docx` and `.pdf`, recorded in `CHANGES_V4_REWRITE.md` there. **Its section 3.4.4 describes the prototype as it was at revision P2, before it was routed.** Before it, version 3, 96 pages: version 2 plus the engineering uses of a frequency (2.2.3), board CAD, enclosure, design simulation, concept prototype and phone application (3.4.1 to 3.4.5), and three descriptive indicators (3.10.1). **The additions were not defended.** `Documents/The Real Research Paper/Claude Paper/SHM_Research_Claude_Revision_v3_CAD_Simulation.docx` and `.pdf` |
| Letters | As in the evening: blanks for names, dates and contact details |
| Hardware | Nothing built, nothing measured |

## Where things stood on the evening of 2026-11-28

| Item | State |
| --- | --- |
| JLCPCB board (4 layers) | **Complete in CAD:** 0 unconnected, 0 errors, 4 warnings (silkscreen), 0 differences against the schematic. Silkscreen finished, one label corrected at 15:53. Manufacturing files exported 2026-11-28 16:34. Not built |
| EPDC board (2 layers) | **Complete in CAD:** the same check result (last run 16:33). Manufacturing files exported 2026-11-28 12:03. **Six points need EPDC's acceptance** (`10_EPDC_VARIANT_STATUS.md`). Not built |
| Schematics | JLCPCB revision C (98 parts), EPDC revision D (91 parts); ERC 0 errors, 0 warnings on both |
| Enclosure | Two printable parts modelled in FreeCAD 1.1.4, checked for interference against both boards' STEP models. Not sliced, not printed. `3D Files/Claude Build/enclosure/` |
| Simulations | Seven with graphs (`06`), and a simulator program (`08`, section 7) |
| Firmware | `Code Files/Claude Build/firmware/SHM_Claude`, version 0.4.0: compiles as three builds (JLCPCB, EPDC, simulated), last built 2026-11-28 15:41. Never run on hardware |
| Simulator | `Code Files/Claude Build/simulator`: checked in a browser without a window on this PC. It is not the compiled firmware |
| Android app | `Code Files/Claude Build/android_app`: a debug APK builds. Never run on a phone |
| Paper | `Documents/The Real Research Paper/Claude Paper/SHM_Research_Claude_Revision_v2_ADXL335.docx` and `.pdf`: 80 pages, ADXL335 hardware. The registered title still says "MEMS IMUs" |
| Letters | `Documents/Letters/DPWH Bridge Access Request/`: two request letters, an activity brief, a suggested endorsement. Names of officials, dates and contact details are still blanks |
| Hardware | Nothing built, nothing measured |

## Where things stood on the morning of 2026-11-28

| Item | State |
| --- | --- |
| JLCPCB board (4 layers) | **Laid out, routed and checked in KiCad 10.0.6:** 0 unconnected, 0 errors, 4 warnings (silkscreen), 0 differences against the schematic. Manufacturing files in `JLCPCB/fabrication/`. Not built |
| JLCPCB schematic | Revision C, ERC 0 errors, 0 warnings, 98 parts |
| EPDC schematic | Revision D (one SPI port per converter), ERC 0 errors, 0 warnings, 91 parts |
| EPDC board (2 layers) | **Not finished.** Every net but ground is routed; 10 ground pads are joined to nothing; no manufacturing files (`10_EPDC_VARIANT_STATUS.md`) |
| Simulations | Seven, with graphs (`06`); how to run them: `08_HOW_TO_RUN_THE_SIMULATIONS.md` |
| Firmware | `Code Files/Claude Build/firmware/SHM_Claude`: compiles for both boards; never run on hardware |
| Android app | `Code Files/Claude Build/android_app`: a debug APK builds; never run on a phone |
| Hardware | Nothing built, nothing measured |

## Where things stood at the end of stage D (2026-11-27)

| Item | State |
| --- | --- |
| Schematic | **Revision C published in KiCad.** ERC 0 errors, 0 warnings. 98 symbols, 98 nets. SHA-256 `f140a618068bee1c5f21d64b17803d562b36f3571785098696f3772bd63e0abd` |
| Simulations | Seven, with graphs: `06_SIMULATIONS_AND_CALCULATIONS.md` |
| PCB | **Not laid out.** `Claude Build.kicad_pcb` is still the 79-byte empty placeholder. Two unrouted placement trials sit in `vector-drafts/board/` |
| Fabrication files | None |
| Firmware | None for this board |
| Hardware | Nothing built, nothing measured |

## A. Revision A: first schematic (record)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| A1 | Read the repository rules, the mistake log and the GPT build (read only) | Requirements and the reference board understood | `03_RESEARCH_LEDGER.md` |
| A2 | Downloaded and read datasheets: ADXL335, ADS131M04, ESP32-S3-WROOM-1, ESP32-S3 design guidelines, LP5907, AP7361C | Six read. USBLC6-2 not obtained; USB4105 drawing encrypted | `docs/datasheets/`, error log E-01 to E-06 |
| A3 | Chose the architecture: one 24-bit ADS131M04 per ADXL335, shared clock and sync | Decision D-01, with the simpler fallback written down | `01_DESIGN_LOG.md` |
| A4 | Drew the ADXL335 symbol into a project library | KiCad has none | `SHM_Claude.kicad_sym`, error log E-07, E-08 |
| A5 | Wrote a generator script and built drafts 1 to 4, rendering and reading each | Layout problems fixed draft by draft | `tools/build_schematic_vector_revA.py`, error log E-09 to E-14 |
| A6 | Design review against the datasheets | Floating ADC inputs found and fixed; self-test limits checked | error log E-15 to E-17 |
| A7 | Simulated one channel (ngspice) and calculated noise, range, heat | Gain 0.902, 56 Hz, crosstalk -56 dB | `01_DESIGN_LOG.md` section 4 |
| A8 | Published draft 4 as revision A; ERC; netlist; BOM; previews; four documents | ERC 0 / 0, 105 symbols, 96 nets | `reports/erc_rev_A.json`, `previews/` |
| A9 | Added a pointer entry to the repository's mistake log | Line endings broken, then repaired | error log E-18 |

## B. Owner's questions and requests after revision A (record)

| # | Request | What was done |
| --- | --- | --- |
| B1 | "What is the purpose of the ADS131M04IPWR?" | Explained: it digitises the ADXL335's analog outputs at 24 bits, all channels at once, on a crystal-timed clock. The owner said to go on with it |
| B2 | Make the final check of the schematic and move to the PCB; keep the GPT build's board shape if possible | Outline of the GPT build read and kept exactly (three lobes, 79.5 × 50.45 mm, three M3 holes) |
| B3 | Check the parts already owned | `Documents/Parts List I Currently Have/product_list_expense_breakdown.md` read; schematic rebuilt around it (C1 below) |
| B4 | J2 (UART header) is not needed | Removed. Logs and flashing go over the native USB |
| B5 | The board must have LED indicators | Three: power, status, activity |
| B6 | Use EPDC if it can make the board, otherwise JLCPCB | EPDC's limits adopted as the design rules; JLCPCB is the fallback |

## C. Revision B and the start of the board (record)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| C1 | Rebuilt the schematic on stock parts: two AP2112K-3.3 instead of AP7361C and LP5907; 0402 33 Ω, 4.3 kΩ, 330 kΩ, 100 nF, 1 µF; 0603 4.7 µF and 10 µF; 0805 47 µF; 1206 LEDs; 3×4 mm buttons; generic 16-pin USB-C; USBLC6-2SC6 | To buy: the module, three ADXL335, three ADS131M04, nine 100 nF C0G, three 220 nF, two 5.1 kΩ, the fuse | `tools/build_schematic_vector.py`, drafts 5 to 7 |
| C2 | Read the AP2112 and RT9013 datasheets before using the AP2112K | Pin order, 600 mA, 1 µF stability, 184 °C/W confirmed; RT9013-33 noted as a pin-compatible alternative | `docs/datasheets/`, `03_RESEARCH_LEDGER.md` |
| C3 | Removed the UART header, added LEDs, removed the nine analog test pads (probe on the filter capacitors instead) | Fewer parts on a small board | drafts 6, 7 |
| C4 | Published revision B (draft 6, then draft 7) | ERC 0 / 0 on the first published file; draft 7 checked as a draft, 0 errors | `reports/erc_rev_B.json` |
| C5 | Took EPDC's limits from the GPT build's review of EPDC Annex A (EPDC-MAN-PM-001 rev 02) | 2 layers, 1.6 mm, 0.30 mm track, 0.254 mm gap, 0.40 mm drill, 0.254 mm ring, 1.0 mm slot, 0.30 mm to edge; plated holes are conductive paste, "not recommended for high-current use" | `03_RESEARCH_LEDGER.md` |
| C6 | Made three footprints that fit those limits | Module without its twelve 0.2 mm vias; TSSOP-20 with 0.38 mm pads (0.27 mm gaps instead of 0.25); USB-C with 1.0 mm slots and 0.26 mm contact pads | `SHM_Claude.pretty/`, error log E-19 to E-21 |
| C7 | Wrote the design rules and net classes | In the project file and, as a safeguard, in a rules file | `Claude Build.kicad_pro`, `.kicad_dru`, error log E-22 |
| C8 | Built a board from the netlist twice in a draft folder (placement 1 and 2), with the GPT build's outline | Not routed. Placement 2: 51 overlapping courtyards, 15 clearance errors, 236 connections open | `vector-drafts/board/placement-v2.svg`, `-drc.json`, error log E-23 |
| C9 | Changed the pin table three more times so that the SPI bus could run without crossing on two layers | Fourth version is the one now published | `04_PINMAP_AND_BOM.md` |
| C10 | Schematic changes for the board: ADC logic supply on +3.3VA, 330 kΩ pull-ups to +3.3VA, only ADC A's data-ready wired, BOOT pull-up resistor removed, one self-test line per sensor, reference divider fed from +3.3VA | In the generator; drafts 8 to 11 built, none published at that point | drafts 8 to 11 |

## D. This stage: revision C, simulations, documents (direct)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| D1 | Checked what survived the tool's memory compaction; reread the layout and schematic instructions | Helper code intact at first, lost once later (error log E-27) | - |
| D2 | Built draft 12 from the generator with the C10 changes; ERC; netlist read net by net | 0 errors; 98 parts, 98 nets; every net as intended | `vector-drafts/Claude Build-12.kicad_sch` |
| D3 | Read every footprint's pads and courtyard, and the module's keep-out area, from the library files | The module's wide courtyard and its no-copper zone lie above the board's top edge; only the 19.5 mm wide body part is on the board | - |
| D4 | Worked through the routing of the SPI bus on EPDC's rules **by calculation, not in CAD** | Finding F-1 below. Stopped when the owner asked for this documentation | section E, error log E-26 |
| D5 | Reread the datasheets for every number the summary quotes, by text search with page numbers | ADXL335, ADS131M04, module, guidelines, AP2112, RT9013 | `05_SCHEMATIC_DESIGN_SUMMARY.md` section 4 |
| D6 | Two web searches: typical bridge frequencies; the ESP32-S3's own ADC and the USB-C CC resistors | Answers recorded as "reported", not read first-hand | `03_RESEARCH_LEDGER.md` |
| D7 | Draft 13: title block to revision C; block notes shortened so they stay inside their frames; removed a note about a sensor being "turned on the board" | Published | error log E-28, E-29 |
| D8 | Simulation S1 (signal path) and S2 (supply noise) | S2 showed the reference followed the supply six times faster than the filtered sensor output | `06` |
| D9 | **Design change:** C16, C26, C36 from 1 µF to 4.7 µF | Supply ripple at 10 Hz: -22 dB to -31 dB | error log E-24 |
| D10 | Simulation S3 (sensor supply filter) | Only -11 dB at the sensor's 50 kHz clock | `06` |
| D11 | **Design change:** R11, R21, R31 from 10 Ω to 100 Ω | -31 dB at 50 kHz; the datasheet's own upper value | error log E-25 |
| D12 | Drafts 14, 15, 16: the two changes, then three text overlaps found in the renders | Each published; nets identical between them except the six changed values | error log E-28 |
| D13 | Simulations S4 (reset delay), S5 (axis crosstalk); calculation S6 (anti-alias); numerical experiment S7 | See `06` | `docs/simulations/`, `docs/figures/` |
| D14 | Saved the simulation code as two scripts and reran everything from them | The graphs in the documents come from the saved scripts | `tools/sim_circuits_vector.py`, `tools/sim_signal_chain.py` |
| D15 | Exported from the published schematic: ERC report, netlist, parts list, PDF, SVG, PNG | ERC 0 errors, 0 warnings | `reports/erc_rev_C.json`, `Claude Build.net`, `BOM.csv`, `previews/` |
| D16 | Wrote `05`, `06`, `07`; brought `01` to `04` and the README up to revision C; added a pointer to the repository's mistake log | - | `docs/`, `README.md` |

Schematic drafts published in this stage, in order: 13, 14, 15, 16. Each publish closed and reopened the
schematic window in KiCad.

## E. Finding F-1: the shared SPI bus on EPDC's rules (analysis only)

Not tried in CAD. Recorded so the next stage starts from it.

- EPDC's 0.40 mm minimum drill and 0.254 mm ring make a via about 1.0 mm across. With 0.30 mm tracks and
  0.254 mm gaps, a via's centre must be \(0.5 + 0.254 + 0.15 = 0.904\) mm from the centre of a neighbouring
  track and \(1.0 + 0.254 = 1.254\) mm from the centre of another via.
- The ADS131M04's pins are 0.65 mm apart. Five or six bus signals arriving on the bottom layer need five or six
  such vias next to those pins. A staircase of vias in which no track passes within 0.904 mm of another's via
  needs about 0.9 mm per signal in both directions: about 3.6 mm × 3.6 mm for five. Under the TSSOP body there
  is 2.74 mm of usable width.
- So the plan made earlier (bus on the bottom layer, vias under converters B and C) does not meet the rules as
  drawn. Converter A is not affected: its pins face the module and the tracks fan straight in on the top layer.
- **Option under study, not adopted:** give converters B and C their own SPI, clock and sync pins from the
  module pads that face them (the module has enough free pins on each side). All three ports would then be
  short top-layer fans with no bus vias, and the bottom layer could stay an almost unbroken ground plane.
  Cost: the pin table changes, and firmware must send the same SPI clock, data and 8 MHz clock to three sets of
  pins and select which data-out pin it listens to. The ESP32-S3's pin routing allows an output signal on
  several pins; this was not verified against Espressif's reference manual in this session.
- Other points noted for the layout: the module's 3.3 V supply pin is at its top-left corner, on the far side
  of converter C's signals from the USB connector; EPDC's paste-plated holes should not carry the module's
  supply current; the USB-C connector's two VBUS pad groups cannot be joined on the top layer.

## F. Not done

- PCB placement that passes the rules, routing, ground zones, design rules check, fabrication files.
- Any check of the owner's physical parts against the footprints.
- Firmware. Any test on hardware.
- Regeneration of the repository-wide inventory in `MD Files/13_PROJECT_FILE_INVENTORY.md`.

## G. Files changed in stage D

New: `docs/05_SCHEMATIC_DESIGN_SUMMARY.md`, `docs/06_SIMULATIONS_AND_CALCULATIONS.md`, `docs/07_ACTIVITY_LOG.md`,
`docs/figures/` (13 images), `docs/simulations/` (netlists, curves, results), `tools/sim_circuits_vector.py`,
`tools/sim_signal_chain.py`, `reports/erc_rev_C.json`, `previews/Claude Build rev C.pdf`, `.png`,
`previews/Claude Build rev C overview.png`, `previews/rev_C_svg/`, `vector-drafts/Claude Build-12` to
`-16.kicad_sch` with their ERC reports.

Changed: `Claude Build.kicad_sch` (revision C), `Claude Build.net`, `BOM.csv`,
`tools/build_schematic_vector.py`, `docs/01_DESIGN_LOG.md`, `docs/02_ERROR_LOG.md`,
`docs/03_RESEARCH_LEDGER.md`, `docs/04_PINMAP_AND_BOM.md`, `README.md`,
`MD Files/22_AI_FEEDBACK_AND_MISTAKE_LOG.md` (one entry appended).

Not touched: `PCB Files/GPT Build - PCB`, `Code Files`, the paper, the old reference board.

## H. Two variants and the new name (record)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| H1 | Owner asked for two designs in separate folders, and for the name "Claude Build" | Folder renamed; `JLCPCB/` and `EPDC/` projects made from the revision C schematic; shared library in `libs/` renamed `SHM_Claude`; the single-project files moved to `docs/archive/single_project_stage/` | `JLCPCB/`, `EPDC/`, `libs/` |
| H2 | Read EPDC's Annex A itself (EPDC-MAN-PM-001 rev 02, 28 September 2026) instead of the GPT build's summary of it | Limits confirmed; added: drills only 0.4 to 2.0 mm, plated holes by conductive polymer paste, solder mask and silkscreen offered | `03_RESEARCH_LEDGER.md` |
| H3 | EPDC schematic revision D: one SPI port, clock line and SYNC/RESET line per converter (finding F-1), seven resistors fewer | ERC 0 / 0, 91 parts | `EPDC/Claude Build EPDC.kicad_sch`, `04_PINMAP_AND_BOM.md` |

## I. The JLCPCB board (record)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| I1 | Wrote a board builder and a router of my own (grid search with rip-up and a detour pass), run stage by stage through Vector's KiCad tool | Build, fan-out, signals, supplies, planes, detours, stitching, zones, silkscreen, check | `tools/vector_board_helpers.py`, `tools/vector_router.py`, `tools/layout_jlcpcb_vector.py` |
| I2 | Placement on the GPT build's outline; four layers: parts and signals, ground plane, +3.3VA plane, signals | 98 footprints, 1066 track segments, 239 vias | `JLCPCB/vector-drafts/placement-table.json` |
| I3 | USB data pairs, the receptacle's ground and the regulators' enable links laid by hand before routing | Kept through every later pass | `HAND_TRACKS` in the layout script |
| I4 | Found that a USB-C plug's moulding would meet the left wing; moved the receptacle 0.975 mm outward | Error log E-40 | `09_PCB_LAYOUT_JLCPCB.md` |
| I5 | Owner asked for a symmetric outline | Parametric outline, mirror-symmetric, all arcs tangent | error log E-41 |
| I6 | Silkscreen: 18 function labels, 48 reference texts at 1.0 mm, the rest on the fabrication layer | Error log E-38, E-39 | - |
| I7 | Checked against the physics: supply drops, track lengths of the analog lines, USB pair mismatch, input capacitor distances | U9's input capacitor 7.2 mm away is the weakest point; +5V drop 16 mV at 0.5 A | `JLCPCB/reports/physics.json` |
| I8 | Design rules check and manufacturing files | 0 unconnected, 0 errors, 4 warnings | `JLCPCB/reports/drc.json`, `JLCPCB/fabrication/` |

## J. The EPDC board (record for 2026-11-27, direct for 2026-11-28)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| J1 | Same tools with EPDC's rules (0.30 mm track, 0.254 mm space, 1.0 mm via with a 0.4 mm hole, 2 layers) | 59 of 59 signal nets and 4 of 5 supply nets routed, 96 vias; /VBUS open; ground without pours | `tools/layout_epdc_vector.py`, `EPDC/vector-drafts/` |
| J2 | Marked the board "work in progress, not for fabrication" in its title block and on a drawing layer | - | `EPDC/Claude Build EPDC.kicad_pcb` |
| J3 | 2026-11-28: tried pours on a copy to see what ground still lacks | 14 connections missing instead of 69 | `EPDC/vector-drafts/probe-zones.kicad_pcb` |
| J4 | Finished the USB-C corner by hand: R1 and R2 moved above the receptacle, CC1 and CC2 under its body, /VBUS closed with a second path on the back, D+ lowered, a ground via under U10 | Five nets complete, the hand check found nothing | `stage_usb_corner()` in the layout script; backup `EPDC/vector-drafts/before-usb-corner.kicad_pcb` |
| J5 | Ground pours on both sides, 60 stitching vias, design rules check | 0 clearance errors, 9 ground connections missing (10 pads), 10 pads with one thermal spoke | `EPDC/reports/drc-after-stitch.json`, `status.json` |
| J6 | Read the filled copper out of KiCad and grouped the ground net by what touches what; looked for a via place or a new part place for each loose pad | Fixes found for nine pads, none for U6.2. **Not applied** | `10_EPDC_VARIANT_STATUS.md`, `EPDC/vector-drafts/copper-geometry.json` |

## K. Firmware, app and paper (record)

Outside this folder; listed here because they belong to the same request.

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| K1 | Firmware for both boards from the GPT build's sketch: converter driver, acquisition with a 352-tap filter and divide by 39, pin maps, self-test | Compiles for both boards with arduino-cli. Not run on hardware | `Code Files/Claude Build/firmware/SHM_Claude/` |
| K2 | `tools/sim_signal_chain.py` changed to the firmware's filter and run again | S6 and S7 in `06` updated | error log E-44 |
| K3 | Android app: site finder, point-cloud bridge view, session screen, records, rule-based assistant | Debug APK builds offline. Not run on a phone | `Code Files/Claude Build/android_app/` |
| K4 | Paper: 57 paragraphs of the defended draft edited, same format | `SHM_Research_Claude_Revision_v1.docx` and `.pdf` | `Documents/The Real Research Paper/Claude Paper/` |

## L. Closing stage, 2026-11-28 (direct)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| L1 | Ran KiCad's checks again on both saved projects, this time with the board-against-schematic check | JLCPCB: 0 / 0 / 4 warnings as before, but 111 parity differences (fields and one attribute) | error log E-42 |
| L2 | Copied the schematic's fields onto the footprints in a draft, compared copper before and after, published it into the open PCB editor, exported the manufacturing files again | Parity 0; copper identical; board SHA-256 `28c568ef…a8ff` | `JLCPCB/reports/drc.json`, `JLCPCB/fabrication/` |
| L3 | EPDC work J3 to J6 | - | - |
| L4 | Old project and library names replaced in four documents and two scripts; six archived files renamed | Error log E-49 | - |
| L5 | Documents written or brought up to date: `README.md`, `02`, `03`, `04`, `06`, `07`, `08`, `09`, `10` | - | `docs/` |

## M. Not done (2026-11-28)

- The EPDC board: 10 ground pads, thermal spokes, silkscreen, manufacturing files.
- Any check of the owner's physical parts against the footprints; any cable in the USB-C receptacle.
- Any test of the firmware or the app on hardware.
- The repository-wide inventory in `MD Files/13_PROJECT_FILE_INVENTORY.md` was not regenerated.

## N. The owner's requests of 2026-11-28 (record)

After stage M the owner wrote: FreeCAD is installed now; finish the PCB; refine the firmware for the S3; make
simulations that can be watched, above all a program made just for that; refine the paper, moving to the ADXL335
although the defended paper has the MPU-6050 ("in the defense the IMU isn't even asked about"); write the letter
to DPWH in Tuguegarao City, or to whoever gives permission to test on Buntun Bridge; make both the JLCPCB and the
EPDC board, and flag what EPDC cannot make; put clear silkscreen labels on the boards; look for data sets to train
the app's AI; sort the files into well-labelled folders with their own notes for Obsidian, graphify and ICM; use
subagents if needed. Earlier, still open: a printable enclosure.

About subagents: this tool has none. Everything was done in one session, one step after another.

## O. The EPDC board finished (record)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| O1 | Second hand pass for ground: converter B's corner re-laid (one via out, three short tracks), a track each for C38.2 and U8.2, vias at C1, C3, C34, R41 moved on the front, R42 and R43 moved to the back | 1 connection still missing: C2.2, cut off by the +5 V move (error log E-50); 7 single-spoke errors | `stage_ground_fixes()` in `tools/layout_epdc_vector.py`; backup `EPDC/vector-drafts/before-ground-fixes.kicad_pcb`; `EPDC/reports/drc-after-ground-fixes.json` (11:42) |
| O2 | The single-spoke pads set solid; then a ground via in C2's pad | After the first: 1 missing, 0 errors. After the second: 0 unconnected, 0 errors, silkscreen warnings only | `EPDC/reports/drc-after-solid-pads.json` (11:43), `drc-routed.json` (11:45) |
| O3 | One USB data track moved from 0.23 mm to 0.28 mm off pad 2 of R4 | Smallest clearance now 0.24 mm, at the receptacle only | `stage_touch_up()` |
| O4 | Silkscreen: labels by hand, back text, sensor letters and axis arrows | Silkscreen warnings down from 174 to 4 (module outline over the edge, receptacle silkscreen over its pads) | `stage_silk()`; `EPDC/reports/drc-after-silk.json` (11:54) |
| O5 | Final check with the board-against-schematic check; manufacturing files | 0 / 0 / 4 / 0. Gerbers, drill files, parts list, placement file, drawings, and the list of what is under EPDC's limits | `EPDC/reports/drc.json`, `EPDC/fabrication/` |

## P. Silkscreen on the JLCPCB board (record)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| P1 | Read back every silkscreen text; "3VA" found at 0.8 mm | Error log E-53 | - |
| P2 | On a draft: "3VA" at 1.0 mm above its test pad, "USB-C" at the receptacle, the axis line and each sensor's letter and arrows on the back | Copper untouched; check 0 / 0 / 4 / 0 | `JLCPCB/vector-drafts/silk-update.kicad_pcb`, `silk-update-drc.json` |
| P3 | Published into the open PCB editor; manufacturing files exported again | Board SHA-256 `b592118e…d545` | `JLCPCB/fabrication/`, `JLCPCB/reports/drc.json` |
| P4 | Three-dimensional pictures of both boards (top, bottom, angled) and silkscreen pictures | - | `docs/figures/jlcpcb_render_3d_*.png`, `epdc_render_3d_*.png`, `*_silkscreen_*.png` |

## Q. Enclosure (record, Q7 direct)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| Q1 | Both boards exported as STEP; outline, holes, part heights and positions measured from them | Reference numbers for the case | `3D Files/Claude Build/enclosure/reference/` |
| Q2 | Case modelled in FreeCAD 1.1.4 as two Part Design bodies driven by one spreadsheet of 61 named values | Base and lid; three M3 screws through lid, board and base | `SHM_Node_Enclosure.FCStd` |
| Q3 | The USB-C plug passes 0.65 mm from the left wing: open cable bay instead of a wall there | Error log E-55 | - |
| Q4 | Checks: interference of base, lid and each board's STEP model; clearances at the tallest parts; overhang angles | 0 mm³ interference with both boards; no face steeper than 45° except the sunk marks | - |
| Q5 | Exports: STEP of each part and of the assembly, STL and 3MF for printing; a second lid for the EPDC board's button and LED places | - | `export/`, `export/print/`, `renders/` |
| Q6 | Parameter test: the EPDC lid's values entered, rebuilt, exported, then the JLCPCB values restored | Rebuilds without error; restored model has the same volume as before | - |
| Q7 | Folder moved from `PCB Files/Claude Build/enclosure/` to `3D Files/Claude Build/enclosure/`; document saved there from FreeCAD | 63 objects, none invalid | - |

## R. Firmware 0.4.0 (record)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| R1 | Axis map: every record in one node frame (sensor A's own) | `SHM_NODE_AXES` | `board.h`, `acquisition.cpp` |
| R2 | Static calibration against gravity in six rest positions | Serial commands `CAL`, `CAL POSE`, `CAL SOLVE`, `CAL CLEAR`; kept in `/calibration.json` | `calibration.h`, `calibration.cpp` |
| R3 | A simulated front end for a bare module with no sensors | Build option `SHM_SIMULATED_FRONTEND`; every output of such a build says SIMULATED | `sim_frontend.h`, `sim_frontend.cpp`, `config.h`, `version.h` |
| R4 | Serial commands `HELP`, `AXES`, `SIM`; the front end is tried again every 5 s when it stops | - | `app.cpp` |
| R5 | Three builds with arduino-cli (esp32 core 3.3.5) | JLCPCB 1,124,519 bytes, EPDC 1,124,671 bytes, simulated 1,117,107 bytes of program. No error. Not run. (Built again in U10 after the changes of U9.) | `Code Files/Claude Build/build/` |

## S. Simulator (record)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| S1 | The firmware's signal model, filter, spectrum rule and session logic written again in JavaScript; filter taps and constants read from the firmware's source | - | `Code Files/Claude Build/simulator/js/engine.js`, `generated/firmware.js`, `Code Files/Claude Build/tools/build_simulator_assets.py` |
| S2 | A simulated node that answers the firmware's web routes | The firmware's own dashboard and the SPAN app run against it | `js/node.js`, `generated/node_dashboard/` |
| S3 | Pages: Signal lab, Node dashboard, SPAN app, Filter test, Circuit simulations, About | - | `index.html`, `js/lab.js`, `js/charts.js` |
| S4 | Checked in Edge without a window, in real time | Self-checks passed; a whole 600 s session valid; medians X 11.45 to 11.46, Y 6.74 to 6.79, Z 2.375 Hz against 11.5, 6.8, 2.4 put in; filter test 9.833 Hz false peak without the filter, none with it | `simulator/docs/screens/` |
| S5 | The SPAN app's desktop preview linked to the simulated node; APK built again | BUILD SUCCESSFUL, 1,496,462 bytes. Not run on a phone | `android_app/app/src/main/assets/www/js/native.js` |

## T. Paper and letters (record)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| T1 | Second revision of the paper for the ADXL335 hardware: 39 text and table paragraphs, the reference list, six figures | 80 pages; table of contents and lists checked against the PDF | `Documents/The Real Research Paper/Claude Paper/SHM_Research_Claude_Revision_v2_ADXL335.docx`, `.pdf`, `CHANGES_V2_ADXL335.md` |
| T2 | Request letters for testing on Buntun Bridge | Two letters (District Engineer, Cagayan 3rd District Engineering Office; Regional Director, DPWH Region II), an activity brief, a suggested endorsement; one page each | `Documents/Letters/DPWH Bridge Access Request/` |

## U. Closing stage, 2026-11-28 evening (direct)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| U1 | Both board files read back: hashes, counts, smallest features, every silkscreen text, vias by net, parts on the back | The numbers in the documents below | - |
| U2 | `EPDC/reports/status.json` and `10_EPDC_VARIANT_STATUS.md` written again; the morning's versions kept | Error log E-59 | `EPDC/reports/status-work-in-progress.json`, `docs/archive/10_EPDC_VARIANT_STATUS_work_in_progress.md` |
| U3 | `04` (which way the sensors point, node frame), `08` (the simulator), `09` (silkscreen, hash, cable bay) brought up to date | - | `docs/` |
| U4 | Front and back pictures of both boards made again from the final drawings; pictures of earlier states moved to `docs/figures/archive/`; superseded drawings to `previews/earlier/` | - | `docs/figures/jlcpcb_front.png`, `jlcpcb_back.png`, `epdc_front.png`, `epdc_back.png` |
| U5 | `stage_marks()` added to the JLCPCB layout script as the record of the silkscreen update | The file parses; the stage was not run | `tools/layout_jlcpcb_vector.py` |
| U6 | Scratch taken out of this folder: a browser profile deleted, working pictures moved to the repository's `work/` | - | `work/pcb-render-scratch/` |
| U7 | A `README.md` in every folder of the Claude Build, and six new stages in the Obsidian vault | - | `README.md` files; `.obsidian-vault/09-…` to `14-…` |
| U8 | Error log E-50 to E-63, research ledger, this log | - | `docs/02`, `03`, `07` |
| U9 | Firmware read beside the ADXL335 and ADS131M04 data sheets: the calibration's position check made forgiving and its diagnosis sharper (`FORCE`, direction, comparison of the three sensors); a counter of frames without new data | Error log E-61, E-62. The calibration rules tried in Python: 9 of 9 | `Code Files/Claude Build/firmware/SHM_Claude/calibration.cpp`, `ads131m04.cpp`, `app.cpp`; `Code Files/Claude Build/tools/check_calibration_logic.py` |
| U10 | All three firmware builds made again from the final source | No error: JLCPCB 1,127,311 bytes, EPDC 1,127,463 bytes, simulated 1,119,879 bytes of program. The simulator's generated files made again: unchanged | `Code Files/Claude Build/build/`, `tools/build_firmware.ps1` |
| U12 | Every silkscreen label on both boards compared with the net of its pad. One was wrong: "DRDY" at TP10 of the JLCPCB board, which is the SYNC/RESET line there | Corrected to "SYNC" through a draft and publication; check 0 / 0 / 4 / 0; manufacturing files exported again (15:58); board SHA-256 `4216190a…cfb0`. Error log E-63 | `JLCPCB/vector-drafts/label-fix.kicad_pcb`, `label-fix-drc.json`; `JLCPCB/reports/drc-before-label-fix.json` |
| U13 | Both boards checked once more with the parity option named on the command line; then the option built into `run_drc()` and `make_fabrication()`, which now also refuses to export when board and schematic differ; both run once more that way | 0 unconnected, 0 errors, 4 warnings, 0 parity differences on each, every time | `tools/vector_board_helpers.py`; `JLCPCB/reports/drc.json` (16:34), `EPDC/reports/drc.json` (16:33) |
| U14 | Pictures made again: both boards' 3D views (the camera settings are now written in `tools/README.md`), silkscreen and assembly pictures; the paper's Figure 3.3 with the corrected board, and its PDF | The paper is still 80 pages with the same text on every page | `docs/figures/`; `Documents/The Real Research Paper/Claude Paper/` |
| U11 | EPDC's inquiry form and the DOST-ASTI Citizen's Charter 2026 read: steps, form fields, listed prices | A section in `10` on ordering, with a sum of about ₱3,474 for one assembled board at the listed regular rates, parts not included | `Documents/For PCB Ordering - DOST/`; `docs/10`, section 9 |

## V. Not done (2026-11-28, evening)

- EPDC's answer to the six points. JLCPCB's limits read on its own pages.
- Any check of the owner's physical parts against the footprints; any cable in the USB-C receptacle.
- Any test on hardware: converter driver, EPDC pin fan-out, calibration, the signs of the axis map, heat.
- The app on a phone. The simulator in a browser with a window, by a person.
- The enclosure sliced or printed.
- The paper's title (it still says "MEMS IMUs"), its future-tense chapters IV and V, and a check of whether one
  cited source covers the ADXL335.
- The letters' blanks: names of the officials, dates, contact details, letterhead.
- The repository-wide inventory in `MD Files/13_PROJECT_FILE_INVENTORY.md` was not regenerated.

## W. The hand-etched prototype (W1 to W6 record, W7 to W10 direct)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| W1 | The owner asked for a second board to try the idea quickly: bought modules, one copper layer etched by hand, tracks of 1 mm or wider | A first version for an ESP32-S3-DevKitC-1 on socket strips with three GY-61 modules, laid out and routed by me | `../Prototype/archive/devkitc-routed-draft/` |
| W2 | The owner's corrections: no 90 degree corners and a ground pour; then "stop designing the PCB, let me do it. just place the components", every footprint with a 3D model, and an ESP32-S3 SuperMini instead of the WROOM-1 "if there are no memory constraints" | The routed version retired as it stood (7 errors in KiCad's check, 5 square corners left). Error log E-64 | `../Prototype/archive/devkitc-routed-draft/README.md` |
| W3 | The memory question answered from the source: 200,000 records of 32 bytes are 6.4 MB of PSRAM (`session.cpp` line 425, `config.h` lines 19 and 20), and the partition table is for 16 MB of flash | The SuperMini (4 MB flash, 2 MB PSRAM) cannot run the firmware as written. It can run a build that analyses one 60 s window at a time and reads the chip's own converter. **That build is not written** | `../Prototype/README.md`, "Memory" |
| W4 | Symbols and footprints for the two modules and the hand-etch parts | 2 symbols, 8 footprints: pads 2.4 x 1.8 mm with 1.0 mm holes, pads named as the modules are printed, a 3D model on each. Error log E-65, E-72 | `../Prototype/Proto_Modules.kicad_sym`, `../Prototype/Proto_Etch.pretty/` |
| W5 | Schematic revision P2: SuperMini, three GY-61 on a rail VS chosen by the jumper JP1 (3.3 V or 5 V), 10 uF on VS, two LEDs with 1 k, three test pins, four M3 holes | ERC 0 errors, 0 warnings. Netlist compared with the intended circuit pin by pin: 17 parts, 21 nets. Nine sensor outputs on GPIO1 to GPIO10 without GPIO3 | `../Prototype/Claude Build Prototype.kicad_sch`, `.net`, `vector-drafts/` |
| W6 | The board: parts with their nets, nothing else. R1 and R2 on the copper side | KiCad's check: 28 connections to route, one error "no board outline", no finding inside any footprint; against the schematic 21 warnings on text fields and BOM flags, none on nets or footprints | `../Prototype/Claude Build Prototype.kicad_pcb`, `-drc.json` |
| W7 | Two module models drawn in FreeCAD 1.1.4, every size in a sheet `Params`, exported as STEP; then a first search for existing models, by file name on the PC and through GitHub and Printables | Stand-ins on the board. Error log E-67 | `3D Files/Claude Build/prototype-modules/` |
| W8 | After the owner's remark that models can be downloaded and that one should be on the PC: both drives searched again by content (15,492 model files by name, the headers of 545 STEP files, the contents of 1,540 zip archives), and EasyEDA's public library read without an account | On the PC: only ESP32-C3 SuperMini models; the folder two older boards point to is gone. In EasyEDA's library: a detailed ESP32-S3 SuperMini model (user shadowtechdefender, no licence stated), downloaded. For the GY-61: 136 user footprints, none with a model of the module | `work/model-search/SEARCH_RESULT.md`; `3D Files/Claude Build/prototype-modules/downloaded/` |
| W9 | The downloaded model fitted: turned into the footprint's frame and written as VRML; the FreeCAD solid changed to the same sizes (board 23.5 x 18 x 1.25 mm, USB-C 1.59 mm past the edge) and kept as the STEP file of the same name; both SuperMini footprints written again with the longer outline; U1 exchanged on the board, published into the open PCB editor | Pads unchanged. KiCad's check as before: 28 open, the one "no outline" error, the same 21 warnings. In the 3D view the header pins pass through the model's holes and each printed label stands at the pad of that name. STEP export with model substitution tried: the solid's nine bodies are in the result. Board SHA-256 `62386817...d678`. Error log E-68, E-70, E-71 | `../tools/prototype_supermini_model.py`; `../Prototype/Proto_Etch.3dshapes/`; `../Prototype/renders/` |
| W10 | Documents for the prototype | - | `../Prototype/README.md`, `../Prototype/archive/devkitc-routed-draft/README.md`, `3D Files/Claude Build/prototype-modules/README.md`, `02` (E-64 to E-72), this log |

## X. The phone app on a phone (pointer)

The app's own record is `Code Files/Claude Build/android_app/docs/PHONE_TEST_LOG.md`; nothing of it is repeated
here beyond the outcome. On 2026-11-28 version 0.1.0 was put on the owner's phone and did not do what was asked
(no list of bridges, a fixed view, no map). Version 0.2.0 clones the surroundings of a bridge from
OpenStreetMap, turns freely under the fingers, runs a whole session against a simulated node inside the app, and
carries the assistant VIBE, a settings page with instructions in pictures, credits and the legal pages. Fourteen
problems are listed there with their state. Not verified there: a person saying "Hey VIBE", a real node,
Android 15 and 16, a release build.

## Y. Not done (2026-11-28, night)

- The prototype's outline, placement and tracks: the owner's.
- A firmware build for the prototype.
- A real SuperMini and real GY-61 modules laid against the footprints; a GY-61 model from GrabCAD.
- EPDC's answer; JLCPCB's limits read on its own pages; any hardware.
- The paper's additions shown to the adviser; its abstract, title and chapters IV and V.

## Z. Paper version 3 and the closing step (direct)

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| Z1 | What bridge engineers do with a frequency: three web searches, then the sources themselves as far as they could be reached | Cantieni (1983): the abstract read on EMPA's repository page (the PDF was refused); Paultre et al. (1992) and Karimi et al. (2022): abstracts through Crossref; Brownjohn et al. (2001): the record only. What only a search service said (span formulas, a 5 % rule, the Ontario code's values) was kept out of the paper | `Documents/The Real Research Paper/Claude Paper/work/v3_sources/`; `Code Files/Claude Build/android_app/docs/ENGINEERING_INTERPRETATION.md` |
| Z2 | Seven figures for the paper put together from this folder's pictures, the enclosure's renders (background turned white), the simulator's screen, the prototype's renders and five phone screens | In the frame style of the paper's Figure 3.3 | `Documents/The Real Research Paper/Claude Paper/work/v3_figures/` |
| Z3 | Version 3 built from version 2 by script: a scope paragraph, two definitions, section 2.2.3, sections 3.4.1 to 3.4.5 with Tables 2 and 3 and Figures 3.5 to 3.11, section 3.10.1 with Equations (5) to (7), four references; the old Figure 3.5 renumbered 3.12 and the old Tables 2 to 4 renumbered 4 to 6; one paragraph that had been centred since the defended draft set like the others | 96 pages, 19,058 words. A comparison of the two files paragraph by paragraph shows the additions, five changed numbers and nothing else | `.../Claude Paper/work/build_v3.py`; `SHM_Research_Claude_Revision_v3_CAD_Simulation.docx`, `.pdf` |
| Z4 | Word recalculated the contents; the page numbers of the two typed lists were read from the PDF and written in; all entries compared with the PDF | 63 contents entries, 6 table entries and 14 figure entries agree. 27 pages looked at as pictures | `.../Claude Paper/work/export_pdf_v3.ps1`, `v3_list_pages.json`, `v3_pages/` |
| Z5 | The record of version 3 | Every added paragraph in full; 14 flags (V3-1 to V3-14), the first of them that nothing added was defended | `.../Claude Paper/CHANGES_V3_CAD_SIMULATION.md`, `FLAGS_AND_CHANGES.md`, `README.md` |
| Z6 | Folder notes brought up to date: this folder, `tools/`, `Code Files/Claude Build/`, `3D Files/Claude Build/`; the vault's stages 09 to 14; a third pointer entry in the project's mistake log; the repository's inventory regenerated | - | `README.md` files; `.obsidian-vault/09-...` to `14-...`; `MD Files/22_AI_FEEDBACK_AND_MISTAKE_LOG.md`, `MD Files/13_PROJECT_FILE_INVENTORY.md` |

Not done in stage Z: chapters IV and V, the abstract and the title of the paper; a reading of all 96 pages; a
similarity check.

## AA. The prototype routed, its enclosure and its configuration (direct, 2026-11-29)

The owner had drawn an outline and placed the modules himself, and asked for the board to be finished from there:
symmetric, with other parts placed properly, pins changed where the layout gains, an enclosure with vents, and a
configuration of its own.

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| AA1 | The owner's board, schematic, project and footprints copied aside before anything was changed | Board SHA-256 `9d975aa2...`, schematic `b29b9445...` | `../Prototype/archive/owner-layout-2026-11-29/` |
| AA2 | Two footprints drawn: a 3 mm LED with its legs spread to 5.08 mm, and a three-pad solder bridge | Both load in KiCad; pads read back | `../Prototype/Proto_Etch.pretty/LED_D3.0mm_P5.08mm_Etch.kicad_mod`, `SolderJumper_3_P2.54mm_HandEtch.kicad_mod` |
| AA3 | Schematic revision P3: sensor C on IO1, IO2, IO4; A on IO5 to IO7; B on IO8 to IO10; STATUS LED on IO3, IO11 freed; JP1 as a solder bridge; TP3 removed; notes rewritten. The sheet was drawn as a picture and looked at before publishing | ERC 0 errors, 0 warnings. Published twice (the second time to mark the four mounting holes as not in the bill of materials) | `../Prototype/Claude Build Prototype.kicad_sch`, `-erc.json`, `.net`; drafts 10 to 13 in `../Prototype/vector-drafts/` |
| AA4 | Board: a symmetric twelve-sided outline of 72 x 59 mm, every part on a 2.54 mm grid about the centre line, nets from the new netlist, a ground zone and a no-pour area under the antenna. Then 30 tracks laid by hand from worked-out coordinates, each checked as it was laid, every bend 45 degrees | 62 segments, 433.8 mm, no wire bridge. KiCad's fill and design rules check: 0 unconnected, 0 errors, 0 warnings; against the schematic: 0 differences | `../Prototype/Claude Build Prototype.kicad_pcb`, `-drc.json` |
| AA5 | Marks: a legend on the parts side (A, B, C, STATUS, ACT, VS, GND, the node's axes, name and revision), letters in the copper (A, B, C, P3), and on User.Drawings the outline's dimensions, centre line and hole centres | In the check above | the same board |
| AA6 | Prints at 1 : 1 for etching, pictures, and the board with its parts as a STEP model | Five PDFs; the copper print is not mirrored (the transfer mirrors it) and was looked at in both forms | `../Prototype/fabrication/`, `../Prototype/renders/p3_*.png`, `3D Files/Claude Build/enclosure-prototype/SHM_Prototype_P3_board_assembly.step` |
| AA7 | An enclosure in FreeCAD, as a new document: 69 parameters, a base (floor, wall, lip, four bosses, three ears) and a lid (posts, countersunk screw holes, USB window, five vent chevrons, five inlet slots, two LED windows, marks) | 0 mm3 of overlap with each of the board's 19 parts; the largest USB-C plug body 0.52 mm clear; a parameter change rebuilt and was taken back; STEP, STL and 3MF exported | `3D Files/Claude Build/enclosure-prototype/` |
| AA8 | The prototype's configuration as a header, and a bring-up sketch that prints all nine readings and which way is up | Compiles for the SuperMini with ESP32 core 3.3.5: 326,247 bytes, no warning from its own files. Not run | `Code Files/Claude Build/firmware/SHM_Claude_Prototype/` |
| AA9 | Folder notes, this log, the error log, the vault's stages and the repository's inventory brought up to date | - | `README.md` files of the three folders; `02_ERROR_LOG.md`; `.obsidian-vault/10-...`, `11-...`; `MD Files/` |

Not done in stage AA: the measuring firmware for the prototype; the paper (its section 3.4.4 still describes the
prototype at P2); any comparison with real modules; a slicer run or a print; anything built or measured.

## AB. The owner's laser method: pictures for it, the laser studied, a worm found (direct, 2026-11-29)

The owner described how he really makes boards: matte black spray paint on the copper, the DAJA DJ6 laser burning
the paint off where copper has to go, ferric chloride. He asked whether the method can be improved and whether the
DJ6's firmware could be changed to work like his DJ7 with LightBurn. He then connected the laser ("study it first,
you can copy the firmware, but do not do anything directly to it that will break it") and plugged in the maker's
USB drive.

| # | Activity | Result | Files |
| --- | --- | --- | --- |
| AB1 | The laser's port listened to at 15 speeds; one pulse each on RTS and DTR; a 24 s capture | 921,600 baud, binary frames, not GRBL; the control lines do not put the chip in a boot mode. **Nothing sent** | `../Prototype/fabrication/laser/daja-dj6-study/heartbeat_capture_921600_listen_only.tsv` |
| AB2 | Pictures for the paint-and-laser method made from the saved board: negative, flipped, one point per 0.05 mm; a test coupon | 1,440 x 1,180 points for 72 x 59 mm; about 1,130 mm2 burned, a third of the board | `../Prototype/fabrication/laser/` |
| AB3 | The maker's drive listed; its manual (23 pages of pictures) looked at page by page | Area 80 x 80 mm by the manual; four picture modes, one of them following outlines; file types; the maker's settings for metal paint | `work/daja-dj6-manual-view/` at the repository root |
| AB4 | The maker's installer listed (a self-extracting RAR archive), three files unpacked, the program's 158 classes listed with `javap`. **Not run** | The laser's status frame read field by field (area 80 x 75 mm, step 0.05 mm, firmware version 7); 17 commands; the layout of a job (a one-bit picture and a list of path points); DXF and HPGL input; an update command the program never uses | `work/daja-dj6-vendor-software/`; `../Prototype/fabrication/laser/daja-dj6-study/DAJA_DJ6_STUDY.md` |
| AB5 | A test DXF for the program's path mode | 124 lines, 30.00 x 15.00 mm; read back with the program's own DXF library by the calls the program makes | `../Prototype/fabrication/laser/Laser_vector_test_30.0x15.0mm.dxf` |
| AB6 | The owner's own Gerber plots of 07:27 compared with a fresh plot of the saved board | Copper and outline the same line for line, except the date. The unsaved mark in his PCB editor is not a change of copper or outline | `../Prototype/gerbers/`; `work/prototype-p3/gerber-compare/` |
| AB7 | The maker's drive found rewritten at the moment it was plugged in; the laptop then looked at as an ordinary user | A worm's service (`u565589`) running, its files on the laptop since 2025-12-05; the program it put on the drive is identical to a file on the laptop. **Nothing removed or stopped** | `../Prototype/fabrication/laser/daja-dj6-study/USB_WORM_FOUND_ON_THIS_LAPTOP.md` |
| AB8 | "Making it" in the prototype's README rewritten for the owner's method, with the earlier advice corrected; this log, the error log, the ledger | - | `../Prototype/README.md`; `02_ERROR_LOG.md`; `MD Files/` |

Not done in stage AB: nothing was burned or etched; the laser's program was not run; no firmware was copied or
changed; the worm was not removed; the measuring firmware for the prototype and the paper's section on the
prototype stand as they were.
