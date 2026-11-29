"""Builds version 3 of the paper from version 2.

Version 3 = version 2 plus: design simulation, computer-aided design (boards, enclosure), the concept prototype,
the companion application, the engineering uses of a frequency, and three descriptive indicators.
Nothing of version 2 is reworded except where this file says so. Run with any Python 3:

    python build_v3.py

It writes SHM_Research_Claude_Revision_v3_CAD_Simulation.docx beside version 2. Page numbers in the List of Tables
and the List of Figures are taken from PAGE_NUMBERS below; they are filled in after a first export (see
set_list_pages.py) and the file is built again.
"""
import json
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
SOURCE = FOLDER / "SHM_Research_Claude_Revision_v2_ADXL335.docx"
TARGET = FOLDER / "SHM_Research_Claude_Revision_v3_CAD_Simulation.docx"
FIGURES = HERE / "v3_figures"
PAGES_FILE = HERE / "v3_list_pages.json"

TEXT_WIDTH_EMU = 5440680            # the width the paper's own full-width figures use (5.95 in)


# ----------------------------------------------------------------------------- small XML builders
def esc(value):
    return escape(value)


def text_run(value, bold=False, italic=False, lang=True):
    properties = ""
    if bold:
        properties += "<w:b/><w:bCs/>"
    if italic:
        properties += "<w:i/><w:iCs/>"
    if lang:
        properties += '<w:lang w:val="en-PH"/>'
    wrapped = f"<w:rPr>{properties}</w:rPr>" if properties else ""
    return f'<w:r>{wrapped}<w:t xml:space="preserve">{esc(value)}</w:t></w:r>'


MATH_FONT = '<w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/>'
MATH_CTRL = f"<m:ctrlPr><w:rPr>{MATH_FONT}<w:i/></w:rPr></m:ctrlPr>"


def m_r(value):
    return f'<m:r><w:rPr>{MATH_FONT}</w:rPr><m:t xml:space="preserve">{esc(value)}</m:t></m:r>'


def m_frac(numerator, denominator):
    return f"<m:f><m:fPr>{MATH_CTRL}</m:fPr><m:num>{numerator}</m:num><m:den>{denominator}</m:den></m:f>"


def m_bar(inner):
    return f'<m:acc><m:accPr><m:chr m:val="\u0304"/>{MATH_CTRL}</m:accPr><m:e>{inner}</m:e></m:acc>'


def m_sub(base, subscript):
    return f"<m:sSub><m:sSubPr>{MATH_CTRL}</m:sSubPr><m:e>{base}</m:e><m:sub>{subscript}</m:sub></m:sSub>"


def m_sqrt(inner):
    return f'<m:rad><m:radPr><m:degHide m:val="1"/>{MATH_CTRL}</m:radPr><m:deg/><m:e>{inner}</m:e></m:rad>'


def math(content):
    return f"<m:oMath>{content}</m:oMath>"


def body(*pieces):
    """A paragraph of running text in the paper's Normal style. A piece is a string or ready XML marked ("xml", ...)."""
    runs = "".join(piece[1] if isinstance(piece, tuple) else text_run(piece) for piece in pieces)
    return f'<w:p><w:pPr><w:rPr><w:lang w:val="en-PH"/></w:rPr></w:pPr>{runs}</w:p>'


def heading3(value):
    return f'<w:p><w:pPr><w:pStyle w:val="Heading3"/></w:pPr><w:r><w:t>{esc(value)}</w:t></w:r></w:p>'


def definition(term, value):
    return ('<w:p><w:pPr><w:keepLines/><w:ind w:firstLine="0"/><w:jc w:val="left"/></w:pPr>'
            f'<w:r><w:rPr><w:b/><w:bCs/><w:iCs/></w:rPr><w:t>{esc(term)}:</w:t></w:r>'
            f'<w:r><w:t xml:space="preserve"> {esc(value)}</w:t></w:r></w:p>')


def reference(value):
    return ('<w:p><w:pPr><w:pStyle w:val="References"/><w:keepLines/><w:spacing w:after="80"/>'
            f'<w:ind w:left="360" w:hanging="360"/><w:jc w:val="left"/></w:pPr><w:r><w:t>{esc(value)}</w:t></w:r></w:p>')


def table_caption(value):
    return ('<w:p><w:pPr><w:keepNext/><w:ind w:firstLine="0"/><w:rPr><w:i/><w:iCs/></w:rPr></w:pPr>'
            f"<w:r><w:t>{esc(value)}</w:t></w:r></w:p>")


def figure_caption(value):
    return ('<w:p><w:pPr><w:keepLines/><w:ind w:firstLine="0"/><w:jc w:val="center"/><w:rPr><w:lang w:val="en-PH"/></w:rPr></w:pPr>'
            f"<w:r><w:t>{esc(value)}</w:t></w:r></w:p>")


def empty_paragraph():
    return '<w:p><w:pPr><w:ind w:firstLine="0"/></w:pPr></w:p>'


def picture(relationship, width_px, height_px, name, number, width_emu=TEXT_WIDTH_EMU):
    cx = int(width_emu)
    cy = int(round(width_emu * height_px / width_px))
    return ('<w:p><w:pPr><w:keepNext/><w:keepLines/><w:spacing w:before="120" w:after="60"/><w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr>'
            '<w:r><w:rPr><w:noProof/></w:rPr><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            '<wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="{number}" name="Picture {number}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            '<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="0" name="{esc(name)}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{relationship}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            '</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>')


CELL_MARGINS = ('<w:tcMar><w:top w:w="70" w:type="dxa"/><w:left w:w="70" w:type="dxa"/>'
                '<w:bottom w:w="70" w:type="dxa"/><w:right w:w="70" w:type="dxa"/></w:tcMar>')


def table(header, rows, widths):
    """A table in the format of the paper's Table 1: 8,712 twips wide, 10.5 pt, single lines, header row repeated."""
    borders = "".join(f'<w:{side} w:val="single" w:sz="8" w:space="0" w:color="000000"/>'
                      for side in ("top", "left", "bottom", "right", "insideH", "insideV"))
    out = ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/>'
           f'<w:tblW w:w="{sum(widths)}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{borders}</w:tblBorders>'
           '<w:tblLayout w:type="fixed"/><w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
           "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{width}"/>' for width in widths) + "</w:tblGrid>")

    def cell(value, width, head):
        align = "center" if head else "left"
        bold = "<w:b/>" if head else ""
        return (f'<w:tc><w:tcPr><w:tcW w:w="{width}" w:type="dxa"/><w:shd w:val="clear" w:color="auto" w:fill="FFFFFF"/>'
                f'{CELL_MARGINS}<w:vAlign w:val="center"/></w:tcPr>'
                f'<w:p><w:pPr><w:spacing w:line="240" w:lineRule="auto"/><w:ind w:firstLine="0"/><w:jc w:val="{align}"/></w:pPr>'
                f'<w:r><w:rPr>{bold}<w:color w:val="000000"/><w:sz w:val="21"/></w:rPr><w:t xml:space="preserve">{esc(value)}</w:t></w:r></w:p></w:tc>')

    out += ('<w:tr><w:trPr><w:cantSplit/><w:tblHeader/><w:jc w:val="center"/></w:trPr>'
            + "".join(cell(value, width, True) for value, width in zip(header, widths)) + "</w:tr>")
    for row in rows:
        out += ('<w:tr><w:trPr><w:cantSplit/><w:jc w:val="center"/></w:trPr>'
                + "".join(cell(value, width, False) for value, width in zip(row, widths)) + "</w:tr>")
    return out + "</w:tbl>"


def equation(content, number):
    """A numbered equation in the paper's own form: a two-column table without lines."""
    none = "".join(f'<w:{side} w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
                   for side in ("top", "left", "bottom", "right", "insideH", "insideV"))
    return ('<w:tbl><w:tblPr><w:tblStyle w:val="TableGrid"/><w:tblW w:w="0" w:type="auto"/>'
            f'<w:tblBorders>{none}</w:tblBorders>'
            '<w:tblLook w:val="04A0" w:firstRow="1" w:lastRow="0" w:firstColumn="1" w:lastColumn="0" w:noHBand="0" w:noVBand="1"/></w:tblPr>'
            '<w:tblGrid><w:gridCol w:w="8005"/><w:gridCol w:w="704"/></w:tblGrid><w:tr>'
            '<w:tc><w:tcPr><w:tcW w:w="8005" w:type="dxa"/></w:tcPr>'
            '<w:p><w:pPr><w:pStyle w:val="NoSpacing"/><w:tabs><w:tab w:val="clear" w:pos="3750"/><w:tab w:val="clear" w:pos="4680"/></w:tabs>'
            '<w:ind w:left="699"/><w:jc w:val="center"/><w:rPr><w:iCs/><w:lang w:val="en-PH"/></w:rPr></w:pPr>'
            f'<m:oMathPara><m:oMath>{content}</m:oMath></m:oMathPara></w:p>'
            '<w:p><w:pPr><w:pStyle w:val="NoSpacing"/><w:tabs><w:tab w:val="clear" w:pos="3750"/><w:tab w:val="clear" w:pos="4680"/></w:tabs>'
            '<w:ind w:left="699"/><w:jc w:val="center"/><w:rPr><w:lang w:val="en-PH"/></w:rPr></w:pPr></w:p></w:tc>'
            '<w:tc><w:tcPr><w:tcW w:w="704" w:type="dxa"/></w:tcPr>'
            '<w:p><w:pPr><w:pStyle w:val="NoSpacing"/><w:ind w:right="-111"/><w:jc w:val="right"/><w:rPr><w:lang w:val="en-PH"/></w:rPr></w:pPr>'
            f'<w:r><w:rPr><w:lang w:val="en-PH"/></w:rPr><w:t>({number})</w:t></w:r></w:p></w:tc></w:tr></w:tbl>')


LIST_TABS = ('<w:tabs><w:tab w:val="center" w:pos="540"/><w:tab w:val="left" w:pos="1260"/>'
             '<w:tab w:val="center" w:leader="dot" w:pos="8460"/></w:tabs>')


def list_of_tables_entry(value, page):
    return (f'<w:p><w:pPr>{LIST_TABS}<w:spacing w:after="100" w:line="240" w:lineRule="auto"/>'
            '<w:ind w:left="1260" w:right="1519" w:hanging="1260"/></w:pPr>'
            f'<w:r><w:t>{esc(value)}</w:t></w:r><w:r><w:tab/><w:t>{page}</w:t></w:r></w:p>')


def list_of_figures_entry(value, page):
    return (f'<w:p><w:pPr><w:pStyle w:val="Figures"/></w:pPr><w:r><w:t>{esc(value)}</w:t></w:r>'
            f'<w:r><w:tab/><w:t>{page}</w:t></w:r></w:p>')


# ----------------------------------------------------------------------------- reading version 2
def paragraph_spans(xml):
    spans, stack = [], []
    for match in re.finditer(r"<w:p(?=[ />])[^>]*?(/?)>|</w:p>", xml):
        if match.group(0) == "</w:p>":
            spans.append((stack.pop(), match.end()))
        elif match.group(1) == "/":
            spans.append((match.start(), match.end()))
        else:
            stack.append(match.start())
    return sorted(spans)


def visible_text(fragment):
    fragment = re.sub(r"<w:tabs>.*?</w:tabs>", "", fragment, flags=re.DOTALL)
    out = []
    for match in re.finditer(r"<w:t(?: [^>]*)?>([^<]*)</w:t>|<w:tab/>|<m:t(?: [^>]*)?>([^<]*)</m:t>", fragment):
        token = match.group(0)
        if token.startswith("<w:tab"):
            out.append("\t")
        else:
            out.append((match.group(1) or match.group(2) or "").replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">"))
    return "".join(out)


# ----------------------------------------------------------------------------- the new text
FIGURE_FILES = [
    # relationship id, file, drawing id, width on the page in EMU
    ("rId101", "figure_3_5_two_layer_board.png", 2001, TEXT_WIDTH_EMU),
    ("rId102", "figure_3_6_enclosure.png", 2002, TEXT_WIDTH_EMU),
    ("rId103", "figure_3_7_signal_chain_simulation.png", 2003, TEXT_WIDTH_EMU),
    ("rId104", "figure_3_8_numerical_experiment.png", 2004, 4206240),       # 4.6 in
    ("rId105", "figure_3_9_system_simulator.png", 2005, TEXT_WIDTH_EMU),
    ("rId106", "figure_3_10_concept_prototype.png", 2006, TEXT_WIDTH_EMU),
    ("rId107", "figure_3_11_companion_application.png", 2007, TEXT_WIDTH_EMU),
]

FIGURE_CAPTIONS = {
    "3.5": "Two-layer board variant: PCB layout and 3D CAD view",
    "3.6": "Enclosure CAD model",
    "3.7": "Simulated signal path and calculated anti-alias protection",
    "3.8": "Numerical experiment: spectra of simulated 10-minute records",
    "3.9": "Node simulator after a simulated 10-minute session",
    "3.10": "Concept prototype with bought modules: 3D CAD view",
    "3.11": "Companion mobile application on the test phone",
}
TABLE_CAPTIONS = {
    "2": "Computer-aided design checks of the two board layouts",
    "3": "Design simulations and their results",
}

SCOPE_PARAGRAPH = (
    "Before fabrication, the design is examined by computer-aided design checks and by simulation (Sections 3.4.1 to "
    "3.4.3). These show that the drawings agree with one another and that the designed signal chain behaves as "
    "calculated. They are not measurements, and they do not replace the bench and field evaluation of the assembled "
    "board. A companion mobile application (Section 3.4.5) presents the session summaries on a phone and adds the "
    "descriptive indicators of Section 3.10.1; it takes no measurement of its own and makes no statement about "
    "structural condition."
)

DEFINITIONS = [
    ("Computer-Aided Design (CAD)",
     "The drawing of the circuit schematic, the printed circuit board, and the enclosure with design software that "
     "also checks the drawings against stated rules. In this study, a passed check means that the drawings are "
     "consistent with one another; it is not a test of hardware."),
    ("Design Simulation",
     "A calculation of how the designed circuit or processing chain would respond to a stated input, made before "
     "hardware exists. In this study, simulation results are design evidence and are reported apart from "
     "measurements."),
]

ENGINEERING_USES = [
    heading3("2.2.3 Engineering Uses of an Identified Frequency"),
    body(
        "Bridge engineers put an identified frequency to several distinct uses, and each needs different supporting "
        "information. The first is tracking: a frequency identified repeatedly at the same place and under comparable "
        "conditions forms a reference against which later values are read (Farrar & Worden, 2007; Magalhães et al., "
        "2012; Cross et al., 2013). Because temperature and traffic move bridge frequencies during normal service, "
        "the reference has to state the conditions under which it was obtained (Peeters & De Roeck, 2001; Sohn, 2007; "
        "Wang et al., 2022). The second use follows from the dependence of a modal frequency on stiffness and mass: "
        "for one mode with unchanged mass, a small relative change in frequency corresponds to about twice that "
        "relative change in the stiffness of the mode. A shift can therefore be expressed as an equivalent change in "
        "global stiffness. The expression does not locate a cause, and the reviews cited in Section 2.2.1 describe "
        "frequency as a global quantity from which a particular damage cannot be inferred by itself (Salawu, 1997; "
        "Doebling et al., 1996; Fan & Qiao, 2011)."
    ),
    body(
        "The third use is the calibration of analysis models. Frequencies measured on the structure are compared "
        "with those of a numerical model, and uncertain stiffness, mass, and support properties are adjusted until "
        "the two agree; the adjusted model then serves the assessment (Brownjohn et al., 2001; Soyoz & Feng, 2009). "
        "The fourth use concerns the dynamic effect of traffic. Bridge design codes add a dynamic allowance to the "
        "static truck load; the amplification depends on the maximum span or the natural frequency among many other "
        "parameters, and national codes do not agree on its value (Paultre et al., 1992). In standardized tests of "
        "226 highway bridges in Switzerland, a bridge showed a pronounced dynamic response to a passing truck only "
        "when its lowest natural frequency lay in the frequency region of one of the vehicle’s own modes and when "
        "speed and pavement roughness excited that motion of the vehicle (Cantieni, 1983). Where the fundamental "
        "frequency of a bridge lies is therefore part of judging how strongly heavy vehicles can excite it. The "
        "frequency observed during a passage also depends on the vehicle itself (Cantero et al., 2017, 2019; Kim et "
        "al., 2003)."
    ),
    body(
        "A fifth use is a check of plausibility. The first bending frequency of a bridge is strongly related to the "
        "length of its longest span, and empirical relations between the two have been derived from tested and "
        "analyzed bridges (Cantieni, 1983; Karimi et al., 2022). Such relations give the order of magnitude to expect "
        "and help to recognize a peak that belongs to a higher mode or to a vehicle. Other uses, among them mode "
        "shapes, damping, cable forces, and the comfort of pedestrians, require several measurement points, other "
        "test methods, or other bridge types and are outside this study. For the present study the consequence is "
        "practical: a session frequency is reported together with its conditions, its shift from the local baseline, "
        "and the equivalent stiffness change of Section 3.10.1, and none of these is treated as a diagnosis."
    ),
]

CAD_TABLE = table(
    ["Item", "Four-layer layout", "Two-layer layout"],
    [
        ["Schematic", "Revision C, 98 parts; electrical rules check: 0 errors, 0 warnings",
         "Revision D, 91 parts; electrical rules check: 0 errors, 0 warnings"],
        ["Copper layers", "Four: signals, ground plane, analog supply plane, signals",
         "Two: signals and a ground pour on each side"],
        ["Converter wiring", "One SPI bus, one clock line, and one synchronization line shared by the three converters",
         "One SPI, clock, and synchronization line for each converter, driven from one controller and one clock source"],
        ["Tracks and vias", "1,066 track segments; 239 vias with 0.3 mm holes",
         "1,037 track segments; 162 vias with 0.4 mm holes"],
        ["Narrowest track and smallest clearance", "0.20 mm and 0.16 mm",
         "0.26 mm and 0.24 mm, both beside the USB-C receptacle"],
        ["Design rules check", "0 unconnected, 0 errors, 4 silkscreen warnings",
         "0 unconnected, 0 errors, 4 silkscreen warnings"],
        ["Board compared with schematic", "0 differences", "0 differences"],
        ["Open before fabrication", "The manufacturer’s limits and layer build-up to be confirmed on its own pages",
         "Six points to be accepted by the service: pad and track dimensions at the USB-C receptacle, the 3.2 mm "
         "mounting holes, the 0.65 mm locating holes, the supply path through paste-plated vias, and two parts on the back"],
        ["State", "Manufacturing files exported; not fabricated", "Manufacturing files exported; not fabricated"],
    ],
    [2232, 3240, 3240],
)

SIMULATION_TABLE = table(
    ["Simulation", "Technique", "Result"],
    [
        ["S1. Gain and bandwidth from the sensor output to the converter input",
         "Circuit simulation with ngspice, frequency domain",
         "Gain 0.912; −3 dB at 54.5 Hz (45.7 to 66.6 Hz over component tolerance)"],
        ["S2. Supply ripple reaching a reading", "Circuit simulation, frequency domain",
         "−31 dB at 10 Hz after the reference capacitors were raised from 1 µF to 4.7 µF; −22 dB before"],
        ["S3. Filtering of each sensor’s supply at its 50 kHz internal clock", "Circuit simulation, frequency domain",
         "−31 dB after the series resistors were raised from 10 Ω to 100 Ω; −11 dB before"],
        ["S4. Release of the module’s enable input at power-up", "Circuit simulation, time domain",
         "6.1 ms after the supply, against a required minimum of 50 µs"],
        ["S5. Leakage between the axes through the shared reference", "Circuit simulation, frequency domain",
         "−57 dB, below the sensor’s own cross-axis sensitivity"],
        ["S6. Vibration above the band folding into it", "Calculation of the three filters in series",
         "At least −88 dB for anything that can fold into 0.1 to 20 Hz"],
        ["S7. Recovery of known frequencies from a noisy record",
         "Numerical experiment: ten minutes of an invented three-mode vibration with data-sheet noise",
         "2.40, 6.80, and 11.50 Hz read back as 2.42, 6.81, and 11.52 Hz; modes weaker than about 0.1 mg rms are lost"],
        ["Node simulator", "The firmware’s coefficients and rules, run in a web browser on an invented signal",
         "Session medians 11.45 to 11.46, 6.74 to 6.79, and 2.375 Hz for 11.5, 6.8, and 2.4 Hz put in; a 110 Hz tone "
         "gives a false peak at 9.83 Hz only with the firmware filter switched off"],
        ["Simulated firmware build and simulated node in the application",
         "The same signal model compiled into the firmware and carried in the application",
         "The build compiles and has not been run; the application completed a simulated session on the test phone"],
    ],
    [2700, 2500, 3512],
)


def new_methodology_sections(sizes):
    def figure(relationship_index, number):
        relationship, name, drawing_id, width = FIGURE_FILES[relationship_index]
        width_px, height_px = sizes[name]
        return [picture(relationship, width_px, height_px, name, drawing_id, width),
                figure_caption(f"Figure {number}. {FIGURE_CAPTIONS[number]}")]

    parts = []
    parts.append(heading3("3.4.1 Computer-Aided Design of the Circuit Boards"))
    parts.append(body(
        "The schematic and the board layouts were drawn in KiCad 10.0.6. The schematic is generated by a script, so "
        "that every symbol, value, and connection can be reproduced from one source file; it was checked with the "
        "electrical rules check of the software and by reading the exported netlist against the intended circuit. "
        "Two layouts were made from it, both on the same three-lobe outline of 79.5 × 50.5 mm, drawn "
        "mirror-symmetric. The four-layer layout of Figure 3.3 keeps one inner layer as an unbroken ground plane and "
        "one as the analog supply plane, and every sensor output runs to its converter on the front layer, without a "
        "via, over that ground plane. The two-layer layout of Figure 3.5 was drawn to the published limits of a local "
        "fabrication service, the Electronics Product Development Center of DOST-ASTI. Its schematic gives each "
        "converter its own SPI, clock, and synchronization lines, driven from one SPI controller and one clock source "
        "in the microcontroller, because the shared bus proved impractical to route to all three converters within "
        "those limits on two layers. Both layouts carry function labels in silkscreen at every test pad, indicator, "
        "button, and connector, the letters A, B, and C at the three accelerometers, and, on the back, the directions "
        "of each sensor’s X and Y axes."
    ))
    parts += figure(0, "3.5")
    parts.append(body(
        "Each layout was then checked with the design rules check of the software, with the manufacturer’s limits "
        "entered as rules, and compared with its schematic. Table 2 gives the results. A passed check means that the "
        "copper agrees with the schematic and keeps the stated widths and distances; it says nothing about whether "
        "the circuit works. The two-layer layout is complete in the software, but six of its features lie below or "
        "outside the printed limits of the service and must be accepted in writing before the board can be made. "
        "Until then the four-layer board is the one planned for fabrication. The manufacturing files, namely the "
        "Gerber and drill files, the parts list, and the placement file, were exported only from boards that had "
        "passed both checks."
    ))
    parts.append(table_caption(f"Table 2. {TABLE_CAPTIONS['2']}"))
    parts.append(CAD_TABLE)
    parts.append(empty_paragraph())

    parts.append(heading3("3.4.2 Enclosure Design"))
    parts.append(body(
        "The enclosure was modeled in FreeCAD 1.1.4 as two printable parts: a base in which the board rests on three "
        "bosses, and a lid. Three M3 screws pass through the lid, the mounting holes of the board, and into the "
        "bosses, so that they close the case and clamp the board (Figure 3.6). Every dimension is driven from one "
        "table of named parameters, and a change of a board dimension or a wall thickness rebuilds the model. The "
        "wall follows the board outline with a gap of 1.2 mm and a thickness of 2.4 mm; with its three fixing ears "
        "the case measures 112.6 × 78.2 × 16.1 mm. The lid has pin holes over the two buttons, light holes over the "
        "three indicators, and sunk marks that give the letters of the three accelerometers and the directions of the "
        "node’s X and Y axes, so that the mounted orientation can be read and recorded on site. One base serves both "
        "board variants; the lid exists in two versions because a button and two indicators sit elsewhere on the "
        "two-layer board."
    ))
    parts.append(body(
        "The model was checked against the three-dimensional models of both boards exported from the layout "
        "software. The solids do not intersect, and the largest USB-C plug body clears the lid, the base, and the "
        "board by 0.55 to 0.65 mm. That clearance is too small for a printed wall, so the case is left open at the "
        "cable under one wing of the board and is therefore not sealed against rain. The parts have been neither "
        "sliced nor printed. For measurement the case must sit rigidly on the structure, because a case that can rock "
        "adds a resonance of its own to every record; the first resonance of the board in its case has been neither "
        "calculated nor measured."
    ))
    parts += figure(1, "3.6")

    parts.append(heading3("3.4.3 Design Simulation"))
    parts.append(body(
        "Because no board existed when the design was fixed, three kinds of simulation were used to examine it, each "
        "for a different question. Table 3 summarizes them. None of them is a measurement, and a value that came "
        "neither from a data sheet nor from the schematic is an assumption and is stated as one."
    ))
    parts.append(table_caption(f"Table 3. {TABLE_CAPTIONS['3']}"))
    parts.append(SIMULATION_TABLE)
    parts.append(empty_paragraph())
    parts.append(body(
        "Circuit simulation. Five small circuits taken from the schematic were analyzed with ngspice, the SPICE "
        "simulator supplied with KiCad, in the frequency domain or in the time domain. The simulated path from the "
        "sensor output to the converter input has a gain of 0.912 and its −3 dB point at 54.5 Hz, between 45.7 and "
        "66.6 Hz over the tolerances of the sensor’s output resistance and the capacitor; the gain is a fixed scale "
        "factor that the +1 g and −1 g calibration removes (Figure 3.7a). Two of the simulations changed the design "
        "before layout. The capacitor on each mid-supply reference was raised from 1 µF to 4.7 µF, which lowered the "
        "simulated leakage of supply ripple into a reading at 10 Hz from −22 dB to −31 dB, and the series resistor of "
        "each sensor’s supply filter was raised from 10 Ω to 100 Ω, which raised the simulated attenuation at the "
        "sensor’s 50 kHz internal clock from 11 dB to 31 dB."
    ))
    parts += figure(2, "3.7")
    parts.append(body(
        "Numerical simulation of the signal chain. The protection against aliasing was calculated from the three "
        "filters in series: the analog filter, the converter’s own digital filter, and the 352-coefficient filter of "
        "the firmware. Anything that can fold into the band from 0.1 to 20 Hz when the data are reduced to 100.16 "
        "samples per second is attenuated by at least 88 dB (Figure 3.7b). This calculation fixed the sampling plan "
        "of Section 3.4, which converts at 3,906.25 samples per second and reduces the rate in firmware instead of "
        "setting the converter to its slowest rate. A numerical experiment then passed an invented vibration of three "
        "modes at 2.40, 6.80, and 11.50 Hz, with the noise density of the sensor’s data sheet, through a model of the "
        "chain and analyzed ten minutes of the result. With mode amplitudes of 2.0, 1.0, and 0.5 mg rms the three "
        "frequencies were read back within 0.02 Hz on an X or Y axis; with amplitudes ten times smaller the third "
        "mode was lost in the noise (Figure 3.8). The experiment indicates the smallest vibration the design can be "
        "expected to resolve, about 0.1 mg rms for a mode in ten minutes. It does not show that the board works."
    ))
    parts += figure(3, "3.8")
    parts.append(body(
        "Simulation of the whole node. A simulator program runs in a web browser on a personal computer. It "
        "generates the invented vibration at the converters’ rate and passes it through the firmware’s own filter "
        "coefficients, sampling rates, window, peak-selection rule, and session logic, which a script reads from the "
        "firmware source. It serves the result through the same web routes as the node, so that the node’s dashboard "
        "and the mobile application run on it unchanged (Figure 3.9). In a simulated 600-second session the medians "
        "were 11.45 to 11.46 Hz, 6.74 to 6.79 Hz, and 2.375 Hz for 11.5, 6.8, and 2.4 Hz put in. A test tone of 110 "
        "Hz appeared as a false peak at 9.83 Hz when the firmware filter was switched off and did not appear when it "
        "was on. The same signal model is compiled into a simulated build of the firmware, in which it takes the "
        "place of the converter driver so that the rest of the firmware can be exercised on a bare ESP32-S3 module, "
        "and it is carried in the mobile application, which uses it when no node answers. The simulated build "
        "compiles and has not yet been run. The simulator computes in JavaScript with double precision and the "
        "firmware in C++ with single precision, so agreement between them does not test the compiled firmware. "
        "Records made by any of the three are labeled as simulated and are kept apart from measured records."
    ))
    parts += figure(4, "3.9")

    parts.append(heading3("3.4.4 Concept Prototype with Bought Modules"))
    parts.append(body(
        "To try the method before the fabricated board is available, a second and simpler board was prepared for "
        "etching by hand on one copper layer. It carries an ESP32-S3 SuperMini module and three GY-61 modules, each "
        "of which holds one ADXL335 with its filter capacitors, and it reads the nine axis outputs with the "
        "microcontroller’s own 12-bit converter. Its pads measure 2.4 × 1.8 mm and its design rules ask for tracks of "
        "1.0 mm or wider, the narrowest the researcher reports having etched. The schematic passed the electrical "
        "rules check, and the parts were placed with their three-dimensional models (Figure 3.10); the outline and "
        "the routing are left to hand layout. The model of the microcontroller module in Figure 3.10 is a file shared "
        "in the public library of EasyEDA by the user shadowtechdefender."
    ))
    parts += figure(5, "3.10")
    parts.append(body(
        "The prototype differs from the instrument in ways that matter. Its converter resolves about 2.3 mg per step, "
        "against about 0.5 µg for the 24-bit converters; its nine channels are converted one after another and not at "
        "the same instants; and its module has 2 MB of working memory against 8 MB, so that it analyzes one 60-second "
        "window at a time and does not keep the raw record of a session. It is therefore a test of the concept, of "
        "the firmware logic, and of the handling of the modules, and no result from it enters the data of this "
        "study. The prototype has not been etched, and its firmware build has not been written."
    ))

    parts.append(heading3("3.4.5 Companion Mobile Application"))
    parts.append(body(
        "A companion application for Android phones, named SPAN, presents the node’s data in the field. Its pages "
        "are stored inside the application. It uses the internet only to obtain the map of a bridge once; after that "
        "the bridge and its surroundings are drawn on the phone from OpenStreetMap data, and the session functions "
        "work offline. The application shows the pinned bridge as a three-dimensional model on its mapped centre "
        "line, on which the operator marks the station of the device. It starts, follows, and saves a session "
        "through the node’s own web routes, and it keeps every finished session by bridge and station together with "
        "the descriptive indicators of Section 3.10.1 (Figure 3.11). An assistant inside the application, called "
        "VIBE, accepts typed or spoken requests to open a screen, start a session, count vehicles, or explain a "
        "displayed number. It works from fixed rules and from notes written from the project’s documents; it is not "
        "a trained language model, and it does not judge the condition of the bridge."
    ))
    parts += figure(6, "3.11")
    parts.append(body(
        "When no node answers, the application runs the simulated node of Section 3.4.3 and labels every resulting "
        "record as simulated. Version 0.2.0 was installed on one Android 14 phone, on which the bridge model, a "
        "simulated session, and the saving and display of records were exercised. It has not yet been used with a "
        "real node. The application adds no measurement: every number it shows is either received from the node or "
        "computed from the node’s session summary."
    ))
    return parts


def indicator_section():
    f_i = math(m_sub(m_r("f"), m_r("i")))
    x_bar = math(m_bar(m_r("x")))
    s = math(m_r("s"))
    d_i = math(m_sub(m_r("d"), m_r("i")))
    z_i = math(m_sub(m_r("z"), m_r("i")))
    big_k = math(m_r("K"))
    big_m = math(m_r("M"))
    equation_5 = (m_sub(m_r("d"), m_r("i")) + m_r("=") + m_sub(m_r("f"), m_r("i")) + m_r("−") + m_bar(m_r("x"))
                  + m_r(" ,     ") + m_sub(m_r("z"), m_r("i")) + m_r("=") + m_frac(m_sub(m_r("d"), m_r("i")), m_r("s")))
    equation_6 = m_r("f=") + m_frac(m_r("1"), m_r("2π")) + m_sqrt(m_frac(m_r("K"), m_r("M")))
    equation_7 = m_frac(m_r("∆K"), m_r("K")) + m_r("≈2 ") + m_frac(m_sub(m_r("d"), m_r("i")), m_bar(m_r("x")))
    return [
        heading3("3.10.1 Descriptive Engineering Indicators"),
        body(
            "For the engineer who reads a record, the companion application restates a valid session frequency in "
            "three further ways. They are restatements of the frequency and of its local baseline. They are not "
            "additional measurements, and they carry no threshold. The first is the period of vibration, the "
            "reciprocal of the frequency. The second is the shift of the session estimate ", ("xml", f_i),
            " from the mean ", ("xml", x_bar), " of the earlier valid sessions at the same station, given in hertz, "
            "as a percentage of that mean, and in multiples of their standard deviation ", ("xml", s), ":"
        ),
        equation(equation_5, 5),
        body(
            "The third is the change in stiffness to which the shift would correspond if it had no other cause. For "
            "one mode idealized as a mass ", ("xml", big_m), " on a stiffness ", ("xml", big_k),
            ", the natural frequency is given by Equation (6), and a small change at constant mass gives Equation (7):"
        ),
        equation(equation_6, 6),
        equation(equation_7, 7),
        body(
            "Equation (7) holds only if the peak belongs to the same mode in both records and if mass, temperature, "
            "and traffic are comparable. A passing or parked vehicle changes the mass, and temperature changes the "
            "stiffness without any damage (Section 2.3.1). The value is therefore labeled an equivalent stiffness "
            "change and is reported with the traffic group and the conditions of the session. The application also "
            "notes whether the session frequency is of the size to be expected for the span on which the node sits "
            "and whether it lies in the frequency region of heavy vehicles’ own vibration (Section 2.2.3); both are "
            "notes on plausibility. A shift is shown only when at least three earlier valid sessions of the same "
            "station exist. None of these indicators is a load rating, a condition rating, or a statement that the "
            "bridge is safe or damaged; such judgments belong to the inspection system of the bridge owner."
        ),
    ]


NEW_REFERENCES = {
    "Brownjohn, J. M. W. (2007).":
        "Brownjohn, J. M. W., Xia, P.-Q., Hao, H., & Xia, Y. (2001). Civil structure condition assessment by FE model "
        "updating: Methodology and case studies. Finite Elements in Analysis and Design, 37(10), 761–775. "
        "https://doi.org/10.1016/S0168-874X(00)00071-8",
    "Cantero, D., McGetrick, P.":
        "Cantieni, R. (1983). Dynamic load tests on highway bridges in Switzerland: 60 years experience of EMPA "
        "(EMPA Report No. 211). Swiss Federal Laboratories for Materials Testing and Research. "
        "https://www.dora.lib4ri.ch/empa/item/empa:16409",
    "International Organization for Standardization. (2021).":
        "Karimi, F., Akbari, R., & Maalek, S. (2022). A simple conceptual model for estimating the first bending "
        "natural frequency of bridge superstructures. Shock and Vibration, 2022, Article 1202384. "
        "https://doi.org/10.1155/2022/1202384",
    "Patinio, F. (2025":
        "Paultre, P., Chaallal, O., & Proulx, J. (1992). Bridge dynamics and dynamic amplification factors—A review "
        "of analytical and experimental findings. Canadian Journal of Civil Engineering, 19(2), 260–278. "
        "https://doi.org/10.1139/l92-032",
}


# ----------------------------------------------------------------------------- the build
def png_size(path):
    data = Path(path).read_bytes()[:32]
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


def build():
    pages = json.loads(PAGES_FILE.read_text(encoding="utf-8")) if PAGES_FILE.exists() else {}

    def page(key):
        return pages.get(key, "00")

    with zipfile.ZipFile(SOURCE) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
        order = archive.namelist()
    xml = parts["word/document.xml"].decode("utf-8")
    spans = paragraph_spans(xml)
    texts = [visible_text(xml[start:end]) for start, end in spans]

    def find(prefix, style=None, first=0):
        for index in range(first, len(spans)):
            if texts[index].strip().startswith(prefix):
                if style is None or f'<w:pStyle w:val="{style}"/>' in xml[spans[index][0]:spans[index][1]]:
                    return index
        raise LookupError(prefix)

    edits = []          # (start, end, replacement) on the original string; applied from the end backwards

    def insert_after(index, fragments):
        edits.append((spans[index][1], spans[index][1], "".join(fragments)))

    def replace_in(index, old, new):
        start, end = spans[index]
        fragment = xml[start:end]
        if fragment.count(old) != 1:
            raise ValueError(f"paragraph {index}: {old!r} found {fragment.count(old)} times")
        edits.append((start, end, fragment.replace(old, new)))

    def delete(index):
        edits.append((spans[index][0], spans[index][1], ""))

    sizes = {name: png_size(FIGURES / name) for _, name, _, _ in FIGURE_FILES}

    # Chapter I: scope and two definitions
    scope_last = find("The system is further limited by hardware constraints")
    insert_after(scope_last, [body(SCOPE_PARAGRAPH)])
    baseline_definition = find("Baseline Frequency Range:")
    insert_after(baseline_definition, [definition(term, value) for term, value in DEFINITIONS])

    # Chapter II: 2.2.3
    peak_paragraph = find("A prominent peak in an operational spectrum is not automatically")
    insert_after(peak_paragraph, ENGINEERING_USES)

    # Chapter III: the paragraph on Figure 3.4 was centred since the defended draft
    flow_paragraph = find("Figure 3.4 shows the firmware")
    replace_in(flow_paragraph, '<w:pPr><w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr>', "")

    flow_caption = find("Figure 3.4. Current firmware session-control")
    insert_after(flow_caption, new_methodology_sections(sizes))

    review_band = find("The interval in Equation (3) describes")
    insert_after(review_band, indicator_section())

    # renumbering: one figure, three tables
    framework = find("The conceptual framework of the developed system follows")
    replace_in(framework, "summarized in Figure 3.5.", "summarized in Figure 3.12.")
    replace_in(find("Figure 3.5. Field Data Collection"), "Figure 3.5. Field", "Figure 3.12. Field")
    replace_in(find("Table 2. Minimum field information"), "Table 2. Minimum", "Table 4. Minimum")
    replace_in(find("Table 3. Vibration-acquisition protocol"), "Table 3. Vibration", "Table 5. Vibration")
    replace_in(find("Table 4. Pilot-derived traffic-group"), "Table 4. Pilot", "Table 6. Pilot")

    # List of Tables: entries 2 to 4 become 4 to 6, two new entries, two of the four spare lines go
    list_of_tables = find("LIST OF TABLES", "Heading1")
    entry_1 = find("1. Required documentation", first=list_of_tables)
    entry_2 = find("2. Minimum field information", first=list_of_tables)
    entry_3 = find("3. Vibration-acquisition", first=list_of_tables)
    entry_4 = find("4. Pilot-derived", first=list_of_tables)
    for index, old_number, new_number, key in ((entry_1, None, None, "T1"), (entry_2, "2", "4", "T4"), (entry_3, "3", "5", "T5"), (entry_4, "4", "6", "T6")):
        start, end = spans[index]
        fragment = xml[start:end]
        if old_number:
            fragment = fragment.replace(f"<w:t>{old_number}. ", f"<w:t>{new_number}. ", 1)
        fragment, count = re.subn(r"(<w:tab/><w:t>)\d+(</w:t></w:r></w:p>)$", lambda found: found.group(1) + str(page(key)) + found.group(2), fragment)
        if count != 1:
            raise ValueError(f"list of tables entry {index}: page number not found")
        edits.append((start, end, fragment))
    edits.append((spans[entry_1][1], spans[entry_1][1], "".join(
        list_of_tables_entry(f"{number}. {TABLE_CAPTIONS[number]}", page(f"T{number}")) for number in ("2", "3"))))
    delete(entry_4 + 1)
    delete(entry_4 + 2)

    # List of Figures: 3.5 becomes 3.12, seven new entries, the seven spare lines go
    list_of_figures = find("LIST OF FIGURES", "Heading1")
    figure_entries = {}
    for number in ("1.1", "1.2", "3.1", "3.2", "3.3", "3.4", "3.5"):
        figure_entries[number] = find(f"{number}. ", "Figures", first=list_of_figures)
    for number, index in figure_entries.items():
        start, end = spans[index]
        fragment = xml[start:end]
        key = "F3.12" if number == "3.5" else f"F{number}"
        if number == "3.5":
            fragment = fragment.replace("<w:t>3.5. ", "<w:t>3.12. ", 1)
        fragment, count = re.subn(r"(<w:tab/><w:t>)\d+(</w:t></w:r></w:p>)$", lambda found: found.group(1) + str(page(key)) + found.group(2), fragment)
        if count != 1:
            raise ValueError(f"list of figures entry {number}: page number not found")
        edits.append((start, end, fragment))
    edits.append((spans[figure_entries["3.4"]][1], spans[figure_entries["3.4"]][1], "".join(
        list_of_figures_entry(f"{number}. {caption}", page(f"F{number}")) for number, caption in FIGURE_CAPTIONS.items())))
    for offset in range(1, 8):
        spare = figure_entries["3.5"] + offset
        if texts[spare].strip():
            raise ValueError(f"paragraph {spare} is not a spare line: {texts[spare]!r}")
        delete(spare)

    # References: four entries, each after the entry that precedes it in the alphabet
    references_heading = find("REFERENCES", "Heading1")
    for prefix, entry in NEW_REFERENCES.items():
        insert_after(find(prefix, "References", first=references_heading), [reference(entry)])

    # apply, last first
    edits.sort(key=lambda edit: (edit[0], edit[1]))
    for (start_a, end_a, _), (start_b, _, _) in zip(edits, edits[1:]):
        if start_b < end_a:
            raise ValueError(f"overlapping edits at {start_a} and {start_b}")
    for start, end, replacement in reversed(edits):
        xml = xml[:start] + replacement + xml[end:]
    parts["word/document.xml"] = xml.encode("utf-8")

    # pictures and their relationships
    relationships = parts["word/_rels/document.xml.rels"].decode("utf-8")
    added = ""
    for number, (relationship, name, _, _) in enumerate(FIGURE_FILES, start=9):
        media_name = f"media/image{number}.png"
        parts[f"word/{media_name}"] = (FIGURES / name).read_bytes()
        order.append(f"word/{media_name}")
        added += (f'<Relationship Id="{relationship}" '
                  'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" '
                  f'Target="{media_name}"/>')
    parts["word/_rels/document.xml.rels"] = relationships.replace("</Relationships>", added + "</Relationships>").encode("utf-8")

    with zipfile.ZipFile(TARGET, "w", zipfile.ZIP_DEFLATED) as archive:
        for name in order:
            archive.writestr(name, parts[name])
    return {"edits": len(edits), "paragraphsBefore": len(spans), "paragraphsAfter": len(paragraph_spans(xml)), "target": str(TARGET)}


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
