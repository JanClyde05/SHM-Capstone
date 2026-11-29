---
title: SHM_Claude_Prototype - configuration and bring-up sketch for the hand-etched prototype
type: folder-readme
project: SHM-Capstone / Claude Build
status: compiles for the ESP32-S3 SuperMini; not run on hardware; not the measuring firmware
updated: 2026-11-29
tags: [shm-capstone, claude-build, firmware, esp32-s3-supermini, gy-61, adxl335, prototype]
---

# SHM_Claude_Prototype

> ICM: L3 reference of vault stage `.obsidian-vault/11-claude-build-firmware/CONTEXT.md`.  
> **Input**: the prototype board, revision P3 (`PCB Files/Claude Build/Prototype/`).  
> **Output**: `board_prototype.h`, the board's configuration, and `SHM_Claude_Prototype.ino`, a sketch that checks
> a freshly soldered board.

The prototype has other pins than the fabricated boards and no ADS131M04, so it has its own configuration.

| File | What it is |
| --- | --- |
| `board_prototype.h` | Pins of the nine sensor inputs and the two LEDs, their ADC1 channels, where each GY-61 points (`SHM_NODE_AXES`), the nominal scale |
| `SHM_Claude_Prototype.ino` | Bring-up sketch: prints millivolts and g for every axis once a second, says which node axis points up, and on the key `n` takes a five-second noise reading |

**This is not the measuring firmware.** It stores nothing, has no Wi-Fi and no dashboard, and uses the nominal
scale only. The firmware in `../SHM_Claude/` cannot run on this board as it is: it reads ADS131M04 converters
and keeps ten minutes of raw samples in 8 MB of PSRAM, and the SuperMini has 2 MB and no converters
(`PCB Files/Claude Build/Prototype/README.md`, "Firmware"). A measuring build for the prototype is not written.

## Pins

| Signal | GPIO | ADC1 channel |
| --- | --- | --- |
| Sensor A (left wing): X, Y, Z | 5, 6, 7 | 4, 5, 6 |
| Sensor B (right wing): X, Y, Z | 8, 9, 10 | 7, 8, 9 |
| Sensor C (tail): X, Y, Z | 1, 2, 4 | 0, 1, 3 |
| STATUS LED, ACT LED (lit when HIGH) | 3, 12 | - |
| Free | 43 (TX), 44 (RX), 11, 13 | - |

## Build and load

Arduino IDE 2: open `SHM_Claude_Prototype.ino`; board "ESP32S3 Dev Module"; USB CDC On Boot: Enabled; USB Mode:
Hardware CDC and JTAG; Flash Size: 4MB; PSRAM: QSPI PSRAM; Partition Scheme: Default 4MB with spiffs.

Command line, as it was built here (ESP32 core 3.3.5; `arduino-cli` ships inside the Arduino IDE 2 folder):

```
arduino-cli compile --fqbn "esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,FlashMode=qio,FlashSize=4M,PartitionScheme=default,PSRAM=enabled" --build-path "Code Files/Claude Build/build/prototype" "Code Files/Claude Build/firmware/SHM_Claude_Prototype"
```

Result on 2026-11-29: 326,247 bytes of program (24 % of the 1.31 MB slot), 21,168 bytes of global variables, no
warning from the sketch's own files. **Compiled only: it has not run on a board.**

## The axis check

Open the Serial Monitor at 115200 baud. With the board at rest:

| Board position | Every sensor must show |
| --- | --- |
| Flat, parts up | `+Z` |
| On its tail, USB-C up | `+Y` |
| On its left wing (sensor A down, sensor B up) | `+X` |

A sensor that shows another letter or a minus sign has its axes the other way round than the configuration
assumes. The assumption (the GY-61's +Y toward its header, its +X toward its GND pin) was not checked on a real
module: correct the table `SHM_NODE_AXES` in `board_prototype.h` until the three positions read as above.

The key `n` prints the scatter of every axis over five seconds at 100 samples per second. It is a first look at
the noise of this front end, on the nominal scale, and not a result.
