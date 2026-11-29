---
title: Claude Build - KiCad libraries
type: folder-readme
project: SHM-Capstone / Claude Build
status: in use by both projects
updated: 2026-11-28
tags: [shm-capstone, claude-build, kicad, library]
---

# Project libraries

> ICM: L3 reference of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: KiCad 10's own libraries and the datasheets in `../docs/datasheets/`.  
> **Output**: one symbol and three footprints that both projects use.

Both projects reach this folder through their own `sym-lib-table` and `fp-lib-table` under the nickname
`SHM_Claude`. Everything else comes from KiCad's standard libraries.

| File | What it is | Why it exists |
| --- | --- | --- |
| `SHM_Claude.kicad_sym` | symbol `ADXL335` (16 pins and the exposed pad) | KiCad 10 has no ADXL335 symbol |
| `SHM_Claude.pretty/ESP32-S3-WROOM-1_NoVias.kicad_mod` | KiCad's module footprint without the twelve 0.2 mm vias in its ground pad | EPDC's smallest hole is 0.4 mm (error log E-19) |
| `SHM_Claude.pretty/TSSOP-20_4.4x6.5mm_P0.65mm_Pad0.38.kicad_mod` | TSSOP-20 with 0.38 mm pads, 0.27 mm apart | KiCad's 0.40 mm pads leave 0.25 mm, just under EPDC's 0.254 mm (E-20) |
| `SHM_Claude.pretty/USB_C_Receptacle_16P_USB2_14Pad_Slot1.0mm.kicad_mod` | 16-pin USB-C receptacle: 0.26 mm contact pads 0.24 mm apart, longer pads, 1.0 mm shell slots, no pads for the two unused SBU contacts | EPDC asks for 1.0 mm slots; the owner's part is a generic 16-pin receptacle (E-21) |

Not verified: none of the three footprints was compared with a physical part. The USB-C receptacle on hand has to
be laid on a 1 : 1 print before any board is ordered (`../docs/04_PINMAP_AND_BOM.md`, "To check before ordering
boards").
