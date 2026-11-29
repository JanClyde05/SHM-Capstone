---
title: Version 4 of the paper - working plan
type: working-note
project: SHM-Capstone / Claude Paper
status: built on 2026-11-29; waiting for the owner and the adviser (see FLAGS_AND_CHANGES.md, Version 4)
updated: 2026-11-29
---

# Version 4: the rewrite asked for on 2026-11-28

## What the owner asked (his words, shortened)

- "You think we can make a better paper? Recheck the formulas, specially the references on the RRL and the methodology."
- New title: DEVELOPMENT OF A LOCALIZED REAL-TIME FREQUENCY MONITORING SYSTEM FOR STRUCTURAL HEALTH
  MONITORING USING MEMS AND MICROCONTROLLER SYSTEM
- Objectives revised and brief: develop the device and the software that assists with visuals; identify
  baseline measurements of the bridge; assess the results.
- His aim: a device that answers the cost of bridge monitoring equipment; confirm that DPWH in Region 2 does not
  use frequency-based SHM; a 3D visualisation of the test; baseline (resonant) frequencies of Buntun Bridge;
  Camalaniugan Bridge only as an informal extra, outside the data gathering; no crack detection; a locally
  trained AI in the app is a plus, trained by knowledge distillation, teacher = Claude Fable 5.2 at max effort.
- Defensible, not too technical, simple wording, technical terms in the Definition of Terms, every number
  explained (where does "sampled at ... Hz" come from), equations in Word equation format, real block diagrams
  (short phrases, many blocks), flow charts, a simple code flow chart, the research design named, no hypothesis
  (developmental research), better graphics (not the "AI look"), about 100 verified and relevant references.
- Template: the attached CSU-Undergraduate-Thesis-Manuscript-Format.docx. First paper: the attached
  "SHM - Formatted Thesis Paper.pdf" (60 pages, 3 objectives, 24 references).

## Decisions (as built)

1. Built from the official template file (styles, header, footer, margins, table and equation forms), not from v3.
2. Figures and tables numbered 1, 2, 3 ... as the template shows (not 3.5).
3. Objectives: three. (1) the device together with the mobile application, its 3D view and its locally trained
   assistant; (2) the baseline dominant frequencies of Buntun Bridge; (3) accuracy, repeatability and cost.
   An earlier draft of this plan had four; the owner asked for brevity and sketched three.
4. Research design: developmental research, product type (Richey and Klein, 2007); evaluation by descriptive
   statistics; no hypothesis.
5. Method kept as the firmware does it: 100.16 readings per second, 0.5 to 20 Hz, ten 60 s windows, Hann window,
   highest peak, median; baseline band of two standard deviations; five sessions for a baseline.
6. References: every entry checked against Crossref, arXiv or the document itself; a source is cited only if at
   least its abstract was read; the evidence is kept in `refs/` and listed in `REFERENCE_EVIDENCE_V4.md`.
7. Figures drawn as plain black-and-white diagrams by script (`figures/`), with an editable SVG beside each PNG.
8. The teacher model is named as the owner asked, with the provider's condition stated: authorization first,
   otherwise an openly licensed teacher.
9. Nothing is reported as a result. Chapters IV and V are headings with notes.

## Folder

- `content/`  the text of the paper as data (one file per chapter)
- `refs/`     the reference database and what was fetched to verify each entry
- `figures/`  figure scripts and outputs
- `build/`    the builder and export scripts (`build_all.ps1` runs everything)
- `pages/`    pictures of all pages of the last build
- `sources/`  web pages and documents read for facts
- `template/` the official template, copied

## Progress log (newest last)

- 2026-11-28: context reloaded (v3, flags, template, firmware, app, AI plan). Web search: DPWH inspects
  visually under the Bridge Management System; no record found of vibration-based monitoring in Region 2;
  "Claude Fable 5.2" exists (Anthropic, 9 Nov 2026) with effort levels up to max.

- 2026-11-28 (later): reference machinery built in the Python session (not yet a script file):
  Crossref lookups for 131 keys saved in `refs/crossref_raw_batch1.json`; abstracts for 121 of them in
  `refs/abstracts.json` (Crossref, OpenAlex, Semantic Scholar, publisher pages); arXiv records in
  `refs/arxiv_records.json` (Hinton 2015, Sanh 2019, Xu 2024).
  Not obtainable as abstracts (ScienceDirect and Wiley refuse): salawu1997, ko2005, wenzel2009, bendat2010,
  peeters1999, magalhaes2012, whelan2009, cornwell1999, moser2011, deraemaeker2008, chang2016truss.
- Primary documents read in full text (saved in `sources/`):
  * Cantieni (1983), EMPA report 211: 224 bridges, f = 95.4 L^-0.933 (sd 0.81 Hz); lowest 1.23 Hz, highest
    14.0 Hz, mean 3.66 Hz; with a vibration generator all modes between 0.5 and 20 Hz were found (7 cases).
  * Navarro and Latigar (2025), PIDS Research Paper 2025-04: BMS set up in 2003; 8,546 national bridges
    (4 Nov 2021); Region II 500 bridges: 274 good, 186 fair, 24 poor, 16 bad (the most "bad" of any region).
  * JICA (2019) final report, phase III, p. II-117: inspection types routine/condition/engineering/emergency/
    inventory/geometrical/drone; routine and condition are visual.
  * DSWD DROMIC report no. 1 (1 March 2025): Cabagan-Santa Maria bridge, 27 Feb 2025, six persons affected.
  * JCGM 200:2012 (VIM): 2.13 accuracy, 2.15 precision (sd, CV), 2.21 repeatability.
  * ADXL335 data sheet Rev. B (local): 300 mV/g at 3 V, 150 and 300 ug/rtHz, F-3dB = 1/(2 pi 32k C).
- News pages opened in the browser and read: GMA (Untalan, 28 Feb 2025) Cabagan: 990 m, P1,225,537,087.92,
  102-ton truck, six hurt; GMA Regional TV (17 Mar 2025) and Daily Tribune (Baron, 13 Mar 2025): 15-ton limit
  on Buntun Bridge, cracks/openings in the deck slab, P101.3 million retrofitting in 2023; Philstar (D. N. Flores,
  7 Oct 2025) and Rappler (Cruz, 6 Oct 2025): Piggatan Bridge, 18-ton limit, three trucks of about 50 t, 7 hurt;
  GMA (8 Jan 2026): Camalaniugan Bridge, 1,580 m, 480 m cable-stayed main span.
- Could not be opened by me (Cloudflare or 404): pia.gov.ph (Baccay 2025: read only through the search tool),
  pna.gov.ph article pages (all 404 after the site's change), pco.gov.ph, iso.org, PCIEERD's USHER brief.
- Anthropic's own pages confirm "Claude Fable 5.2" (models overview; news 9 Nov 2026) and the effort level "max".
- CSU convention found by search: descriptive-developmental design, IPO framework, block diagram and flowchart,
  ISO/IEC 25010 survey with weighted mean (mostly IT theses).
- Buntun Bridge: 14 steel through-truss spans of 240 ft (73 m) (Wikipedia, from The Northern Forum 2016);
  Cantieni's formula gives about 1.7 Hz for a 73 m span (rough: his bridges were mostly concrete).

- 2026-11-28 (night) to 2026-11-29: the paper written and built.
  * Content files for the front pages, chapters I to V and appendices A to G; `build_v4.py` (template-based
    builder), `omml.py` (formulas as Word equations), `apa.py` (APA 7 citations and reference list),
    `make_references.py` (155 records; 142 cited).
  * The Northern Forum article (De Yro, 2016) opened and read: Buntun Bridge opened 1 June 1969, 1,098 m,
    14 through-truss spans of 240 ft. OpenStreetMap data of the site used for Figure 2: ends 1,023 m apart.
  * Anthropic's usage policy read (effective 12 Nov 2026): outputs may not be used to train a model without
    prior authorization. Sections 3.4.8 and 3.10 were written with that condition; flag V4-3.
  * First draft cited eleven sources known only by title and seven known only through a machine-written
    summary. The eleven were taken out. The seven were read on 2026-11-29: six in the abstract (five on
    Springer's pages, one on NASA ADS because ScienceDirect refuses automated reading) and Jiang et al. (2021)
    in the authors' open copy. No sentence had to change.
  * Figures: nine diagrams by `make_diagrams.py`, the map by `make_location_map.py`, the simulated illustration
    by `make_method_illustration.py`; four pictures reused from versions 2 and 3.
- 2026-11-29, last pass:
  * A full reading of the text against the data sheets and the firmware found four numbers without a
    derivation (0.912, 3.265 V, the scaling of the noise, the 352 coefficients). Each is now derived in 3.4.3.
    The factor is 0.9123, not 0.912: with 0.912 the next line gave 297.8 instead of 297.9. Checked again in
    the ADS131M04 data sheet (pp. 19, 20, 30) and the ADXL335 data sheet (pp. 3, 11, 12); the filter figures
    recomputed with scipy from `Code Files/Claude Build/tools/make_decimator.py`.
  * A comment in `firmware/SHM_Claude/config.h` said "scaled to 3.3 V ... 0.912"; it now says 3.265 V and
    0.9123. No code changed and nothing was compiled again.
  * The added lines moved the pages: three tables broke across pages and four pages were left partly empty.
    Fixed by shortening table cells, a `@keep` option in the builder, moving Figures 11, 12 and 13 to where
    they fit, and redrawing Figure 13 lower and wider. Result: 105 pages, no page inside a chapter under 80 %
    full, no table broken.
  * `export_v4.ps1` now reads the page of each caption from Word, so that the build needs no Python package;
    the pages agree with those read from the PDF by `find_list_pages.py`. `build_all.ps1` runs the passes.
  * Checks on the final PDF: no leftover markup, 16 equation numbers, 14 owner notes, 142 entries each with a
    DOI or address, all 76 contents entries on the page they name, all 21 captions on the pages of the two lists.
  * Written: `CHANGES_V4_REWRITE.md`, `REFERENCE_EVIDENCE_V4.md` (generated), the section "Version 4" of
    `FLAGS_AND_CHANGES.md`, the folder's `README.md`.
  * Last checks of the built file: every figure read against the text (Figure 1 no longer says "imported";
    Figure 15 shows the oscilloscope); Word's spelling check (only names flagged; "three-storey" and
    "fall-back" changed to American spelling); Word's grammar check (17 passages read, one corrected:
    "a developmental research"). `build/check_language.ps1` repeats both checks.

## Open (the owner's)

See `FLAGS_AND_CHANGES.md`, section "Version 4": adviser's reading (V4-1), title (V4-2), authorization for the
teacher model (V4-3), declaration of AI assistance (V4-4), the engineers' names (V4-5), the bridge's as-built
figures (V4-6), bench equipment (V4-8), price quotation (V4-9), DPWH letters with the new title (V4-10).
