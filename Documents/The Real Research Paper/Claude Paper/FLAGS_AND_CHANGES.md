# Claude Paper - what was changed and what is flagged

Written 2026-11-28 and 2026-11-29 by Claude (AI assistant). Four versions were made. **Version 4 is the current
one**, and it is a different kind of work from the first three: it is a new paper written on the official CSU
template, not the defended paper with corrections. The section "Version 4" below is about it. The sections after
it were written for versions 3, 2 and 1 and are kept as they were: they still describe those files, which stay
in the folder untouched.

| File | What it is |
| --- | --- |
| `SHM_Research_Claude_Revision_v4_Rewrite.docx` | **The current paper**: the rewrite on the CSU template. New title, three shorter objectives, a literature review of 142 checked references, a methodology in which every number is derived, 16 equations, 15 figures, chapters IV and V as headings with notes |
| `SHM_Research_Claude_Revision_v4_Rewrite.pdf` | The same, exported by Word: 105 pages (11 before chapter I, 94 after), 24,374 words |
| `CHANGES_V4_REWRITE.md` | What version 4 is, what you asked for and where it is, where every number comes from, how the file is built, what was checked |
| `REFERENCE_EVIDENCE_V4.md` | For each of the 142 references: how its record was confirmed, what of it was read, and the sentences that rest on it |
| `SHM_Research_Claude_Revision_v3_CAD_Simulation.docx`, `.pdf` | Version 3: the defended paper moved to the ADXL335 hardware, plus the design simulations, the CAD work, the concept prototype, the phone application and the engineering uses of a frequency. 96 pages, 19,058 words. **Take this one if the rewrite is refused** |
| `CHANGES_V3_CAD_SIMULATION.md` | Every paragraph that version 3 adds to version 2, in full, and the five numbers that changed |
| `SHM_Research_Claude_Revision_v2_ADXL335.docx`, `.pdf` | Version 2: version 1 with the instrument changed to three ADXL335 accelerometers. 80 pages, 15,384 words |
| `CHANGES_V2_ADXL335.md` | Every paragraph that differs between version 1 and version 2, old text and new text, and the six figures |
| `SHM_Research_Claude_Revision_v1.docx`, `.pdf` | Version 1: the defended paper's wording improved, hardware still MPU-6050. 79 pages, 14,924 words |
| `CHANGES_BEFORE_AFTER.md` | Every paragraph that differs between the defended draft (v9) and version 1 |
| `HARDWARE_ADDENDUM.md` | The plan for the hardware change, written before version 2; kept as the record of why |
| `README.md` | The folder's index |
| `work/` | Working files. `work/v4/` holds everything version 4 is built from |

Source of version 1: `Documents/The Real Research Paper/GPT Paper/SHM_Research_Aligned_Revision_Draft_v9.docx`.
It was not modified. Source of version 2: version 1, also not modified. Source of version 3: version 2, also
not modified. Version 4 has no source file: it is built from the text files in `work/v4/content/` and the
template in `work/v4/template/`.

## Version 4 (the current paper)

On 2026-11-28 you asked for a better paper: the formulas rechecked, the references of the review and the
methodology rechecked, a revised title, shorter objectives that match what you now do, a defensible and less
technical text in which every number is explained, equations in equation format, real block diagrams and
flowcharts, the research design named, no hypothesis, an assistant trained by knowledge distillation with Fable
5.2 at max effort as the teacher, better graphics, and about a hundred verified references. You gave the official
template and your first paper.

Version 4 is the answer. What it contains and where each request is met: `CHANGES_V4_REWRITE.md`.
**None of it has been read by your adviser, and none of it was defended.**

### V4.1 What kind of document it is

- A complete manuscript for chapters I to III, the front pages and the appendices. Chapters IV and V hold
  headings and highlighted notes on what to present, because there are no results.
- Written as a plan ("will be") wherever the work has not been done. Section 3.1 says what exists at the time of
  writing: the design, its simulation and the application with a simulated device. No board, no measurement.
- Fourteen places in the text are highlighted in yellow and enclosed in square brackets. They are yours to fill:
  the engineers you asked (two places), the dedication, the acknowledgement, the results in the abstract, five
  notes in chapter IV, three in chapter V, and the letter in Appendix D. The approval sheet has three panel names
  and a date highlighted as well.
- Every sentence with a citation says only what was read of that source, at least in the abstract
  (`REFERENCE_EVIDENCE_V4.md`).

### V4.2 Flags of version 4

**A. Settle these with your adviser first**

| # | Flag | What to do |
| --- | --- | --- |
| V4-1 | **A rewrite of a defended paper.** The title, the objectives, the wording of the problem, the review and the methodology all differ from what the panel passed | Show your adviser `CHANGES_V4_REWRITE.md`, sections 1 and 2, before the paper itself. Ask whether a rewrite of this size needs the panel's consent. Version 3 stays in the folder for the case that it is refused |
| V4-2 | **The title** is used exactly as you gave it: "... USING MEMS AND MICROCONTROLLER SYSTEM". "MEMS" by itself names a technology, not a part, and "MEMS and microcontroller system" can be read two ways | Decide with your adviser. A wording that says what the device has: "... USING MEMS ACCELEROMETERS AND A MICROCONTROLLER". The title is in one place, `work/v4/content/00_front.json`; change it there and build again |
| V4-3 | **The teacher model may not be used the way section 3.4.8 plans without permission.** Anthropic's usage policy (effective 12 November 2026) lists among the things a user must not do: "Use outputs to train an AI model (e.g., "model scraping" or "model distillation") without prior authorization from Anthropic". Its terms of service say the same about training competing models. The paper therefore says that written authorization will be asked for before any training example is produced, and that otherwise a language model whose licence allows this use will be the teacher | Before you generate a single example: write to Anthropic through its official support or sales contact, describe the use (an undergraduate thesis; about 6,000 short labelled sentences; a small classifier of about thirty commands of one application; no general model), and keep the reply for an appendix. If the answer is no or does not come, choose an openly licensed model as the teacher and change the name in 3.4.8, 2.3.6 and the abstract. Details: V4.3 |
| V4-4 | **The paper was drafted with an AI assistant.** The text, the diagrams and the build scripts of version 4 were produced by Claude from your instructions and your project files. The same usage policy lists "Plagiarize or submit AI-assisted work without proper permission or attribution" among prohibited uses, and the university has its own rules | Ask your adviser how CSU wants the use of AI to be declared and whether it is allowed for a thesis manuscript. Read every sentence and make it yours: you will be asked to explain any of them. No similarity check and no AI-writing check was run, and none should be read as a pass |
| V4-7 | **Three objectives, where the first one carries three things** (the device, the application with its 3D view, the trained assistant) | If the panel prefers one product per objective, split the first into two; the questions of 1.2, Table 6 and the headings of chapter IV follow the objectives and need the same split |
| V4-12 | **The format was taken from the official template file, and nobody at the college has checked the result.** The usual survey of CSU capstone papers (an ISO/IEC 25010 questionnaire with a weighted mean) is not in this paper, because the study has no respondents | Let your adviser check the pages against the college's current rules. If the panel wants a user evaluation, it is a new instrument with respondents, and it needs its own section and ethics review |

**B. Settle these before the work that depends on them**

| # | Flag | What to do |
| --- | --- | --- |
| V4-5 | **"Civil engineers in the region whom the researcher asked ..."** (1.1 and 2.4.3) is your own inquiry. It is in the paper as a personal communication without a name | Fill in the name, the office and the date, with the engineer's consent to be named. If you cannot, take the two sentences out: the claim then rests on the inspection manual (read) and on the fact that no record was found, which the paper already states separately |
| V4-6 | **The length, the spans and the station of Buntun Bridge.** The paper gives 1,098 m and 14 through-truss spans of 240 ft from De Yro (2016), which was read. Wikipedia and a page of the Philippine Information Agency give 1,369 m; the agency's page could not be opened by me. On the map the two ends are 1,023 m apart, which fits 14 spans of 73 m | Ask the DPWH office for the as-built length and span arrangement when you ask for permission, and put its figures in 2.4.3 and 3.2. The span and the exact station are chosen with the DPWH at the pilot visit (3.7) |
| V4-8 | **The bench test needs equipment that works at 2 Hz.** A function generator, an amplifier, a loudspeaker used as a shaker and an oscilloscope are named in 3.6 and 3.8. Many audio amplifiers do not pass 2 Hz or 5 Hz, and these are the test points nearest to the frequency expected of the bridge | Find out what the electronics laboratory has. If the amplifier cannot do it, the method of producing the reference vibration must change (and 3.6, 3.8, Figure 15 and Appendix B with it) before the test, not after |
| V4-9 | **The cost comparison needs a written quotation** for a commercial vibration measuring instrument (3.6, 3.9, Appendix C) | Ask a supplier early; a price read from a web page is weaker evidence than a quotation |
| V4-10 | **The letters to the DPWH carry the old title** (`Documents/Letters/DPWH Bridge Access Request/`), and no permission has been given yet | Once the title is settled, the letters must be made again with it. Appendix D waits for the signed letter and the reply |
| V4-18 | **The hand-etched prototype (last paragraph of 3.4.4) has no program yet**, and its board is yours to lay out | If it is not built by the final manuscript, take the paragraph out |

**C. Statements that rest on limited evidence**

| # | Flag | What to do |
| --- | --- | --- |
| V4-14 | **122 of the 142 sources were read in the abstract only.** Numbers taken from abstracts include: 68 % and 95 % (Graybeal et al., 2002; Phares et al., 2004); 46.4 % and 7.6 % (Rizzo and Enshaeian, 2021); 12 % (Giermann et al., 2025); 1.02 % and 7.76 % (Ribeiro and Lameiras, 2019); 1.72 % (Hidalgo-Fort et al., 2024); "at least 14 times cheaper" (Komarizadehasl et al., 2021); 51 micro-g per root hertz and 333 Hz (Komarizadehasl, Lozano, et al., 2022); 5.4 % (Kim et al., 2003); 1.7 % to 5.5 % (Górski et al., 2020); 10 % (Soyoz and Feng, 2009); 2,924 of 8,166 (Payawal et al., 2017); 40 %, 60 % and 97 % (Sanh et al., 2019) | Read these in full before the final defense, starting with the ones behind your criteria: Ribeiro and Lameiras (2019), Hidalgo-Fort et al. (2024) and Górski et al. (2020). `REFERENCE_EVIDENCE_V4.md` gives the sentence to check for each |
| V4-15 | **"No frequency-based monitoring is in use in Region II" and "no measured frequency of Buntun Bridge was found"** are results of a search, not proof that none exists. The paper words them that way | Keep the wording. If the DPWH office tells you otherwise, the problem statement must be corrected |
| V4-16 | **The expected frequency of about 1.7 Hz** comes from a relation fitted to slab and beam bridges; Buntun Bridge is a truss. The paper calls the value "only a guide" and gives a range of 1 Hz to 2.6 Hz | Do not defend 1.7 Hz as a prediction. It only shows that the band of 0.5 Hz to 20 Hz is wide enough |
| V4-21 | **The weights of the trucks and the causes of the two collapses** are as the news reports gave them ("said to weigh 102 tons", "about 50 tons each") | Leave them as reported, or replace them with the official findings if these have been published |
| V4-22 | **Three sources that would fit were left out** because they could not be read: the Philippine Information Agency's page on Buntun Bridge, ISO 5348 on the mounting of accelerometers, and the USHER project brief used in the earlier versions | If the panel asks for a standard on mounting, obtain ISO 5348 and cite what it says |

**D. Parts of the paper that must change as the work goes on**

| # | Flag | What to do |
| --- | --- | --- |
| V4-11 | **The schematic in Figure 6 and Appendix G shows "Claude Build JLCPCB" in its title block** | Export the schematic again from KiCad with your own title block before the final manuscript, and replace `work/v2_figures/image5.png` and `work/v4/figures/out/fig_schematic_rotated.png` |
| V4-13 | **The approval sheet and two names.** Three panel names are placeholders; the date "September 02, 2026" is the one in your first paper; the grade line is blank; the title page says "October 2026". Two names are spelled differently in your own files: the adviser is "CHRISTOPHER" in your first paper and "CRISTOPHER" in the defended draft, and the department chair is "MALILLIN" in the first paper and "MALLILLIN" in the defended draft. Version 4 follows the defended draft | Ask how each name is written and correct all of this in `work/v4/content/00_front.json`, then build again |
| V4-17 | **The second paragraph of 3.1 describes today's state** (designed and simulated, not built), and the whole methodology is in the future tense | When the device is built and the data are gathered, rewrite that paragraph, change the tense, fill chapters IV and V and the last sentences of the abstract |
| V4-19 | **The middle value of the three sensors** is computed by the application from the three results that the device sends; the device stores each sensor by itself. Section 3.4.6 does not say which part does it | Nothing to change unless you are asked; then this is the answer |
| V4-20 | **50 defined terms and 142 references are more than you asked for** | Both can be cut. The builder sorts the terms and makes the reference list from the citations that remain, so deleting a sentence removes its reference |
| V4-23 | **The criteria of Table 5 are proposals** (error not more than 2 %, coefficient of variation not more than 1 % on the bench). The device may not meet them | That is a result, not a failure of the paper: report it, find the cause and test again, as Figure 4 shows |

### V4.3 What was found about the teacher model

- "Claude Fable 5.2" exists and has an effort setting called "max": read on Anthropic's own pages on 2026-11-28
  (`work/v4/sources/anthropic_overview.txt`, `anthropic_effort.txt`). The paper cites both pages.
- The usage policy read on the same day (`work/v4/sources/anthropic_aup.txt`, "Effective Nov 12, 2026") has, under
  "Do Not Abuse Our Platform", the line: "Use outputs to train an AI model (e.g., "model scraping" or "model
  distillation") without prior authorization from Anthropic".
- The commercial terms of service ("Effective Jun 17, 2025") say that a customer may not "access the Services to
  build a competing product or service, including to train competing AI models or resell the Services except as
  expressly approved by Anthropic". The consumer terms have a like sentence.
- What you plan is small and not a competing product: a classifier that maps a spoken sentence to one of about
  thirty commands. Whether that is allowed is Anthropic's decision, not mine and not the paper's. I did not find a
  published exception for academic or small-scale use.
- The research literature treats this way of training as ordinary and tells researchers to respect the terms of
  the teacher model (Xu et al., 2024, read in the abstract). The paper cites that.
- I did not check how the assistant of your earlier project (RAMS) was trained against these terms. If it
  learned from the outputs of a commercial model in the same way, the same question applies to it.

### V4.4 Not done for version 4

| Not done | Why it matters |
| --- | --- |
| No reading by the adviser, no panel | Everything in the paper is a proposal until then |
| No similarity check and no check of AI-written text | The paper must not be described as having passed either |
| No full reading of 122 of the sources | Flag V4-14 |
| No CSU Carig paper was read in full as a model | The form follows the template file, not a sample paper |
| No device, no bench test, no bridge measurement, no trained model | Chapters IV and V are empty on purpose |
| The DPWH letters were not updated to the new title | Flag V4-10; say the word and they will be redone |
| The firmware for the hand-etched prototype was not written | Flag V4-18 |
| `MD Files/08`, `12` and `16` (project map, execution plan, claim ledger) were not updated for the Claude Build | They describe the GPT build as the source of truth; `AGENTS.md` was not edited |

## Version 3

(Written on 2026-11-28, when version 3 was the current paper. Kept as written. Where the text below says "the
current paper", it means version 3.)


On 2026-11-28 you asked that the paper now also contain the simulation techniques used for the design and all
the CAD work (the boards, the 3D enclosure), and that what civil engineers do with a bridge's frequency be
researched and added. Version 3 is version 2 with that added. **None of the added text has been read by your
adviser or defended.**

### V3.1 How much was added

| Where | What |
| --- | --- |
| 1.6 Scope and Delimitation | One paragraph: simulation and CAD checks are design evidence, not measurement; the phone application adds no measurement |
| 1.7 Definition of Terms | Two terms: Computer-Aided Design (CAD), Design Simulation |
| 2.2.3 Engineering Uses of an Identified Frequency (new) | Three paragraphs: tracking against a baseline, equivalent stiffness, calibration of models, the dynamic effect of traffic, plausibility against the span; what is outside the study |
| 3.4.1 Computer-Aided Design of the Circuit Boards (new) | Two paragraphs, Table 2, Figure 3.5 (the two-layer board) |
| 3.4.2 Enclosure Design (new) | Two paragraphs, Figure 3.6 |
| 3.4.3 Design Simulation (new) | Four paragraphs, Table 3, Figures 3.7 to 3.9 |
| 3.4.4 Concept Prototype with Bought Modules (new) | Two paragraphs, Figure 3.10 |
| 3.4.5 Companion Mobile Application (new) | Two paragraphs, Figure 3.11 |
| 3.10.1 Descriptive Engineering Indicators (new) | Three paragraphs, Equations (5) to (7) |
| References | Four entries: Brownjohn et al. (2001), Cantieni (1983), Karimi et al. (2022), Paultre et al. (1992) |

- 21 paragraphs of text, 7 headings, 2 tables, 7 figures, 3 equations, 4 reference entries. Full text:
  `CHANGES_V3_CAD_SIMULATION.md`.
- **Changed in version 2's own text: five numbers** (the old Figure 3.5 is now 3.12; the old Tables 2, 3 and 4
  are now 4, 5 and 6) **and one paragraph's alignment** (paragraph 342 was centred since the defended draft).
  A comparison of the two files paragraph by paragraph shows no other difference.
- 96 pages (16 more), 19,058 words. All 63 contents entries, 6 table entries and 14 figure entries were compared
  with the PDF and agree.
- The added text is in the forms the paper already has: its paragraph settings, the table format of Table 1,
  the equation layout of Equations (1) to (4), its caption forms. 27 of the 96 pages were looked at as pictures
  (`work/v3_pages/`, numbered as in the PDF): every page of the new sections, the two lists, and the pages
  around the other insertions.

### V3.2 Flags of version 3

| # | Flag | What to do |
| --- | --- | --- |
| V3-1 | **The additions were not defended.** Seven new subsections, a scope paragraph and two definitions | Show `CHANGES_V3_CAD_SIMULATION.md` to your adviser. Version 2 stays in the folder for the case that they are refused |
| V3-2 | **The phone application is outside the three objectives of section 1.3**, which name a single-board prototype with web-based reporting. Section 3.4.5 describes the application as an aid that adds no measurement, and the objectives were not touched | Ask your adviser: either the application joins the objectives (then 1.3, 1.5 and the abstract each need a sentence), or 3.4.5, Figure 3.11, 3.10.1 and the last sentence of the new scope paragraph come out |
| V3-3 | **The concept prototype (3.4.4) is not etched and has no firmware.** The text says so | If it is not built by the final manuscript, take out 3.4.4 and Figure 3.10 |
| V3-4 | **Section 2.2.3 rests on sources I did not read in full.** Of the four new ones: Cantieni (1983), only the abstract on EMPA's own repository page (the 226 bridges, the condition on the vehicle's modes and the existence of the span formula are from there; the report itself would not download); Paultre et al. (1992) and Karimi et al. (2022), the abstracts held by Crossref; Brownjohn et al. (2001), the bibliographic record only, and its subtitle "Methodology and case studies" is from memory. Twelve sources that were already in the list are cited for what their titles and the paper's own earlier use of them say | Read the four new ones and Soyoz and Feng (2009) before the final manuscript; correct or cut what they do not carry. The sentence on Salawu, Doebling and Fan and Qiao repeats what section 2.2.1 already says with the same sources |
| V3-5 | Equations (6) and (7) carry no citation. (6) is the textbook relation for one mode; (7) follows from it by differentiation | Add the structural dynamics textbook you have at hand to the sentence before Equation (6). I did not open one |
| V3-6 | **Every number in 3.4.1 to 3.4.3 is a design value** from this project's own files: Table 2 from KiCad's reports, Table 3 from `PCB Files/Claude Build/docs/06_SIMULATIONS_AND_CALCULATIONS.md` and the simulator's own check. The vibration in the numerical experiment and in the simulator is invented. The text says both | Nothing, as long as the wording "simulated", "calculated", "invented" stays |
| V3-7 | Section 3.4.1 names EPDC of DOST-ASTI and says six points of the two-layer board need its acceptance. **EPDC has not been asked** | When EPDC answers, change the row "Open before fabrication" of Table 2 |
| V3-8 | Figure 3.10, panel (b), shows a 3D model of the ESP32-S3 SuperMini that was downloaded from EasyEDA's public library (user shadowtechdefender). **No licence is stated there.** Section 3.4.4 credits it in one sentence | If your adviser wants only your own material in the figures, say so: the panel can be drawn again with the plain model made in FreeCAD |
| V3-9 | Figure 3.11 is five screens from the test phone. Two of them show the map drawing with the line "© OpenStreetMap contributors", which the map's licence asks for. The record on screen (d) is of the **simulated** node and says so | Keep the attribution visible if the figure is cropped |
| V3-10 | Section 3.4.4 says tracks of 1.0 mm are "the narrowest the researcher reports having etched". That is from your message ("I think 1mm is the smallest that I have tested?") | Confirm the number |
| V3-11 | The application computes two more values that the paper does not describe: an equivalent beam stiffness when the mass per metre is entered, and the sag under self-weight that goes with a frequency. They assume a simply supported uniform beam, which a truss span is not | Leave them out of the paper, or ask a civil engineer whether they mean anything for Buntun Bridge |
| V3-12 | The abstract, chapters IV and V and the title are as in version 2. The abstract does not mention simulation, CAD or the application | If the additions are accepted, the abstract needs one sentence |
| V3-13 | Section 3.4 is now 18 pages long | If the panel wants a shorter method chapter, Figures 3.8 and 3.9 and the last two rows of Table 3 are the first to move to an appendix |
| V3-14 | Figure and table numbers moved (3.5 to 3.12; Tables 2 to 4 to 4 to 6) | Change them in your slides if these are cited there |

Flags V2-1 to V2-10 of section 0 hold for version 3 unchanged, the title first of all. Flags A, B, D, E and F of
section 3 hold as well.

### V3.3 What the research on "what civil engineers do with a frequency" found

Kept short in the paper (section 2.2.3). The longer note, with the formulas the application uses and how far each
source was checked, is `Code Files/Claude Build/android_app/docs/ENGINEERING_INTERPRETATION.md`.

| Use | In the paper | Checked how |
| --- | --- | --- |
| Tracking a frequency against its own baseline | 2.2.3, and it is what chapter III already does | sources already in the paper |
| Equivalent stiffness change, about twice the relative frequency change | 2.2.3, Equation (7) | derived; no source opened |
| Calibrating a calculation model | 2.2.3 | one new source by its record only (V3-4) |
| Dynamic load allowance and the trucks' own frequencies | 2.2.3 | two abstracts read (Cantieni; Paultre et al.) |
| Plausibility against the span length | 2.2.3 | two abstracts read (Cantieni; Karimi et al.) |
| The formulas \(f \approx 100/L\), \(f = 95.4\,L^{-0.933}\), \(f = 82\,L^{-0.9}\) | **not in the paper** | a web search attributes them to Cantieni (1983) and Tilly (1986); neither was read, so no coefficient is printed |
| "A frequency must change by about 5 % before damage is detected with confidence" | **not in the paper** | a web search attributes it to Salawu (1997) quoting Creed; not read |
| The 1983 Ontario code's allowance as a function of frequency | **not in the paper** | a web search gave values that do not agree with one another; neither the code nor a review of it was read |
| Comfort of pedestrians, cable forces, mode shapes, damping | named in 2.2.3 as outside the study | - |

### V3.4 Not done for version 3

- No reading of all 96 pages for layout; 27 were looked at.
- No check against the university's format rules, no grammar pass over version 2's text, no similarity check.
- Chapters IV and V were not touched.

## 0. Version 2

On 2026-11-28 you decided to go on with the ADXL335 design although the defended paper has the MPU-6050 ("in the
defense the IMU isn't even asked about"). Version 2 is version 1 with that change and nothing else. Version 3
(above) adds to it and changes none of what this section describes; the page numbers named here are version 2's.

### 0.1 How much was changed

- **42 of version 1's paragraphs differ:** 39 in the text and tables, 3 in the reference list (the InvenSense
  product specification removed; the ADXL335 data sheet, Analog Devices 2010, Rev. B, and the ADS131M04 data sheet,
  Texas Instruments 2021, SBAS890D, added).
- **Six figures replaced**, each with a picture of the same pixel size, so the page layout did not move: 1.1 (one
  line), 3.1 (redrawn), 3.2 (the schematic of the JLCPCB board, revision C), 3.3 (its layout and 3D view), 3.4 and
  3.5 (one box each).
- The method, the scope, the objectives, the statistics and every other reference are version 1's.
- 80 pages (one more than version 1), 15,384 words. All 56 contents entries and all 11 list entries were compared
  with the PDF and agree; one list entry was corrected by hand (Table 1, page 34 to 35).
- A comparison of version 1 and version 2 paragraph by paragraph shows no other difference.
- Figure 3.3 was made a second time the same day, after one silkscreen label on the board was corrected; the
  PDF was exported again (80 pages, the text of every page unchanged). Details at the end of
  `CHANGES_V2_ADXL335.md`.

The old and new text of each of the 42: `CHANGES_V2_ADXL335.md`.

### 0.2 Flags of version 2

| # | Flag | What to do |
| --- | --- | --- |
| V2-1 | **The title still says "MEMS IMUs".** It is the registered title, on the title page, the approval sheet and the abstract's header, so I did not touch it. The ADXL335 is a MEMS accelerometer with no gyroscope: it is not an IMU. The Definition of Terms now defines "MEMS Accelerometer" and says in one sentence that the registered title uses the broader term; the keyword became "MEMS accelerometer" | **Ask your adviser whether the title may change to "...Using MEMS Accelerometers and ESP32".** A title change usually needs the panel's consent |
| V2-2 | The hardware change itself was not defended | Tell your adviser and the panel before the final manuscript; flag C of section 3 is now this flag |
| V2-3 | **Every hardware number in version 2 is a design value.** Nothing is built: 3,906.25 and 100.16 samples per second, 24 bits, the 352-coefficient filter, the 54 Hz pole come from the schematic, the firmware source and calculations, not from a bench | The paper's own text says the configuration is taken "from the final board inspection, the bench record": that record does not exist yet |
| V2-4 | A static ±1 g calibration of every axis was added to the method (paragraphs 307, 319, 325, 369, 373), because an analog sensor needs it. It is new method text that the panel has not read | Confirm with your adviser. The firmware has the commands for it (`CAL`) |
| V2-5 | Section 2.4.3 still cites Ribeiro and Lameiras (2019) as "an MPU-6050-based device", now called "a related low-cost precedent" instead of a precedent for the same sensor. **I did not read that paper.** It may also test the ADXL335, which would make it a direct precedent; I could not confirm that | Read it and word the sentence from what it says |
| V2-6 | No literature on the ADXL335 or on analog MEMS accelerometers with external converters in bridge monitoring was added: I did not search for it or read any | A short search by you, with papers you read in full, would strengthen section 2.4.3 |
| V2-7 | The two new reference entries give the manufacturers' data sheets with their revision letters as read from the PDFs in `PCB Files/Claude Build/docs/datasheets/`. The web addresses in the entries were not opened | Open both links once |
| V2-8 | "Scan cycle" became "sampling cycle" throughout, because the sensors are no longer scanned one after another | Read one of those paragraphs to see that the term suits you |
| V2-9 | Figures 3.2 and 3.3 show the four-layer JLCPCB board. If the EPDC board is the one that gets built, both figures and the sentence on the SPI wiring change (the EPDC board has one SPI port per converter) | Decide which board is built before the final manuscript |
| V2-10 | Chapters IV and V are still in the future tense, as in version 1 | They are rewritten when there is data |

Flags A, B, D, E and F of section 3 hold for version 2 unchanged. Flag C is answered: the paper now follows the
ADXL335 board.

### 0.3 Not done for version 2

- No page-by-page reading of the 80 pages for layout. Four pages around the changed figures and tables were
  looked at as pictures (`work/v2_page_*.png`).
- No check against the university's format rules, no grammar pass over the unchanged paragraphs, no similarity
  check. As for version 1.

## 1. Version 1: how much was changed

You said the paper is passed and defended, so the brief was: improve, do not rebuild.

- **57 of 597 paragraphs** were edited. In those 57 the word count went from 3,332 to 3,179.
- Nothing was added to the scope, the objectives, the hypotheses, the hardware, the method or the references.
- No heading, table, figure, caption or reference entry was added, removed or moved. Every paragraph keeps the
  style it had; the edits were made inside the existing text runs, so fonts and spacing are v9's.
- The table of contents was recalculated by Word (the paper is one page shorter). The List of Tables and List of
  Figures are typed text in this file, so their page numbers were corrected by hand: four table entries and five
  figure entries. All 54 contents entries and all 11 list entries were then compared with the PDF and agree.
- A comparison of the two files paragraph by paragraph confirms that nothing else differs.

## 2. Version 1: what was changed, by kind

| Kind | Paragraphs | What was wrong |
| --- | --- | --- |
| Text about the document instead of about the study | 177 (abstract), 224, 270, 281, 288, 294, 295, 342, 364, 393, 395, 477 | Sentences that reported how the draft had been checked, what "remains to be verified", or what a later revision would do. A reader of a thesis should not meet the paper's own audit trail |
| One method, said one way | 426, 427, 438, 443, 456 to 458, 470, 471 | The draft hedged between window types and between ways of summarising a session. The project's approved method is a symmetric Hann window and the median of the ten valid window estimates (`Code Files/GPT Build/docs/APPROVED_METHOD.md`); the text now says that, once |
| Significance written with confidence | 213 to 216 | Each benefit was wrapped in so many conditions that it said nothing. The conditions that matter are kept, once |
| Scope and terms | 221, 224, 234 | Repetition, and labels defended at length |
| Chapter III as a thesis, not a checklist | 319, 320, 325 to 335, 347, 348, 354 to 364, 368, 383 to 397, 402, 421 to 423, 462, 464, 468 | Instructions to the researcher ("must be documented", "verify that") where a method chapter states what will be done. Table cells written as to-do items |
| One tangent shortened | 399 | A long aside on annual average daily traffic that the ten-minute count does not use; the instruction to the researcher in the same paragraph turned into a statement |
| Conclusion | 490 | "within the stated scope of the study" added. The sentence that conclusions will not claim damage diagnosis or a safety assessment is kept |

The full old and new text of each is in `CHANGES_BEFORE_AFTER.md`.

## 3. Flags of version 1 (A, B, D, E, F also hold for version 2)

### A. Leftovers from the template: only you can fill these in

| Where | What is there |
| --- | --- |
| Approval sheet, paragraphs 44 and 49 | "ENGR. GIVEN M. LAST NAME" three times: chairman and two members |
| Approval sheet, paragraph 41 | "with a grade of _______" |
| Approval sheet, paragraph 62 | The date "September 02, 2026": confirm |
| Dedication, paragraph 64 | Still the template's instruction ("This section is a personal note where the researcher dedicates the work to...") |
| Paragraphs 37 and 176 | The adviser's given name is spelled "CRISTOPHER": confirm the spelling |
| Table of contents, entries 3.11 to 3.15 | Printed with no space after the number ("3.11Statistical Treatment"). It is so in v9 too |

### B. Decisions made for you: confirm or reverse

| Paragraph | Decision |
| --- | --- |
| 468 | The session record's "operator" is a coded identifier, not a name. The draft left it open; a name in the record is personal data that the ethics forms would have to cover |
| 426, 427, 438 and the others in row 2 above | The method is stated as Hann window and median of ten windows, as approved in the project's own method file |

### C. The hardware question (answered on 2026-11-28: version 2 follows the ADXL335 board)

The paper describes three MPU-6050 sensors read one after another. The boards and firmware made in this session use
three ADXL335 sensors on converters that sample at the same instant. **I kept the paper on the MPU-6050, because that
is what was defended.** 38 paragraphs name the present hardware or its polling, the title among them. If the Claude Build becomes
the instrument, the paper has to follow: `HARDWARE_ADDENDUM.md` lists every place and proposes the wording.

### D. Evidence

| Flag | Where |
| --- | --- |
| Two sources are cited from their abstracts only (recorded so in the project's own ledgers): Chaudhari (2026) and Payawal (2017). Read the papers or soften the sentences that rest on them | 281; 288, 294 |
| The 102 reference entries were not re-checked one by one in this revision | References |
| Chapters IV and V are still written in the future tense ("results will include"). That is right for a proposal and wrong for a final manuscript: they have to be rewritten once there is data | 477 to 490 |

### E. Left as it is, although I would cut it

| Topic | Paragraphs | Why |
| --- | --- | --- |
| NIST statistical caveats | 284, 348, 444, 454, 457 | Said five times; twice would do |
| ISO 16063-21 (calibration of vibration transducers) | 271 | The study does not calibrate against a reference transducer |
| LSTM-based correction of MEMS data (Emadi) | 275 | Not used in this study |
| Annual average daily traffic (FHWA) | 262, 263, 349, 422 | The study uses a ten-minute count; paragraph 399 was shortened, these were left |
| The numbered field procedure | 373 to 380 | Still in the imperative ("Connect...", "Verify..."). Normal for a procedure list, so left |

These were left because cutting them changes the argument of sections your panel has already read.

### F. Not done

- No page-by-page reading of the PDF for layout (a widowed heading, a table split across pages).
- No check against the university's format rules: the file keeps v9's page setup and styles untouched.
- No grammar pass over the 540 paragraphs that were not edited.
- No similarity or plagiarism check.
