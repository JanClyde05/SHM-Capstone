"""Finds the page of every table and figure in the exported PDF and writes list_pages.json.

    python find_list_pages.py            (needs the pypdf package)

The normal build does not need this script: export_v4.ps1 reads the same pages from Word. It is kept as a second,
independent way to get them, and both gave the same numbers for the build of 2026-11-29.

The body of the paper is numbered from 1 at the page that begins with CHAPTER I; the pages before it carry roman
numbers and hold no numbered table or figure. A caption is recognised as "Table 3." or "Figure 12." followed by the
first words of its title, so that a sentence such as "as shown in Table 3." is not mistaken for the caption.
"""
import json
import re
from pathlib import Path

from pypdf import PdfReader

HERE = Path(__file__).resolve().parent
PAPER = HERE.parents[2]
PDF = PAPER / "SHM_Research_Claude_Revision_v4_Rewrite.pdf"
REPORT = HERE / "build_report.json"
PAGES_FILE = HERE / "list_pages.json"


def squeeze(value):
    return re.sub(r"[^a-z0-9]", "", value.lower())


def main():
    report = json.loads(REPORT.read_text(encoding="utf-8"))
    reader = PdfReader(str(PDF))
    texts = [page.extract_text() or "" for page in reader.pages]
    first_body = next(index for index, text in enumerate(texts) if re.search(r"CHAPTER I\s*\n\s*THE PROBLEM", text))
    squeezed = [squeeze(text) for text in texts]
    pages = {"tables": {}, "figures": {}, "first_body_page_in_pdf": first_body + 1, "pdf_pages": len(texts)}
    missing = []
    for kind, word in (("tables", "table"), ("figures", "figure")):
        for number, caption in report[kind]:
            clean = re.sub(r"\{[^}]*\}", "", caption)
            needle = squeeze(f"{word}{number}." + clean)[: len(word) + len(str(number)) + 22]
            found = [index for index in range(first_body, len(texts)) if needle in squeezed[index]]
            if found:
                pages[kind][str(number)] = found[0] - first_body + 1
            else:
                missing.append(f"{word} {number}")
    PAGES_FILE.write_text(json.dumps(pages, indent=1), encoding="utf-8")
    print(json.dumps(pages))
    if missing:
        print("NOT FOUND:", missing)


if __name__ == "__main__":
    main()
