---
aliases: [Claude Build firmware, SHM_Claude firmware, node simulator]
tags: [claude-build, firmware, simulator, esp32-s3, icm-l2]
updated: 2026-11-29
---

# Claude Build — Firmware 0.4.0 and Simulator

> Stage 11 | ICM L2 Contract  
> **Input**: Pin maps and axis map from [[10-claude-build-hardware/CONTEXT|10 Hardware]]; the approved method (`Code Files/GPT Build/docs/APPROVED_METHOD.md`)  
> **Output**: Arduino sketch `Code Files/Claude Build/firmware/SHM_Claude/` (3 builds) and a PC simulator of the node

**Compiles; never run on a board.** The simulator is JavaScript, not the compiled firmware.

## Pipeline

```
DRDY edge of converter A (every 256 µs) → read 3× ADS131M04 over SPI (CRC checked)
→ 352-tap FIR per axis → keep 1 in 39 → 100.16 SPS
→ chip axes → node frame (SHM_NODE_AXES) → RawRecord (32 bytes, SHMRAW2, 16-bit counts)
→ session: precheck 10 s → countdown 5 s → 600 s = 10 windows × 60 s
→ per window and axis: mean removal → Hann → FFT → largest bin in 0.5–20 Hz
→ session value = median of 10 valid windows → baseline (≥ 5 sessions), review band k = 2
→ LittleFS: summary.json, windows.csv, raw.shmb → web dashboard on the node's own Wi-Fi AP (192.168.4.1)
```

## Key Numbers

| Parameter | Value |
|-----------|-------|
| Converter clock / OSR | 8.000 MHz (LEDC, 80 MHz ÷ 10) / 1024 |
| Converter rate | 3906.25 SPS, 9 axes at the same instant |
| Stored rate | 100.16 SPS (÷ 39) |
| FIR | 352 taps; flat ±0.002 dB to 20 Hz; ≥ 83 dB down from 80.16 Hz; delay 44.9 ms |
| Scale | 8134.7 counts/g nominal (±10 % part tolerance → calibrate) |
| Clip flag | 24400 counts = 3 g |
| Program size | JLCPCB 1,127,311 B · EPDC 1,127,463 B · simulated 1,119,879 B (app partition 3,145,728 B) |

## Files (`firmware/SHM_Claude/`)

| File | Job |
|------|-----|
| `board.h` | Pin maps (default JLCPCB; `SHM_BOARD_EPDC`), `SHM_NODE_AXES` |
| `config.h` | Scale, clip, session constants; build switches |
| `ads131m04.cpp` | Converter driver: clock, reset, sync, register checks, frame CRC |
| `acquisition.cpp` | DRDY interrupt, FIR, decimation, node frame, records, self-test, averaging |
| `calibration.cpp` | Six-position ±1 g calibration → `/calibration.json` |
| `sim_frontend.cpp` | Made-up signal instead of converters (`SHM_SIMULATED_FRONTEND`) |
| `session.cpp`, `dsp.cpp`, `baseline.cpp`, `storage.cpp` | Session logic, spectrum, baseline, files (from GPT Build) |
| `web_server.cpp`, `ui_assets.h`, `wifi_manager.cpp` | Dashboard and access point |
| `app.cpp` | Start-up, serial commands, front-end retry every 5 s |

## Serial Commands (115200 baud, only while no session runs)

`HELP` · `FRONTEND` · `SELFTEST` · `AXES` · `CAL` · `CAL POSE +X|-X|+Y|-Y|+Z|-Z [FORCE]` · `CAL SOLVE` · `CAL CLEAR` · `SIM …` (simulated build) · `FORMAT_ERASE_ALL` · `PURGE_RAW S123 CONFIRM`

`CAL SOLVE` tells apart: all three sensors reversed (positions swapped or arrows wrong) · one sensor reversed (sign in the map) · axis hardly changes (wrong chip output) · scale > 25 % off.

## Three Builds

| Build | Flag | For |
|-------|------|-----|
| JLCPCB | none | 4-layer board, shared SPI bus |
| EPDC | `-DSHM_BOARD_EPDC` | 2-layer board, one SPI port per converter (GPIO matrix fan-out, **untried**) |
| Simulated | `-DSHM_SIMULATED_FRONTEND` | bare ESP32-S3 module, no sensors; marks every output SIMULATED |

All three: `Code Files/Claude Build/tools/build_firmware.ps1` (arduino-cli, esp32 core 3.3.5, ArduinoJson 7.4.2).

**Hand-etch prototype (ESP32-S3 SuperMini, 3× GY-61), since 2026-11-29:** `firmware/SHM_Claude_Prototype/` holds its
configuration `board_prototype.h` (A = GPIO5,6,7 · B = 8,9,10 · C = 1,2,4 · LEDs 3 and 12; `SHM_NODE_AXES` assumes the
GY-61's +Y toward its header, **unchecked**) and a bring-up sketch (table of mV and g, which axis is up, key `n` =
5 s noise). Compiles (326,247 B, core 3.3.5, 4 MB / QSPI PSRAM settings), **not run**.

**Still not written: a measuring build for the prototype.** This firmware cannot run there:
200,000 records × 32 B = 6.4 MB of PSRAM (`config.h` 19–20, `session.cpp` 425) against 2 MB; a 16 MB partition table
against 4 MB of flash; no ADS131M04. Needed: the chip's own ADC (9 pins of ADC1, continuous mode), one 60 s window at
a time (≈ 216 kB), results kept instead of raw records.

## Simulator (`Code Files/Claude Build/simulator/`)

| Fact | Value |
|------|-------|
| Start | `Start_Simulator.bat` → `http://127.0.0.1:8765/simulator/index.html` (Python 3, no packages) |
| Pages | Signal lab · Node dashboard (the firmware's own) · SPAN app · Filter test · Circuit simulations · About |
| Shared with firmware | FIR taps, rates, scale, axis map, signal model: read from source by `tools/build_simulator_assets.py` |
| Made-up signal | **Assumed** modes 2.40 Hz (Z), 6.80 Hz (Y), 11.50 Hz (X+Z); 110 Hz tone that would alias to 9.84 Hz; ADXL335 noise |
| Checked (script, Edge without a window) | Self-check passed; session medians 11.45–11.46 / 6.74–6.79 / 2.375 Hz; without the filter 9.833 Hz on all axes |
| Not | The compiled firmware, any hardware, any property of Buntun Bridge |

## Watch On The First Board

1. `FRONTEND`: rates ≈ 100.16 Hz; lost conversions, CRC errors, frames without new data all 0
2. Flat and still: Z ≈ +1 g (zero level may be off up to 0.5 g X/Y, 1 g Z before calibration)
3. `SELFTEST`: about −1.3 / +1.3 / +2.2 g on chip X / Y / Z
4. Tilt test, then six positions + `CAL SOLVE` → confirms or corrects the axis map
5. Converters keep 2 samples: a late read leaves data one conversion old (datasheet 8.5.1.9.1) — counted, not corrected

## Not Verified

Driver timing · EPDC fan-out · task keeping up while Wi-Fi and flash are busy · axis signs · real scale and offset · the simulated build on a module.

## Read Next (L3)

- `Code Files/Claude Build/firmware/README.md` — building, commands, first hour on hardware
- `Code Files/Claude Build/simulator/README.md` — pages, checks, address options
- `Code Files/Claude Build/tools/README.md` — the four tools
- `PCB Files/Claude Build/docs/06_SIMULATIONS_AND_CALCULATIONS.md` — S6 (alias protection), S7 (numerical experiment)

## Links

- [[09-claude-build-overview/CONTEXT|09 Overview]] · [[10-claude-build-hardware/CONTEXT|10 Hardware]] · [[12-claude-build-app-ai/CONTEXT|12 App + AI]] · [[14-claude-build-graphs/CONTEXT|14 Graphs]]
- [[04-firmware]] — the earlier MPU6050 firmware (FreeRTOS tasks, I2C): a different code base
