---
title: Claude Build JLCPCB - four-layer board
type: folder-readme
project: SHM-Capstone / Claude Build
status: complete in CAD; manufacturing files exported; not built
updated: 2026-11-28
tags: [shm-capstone, claude-build, pcb, kicad, jlcpcb]
---

# JLCPCB variant (four layers)

> ICM: L4 working artifacts of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: schematic revision C, JLCPCB's limits (reported by a web search, not read first-hand).  
> **Output**: `fabrication/` for the manufacturer.

The board to build first. Full description: `../docs/09_PCB_LAYOUT_JLCPCB.md`.

| Fact | Value |
| --- | --- |
| Schematic | revision C, 98 parts (85 to solder, 10 test pads, 3 mounting holes); ERC 0 errors, 0 warnings |
| Board | 79.5 × 50.45 mm, 4 layers (front, ground plane, +3.3VA plane, back), 1066 track segments, 239 vias of 0.6 mm with a 0.3 mm hole |
| Check (KiCad 10.0.6, 2026-11-28 16:34, with the board-against-schematic option) | 0 unconnected, 0 errors, 4 silkscreen warnings, 0 differences against the schematic |
| Board file SHA-256 | `4216190a819f799327edc127106be5bd0f3fde484f64a4f18ec9262ed75ccfb0` |
| Schematic file SHA-256 | `e951cee2608b4b90841e4718374a23cddbd273ce3d4281dabd618bb297fbd629` |

| Here | What it is |
| --- | --- |
| `Claude Build JLCPCB.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | the KiCad 10 project: open the `.kicad_pro` |
| `Claude Build JLCPCB.kicad_dru` | the design rules, also kept inside the `.kicad_pro` |
| `Claude Build JLCPCB.net` | netlist exported from the schematic; the board was built from it |
| `sym-lib-table`, `fp-lib-table` | point at `../libs/` |
| `fabrication/Claude Build JLCPCB-gerbers.zip` | **what to upload**: eleven Gerber layers, plated and unplated drill files, drill maps, job file (the same files unpacked are in `fabrication/gerbers/`) |
| `fabrication/bom.csv`, `positions.csv` | parts list (26 lines) and placement file (85 parts) in JLCPCB's column names. No rotation correction is applied |
| `fabrication/assembly-drawing-front.pdf`, `schematic.pdf` | for assembly by hand |
| `fabrication/design-rules-check.json`, `reports/drc.json` | the final check |
| `reports/erc.json`, `physics.json`, `drc-1.json` to `drc-3.json`, `drc-before-label-fix.json` | schematic check, track resistances and decoupling distances, earlier checks |
| `previews/final-front.svg`, `final-back.svg`, `final-assembly-front.svg` | drawings of the board as it is; `all-copper.svg`, `inner1-ground.svg`, `inner2-3v3a.svg` (copper, unchanged since); `earlier/` holds drawings from before the silkscreen update |
| `vector-drafts/` | working copies from each layout stage, the placement table, the router's state. Needed only to repeat a stage |
| `~*.lck` | lock files KiCad makes while the project is open |

Before ordering: `../README.md`, "Before ordering".
