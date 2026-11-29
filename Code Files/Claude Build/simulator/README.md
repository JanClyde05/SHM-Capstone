---
title: SHM node simulator
type: folder-readme
project: SHM-Capstone / Claude Build
status: checked by script in a browser without a window on this PC; not the compiled firmware
updated: 2026-11-28
tags: [shm-capstone, claude-build, simulator, javascript, simulation]
---

# The simulator: the node on the PC

> ICM: L3 reference of vault stage `.obsidian-vault/11-claude-build-firmware/CONTEXT.md`.  
> **Input**: the firmware's own source files (filter taps, rates, scale, axis map, signal model), the circuit simulation results of the PCB folder.  
> **Output**: a web page in which a whole session can be watched, with the firmware's dashboard and the phone app running on it.

A stand-in for the sensor node, so that the method can be watched before any board exists. A made-up vibration
signal is produced at the converters' rate, passed through the firmware's own filter and frequency rule, and
served through the same web routes as the real node. Written 2026-11-28 by Claude (AI assistant).

**Nothing here is a measurement, and the three "modes" are example numbers, not Buntun Bridge.**

![Signal lab after a session](docs/screens/1-signal-lab-after-a-session.png)

## Start it

Double-click `Start_Simulator.bat`. It needs Python 3 (any recent version, no packages). A small file server
starts for this PC only and the browser opens `http://127.0.0.1:8765/simulator/index.html`. Close the black
window to stop it. From a command line: `python simulator/serve.py` (add a port number if 8765 is taken, and
`--no-browser` to keep the browser shut).

Without Python: open `index.html` directly. The Signal lab, the Filter test and the Circuit simulations work from
the file; the Node dashboard and the SPAN app pages need the server, because a browser does not let pages opened
from files talk to each other.

## The pages

| Page | What it shows | Try |
| --- | --- | --- |
| **Signal lab** | The made-up bridge: three modes (frequency, size, damping, direction), a vibration level, a steady disturbing tone, sensor noise, the anti-alias filter on or off, which node axis points up. The last ten seconds of stored samples, the spectrum of the last minute, the present readings, the ten windows of the session | "Run a whole session at 60×": pre-check, ten minutes in ten seconds, finalize. Then change a mode and run again |
| **Node dashboard** | The dashboard the node itself serves, copied from the firmware's `ui_assets.h`, with every request answered by the simulated node | Run a session from its own buttons |
| **SPAN app** | The phone app's pages at a phone's size, linked to the same simulated node | Session and Records screens while a session runs in the lab |
| **Filter test** | The 110 Hz tone sampled at 100.16 per second with and without the firmware's filter | Without the filter a false peak stands at 9.84 Hz on every axis; with it the true modes are found |
| **Circuit simulations** | The curves of simulations S1 to S5 of the PCB folder | Compare with `PCB Files/Claude Build/docs/06_SIMULATIONS_AND_CALCULATIONS.md` |
| **About** | What is the same as the firmware and what is not | - |

The speed box at the top runs the node paused, at 1×, 10×, 60× or 200×. The buttons `summary.json`,
`windows.csv` and `raw.shmb` save the files of the last session in the node's own formats.

![The node's dashboard on the simulated node](docs/screens/2-node-dashboard-on-the-simulated-node.png)

Other pictures: `docs/screens/3-span-app-linked-to-the-simulated-node.png`, `docs/screens/4-filter-test.png`,
`docs/screens/5-circuit-simulations.png`.

## What is the same as the firmware, and what is not

| The same | Different |
| --- | --- |
| The 352 filter taps, the rates (3906.25 and 100.16 per second), the scale, the clip limit and the axis map: read from the firmware's source by `tools/build_simulator_assets.py` into `generated/firmware.js` | It is JavaScript in double precision, not the C++ on the ESP32 in single precision. **Agreement here does not test the compiled firmware** |
| The session: ten-second pre-check, five-second countdown, 600 s in ten windows of 60 s, symmetric Hann window, the largest bin from 0.5 to 20 Hz, the median of ten valid windows, the baseline statistics, the summary and window files and their field names | No hardware: no converter driver, no interrupt timing, no Wi-Fi, no flash storage. Time is exact by construction |
| The made-up signal: the same three assumed modes, tone, sensor noise, offsets and scale errors as the firmware's simulated build (`sim_frontend.cpp`) | Sessions are kept in this browser's storage; raw records only until the page is reloaded |
| The web routes and their JSON, so the firmware's dashboard and the app run unchanged | The serial commands (`CAL`, `SELFTEST` and the rest) are not there |

The made-up signal: gravity on the axis that points up; modes at 2.40 Hz (node Z), 6.80 Hz (node Y) and 11.50 Hz
(node X and Z) of 2.0, 1.0 and 0.5 mg rms, each white noise through a resonator of 1.5 to 2 % damping; a 110 Hz
tone of 5 mg; noise of 138 µg/√Hz on X and Y and 276 µg/√Hz on Z; the sensor's 54.4 Hz output filter; an offset
and a scale error per axis.

## What was checked (2026-11-28)

By script, in Microsoft Edge without a window, in real time, with no error on the page's console:

| Check | Result |
| --- | --- |
| The page's own self-check (`?selftest=1`): SHA-256 and CRC-32 against known values, a node at rest, the pre-check, a whole session, the files, finalize | all passed |
| At rest | about 1 g on Z of every sensor |
| Sample rate found by the pre-check | 100.1603 Hz |
| A whole 600 s session | valid; medians X 11.45 to 11.46 Hz, Y 6.74 to 6.79 Hz, Z 2.375 Hz, for 11.5, 6.8 and 2.4 Hz put in |
| Files of that session | 90 window rows; raw record 5,769,248 bytes |
| Filter test | with the filter 11.58 / 6.83 / 2.37 Hz; without it 9.833 Hz on every axis |
| The firmware's dashboard | reads "NODE CONNECTED" and names the node as simulated on this PC |
| The SPAN app's pages | read "Node linked" |

The medians came out 0.01 to 0.06 Hz below what was put in. A mode excited at random with 1.5 to 2 % damping is
a peak about \( 2 \zeta f \) wide, here 0.07 to 0.46 Hz, far wider than one spectrum line
(\( 1/60 = 0.0167 \) Hz), and the largest line of each window falls somewhere inside it. One session does not
tell scatter from a small bias of the method: that takes many sessions, which the simulator can make.

Not checked: by a person in a browser with a window; in any browser other than Edge; on a phone.

## Address options

Add to the address after `index.html`:

| Option | Effect |
| --- | --- |
| `?tab=dashboard` (also `span`, `filter`, `circuits`, `about`) | opens that page |
| `?speed=60` | starts at that speed |
| `?demo=1` | runs a whole session at once, as the button does |
| `?session=1` | a whole session is made before the page is first drawn; `&vehicles=12` sets its vehicle tally |
| `?warm=90` | that many seconds of signal are made before the page is first drawn |
| `?selftest=1` | runs the self-check and shows its report |

## Files

| File | What it is |
| --- | --- |
| `Start_Simulator.bat`, `serve.py` | the starter and the file server (standard library only; this PC only) |
| `index.html`, `css/lab.css` | the pages |
| `js/engine.js` | the signal model, the filter, the spectrum rule and the baseline statistics, written again from the firmware |
| `js/node.js` | the simulated node: state, sessions, the web routes, the files |
| `js/lab.js`, `js/charts.js` | the pages' controls and drawings |
| `generated/firmware.js` | the firmware's numbers, read from its source. **Do not edit**: run the tool |
| `generated/circuits.js` | the circuit simulation results, read from `PCB Files/Claude Build/docs/simulations/` |
| `generated/node_dashboard/` | the node's dashboard, cut out of `ui_assets.h` |
| `docs/screens/` | five pictures taken during the check |

After any change to the firmware's filter, constants, signal model or dashboard:
`python "Code Files/Claude Build/tools/build_simulator_assets.py"` (standard library only), then run
`?selftest=1` again.

## The same thing on a real ESP32-S3

The firmware has a simulated build that makes the same signal on a bare ESP32-S3-WROOM-1-N16R8 module and serves
the real dashboard over the module's own Wi-Fi: `../firmware/README.md`, "Simulated build". That one runs the
compiled code. It was compiled here and not flashed: no module was attached.
