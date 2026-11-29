---
title: SPAN - Android companion app
type: folder-readme
project: SHM-Capstone / Claude Build
status: version 0.2.0 runs on the owner's phone (Infinix X6851B, Android 14); no real node has been linked to it yet
updated: 2026-11-28
tags: [shm-capstone, claude-build, android, app, webview, three-js, vibe, openstreetmap]
---

# SPAN - Android companion app for the SHM node

> ICM: L3 reference of vault stage `.obsidian-vault/12-claude-build-app-ai/CONTEXT.md`.  
> **Input**: a bridge chosen on the phone, the node's web routes (`../firmware/README.md`).  
> **Output**: a debug APK (`app/build/outputs/apk/debug/app-debug.apk`, 2,139,718 bytes) and the notes in `docs/`.

Package `com.shmcapstone.span`, version 0.2.0, Android 8.0 (API 26) and newer, target API 36. Android only.

![Eight screens on the phone](docs/screens/overview-phone.png)

## State, in one table

| Part | State | Evidence |
| --- | --- | --- |
| Buntun Bridge, built in, no connection | **works on the phone** | `docs/screens/phone-03-twin-buntun-whole-bridge.png`; built in 0.3 to 0.6 s, 112 to 121 frames per second |
| Free 3D camera (turn, move, zoom, tap the deck) | **works on the phone**, with real touches | `docs/PHONE_TEST_LOG.md`, section 3 |
| Finding and cloning any other bridge | **works on the phone**: Carig Bridge 3 (girders) and Magapit Bridge (suspension) were cloned live | `docs/screens/phone-09-...png`, `phone-10-...png` |
| Working without the device | **works on the phone**: a whole ten-minute session on the simulated node, saved, read | `docs/screens/phone-11-...png`, `phone-12-...png` |
| VIBE, the voice assistant | listening loop and spoken answers **work on the phone**; a person saying "Hey VIBE" has **not** been tried | `docs/VIBE_ASSISTANT.md`, section 6 |
| Link to a real node | **not verified**: there is no node yet | the firmware's routes were read and matched; `docs/PHONE_TEST_LOG.md`, P-06 |
| Other phones, Android 15 and 16, a release build | **not verified** | |

## What it does

| Screen | What is on it |
| --- | --- |
| **Site** | Pin the bridge: Buntun Bridge with one tap (its map ships in the app), bridges near you, or a search by name. Choose how much of the surroundings to clone (300 m to 1.5 km). Or pin by hand from a length, a width and a structure type |
| **Twin** | The bridge drawn member by member on its real centre line, standing in a hologram of its surroundings: river, banks, roads and building outlines at their real size. One finger turns, two fingers move and zoom, a tap on the deck sets the device station. While a session records, the span under the device turns from green to amber and red |
| **Session** | Pre-check, start, stop and save through the node's own routes, or "Run a session for me". A ring for the ten minutes, the ten windows, the frequency table, the vehicle tally. Works on the node or on the simulated node |
| **Records** | Every finished session kept on the phone by bridge and station, each with an **engineer's reading**; export to CSV. Below it, what the node itself holds |
| **Settings** | The guide in pictures (app and device), VIBE, the source of the numbers, the downloaded maps, credits, privacy and legal, about |
| **VIBE** (the round button, top right) | The assistant: say "Hey VIBE" or type. It opens screens, changes the view, moves the device, runs a session, counts vehicles, saves, and explains a result |

## Internet: once per bridge

| Needs the internet | Works without |
| --- | --- |
| Finding and cloning a bridge other than Buntun (one or two requests to OpenStreetMap services). The answer is kept on the phone | Everything else: Buntun Bridge, the 3D view, sessions, records, the simulated node, VIBE's understanding and its notes |

The speech service of the phone may itself use the internet to turn speech into text (`docs/VIBE_ASSISTANT.md`).

## Without the device

With the source on "Auto" the app looks for the node at `192.168.4.1`. While none answers it runs a **simulated
node** inside itself: the three files of the PC simulator (`../simulator/js/engine.js`, `node.js`,
`generated/firmware.js`), unchanged, in a Web Worker. That is the firmware's arithmetic fed by a made-up signal.
The chip in the top bar then reads "Simulated", the Session screen carries a banner, and every record it makes is
tagged SIMULATED and is never compared with a real one. Simulated time can run 1, 10 or 30 times faster.

## Build and install over USB

1. On the phone: Developer options, USB debugging on. Connect it and choose "File transfer".
2. Double-click `Build_And_Install_Android_App.bat`. It looks for adb, Java 17 and the Android SDK, builds the APK,
   installs it and opens the app. It says what is missing if something is.

Needs JDK 17 and the Android SDK with platform 36 in `%LOCALAPPDATA%\Android\Sdk`. On this PC Gradle 9.3.1 and the
Android Gradle plugin 9.1.1 were already in Gradle's cache and the build ran with `--offline`.

A debug build can be inspected from the PC while it runs on the phone: open `edge://inspect` or `chrome://inspect`.
The program's parts are then reachable as `window.span`. A release build cannot be inspected.

## How it is made

One Android activity holding a WebView. The interface is HTML, CSS and JavaScript in `app/src/main/assets/www/`,
served to the WebView from inside the APK; no page is loaded from the internet. There are no third-party Android
libraries. 3D drawing: three.js 0.187 (MIT). Fonts: Plus Jakarta Sans, IBM Plex Mono (OFL).

| File | Role |
| --- | --- |
| `www/index.html`, `styles.css` | the frame of the five screens, the assistant's panel, dialogs |
| `www/js/app.js` | the program: screens, state, the session, what VIBE can do |
| `www/js/geo.js`, `osm.js` | metres from latitude and longitude; from OpenStreetMap data to bridges, roads, buildings, water |
| `www/js/mapdata.js` | getting and keeping the map of a site; the built-in Buntun extract |
| `www/js/bridge-model.js` | the bridge member by member (truss, girders, arch, suspension, cable-stayed) |
| `www/js/twin.js` | the 3D scene, the free camera, the station, the motion and colour of an extraction |
| `www/js/device.js` | the node or the simulated node, one interface |
| `www/sim/` | the simulated node: copied from `../simulator` by `tools/sync_simulated_node.py`, not edited here |
| `www/js/records.js`, `engineer.js` | the phone's records; the engineer's reading |
| `www/js/vibe.js` | the assistant: its name, what it understands, its notes |
| `www/js/guide.js`, `about.js` | the guide's drawings; credits, privacy and legal text |
| `www/js/native.js` | the door to Kotlin, with stand-ins for a desktop browser |
| `www/data/buntun.json` | the built-in map of Buntun Bridge (354 KB), made by `tools/make_bundled_site.mjs` |
| `java/.../MainActivity.kt` | the WebView, the system bars, Back |
| `java/.../NativeBridge.kt` | location, the map download with its fall-backs, the node's Wi-Fi, storage, files |
| `java/.../VoiceEngine.kt` | speech recognition and text-to-speech |

## Read next

| For | Open |
| --- | --- |
| What was wrong, what was fixed, what was seen on the phone | `docs/PHONE_TEST_LOG.md` |
| How a site is cloned, what is real and what is estimated | `docs/MAP_CLONE.md` |
| VIBE: what it hears and does, and its limits | `docs/VIBE_ASSISTANT.md` |
| The engineer's reading: formulas, sources, what is still to be checked | `docs/ENGINEERING_INTERPRETATION.md` |
| Google Play: what is ready and what is missing | `docs/PLAY_STORE_COMPLIANCE.md` |
| Interface references, performance budget | `docs/DESIGN_NOTES.md` |
| The trained assistant that is planned, and data for it | `docs/AI_PLAN.md`, `docs/AI_DATASETS.md` |
| The checks that run on the PC | `tools/README.md` |

## Not verified

- A real node: joining its Wi-Fi, the session posts (which need the header `X-SHM-Request: local`, now sent), the
  session files. Nothing of this could be tried without hardware.
- A person speaking to VIBE. The recogniser runs and reacts to sound, and the answers are spoken, but no spoken
  "Hey VIBE" was heard in the tests (the PC's own synthetic voice was not picked up).
- Any phone other than the Infinix X6851B; Android 15 and 16 (edge-to-edge and the new Back handling are written for
  them but were only run on Android 14); tablets; a signed release build.
- A successful answer from an Overpass server on the phone: during the tests Overpass timed out every time and the
  OpenStreetMap API answered instead. The Overpass format itself was checked on the PC with two real answers.
