---
title: SPAN on the phone - what was wrong, what was fixed, what was seen
type: test-log
project: SHM-Capstone / Claude Build
status: version 0.2.0 exercised on one phone over USB on 2026-11-28
updated: 2026-11-28
tags: [shm-capstone, android, test-log, evidence]
---

# SPAN on the phone: problems, fixes and evidence

Phone: **Infinix X6851B, Android 14 (API 34), 1080 x 2436, Android System WebView 157.0.8103.50, 8 cores**, connected
by USB (adb). The app was driven with real touches (`adb shell input`), with touch events sent through the WebView's
own debugging port, and with the program's functions called from the PC. Every picture named here is in
`screens/`; the originals at full size are in the repository's scratch folder `work/phone/`.

Labels: **verified** = seen on the phone; **checked on the PC** = seen in a desktop browser or in Node with real
data; **not verified** = written but not exercised.

## 1. What version 0.1.0 did on the phone

| Step | What happened |
| --- | --- |
| "Find bridges near me" | "Looking..." for about 50 s, then the button came back with no list and no visible reason |
| Twin | a generic span of points; no surroundings; the view could not be turned |

## 2. Problems found and what was done

| No. | Problem | Cause | Fix | State |
| --- | --- | --- | --- | --- |
| P-01 | The bridge look-up never produced a list | One source only: `overpass-api.de`. From this network it answered a small request in 24 s once, then gave "502: server at capacity" and time-outs; two other Overpass servers timed out as well. The app waited 15 s for a position and 25 s for the map, then showed the failure for 2.6 s in a toast | `NativeBridge.fetchArea`: Overpass first with a 10 s budget, then the OpenStreetMap API (which answered in 2.6 s), then two more Overpass servers. Each stage is shown while it runs; a failure stays on the screen with the list of what was tried | **verified**: two bridges listed 25 s after the tap with the old 20 s budget; the budget is now 10 s |
| P-02 | A mapped bridge outline was read as a line | Buntun Bridge is drawn in OpenStreetMap as an outline (`man_made=bridge`) carrying the name, type, width and inventory length; the road is a second way. The app took the outline's 2,064 m perimeter as the length | `osm.describeBridges`: an outline gathers the road drawn inside it. Result: 1,022.3 m on the map, 1,103 m in the inventory tag, 9.6 m wide, steel truss | checked on the PC, **verified** on the phone (Site screen) |
| P-03 | The 3D view was fixed at one angle | The layer that holds the screens covered the canvas and took every touch | `#screens` no longer takes touches; only the visible panels do | **verified** with real touches (section 3) |
| P-04 | No 3D map | The twin drew a bridge from three numbers and a made-up valley | The site is cloned from the map: `MAP_CLONE.md` | **verified** for three bridges |
| P-05 | The default station sat on a pier | 0.5 of a 14-span bridge is the pier between spans 7 and 8 | The default is the middle of the span that holds the middle of the bridge (Buntun: S548, span 8) | **verified** |
| P-06 | A real node would have refused every command | The firmware accepts a POST only with the header `X-SHM-Request: local` (`web_server.cpp`, `postForm`); the app did not send it | The header is sent | **not verified**: no node. Found by reading the firmware |
| P-07 | Speech services invisible to the app | Since Android 11 an app must declare the services it looks for | `<queries>` for the recognition and text-to-speech services in the manifest | **verified**: both were found and used |
| P-08 | "Client error" counted as a fault | Cancelling the recogniser before speaking makes Android report a client error | An error within 1.5 s of the app's own cancel is ignored | **verified** in the event trace |
| P-09 | "No node is linked" right after start | A request made before the first look for a source | Requests wait for one look first | **verified** |
| P-10 | WebGL warning "Render count or primcount is 0" | Empty layers were drawn (a bridge with no joints, an area with no buildings) | Empty layers are not created | **verified**: no warning after the fix |
| P-11 | A short bridge filled the whole screen | The first view was fitted to the bridge alone | The first view takes in at least 75 m each way | **verified** (Carig Bridge 3) |
| P-12 | VIBE's panel was wider than the screen | A grid column grew with its content | `minmax(0, 1fr)` | **verified** |
| P-13 | The river vanished when Overpass answered | `out tags` leaves a relation's members out; the river is a relation | Relations are asked for with their members; a way cut by the box is read in pieces | checked on the PC with a real Overpass answer |
| P-14 | Android 15 and 16 | Edge-to-edge drawing and the new Back handling | The page is kept clear of the system bars with the insets Android reports; Back uses `OnBackInvokedCallback`; target API 36 | Back **verified** on Android 14; the rest **not verified** on 15 or 16 |

## 3. What was seen on the phone

| Check | Result |
| --- | --- |
| Start, Buntun pinned | twin built in 328 to 627 ms: 5,213 members, 1,221 buildings, 159,923 triangles, 9 draw calls |
| Frame rate | 112 to 121 frames per second at pixel ratio 2 (the phone's screen is 120 Hz) |
| One finger | the view turned (`phone-04-twin-free-camera-along-the-bridge.png`) |
| Two fingers apart | distance to the target 1,843 m to 449 m |
| Two fingers together | the target moved from (-1, 4) to (35, -12) m |
| Tap on the deck (a real touch, top view) | station moved to 0.2497 of the length: S255C, span 4 of 14 (`phone-05-...png`) |
| Bridges near me | consent dialog, position, Overpass timed out after 20.6 s, OpenStreetMap API answered in 2.6 s with 5.9 MB: two bridges within 1.5 km (`phone-08-...png`) |
| Clone and pin | Carig Bridge 3: 24.4 m, 17 m wide, girders, 1,125 buildings, built in 297 ms (`phone-09-...png`) |
| Search by name | "Magapit Bridge": two places; then four bridges; Magapit Bridge 360.6 m, suspension, cloned with a 600 m radius (`phone-10-...png`) |
| Simulated node | pre-check, ten windows, count, save: record with 2.38 Hz vertical; the app stayed at 114 frames per second at 30 times speed (`phone-11-...png`, `phone-12-...png`) |
| Colour of an extraction | the span under the device amber to red, the others green (`phone-06-...png`, `phone-07-...png`) |
| Microphone | in-app explanation, then Android's own dialog (answered "Only this time" for the test); the recogniser ran in a loop with no error (`phone-13`, `phone-15`, `phone-16`) |
| Spoken answers | text-to-speech bound to `com.google.android.tts`; events speaking, spoken, listening again |
| Back | from Settings to the Twin; the app stayed open |

## 4. Not verified, and why

| Item | Why |
| --- | --- |
| A person saying "Hey VIBE" | nobody spoke to the phone during the tests; a sentence spoken by the PC's synthetic voice was not picked up |
| The node | there is no hardware yet |
| An Overpass answer on the phone | the server timed out each time; its format was checked on the PC |
| Android 15, 16, other phones, tablets | one phone at hand |
| Long use, battery, heat | not measured |

## 5. How to repeat

1. `Build_And_Install_Android_App.bat` with the phone connected.
2. On the PC, the checks in `../tools/README.md` (no phone needed).
3. To look inside the running app: `edge://inspect`, then `span.twin.stats()`, `span.state`, `span.link.status`.
