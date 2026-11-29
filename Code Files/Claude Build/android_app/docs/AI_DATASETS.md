---
title: SPAN - data sets that could train the app's models
type: research-note
project: SHM-Capstone / Claude Build
status: reported by web search on 2026-11-28; no page opened by hand, nothing downloaded
updated: 2026-11-28
tags: [shm-capstone, claude-build, ai, datasets, bridge-vibration]
---

# Data sets for the app's models

> ICM: L3 reference of vault stage `.obsidian-vault/12-claude-build-app-ai/CONTEXT.md`.  
> **Input**: the ideas A to G of `AI_PLAN.md`.  
> **Output**: which public data could train or test each idea, and what none of them can replace.

Written 2026-11-28. **How far this was checked:** every line below comes from web searches made on 2026-11-28.
The search tool reads pages and reports what it found; I did not open the pages myself, did not read the papers,
and downloaded nothing. Treat each entry as a lead to follow, not as a fact. The column "Checked?" says what the
search could and could not confirm.

## 1. What the search found

| # | Data set | What it is reported to hold | Access and licence, as reported | Checked? |
| --- | --- | --- | --- | --- |
| 1 | **Z24 bridge benchmark** (KU Leuven, SIMCES project). `https://bwk.kuleuven.be/bwm/z24` | A concrete highway bridge monitored over a long period (environment and vibration, hourly scans, 16 accelerometers), then damaged step by step in 17 scenarios (pier settlement, tendon rupture and others); the damage tests were sampled at 100 Hz | Registration on the KU Leuven page; non-commercial research use, with acknowledgement and citations | Reported with its page as source |
| 2 | **KW51 railway bridge, Leuven** (Maes and Lombaert, 2020). DOI `10.5281/zenodo.3745914` | 15 months of accelerations, strains, temperature, humidity and train passages, before, during and after a retrofit | Zenodo; CC BY-NC-SA 4.0 (non-commercial, share alike) | Reported with the Zenodo record as source. Sampling rate not reported |
| 3 | **Vänersborg bridge, Sweden** (Leander and others, 2023). DOI `10.5281/zenodo.8300495` | A steel bascule bridge: 64 opening events with accelerations, strains, inclinations and weather, before, during and after a crack in a truss member that was confirmed on the structure; 200 Hz | Zenodo; CC BY 4.0 | Reported with the Zenodo record and a data article as sources |
| 4 | **IPC-SHM 2020, data anomaly detection** (Bao, Li, Nagayama, Xu, Spencer and Li, 2021, Structural Health Monitoring 20(4), DOI `10.1177/14759217211006485`) | Acceleration records of a long-span bridge with a label per record for the kind of fault in the data | Reported as reachable through `http://www.schm.org.cn` and `http://sstl.cee.illinois.edu/ipc-shm2020` | **Mostly not confirmed.** The search could not confirm the number of channels, the sampling rate, the duration, the class names or a working download page. From my memory of the literature, not checked here: 38 accelerometers, 20 Hz, one month, seven classes (normal, missing, minor, outlier, square, trend, drift) |
| 5 | **NuBe-DBBM** (Cantero, 2023). `https://zenodo.org/records/7741092` | **Simulated**, not measured: 518,400 vehicle crossings of six bridge spans (9 to 39 m) from two-dimensional models, with varying traffic, road surface and damage; the accelerations are those of the vehicle | Zenodo; CC BY 4.0; `.mat` files | Reported with the Zenodo record as source |
| 6 | **Railway bridges, drive-by and direct monitoring** (Rupp and others). `https://zenodo.org/records/19046962` | Five steel railway bridges and three train types, measured on the train and on the bridge at the same time, 5 to 200 km/h | Zenodo, described as open; licence not reported | Reported with the Zenodo record as source |
| 7 | **SCSHM benchmark** (Limongelli and others, 2024, Journal of Civil Structural Health Monitoring). DOI `10.1007/s13349-024-00846-1` | One simply supported span: strain records at 200 Hz, temperature, and a picture of the truck for more than 3,300 truck crossings | **Not public:** on request from the authors | Reported with the article and the group's page as sources |

Two papers that came up as method references. Neither is a data set, and for neither could open data be confirmed:

| Paper | What was reported | Checked? |
| --- | --- | --- |
| Zhang and Lei (2021), Symmetry 13(7), 1186, DOI `10.3390/sym13071186` | "Data Anomaly Detection of Bridge Structures Using Convolutional Neural Network Based on Structural Vibration Signals": a small network that sorts acceleration records of a long-span cable-stayed bridge by the kind of fault | Title reported the same way twice; not read |
| A paper in Sensors 22(13), 4994 (2022), first author Ferguson, DOI `10.3390/s22134994` | **Two different titles were reported**: one about detecting vehicle loading events in bridge rotation data measured with accelerometers (my memory), one about an ensemble of convolutional networks (the search). | **Not confirmed. Open the DOI before citing it** |

The search found **no** public data set of traffic-induced acceleration of a road bridge recorded with low-cost
MEMS accelerometers, and none with labelled road-vehicle crossings measured by accelerometers. That is a bounded
search result, not proof that none exists.

## 2. Which idea each could serve

Ideas as numbered in `AI_PLAN.md`.

| Idea | Could use | For what | What it cannot give |
| --- | --- | --- | --- |
| A - window quality check | 4 (if it can be obtained); the method of Zhang and Lei | Practising the classifier and its tests on real records with real faults | The faults of this node: a loose mount, a lost converter sample, clipping at 3 g. Other sensors, another rate |
| A, again | The simulator (section 4) | Unlimited windows with a known fault put in | Anything real. Synthetic, and to be called that |
| B - traffic from vibration | 2 (trains), 7 (trucks, strain, on request), 6 | Trying out the idea of counting crossings from a record | Road traffic on a road bridge seen by an accelerometer: the labels have to come from this project's own vehicle tally |
| C - mode tracker | 1 (long-term part), 2 | Following the same mode through months of records while temperature moves it | Buntun Bridge's modes |
| D - drift with weather taken out | 1, 2, 3 | The textbook cases: frequency against temperature (1, 2), and a real change in the structure in the middle of a record (1, 2, 3) | A threshold for this bridge. Idea D must still never be called a damage alarm |
| E - placement coach | none | - | Needs rules and this project's own pre-check records |
| F - assistant that talks | none of these | It is trained on the project's notes, not on vibration | - |
| G - on the ESP32-S3 | as A or B | - | - |

## 3. Before any of it is used

1. **Open each page and read the licence.** Two of the best sets (1 and 2) are for non-commercial use. A thesis
   is that; an app handed to others may not be. Keep the citation each one asks for.
2. **The sensors differ.** These bridges were measured with instrument-grade accelerometers. This node's chain has
   a noise floor of about 138 µg/√Hz on X and Y and 276 µg/√Hz on Z (ADXL335 data sheet, scaled to this supply).
   A model trained on clean records and run on noisy ones will fail quietly. Before training: resample to
   100.16 samples per second, keep 0.5 to 20 Hz, and add noise at this node's level.
3. **The structures differ.** None is Buntun Bridge or is known to resemble it. A model can learn what a fault in
   the data looks like from another bridge; it cannot learn what is normal for this one.
4. **Keep the test honest.** Whatever is trained on public or synthetic data is tested on this project's own
   sessions, from days it has never seen, before it is shown to a user (`AI_PLAN.md`, sections 2 and 3).
5. **Record what was used:** data set, version or date of download, licence, and the preprocessing, next to every
   trained model.

## 4. Data this project can make itself

| Source | What it gives | State |
| --- | --- | --- |
| The simulator, `Code Files/Claude Build/simulator/` | Whole sessions with chosen modes, level, a disturbing tone, sensor noise on or off, the filter on or off, the node in any of six positions; it saves `summary.json`, `windows.csv` and the raw record of each session | Works in a browser on this PC. **Synthetic.** Its faults are the ones someone thought of |
| `PCB Files/Claude Build/tools/sim_signal_chain.py` | The same signal model in Python, for batches | Used for simulation S7 |
| The node itself | Raw 100.16 Hz records of every session, with the vehicle tally and the notes | No board exists yet |

What only field work gives: labelled windows from Buntun Bridge. `AI_PLAN.md`, section 5, lists what to write
down in every session so that those labels exist when a model needs them.

## 5. Still to do

- Open the seven pages; write down licence, size, format and sampling rate from the page itself.
- Find out whether data set 4 can still be downloaded, and from where.
- Read the two papers before citing either. Settle the title of the Sensors paper.
- Search again, by hand, for road-bridge acceleration data from low-cost sensors: theses and university
  repositories are not well covered by a general search.
