---
title: 3D Files / Claude Build
type: folder-readme
project: SHM-Capstone / Claude Build
status: "the node's enclosure; the prototype's enclosure; the prototype's two module models"
updated: 2026-11-29
tags: [shm-capstone, claude-build, 3d, freecad]
---

# 3D Files / Claude Build

> ICM: L3 reference of vault stage `.obsidian-vault/10-claude-build-hardware/CONTEXT.md`.  
> **Input**: the boards of `PCB Files/Claude Build/`.  
> **Output**: printable parts, and the module models KiCad shows on the prototype board.

| Folder | What it is | State |
| --- | --- | --- |
| `enclosure/` | A two-part printable case for the Claude Build node, modelled in FreeCAD 1.1.4, with STEP, STL and 3MF exports and pictures | Checked for interference against both boards' models. Not sliced, not printed. `enclosure/README.md` |
| `enclosure-prototype/` | A two-part printable case for the hand-etched prototype board (revision P3) in the board's shield shape, with vents, LED windows and the board's STEP model; FreeCAD 1.1.4, STEP, STL and 3MF exports, pictures | Checked for collisions against the board's model. Not sliced, not printed. `enclosure-prototype/README.md` |
| `prototype-modules/` | 3D models of the two bought modules on the hand-etched prototype: a downloaded mesh of the ESP32-S3 SuperMini, and plain FreeCAD solids of the SuperMini and the GY-61 | Used by `PCB Files/Claude Build/Prototype/`. Not compared with real modules; the downloaded mesh has no stated licence. `prototype-modules/README.md` |

The bridge view inside the phone app is not a file here: the app builds it on the phone from the bridge's length,
width and type (`Code Files/Claude Build/android_app/README.md`).
