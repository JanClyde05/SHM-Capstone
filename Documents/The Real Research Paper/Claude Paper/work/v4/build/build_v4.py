"""Builds version 4 of the paper from the official CSU template and the content files.

    python build_v4.py

Reads   ../template/CSU-Undergraduate-Thesis-Manuscript-Format.docx   (styles, header, footer, front pages)
        ../content/00_front.json and the chapter files               (the text, in a light markup)
        ../refs/references.json                                       (the checked reference database)
        ../figures/out and the older figure folders                   (pictures)
        list_pages.json                                               (page numbers for the two lists, see below)
Writes  SHM_Research_Claude_Revision_v4_Rewrite.docx in the "Claude Paper" folder, and build_report.json here.

The page numbers in the List of Tables and the List of Figures are typed text, as in the template. They come from
list_pages.json, which export_v4.ps1 writes from Word itself (the printed page of every caption). build_all.ps1 runs
the passes: build, export, and build again if a page number changed. find_list_pages.py reads the same pages from
the exported PDF instead (it needs the pypdf package) and serves as a second, independent check.

Markup of the content files (one block per paragraph, blank line between blocks):
    @chapter CHAPTER I | TITLE        @h2 1.1 Heading        @h3 3.4.1 Heading        @appendices APPENDICES
    @list  followed by lines that start with "- "            numbered list
    @def Term | definition                                     definition of a term (sorted by the builder)
    @eq key  followed by a formula line                       numbered display equation
    @where text                                                paragraph without indent
    @figure key | file | [width=5.0 |] caption                 picture and caption
    @table key | caption ... @endtable                         numbered table; @cols, @size, @align lines, then rows "a | b"
                                                               (@keep: the table is never broken across two pages)
    @apptable A1 | caption ... @endtable                       appendix table, labelled Table A1 (@grid: a form with lines)
    @appfigure G1 | file | [width=5.2 |] caption               appendix picture, labelled Figure G1
    inline:  {c:key;key@p. 5} citation in brackets   {t:key} author (year)   {f:key} Figure n   {tb:key} Table n
             {e:key} equation number   $formula$   **bold**   *italic*   [[text for the owner to complete]]
"""
import json
import re
import struct
import sys
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
V4 = HERE.parent
PAPER = V4.parents[1]
sys.path.insert(0, str(HERE))

import apa      # noqa: E402
import omml     # noqa: E402

TEMPLATE = V4 / "template" / "CSU-Undergraduate-Thesis-Manuscript-Format.docx"
CONTENT = V4 / "content"
FIGURE_FOLDERS = [V4 / "figures" / "out", PAPER / "work" / "v3_figures", PAPER / "work" / "v2_figures"]
REFERENCES = V4 / "refs" / "references.json"
PAGES_FILE = HERE / "list_pages.json"
REPORT_FILE = HERE / "build_report.json"
TARGET = PAPER / "SHM_Research_Claude_Revision_v4_Rewrite.docx"
CHAPTER_FILES = ["01_chapter1.txt", "02_chapter2.txt", "03_chapter3_a.txt", "03_chapter3_b.txt", "03_chapter3_c.txt",
                 "04_chapter4_5.txt"]
APPENDIX_FILE = "05_appendices.txt"

TEXT_WIDTH_TWIPS = 8719                 # 12240 - 2160 - 1361
TEXT_WIDTH_EMU = 5536565                # the width of the template's own full-width figure
EMU_PER_INCH = 914400


# ============================================================================= small helpers
def esc(value):
    return escape(value)


def read_part(archive, name):
    return archive.read(name).decode("utf-8")


def top_level_blocks(body):
    """The paragraphs, tables and section properties of a document body, each as its own XML string."""
    blocks, position = [], 0
    opener = re.compile(r"<w:(p|tbl|sectPr)[ >]")
    while True:
        match = opener.search(body, position)
        if not match:
            return blocks
        tag, start, depth, index = match.group(1), match.start(), 0, match.start()
        scan = re.compile(rf"<w:{tag}[ >/]|</w:{tag}>")
        while True:
            found = scan.search(body, index)
            if found.group(0).startswith("</"):
                depth -= 1
                index = found.end()
            else:
                close = body.find(">", found.start())
                index = close + 1
                if body[close - 1] != "/":
                    depth += 1
            if depth == 0:
                break
        blocks.append(body[start:index])
        position = index


def strip_bookmarks(xml):
    xml = re.sub(r"<w:bookmarkStart [^>]*/>", "", xml)
    return re.sub(r"<w:bookmarkEnd [^>]*/>", "", xml)


def image_size(path):
    """Width and height in pixels of a PNG file."""
    with open(path, "rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"not a PNG file: {path}")
    return struct.unpack(">II", header[16:24])


# ============================================================================= runs and paragraphs
def run(text, bold=False, italic=False, highlight=False, size=None, underline=False):
    if text == "":
        return ""
    properties = ""
    if bold:
        properties += "<w:b/><w:bCs/>"
    if italic:
        properties += "<w:i/><w:iCs/>"
    if underline:
        properties += '<w:u w:val="single"/>'
    if highlight:
        properties += '<w:highlight w:val="yellow"/>'
    if size:
        properties += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
    wrapped = f"<w:rPr>{properties}</w:rPr>" if properties else ""
    return f'<w:r>{wrapped}<w:t xml:space="preserve">{esc(text)}</w:t></w:r>'


def paragraph(runs, style=None, properties=""):
    style_xml = f'<w:pStyle w:val="{style}"/>' if style else ""
    inner = style_xml + properties
    return f"<w:p>{'<w:pPr>' + inner + '</w:pPr>' if inner else ''}{runs}</w:p>"


PAGE_BREAK = "<w:pageBreakBefore/>"
NO_INDENT = '<w:ind w:firstLine="0"/>'


class Builder:
    def __init__(self):
        self.front = json.loads((CONTENT / "00_front.json").read_text(encoding="utf-8"))
        self.references = json.loads(REFERENCES.read_text(encoding="utf-8"))
        self.citer = apa.Citer(self.references)
        self.pages = json.loads(PAGES_FILE.read_text(encoding="utf-8")) if PAGES_FILE.exists() else {}
        self.figure_numbers, self.table_numbers, self.equation_numbers = {}, {}, {}
        self.figures, self.tables = [], []          # (number, caption) in order, for the two lists
        self.media = {}                             # file name in the package -> source path
        self.relationships = []                     # (rId, target)
        self.next_relationship = 100
        self.next_drawing = 5001
        self.new_numbering = []                     # numId values of the numbered lists created
        self.next_num_id = None
        self.pending_break = False
        self.report = {"citations": {}, "placeholders": 0, "words": 0}

    # ------------------------------------------------------------------------- content files
    def load(self, name):
        return (CONTENT / name).read_text(encoding="utf-8").replace("\r\n", "\n")

    def prescan(self, texts):
        """Numbers the figures, tables and equations and collects the citation keys, in the order of the text."""
        keys = []
        for text in texts:
            for line in text.split("\n"):
                if line.startswith("@figure "):
                    key = line[len("@figure "):].split("|")[0].strip()
                    self.figure_numbers[key] = len(self.figure_numbers) + 1
                elif line.startswith("@table "):
                    key = line[len("@table "):].split("|")[0].strip()
                    self.table_numbers[key] = len(self.table_numbers) + 1
                elif line.startswith("@eq "):
                    self.equation_numbers[line[4:].strip()] = len(self.equation_numbers) + 1
            for match in re.finditer(r"\{[ct]:([^}]+)\}", text):
                for part in match.group(1).split(";"):
                    keys.append(part.split("@")[0].strip())
        self.citer.prepare(keys)
        return list(dict.fromkeys(keys))

    # ------------------------------------------------------------------------- inline markup
    INLINE = re.compile(
        r"\[\[(?P<mark>.+?)\]\]"
        r"|\{(?P<kind>c|t|f|tb|e):(?P<argument>[^}]+)\}"
        r"|\$(?P<math>[^$]+)\$"
        r"|\*\*(?P<bold>.+?)\*\*"
        r"|\*(?P<italic>[^*]+)\*",
        re.S,
    )

    def cite(self, kind, argument):
        items = []
        for part in argument.split(";"):
            key, _, locator = part.partition("@")
            items.append((key.strip(), locator.strip() or None))
        for key, _locator in items:
            self.report["citations"][key] = self.report["citations"].get(key, 0) + 1
        if kind == "c":
            return "(" + self.citer.parenthetical(items) + ")"
        key, locator = items[0]
        return self.citer.narrative(key, locator)

    def inline(self, text, bold=False, italic=False, highlight=False, size=None):
        out, position = [], 0

        def plain(value):
            return run(value, bold=bold, italic=italic, highlight=highlight, size=size)

        for match in self.INLINE.finditer(text):
            out.append(plain(text[position:match.start()]))
            position = match.end()
            if match.group("mark") is not None:
                self.report["placeholders"] += 0 if highlight else 1
                out.append(self.inline("[" + match.group("mark") + "]", bold, italic, True, size))
            elif match.group("kind"):
                kind, argument = match.group("kind"), match.group("argument").strip()
                if kind in "ct":
                    out.append(plain(self.cite(kind, argument)))
                elif kind == "f":
                    out.append(plain(f"Figure {self.figure_numbers[argument]}"))
                elif kind == "tb":
                    out.append(plain(f"Table {self.table_numbers[argument]}"))
                else:
                    out.append(plain(str(self.equation_numbers[argument])))
            elif match.group("math") is not None:
                out.append(omml.inline(match.group("math")))
            elif match.group("bold") is not None:
                out.append(self.inline(match.group("bold"), True, italic, highlight, size))
            else:
                out.append(self.inline(match.group("italic"), bold, True, highlight, size))
        out.append(plain(text[position:]))
        return "".join(out)

    # ------------------------------------------------------------------------- block builders
    def heading(self, level, text):
        properties = ""
        if self.pending_break:
            properties = PAGE_BREAK
            self.pending_break = False
        return paragraph(run(text), style=f"Heading{level}", properties=properties)

    def body(self, text, indent=True):
        self.report["words"] += len(re.sub(r"\{[^}]*\}|\$|\*|\[\[|\]\]", " ", text).split())
        return paragraph(self.inline(text), properties="" if indent else NO_INDENT)

    def numbered_list(self, items, continued=False):
        if continued:
            number = self.new_numbering[-1]          # goes on with the numbers of the list before it
        else:
            number = self.next_num_id
            self.next_num_id += 1
            self.new_numbering.append(number)
        properties = f'<w:numPr><w:ilvl w:val="0"/><w:numId w:val="{number}"/></w:numPr>'
        for item in items:
            self.report["words"] += len(item.split())
        return "".join(paragraph(self.inline(item), style="ListParagraph", properties=properties) for item in items)

    def definition(self, term, text):
        self.report["words"] += len(text.split()) + len(term.split())
        return paragraph(run(term + ".", bold=True, italic=True) + self.inline(" " + text))

    def equation(self, key, formula):
        number = self.equation_numbers[key]
        no_borders = "".join(f'<w:{side} w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
                             for side in ("top", "left", "bottom", "right", "insideH", "insideV"))
        table = (
            '<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/>'
            f"<w:tblBorders>{no_borders}</w:tblBorders>"
            '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/>'
            '</w:tblPr><w:tblGrid><w:gridCol w:w="8005"/><w:gridCol w:w="704"/></w:tblGrid><w:tr><w:trPr><w:cantSplit/></w:trPr>'
            '<w:tc><w:tcPr><w:tcW w:w="8005" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
            '<w:p><w:pPr><w:pStyle w:val="NoSpacing"/><w:keepNext/><w:tabs><w:tab w:val="clear" w:pos="3750"/><w:tab w:val="clear" w:pos="4680"/></w:tabs>'
            '<w:spacing w:before="120" w:after="120"/><w:ind w:left="699"/><w:jc w:val="center"/></w:pPr>'
            f"{omml.display(formula)}</w:p></w:tc>"
            '<w:tc><w:tcPr><w:tcW w:w="704" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
            '<w:p><w:pPr><w:pStyle w:val="NoSpacing"/><w:ind w:right="-111"/><w:jc w:val="right"/></w:pPr>'
            f"{run(f'({number})')}</w:p></w:tc></w:tr></w:tbl>"
        )
        return table + paragraph("", style="NoSpacing", properties='<w:keepNext/>')

    def find_figure(self, name):
        for folder in FIGURE_FOLDERS:
            if (folder / name).exists():
                return folder / name
        raise FileNotFoundError(f"figure file not found: {name}")

    def figure(self, key, name, caption, width_in=None, appendix=False):
        source = self.find_figure(name)
        number = key if appendix else self.figure_numbers[key]
        package_name = f"v4_figure_{number}{source.suffix.lower()}" if appendix else f"v4_figure_{number:02d}{source.suffix.lower()}"
        self.media[package_name] = source
        relationship = f"rId{self.next_relationship}"
        self.next_relationship += 1
        self.relationships.append((relationship, f"media/{package_name}"))
        width_px, height_px = image_size(source)
        cx = int(width_in * EMU_PER_INCH) if width_in else TEXT_WIDTH_EMU
        cy = int(round(cx * height_px / width_px))
        drawing_id = self.next_drawing
        self.next_drawing += 1
        picture = (
            '<w:p><w:pPr><w:pStyle w:val="NoSpacing"/><w:keepNext/><w:spacing w:before="120"/><w:jc w:val="center"/></w:pPr>'
            '<w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            '<wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="{drawing_id}" name="Figure {number}" descr="{esc(caption)}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="{drawing_id}" name="{esc(package_name)}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{relationship}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            "</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>"
        )
        if not appendix:
            self.figures.append((number, caption))
        caption_xml = paragraph(run(f"Figure {number}.", bold=True) + self.inline(" " + caption), properties=NO_INDENT)
        return picture + caption_xml

    def table(self, label, caption, options, rows, listed=True):
        """A three-line table as in the template: double rule above and below, single rule under the heading row."""
        columns = len(rows[0])
        weights = options.get("cols") or [1.0] * columns
        scale = min(1.0, TEXT_WIDTH_TWIPS / (sum(weights) * 1440))
        widths = [int(weight * 1440 * scale) for weight in weights]
        aligns = options.get("align") or ["l"] * columns
        size = int(round(float(options.get("size", 12)) * 2))
        if listed:
            self.tables.append((label, caption))
        caption_xml = paragraph(run(f"Table {label}.", bold=True) + self.inline(" " + caption), style="NoSpacing",
                                properties='<w:keepNext/><w:spacing w:before="120" w:after="60"/>')
        grid = bool(options.get("grid"))         # a form to be filled in by hand has a line around every cell
        if grid:
            borders = "".join(f'<w:{side} w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
                              for side in ("top", "left", "bottom", "right", "insideH", "insideV"))
        else:
            borders = ('<w:top w:val="double" w:sz="4" w:space="0" w:color="auto"/><w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
                       '<w:bottom w:val="double" w:sz="4" w:space="0" w:color="auto"/><w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
                       '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/><w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>')
        out = ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/>'
               f'<w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{borders}</w:tblBorders><w:tblLayout w:type="fixed"/>'
               '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
               "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{width}"/>' for width in widths) + "</w:tblGrid>")
        last = len(rows) - 1
        # Rough height of the table in points, to decide whether it should stay on one page.
        points = size / 2
        height = 0.0
        for row in rows:
            lines = 1
            for column, cell in enumerate(row):
                plain_cell = re.sub(r"\{[^}]*\}", "Author et al. (2020)", cell)
                per_line = max(4.0, (widths[column] / 20 - 11) / (points * 0.47))
                lines = max(lines, -(-len(plain_cell) // int(per_line)))
            height += lines * points * 1.15 + 4
        short = height <= 330 or options.get("grid") or options.get("keep")
        for row_index, row in enumerate(rows):
            header = row_index == 0
            # A short table stays on one page; a long one may break, but never leaves one or two rows alone.
            keep = row_index < last and (short or header or row_index >= last - 2)
            keep_xml = "<w:keepNext/>" if keep else ""
            out += "<w:tr><w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if header else "") + "</w:trPr>"
            for column, cell in enumerate(row):
                cell_borders = ('<w:tcBorders><w:top w:val="double" w:sz="4" w:space="0" w:color="auto"/>'
                                '<w:bottom w:val="single" w:sz="4" w:space="0" w:color="auto"/></w:tcBorders>') if header and not grid else ""
                align = "center" if header or aligns[column] == "c" else "left"
                runs = self.inline(cell, bold=header, size=size)
                self.report["words"] += len(cell.split())
                out += (f'<w:tc><w:tcPr><w:tcW w:w="{widths[column]}" w:type="dxa"/>{cell_borders}'
                        f'<w:vAlign w:val="{"center" if header else "top"}"/></w:tcPr>'
                        f'<w:p><w:pPr><w:pStyle w:val="NoSpacing"/>{keep_xml}<w:spacing w:before="40" w:after="40"/><w:jc w:val="{align}"/>'
                        f'<w:rPr><w:sz w:val="{size}"/><w:szCs w:val="{size}"/></w:rPr></w:pPr>{runs}</w:p></w:tc>')
            out += "</w:tr>"
        out += "</w:tbl>"
        return caption_xml + out + paragraph("", style="NoSpacing")

    # ------------------------------------------------------------------------- the content parser
    def render(self, text):
        out, lines, index = [], text.split("\n"), 0
        definitions = []

        def flush_definitions():
            if definitions:
                for term, value in sorted(definitions, key=lambda item: re.sub(r"[^a-z0-9 ]", "", item[0].lower())):
                    out.append(self.definition(term, value))
                definitions.clear()

        while index < len(lines):
            line = lines[index].rstrip()
            index += 1
            if not line.strip():
                continue
            if not line.startswith("@def "):
                flush_definitions()
            if line.startswith("@chapter "):
                first, second = [part.strip() for part in line[len("@chapter "):].split("|")]
                out.append(self.heading(1, first))
                out.append(self.heading(1, second))
            elif line.startswith("@appendices "):
                self.pending_break = True
                out.append(self.heading(1, line[len("@appendices "):].strip()))
            elif line.startswith("@h2 "):
                out.append(self.heading(2, line[4:].strip()))
            elif line.startswith("@h3 "):
                out.append(self.heading(3, line[4:].strip()))
            elif line.startswith("@pagebreak"):
                self.pending_break = True
            elif line.startswith("@list"):
                items = []
                while index < len(lines) and lines[index].startswith("- "):
                    items.append(lines[index][2:].strip())
                    index += 1
                out.append(self.numbered_list(items, continued="continue" in line))
            elif line.startswith("@def "):
                term, value = line[5:].split("|", 1)
                definitions.append((term.strip(), value.strip()))
            elif line.startswith("@eq "):
                key = line[4:].strip()
                while not lines[index].strip():
                    index += 1
                out.append(self.equation(key, lines[index].strip()))
                index += 1
            elif line.startswith("@where "):
                out.append(self.body(line[len("@where "):], indent=False))
            elif line.startswith("@figure "):
                parts = [part.strip() for part in line[len("@figure "):].split("|")]
                key, name, rest = parts[0], parts[1], parts[2:]
                width = None
                if rest[0].startswith("width="):
                    width = float(rest[0].split("=")[1])
                    rest = rest[1:]
                out.append(self.figure(key, name, " | ".join(rest), width))
            elif line.startswith("@appfigure "):
                parts = [part.strip() for part in line[len("@appfigure "):].split("|")]
                key, name, rest = parts[0], parts[1], parts[2:]
                width = None
                if rest[0].startswith("width="):
                    width = float(rest[0].split("=")[1])
                    rest = rest[1:]
                out.append(self.figure(key, name, " | ".join(rest), width, appendix=True))
            elif line.startswith("@table ") or line.startswith("@apptable "):
                appendix = line.startswith("@apptable ")
                key, caption = [part.strip() for part in line.split(" ", 1)[1].split("|", 1)]
                options, rows = {}, []
                while not lines[index].startswith("@endtable"):
                    row = lines[index].rstrip()
                    index += 1
                    if not row.strip():
                        continue
                    if row.startswith("@cols "):
                        options["cols"] = [float(value) for value in row[6:].split(",")]
                    elif row.startswith("@align "):
                        options["align"] = [value.strip() for value in row[7:].split(",")]
                    elif row.startswith("@size "):
                        options["size"] = row[6:].strip()
                    elif row.startswith("@grid"):
                        options["grid"] = True
                    elif row.startswith("@keep"):
                        options["keep"] = True
                    else:
                        rows.append([cell.strip() for cell in row.split("|")])
                index += 1
                width = max(len(row) for row in rows)
                rows = [row + [""] * (width - len(row)) for row in rows]
                label = key if appendix else str(self.table_numbers[key])
                out.append(self.table(label, caption, options, rows, listed=not appendix))
            else:
                out.append(self.body(line))
        flush_definitions()
        return "".join(out)

    # ------------------------------------------------------------------------- front pages from the template
    def front_pages(self, blocks):
        front = self.front
        title = " ".join(front["title_lines"])
        out = []

        def keep(first, last):
            out.extend(strip_bookmarks(block) for block in blocks[first:last + 1])

        centered = '<w:jc w:val="center"/>'
        # title page: blocks 0 to 29
        title_runs = ""
        for number, line in enumerate(front["title_lines"]):
            title_runs += f"<w:r><w:t>{esc(line)}</w:t></w:r>"
            if number < len(front["title_lines"]) - 1:
                title_runs += '<w:r><w:t xml:space="preserve"> </w:t></w:r><w:r><w:br/></w:r>'
        out.append(paragraph(title_runs, style="Title"))
        keep(1, 13)
        out.append(paragraph(run(front["degree_upper"], bold=True), style="NoSpacing",
                             properties='<w:spacing w:line="480" w:lineRule="auto"/>' + centered))
        keep(15, 23)
        out.append(paragraph(run(front["researcher"]), style="NoSpacing", properties=centered))
        for _ in range(3):
            out.append(paragraph("", style="NoSpacing", properties=centered))
        keep(28, 28)
        out.append(paragraph(run(front["title_page_date"]) + '<w:r><w:br w:type="page"/></w:r>', style="NoSpacing", properties=centered))

        # approval sheet: blocks 30 to 60
        keep(30, 30)
        out.append(paragraph(
            run("This thesis titled ") + run(f"\u201c{title}\u201d", bold=True) + run(", prepared and submitted by ")
            + run(front["researcher"], bold=True)
            + run(f' in partial fulfilment of the requirements for the degree, {front["degree_text"]}, is hereby recommended for final defense.'),
            style="NoSpacing"))
        keep(32, 34)
        adviser_tabs = '<w:tabs><w:tab w:val="clear" w:pos="3750"/><w:tab w:val="clear" w:pos="4680"/><w:tab w:val="center" w:pos="6390"/></w:tabs>'
        out.append(paragraph("<w:r><w:tab/></w:r>" + run(front["adviser"], bold=True, underline=True), style="NoSpacing", properties=adviser_tabs))
        keep(36, 41)
        out.append(paragraph(run(front["panel_chair"], bold=True, underline=True, highlight=True), style="NoSpacing", properties=centered))
        keep(43, 46)
        member_tabs = ('<w:tabs><w:tab w:val="clear" w:pos="3750"/><w:tab w:val="clear" w:pos="4680"/><w:tab w:val="center" w:pos="2160"/>'
                       '<w:tab w:val="center" w:pos="6570"/></w:tabs>')
        out.append(paragraph("<w:r><w:tab/></w:r>" + run(front["panel_members"][0], bold=True, underline=True, highlight=True)
                             + "<w:r><w:tab/></w:r>" + run(front["panel_members"][1], bold=True, underline=True, highlight=True),
                             style="NoSpacing", properties=member_tabs))
        keep(48, 52)
        out.append(paragraph(run(front["department_chair"], bold=True, underline=True), style="NoSpacing", properties=centered))
        keep(54, 56)
        out.append(paragraph(
            run(f'Accepted and approved in partial fulfillment of the requirements for the degree, {front["degree_text"]}.'),
            style="NoSpacing",
            properties='<w:tabs><w:tab w:val="clear" w:pos="3750"/><w:tab w:val="clear" w:pos="4680"/></w:tabs><w:ind w:firstLine="720"/>'))
        keep(58, 59)
        date_tabs = ('<w:tabs><w:tab w:val="clear" w:pos="3750"/><w:tab w:val="clear" w:pos="4680"/><w:tab w:val="center" w:pos="1440"/>'
                     '<w:tab w:val="center" w:pos="6390"/></w:tabs>')
        out.append(paragraph("<w:r><w:tab/></w:r>" + run(front["approval_date"], bold=True, underline=True, highlight=True)
                             + "<w:r><w:tab/></w:r>" + run(front["dean"], bold=True, underline=True), style="NoSpacing", properties=date_tabs))
        out.append(paragraph("<w:r><w:tab/></w:r>" + run("Date") + "<w:r><w:tab/></w:r>" + run("Dean, College")
                             + '<w:r><w:br w:type="page"/></w:r>', style="NoSpacing", properties=date_tabs))

        # dedication: blocks 61 to 70
        keep(61, 61)
        out.append(paragraph(self.inline(front["dedication"])))
        keep(63, 66)
        out.append(paragraph(run(front["researcher"], bold=True), style="NoSpacing", properties='<w:jc w:val="right"/>'))
        keep(68, 68)
        out.append(paragraph(run("Researcher"), style="NoSpacing", properties='<w:jc w:val="right"/>'))
        keep(70, 70)

        # acknowledgement: blocks 71 to 74
        keep(71, 71)
        out.append(paragraph(self.inline(front["acknowledgement"])))
        keep(73, 75)

        # table of contents: one field that Word fills in when the fields are updated
        out.append('<w:p><w:pPr><w:pStyle w:val="TOC1"/></w:pPr><w:r><w:fldChar w:fldCharType="begin" w:dirty="true"/></w:r>'
                   '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-3" \\h \\z \\u </w:instrText></w:r>'
                   '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
                   "<w:r><w:t>Right-click here and choose Update Field to build the table of contents.</w:t></w:r>"
                   '<w:r><w:fldChar w:fldCharType="end"/></w:r></w:p>')
        keep(126, 126)
        return out

    def list_page(self, blocks, heading_index, header_index, break_index, entries, kind):
        tabs = ('<w:tabs><w:tab w:val="center" w:pos="540"/><w:tab w:val="left" w:pos="1260"/><w:tab w:val="center" w:leader="dot" w:pos="8460"/></w:tabs>'
                '<w:spacing w:after="100" w:line="240" w:lineRule="auto"/><w:ind w:left="1260" w:right="1519" w:hanging="1260"/><w:jc w:val="left"/>')
        out = [strip_bookmarks(blocks[heading_index]), strip_bookmarks(blocks[header_index])]
        for number, caption in entries:
            page = str(self.pages.get(kind, {}).get(str(number), ""))
            title = re.sub(r"\{[^}]*\}|\*", "", caption).strip()
            out.append(paragraph("<w:r><w:tab/></w:r>" + run(str(number)) + "<w:r><w:tab/></w:r>" + self.inline(caption if "{" not in caption else title)
                                 + "<w:r><w:tab/></w:r>" + run(page), properties=tabs))
        out.append(strip_bookmarks(blocks[break_index]))
        return out

    def abstract(self, blocks):
        front = self.front
        tabs = '<w:tabs><w:tab w:val="left" w:pos="1890"/></w:tabs><w:ind w:left="2160" w:hanging="2160"/><w:jc w:val="left"/>'

        def line(label, value):
            return paragraph(run(label, bold=True) + "<w:r><w:tab/></w:r>" + run(":") + "<w:r><w:tab/></w:r>" + run(value), properties=tabs)

        section = re.search(r"<w:sectPr.*?</w:sectPr>", blocks[159], re.S).group(0)
        out = [strip_bookmarks(blocks[149])]
        out.append(line("TITLE", " ".join(front["title_lines"])))
        out.append(line("RESEARCHER", front["researcher"]))
        out.append(line("INSTITUTION", front["institution"]))
        out.append(line("DEGREE", front["degree_upper"]))
        out.append(line("YEAR", front["year"]))
        out.append(line("ADVISER", front["adviser_abstract"]))
        out.append(strip_bookmarks(blocks[156]))
        out.append(paragraph(self.inline(front["abstract"])))
        out.append(strip_bookmarks(blocks[158]))
        out.append(f'<w:p><w:pPr><w:ind w:firstLine="0"/>{section}</w:pPr>{run("Keywords", bold=True)}{run(": ")}'
                   f'{run(front["keywords"], italic=True)}</w:p>')
        return out

    def reference_list(self):
        self.pending_break = True
        out = [self.heading(1, "REFERENCES")]
        for _key, runs in self.citer.reference_list():
            out.append(paragraph("".join(run(text, italic=italic) for text, italic in runs), style="References",
                                 properties='<w:keepLines/><w:jc w:val="left"/>'))
        return out

    # ------------------------------------------------------------------------- the package
    def build(self):
        with zipfile.ZipFile(TEMPLATE) as archive:
            names = archive.namelist()
            parts = {name: archive.read(name) for name in names}
        document = parts["word/document.xml"].decode("utf-8")
        opening = document[:document.index("<w:body>") + len("<w:body>")]
        body = re.search(r"<w:body>(.*)</w:body>", document, re.S).group(1)
        blocks = top_level_blocks(body)
        numbering = parts["word/numbering.xml"].decode("utf-8")
        self.next_num_id = max(int(value) for value in re.findall(r'<w:num w:numId="(\d+)"', numbering)) + 1

        chapter_texts = [self.load(name) for name in CHAPTER_FILES]
        appendix_text = self.load(APPENDIX_FILE)
        cited = self.prescan(chapter_texts + [appendix_text, self.front["abstract"]])

        # The text is rendered first, in reading order, so that the first mention of a group author is spelled out there.
        chapters = [self.render(text) for text in chapter_texts]
        references = self.reference_list()
        appendix = self.render(appendix_text)

        pieces = self.front_pages(blocks)
        pieces += self.list_page(blocks, 127, 128, 137, self.tables, "tables")
        pieces += self.list_page(blocks, 138, 139, 148, self.figures, "figures")
        pieces += self.abstract(blocks)
        pieces += chapters + references + [appendix]
        pieces.append(blocks[-1])                      # the section properties of the body
        new_document = opening + "".join(pieces) + "</w:body></w:document>"

        # numbering: one new list for every numbered list of the paper, each starting again at 1
        additions = "".join(
            f'<w:num w:numId="{number}"><w:abstractNumId w:val="20"/><w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>'
            for number in self.new_numbering)
        numbering = numbering.replace("</w:numbering>", additions + "</w:numbering>")

        relationships = parts["word/_rels/document.xml.rels"].decode("utf-8")
        relationships = re.sub(r'<Relationship Id="rId12"[^>]*/>', "", relationships)      # the template's sample picture
        image_type = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"
        new_relationships = "".join(f'<Relationship Id="{identifier}" Type="{image_type}" Target="{target}"/>'
                                    for identifier, target in self.relationships)
        relationships = relationships.replace("</Relationships>", new_relationships + "</Relationships>")

        footer = parts["word/footer2.xml"].decode("utf-8")
        if "CIVIL ENGINEERING" not in footer:
            raise ValueError("the first-page footer of the template has changed")
        footer = footer.replace("CIVIL ENGINEERING", "ELECTRONICS ENGINEERING")

        core = parts["docProps/core.xml"].decode("utf-8")
        core = re.sub(r"<dc:title>.*?</dc:title>|<dc:title/>", f'<dc:title>{esc(" ".join(self.front["title_lines"]).title())}</dc:title>', core)
        core = re.sub(r"<dc:creator>.*?</dc:creator>", "<dc:creator>Jan Clyde T. Talosig</dc:creator>", core)

        parts["word/document.xml"] = new_document.encode("utf-8")
        parts["word/numbering.xml"] = numbering.encode("utf-8")
        parts["word/_rels/document.xml.rels"] = relationships.encode("utf-8")
        parts["word/footer2.xml"] = footer.encode("utf-8")
        parts["docProps/core.xml"] = core.encode("utf-8")
        del parts["word/media/image2.png"]
        names.remove("word/media/image2.png")
        for package_name, source in self.media.items():
            names.append(f"word/media/{package_name}")
            parts[f"word/media/{package_name}"] = source.read_bytes()

        with zipfile.ZipFile(TARGET, "w", zipfile.ZIP_DEFLATED) as archive:
            for name in names:
                archive.writestr(name, parts[name])

        self.report.update({
            "target": str(TARGET),
            "references_cited": len(cited),
            "figures": [[number, caption] for number, caption in self.figures],
            "tables": [[number, caption] for number, caption in self.tables],
            "equations": self.equation_numbers,
            "numbered_lists": len(self.new_numbering),
            "pages_file_used": PAGES_FILE.exists(),
        })
        REPORT_FILE.write_text(json.dumps(self.report, indent=1, ensure_ascii=False), encoding="utf-8")
        return self.report


if __name__ == "__main__":
    report = Builder().build()
    print(f'{report["target"]}')
    print(f'words in the body: {report["words"]}; references cited: {report["references_cited"]}; figures: {len(report["figures"])}; '
          f'tables: {len(report["tables"])}; equations: {len(report["equations"])}; places for the owner to complete: {report["placeholders"]}')
