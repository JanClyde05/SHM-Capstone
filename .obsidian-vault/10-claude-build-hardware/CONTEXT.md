---
aliases: [Claude Build hardware, ADXL335 board]
tags: [claude-build, hardware, pcb, kicad, enclosure, icm-l2]
updated: 2026-11-29
---

# Claude Build — Hardware: Boards and Enclosure

> Stage 10 | ICM L2 Contract  
> **Input**: Owner's requirements; datasheets in `PCB Files/Claude Build/docs/datasheets/`; EPDC Annex A  
> **Output**: Two KiCad boards with fabrication files, one printable enclosure, a hand-etch prototype routed on one layer with its own enclosure, the numbers firmware depends on

**Nothing is built.** All figures are design values from schematic, layout, datasheets and simulation.

## Signal Chain (one of three identical channels)

```
ADXL335 (±3 g, ratiometric, ~327 mV/g at 3.27 V)
→ internal 32 kΩ + 100 nF C0G: one pole at ~54 Hz, 297.9 mV/g at the converter
→ ADS131M04 (24-bit, gain 1, ±1.2 V, 8.000 MHz shared clock, OSR 1024) = 3906.25 SPS, all 9 axes at the same instant
→ SPI → ESP32-S3 → 352-tap FIR, keep 1 in 39 → 100.16 SPS, 16-bit records, 8134.7 counts/g nominal
```

## Key Parts

| Ref | Part | Role |
|-----|------|------|
| U1 | ESP32-S3-WROOM-1-N16R8 | MCU, Wi-Fi AP, native USB |
| U2, U3, U4 | ADXL335BCPZ | Sensors A (lower lobe), B (right wing), C (left wing) |
| U5, U6, U7 | ADS131M04IPWR | One converter per sensor |
| U8 / U9 | AP2112K-3.3 | Digital 3.3 V / analog 3.3 V (behind 10 Ω) |
| U10, F1, J1 | USBLC6-2SC6, 0.75 A PTC, USB-C 16-pin | Port protection, fuse, power + programming |
| D1, D2, D3 | LEDs | PWR, STAT, ACT |
| SW1, SW2 | Buttons | RESET, BOOT |
| TP1–TP10 | Test pads | 5V, 3V3, 3VA, GND×2, SCK, MOSI, MISO, CLK, then **SYNC** (JLCPCB) or **DRDY** (EPDC). On EPDC the SPI pads are converter A's lines |

## Two Boards, Same Outline (79.5 × 50.45 mm, three lobes, 3× M3)

| | JLCPCB | EPDC |
|---|--------|------|
| Layers | 4 (front, GND plane, +3.3VA plane, back) | 2 |
| Schematic | rev C, 98 parts, shared SPI bus | rev D, 91 parts, one SPI port + clock + SYNC line per converter |
| Via | 0.6 / 0.3 mm, 239 | 1.0 / 0.4 mm, 162 |
| Narrowest track / gap | 0.20 / 0.16 mm | 0.26 / 0.24 mm (at the USB-C pads only) |
| DRC (KiCad 10.0.6, 2026-11-28) | 0 unconnected, 0 errors, 4 silk warnings, parity 0 | same |
| Parts on back | none | R42, R43 |
| Status | **build this first** | waits for EPDC |
| Board SHA-256 (first 8) | `4216190a` | `73db7217` |

## Firmware Pins

| Signal | JLCPCB | EPDC A / B / C |
|--------|--------|----------------|
| SCLK / MOSI / MISO | 13 / 11 / 12 | 13,11,12 / 41,39,40 / 16,7,15 |
| CS A / B / C | 21 / 2 / 48 | 21 / 42 / 17 |
| SYNC/RESET | 47 | 47 / 2 / 18 |
| 8 MHz clock | 10 | 10 / 38 / 6 |
| DRDY (converter A) | 14 | 14 |
| Self-test A / B / C | 38 / 1 / 8 | 9 / 48 / 8 |
| LED STAT / ACT | 40 / 39 | 4 / 1 |
| USB D− / D+ | 19 / 20 | 19 / 20 |

## Axes (board seen from the front, antenna up)

| Sensor | Chip +X | Chip +Y | Node X | Node Y |
|--------|---------|---------|--------|--------|
| A | right | up | +chip X | +chip Y |
| B | up | left | −chip Y | +chip X |
| C | down | right | +chip Y | −chip X |

+Z out of the front face on all three. **Node frame = sensor A's**: X right, Y toward antenna, Z out of the lid.
Source: ADXL335 datasheet fig. 23 + footprint rotations (90°, 180°, 0°). Arrows on back silkscreen and on the lid. **Not confirmed on hardware.**

## EPDC: Six Points It Must Accept

1. USB-C pads 0.26 mm wide, 0.24 mm apart (limits 0.30 / 0.254)
2. Data and CC tracks 0.26 mm beside those pads
3. Three 3.2 mm holes (drill list ends at 2.0 mm)
4. Two 0.65 mm locating holes (sizes rounded to 0.1 mm)
5. Two paste-plated vias carry the whole supply → solder a wire through
6. R42, R43 on the back (form has "Double-sided Mount")

Listed price for one assembled board, regular rate, parts not included: about ₱3,474 (my sum from the Citizen's Charter 2026).

## Enclosure

| Fact | Value |
|------|-------|
| Tool | FreeCAD 1.1.4, two Part Design bodies, spreadsheet `Params` (61 values) |
| Parts | Base + lid; second lid for the EPDC board's button/LED places |
| Size | 112.6 × 78.2 × 16.1 mm with ears |
| Fixing | 3× M3×14 through lid, board, base; 3 ears with 4.5 mm holes |
| Lid | Pin holes over RESET/BOOT, LED holes, sunk marks A B C +X +Y |
| Limit | **Open cable bay** under the left wing (USB plug passes 0.65 mm from the board edge) → not sealed |
| Checked | 0 mm³ interference with both boards' STEP models |
| Not done | Slicing, printing, stiffness |

## Prototype (one layer, etched by hand) — a test of the idea, not the instrument

| Fact | Value |
|------|-------|
| Parts | U1 ESP32-S3 SuperMini (4 MB flash, 2 MB PSRAM) on socket strips; M1–M3 GY-61 (ADXL335) soldered; JP1 picks the sensor supply VS: **since P3 a three-pad solder bridge on the copper side** (2-1 = 3.3 V safe, 2-3 = 5 V only if every GY-61 has its 662K regulator; never both); C1 10 µF; D1/D2 (legs on 5.08 mm) + R1/R2 1 k; TP1 VS, TP2 GND; 4× M3 |
| Nets (P3, 2026-11-29) | A: X,Y,Z = GPIO5,6,7 · B: 8,9,10 · C: 1,2,4 (all ADC1) · LED_STATUS 3 · LED_ACT 12 · free: TX, RX, 11, 13. As code: `Code Files/Claude Build/firmware/SHM_Claude_Prototype/board_prototype.h` |
| Footprints | `Proto_Etch.pretty`: pads 2.4 × 1.8 mm, 1.0 mm holes, named as the modules are printed |
| Rules | tracks ≥ 1.0 mm (1.2 default, 1.5 power), gaps ≥ 0.6 mm, copper side B.Cu, R1/R2 on it |
| State | **P3, 2026-11-29: routed.** Schematic ERC 0/0. Board 72 × 59 mm, a mirror-symmetric shield after the owner's sketch (A left wing, B right wing, C tail, USB-C at the top edge): 16 footprints, 62 track segments on B.Cu, ground pour, no wire bridge, all bends 45°. DRC 0 unconnected / 0 errors / 0 warnings, 0 differences against the schematic. Prints 1 : 1 in `Prototype/fabrication/` (copper **not mirrored** for toner transfer). The owner's own layout: `Prototype/archive/owner-layout-2026-11-29/` |
| Prototype enclosure | `3D Files/Claude Build/enclosure-prototype/`: shield-shaped base + lid, 78 × 65 × 31.5 mm (98 × 75 with three ears), four M3 × 30 clamp lid, board and base; five vent chevrons over the controller, five inlet slots in the tail wall, LED windows, USB window 13.5 × 9 mm. 0 mm³ overlap with the board's model. **Not printed.** Light-coloured PETG or ASA: sun on a black lid ≈ 3.8 W against ≈ 0.5 W of electronics (estimate) |
| 3D models | SuperMini: mesh downloaded from EasyEDA's public library (no licence stated) + a plain FreeCAD solid for STEP export. GY-61: FreeCAD stand-in |
| SuperMini size | 23.5 × 18 mm, 2 × 9 pins, rows 15.24 mm (LCSC footprint + the mesh; sellers print 22.5 mm). **Not measured** |
| Limits | 12-bit converter of the ESP32-S3: ≈ 2.3 mg per step, channels read one after another; estimate ≈ 1.7 mg rms (X, Y), 2.9 mg rms (Z) |
| How the owner makes it | Matte black paint, burned off by a DAJA DJ6 laser where copper has to go, then ferric chloride. So the picture is a **negative, flipped**: `PCB Files/Claude Build/Prototype/fabrication/laser/` (one point per 0.05 mm, 72 × 59 mm, a test coupon, a test DXF). **Not burned** |
| The DAJA DJ6 | Its own binary language at 921,600 baud, not GRBL · area 80 × 75 mm, step 0.05 mm (its own report) · its maker's Windows program reads DXF and follows paths · firmware not copied, not changed, no change advised. Studied without sending it anything |
| Retired | First version (DevKitC-1, routed by the assistant): `Prototype/archive/devkitc-routed-draft/` |

## Read Next (L3)

| Need | File |
|------|------|
| How the circuit works, per datasheet | `PCB Files/Claude Build/docs/05_SCHEMATIC_DESIGN_SUMMARY.md` |
| JLCPCB layout, silkscreen, ordering checks | `PCB Files/Claude Build/docs/09_PCB_LAYOUT_JLCPCB.md` |
| EPDC: limits, fixes, message, form, prices | `PCB Files/Claude Build/docs/10_EPDC_VARIANT_STATUS.md` |
| Pins, axes, nets, BOM, what to buy | `PCB Files/Claude Build/docs/04_PINMAP_AND_BOM.md` |
| Simulations S1–S7 | `PCB Files/Claude Build/docs/06_SIMULATIONS_AND_CALCULATIONS.md` |
| Enclosure parameters, printing | `3D Files/Claude Build/enclosure/README.md` |
| Prototype: what changed from the owner's sketch, pin map, solder bridge, how to make it, checks | `PCB Files/Claude Build/Prototype/README.md` |
| Prototype enclosure: features, heat estimate, printing | `3D Files/Claude Build/enclosure-prototype/README.md` |
| Module models and where the downloaded one came from | `3D Files/Claude Build/prototype-modules/README.md` |
| The laser: its frame, its commands, what its maker's program takes in | `PCB Files/Claude Build/Prototype/fabrication/laser/daja-dj6-study/DAJA_DJ6_STUDY.md` |
| **A USB worm running on the owner's laptop** (found 2026-11-29, not removed) | `PCB Files/Claude Build/Prototype/fabrication/laser/daja-dj6-study/USB_WORM_FOUND_ON_THIS_LAPTOP.md` |

## Not Verified

EPDC's acceptance · JLCPCB limits first-hand · owner's parts vs footprints · a real USB-C cable in the bay · anything on a built board · the prototype's modules against their footprints · the direction of the GY-61's axes · radio range with the antenna 2.4 mm from sensor C · the prototype enclosure in a slicer or printed · the licence of the downloaded SuperMini mesh · the laser's line width in the owner's paint and whether 0.7 mm gaps survive (test coupon not burned) · the laser program's path mode (test DXF not burned).

## Links

- [[09-claude-build-overview/CONTEXT|09 Overview]] — state and load rules
- [[11-claude-build-firmware/CONTEXT|11 Firmware + Simulator]] — what drives these pins
- [[14-claude-build-graphs/CONTEXT|14 Graphs]] — signal chain and file maps
- [[SCHEMATIC_AESTHETIC_STANDARD]] — the vault's schematic drawing standard
