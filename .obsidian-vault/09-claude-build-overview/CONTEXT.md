---
aliases: [Claude Build, Claude Build overview]
tags: [claude-build, overview, icm-l2]
updated: 2026-11-29
---

# Claude Build — Overview and State

> Stage 09 | ICM L2 Contract  
> **Input**: None (entry point for everything named "Claude Build")  
> **Output**: What exists, how far each part was checked, which stage to load next

## What It Is

The third hardware and software line of the capstone, made 2026-11-27/28 by Claude (AI assistant) with the owner.
Stages 01–05 and 07 of this vault describe the **first** build (3× MPU6050, live heatmap). The **GPT Build**
(`Code Files/GPT Build/`, `PCB Files/GPT Build - PCB/`, 3× MPU-6050) is what the defended paper describes; its
records are in `MD Files/`. Stages 09–14 describe this one.

**One node** = ESP32-S3-WROOM-1-N16R8 + 3× ADXL335 (analog accelerometers) + 3× ADS131M04 (24-bit converters, one clock) + USB-C.
**Purpose**: record roadway-deck vibration of Buntun Bridge and report dominant frequencies per ten-minute session. Screening indicator only: **never damage diagnosis**.

## State (2026-11-28, night) — nothing is built, nothing is measured

| Part | How far | Where |
|------|---------|-------|
| JLCPCB board, 4 layers | Complete in CAD: DRC 0 errors, parity 0; fabrication files | `PCB Files/Claude Build/JLCPCB/` |
| EPDC board, 2 layers | Complete in CAD; **6 points need EPDC's yes** | `PCB Files/Claude Build/EPDC/` |
| Enclosure | FreeCAD model, interference-checked; not sliced, not printed | `3D Files/Claude Build/enclosure/` |
| Firmware 0.4.0 | Compiles as 3 builds; never run | `Code Files/Claude Build/firmware/` |
| Simulator | Runs in a browser; script-checked; not the compiled firmware | `Code Files/Claude Build/simulator/` |
| Prototype, 1 layer, hand-etched | ESP32-S3 SuperMini + 3× GY-61. **P3 (2026-11-29): routed** on the owner's shield shape made symmetric, 72 × 59 mm, ground pour, no wire bridge; ERC 0/0, DRC 0/0/0. Prints for etching, an enclosure (not printed), a configuration header and a bring-up sketch (compiles, not run). No measuring firmware for it. Nothing built | `PCB Files/Claude Build/Prototype/`, `3D Files/Claude Build/enclosure-prototype/`, `Code Files/Claude Build/firmware/SHM_Claude_Prototype/` |
| Android app "SPAN" 0.2.0 | **Runs on one phone** (Android 14) with its simulated node: map clone, free 3D view, session, records, VIBE. Never with a real node | `Code Files/Claude Build/android_app/` |
| Paper v3 (ADXL335 + simulation + CAD) | 96 pages; 7 new subsections **not defended**; title still says "MEMS IMUs" | `Documents/The Real Research Paper/Claude Paper/` |
| DPWH letters | Drafts with blanks; nothing sent | `Documents/Letters/DPWH Bridge Access Request/` |

## Verification Ladder (use these words, do not upgrade them)

`designed` → `checked in CAD` (ERC/DRC, interference) → `compiles` → `simulated` → **built** → **measured** → **validated in the field**.
Everything here stops at "simulated". A clean rule check, a compile and a simulation are not measurements.
The app running on a phone with a made-up signal is "simulated" too: it shows the app works, not the node.

## Owner's Decisions On Record

| Date | Decision |
|------|----------|
| 2026-11-27 | ESP32-S3-WROOM-1-N16R8, 3× ADXL335, USB-C for power and programming, no USB-serial chip, test pads, LEDs, no programming header |
| 2026-11-27 | Two boards in separate folders: JLCPCB and EPDC; project name "Claude Build"; symmetric outline |
| 2026-11-28 | Go on with the ADXL335 although the defended paper has the MPU-6050 |
| 2026-11-28 | App: Android only, internet only for the bridge lookup, AI trained by distillation as in RAMS |
| 2026-11-28 | App: free 3D view, map clone of the bridge, works without the device, assistant named VIBE ("Hey VIBE"), credits with the owner's and the school's logos, instructions in pictures |
| 2026-11-28 | A second board for a quick concept test: bought modules, one copper layer etched by hand, tracks ≥ 1 mm, no 90° corners, ground pour. **The owner lays it out himself**; SuperMini instead of the WROOM-1 |
| 2026-11-28 | Paper: add the design simulations, all CAD, and what engineers do with a frequency |

## Waiting For The Owner

1. Title change to "MEMS Accelerometers"? (adviser, panel)
2. EPDC's answer to 7 questions → which board gets built
3. Names of DPWH officials, dates, letterhead for the letters
4. USB-C receptacle, buttons, LEDs on hand vs footprints (1:1 print)
5. JLCPCB limits read on its own pages before ordering
6. Paper v3's additions and the app's place in the objectives → adviser (`FLAGS_AND_CHANGES.md` V3-1, V3-2)
7. Prototype: is the module an ESP32-**S3** SuperMini (2 × 9 pins)? Measure it and a GY-61; a GY-61 model from GrabCAD
8. App: say "Hey VIBE" to the phone; privacy-policy address and e-mail; permission for the school seals; adviser's credit

## Load Rules

| Question | Load |
|----------|------|
| Circuit, boards, pins, axes, enclosure | [[10-claude-build-hardware/CONTEXT\|10 Hardware]] |
| Firmware, sampling, calibration, simulator | [[11-claude-build-firmware/CONTEXT\|11 Firmware + Simulator]] |
| App, AI ideas, data sets | [[12-claude-build-app-ai/CONTEXT\|12 App + AI]] |
| Paper, letters, logs, ledgers | [[13-claude-build-documents/CONTEXT\|13 Documents]] |
| Pictures of how it hangs together | [[14-claude-build-graphs/CONTEXT\|14 Graphs]] |

Each folder of the Claude Build has a `README.md` (ICM L3). The stage notes point at them; load a README only when the stage note is not enough.

## Links

- [[CLAUDE]] — root router
- [[10-claude-build-hardware/CONTEXT|10 Hardware]] · [[11-claude-build-firmware/CONTEXT|11 Firmware + Simulator]] · [[12-claude-build-app-ai/CONTEXT|12 App + AI]] · [[13-claude-build-documents/CONTEXT|13 Documents]] · [[14-claude-build-graphs/CONTEXT|14 Graphs]]
- [[05-hardware]] — the earlier MPU6050 hardware (not this build)
