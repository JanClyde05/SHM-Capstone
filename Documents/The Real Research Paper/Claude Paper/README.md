---
title: Claude Paper - revisions of the research paper
type: folder-readme
project: SHM-Capstone / Claude Build
status: version 4 (the rewrite on the CSU template) is current; it is not read by the adviser and not defended; versions 1 to 3 are kept
updated: 2026-11-29
tags: [shm-capstone, claude-build, paper, thesis, documentation]
---

# Claude Paper

> ICM: L3 reference of vault stage `.obsidian-vault/13-claude-build-documents/CONTEXT.md`.  
> **Input**: the defended draft `Documents/The Real Research Paper/GPT Paper/SHM_Research_Aligned_Revision_Draft_v9.docx` (not modified), the first paper and the official CSU template given on 2026-11-28, the Claude Build hardware, its simulations, CAD files, firmware and phone application.  
> **Output**: four versions of the paper. Versions 1 to 3 are the defended paper revised step by step; version 4 is a new paper on the template.

Made on 2026-11-28 and 2026-11-29 by Claude (AI assistant) for Jan Clyde Talosig. The first brief was to improve
the defended paper without rebuilding it (versions 1 to 3). The last brief was the opposite: write a better,
simpler and defensible paper with a new title, shorter objectives, every number explained and about a hundred
verified references (version 4).

| File | What it is | Read it when |
| --- | --- | --- |
| `SHM_Research_Claude_Revision_v4_Rewrite.docx`, `.pdf` | **The current paper.** 105 pages. Written again on the official CSU template: three objectives, developmental research design, 142 references, 16 equations, 6 tables, 15 figures, appendices A to G. Chapters IV and V are headings with notes | always |
| `FLAGS_AND_CHANGES.md` | Every flag of every version. The section "Version 4" is the one to read now: what only you can settle, what rests on limited evidence, what was not done | before showing the paper to anyone |
| `CHANGES_V4_REWRITE.md` | What you asked for and where it is; the structure; where every number comes from; the figures; how the file is built; what was checked | to answer "where does this number come from?" |
| `REFERENCE_EVIDENCE_V4.md` | For each of the 142 references: its record, what was read of it, and the sentences that rest on it | before a defense, and to decide what to read in full |
| `SHM_Research_Claude_Revision_v3_CAD_Simulation.docx`, `.pdf` | Version 3: the defended paper on the ADXL335 hardware plus simulation, CAD, prototype, application. 96 pages | if the rewrite is refused |
| `CHANGES_V3_CAD_SIMULATION.md` | Everything version 3 adds to version 2 | to check an addition of version 3 |
| `SHM_Research_Claude_Revision_v2_ADXL335.docx`, `.pdf` | Version 2: three ADXL335 accelerometers, three ADS131M04 converters, ESP32-S3; nothing on simulation or CAD. 80 pages | if the additions of version 3 are refused as well |
| `CHANGES_V2_ADXL335.md` | The 42 paragraphs and six figures that differ between version 1 and version 2 | to check a change |
| `SHM_Research_Claude_Revision_v1.docx`, `.pdf` | Version 1: the defended wording improved, hardware still three MPU-6050. 79 pages | if the hardware change is refused |
| `CHANGES_BEFORE_AFTER.md` | The 57 paragraphs that differ between the defended draft and version 1 | to check a change |
| `HARDWARE_ADDENDUM.md` | The plan for the hardware change, written before version 2 | for the reasons |
| `work/` | Working files: see below | to rebuild or change the paper |

## The five things that need you (version 4)

1. **Your adviser has not seen it.** It is a rewrite of a defended paper: new title, new objectives, new
   methodology text. Show `CHANGES_V4_REWRITE.md` first (flag V4-1).
2. **The teacher model.** Anthropic's usage policy does not allow its outputs to be used to train another model
   without prior authorization. Ask for it in writing before any training example is produced, or use an openly
   licensed teacher (flag V4-3).
3. **The use of AI in writing the paper** must be declared and allowed under the university's rules. Read every
   sentence and make it yours (flag V4-4).
4. **Fourteen highlighted places and the approval sheet** are yours to fill, among them the name, office and
   date of the engineers you asked (flags V4-5, V4-13).
5. **Equipment and documents to arrange early**: a way to shake the device at 2 Hz to 18 Hz on the bench, a
   written price quotation for a commercial instrument, the DPWH permission with the new title, and the as-built
   length and spans of Buntun Bridge (flags V4-6, V4-8, V4-9, V4-10).

## `work/`

| File or folder | What it is |
| --- | --- |
| `v4/content/` | The text of version 4: `00_front.json` (title, names, abstract) and one text file for each chapter and the appendices |
| `v4/build/build_all.ps1` | **Builds version 4**: text to Word file, contents and PDF through Word, page numbers of the two lists. Needs Python 3 and Microsoft Word only |
| `v4/build/build_v4.py`, `omml.py`, `apa.py` | The builder, the formulas and the APA 7 citations. The markup of the text files is described at the top of `build_v4.py` |
| `v4/build/make_references.py`, `make_reference_evidence.py` | Make `v4/refs/references.json` and `REFERENCE_EVIDENCE_V4.md` |
| `v4/build/check_language.ps1` | Lists what Word's spelling and grammar checks flag in the built paper; changes nothing |
| `v4/refs/` | The reference database, the Crossref and arXiv records, and the abstracts that were read |
| `v4/figures/` | The scripts of the diagrams, the map and the simulated illustration; `out/` holds each figure as PNG and as editable SVG |
| `v4/sources/` | The reports, data sheets and pages that were read for facts, as saved |
| `v4/template/` | The official template file, copied |
| `v4/pages/` | Pictures of all 105 pages of the last build |
| `v4/PLAN.md` | The working plan and progress log of version 4 |
| `build_v3.py`, `export_pdf_v3.ps1`, `v3_list_pages.json` | Build and export of version 3 |
| `render_pages.ps1` | Draws pages of a Word file as pictures, through Word |
| `v3_figures/`, `v2_figures/`, `v1_media/` | The figures of the earlier versions. Version 4 reuses four of them: the schematic, the board, the enclosure and the application screens |
| `v3_pages/`, `v3_sources/` | Pages of version 3 that were looked at; what was read for its section 2.2.3 |
| the rest | Export scripts and text dumps of versions 1 and 2 |

To build version 4 again after changing a text file, close the Word file and run in PowerShell:

```
powershell -ExecutionPolicy Bypass -File "work\v4\build\build_all.ps1"
```

To build version 3 again: `python work/build_v3.py`, then `work/export_pdf_v3.ps1`.

## What these files are not

Not a validated study. Version 4 describes a design and a method: no board is built, no bridge is measured, no
model is trained, and chapters IV and V are empty. The calculations and simulations it describes are design
evidence, not measurements, and the paper says so. Not read by the adviser, not defended, not checked for
similarity, and not checked by the college against its format rules; it was built from the official template
file. Most of its sources were read in the abstract only (`REFERENCE_EVIDENCE_V4.md`).
