---
title: Claude Paper version 4 - the rewrite on the CSU template
type: change-record
project: SHM-Capstone / Claude Paper
status: version 4 is built and checked as a document; nothing in it has been measured, read by the adviser or defended
updated: 2026-11-29
tags: [shm-capstone, claude-paper, thesis, version-4, change-record]
---

# Version 4: what it is, what is in it and where every number comes from

> ICM: L3 reference of vault stage `.obsidian-vault/13-claude-build-documents/CONTEXT.md`.  
> **Input**: your request of 2026-11-28, the official template `CSU-Undergraduate-Thesis-Manuscript-Format.docx`,
> your first paper `SHM - Formatted Thesis Paper.pdf`, the Claude Build hardware, firmware and application.  
> **Output**: `SHM_Research_Claude_Revision_v4_Rewrite.docx` and `.pdf`, and this record.

Version 4 is not version 3 with corrections. It was written again from the first sentence, on the official
template file, because you asked for a paper that is simpler, defensible, with every number explained, with
equations in equation format, with real block diagrams and flowcharts, and with about a hundred references that
were actually checked. Versions 1 to 3 stay in the folder untouched.

**What it is not.** No board has been built and no bridge has been measured. Chapters IV and V are headings with
notes on what to put under them. The simulations and calculations in the paper show that the design is sound on
paper; they are not a test of a device. The flags, including the ones only you can settle, are in
`FLAGS_AND_CHANGES.md`, section "Version 4".

## 1. At a glance

| | First paper (August 2026) | Version 3 | Version 4 |
| --- | --- | --- | --- |
| Title ends with | "... USING MEMS IMUS AND ESP32" | the same | "... USING MEMS AND MICROCONTROLLER SYSTEM" (your wording) |
| Pages | 60 | 96 | 105: 11 before chapter I, 94 after |
| Objectives | 3 | 3, as defended | 3, rewritten and shorter |
| Research design | stated in general terms | as defended | developmental research, product type (Richey and Klein, 2007); no hypothesis |
| References | 24 | 106, not re-checked one by one | 142, each one read at least in the abstract |
| Numbered equations | not counted | 7 | 16, typed as Word equations, each with its symbols and a worked value |
| Tables | not counted | 6 | 6, plus 4 forms in the appendices |
| Figures | not counted | 14 | 15, plus the enlarged schematic in Appendix G |
| Defined terms | | | 50 |
| Words | | 19,058 (Word's count) | 24,374 (Word's count); 17,673 in the chapters and appendices |

Chapters and pages of version 4: I, pages 1 to 15; II, 16 to 33; III, 34 to 71; IV, 72 to 73; V, 74; references,
75 to 87; appendices A to G, 88 to 94.

## 2. What you asked for and where it is

| You asked | What was done | Where |
| --- | --- | --- |
| The new title | Used word for word | title page, approval sheet, abstract |
| Objectives brief and matching what you now do | Three: develop the device and the application with a 3D view and a locally trained assistant; establish the baseline dominant frequencies of Buntun Bridge; evaluate accuracy, repeatability and cost | 1.3; the three questions of 1.2 mirror them |
| The problem: monitoring equipment is expensive | Stated with sources on cost abroad and in the Philippines | 1.1, 2.3.2, 2.4.2 |
| Confirm that DPWH does not use frequency-based SHM in the region | Not confirmable from documents. What the paper says: the DPWH/JICA inspection manuals list seven kinds of inspection and none measures vibration (read: JICA, 2019, p. II-117); no record of such monitoring in Region II was found; and the engineers you asked said so. The third part is yours and needs a name, an office and a date | 1.1, 2.4.1, 2.4.3 |
| Baseline measurements, the resonant frequency of a bridge | The baseline is the mean of the session frequencies with a band of two standard deviations; "resonant frequency" and "natural frequency" are both in the definitions | 1.4, 3.9, 1.7 |
| Buntun now, Camalaniugan only as an extra | Buntun Bridge is the study area. The Camalaniugan trial is named as outside the data gathering | 1.6, 3.7 |
| It does not find cracks | Said plainly in the introduction, the scope, the framework and the ethics section | 1.1, 1.4, 1.6, 3.10 |
| Predicting future problems with a local AI is a plus | Kept as a recommendation, with the reason: it needs months of records. The assistant only marks a reading that leaves the baseline band | 1.6, 2.3.6, 5.3 |
| An AI trained by knowledge distillation, taught by Fable 5.2 at max effort | Section 3.4.8 and Figure 13: six steps, about 6,000 examples, a check by hand, a test on sentences written by people, adopted only if better than the hand-written rules. **See flag V4-3: the provider's usage policy asks for authorization first** | 2.3.6, 3.4.8, 3.5, 3.10 |
| 3D visualization | The application builds the bridge and its surroundings from open map data; what is true to the site and what is only typical is stated | 2.3.5, 3.4.7, Figures 11 and 12 |
| Not too technical; technical words in the definitions | Short sentences, plain verbs; 50 terms defined | 1.7 |
| Every number explained ("sampled at ... Hz: how?") | Section 3.4.3 derives each design value in the order of the signal; Table 3 gathers them. See section 4 below | 3.4.3 |
| Equations in equation format | 16 numbered Word equations (not pictures, not typed lines) | chapters I and III |
| A mathematical model if needed | The span as a mass on a spring (Equation 1) and the span-length estimate (Equation 2); nothing heavier, on purpose | 1.4, 3.4.3 |
| A real block diagram, simple phrases, many blocks | Figure 5: 19 blocks of two or three lines each, 15 of them in three framed groups (sensing part, microcontroller, phone) | 3.4.1 |
| Flowcharts, a simple code flowchart | Figure 9 (program of the device), Figure 14 (data gathering), Figure 11 (use of the application), Figure 13 (training) | chapter III |
| Identify the research design | Developmental research; six phases in Figure 4 | 3.3 |
| Remove the hypothesis | There is none, and 3.3 says why | 3.3 |
| Better graphics for the IPO, not the "AI look" | All diagrams are plain black-and-white line drawings made by a script, with an editable SVG beside each PNG | Figure 1 and the others |
| About 100 references, verified and relevant | 142, with what was read of each in `REFERENCE_EVIDENCE_V4.md` | references |
| Check how CSU papers do it | A search found the usual pattern of CSU capstone papers (IPO framework, block diagram, flowchart, developmental design). No CSU Carig paper could be opened and read in full; nothing in the paper is copied from one | flag V4-12 |

## 3. Structure

| Part | Sections |
| --- | --- |
| Front | title page, approval sheet, dedication, acknowledgement, contents, list of tables, list of figures, abstract |
| I. The Problem and Its Background | 1.1 Introduction; 1.2 Statement of the Problem; 1.3 Objective of the Study; 1.4 Conceptual Framework (Equation 1, Figure 1); 1.5 Significance; 1.6 Scope and Delimitation; 1.7 Definition of Terms |
| II. Review of Related Literature | 2.1 Introduction; 2.2 Frequency-Based Structural Health Monitoring (four parts); 2.3 International Perspective (six parts); 2.4 National and Local Perspective (three parts); 2.5 Synthesis (Table 1) |
| III. Methodology | 3.1 General Overview; 3.2 Study Area (Figures 2, 3); 3.3 Research Design (Figure 4); 3.4 Materials and Instruments (eight parts: Figures 5 to 13, Tables 2 and 3, Equations 2 to 12); 3.5 Population and Sample (Table 4); 3.6 Research Instrument; 3.7 Data Gathering Procedure (Figure 14); 3.8 Reliability Test (Figure 15, Table 5); 3.9 Statistical Tools (Equations 13 to 16, Table 6); 3.10 Ethical Consideration |
| IV. Results and Discussion | headings 4.1 to 4.4 with notes on what to present |
| V. Conclusion and Recommendation | headings 5.1 to 5.3 with notes |
| References | 142 entries, APA 7 |
| Appendices | A field data sheet; B bench test data sheet; C parts and cost form; D place for the DPWH letter; E the requests the assistant understands; F sample computations; G the schematic, enlarged |

## 4. Where every number comes from

"Read" means the page of the source was opened and read. "Computed" means the value follows from the line before
it and was computed again on 2026-11-29. None of these is a measurement.

| Number in the paper | Value | How it is obtained | Section |
| --- | --- | --- | --- |
| National bridges | 8,546 bridges, 388,057 m, as of 4 November 2021 | Read: Navarro and Latigar (2025) | 1.1, 2.4.1 |
| Bridges of Region II | 500: 411 concrete, 86 steel, 3 Bailey; 274 good, 186 fair, 24 poor, 16 bad | Read: the same report | 1.1 |
| Buntun Bridge | Opened 1 June 1969; 1,098 m; 14 through-truss spans of 240 ft, about 73 m | Read: De Yro (2016). Checked against the map: the two ends are 1,023 m apart in OpenStreetMap, and \(14 \times 73 = 1{,}022\) m. Other pages give 1,369 m: flag V4-6 | 2.4.3, 3.2 |
| A 10 % loss of stiffness lowers the frequency by about 5 % | \(\sqrt{0.90} = 0.949\) | Computed from Equation 1 | 1.4 |
| Expected first frequency of a span | 1.74 Hz, somewhere between 1 and 2.6 Hz | Equation 2, \(95.4 \times 73^{-0.933}\); standard deviation 0.81 Hz. Read: Cantieni (1983), pp. 25 to 30 | 3.4.3 |
| Frequency band | 0.5 Hz to 20 Hz | Read: Cantieni (1983): natural frequencies of highway bridges up to 20 Hz, lowest fundamental 1.23 Hz | 2.2.3, 3.4.3 |
| Least sampling rate | 40 readings per second | Equation 3, \(2 \times 20\) | 3.4.3 |
| Rate of the converter | 3,906.25 readings per second | \(8{,}000{,}000 / (2 \times 1024)\). The 2 and the 1024 were read in the ADS131M04 data sheet (pp. 20 and 30); 8 MHz is \(80 / 10\) MHz | 3.4.3 |
| Rate of the stored record | 100.16 readings per second | \(3{,}906.25 / 39\); 39 is the divisor that comes closest to 100 | 3.4.3 |
| Nyquist frequency | 50.08 Hz | Half of 100.16 | 3.4.3 |
| Cutoff of the sensor filter | 49.7 Hz | Equation 5 with 32,000 ohms (read: ADXL335 data sheet, p. 11) and 0.1 microfarad | 3.4.3 |
| Input resistance of the converter | about 338,000 ohms | Read: ADS131M04 data sheet, p. 19, equation 4: \(330\,k\Omega \times 4.096 / 4.000\) | 3.4.3 |
| Part of the signal that reaches the converter | 0.9123 | \(338{,}000 / (338{,}000 + 32{,}000 + 500)\). The circuit simulation gives the same value | 3.4.3 |
| Cutoff in the circuit | 54.4 Hz | Equation 5 with the two resistances side by side, about 29,240 ohms. The simulation gives 54.5 Hz within its frequency step | 3.4.3 |
| Digital filter | 352 coefficients; everything from 80.16 Hz upward reduced to less than one ten-thousandth | \(100.16 - 20 = 80.16\). Computed with the design script of the firmware: 83.1 dB, one part in 14,300; with 300 coefficients one part in 2,700; the band of 0 to 20 Hz changes by at most 0.02 % | 3.4.3 |
| Window | 60 s, about 6,010 readings | \(60 \times 100.16\); the simulation counted 6,009 | 3.4.3 |
| Frequency resolution | 0.0167 Hz | Equation 6, \(1/60\) | 3.4.3 |
| Supply at the sensor | 3.265 V | \(3.3 - 100 \times 0.00035\). The 350 microamperes were read in the ADXL335 data sheet, p. 3 | 3.4.3 |
| Sensitivity | 326.5 mV per g at the sensor, 297.9 mV per g at the converter | \(300 \times 3.265 / 3\), then \(\times\, 0.9123\) | 3.4.3 |
| Scale of the record | 8,134.7 counts per g; one count is 0.123 mg | Equation 7, \((0.2979 / 1.2) \times 32{,}768\). The same number is in the firmware (`config.h`) | 3.4.3 |
| Noise of the sensor | 0.62 mg on X and Y, 1.23 mg on Z, in 0 to 20 Hz | Equation 9: \(150 \times 3 / 3.265 = 138\) micro-g per root hertz, \(\times \sqrt{20}\). The rule that the noise voltage does not change with the supply was read in the data sheet, p. 12 | 3.4.3 |
| Pre-check | 10 s, about 1,000 readings per channel | \(10 \times 100.16\) | 3.4.5 |
| Valid window | number and rate of readings within 3 % | The rule of the firmware | 3.4.5 |
| Simulated illustration | 2.40, 6.80 and 11.50 Hz put in; ten windows between 2.35 and 2.43 Hz; median 2.38 Hz | `work/v4/figures/make_method_illustration.py`; the numbers are in `fig_method_simulated.json`. Simulated, and the paper says so | 3.4.6 |
| Training examples | about 6,000; one in ten read by hand, about 600; split 80/10/10 | \(30 \times 200\); 200 is a starting value and the paper says so | 3.4.8 |
| Test of the assistant | at least 150 sentences from at least ten volunteers | \(30 \times 5\) | 3.5 |
| Bench test | 2, 5, 10, 15 and 18 Hz, three sessions each: 15 sessions, 150 windows | Chosen to cover the band | 3.5, 3.8 |
| Field measurement | three traffic groups, five valid sessions each: 15 sessions, 150 windows, at least three days | Five is the least number for which the firmware forms a baseline | 3.5 |
| Limits of the traffic groups | from at least nine counts of 10 minutes, cut into thirds | Set from the pilot visit, not guessed | 3.5 |
| Accuracy criterion | percent error not more than 2 % | Larger than the resolution, \(0.0167 / 2 = 0.8\) %; in line with 1.02 % to 7.76 % (Ribeiro and Lameiras, 2019) and 1.72 % (Hidalgo-Fort et al., 2024), both read in the abstract | 3.8 |
| Repeatability criterion | coefficient of variation not more than 1 % on the bench | Allows the ten results to differ by one line of the spectrum at 2 Hz (that case gives 0.44 %) | 3.8 |
| Baseline band | mean plus and minus two standard deviations | About 95 of every 100 readings of a bell-shaped scatter | 3.9 |
| Appendix F | 0.40 %; 1.728 Hz; 0.0192 Hz; 1.11 %; 1.690 to 1.766 Hz; -4.5 % | Assumed numbers, to show the arithmetic; recomputed | Appendix F |

## 5. The equations

1 natural frequency of a mass on a spring; 2 span-length estimate of the fundamental frequency (Cantieni, 1983);
3 sampling theorem; 4 rate of the stored record; 5 cutoff of the sensor filter; 6 frequency resolution; 7 scale
of the record; 8 acceleration from a reading; 9 noise in a band; 10 Hann window; 11 discrete Fourier transform;
12 frequency of a spectral line; 13 percent error; 14 coefficient of variation; 15 baseline band; 16 percent
change. Each is followed by a "where" paragraph that names every symbol and its unit.

## 6. Tables and figures, and what each one is

| No. | Title (short) | What it is | Made from |
| --- | --- | --- | --- |
| Table 1 | Comparison with the closest studies | Six studies and the present one | abstracts read |
| Table 2 | Main components | Ten rows | data sheets and the design files |
| Table 3 | Design values | Fifteen values and how each was obtained | section 3.4.3 |
| Table 4 | Tests and sessions | Five activities | the method |
| Table 5 | What is evaluated | Nine rows with measure and criterion | the method |
| Table 6 | Statistical tools | One row for each objective | the method |
| Figure 1 | Conceptual framework (IPO) | Line drawing | `work/v4/figures/make_diagrams.py` |
| Figure 2 | Location map of Buntun Bridge | Drawn from OpenStreetMap data, with credit | `make_location_map.py` |
| Figure 3 | Placement of the device | Sketch, not to scale, and it says so | `make_diagrams.py` |
| Figure 4 | Phases of the development | Six phases with a return path | `make_diagrams.py` |
| Figure 5 | Block diagram | 19 blocks | `make_diagrams.py` |
| Figure 6 | Schematic | Export from KiCad (four-layer board). Its title block reads "Claude Build JLCPCB": flag V4-11 | `work/v2_figures/image5.png` |
| Figure 7 | Board layout and 3D view | Exports from KiCad | `work/v2_figures/image6.png` |
| Figure 8 | Enclosure | Views from FreeCAD | `work/v3_figures/figure_3_6_enclosure.png` |
| Figure 9 | Flowchart of the program | Two columns joined by connector A | `make_diagrams.py` |
| Figure 10 | The method on a simulated signal | Computed; labelled as simulated in the figure, the caption and the text | `make_method_illustration.py` |
| Figure 11 | Use of the application | Two rows of steps | `make_diagrams.py` |
| Figure 12 | Screens of the application | Screenshots with the simulated device, labelled so | `work/v3_figures/figure_3_11_companion_application.png` |
| Figure 13 | Training by knowledge distillation | Flowchart | `make_diagrams.py` |
| Figure 14 | Flowchart of the data gathering | Two columns joined by connector A | `make_diagrams.py` |
| Figure 15 | Set-up of the bench test | Block sketch | `make_diagrams.py` |
| Figure G1 | Schematic, enlarged and turned | The drawing of Figure 6 | `fig_schematic_rotated.png` |

Every diagram made by script has an SVG with live text beside its PNG in `work/v4/figures/out/`. Open the SVG in
Inkscape, draw.io or PowerPoint to change a word, or change the word in the script and run it again.

## 7. The last pass, 2026-11-29

Made after the first complete build, before this record was written.

| Change | Why |
| --- | --- |
| The factor 0.912 is now 0.9123 and is derived by hand: \(338{,}000 / 370{,}500\) | With 0.912 the next line of arithmetic gave 297.8, not the 297.9 that the paper and the firmware use. A panelist with a calculator would have found it |
| The supply of 3.265 V is derived: \(3.3 - 100 \times 0.00035\) | It stood in the text without a source |
| The noise paragraph says why the data-sheet value is scaled by the supply | The step \(150 \times 3 / 3.265\) was unexplained |
| The digital filter says how the 352 coefficients were checked | "352" stood without a reason |
| One paragraph in 3.4.2 on why the three main parts were chosen | A likely question at a defense |
| "the first measured baseline" became "a measured baseline" | "First" cannot be proved; "none was found" can |
| Seven sources that had been read only through a machine-written summary were read in the abstract (six) or in full (Jiang et al., 2021) | See `REFERENCE_EVIDENCE_V4.md`. No sentence had to change |
| Figure 13 was redrawn lower and wider; Figures 11 to 13, Tables 2, 3 and 5 were placed again; cells of Tables 1, 2, 3 and 5 were shortened | The added lines had left half-empty pages and three tables broken across pages. Now no page inside a chapter is less than 80 % full and no table is broken |
| Figure 1 no longer says that monitoring equipment is "imported"; its three problem lines are now the three parts of the problem statement | The word had no source and was nowhere in the text |
| Figure 15 now shows the oscilloscope that confirms the test frequency | Section 3.8 names it; the figure did not |
| "three-storey" and "fall-back" became "three-story" and "fallback" | The paper uses American spelling. Word's spelling check of the final file flags nothing else but names and product names |
| The export script reads the page of each table and figure from Word itself | The earlier way needed a Python package that the PC does not have |

## 8. How the file is built

Everything is text and scripts. Nothing was typed into Word by hand.

```
work/v4/content/     the text of the paper (00_front.json, 01_chapter1.txt ... 05_appendices.txt)
work/v4/refs/        the reference database and what was fetched for each entry
work/v4/figures/     the figure scripts and their output
work/v4/build/       build_v4.py (text -> .docx on the template), omml.py (formulas), apa.py (citations),
                     make_references.py, make_reference_evidence.py, export_v4.ps1, build_all.ps1,
                     check_language.ps1 (Word's spelling and grammar checks; changes nothing)
work/v4/template/    the official template, copied
work/v4/sources/     the documents and pages that were read for facts
work/v4/pages/       pictures of all 105 pages of the last build
```

To build the paper again after changing a text file:

```
powershell -ExecutionPolicy Bypass -File "work\v4\build\build_all.ps1"
```

It needs Python 3 (standard library only) and Microsoft Word. It builds, lets Word fill in the contents and
export the PDF, reads the page of every table and figure, and builds once more if a page number changed. The
markup of the text files is described at the top of `work/v4/build/build_v4.py`. Close the Word file before
building.

To draw the figures again: `python make_diagrams.py`, `python make_location_map.py`,
`python make_method_illustration.py` in `work/v4/figures/`. These need the packages matplotlib, numpy and scipy,
which the Python of this PC (`C:\Python314`) does not have; install them first with
`python -m pip install matplotlib numpy scipy`. The pictures already in `out/` are the ones in the paper.

To write the evidence table again: `python work\v4\build\make_reference_evidence.py`.

## 9. What was checked, and what was not

| Check | Result | Status |
| --- | --- | --- |
| The PDF holds no leftover markup, no "Error!", no empty reference | none found in 105 pages | verified for this build |
| All 16 equation numbers, 6 tables, 15 figures present; captions agree with the two lists | yes; the pages in the lists were read from Word and, independently, from the PDF, and agree | verified for this build |
| Contents against the pages | all 76 entries of the contents were found on the page they name | verified for this build |
| Every in-text citation has an entry and every entry is cited | 142 and 142, enforced by the builder | verified |
| Pages inside chapters at least 80 % full; no table broken across pages | yes; all 105 pages drawn as pictures, the changed ones looked at | verified for this build |
| Spelling and grammar, by Word's own checks | First run: 88 words and 17 passages flagged; two spellings and one phrase corrected. Final file: 86 words, all names of persons, places or products or words of a cited title, and 16 passages, each read and left as sound | verified for this build; this is not a proofreading by a person |
| Every figure read against the text | two corrected (Figures 1 and 15) | verified for this build |
| The arithmetic of section 4 | recomputed | verified as arithmetic |
| The digital filter figures | recomputed with scipy from the firmware's own design values | verified as a calculation, not on hardware |
| References | 142 records confirmed; 19 documents and 1 article read, 122 abstracts read | partially verified: most full texts were not read |
| Template | built from the official file: its styles, header, footer, margins and its forms for tables, figures and lists | not checked by anyone at the college |
| Similarity (Turnitin) | not run | unverified |
| The adviser's reading | none yet | unverified |
| The device, the bench test, the bridge | nothing exists yet | not applicable until built |
