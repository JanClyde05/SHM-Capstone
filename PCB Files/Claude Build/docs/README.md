---
title: Claude Build - PCB documents index
type: folder-index
project: SHM-Capstone / Claude Build
status: current on 2026-11-28
updated: 2026-11-28
tags: [shm-capstone, claude-build, pcb, documentation, index]
---

# Documents of the Claude Build boards

> ICM: L3 reference of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: the design work in `../JLCPCB/`, `../EPDC/`, `../tools/`.  
> **Output**: what was decided, what was checked, what went wrong, what is still open.

Read in this order if new to the project: 05, 09, 10, 04. The others are records.

| File | What it answers | Kind |
| --- | --- | --- |
| `01_DESIGN_LOG.md` | Why a converter per accelerometer, why these values, what changed in revisions B and C | decisions |
| `02_ERROR_LOG.md` | What went wrong and what fixed it, E-01 to E-63 | record |
| `03_RESEARCH_LEDGER.md` | Which documents were read first-hand, what came from a web search, which gaps are open (U-01 onward) | evidence |
| `04_PINMAP_AND_BOM.md` | Pins for the firmware on both boards, which way the sensors point, the node frame, nets, test pads, parts list, what to buy | reference |
| `05_SCHEMATIC_DESIGN_SUMMARY.md` | How the circuit works, what each datasheet asks for, why it finds a bridge's frequencies | explanation |
| `06_SIMULATIONS_AND_CALCULATIONS.md` | The seven simulations with graphs, the calculations | results |
| `07_ACTIVITY_LOG.md` | Everything that was done, in order, with the state at the top | record |
| `08_HOW_TO_RUN_THE_SIMULATIONS.md` | How the simulations were made, how to repeat them, how to write one, the simulator program | method |
| `09_PCB_LAYOUT_JLCPCB.md` | The four-layer board: outline, layers, routing, silkscreen, checks, what to confirm before ordering | reference |
| `10_EPDC_VARIANT_STATUS.md` | The two-layer board: EPDC's limits, how it was finished, the six points EPDC has to accept, the message to send | reference |

| Folder | What is in it |
| --- | --- |
| `figures/` | Pictures used by the documents: both boards (`jlcpcb_*.png`, `epdc_*.png`), the schematic (`schematic_rev_C_*.png`), the simulations (`s1_*.png` to `s7_*.png`), the ADXL335 axis figures. `figures/archive/` holds pictures of earlier states |
| `simulations/` | Netlists (`*.cir`), curves (`*.csv`) and results (`*.json`) of the simulations; `standalone/` holds versions that run in ngspice without KiCad |
| `datasheets/` | The nine datasheets and guides that were read: ADXL335, ADS131M04, ESP32-S3-WROOM-1, the ESP32-S3 hardware design guidelines, AP2112, AP7361C, LP5907, RT9013, USB4105 |
| `archive/` | `single_project_stage/` (the project before it was split into two boards), `04_PINMAP_AND_BOM_revA.md`, `10_EPDC_VARIANT_STATUS_work_in_progress.md` (the morning of 2026-11-28) |

Words used in these documents: **verified** means read from a file, a datasheet page or a tool's own report on the
date given; **reported** means a web search said so and the page itself was not read; **not verified** means nobody
has checked. A simulation, a clean rules check and a successful compile are none of them a measurement.
