---
title: Code Files / Claude Build - tools
type: folder-readme
project: SHM-Capstone / Claude Build
status: four scripts
updated: 2026-11-28
tags: [shm-capstone, claude-build, tools, python, powershell]
---

# Tools of the code folder

> ICM: L3 reference of vault stage `.obsidian-vault/11-claude-build-firmware/CONTEXT.md`.  
> **Input**: the firmware's source, the PCB folder's simulation results.  
> **Output**: generated files that must not be edited by hand.

| Script | What it does | Run |
| --- | --- | --- |
| `make_decimator.py` | Designs the firmware's 352-tap decimation filter and writes `../firmware/SHM_Claude/decimator_coeffs.h` and `decimator_facts.json` (pass band, stop band, delay). Needs numpy and scipy | `python tools/make_decimator.py`; run on 2026-11-27 |
| `decimator_facts.json` | The filter's measured figures from that run | - |
| `build_simulator_assets.py` | Reads the filter taps, rates, scale, axis map and signal model out of the firmware's source into `../simulator/generated/firmware.js`; copies the circuit simulation results into `generated/circuits.js`; cuts the node's dashboard out of `ui_assets.h` into `generated/node_dashboard/`. Standard library only | `python tools/build_simulator_assets.py` after any change to the firmware |
| `check_calibration_logic.py` | The rules of the firmware's `CAL POSE` and `CAL SOLVE`, written again in Python and run on nine cases: a right calibration, swapped positions, a wrong sign in the axis map, a wrong chip output, an axis reversed for all three sensors, a sensor with offsets near the data sheet's limits; three of them also with `FORCE`. Checks the rules, not the compiled firmware. Standard library only | `python tools/check_calibration_logic.py`; 9 of 9 on 2026-11-28 |
| `build_firmware.ps1` | Builds the three firmware variants one after the other with the arduino-cli that ships inside Arduino IDE 2, into `../build/jlcpcb`, `epdc` and `simulated`, with a log for each and `../build/build-summary.txt` | `powershell -ExecutionPolicy Bypass -File tools/build_firmware.ps1` |

Paths are given from `Code Files/Claude Build/`.
