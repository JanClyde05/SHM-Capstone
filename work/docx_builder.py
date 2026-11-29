import zipfile
from pathlib import Path
from xml.sax.saxutils import escape as xml_escape

W_NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'


def run_xml(text_value, bold=False, italic=False, underline=False, size=None, caps=False):
    properties = ""
    if bold:
        properties += "<w:b/>"
    if italic:
        properties += "<w:i/>"
    if underline:
        properties += '<w:u w:val="single"/>'
    if caps:
        properties += "<w:caps/>"
    if size:
        properties += f'<w:sz w:val="{int(size * 2)}"/><w:szCs w:val="{int(size * 2)}"/>'
    parts = []
    for number, piece in enumerate(text_value.split("\t")):
        if number:
            parts.append("<w:tab/>")
        if piece:
            parts.append(f'<w:t xml:space="preserve">{xml_escape(piece)}</w:t>')
    return f"<w:r>{'<w:rPr>' + properties + '</w:rPr>' if properties else ''}{''.join(parts)}</w:r>"


def para(content="", align="left", before=0, after=6, left=0, hanging=0, first=0, tabs=(), keep=False, size=None, bold=False, italic=False, line=None):
    """content: a string, or a list of (text, {run options})."""
    runs = content if isinstance(content, list) else [(content, {})]
    properties = f'<w:jc w:val="{align}"/>'
    spacing = f'<w:spacing w:before="{int(before * 20)}" w:after="{int(after * 20)}"' + (f' w:line="{int(line * 240)}" w:lineRule="auto"' if line else "") + "/>"
    indent = ""
    if left or hanging or first:
        indent = f'<w:ind w:left="{int(left * 567)}"' + (f' w:hanging="{int(hanging * 567)}"' if hanging else "") + (f' w:firstLine="{int(first * 567)}"' if first else "") + "/>"
    tab_xml = "".join(f'<w:tab w:val="{kind}" w:pos="{int(position * 567)}"/>' for position, kind in tabs)
    keep_xml = "<w:keepNext/>" if keep else ""
    body = "".join(run_xml(text_value, **{"size": size, "bold": bold, "italic": italic, **options}) for text_value, options in runs)
    return f"<w:p><w:pPr>{keep_xml}{'<w:tabs>' + tab_xml + '</w:tabs>' if tab_xml else ''}{spacing}{indent}{properties}</w:pPr>{body}</w:p>"


def table(rows, widths_cm, borders=False):
    grid = "".join(f'<w:gridCol w:w="{int(width * 567)}"/>' for width in widths_cm)
    border_xml = ""
    if borders:
        border_xml = "<w:tblBorders>" + "".join(f'<w:{side} w:val="single" w:sz="4" w:space="0" w:color="000000"/>' for side in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"
    out = f'<w:tbl><w:tblPr><w:tblW w:w="{int(sum(widths_cm) * 567)}" w:type="dxa"/>{border_xml}<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr><w:tblGrid>{grid}</w:tblGrid>'
    for row in rows:
        out += "<w:tr>"
        for cell, width in zip(row, widths_cm):
            paragraphs = cell if isinstance(cell, list) else [cell]
            out += f'<w:tc><w:tcPr><w:tcW w:w="{int(width * 567)}" w:type="dxa"/></w:tcPr>{"".join(paragraphs)}</w:tc>'
        out += "</w:tr>"
    return out + "</w:tbl>"


def build_docx(path, body_parts, font="Times New Roman", size=12, margins_cm=(2.54, 2.54, 2.54, 2.54)):
    top, right, bottom, left = [int(value * 567) for value in margins_cm]
    document = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {W_NS}><w:body>' + "".join(body_parts) +
        f'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="{top}" w:right="{right}" w:bottom="{bottom}" w:left="{left}" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>'
        "</w:body></w:document>"
    )
    styles = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles {W_NS}><w:docDefaults><w:rPrDefault><w:rPr>'
        f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}" w:eastAsia="{font}"/><w:sz w:val="{size * 2}"/><w:szCs w:val="{size * 2}"/><w:lang w:val="en-PH"/>'
        '</w:rPr></w:rPrDefault><w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>'
        '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style></w:styles>'
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
        '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>'
    )
    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>')
    document_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                     '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", content_types)
        archive.writestr("_rels/.rels", root_rels)
        archive.writestr("word/document.xml", document)
        archive.writestr("word/styles.xml", styles)
        archive.writestr("word/_rels/document.xml.rels", document_rels)
    return path
