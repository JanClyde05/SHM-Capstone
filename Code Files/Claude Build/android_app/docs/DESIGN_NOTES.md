# SPAN - design notes

## 1. What the interface is modelled on

The brief: the neon-green hologram look of the RAMS road corridor, the live measurement in orange and red on top of
it, animations throughout, and not a generic "AI-made" app. The references below came from a web search on
2026-11-27 (pages not read first-hand); they were used for direction, not copied.

| Reference | What was taken from it |
| --- | --- |
| Flighty (Apple Design Award 2023, Interaction) | One live object, one timeline. The session screen is a single ring with the ten windows on it, and the numbers that matter in large type |
| Tesla app | The product itself, in 3D, is the home screen. Here the bridge is |
| Windy | Layers on a dark map, switched on only when wanted. The twin shows structure first, the ripple only while recording |
| Oura | Progressive disclosure: one finding in plain words, the table behind it one tap away |
| Material Design, WCAG | Touch targets of at least 48 dp; body text at a contrast of at least 4.5 : 1 on the dark background |

Rules that follow from the brief:
- Two families of colour and no more. Green and teal are structure and "all well". Amber and red are the measurement
  and anything that needs attention. Nothing else is coloured.
- Numbers in a monospaced face (IBM Plex Mono) so that they do not jump as they change; text in Plus Jakarta Sans.
- No decoration that carries no information: no gradients behind text, no stock icons in circles, no cards inside
  cards. Motion shows state (recording, settling, done), and stops when the screen is not visible.
- The demonstration feed is marked on every screen it feeds (amber "Demo feed" chip). The assistant is marked as rule-based.

## 2. Performance budget

The 3D view is the only heavy part. It is a point cloud drawn in one draw call, with the animation in the shader.

| Measure | How |
| --- | --- |
| Number of points | Chosen once at start: 52,000 on a phone with a dense screen and six or more processor cores, 26,000 otherwise. **It is not lowered when frames turn out slow**; that is worth adding after the first phone test |
| Pixel ratio | Capped at 2 (1.5 on the lower tier), so that a 3x screen does not draw nine times the pixels |
| Frame rate | Rendering pauses when the Twin screen is hidden or the app is in the background |
| Memory | No textures, no models to download: the bridge is generated from a handful of numbers |
| APK size | 1.5 MB, of which most is three.js and the two fonts |

Not measured on any phone. The first thing to do on a low-cost phone is to open the Twin screen and watch the frame
rate for a minute while a demo session runs.

## 3. Problems to expect, and what is in place

| # | Problem | In place | Still to see |
| --- | --- | --- | --- |
| 1 | The node's Wi-Fi has no internet, so Android keeps using mobile data and the app cannot reach `192.168.4.1` | Requests are bound to the Wi-Fi network (`NativeBridge.kt`) | On a phone, with mobile data on |
| 2 | Android blocks plain HTTP | Allowed for `192.168.4.1` only | - |
| 3 | The node allows two Wi-Fi clients and one of them may be a laptop on the dashboard | The app reads; it starts or stops a session only on a tap | Two clients at once |
| 4 | No GPS fix inside a vehicle or under a deck; location permission refused | Manual pin on the Site screen; last site kept | - |
| 5 | OpenStreetMap may not have the bridge, or may have it as several pieces, or without a width | Manual pin with name, length and deck width typed in; a width that is not in the map data is estimated and shown as "(estimated)" | Buntun Bridge itself |
| 6 | The public Overpass servers limit and sometimes refuse requests | One request per search, the answer cached on the phone | Behaviour on a refusal |
| 7 | The 3D bridge is generated from a few numbers. It is not a survey and not to scale in detail | Said on the Twin screen; the station is stored as a fraction of the span, not as coordinates | - |
| 8 | Old or weak phones: slow WebGL, or none | Two point budgets. **Nothing is in place for a phone without WebGL**: the Twin screen would stay empty; the other screens do not depend on it | Low-cost phones; add a message for the no-WebGL case |
| 9 | The Android System WebView on the phone is old | Minimum Android 8; nothing newer than widely supported JavaScript | Android 8 and 9 phones |
| 10 | The phone sleeps or the app is closed during a ten-minute session | The recording runs on the node, not on the phone; the app reads the state again when it returns | - |
| 11 | A formal session needs the configuration frozen on the node and the same station and orientation every time | The session screen shows pilot or formal and the station of the twin | That the two always agree |
| 12 | The node has no clock of its own | The app sends the phone's time (`epoch`) with its session requests and the firmware sets its clock from it (`timebaseSetEpoch`) | That a session started from the app carries the right date |
| 13 | Heat and battery during long field days | Rendering pauses when hidden | - |

## 4. Problems met while building it

| Problem | How it was noticed | Fix |
| --- | --- | --- |
| The 3D view stayed black in the desktop preview: the vertex and the fragment shader declared the same uniform with different precision | The browser's shader error | One precision statement for both |
| A fade used `smoothstep` with its two edges the wrong way round, which is undefined and looked different between renderers | The ripple's edge was hard in one preview and soft in another | Edges in rising order, the result inverted |
| Text in a narrow column pushed its grid wider than the screen | The screenshots at phone width | `minmax(0, 1fr)` columns and `min-width: 0` on the children |
| The local preview server's log filled the tool output | - | Server output sent to a file |

All four were found in the desktop preview. A phone may show others.

## 5. Version 0.2.0 (2026-11-28): what changed in the design

Measured on the owner's phone (Infinix X6851B, Android 14, WebView 157), not in a desktop browser.

| Subject | Version 0.1.0 | Version 0.2.0 |
| --- | --- | --- |
| The bridge | a cloud of points from three numbers | 5,213 boxes for Buntun Bridge, one instanced draw call, edges drawn in the fragment shader so a member stays a crisp line at any distance |
| The surroundings | a made-up valley | river, banks, roads and 1,221 building outlines from the map, in metres; ground and water in one shader |
| The camera | could not be moved (the screens' layer took the touches) | free: one finger turns, two move and zoom; five named views fitted to the part of the picture the panels leave free |
| Cost of a frame | not measured | 9 draw calls, 159,923 triangles, 112 to 121 frames per second at pixel ratio 2 |
| Building the scene | not measured | 0.3 to 0.6 s on the phone |
| The assistant | a tab of notes | VIBE: a round button in the top bar on every screen, voice or typing |
| Tabs | Site, Twin, Session, Records, Assist | Site, Twin, Session, Records, Settings |
| Colour | cyan and amber | green for the bridge, cyan for the surroundings and the interface, amber to red for what is being measured |

What section 2's budget assumed and what turned out: the 3D view is far inside the budget on this phone, so no
detail had to be dropped. If a slower phone falls under about 37 frames per second the picture's resolution is
lowered in steps; members are never removed. Not yet tried on a slower phone.

Problems of this version and their fixes are in `PHONE_TEST_LOG.md`.
