---
title: Downloaded module model - where it came from
type: provenance-note
project: SHM-Capstone / Claude Build
status: one file, licence not stated at the source
updated: 2026-11-28
tags: [shm-capstone, claude-build, prototype, 3d-model, provenance]
---

# Downloaded module model

| | |
| --- | --- |
| File | `SuperMini_ESP32-S3_TrueSize__easyeda_d18bb1e3ec4a460fa4f37a2388df7c78.obj` (5,368,515 bytes, SHA-256 starts `584d9a2b426f33f2`) |
| What it is | A mesh of the ESP32-S3 SuperMini: board 23.5 x 18.0 x 1.25 mm, 2 x 9 castellated pin holes, USB-C shell, chip, two buttons, RGB LED, chip antenna, and the pin labels as printed on the board. 43,478 points, 86,836 triangles, 20 colours |
| Source | EasyEDA's public component library, read on 2026-11-28 through the same web addresses the EasyEDA editor uses, with no account: the 3D model titled "SuperMini ESP32-S3_TrueSize", uuid `d18bb1e3ec4a460fa4f37a2388df7c78`, attached to the user-contributed footprint "S3SUPERMINIPADS" (uuid `f363adce516448b7be5266bf97079227`) by the EasyEDA user `shadowtechdefender` |
| Address | `https://modules.easyeda.com/3dmodel/d18bb1e3ec4a460fa4f37a2388df7c78` |
| Licence | **None stated** with the footprint or the model. It is a file a user shared in EasyEDA's public library. Treat it as "used with credit, not ours to republish": name the author where a picture of it is printed, and ask before putting the file itself in a public repository |
| Changed by us | Nothing in this file. `PCB Files/Claude Build/tools/prototype_supermini_model.py` reads it and writes `PCB Files/Claude Build/Prototype/Proto_Etch.3dshapes/ESP32-S3_SuperMini.wrl`: the same triangles, turned and moved into the footprint's frame, pure black lifted to a dark grey so the board is shaded |

## What was checked on it

- The nine holes of each row lie on 2.54 mm centres, the first 1.59 mm from the board's end (a circle fitted to
  each hole: radius 0.457 mm, all 18 alike).
- The two rows are 15.46 mm apart in the mesh. Every footprint source says 15.24 mm (LCSC's own
  `COMM-TH_ESP32S3-SUPERMINI`, the owner's footprint, `9veedz/esp32s3supermini`). The model is therefore set
  centred between the pads, each row 0.11 mm outside its pads; the header pins still pass through the holes.
- The labels: TX, RX, 1 to 7 along one row and 5V, GND, 3V3, 13 to 8 along the other, each label beside the
  hole on the side away from the USB-C connector. In KiCad's 3D view each stands at the pad of that name.
- Its board length of 23.5 mm agrees with LCSC's footprint `COMM-SMD_ESP32-S3-SUPERMINI` (body 18.00 x 23.50 mm).

Not checked: any of it against a real module. The name says "TrueSize"; that is the author's claim.

## What was looked for and not found

No GY-61 (ADXL335) module model: 136 user-contributed footprints were found in the same library with seven
search phrases around "GY-61" and "ADXL335". Nine of them carry a 3D model, and none of the nine is the
module (they are the bare ADXL335 chip, an ADXL345 board, a BME280 board and other parts). GrabCAD lists
GY-61 models and wants a sign-in.
