---
title: Code Files / Claude Build
type: folder-readme
project: SHM-Capstone / Claude Build
status: firmware compiles as three builds and has never run on a board; simulator runs in a browser; the app (SPAN 0.2.0) runs on one phone with its simulated node, never with a real node
updated: 2026-11-29
tags: [shm-capstone, claude-build, firmware, simulator, android, code]
---

# Code Files / Claude Build

> ICM: L3 reference for vault stages `.obsidian-vault/11-claude-build-firmware/CONTEXT.md` and `12-claude-build-app-ai/CONTEXT.md`.  
> **Input**: the boards of `PCB Files/Claude Build/` (pins, scale, axis directions), the approved method of `Code Files/GPT Build/docs/APPROVED_METHOD.md`.  
> **Output**: firmware for the node, a simulator of the node for the PC, an Android companion app.

Software for the Claude Build board (`PCB Files/Claude Build`): three ADXL335 accelerometers read by three
ADS131M04 converters on an ESP32-S3-WROOM-1-N16R8. Written 2026-11-27 and 2026-11-28 by Claude (AI assistant) for
Jan Clyde Talosig, starting from the project's own GPT Build firmware.

**No board exists, and the firmware has never run on one.** It compiles for both boards and as a simulated
build. The simulator runs in a browser on the PC. The Android app was put on the owner's phone on 2026-11-28
and exercised there with its built-in simulated node (`android_app/docs/PHONE_TEST_LOG.md`); it has never
talked to a real node. For the firmware, everything below that sounds like behaviour is what the code is
written to do, not what was observed on a device.

| Folder | What it is | State |
| --- | --- | --- |
| `firmware/SHM_Claude/` | Arduino sketch for the ESP32-S3, version 0.4.0: converter driver, 3906.25 SPS acquisition filtered down to 100.16 SPS, records in one node frame, calibration against gravity, the GPT Build's session logic, storage and web dashboard, and a simulated front end for a module with no sensors | Compiles as three builds (JLCPCB, EPDC, simulated). `firmware/README.md` |
| `simulator/` | The node on the PC: a made-up vibration signal through the firmware's own filter and frequency rule, with the firmware's dashboard and the phone app running on top. Start it with `simulator/Start_Simulator.bat` | Checked by script in a browser without a window. `simulator/README.md` |
| `android_app/` | "SPAN" 0.2.0, an Android companion app: pin a bridge and clone its surroundings from OpenStreetMap, a free 3D view for placing the node, the session screen, records with an engineer's reading, the assistant VIBE, a guide in pictures, credits and legal pages. It runs a simulated node inside itself when no node answers | Runs on one phone (Infinix X6851B, Android 14). Not verified: a real node, a spoken "Hey VIBE", Android 15 and 16, a release build. `android_app/README.md`, `android_app/docs/PHONE_TEST_LOG.md` |
| `android_app/docs/ENGINEERING_INTERPRETATION.md` | What a bridge engineer does with a frequency, the formulas behind the app's "engineer's reading", and how far each source was checked | Method note; the paper's version 3 uses part of it |
| `android_app/docs/AI_PLAN.md` | What AI the app could carry, and how to train it by distillation as in the RAMS project | Proposal |
| `android_app/docs/AI_DATASETS.md` | Public data sets that could train or test those ideas | Leads from a web search; nothing downloaded |
| `android_app/docs/DESIGN_NOTES.md` | Interface references, performance budget, the problems to expect | Notes |
| `tools/` | `make_decimator.py` (designs the decimation filter), `build_simulator_assets.py` (copies the firmware's numbers and dashboard into the simulator), `check_calibration_logic.py` (tries the calibration rules on the PC), `build_firmware.ps1` (the three builds). `tools/README.md` | Run on 2026-11-27 and 2026-11-28 |
| `build/` | Compiler output of the three firmware builds, with each build's log. The files to flash are `build/<variant>/SHM_Claude.ino.bin` (application) and `SHM_Claude.ino.merged.bin` (the whole 16 MB flash image: writing it also wipes the recordings) | Can be deleted and made again; about 210 MB; left out of git by `.gitignore` |

How the parts meet: the node is its own Wi-Fi access point with a small web server. The app (or any browser)
talks to it at `http://192.168.4.1/`. The internet is needed once, to look the bridge up; after that the phone
and the node work alone. The simulator answers the same web routes on the PC, so the dashboard and the app can be
tried without a node.

What is not here: a trained model of any kind. The app's assistant is a set of written rules and notes, and says so
on its screen.

## Three ways to see it work before a board exists

| Way | Needs | What runs | Read |
| --- | --- | --- | --- |
| The simulator | this PC, Python 3 | a JavaScript copy of the method | `simulator/README.md` |
| The firmware's simulated build | a bare ESP32-S3-WROOM-1-N16R8 module and a USB cable | the compiled firmware with a made-up signal in place of the converters | `firmware/README.md`, "Simulated build" |
| The app's simulated node | an Android phone | the simulator's own three files, unchanged, inside the app | `android_app/README.md`, "Without the device" |

Each of them says on screen that it is simulated. None of them is a measurement.

## The hand-etched prototype: a configuration and a bring-up sketch, no measuring firmware

`firmware/SHM_Claude_Prototype/` (added 2026-11-29) holds the configuration of the prototype board at revision
P3 (`board_prototype.h`: pins, ADC channels, where each sensor points) and a sketch that checks a freshly
soldered board over USB. It compiles for the SuperMini (326,247 bytes) and has not run on a board.

The prototype board of `PCB Files/Claude Build/Prototype/` (an ESP32-S3 SuperMini and three GY-61 modules) cannot
run this firmware as it is: the session keeps 200,000 records of 32 bytes in PSRAM (6.4 MB; the SuperMini has
2 MB), the partition table is for 16 MB of flash (it has 4 MB), and the board has no ADS131M04. It needs a build
that reads the chip's own converter and analyses one 60 s window at a time. **That build is not written.**
