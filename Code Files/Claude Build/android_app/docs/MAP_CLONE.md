---
title: SPAN - how a bridge site is cloned
type: design-note
project: SHM-Capstone / Claude Build
status: as built in version 0.2.0; three sites cloned on the phone
updated: 2026-11-28
tags: [shm-capstone, android, openstreetmap, twin, three-js]
---

# How a bridge site is cloned

The idea is the one in the reference the owner gave (pick an area on a map, get the real place in 3D), cut down to
what a bridge study needs: **one bridge at high detail, its surroundings as a hologram, everything at its real
size in metres.**

## 1. Where the data comes from

| Source | Used for | How it is asked |
| --- | --- | --- |
| The app itself: `www/data/buntun.json` | Buntun Bridge and 1.5 km around it | read from the APK, no connection |
| Overpass (`overpass-api.de`, then `overpass.private.coffee`, `overpass.kumi.systems`) | bridges near a point; the map of an area | one POST, 10 s budget for the first server |
| OpenStreetMap API 0.6, `map` call | the same, when Overpass does not answer | one GET for the box; four GETs if the box holds more than 50,000 nodes |
| Nominatim | a place or bridge by name | one GET, only when Search is pressed |

All of it is OpenStreetMap data, (c) OpenStreetMap contributors, Open Database Licence 1.0. The app shows that
credit on the Site and Twin screens and in Settings.

**About the second source.** The OpenStreetMap API is the editors' interface. Its usage policy asks read-only
programs to prefer Overpass, and that is why it is second here. It was nevertheless the only source that answered
from this network on 2026-11-28 (2.6 s, against time-outs and "server at capacity" from Overpass). One user-pressed
download of a few square kilometres, kept on the phone afterwards, is light use; if the app ever had many users the
right step is a small extract server of its own. This is a judgment the owner should know about, not a hidden one.

## 2. From the answer to the scene

1. `osm.readOsm` reads either format into plain ways, relations and named points.
2. `osm.packFeatures` keeps what lies near the circle and stores it compactly (Buntun: 354 KB).
3. `osm.describeBridges` finds the bridges. A mapped outline (`man_made=bridge`) gathers the road drawn inside it;
   other bridge ways are joined end to end.
4. `osm.buildWorld` turns latitude and longitude into metres about the middle of the pinned bridge (x east, z south,
   y up) and sorts roads, building outlines, water and place names.
5. `osm.waterField` works out where the water is (section 4).
6. `bridge-model.buildBridge` makes the bridge member by member (section 3).
7. `twin.js` draws it: ground 1 draw call, roads 1, buildings 1, bridge 1 (instanced boxes), joints 1.

## 3. What is real and what is estimated

| Thing | Where it comes from |
| --- | --- |
| Position and course of the bridge, its length on the map | the map (the way's own points) |
| Width | the `width` tag; else the mapped outline's area over its length; else lanes; else the road class. The app says which |
| Structure type | the `bridge:structure` tag; "not mapped" is drawn as girders and said so |
| Roads, building outlines, river banks, islands, place names | the map |
| **Number of spans** | **estimated** from the length (about 68 m per truss span, 30 m per girder span), unless a published figure exists or the person sets it under Twin, Model |
| **Truss depth, member sizes, panel count** | **estimated** from usual proportions (depth about a seventh of the span) |
| **Height of the deck above the ground** | **estimated**; can be set under Twin, Model |
| **Building heights** | **estimated** from the footprint (3 to 8.5 m) unless the map has a height or a number of levels. Around Buntun 1,292 of 1,293 are estimates |
| **River bed, banks, flood plain** | **schematic**: the map has no levels. See section 4 |

Buntun Bridge has a site profile in `bridge-model.js` with its sources: 14 steel through-truss spans of 240 ft
(73 m), deck 9.60 m wide, opened 1 June 1969 (Wikipedia, "Buntun Bridge"; OpenStreetMap way 1013418602 tagged from
the DPWH Road and Bridge Inventory, reference B01926LZ). The outline of the truss (a polygonal top chord with
verticals and diagonals falling toward mid-span) follows a 2024 photograph on Wikimedia Commons. It is **not** taken
from drawings. On the map the 14 spans measure 1,022.3 m in all, 73.02 m each, which agrees with 14 x 73.15 m.

## 4. The water and the low ground

OpenStreetMap gives a river as bank lines that run out of any area one cuts, so there is no closed shape to fill.
`waterField` therefore sweeps a grid row by row and flips between land and water at every bank it crosses. The state
at the start of each row is fixed by counting the banks between that point and a point known to be wet: a vertex of
the river's centre line, or the middle of the bridge between two banks. Islands come out by themselves.

The map outlines the water only. A river bridge also crosses the dry part of the channel between its abutments, so
`extendValley` widens the water along the direction of the bridge until it reaches both ends of the bridge, most
strongly near the bridge. A bridge over no mapped water gets a plain cut under it. This low ground is an inference
and is listed as such in the app.

## 5. Making the built-in extract again

```
node tools/make_bundled_site.mjs tools/map-extracts/buntun_osm_api_2026-11-28.json 17.61437 121.68643 1500 way/1013418602 app/src/main/assets/www/data/buntun.json 2026-11-28 "OpenStreetMap API 0.6 map call"
node tools/check_map_pipeline.mjs tools/map-extracts/buntun_osm_api_2026-11-28.json 17.61437 121.68643 1500 some-folder
```

The raw answers used on 2026-11-28 are kept in `tools/map-extracts/` (one from the OpenStreetMap API, two from Overpass).

## 6. Limits

- No terrain heights and no imagery: this is a hologram of the map, not photogrammetry.
- A bridge that is not in OpenStreetMap can only be pinned by hand, without surroundings.
- Curved bridges follow their mapped line; members are straight between panel points.
- Very dense cities: the fall-back source refuses more than 50,000 nodes per request; the app then asks in four
  parts and, if that fails, says so. Choose a smaller radius.
