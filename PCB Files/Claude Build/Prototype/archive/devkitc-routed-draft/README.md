---
title: Retired draft - prototype for an ESP32-S3-DevKitC-1, routed by the assistant
type: archive-readme
project: SHM-Capstone / Claude Build
status: retired, unfinished, not for etching
updated: 2026-11-28
tags: [shm-capstone, claude-build, pcb, kicad, prototype, archive, devkitc]
---

# Retired draft: the prototype for a DevKitC-1, routed

> ICM: L3 reference of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: the owner's first request for a hand-etched prototype (2026-11-28).  
> **Output**: nothing to build. Kept so the record of what was tried is whole.

This is the first version of the hand-etched prototype. It carried an ESP32-S3-DevKitC-1 on socket strips and
three GY-61 modules, and I had laid its tracks myself. On 2026-11-28 the owner (1) asked for no 90 degree
corners and a ground pour, (2) then took the layout over ("stop designing the PCB, let me do it. just place the
components"), and (3) asked for an ESP32-S3 SuperMini instead of the larger board. The project in the folder
above replaced it. **Do not etch this one.**

## What state it was in when it stopped

Read from the files on 2026-11-28, not from memory.

| | |
| --- | --- |
| Board | 100 x 70 mm, 21 footprints, 64 track pieces on B.Cu (1.2 and 1.5 mm wide), a GND zone on B.Cu, filled |
| Connections | 0 left open |
| KiCad's check (20:13) | **7 errors**: 4 clearance (the two LED footprints had 0.54 mm between their pads where the Power class asks 0.6 mm), 2 overlapping courtyards (J3 with C1, TP1 with M1), 1 hole inside a courtyard (TP1 inside M1's). 4 silkscreen warnings. 25 warnings about text fields and BOM flags against the schematic |
| The owner's two rules | The ground pour was in. Of 34 bends, 5 were still square: the rework had started and was not finished |
| 3D models | None on the module footprints |
| Sensor supply | VS straight from 5 V, a 100 uF capacitor on it. The current project has a jumper (3.3 V or 5 V) and 10 uF |

What the current project took from it: the pad sizes for etching by hand (2.4 x 1.8 mm, 1.0 mm holes), the
design rules (1.0 mm tracks or wider, 0.6 mm gaps), R1 and R2 on the copper side, and the LED footprint with
its pad gap corrected to 0.74 mm.

## Files

| File | What it is |
| --- | --- |
| `Claude Build Prototype DevKitC.kicad_pro` | The project file as it was |
| `Claude Build Prototype DevKitC.kicad_sch` | The schematic for the DevKitC-1 |
| `Claude Build Prototype DevKitC.kicad_pcb` | The routed board (SHA-256 starts `2275c6156153af3e`). Its footprints are stored inside the board file |
| `Claude Build Prototype DevKitC.net` | Its netlist |
| `Claude Build Prototype DevKitC-drc.json` | KiCad's check of 20:13, the source of the table above |
| `Proto_Etch_DevKitC.pretty/`, `fp-lib-table` | The footprints that only this version used (socket strips for the DevKitC-1, wire pads, the first GY-61 footprint) |

To open it: `Claude Build Prototype DevKitC.kicad_pro` in KiCad 10. Nothing here is linked from the current
project.
