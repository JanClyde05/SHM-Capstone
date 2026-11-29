# SPAN - what AI is worth building, and how to train it

A proposal, written 2026-11-28. **No trained model in this file exists yet.** Since version 0.2.0 the app carries
VIBE (`www/js/vibe.js`, described in `VIBE_ASSISTANT.md`): a voice assistant made of written rules and notes, with
118 checked phrases (`tools/check_vibe.mjs`). It replaces "rules-0" (`assistant.js`, removed) and is the baseline any
model below has to beat. Those 118 phrases are the first test set for idea F.

The training approach is the one of the RAMS project: a strong model does the teaching, a small model that fits on
the phone or on the node does the work, and it runs with no network.

Public data sets that could train or test these ideas, and what none of them can replace: `AI_DATASETS.md`
(added 2026-11-28; leads from a web search, nothing downloaded).

## 0. Ground rules that come from the research itself

1. The study extracts and tracks natural frequencies as a screening aid. It does not diagnose damage. No model here
   may say "the bridge is safe" or "the bridge is damaged", in any wording.
2. The approved method stays as it is: ten one-minute windows, symmetric Hann window, the median of ten valid
   windows, the validity rules written in the firmware. A model may **flag** a window or a session for a person to
   look at. It may not drop data or change a result on its own.
3. Every result stored with a model's output also stores the model's name and version.
4. A model is only as good as its labels. Until there are field recordings with labels, everything trained is
   trained on simulation and must be called that.

## 1. The ideas

| # | Idea | Input | Output | Runs on | Needs first |
| --- | --- | --- | --- | --- | --- |
| A | **Window quality check** | one 60 s window, 3 sensors × 3 axes at 100 Hz | usable / look at it, with the reason (impact, dropout, clipping, mount ringing, nobody crossing) | phone, later the node | a few hundred labelled windows |
| B | **Traffic from vibration** | the same window | vehicle passes in the window, light / heavy mix | phone | sessions with the manual vehicle tally the method already asks for |
| C | **Mode tracker** | the peaks of each window across a session and across sessions | which peak belongs to which mode family, so that "the first mode" is the same peak every day | phone | 10 or more sessions at one station |
| D | **Baseline drift with weather and traffic taken out** | session frequencies, deck temperature, time of day, traffic estimate from B | how far today's value is from what this temperature and traffic would explain | phone or PC | months of sessions; a temperature reading |
| E | **Placement coach** | the pinned bridge (span, type), the station chosen on the twin, the pre-check windows | "move toward mid-span", "this axis sees almost nothing", "the mount rings at 38 Hz" | phone | rules first, data later |
| F | **Field assistant that talks** | a typed or spoken question, the live status, the project's notes | a short answer grounded in the notes, or "I cannot answer that" | phone | the notes (exist), a question set |
| G | **A or B inside the ESP32-S3** | as A or B | a flag in the session record even with no phone | node | A or B working on the phone first |

What I would build, in this order: **F**, because you asked for an assistant and it needs no field data; **A**,
because it protects every later result; **B**, because the labels come for free from the vehicle tally. C, D and E
wait for data. G is a port, not a new model.

## 2. The assistant (F), by distillation

**Why not simply put a large model on the phone:** it does not fit and it must work on a bridge with no signal.
**Why not only rules:** rules-0 answers only what was foreseen.

Design: retrieval first, a small model second.

1. **Knowledge pack.** The project's own documents cut into short passages: the method, the firmware's messages
   and routes, the troubleshooting notes, the placement notes. A few hundred passages. Stored in the app.
2. **Retrieval on the phone.** For a question, find the three or four passages that match (word-based search is
   enough at this size; a small embedding model is an option). The live status is added as one more passage.
3. **Teacher.** A strong model, on the PC, is given each passage and asked for questions a field user would ask,
   the answer supported by that passage alone, and questions that must be refused (safety verdicts, anything not in
   the notes). Target: 3,000 to 5,000 pairs. A person reads at least one in ten and throws out what is wrong.
4. **Student.** A small instruction-following language model of a few hundred million to about one and a half
   billion parameters, fine-tuned (low-rank adapters) on those pairs in the form "passages + question -> answer",
   then quantised to 4 bits. Expect 0.3 to 1 GB in the phone's storage. **I have not tested any such model on a
   phone; the size class is the plan, the model is to be chosen on the day from what is current and licensed for
   this use.**
5. **Running it.** An on-device runtime for language models on Android (llama.cpp's Android build or Google's
   on-device LLM inference API are the two usual routes), called from `NativeBridge.kt`. The model file is
   downloaded once, like the bridge.
6. **Test before it replaces rules-0.** 200 questions it has never seen, a third of them questions that must be
   refused. Score: answer supported by the passages (yes or no), refusal when due, time to first word and memory
   on a mid-range phone. It ships only if it beats rules-0 on the first two and stays usable on the third.

Fallback that must stay: if the model is missing or too slow, the app answers with rules-0.

## 3. The motion models (A, B), by distillation

The RAMS pattern again, on signals instead of words.

1. **Data before any field work: simulation.** `PCB Files/Claude Build/tools/sim_signal_chain.py` already makes a
   bridge-like signal with the sensor's real noise level through the board's filter chain. Extend it to produce
   windows with known faults: an impact, a gap, clipping, a ringing mount, no traffic. That gives unlimited labelled
   windows, and they are **synthetic**. Since 2026-11-28 the simulator (`Code Files/Claude Build/simulator/`) makes
   whole sessions the same way and saves their summary, window table and raw record. Public records from other
   bridges can be added for practice: `AI_DATASETS.md`.
2. **Field data.** Every session already stores raw 100 Hz records. The app adds what a model needs: the vehicle
   tally per window, a one-tap label on a window ("truck", "impact", "nothing passing"), the station, the weather
   note.
3. **Teacher.** A large model on the PC that sees everything: full-resolution spectrograms of all nine axes, the
   neighbouring windows, the session notes. It can be an ensemble; it only has to be right, not small.
4. **Student.** A small one-dimensional convolutional network of some tens of thousands of weights, 8-bit, trained
   on the teacher's graded outputs rather than on the hard labels alone. Input: one window, decimated. It runs in
   the app (a WebAssembly or TensorFlow Lite runtime), and is small enough for the ESP32-S3 later.
5. **Test.** Agreement with a person on windows from sessions the model never saw, and from a day it never saw.
   For B: the count against the manual tally, per window.

## 4. What each idea must not be mistaken for

| Idea | It is | It is not |
| --- | --- | --- |
| A | a second pair of eyes on window quality | a filter that silently removes windows |
| B | an estimate of traffic to explain scatter | a traffic counter of record |
| C | bookkeeping of peaks | modal analysis: with three nearby sensors no mode shape is measured |
| D | a number that says "unusual for these conditions" | a damage alarm |
| E | advice on getting a clean signal | a structural survey |
| F | a way to find what the notes say | an engineer |

## 5. What to prepare now, at no cost

- Keep every raw file. Never purge raw data from sessions that carry a vehicle tally.
- Use the tally and the weather note in every session, pilot or formal.
- Write down the station as the fraction of the span the app shows, and the orientation.
- Add a deck temperature reading to the session note until a sensor exists.
- Collect the questions people actually ask in the field. They are the test set for F.

## 6. Status on 2026-11-28

| Idea | State |
| --- | --- |
| F, the assistant | **rules version shipped as VIBE** (voice in and out, about thirty requests, thirteen notes). The trained version is not started. Next step: have a strong model write 150 to 300 paraphrases per request (English with Filipino turns of phrase), train a small text classifier on them, keep the rules as the fall-back, and score both on the phrases in `tools/check_vibe.mjs` plus phrases recorded from real use |
| A to E | not started; they need recordings from the node |

One thing VIBE already does that the plan asked for: it turns a session into the quantities an engineer reads
(`ENGINEERING_INTERPRETATION.md`). That is arithmetic, not a model.
