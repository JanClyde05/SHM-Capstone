---
aliases: [Claude Build app, SPAN app, SHM AI plan]
tags: [claude-build, android, app, ai, datasets, icm-l2]
updated: 2026-11-28
---

# Claude Build — SPAN App and AI Plan

> Stage 12 | ICM L2 Contract  
> **Input**: The node's web routes ([[11-claude-build-firmware/CONTEXT|11 Firmware]]); a bridge's position, length, width, type  
> **Output**: Android app `Code Files/Claude Build/android_app/` (SPAN 0.2.0, on a phone), a plan for on-device AI, a list of candidate data sets

**SPAN 0.2.0 runs on one phone (Infinix X6851B, Android 14) with its built-in simulated node. It has never talked to a real node. No model of any kind is trained: VIBE is rules and notes.**

## App

| Fact | Value |
|------|-------|
| Package / Android | `com.shmcapstone.span` 0.2.0, API 26+ (target 36), Android only; debug APK 2,139,718 bytes |
| Shape | One activity + WebView; HTML/CSS/JS inside the APK; three.js 0.187 bundled; no third-party Android libraries |
| Internet | **Once per bridge**: the map of the site from OpenStreetMap (Overpass, then the OSM API as fall-back), kept on the phone. Buntun Bridge ships inside the app. Everything else is offline |
| Node link | `http://192.168.4.1/` on the node's own Wi-Fi; every POST carries `X-SHM-Request: local` (**not verified: no node**) |
| Without the device | The PC simulator's three files run unchanged in a Web Worker: a simulated node. Records are tagged SIMULATED and kept apart |
| Install | `Build_And_Install_Android_App.bat` (adb, JDK 17, Android SDK 36) |

| Screen | Does |
|--------|------|
| Site | Pin Buntun Bridge, bridges near you, or search by name; clone 300 m to 1.5 km of surroundings; or pin by hand |
| Twin | The bridge member by member on its mapped centre line, in a hologram of river, roads and buildings. **Free camera**: one finger turns, two move and zoom, a tap on the deck sets the station. The span under the device goes green → amber → red while recording |
| Session | Pre-check, start, stop, save through the node's routes, or "Run a session for me"; ten windows; vehicle tally |
| Records | Every session by bridge and station, with an **engineer's reading** (period, shift, equivalent stiffness change, span plausibility); CSV export |
| Settings | Guide in pictures (app and device), VIBE, source of the numbers, maps, credits (owner, CSU, college, JIECEP), privacy and legal |
| VIBE | "Hey VIBE" or typed: opens screens, moves the view and the station, runs a session, counts vehicles, explains a result. About 30 requests, 13 notes. **Never says safe or damaged** |

## Seen On The Phone (2026-11-28)

| Check | Result |
|-------|--------|
| Twin of Buntun Bridge | built in 0.3–0.6 s: 5,213 members, 1,221 buildings; 112–121 frames per second |
| Map clone | Carig Bridge 3 and Magapit Bridge cloned live; Overpass timed out, the OSM API answered in 2.6 s |
| Simulated session | pre-check, ten windows, save: 2.38 Hz vertical; app stayed at 114 fps at 30× |
| VIBE | listening loop and spoken answers ran without error; typed requests acted |
| **Not seen** | a person saying "Hey VIBE" · a real node · Android 15/16 · a release build |

Evidence and the 14 problems found and fixed: `android_app/docs/PHONE_TEST_LOG.md`.

## AI Ideas (`docs/AI_PLAN.md`) — training by distillation as in RAMS

| # | Idea | Needs first |
|---|------|-------------|
| A | Window quality check (flag, never drop) | labelled windows |
| B | Traffic from vibration | sessions with vehicle tally |
| C | Mode tracker across sessions | ≥ 10 sessions at one station |
| D | Drift with weather and traffic removed | months of sessions + temperature |
| E | Placement coach | rules, then data |
| F | Field assistant that talks (retrieval + small model) | the notes, a question set |
| G | A or B inside the ESP32-S3 | A or B working on the phone |

Order: **F → A → B**; C, D, E wait for data. Hard rule: no model may say the bridge is safe or damaged.

## Data Sets (`docs/AI_DATASETS.md`) — leads from a web search, nothing downloaded

| Set | Reported content | Access |
|-----|------------------|--------|
| Z24 (KU Leuven) | long-term monitoring + 17 damage scenarios, 100 Hz | registration, non-commercial |
| KW51 (Zenodo 3745914) | 15 months, accelerations, strains, temperature, train passages | CC BY-NC-SA 4.0 |
| Vänersborg (Zenodo 8300495) | steel bascule bridge, before/after a confirmed crack, 200 Hz | CC BY 4.0 |
| IPC-SHM 2020 | labelled data faults on a long-span bridge | **not confirmed** |
| NuBe-DBBM (Zenodo 7741092) | simulated drive-by, 518,400 crossings | CC BY 4.0 |
| Railway drive-by (Zenodo 19046962) | five steel railway bridges | open, licence not reported |
| SCSHM benchmark | strain + truck pictures, 3,300 crossings | on request |

None is a road bridge measured with low-cost MEMS sensors; none replaces this project's own sessions. Before use: read each licence, resample to 100.16 SPS, add this node's noise (138 / 276 µg/√Hz).

## Not Verified

The app with a real node · a spoken "Hey VIBE" · other phones and Android versions · four of the engineer's reading's sources (`docs/ENGINEERING_INTERPRETATION.md`) · every data set entry (licence, size, download).

## Read Next (L3)

- `Code Files/Claude Build/android_app/README.md`
- `Code Files/Claude Build/android_app/docs/PHONE_TEST_LOG.md` — what was wrong, what was fixed, what was seen
- `Code Files/Claude Build/android_app/docs/MAP_CLONE.md` · `VIBE_ASSISTANT.md` · `ENGINEERING_INTERPRETATION.md` · `PLAY_STORE_COMPLIANCE.md`
- `Code Files/Claude Build/android_app/docs/AI_PLAN.md`
- `Code Files/Claude Build/android_app/docs/AI_DATASETS.md`
- `Code Files/Claude Build/android_app/docs/DESIGN_NOTES.md`

## Links

- [[09-claude-build-overview/CONTEXT|09 Overview]] · [[11-claude-build-firmware/CONTEXT|11 Firmware + Simulator]] · [[14-claude-build-graphs/CONTEXT|14 Graphs]]
- [[08-ai-integration]] — AI gateways for querying this vault (a different topic: not the app's AI)
- [[03-visualization]] — the earlier web dashboard's shaders (not this app)
