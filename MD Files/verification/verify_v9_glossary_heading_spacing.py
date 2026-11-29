"""Verify the V9 glossary-heading spacing edit and its rendered pagination."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile

from lxml import etree
from pypdf import PdfReader


ROOT = Path(__file__).resolve().parents[2]
DOCX = ROOT / "Documents/The Real Research Paper/GPT Paper/SHM_Research_Aligned_Revision_Draft_v9.docx"
FINAL_PDF = ROOT / "Documents/The Real Research Paper/GPT Paper/SHM_Research_Aligned_Revision_Draft_v9.pdf"
PRE_DOCX = ROOT / "MD Files/verification/v9_glossary_heading/SHM_Research_Aligned_Revision_Draft_v9_pre_spacing.docx"
PRE_PDF = ROOT / "MD Files/verification/v9_glossary_heading/SHM_Research_Aligned_Revision_Draft_v9_pre_spacing.pdf"
PREVIEW_PDF = ROOT / "MD Files/verification/v9_glossary_heading/SHM_Research_Aligned_Revision_Draft_v9_spacing_preview.pdf"
RENDER = ROOT / "MD Files/verification/v9_glossary_heading/render_final"
REPORT = ROOT / "MD Files/verification/v9_glossary_heading/verification.json"
EXPECTED_PRE_DOCX = "BCD8B916EE54AAA4414DC7A3D4AAC5FD7B79A193110E2ADE21625A17A6CD1B80"
EXPECTED_DOCX = "0628038E09AD0D814B7933616EB2153DD5389316FCAE01325CEEB7681CA47ECF"
EXPECTED_PRE_PDF = "ED6DAE71277C2A7C2D69095E260E453E213A0859C576CEF28926A6D0814D712D"
EXPECTED_PREVIEW_PDF = "A4A7E771DE9917682E82CA588E6EA0FF784EE93138C5F96F776458B3A9082683"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
W = f"{{{W_NS}}}"
NS = {"w": W_NS}


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest().upper()


def paragraph_texts(docx: Path) -> tuple[list[str], etree._Element, dict[str, bytes]]:
    with ZipFile(docx) as package:
        bad = package.testzip()
        assert bad is None, f"DOCX CRC failure: {bad}"
        parts = {name: package.read(name) for name in package.namelist()}
    root = etree.fromstring(parts["word/document.xml"])
    paragraphs = root.xpath("//w:body/w:p", namespaces=NS)
    texts = ["".join(p.xpath(".//w:t/text()", namespaces=NS)) for p in paragraphs]
    return texts, root, parts


def explicit_bold(run: etree._Element) -> bool:
    rpr = run.find(f"{W}rPr")
    bold = rpr.find(f"{W}b") if rpr is not None else None
    return bold is not None and bold.get(f"{W}val") not in ("0", "false", "off")


def normalized_page_text(reader: PdfReader) -> list[str]:
    return [re.sub(r"\s+", " ", page.extract_text() or "").strip() for page in reader.pages]


def main() -> None:
    assert digest(PRE_DOCX) == EXPECTED_PRE_DOCX
    assert digest(DOCX) == EXPECTED_DOCX
    assert digest(PRE_PDF) == EXPECTED_PRE_PDF
    assert digest(PREVIEW_PDF) == EXPECTED_PREVIEW_PDF
    assert digest(FINAL_PDF) == EXPECTED_PREVIEW_PDF
    assert FINAL_PDF.read_bytes() == PREVIEW_PDF.read_bytes()

    pre_text, _, pre_parts = paragraph_texts(PRE_DOCX)
    final_text, final_root, final_parts = paragraph_texts(DOCX)
    assert pre_text == final_text, "The edit changed manuscript paragraph text."
    assert len(final_text) == 458
    changed_parts = [name for name in sorted(pre_parts) if pre_parts[name] != final_parts[name]]
    assert changed_parts == ["word/document.xml"], changed_parts

    paragraphs = final_root.xpath("//w:body/w:p", namespaces=NS)
    matches = [p for p in paragraphs if "".join(p.xpath(".//w:t/text()", namespaces=NS)) == "1.7 Definition of Terms"]
    assert len(matches) == 1
    heading = matches[0]
    heading_ppr = heading.find(f"{W}pPr")
    spacing = heading_ppr.find(f"{W}spacing")
    assert (spacing.get(f"{W}before"), spacing.get(f"{W}after"), spacing.get(f"{W}line")) == ("240", "240", "240")
    assert heading_ppr.find(f"{W}keepNext") is not None
    assert heading_ppr.find(f"{W}jc") is None  # Center alignment is inherited from Heading2.

    with ZipFile(DOCX) as package:
        styles = etree.fromstring(package.read("word/styles.xml"))
    normal = styles.xpath("//w:style[@w:styleId='Normal']", namespaces=NS)
    heading2 = styles.xpath("//w:style[@w:styleId='Heading2']", namespaces=NS)
    assert len(normal) == len(heading2) == 1
    normal_spacing = normal[0].xpath("./w:pPr/w:spacing", namespaces=NS)[0]
    assert normal_spacing.get(f"{W}line") == "480" and normal_spacing.get(f"{W}after") == "0"
    heading2_jc = heading2[0].xpath("./w:pPr/w:jc/@w:val", namespaces=NS)
    assert heading2_jc == ["center"]

    heading_index = paragraphs.index(heading)
    chapter_two_index = next(i for i, p in enumerate(paragraphs) if "".join(p.xpath(".//w:t/text()", namespaces=NS)) == "CHAPTER II")
    terms = [p for p in paragraphs[heading_index + 1:chapter_two_index] if ":" in "".join(p.xpath(".//w:t/text()", namespaces=NS))]
    assert len(terms) == 14
    for p in terms:
        value = "".join(p.xpath(".//w:t/text()", namespaces=NS))
        colon = value.index(":") + 1
        offset = 0
        bold_label = False
        regular_meaning = False
        for run in p.xpath("./w:r", namespaces=NS):
            value_run = "".join(run.xpath(".//w:t/text()", namespaces=NS))
            end = offset + len(value_run)
            if value_run.strip() and offset < colon:
                bold_label = bold_label or explicit_bold(run)
            if value_run.strip() and end > colon and offset >= colon:
                regular_meaning = regular_meaning or not explicit_bold(run)
            offset = end
        ppr = p.find(f"{W}pPr")
        term_spacing = ppr.find(f"{W}spacing") if ppr is not None else None
        assert bold_label and regular_meaning, f"Term formatting mismatch: {value[:80]}"
        assert term_spacing is None, f"Unexpected direct spacing override: {value[:80]}"
        assert ppr is not None and ppr.find(f"{W}keepLines") is not None

    before_pdf = PdfReader(str(PRE_PDF))
    after_pdf = PdfReader(str(FINAL_PDF))
    assert len(before_pdf.pages) == len(after_pdf.pages) == 80
    for page in after_pdf.pages:
        assert abs(float(page.mediabox.width) - 612) < 0.01
        assert abs(float(page.mediabox.height) - 792) < 0.01
    before_pages = normalized_page_text(before_pdf)
    after_pages = normalized_page_text(after_pdf)
    assert before_pages == after_pages, [i + 1 for i, (a, b) in enumerate(zip(before_pages, after_pages)) if a != b]

    page_text = [page.extract_text() or "" for page in after_pdf.pages]
    printed_numbers = []
    for i, value in enumerate(page_text):
        match = re.search(r"AND ARCHITECTURE\s+([ivxlcdm]+|\d+)\b", value, re.I)
        assert match, f"No printed page number on physical page {i + 1}"
        printed_numbers.append(match.group(1).lower())
    expected_numbers = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix"] + [str(n) for n in range(1, 72)]
    assert printed_numbers == expected_numbers
    assert "1.7 Definition of Terms" in page_text[19] and "Baseline Frequency Range" in page_text[19]
    assert "Localized (System)" in page_text[20]
    assert len(list(RENDER.glob("page-*.png"))) == 80
    assert len(list(RENDER.glob("contact_*.png"))) == 4
    assert (RENDER / "target-20.png").exists() and (RENDER / "target-21.png").exists()

    now = datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")
    report = {
        "record": "V9 Definition of Terms heading spacing correction",
        "created_local": now,
        "status": "passed for scoped glossary formatting, DOCX integrity, pagination, and rendered layout checks",
        "authority": "User requested spacing correction based on PDF annotation at physical page 20.",
        "approval_boundary": "V2 remains the approved source; V9 remains a separate review candidate.",
        "artifacts": {
            "pre_spacing_docx": {"path": str(PRE_DOCX.relative_to(ROOT)), "bytes": PRE_DOCX.stat().st_size, "sha256": digest(PRE_DOCX)},
            "final_docx": {"path": str(DOCX.relative_to(ROOT)), "bytes": DOCX.stat().st_size, "sha256": digest(DOCX)},
            "pre_spacing_pdf": {"path": str(PRE_PDF.relative_to(ROOT)), "bytes": PRE_PDF.stat().st_size, "sha256": digest(PRE_PDF)},
            "final_pdf": {"path": str(FINAL_PDF.relative_to(ROOT)), "bytes": FINAL_PDF.stat().st_size, "sha256": digest(FINAL_PDF)},
            "verification_pdf_copy": {"path": str(PREVIEW_PDF.relative_to(ROOT)), "bytes": PREVIEW_PDF.stat().st_size, "sha256": digest(PREVIEW_PDF)},
        },
        "edit": {
            "paragraph_index_zero_based": 162,
            "heading_text": "1.7 Definition of Terms",
            "spacing_before_twips": 240,
            "spacing_after_twips": 240,
            "keep_with_next": True,
            "paragraph_text_changes": 0,
            "docx_package_parts_changed": changed_parts,
            "glossary_entry_count": len(terms),
            "glossary_term_labels": "bold",
            "glossary_definitions": "regular weight",
            "effective_glossary_line_spacing": "2.0 via Normal style (480 twips); existing keepLines preserved",
        },
        "pagination": {
            "physical_pdf_pages": 80,
            "page_size": "US Letter",
            "physical_page_20_printed_number": 11,
            "physical_page_21_printed_number": 12,
            "page_text_unchanged_from_pre_edit_pdf": True,
            "final_pdf_byte_identical_to_word_export_snapshot": True,
            "printed_page_sequence": "Roman i–ix followed by Arabic 1–71 continuously",
        },
        "render_review": {
            "renderer": "Microsoft Word 2019 / Word 16.0 read-only export; Poppler 26.07.0",
            "all_pages_rendered_at_dpi": 75,
            "contact_sheets_reviewed": 4,
            "targeted_pages_rendered_at_dpi": 180,
            "targeted_physical_pages_reviewed": [20, 21],
            "result": "Heading has clear space above and below; the first definition remains associated; glossary continues naturally; no page count or text-flow change observed.",
        },
        "limits": [
            "LibreOffice-based render_docx.py could not run because soffice.exe is absent from PATH; the established read-only Word export route was used.",
            "This is a narrow formatting check; bibliography claim support, ethics/privacy, Turnitin/AI status, and institutional approval were not re-audited.",
        ],
    }
    REPORT.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "docx_sha256": digest(DOCX), "pdf_sha256": digest(PREVIEW_PDF), "report": str(REPORT.relative_to(ROOT))}, indent=2))


if __name__ == "__main__":
    main()
