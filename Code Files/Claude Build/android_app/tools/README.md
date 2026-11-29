---
title: SPAN - tools
type: folder-readme
project: SHM-Capstone / Claude Build
status: all checks pass on 2026-11-28
updated: 2026-11-28
tags: [shm-capstone, android, tools, checks]
---

# Tools of the Android app

> **Input**: the app's own JavaScript in `../app/src/main/assets/www/js/`, saved OpenStreetMap answers.  
> **Output**: pass or fail on the PC, without a phone; the built-in map; the simulated node's files.

Run from the `android_app` folder. Needs Node 20 or newer; `sync_simulated_node.py` needs Python 3.

| Command | What it checks or makes | Result on 2026-11-28 |
| --- | --- | --- |
| `node tools/check_vibe.mjs` | VIBE: its name in 22 phrases, 78 requests, numbers as words, the notes | 118 of 118 |
| `node tools/check_bridge_model.mjs` | the bridge generator for eight bridges of every type: member counts, no bad numbers | 8 built; Buntun 5,213 members |
| `node tools/check_map_pipeline.mjs <raw.json> <lat> <lon> <radius> <outDir>` | reads a raw answer, finds the bridges, builds the world and the water grid | Buntun: 108 roads, 1,293 buildings, water 16.2 % of the square |
| `node tools/check_overpass_format.mjs <overpass.json> <api.json>` | the same bridge from an Overpass answer and from an OpenStreetMap API answer | same: 1,022.3 m |
| `node tools/make_bundled_site.mjs ...` | writes `www/data/buntun.json` | 354,240 bytes |
| `python tools/sync_simulated_node.py` | copies the simulated node from `../simulator` into `www/sim/` | 3 files |

`map-extracts/` holds the raw answers of 2026-11-28: `buntun_osm_api_2026-11-28.json` (OpenStreetMap API, 2.9 MB),
`buntun_overpass_area_2026-11-28.json` and `buntun_overpass_bridges_2026-11-28.json` (Overpass).

`dev/twin-test.html` and `dev/guide-test.html` are for a desktop browser: serve the `android_app` folder
(`python -m http.server 8770`) and open `http://127.0.0.1:8770/tools/dev/twin-test.html?view=station&activity=1`.
The whole app opens the same way at `/app/src/main/assets/www/index.html?pin=buntun&screen=twin`; add `&debug=1`
to see errors on the page. In a desktop browser the phone's parts are replaced by labelled stand-ins.
