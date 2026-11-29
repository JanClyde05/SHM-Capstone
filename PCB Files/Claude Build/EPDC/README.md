---
title: Claude Build EPDC - two-layer board
type: folder-readme
project: SHM-Capstone / Claude Build
status: complete in CAD; six points need EPDC's acceptance; not built
updated: 2026-11-28
tags: [shm-capstone, claude-build, pcb, kicad, epdc, dost-asti]
---

# EPDC variant (two layers)

> ICM: L4 working artifacts of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: schematic revision D, Annex A of EPDC-MAN-PM-001 rev 02 (read first-hand).  
> **Output**: `fabrication/`, and the list of what EPDC has to accept.

The same circuit laid out for DOST-ASTI EPDC's two-layer process. Full description, with the message to send to
EPDC: `../docs/10_EPDC_VARIANT_STATUS.md`. **Do not order before EPDC has answered.**

| Fact | Value |
| --- | --- |
| Schematic | revision D, 91 parts (78 to solder, 10 test pads, 3 mounting holes): one SPI port, clock line and SYNC/RESET line per converter; ERC 0 errors, 0 warnings |
| Board | 79.5 × 50.45 mm, 2 layers, 1037 track segments, 162 vias of 1.0 mm with a 0.4 mm hole; R42 and R43 on the back |
| Check (KiCad 10.0.6, 2026-11-28 16:33, with the board-against-schematic option) | 0 unconnected, 0 errors, 4 silkscreen warnings, 0 differences against the schematic |
| Below EPDC's limits | the USB-C receptacle's pads and the tracks beside them: 0.26 mm wide, 0.24 mm apart (limits 0.30 and 0.254 mm) |
| Outside Annex A | three 3.2 mm holes, two 0.65 mm holes, two paste-plated vias in the supply path, two parts on the back |
| Board file SHA-256 | `73db72179e4904ff7fce7d6c290003680dcce318a5c3f051032f5f75bb8a0b58` |
| Schematic file SHA-256 | `6057bc04232806874a230cfef06d81dac7e36645c291f302537c0fe3f1d133e9` |

| Here | What it is |
| --- | --- |
| `Claude Build EPDC.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | the KiCad 10 project: open the `.kicad_pro` |
| `Claude Build EPDC.kicad_dru` | EPDC's limits as design rules, also kept inside the `.kicad_pro` |
| `Claude Build EPDC.net` | netlist exported from the schematic |
| `fabrication/Claude Build EPDC-gerbers.zip` | nine Gerber layers (RS-274X), plated and unplated drill files, drill maps, job file (unpacked in `fabrication/gerbers/`) |
| `fabrication/bom.csv`, `positions.csv` | parts list (26 lines) and KiCad's placement file (78 parts; R42 and R43 marked `bottom`) |
| `fabrication/below-epdc-limits.json` | what is under the limits and what to ask, as data |
| `fabrication/assembly-drawing-front.pdf`, `schematic.pdf` | for assembly |
| `fabrication/design-rules-check.json`, `reports/drc.json` | the final check |
| `reports/status.json` | the state as data; `status-work-in-progress.json` and `drc-*.json` are the earlier states |
| `previews/final-front.svg`, `final-back.svg`, `final-assembly-front.svg` | drawings of the board as it is; `earlier/` holds the work-in-progress drawings |
| `vector-drafts/` | working copies from each layout stage, the placement table, the router's state, the copper read-out |

The firmware for this board is built with `SHM_BOARD_EPDC` (`Code Files/Claude Build/firmware/README.md`).
