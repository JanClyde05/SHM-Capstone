"""Writes REFERENCE_EVIDENCE_V4.md: for every reference of version 4, what was fetched, what was read and where
the paper uses it.

    python make_reference_evidence.py

Reads   ../refs/references.json      the reference database (bibliographic data and how each record was checked)
        ../refs/abstracts.json       the abstract that was read for each source, with where it was read
        ../refs/arxiv_records.json   the arXiv records of the three preprints
        ../content/*.txt             the text of the paper, to find the sentences that cite each source
Writes  REFERENCE_EVIDENCE_V4.md in the "Claude Paper" folder.
Standard library only. The file is generated: change the sources above and run the script again.
"""
import datetime
import json
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
V4 = HERE.parent
PAPER = V4.parents[1]
sys.path.insert(0, str(HERE))

import apa  # noqa: E402

CONTENT_FILES = [
    ("01_chapter1.txt", "Chapter I"),
    ("02_chapter2.txt", "Chapter II"),
    ("03_chapter3_a.txt", "Chapter III"),
    ("03_chapter3_b.txt", "Chapter III"),
    ("03_chapter3_c.txt", "Chapter III"),
    ("04_chapter4_5.txt", "Chapters IV and V"),
    ("05_appendices.txt", "Appendices"),
]
ALIASES = {"quthb2025": "sayyidu2025", "gao2026": "gao2025"}      # key in the paper -> key in abstracts.json
ARXIV = {"sanh2019": "1910.01108v4", "hinton2015": "1503.02531v1", "xu2024": "2402.13116v4"}
NOT_CITED_REASONS = {
    "baccay2025": "the page of the Philippine Information Agency refuses automated access; what it says was seen only "
                  "through a search service, so no sentence of the paper rests on it",
    "iso5348": "only the catalogue entry was confirmed; the standard itself was not read, so it is not cited",
}
DEFAULT_NOT_CITED = ("the bibliographic record was confirmed at Crossref, but neither an abstract nor the text could "
                     "be read, so no sentence of the paper rests on it")
TYPE_NAMES = {
    "journal": "journal article", "proceedings": "conference paper", "book": "book", "chapter": "book chapter",
    "report": "report", "news_site": "news report", "newspaper": "news report", "datasheet": "data sheet",
    "webpage": "web page", "preprint": "preprint", "standard": "standard",
}


def load(name):
    return json.loads((V4 / "refs" / name).read_text(encoding="utf-8"))


def what_was_read(key, references, abstracts, arxiv):
    """Returns (level, sentence). Level is one of: document, full text, abstract."""
    if key in ARXIV:
        length = len(arxiv[ARXIV[key]].get("summary", ""))
        return "abstract", f"the abstract in the arXiv record ({length:,} characters)"
    record = abstracts.get(key) or abstracts.get(ALIASES.get(key, ""))
    if record:
        source = re.sub(r"\?error=cookies_not_supported&code=[0-9a-f-]+", "", record.get("source", ""))
        length = len(record.get("text", ""))
        if source.startswith("author accepted manuscript"):
            return "full text", source
        if source == "OpenAlex":
            place = "the abstract held by OpenAlex"
        elif source == "Crossref":
            place = "the abstract deposited at Crossref"
        elif source == "Semantic Scholar":
            place = "the abstract held by Semantic Scholar"
        elif source.startswith("publisher page"):
            place = "the abstract on the publisher's page" + source[len("publisher page"):].replace(" (meta description)", "").replace(" abstract (Springer)", "")
        else:
            place = "the " + source if source.startswith("abstract") else source
        extra = ""
        if record.get("replaced_machine_summary"):
            extra = "; until 2026-11-29 only a machine-written summary of this source had been read"
        return "abstract", f"{place} ({length:,} characters){extra}"
    return "document", references[key].get("checked", "")


class Plain:
    """Turns the light markup of the content files into plain text for quoting."""

    def __init__(self, citer, numbers):
        self.citer = citer
        self.numbers = numbers

    def cite(self, kind, argument):
        items = []
        for part in argument.split(";"):
            key, _, locator = part.partition("@")
            items.append((key.strip(), locator.strip() or None))
        if kind == "c":
            return "(" + self.citer.parenthetical(items) + ")"
        return self.citer.narrative(items[0][0], items[0][1])

    def math(self, formula):
        replacements = [
            (r"\{,\}", ","), (r"\\times", "×"), (r"\\approx", "≈"), (r"\\,", " "), (r"\\left\|", "|"),
            (r"\\right\|", "|"), (r"\\sqrt\{([^}]*)\}", r"√\1"), (r"\\text\{([^}]*)\}", r"\1"),
            (r"\\bar\{([^}]*)\}", r"\1 (mean)"), (r"\\Delta", "Δ"), (r"\\pi", "π"), (r"\^\{([^}]*)\}", r"^\1"),
            (r"_\{([^}]*)\}", r"_\1"), (r"\\", ""),
        ]
        for pattern, replacement in replacements:
            formula = re.sub(pattern, replacement, formula)
        return formula

    def text(self, value):
        def replace(match):
            if match.group("mark") is not None:
                return "[" + match.group("mark") + "]"
            if match.group("kind"):
                kind, argument = match.group("kind"), match.group("argument").strip()
                if kind in "ct":
                    return self.cite(kind, argument)
                label = {"f": "Figure ", "tb": "Table ", "e": ""}[kind]
                return label + str(self.numbers[kind].get(argument, "?"))
            if match.group("math") is not None:
                return self.math(match.group("math"))
            return match.group("bold") if match.group("bold") is not None else match.group("italic")

        pattern = re.compile(
            r"\[\[(?P<mark>.+?)\]\]|\{(?P<kind>c|t|f|tb|e):(?P<argument>[^}]+)\}|\$(?P<math>[^$]+)\$"
            r"|\*\*(?P<bold>.+?)\*\*|\*(?P<italic>[^*]+)\*", re.S)
        return re.sub(r"\s+", " ", pattern.sub(replace, value)).strip()


def sentences(paragraph):
    """Splits a paragraph of markup into sentences without cutting inside {...}, $...$ or [[...]]."""
    protected = []

    def protect(match):
        protected.append(match.group(0))
        return f"\x00{len(protected) - 1}\x00"

    masked = re.sub(r"\{[^}]*\}|\$[^$]*\$|\[\[.*?\]\]", protect, paragraph)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z\x00*])", masked)
    return [re.sub(r"\x00(\d+)\x00", lambda match: protected[int(match.group(1))], part) for part in parts]


def collect_uses(texts, plain):
    """key -> list of (chapter, section, kind, plain text) in the order of the paper."""
    uses = {}
    for (name, chapter), text in texts:
        section, in_table, table_label = chapter, False, ""
        for line in text.split("\n"):
            line = line.strip()
            if not line:
                continue
            if line.startswith("@chapter "):
                section = chapter
                continue
            if line.startswith(("@h2 ", "@h3 ")):
                section = line[4:].strip()
                continue
            if line.startswith("@table "):
                in_table = True
                key = line[len("@table "):].split("|")[0].strip()
                table_label = f"Table {plain.numbers['tb'].get(key, '?')}"
                continue
            if line.startswith("@endtable"):
                in_table = False
                continue
            if line.startswith("@") and not line.startswith(("@where ", "@def ")):
                continue
            if line.startswith("- "):
                line = line[2:]
            if line.startswith("@where "):
                line = line[len("@where "):]
            if line.startswith("@def "):
                line = line[len("@def "):].replace("|", ":", 1)
            pieces = [line] if in_table else sentences(line)
            for piece in pieces:
                keys = []
                for match in re.finditer(r"\{[ct]:([^}]+)\}", piece):
                    for part in match.group(1).split(";"):
                        keys.append(part.split("@")[0].strip())
                if not keys:
                    continue
                if in_table:
                    quoted = plain.text(" / ".join(cell.strip() for cell in piece.split("|")))
                    kind = f"row of {table_label}"
                else:
                    quoted = plain.text(piece)
                    kind = "sentence"
                for key in dict.fromkeys(keys):
                    uses.setdefault(key, []).append((chapter, section, kind, quoted))
    return uses


def main():
    references = load("references.json")
    abstracts = load("abstracts.json")
    arxiv = load("arxiv_records.json")
    texts = [((name, chapter), (V4 / "content" / name).read_text(encoding="utf-8").replace("\r\n", "\n"))
             for name, chapter in CONTENT_FILES]

    numbers = {"f": {}, "tb": {}, "e": {}}
    ordered = []
    for _label, text in texts:
        for line in text.split("\n"):
            if line.startswith("@figure "):
                numbers["f"][line[len("@figure "):].split("|")[0].strip()] = len(numbers["f"]) + 1
            elif line.startswith("@table "):
                numbers["tb"][line[len("@table "):].split("|")[0].strip()] = len(numbers["tb"]) + 1
            elif line.startswith("@eq "):
                numbers["e"][line[4:].strip()] = len(numbers["e"]) + 1
        for match in re.finditer(r"\{[ct]:([^}]+)\}", text):
            for part in match.group(1).split(";"):
                ordered.append(part.split("@")[0].strip())
    citer = apa.Citer(references)
    citer.prepare(ordered)
    plain = Plain(citer, numbers)
    uses = collect_uses(texts, plain)
    listed = citer.reference_list()
    cited = [key for key, _runs in listed]

    levels, kinds, years, chapters = Counter(), Counter(), Counter(), Counter()
    rows = []
    for position, (key, runs) in enumerate(listed, start=1):
        entry = references[key]
        level, read = what_was_read(key, references, abstracts, arxiv)
        levels[level] += 1
        kinds[TYPE_NAMES.get(entry.get("type"), entry.get("type", "other"))] += 1
        year = int(entry.get("year") or 0)
        years["2021 to 2026" if year >= 2021 else "2011 to 2020" if year >= 2011 else "2001 to 2010" if year >= 2001 else "before 2001"] += 1
        for chapter in dict.fromkeys(use[0] for use in uses.get(key, [])):
            chapters[chapter] += 1
        rows.append((position, key, apa.plain(runs), entry, level, read, uses.get(key, [])))

    today = datetime.date.today().isoformat()
    out = []
    add = out.append
    add("---")
    add("title: Claude Paper version 4 - what was read of every reference")
    add("type: generated-evidence-table")
    add("project: SHM-Capstone / Claude Paper")
    add("status: generated from the reference database and the text of version 4; abstract-level evidence for most sources")
    add(f"updated: {today}")
    add("generator: work/v4/build/make_reference_evidence.py")
    add("tags: [shm-capstone, claude-paper, references, evidence, version-4]")
    add("---")
    add("")
    add(f"# What was read of the {len(cited)} references of version 4")
    add("")
    add("> ICM: L3 reference of vault stage `.obsidian-vault/13-claude-build-documents/CONTEXT.md`.  ")
    add("> **Input**: `work/v4/refs/references.json`, `work/v4/refs/abstracts.json`, `work/v4/refs/arxiv_records.json`, "
        "`work/v4/content/*.txt`.  ")
    add("> **Output**: this file. It is generated by `work/v4/build/make_reference_evidence.py`; do not edit it by hand.")
    add("")
    add("Every reference in the reference list of `SHM_Research_Claude_Revision_v4_Rewrite.docx` is listed here with "
        "three things: how its bibliographic record was confirmed, what of its content was actually read, and the "
        "sentences of the paper that rest on it. A reference is in the paper only if at least its abstract was read.")
    add("")
    add("## How to read the entries")
    add("")
    add("| Word used below | What it means | Status in the project's vocabulary |")
    add("| --- | --- | --- |")
    add("| **document** | The document or page itself was opened and the pages named were read | verified for the facts taken from those pages |")
    add("| **full text** | The whole article was read in an open copy | verified for the statement it is cited for |")
    add("| **abstract** | Only the abstract was read, at the place named. The paper says of such a source only what its abstract says | partially verified: the full text was not read |")
    add("")
    add("The bibliographic data (authors, year, title, journal, volume, pages, DOI) were not typed from memory: they "
        "come from the Crossref record of each DOI, from the arXiv record, or from the document itself. A matching "
        "record shows that the source exists and is described correctly. It does not show that the source is right.")
    add("")
    add("**Before the final manuscript, read in full the sources your panel is most likely to ask about**, and check "
        "each sentence quoted below against them. The ones cited most often are listed in the next section.")
    add("")
    add("## Counts")
    add("")
    add("| What was read | References |")
    add("| --- | ---: |")
    for level in ("document", "full text", "abstract"):
        add(f"| {level} | {levels[level]} |")
    add(f"| **total** | **{len(cited)}** |")
    add("")
    add("| Kind of source | References |")
    add("| --- | ---: |")
    for kind, count in kinds.most_common():
        add(f"| {kind} | {count} |")
    add("")
    add("| Year of the source | References |")
    add("| --- | ---: |")
    for label in ("2021 to 2026", "2011 to 2020", "2001 to 2010", "before 2001"):
        add(f"| {label} | {years[label]} |")
    add("")
    add("| Part of the paper | References cited in it |")
    add("| --- | ---: |")
    for chapter in ("Chapter I", "Chapter II", "Chapter III", "Chapters IV and V", "Appendices"):
        add(f"| {chapter} | {chapters[chapter]} |")
    add("")
    most = sorted(rows, key=lambda row: -len(row[6]))[:12]
    add("Cited most often: " + "; ".join(f"{plain.cite('t', row[1])}, {len(row[6])} places" for row in most) + ".")
    add("")
    add("## The references, in the order of the reference list")
    add("")
    for position, key, entry_text, entry, level, read, used in rows:
        add(f"### {position}. {plain.cite('t', key)}")
        add("")
        add(f"- **Entry:** {entry_text}")
        add(f"- **Key in the files:** `{key}`; {TYPE_NAMES.get(entry.get('type'), entry.get('type', 'other'))}")
        if level == "document":
            add(f"- **Read (document):** {read}")
        else:
            add(f"- **Record:** {entry.get('checked', '')}")
            add(f"- **Read ({level}):** {read}")
        places = Counter(f"{use[0]}, {use[1]}" if use[1] != use[0] else use[0] for use in used)
        add(f"- **Cited in {len(used)} place{'s' if len(used) != 1 else ''}:** " + "; ".join(
            f"{place}" + (f" ({count} times)" if count > 1 else "") for place, count in places.items()))
        for chapter, section, kind, quoted in used[:4]:
            add(f"  - {'Row' if kind.startswith('row') else 'Sentence'} ({kind if kind.startswith('row') else section}): \"{quoted}\"")
        if len(used) > 4:
            add(f"  - and {len(used) - 4} more place{'s' if len(used) - 4 != 1 else ''} in the paper")
        add("")
    not_cited = [key for key in references if key not in set(cited)]
    add(f"## In the database but not cited ({len(not_cited)})")
    add("")
    add("These records were collected while the paper was written. They are kept so that the work is not repeated, "
        "and they are not in the reference list.")
    add("")
    add("| Key | Source | Why it is not cited |")
    add("| --- | --- | --- |")
    for key in not_cited:
        entry = references[key]
        text = apa.plain(apa.reference_runs(entry)).replace("|", "/")
        add(f"| `{key}` | {text} | {NOT_CITED_REASONS.get(key, DEFAULT_NOT_CITED)} |")
    add("")
    target = PAPER / "REFERENCE_EVIDENCE_V4.md"
    target.write_bytes(("\n".join(out) + "\n").encode("utf-8"))
    print(f"wrote {target} ({len(cited)} references; read: {dict(levels)})")


if __name__ == "__main__":
    main()
