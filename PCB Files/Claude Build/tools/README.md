---
title: Claude Build - PCB tools
type: folder-readme
project: SHM-Capstone / Claude Build
status: scripts that made the schematics, boards, simulations and figures; one for the prototype's module model
updated: 2026-11-28
tags: [shm-capstone, claude-build, kicad, python, tools]
---

# The tools

> ICM: L3 reference of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: a placement table, a netlist, a variant's rules.  
> **Output**: the schematic and board files, the checks, the manufacturing files, the simulation results and graphs.

All are Python. The first group runs inside Vector's KiCad tool in file mode (it supplies `kicad`, `workspace` and
KiCad's own `pcbnew`); the second group is ordinary Python.

| Script | Runs in | What it does |
| --- | --- | --- |
| `build_schematic_vector.py` | Vector's KiCad tool | Draws the schematic from code (`build_schematic_vector_revA.py` is the first revision, kept) |
| `vector_board_helpers.py` | Vector's KiCad tool | The outline from eleven numbers, board from netlist and placement table, zones, checks (`run_drc()` compares the board with its schematic as well), silkscreen (`finish_silk`, `add_marks`), field sync, copper read-out, `make_fabrication()` (exports only when the check is clean and board and schematic agree) |
| `vector_router.py` | Vector's KiCad tool | A grid router written for this board: shortest-path search with rip-up, plane fan-out, detour pass; rules per variant in `VARIANT_SETTINGS` |
| `layout_jlcpcb_vector.py` | Vector's KiCad tool | The JLCPCB board in stages: build, fan-out, signals, supplies, planes, detours, stitching, zones, silkscreen, marks, check |
| `layout_epdc_vector.py` | Vector's KiCad tool | The same for EPDC's rules, plus the three hand passes: the USB-C corner, the ground fixes, the touch-up |
| `sim_circuits_vector.py` | Vector's KiCad tool | Circuit simulations S1 to S5 on KiCad's ngspice |
| `sim_signal_chain.py` | plain Python | Graphs, S6, S7, calculations: `python tools/sim_signal_chain.py` |
| `plot_ngspice_output.py` | plain Python | Draws an ngspice data file |
| `prototype_supermini_model.py` | plain Python | For the hand-etched prototype: turns the downloaded ESP32-S3 SuperMini mesh into the VRML file KiCad shows and writes the two SuperMini footprints of `Prototype/Proto_Etch.pretty`. `python tools/prototype_supermini_model.py`. The prototype's other six footprints and its two symbols were typed in the working session and exist only as their files (error log E-72) |
| `requirements.txt` | - | the three Python packages of the plain-Python scripts |
| `base-empty.kicad_sch` | - | the empty schematic the builder starts from |

How to call the first group: in the tool, set `PROJECT_DIR` to this project's folder and `exec()` the helper file,
the router and one layout script; then call a stage, for example `stage_drc("drc-next")`.

Each stage reads the board file, works on it and saves it, so a stage can be repeated. A full rebuild from the
placement table lays the board again from nothing and will not give the same tracks piece for piece: the router's
passes depend on time limits. **The board file is the record, not the script.** `stage_marks()` in the JLCPCB
script was written from what is on the board and has not been run from the script since.

How the simulations are run and how to write a new one: `../docs/08_HOW_TO_RUN_THE_SIMULATIONS.md`.

## The pictures in `docs/figures/`

| Picture | Made with |
| --- | --- |
| `*_render_3d_top.png`, `*_render_3d_bottom.png` | `kicad-cli pcb render --width 1800 --height 1200 --side top` (or `bottom`) `--quality high --background opaque` (KiCad writes 1768 × 1176) |
| `*_render_3d_angled.png` | the same with `--rotate "-40,0,25" --perspective` |
| `*_front.png`, `*_back.png` | `export_svg()` with the layers `F.Cu,F.Mask,F.SilkS,Edge.Cuts` and `B.Cu,B.SilkS,Edge.Cuts` (these are `previews/final-front.svg` and `final-back.svg`), then photographed at 30 pixels per millimetre by Microsoft Edge without a window |
| `*_silkscreen_front.png`, `*_silkscreen_back.png` | layers `F.Mask,F.SilkS,Edge.Cuts` and `B.Mask,B.SilkS,Edge.Cuts`, 3600 pixels wide |
| `*_assembly_front.png` | layers `F.Fab,Edge.Cuts` |

A label check worth repeating after any silkscreen change: for every text on the silkscreen, read the net of the
pad it stands beside from the board file and compare (error log E-63).
