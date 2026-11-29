# SHM-Capstone — ICM Root Router (L0)

> **Interpretable Context Methodology (ICM)** workspace.  
> Ponytail-optimised: minimal tokens, maximum signal.

## Workspace Map

| Stage | Folder | Purpose |
|-------|--------|---------|
| 01 | `01-system-overview/` | Architecture, pipeline, hardware |
| 02 | `02-signal-processing/` | Calibration, MAF, RMS, FFT, Intensity |
| 03 | `03-visualization/` | WebGL shaders, smoothing, heatmap, UI |
| 04 | `04-firmware/` | FreeRTOS tasks, I2C, CSV logging |
| 05 | `05-hardware/` | PCB, wiring, IMU config |
| 06 | `06-documents/` | Thesis papers, presentations, scripts |
| 07 | `07-graphs/` | Mermaid dependency + architecture graphs |
| 08 | `08-ai-integration/` | OpenRouter, Omniroute config + usage |
| 09 | `09-claude-build-overview/` | **Claude Build** entry point: state, decisions, what waits for the owner |
| 10 | `10-claude-build-hardware/` | ADXL335 + ADS131M04 boards (JLCPCB, EPDC), pins, axes, enclosure, the hand-etch prototype |
| 11 | `11-claude-build-firmware/` | Firmware 0.4.0 (3 builds), calibration, PC simulator |
| 12 | `12-claude-build-app-ai/` | SPAN Android app (run on a phone), VIBE, AI plan, candidate data sets |
| 13 | `13-claude-build-documents/` | Paper v3, DPWH letters, logs and ledgers |
| 14 | `14-claude-build-graphs/` | Mermaid graphs of the Claude Build |

## Three Lines Of Work In One Repository

| Stages | Describe | Sensors |
|--------|----------|---------|
| 01–05, 07 | The first build (`Code Files/Reference File (OLD Version)/`, live web heatmap) | 3× MPU6050 on I2C |
| none | The GPT Build (`Code Files/GPT Build/`, `PCB Files/GPT Build - PCB/`): the design the defended paper describes. Its records are the ledgers in `MD Files/`, not this vault | 3× MPU-6050 |
| 09–14 | The **Claude Build** of 2026-11-27/28 (`PCB Files/Claude Build/`, `Code Files/Claude Build/`, `3D Files/Claude Build/`) | 3× ADXL335 + 3× ADS131M04 |
| 06, 08 | Shared: documents index, AI gateways for querying the vault | — |

A question about "the board", "the firmware" or "the paper" must first settle which line is meant. The owner's
decision of 2026-11-28 is to go on with the Claude Build (ADXL335). Start at `09-claude-build-overview/`.

## Load Rules

- **Never load all stages simultaneously.** Read only the active stage `CONTEXT.md`.
- Each stage is **≤ 4K tokens** (Ponytail constraint).
- Cross-references use `[[wikilinks]]` — Obsidian resolves automatically. Stages 09–14 link by path
  (`[[10-claude-build-hardware/CONTEXT|10 Hardware]]`), which resolves without a plugin.
- Every folder of the Claude Build has a `README.md` with YAML front matter and an ICM line (L3 reference).
  Load a README only when its stage note is not enough.
- Nothing of the Claude Build is built or measured. Keep its status words: designed, checked in CAD, compiles,
  simulated. Never upgrade them.

## AI Routing

- **OpenRouter**: `https://openrouter.ai/api/v1` — multi-model queries against vault
- **Omniroute**: `http://localhost:20128/v1` — local fallback gateway with auto-failover
- See `08-ai-integration/CONTEXT.md` for full config.
