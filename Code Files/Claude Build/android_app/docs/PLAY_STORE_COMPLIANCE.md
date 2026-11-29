---
title: SPAN - Google Play and legal readiness
type: checklist
project: SHM-Capstone / Claude Build
status: built to pass, not submitted; five items need the owner
updated: 2026-11-28
tags: [shm-capstone, android, google-play, privacy, legal, compliance]
---

# Google Play and legal readiness

Nothing here is legal advice, and the Play policies change. The policy points below were looked up on 2026-11-28; two
of them come from third-party summaries, not from Google's own pages, and are marked. Check each in the Play Console
before submitting.

## 1. What is already in the app

| Requirement | In SPAN 0.2.0 |
| --- | --- |
| Target API level (new apps had to target Android 16, API 36, from 31 August 2026 according to a third-party summary: **verify in the Play Console**) | `targetSdk = 36`, `compileSdk = 36`, `minSdk = 26` |
| Edge-to-edge drawing from API 35 | the page is padded with the insets Android reports (`MainActivity.keepClearOfSystemBars`) |
| Back handling from API 36 | `OnBackInvokedCallback`, `android:enableOnBackInvokedCallback="true"` |
| Privacy policy inside the app | Settings, Privacy and legal |
| Prominent disclosure and consent before a sensitive permission (Google: "Best practices for prominent disclosure and consent") | the app's own explanation with a Continue button comes **before** Android's permission dialog, separately for location and for the microphone (`about.js`, `DISCLOSURE`) |
| Permissions kept to what is used | location (foreground, one fix), microphone (foreground), internet, network and Wi-Fi state. No background location, no storage permission, no contacts, no phone state |
| Files without a storage permission | exports go through Android's own "save as" chooser |
| No cleartext traffic | allowed only to the node's own address `192.168.4.1` (`res/xml/network_security_config.xml`) |
| No code loaded from the internet | the WebView shows bundled pages only and blocks every other host |
| Debugging off in release | WebView debugging is on only when the build is debuggable |
| Open-source notices | Settings, Privacy and legal: three.js (MIT), the two fonts (OFL), OpenStreetMap (ODbL), each readable |
| Map attribution | "(c) OpenStreetMap contributors" on the Site screen, on the Twin and in Settings |
| 16 KB memory pages (applies to apps with native libraries: **verify**) | the app has no native library |
| Deleting data | Settings, About, "Erase everything on this phone" |
| Not a safety device | stated in Settings and by VIBE; no screen rates a bridge |

## 2. What only the owner can do

| No. | Needed | Why |
| --- | --- | --- |
| 1 | **A public web address for the privacy policy** and a contact e-mail | Play requires a link in the Console; the text in `about.js` can be copied to a page (GitHub Pages is enough). The app says "TO CONFIRM" where the address belongs |
| 2 | **Permission from Cagayan State University, the College of Engineering and Architecture and JIECEP** to show their seals in a published app | the seals are theirs. In a thesis demonstration this is acknowledgement; in a public listing it can read as endorsement. Ask, or remove the three images from `www/img/` and `about.js` before publishing |
| 3 | Confirm the credit line, including the adviser's name | it was taken from the paper's approval sheet |
| 4 | A Play developer account, a signed release (`.aab`) with Play App Signing, a closed test (a third-party summary says 12 testers for 14 days for new personal accounts: **verify**) | account matters |
| 5 | The Data safety form | answers proposed in section 3 |

## 3. Proposed Data safety answers

| Data | Collected? | Shared? | Notes for the form |
| --- | --- | --- | --- |
| Approximate and precise location | used, **not stored by the developer** | sent to OpenStreetMap services as a map area to fetch the map | purpose: app functionality; optional; the user can search by name instead |
| Audio (voice) | **not collected by the app** | processed by the phone's own speech service | declare according to Google's current wording for on-device speech services; the app stores and transmits no audio itself |
| Names typed by the user (operator) | kept on the device only | no | leaves the phone only in a file the user exports |
| App activity, identifiers, diagnostics | no | no | no analytics, no advertising identifier, no crash reporting |

Data is not sold. There is no account, so there is no account deletion to offer; local data is erased in Settings.

## 4. Other points of law and courtesy

- **OpenStreetMap**: the attribution is shown; the fall-back use of the editors' API is explained in `MAP_CLONE.md`.
- **Nominatim**: one request per press of Search, with an identifying User-Agent, as its usage policy asks.
- **Speech**: Android's speech services are used as provided; the app adds no recording.
- **Bridge access**: the app gives no right to work on a bridge. The request letter to DPWH is in
  `Documents/Letters/DPWH Bridge Access Request/`.
- **Data Privacy Act of 2012 (Republic Act 10173)**: the app handles almost no personal data (an operator's name,
  typed by that person, kept on their own phone). If sessions with names are ever gathered from several operators
  into one place, that collection needs its own notice.
