---
title: Firmware SHM_Claude 0.4.0
type: folder-readme
project: SHM-Capstone / Claude Build
status: compiles as three builds; never run on a board
updated: 2026-11-28
tags: [shm-capstone, claude-build, firmware, esp32-s3, arduino, ads131m04, adxl335]
---

# Firmware: SHM_Claude

> ICM: L3 reference of vault stage `.obsidian-vault/11-claude-build-firmware/CONTEXT.md`.  
> **Input**: the pin maps of `PCB Files/Claude Build/docs/04_PINMAP_AND_BOM.md`, the approved method of `Code Files/GPT Build/docs/APPROVED_METHOD.md`.  
> **Output**: the Arduino sketch in `SHM_Claude/`, three compiled builds in `Code Files/Claude Build/build/`.

Arduino sketch for the Claude Build boards. Version string `0.4.0-claude-build` (`0.4.0-claude-build-SIM` for
the simulated build).

**State: it compiles as three builds. It has never run on a board.** Every number below is from the code or from
a calculation, not from a measurement.

The hand-etched prototype (an ESP32-S3 SuperMini with three GY-61 modules, board revision P3) has other pins
and no ADS131M04. It has its own folder, `SHM_Claude_Prototype/`: the board's configuration
(`board_prototype.h`) and a bring-up sketch. The firmware described here does not run on that board, and a
measuring build for it is not written (added 2026-11-29).

## What was kept and what is new

Kept from `Code Files/GPT Build` without change of method: the session logic (ten minutes, ten one-minute windows,
symmetric Hann window, median of ten valid windows: `Code Files/GPT Build/docs/APPROVED_METHOD.md`), the spectrum
code (`dsp.cpp`), baseline bands (`baseline.cpp`), storage on LittleFS (`storage.cpp`), the web dashboard
(`web_server.cpp`, `ui_assets.h`), the Wi-Fi access point (`wifi_manager.cpp`).

Written for this hardware:

| File | What it does |
| --- | --- |
| `board.h` | Pin maps of the two boards. Default is the JLCPCB board (schematic revision C, shared SPI bus). `SHM_BOARD_EPDC` selects the EPDC board (revision D, one SPI port per converter). **0.4.0:** `SHM_NODE_AXES`, the map from each chip's axes to the node frame |
| `ads131m04.h/.cpp` | Driver for three ADS131M04: 8.000 MHz clock from the LEDC timer (80 MHz / 10), reset and synchronisation through SYNC/RESET, check of each converter's ID, CLOCK and MODE registers, SPI mode 1, frame CRC (CRC-CCITT). On the EPDC board the same SPI controller and clock are sent to three sets of pins through the GPIO matrix and the MISO pin is switched before each read |
| `acquisition.h/.cpp` | Data-ready interrupt from converter A, read of all three converters at 3906.25 SPS, 352-tap low-pass filter, one sample in 39 kept: 100.16 SPS in 16-bit records (`SHMRAW2`). Counts lost conversions. Sensor self-test. **0.4.0:** records are written in the node frame; `acquisitionMean()` for the calibration |
| `decimator_coeffs.h` | The filter: flat within 0.002 dB from 0 to 20 Hz, at least 83 dB down from 80.16 Hz upward (everything that could fold into the band), 44.9 ms group delay. Made by `Code Files/Claude Build/tools/make_decimator.py` |
| `calibration.h/.cpp` | **New in 0.4.0.** Static calibration of every axis against gravity in six rest positions; kept in `/calibration.json` on the node |
| `sim_frontend.h/.cpp` | **New in 0.4.0.** A made-up signal in place of the converters, for a module with no sensors (section "Simulated build") |
| `config.h` | Scale for this front end: 8134.7 counts per g nominal, clipping flag at 24400 counts (3 g). The two build switches `SHM_BOARD_EPDC` and `SHM_SIMULATED_FRONTEND` |
| `session.cpp`, `app.cpp` | The front end, the axis convention and "simulated" are part of each session's configuration hash and JSON; readings are shown in calibrated g; the serial commands below; a stopped front end is tried again every 5 s |

Sample rate: \( 8\,000\,000 / 2 / 1024 = 3906.25 \) samples per second from each converter, and
\( 3906.25 / 39 = 100.16 \) samples per second stored. The scale: 297.9 mV per g at the converter, so
\( 0.2979 / 1.2 \times 32768 = 8134.7 \) counts per g. That is a nominal figure: the ADXL335 varies by about ±10 %
from part to part, so each axis needs the calibration below.

## Pins

| Signal | JLCPCB board (rev C) | EPDC board (rev D): A / B / C |
| --- | --- | --- |
| SCLK | 13 | 13 / 41 / 16 |
| MOSI | 11 | 11 / 39 / 7 |
| MISO | 12 | 12 / 40 / 15 |
| Chip select A / B / C | 21 / 2 / 48 | 21 / 42 / 17 |
| SYNC/RESET | 47 (shared) | 47 / 2 / 18 |
| 8 MHz clock | 10 (shared) | 10 / 38 / 6 |
| Data-ready (converter A) | 14 | 14 |
| Self-test A / B / C | 38 / 1 / 8 | 9 / 48 / 8 |
| Status LED / activity LED | 40 / 39 | 4 / 1 |

Checked against the netlists of both schematics on 2026-11-28
(`PCB Files/Claude Build/docs/04_PINMAP_AND_BOM.md`).

## Axes: the node frame

Every stored record is in one frame for the whole node: **X to the right, Y up toward the antenna, Z out of the
front face**, board seen from the component side. It is sensor A's own frame. Sensors B and C are turned on the
board, and `SHM_NODE_AXES` in `board.h` turns their readings back:

| Sensor | Node X | Node Y | Node Z |
| --- | --- | --- | --- |
| A (1, lower lobe) | + chip X | + chip Y | + chip Z |
| B (2, right wing) | - chip Y | + chip X | + chip Z |
| C (3, left wing) | + chip Y | - chip X | + chip Z |

From the footprint rotations and figure 23 of the ADXL335 data sheet; the same arrows are on the back of the
board and on the enclosure's lid. **Not confirmed on hardware:** `CAL SOLVE` names any axis that is the other way
round. The self-test is reported in each chip's own axes, as the data sheet gives it.

## Building

Arduino IDE 2: open `SHM_Claude/SHM_Claude.ino`; board "ESP32S3 Dev Module"; USB CDC On Boot: Enabled; USB Mode:
Hardware CDC and JTAG; Flash Size: 16MB; PSRAM: OPI PSRAM; Partition Scheme: Custom (the sketch's own
`partitions.csv`); Flash Mode: QIO 80MHz; CPU 240 MHz. Libraries: esp32 core 3.3.5, ArduinoJson 7.4.2.
For the EPDC board remove the `//` in front of `#define SHM_BOARD_EPDC` in `config.h`; for the simulated build,
the `//` in front of `#define SHM_SIMULATED_FRONTEND`.

Command line, as it was built here (arduino-cli ships inside the Arduino IDE 2 folder):

```
arduino-cli compile --fqbn "esp32:esp32:esp32s3:USBMode=hwcdc,CDCOnBoot=cdc,UploadMode=default,CPUFreq=240,FlashMode=qio,FlashSize=16M,PSRAM=opi,PartitionScheme=custom,LoopCore=1,EventsCore=1,EraseFlash=none" --build-path "Code Files/Claude Build/build/jlcpcb" "Code Files/Claude Build/firmware/SHM_Claude"
```

| Build | Add to the command | Build path | Program | Global variables |
| --- | --- | --- | ---: | ---: |
| JLCPCB board | - | `build/jlcpcb` | 1,127,311 bytes | 67,616 bytes |
| EPDC board | `--build-property "compiler.cpp.extra_flags=-DSHM_BOARD_EPDC"` | `build/epdc` | 1,127,463 bytes | 67,616 bytes |
| Simulated, no sensors | `--build-property "compiler.cpp.extra_flags=-DSHM_SIMULATED_FRONTEND"` | `build/simulated` | 1,119,879 bytes | 66,912 bytes |

Built on 2026-11-28 at 15:34 to 15:41 from the source as it is now, without error or warning in the logs
(`build/jlcpcb-compile.log`, `epdc-compile.log`, `simulated-compile.log`, `build-summary.txt`). All three at once:
`Code Files/Claude Build/tools/build_firmware.ps1`. The program partition (`app0` in `partitions.csv`) is
3,145,728 bytes, so the program fills about 36 % of it; 13.5 MB of the flash is the file system for recordings.
arduino-cli prints the size against 16 MB, which is the whole chip.

Upload over the board's USB-C port (native USB, no bridge chip). For a blank module hold BOOT, tap RESET, release
BOOT, then upload.

## Simulated build: the firmware on a bare module

For trying the firmware, the dashboard and the phone app before a board exists. With `SHM_SIMULATED_FRONTEND`
the converter driver is left out and `sim_frontend.cpp` makes a signal at the converters' rate. Everything after
it is the real code: filter, sessions, storage, web routes. It needs only an ESP32-S3-WROOM-1-N16R8 module (a
development board of that module will do) and a USB cable.

What the made-up signal is: gravity on the axis that points up; three **assumed** vibration modes at 2.40 Hz
(node Z), 6.80 Hz (node Y) and 11.50 Hz (node X and Z) of 2.0, 1.0 and 0.5 mg rms; a steady 110 Hz tone of 5 mg
that would show up as a false peak at 9.84 Hz if the filter did not work; sensor noise at the ADXL335 data
sheet's level; an offset and a scale error per axis so that the calibration has something to find.
**None of it is a measurement or a property of Buntun Bridge.**

How such a build marks itself: `SIM` in the version, a warning at start, "SIMULATED" in the front end's name, in
the status and in every summary, and a different configuration hash, so its sessions cannot enter a real build's
baseline. Its calibration file is ignored by a real build and the reverse. **Before a module that ran this build
is used for real work: send `FORMAT_ERASE_ALL`.**

The same signal and the same session logic also run on the PC, with nothing to flash:
`Code Files/Claude Build/simulator/README.md`.

## Using it (as written)

At start the node opens its own Wi-Fi access point named `SHM-` plus six hexadecimal digits, with a 16-character
password it makes on first start, keeps in flash and prints on the serial port together with the address
(`http://192.168.4.1/`). The dashboard there runs a pre-check, a session, and lists stored sessions.

Web routes: `/api/status`, `/api/live`, `/api/config`, `/api/config/freeze`, `/api/session/precheck`,
`/api/session/start`, `/api/session/stop`, `/api/session/finalize`, `/api/sessions`, `/api/sessions/<id>/...`,
`/api/baseline`. Since 0.4.0 the status and settings carry `front_end`, `simulated`, `axes`, `board` and
`calibration`.

Serial commands at 115200 baud, accepted only while no session runs:

| Command | Effect |
| --- | --- |
| `HELP` (or anything unknown) | the list |
| `FRONTEND` | board, front end, whether it runs, the three measured sample rates, lost conversions, CRC errors, frames without new data, the present reading of every axis in g |
| `SELFTEST` | switches each sensor's self-test on and prints the shift of the chip's X, Y and Z in g. Expected from the data sheet, typical: about -1.3 / +1.3 / +2.2 g at this board's supply (-1.08 / +1.08 / +1.83 g at 3 V) |
| `AXES` | where each sensor points and how its axes become the node's |
| `CAL` | the calibration in use, the positions taken so far, and how to calibrate |
| `CAL POSE +X` (also `-X`, `+Y`, `-Y`, `+Z`, `-Z`) | averages two seconds with that **node** axis pointing up. Refused when the node moved (more than 10 mg rms), when sensor A shows gravity on another axis, or when it shows that axis pointing down |
| `CAL POSE +X FORCE` | stores a position that was refused although it is right. Needed for a sensor whose zero level is far off: the data sheet allows up to 0.5 g on X and Y and 1 g on Z, and the check above reads raw values |
| `CAL SOLVE` | after all six: offset and counts per g of all nine axes, saved to `/calibration.json`. It works on the difference of the two positions of each axis, so offsets do not disturb it. Refused, with the reason, when all three sensors read an axis reversed (positions swapped, or the arrows and the map reversed), when one sensor reads it reversed (a wrong sign in `SHM_NODE_AXES`), when an axis hardly changes (wrong position, or the map takes it from the wrong chip output), or when a scale is more than 25 % from nominal |
| `CAL CLEAR` | removes the calibration |
| `SIM`, `SIM LEVEL 0.1`, `SIM TONE 110 5`, `SIM POSE +X` | simulated build only: shows or changes the made-up signal (vibration level, tone in Hz and mg, which axis points up) |
| `FORMAT_ERASE_ALL` | formats the file system. Erases every recording and the calibration |
| `PURGE_RAW S123 CONFIRM` | removes one session's raw file, keeps its summary |

What the calibration changes: how counts are shown in g. It does not change the stored counts or any frequency.

The rules of `CAL POSE` and `CAL SOLVE` were tried on the PC, written again in Python and fed with the simulated
sensors' readings: a right calibration, swapped positions, a wrong sign, a wrong chip output, an axis reversed for
all three sensors, and a sensor with offsets near the data sheet's limits. Nine cases, all as intended
(`Code Files/Claude Build/tools/check_calibration_logic.py`). That checks the rules, not the compiled code.

## First hour on a real board: what to look at

1. Serial output at start: version, board name, front end; then no "Front end not running" message.
2. `FRONTEND`: three rates near 100.16 Hz, zero lost conversions, zero CRC errors. A converter that does not
   answer shows here first.
3. Board flat and still, parts up: Z reads about +1 g on each sensor, X and Y near zero. "About" is wide before
   calibration: the data sheet allows the zero level to be off by up to 0.5 g on X and Y and 1 g on Z.
4. `SELFTEST`: signs and rough sizes as in the table.
5. `AXES`, then tilt the board and watch `FRONTEND`: with the right-hand side lifted, node X of all three sensors
   must rise together; with the antenna end lifted, node Y. This is the first real check of the axis map.
6. The six positions and `CAL SOLVE`, before any number in g is trusted.
7. `FRONTEND` again after a ten-minute session: lost conversions and frames without new data should both still
   be zero. If they are not, see the note on the converters' buffer below.

## A point to watch on hardware: the converters' two-sample buffer

Each ADS131M04 keeps two samples per channel (data sheet SBAS890D, section 8.5.1.9.1, pages 38 and 39). The
firmware reads the three converters once on every data-ready edge of converter A, every 256 µs. If the reading
task is ever held up for longer than that (writing to flash can do it), a sample waits in the buffer, and from
then on each read returns a value one conversion old until the buffer is emptied. For this use that is harmless:
a constant 256 µs against a filter delay of 44.9 ms. The data sheet's remedy is to read twice in quick succession
after a gap, or to pulse SYNC/RESET; the firmware does neither while it runs, it counts. `FRONTEND` shows
"lost conversions" (edges the task did not answer one by one) and "frames without new data" (frames whose
status word flagged no new sample). On a healthy board both stay at zero. **How the buffer and the data-ready
line really behave after a late read has to be seen on the first board**; what is written here is from the data
sheet.

## Not verified

Everything on hardware: the converter driver's timing, the EPDC pin fan-out (ledger gap U-07 in the PCB folder),
whether the reading task keeps up at 3906 SPS while Wi-Fi is busy and flash is written, the signs of the axis map
(U-14), the real scale and offset of each axis, heat. The simulated build was compiled, not flashed: no module was
attached.
