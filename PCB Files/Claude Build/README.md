---
title: Claude Build - bridge vibration node (PCB folder)
type: folder-readme
project: SHM-Capstone / Claude Build
status: both boards complete in CAD; the hand-etched prototype routed on one layer and checked (revision P3); nothing built or measured
updated: 2026-11-29
tags: [shm-capstone, claude-build, pcb, kicad, adxl335, ads131m04, esp32-s3]
---

# Claude Build - bridge vibration node

> ICM: L3 reference for vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: the owner's requirements (ESP32-S3-WROOM-1-N16R8, three ADXL335, USB-C only, test pads, LEDs, the GPT build's outline).  
> **Output**: two KiCad projects with manufacturing files (`JLCPCB/`, `EPDC/`), the documents in `docs/`, the scripts in `tools/`.

ESP32-S3-WROOM-1-N16R8, three ADXL335 analog accelerometers, three 24-bit ADS131M04 converters on one clock, one
USB-C port for power and programming. Started 2026-11-27, last worked on 2026-11-28. Author of the design files and
documents in this folder: Claude (AI assistant), working through Vector and KiCad 10.0.6 for Jan Clyde Talosig.

**Nothing in this folder has been built or measured.** The checks named below are KiCad's electrical and design
rules checks, simulations and calculations. They are not validation of hardware.

## Status

| Part | State |
| --- | --- |
| `JLCPCB/` four-layer board | **Complete in CAD.** Schematic revision C: ERC 0 errors, 0 warnings. Board: 0 unconnected, 0 errors, 4 silkscreen warnings, 0 differences against the schematic. Manufacturing files exported 2026-11-28 |
| `EPDC/` two-layer board | **Complete in CAD, waiting for EPDC's answer.** Schematic revision D: ERC 0 / 0. Board: the same check result. Manufacturing files exported. Two features are below EPDC's printed limits and four more are outside what its Annex A lists: `docs/10_EPDC_VARIANT_STATUS.md` |
| `Prototype/` hand-etched module board | **Routed and checked, revision P3 (2026-11-29).** An ESP32-S3 SuperMini and three GY-61 (ADXL335) modules on one copper layer etched by hand, in a mirror-symmetric shield outline of 72 x 59 mm that follows the owner's sketch. Schematic P3: ERC 0 / 0. Board: 16 footprints, 62 track segments, a ground pour, no wire bridge; design rules check 0 unconnected, 0 errors, 0 warnings; 0 differences against the schematic. Prints for etching in `Prototype/fabrication/`. It tests the method, not the instrument. It has its own configuration and a bring-up sketch; its measuring firmware is not written: `Prototype/README.md` |
| Silkscreen | Function labels at every test pad, LED, button and the USB-C port; A, B, C at the sensors; on the back each sensor's +X and +Y arrows |
| Simulations | Seven, with graphs, repeatable from scripts; and a simulator program to watch (`docs/08_HOW_TO_RUN_THE_SIMULATIONS.md`, section 7) |
| Enclosure | A printable two-part case, modelled in FreeCAD: `3D Files/Claude Build/enclosure/` |
| Firmware, simulator, phone app | `Code Files/Claude Build/`. The firmware compiles and has never run on hardware. The phone app (SPAN 0.2.0) was run on one phone on 2026-11-28 with its built-in simulated node, never with a real one: `Code Files/Claude Build/android_app/docs/PHONE_TEST_LOG.md` |

Recommendation: build the first hardware on the JLCPCB board. The EPDC board can follow if EPDC accepts the six
points.

![JLCPCB board, front](docs/figures/jlcpcb_render_3d_top.png)

![EPDC board, front](docs/figures/epdc_render_3d_top.png)

## Start here

| To learn | Read |
| --- | --- |
| What the circuit is, how it works, what each datasheet asks for, why it finds a bridge's frequencies | `docs/05_SCHEMATIC_DESIGN_SUMMARY.md` |
| The JLCPCB board: layers, routing, silkscreen, checks, what to confirm before ordering | `docs/09_PCB_LAYOUT_JLCPCB.md` |
| The EPDC board: limits, how it was finished, what EPDC has to accept, the message to send | `docs/10_EPDC_VARIANT_STATUS.md` |
| Pins for firmware (both boards), which way the sensors point, nets, parts list, what to buy | `docs/04_PINMAP_AND_BOM.md` |
| Every simulation and calculation, with graphs | `docs/06_SIMULATIONS_AND_CALCULATIONS.md` |
| How the simulations were made, how to run or write one, the simulator program | `docs/08_HOW_TO_RUN_THE_SIMULATIONS.md` |
| Everything that was done, in order | `docs/07_ACTIVITY_LOG.md` |
| What went wrong and what fixed it (E-01 to E-72) | `docs/02_ERROR_LOG.md` |
| The hand-etched prototype: parts, pin map, the supply jumper, what to check on the real modules, what it can show | `Prototype/README.md` |
| What was read first-hand and what was only reported | `docs/03_RESEARCH_LEDGER.md` |
| The first design decisions | `docs/01_DESIGN_LOG.md` |

## Folders

Each folder has its own `README.md`.

| Folder | What is in it |
| --- | --- |
| `JLCPCB/` | KiCad project `Claude Build JLCPCB` (schematic revision C, four-layer board), `fabrication/` (Gerbers and drill files, zip, parts list, placement file, assembly drawing, schematic PDF), `reports/` (ERC, DRC, physics), `previews/`, `vector-drafts/` (working copies) |
| `EPDC/` | KiCad project `Claude Build EPDC` (schematic revision D, two-layer board), with the same sub-folders |
| `Prototype/` | KiCad project `Claude Build Prototype` (schematic and board at revision P3, routed), its own symbol and footprint libraries (`Proto_Modules.kicad_sym`, `Proto_Etch.pretty/`), the module models (`Proto_Etch.3dshapes/`), `fabrication/` (the prints at 1 : 1), `renders/`, `vector-drafts/`, `archive/owner-layout-2026-11-29/` (the owner's own outline and placement) and `archive/devkitc-routed-draft/` (the retired first version) |
| `libs/` | `SHM_Claude.kicad_sym` (the ADXL335 symbol) and `SHM_Claude.pretty/` (module without the 0.2 mm vias, TSSOP-20 with 0.38 mm pads, USB-C with 1.0 mm slots). Both projects use them through their `sym-lib-table` and `fp-lib-table` |
| `tools/` | The scripts everything was made with |
| `docs/` | The documents above; `figures/`, `simulations/`, `datasheets/`; `archive/` holds the files from before the split into two projects and the morning version of document 10 |

Outside this folder, same project name: `Code Files/Claude Build/` (firmware, simulator, phone app),
`3D Files/Claude Build/enclosure/` (the case), `3D Files/Claude Build/prototype-modules/` (the prototype's module
models), `Documents/The Real Research Paper/Claude Paper/` (the paper),
`Documents/Letters/DPWH Bridge Access Request/` (the request letters).

## Opening it

Open `JLCPCB/Claude Build JLCPCB.kicad_pro`, `EPDC/Claude Build EPDC.kicad_pro` or
`Prototype/Claude Build Prototype.kicad_pro` in KiCad 10. What follows is for the first two. In the PCB editor,
Inspect, Design Rules Checker, with "Test for parity between PCB and schematic" ticked, should show 0 errors and
the 4 silkscreen warnings named in `docs/09` and `docs/10`. Each project keeps its rules in the `.kicad_pro` and
again in the `.kicad_dru` beside it.

## Before ordering

The JLCPCB board:

1. JLCPCB's limits and four-layer stack-up on their own pages (the limits used here came from a web search).
2. If they assemble it: check the rotation of every polarised part in their placement preview. No rotation
   correction is applied in `positions.csv`.
3. The parts on hand against the footprints: the USB-C receptacle above all (the footprint is for a 16-pin part
   with shell legs at ±4.32 mm), the buttons, the LEDs.
4. A real USB-C cable against a 1 : 1 print of the outline: the plug's moulding passes the left wing with about
   0.6 mm to spare by calculation.
5. The parts to buy and the open evidence gaps: `docs/04_PINMAP_AND_BOM.md`, `docs/03_RESEARCH_LEDGER.md`.

The EPDC board: EPDC's written answer to the seven questions in `docs/10_EPDC_VARIANT_STATUS.md`, section 8.
Then points 3 to 5 above.

## What this is, against the rest of the project

On 2026-11-28 the owner decided to continue with this ADXL335 design. The paper that was defended describes three
MPU-6050 sensors; `Documents/The Real Research Paper/Claude Paper/SHM_Research_Claude_Revision_v2_ADXL335.docx`
describes this hardware and lists every changed paragraph. `PCB Files/GPT Build - PCB` (three MPU-6050) is not
touched by anything here.
