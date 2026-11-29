---
title: SPAN - VIBE, the voice assistant
type: design-note
project: SHM-Capstone / Claude Build
status: rules and notes, on the phone; listening and speaking verified on the phone, a spoken "Hey VIBE" not yet
updated: 2026-11-28
tags: [shm-capstone, android, assistant, voice, vibe]
---

# VIBE: Vibration Inspection & Bridge Evaluation

VIBE is the assistant of the app, named and woken the way RAMS is in the Road Accident Monitoring System. It is
**a set of rules and notes that runs on the phone. It is not a trained language model**, it says so when asked, and
it never says whether a bridge is safe.

## 1. Parts

| Part | File | What it does |
| --- | --- | --- |
| Ears and voice | `java/.../VoiceEngine.kt` | Android's own `SpeechRecognizer` and `TextToSpeech`. Reports what was heard; speaks what it is given |
| Its name | `www/js/vibe.js`, `heardName` | decides whether "hey vibe" was said |
| Understanding | `vibe.js`, `understand` | turns a phrase into one of about thirty requests |
| Doing | `www/js/app.js`, `actions` | the same functions the buttons call |
| Notes | `vibe.js`, `NOTES` | thirteen notes written from the project's documents, each with a short spoken form |

## 2. Hearing its name

Speech services seldom write "vibe" as it is said, least of all with a Filipino accent, where v and b, f and p lie
close. After a clear greeting (hey, hi, hello, okay, yo, hoy, uy, high, ay) these are all taken as the name:
vibe, vibes, vybe, vaib, vive, bibe, bive, baib, five, vine, hive, vice, wipe, wife, vape, babe, bae, vi, v, 5.
The name alone (vibe, vibes, vybe) also wakes it. A sentence such as "the vibration is high" or "I have a wife" does not.

Whatever follows the name in the same breath is taken as the request: "Hey VIBE, open the twin".

## 3. What it understands

| Say | It does |
| --- | --- |
| Open the twin / go to records / open settings / show the guide | changes screen |
| Top view / side view / deck view / show the whole bridge / zoom to the station | flies the camera |
| Move the device to mid-span / to 365 metres / to span 5 / to forty percent / to the left side | sets the station and says if it is over a pier |
| Check the sensors / start recording / stop recording | the node's pre-check, start, stop |
| **Run a session for me** | pre-check, start, minute reports, then asks for the vehicle count |
| Add one vehicle / add three trucks / minus one / set the count to 17 / how many vehicles | the tally |
| Save / save with 42 vehicles | finalises and copies the session to the phone's records |
| What is the status / how much time is left | reads the node's state |
| What is the result / explain it / is it normal | reads the last session; the engineer's reading |
| Use the simulated node / use the real device / thirty times faster / real time | the source |
| Find bridges near me / use Buntun Bridge / refresh the map | the Site screen's work |
| Export the records | the CSV file |
| Stop listening / be quiet / say that again | itself |
| Anything else | answered from the notes, or "I have no note on that" |

## 4. The automatic session

"Run a session for me" needs a pinned bridge and a source (the node, or the simulated node). VIBE runs the ten-second
pre-check, starts the recording if it passed, reports after minutes 1, 5 and 9, and when the ten minutes are stored
asks for the vehicle count. It does **not** invent the count: the person says the number, says "save" to use the
tally made by voice or by the plus button, or types it. The count decides the traffic group, so it stays with a person.

## 5. Privacy

Listening happens only while the app is open and only after the person has agreed on the app's own explanation
screen and then to Android's permission. Sound is turned into text by the speech service installed on the phone
(on the test phone, Google's). With an offline language pack that stays on the phone; without one the service may
use its servers. The app receives text, keeps no audio, and has no network code for speech of its own.

## 6. What was checked

| Check | Result |
| --- | --- |
| `node tools/check_vibe.mjs` | 118 of 118: 22 name phrases, 78 requests, 8 numbers, 9 notes, 1 remainder |
| On the phone: permission path | the app's explanation, then Android's dialog |
| On the phone: listening loop | starting, listening, hearing, thinking, listening again, for minutes, with no error in the log |
| On the phone: speaking | bound to the phone's text-to-speech; "speaking" then "spoken", then listening again |
| On the phone: a request typed or called | "run a session for me", "save", "where do I place the node" all acted and answered |
| **A person saying "Hey VIBE"** | **not checked.** Nobody spoke to the phone; the PC's synthetic voice was not picked up |

So the first thing to try by hand: Settings, VIBE, "Listen for Hey VIBE" on, then say "Hey VIBE, top view". If the
name is not caught, look at what the phone wrote (the grey line in VIBE's panel shows it as you speak) and add that
spelling to `NAME` in `vibe.js`; `tools/check_vibe.mjs` keeps the rest from breaking.

## 7. Limits, and what comes next

- Rules cover the phrasings listed in the check file and their near relatives; an unusual sentence falls through to
  the notes.
- English only. Filipino words are accepted in a few places (salamat, oo, hindi).
- A trained replacement is planned in `AI_PLAN.md`: a small intent model taught by a strong model's paraphrases,
  as RAMS was. The 78 request phrases in `tools/check_vibe.mjs` are the seed of its test set.
