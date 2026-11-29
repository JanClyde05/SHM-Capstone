---
title: work - scratch of the Claude Build sessions
type: folder-readme
project: SHM-Capstone / Claude Build
status: scratch; nothing here is a deliverable
updated: 2026-11-28
tags: [shm-capstone, claude-build, scratch]
---

# work: scratch

> ICM: L4 working artifacts. Nothing in the vault points here.  
> **Input**: none that matters. **Output**: none: every result was copied to its own folder.

Working files of the sessions of 2026-11-27 and 2026-11-28 in which Claude (AI assistant) made the Claude Build.
One file here is more than scratch: `model-search/SEARCH_RESULT.md`, the record of where 3D models of the
prototype's modules were looked for and what was found, which two folder notes point to.
**Everything here can be deleted** without losing a result. It is kept because some of it is needed to repeat a
check.

| Here | What it is | Needed again for |
| --- | --- | --- |
| `session_helpers.py` | Small Python functions of the session: writing files, running Microsoft Edge without a window, starting the simulator's server | repeating the simulator checks |
| `simulator-check/cdp.mjs`, `plan.json`, `harness.html` | A Node script that drives Edge through its DevTools port in real time, with its last plan | repeating the simulator checks |
| `simulator-check/sim-*.png`, `probe.png` | Pictures taken while checking the simulator; the five kept ones are in `Code Files/Claude Build/simulator/docs/screens/` | nothing |
| `simulator-check/letter01-1.png`, `letter02-1.png`, `brief-1.png` | Pictures of the letters' first pages, taken to look at their layout | nothing |
| `docx_builder.py` | The functions that wrote the letters' `.docx` files | changing the letters by script instead of in Word |
| `apk-build.log` | Output of the app's last Gradle build | nothing |
| `firmware-before-calibration-refinement/` | Five firmware source files as they were before the last change of 2026-11-28 (error log E-61, E-62) | comparing old and new |
| `vector_board_helpers.before-parity-option.py` | The PCB helper file before the board-against-schematic option was built into its checks | comparing old and new |
| `pcb-render-scratch/` | Pages and pictures used to turn KiCad's drawings into the pictures of `PCB Files/Claude Build/docs/figures/` | making those pictures again |
| `session_setup.py` | Paths and helpers the assistant's Python tool loads after a restart (phone, app build, map requests) | continuing the app work |
| `phone/` | Full-size screen pictures taken from the owner's phone while the app was debugged; the kept ones are in `Code Files/Claude Build/android_app/docs/screens/` | nothing |
| `model-search/` | **`SEARCH_RESULT.md`** (keep), the two GitHub footprints that confirmed the SuperMini's pin order, `easyeda/` (the mesh as downloaded and a preview), the first stand-in's STEP file | the record of the search |
| `find_module_models.ps1`, `find_module_models.txt` | The first, name-only search for module models and its output | nothing |
| `prototype-check/` | Pictures and a STEP export made while checking the prototype's footprints and 3D models | nothing |
| `paper-v3/` | `sources/` (what could be fetched of the sources of the paper's section 2.2.3; copies are in the paper's `work/v3_sources/`), `pages/` and `pages-detail/` (page pictures), `probe_tables.ps1` | nothing |
