---
aliases: [Claude Build documents, Claude Paper, DPWH letters]
tags: [claude-build, paper, letters, logs, icm-l2]
updated: 2026-11-29
---

# Claude Build — Paper, Letters, Logs

> Stage 13 | ICM L2 Contract  
> **Input**: The defended draft (GPT Paper v9, untouched); the hardware of [[10-claude-build-hardware/CONTEXT|stage 10]]  
> **Output**: Index of every written artifact of the Claude Build and of what each still needs from the owner

## Paper (`Documents/The Real Research Paper/Claude Paper/`)

| File | What |
|------|------|
| `SHM_Research_Claude_Revision_v4_Rewrite.docx` / `.pdf` | **Current.** 105 pages, 24,374 words. A new paper on the official CSU template, not a revision: new title, three objectives, developmental research design, 142 references, 16 equations, 6 tables, 15 figures, appendices A–G. Chapters IV and V are headings with owner notes. Not read by the adviser, not defended |
| `CHANGES_V4_REWRITE.md` | What v4 is; each request and where it is met; where every number comes from; how it is built; what was checked |
| `REFERENCE_EVIDENCE_V4.md` | Generated: for each of the 142 references, its record, what was read (19 documents, 1 full text, 122 abstracts) and the sentences that cite it |
| `work/v4/` | Everything v4 is built from: `content/` (text), `refs/`, `figures/`, `build/build_all.ps1` (Python + Word), `sources/`, `PLAN.md` |
| `SHM_Research_Claude_Revision_v3_CAD_Simulation.docx` / `.pdf` | The fall-back if the rewrite is refused. 96 pages, 19,058 words. v2 + 2.2.3 (engineering uses of a frequency), 3.4.1–3.4.5 (board CAD, enclosure, design simulation, concept prototype, phone app), 3.10.1 (three descriptive indicators) |
| `CHANGES_V3_CAD_SIMULATION.md` | Everything v3 adds: 21 paragraphs, 2 tables, 7 figures, 3 equations, 4 references; 5 renumbered captions |
| `SHM_Research_Claude_Revision_v2_ADXL335.docx` / `.pdf` | 80 pages, 15,384 words. Instrument: 3× ADXL335 + 3× ADS131M04 + ESP32-S3. The fall-back if v3's additions are refused as well |
| `CHANGES_V2_ADXL335.md` | 42 changed paragraphs (39 text/table, 3 references) + 6 figures, old and new |
| `SHM_Research_Claude_Revision_v1.docx` / `.pdf` | Defended wording improved, still MPU-6050. 79 pages |
| `CHANGES_BEFORE_AFTER.md` | 57 paragraphs changed from the defended draft to v1 |
| `FLAGS_AND_CHANGES.md` | Every flag of the four versions; the section "Version 4" is the current one |
| `work/build_v3.py`, `export_pdf_v3.ps1` | Build v3 from v2; let Word recalculate the contents and export the PDF |
| `HARDWARE_ADDENDUM.md` | The plan for the hardware change, written before v2 |

### Open flags of v4 (the current paper)

| Flag | Matter |
|------|--------|
| V4-1 | A rewrite of a defended paper: title, objectives, review and methodology differ → adviser first |
| V4-2 | Title used as given, "... USING MEMS AND MICROCONTROLLER SYSTEM"; wording to settle |
| V4-3 | Teacher model: Anthropic's usage policy forbids training a model on outputs without prior authorization → ask in writing, or use an openly licensed teacher |
| V4-4 | The paper was drafted with an AI assistant → declaration and permission under the university's rules |
| V4-5 | "Engineers whom the researcher asked": name, office, date missing (two places) |
| V4-6 | Buntun Bridge: 1,098 m (read) against 1,369 m (other pages); span and station to be fixed with the DPWH |
| V4-8, V4-9 | Bench equipment that works at 2 Hz; a written price quotation |
| V4-10 | The DPWH letters carry the old title; no permission yet |
| V4-11, V4-13 | Schematic title block reads "Claude Build JLCPCB"; approval-sheet names and dates; the adviser's and the department chair's names are spelled two ways in the owner's own files |
| V4-14 | 122 of 142 sources read in the abstract only |
| V4-17 | Nothing built, measured or trained; chapters IV and V empty; methodology in the future tense |

### Open flags of v3 (they concern version 3 only)

| Flag | Matter |
|------|--------|
| V3-1 | Seven new subsections, a scope paragraph, two definitions: **not defended** → adviser |
| V3-2 | The phone app is outside the objectives of 1.3 → join the objectives or take 3.4.5 and 3.10.1 out |
| V3-3 | The concept prototype is not etched, no firmware |
| V3-4 | 2.2.3: of four new sources three were read in the abstract, one by its record only |
| V3-6, V3-7 | Every number in 3.4.1–3.4.3 is a design value; EPDC has not been asked |
| V3-8 | Figure 3.10 shows a downloaded 3D model without a stated licence (credited in the text) |
| V3-14 | Figure 3.5 → 3.12, Tables 2–4 → 4–6 |

### Open flags of v2 (all hold for v3; v4 was written anew)

| Flag | Matter |
|------|--------|
| V2-1 | Title still says "MEMS IMUs" (registered title); ADXL335 is not an IMU → ask adviser |
| V2-2 | Hardware change not defended |
| V2-3 | Every hardware number is a design value; nothing built |
| V2-4 | ±1 g calibration added to the method (new text) |
| V2-5, V2-6 | One citation not read; no ADXL335 literature added |
| V2-9 | Figures 3.2, 3.3 show the JLCPCB board |
| V2-10 | Chapters IV and V still future tense |
| A | Template blanks: panel names, grade, dedication, date |

## Letters (`Documents/Letters/DPWH Bridge Access Request/`)

| File | To |
|------|----|
| `01_Request_Letter_to_the_District_Engineer_DPWH_Cagayan_3rd_DEO` | District Engineer, Cagayan 3rd DEO, Tuguegarao City — **send first** |
| `02_Request_Letter_to_the_Regional_Director_DPWH_Region_II` | Regional Director, Region II (attention: Maintenance Division) |
| `03_Activity_Brief_attachment` | attached to either |
| `04_College_Endorsement_suggested_text` | for the Dean / Department Chair |

Each as `.docx` and `.pdf`. **Drafts.** Blanks: officials' names, dates, phone, e-mail, station, mounting method. Missing: the station sketch. Office and address came from a web search. **No permission exists until DPWH gives it in writing.** The letters carry the title of versions 1 to 3; if the title of version 4 is adopted they must be made again (flag V4-10).

## Logs and Ledgers (`PCB Files/Claude Build/docs/`)

| File | Holds |
|------|-------|
| `02_ERROR_LOG.md` | E-01 … E-72: what went wrong, how noticed, what fixed it (E-64 … E-72: the hand-etch prototype) |
| `07_ACTIVITY_LOG.md` | Stages A … Z in order; state table at the top |
| `03_RESEARCH_LEDGER.md` | Read first-hand vs reported by web search; open gaps U-01 … U-18 |
| `01_DESIGN_LOG.md` | Decisions D-01 … and their reasons |
| `06_SIMULATIONS_AND_CALCULATIONS.md` | S1 … S7 with graphs |

## App Records (`Code Files/Claude Build/android_app/docs/`)

`PHONE_TEST_LOG.md` (14 problems, what was seen on the phone) · `MAP_CLONE.md` · `VIBE_ASSISTANT.md` · `ENGINEERING_INTERPRETATION.md` (sources and how far each was checked) · `PLAY_STORE_COMPLIANCE.md` (what is ready, what the owner must supply).

## EPDC Paperwork (`Documents/For PCB Ordering - DOST/`)

Annex A (limits), inquiry form EPDC-SM-FM-002, Citizen's Charter 2026 (steps, prices). Read first-hand; summarised in `PCB Files/Claude Build/docs/10_EPDC_VARIANT_STATUS.md` §9.

## Project-Wide Rules (not Claude Build's own)

`AGENTS.md` and `MD Files/` hold the project's evidence rules and ledgers (verification ledger 09, mistake log 22, inventory 13). The Claude Build follows them: status words, no fabricated data or permissions, history preserved.

## Read Next (L3)

- `Documents/The Real Research Paper/Claude Paper/README.md`
- `Documents/Letters/DPWH Bridge Access Request/README.md`
- `PCB Files/Claude Build/docs/README.md`

## Links

- [[09-claude-build-overview/CONTEXT|09 Overview]] · [[10-claude-build-hardware/CONTEXT|10 Hardware]] · [[14-claude-build-graphs/CONTEXT|14 Graphs]]
- [[06-documents]] — the earlier papers, template, presentations
