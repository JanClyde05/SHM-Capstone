"""Apply the approved, hash-pinned spacing adjustment to V9's glossary heading."""
from __future__ import annotations

from hashlib import sha256
import os
from pathlib import Path
from shutil import copy2
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "Documents/The Real Research Paper/GPT Paper/SHM_Research_Aligned_Revision_Draft_v9.docx"
SNAPSHOT = ROOT / "MD Files/verification/v9_glossary_heading/SHM_Research_Aligned_Revision_Draft_v9_pre_spacing.docx"
EXPECTED_SOURCE_SHA256 = "BCD8B916EE54AAA4414DC7A3D4AAC5FD7B79A193110E2ADE21625A17A6CD1B80"
EXPECTED_EDITED_SHA256 = "0628038E09AD0D814B7933616EB2153DD5389316FCAE01325CEEB7681CA47ECF"
TARGET_TEXT = "1.7 Definition of Terms"
W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
NS = {"w": W}
ET_W = f"{{{W}}}"


def digest(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest().upper()


def main() -> None:
    source_hash = digest(SOURCE)
    apply_edit = source_hash == EXPECTED_SOURCE_SHA256
    if source_hash not in (EXPECTED_SOURCE_SHA256, EXPECTED_EDITED_SHA256):
        raise RuntimeError("V9 source hash matches neither the recorded pre-edit nor edited artifact.")
    if apply_edit and SNAPSHOT.exists():
        raise FileExistsError(f"Refusing to overwrite preserved snapshot: {SNAPSHOT}")
    if not apply_edit and (not SNAPSHOT.exists() or digest(SNAPSHOT) != EXPECTED_SOURCE_SHA256):
        raise RuntimeError("Edited candidate is present, but the hash-matched pre-edit snapshot is missing.")

    with ZipFile(SOURCE, "r") as zin:
        bad = zin.testzip()
        if bad is not None:
            raise RuntimeError(f"Source DOCX CRC failure at {bad}")
        entries = [(item, zin.read(item.filename)) for item in zin.infolist()]
    parts = {item.filename: data for item, data in entries}
    original_xml = parts["word/document.xml"]
    root = etree.fromstring(original_xml)
    paragraphs = root.xpath("//w:body/w:p", namespaces=NS)
    matches = [
        p for p in paragraphs
        if "".join(p.xpath(".//w:t/text()", namespaces=NS)) == TARGET_TEXT
    ]
    if len(matches) != 1:
        raise RuntimeError(f"Expected one glossary heading; found {len(matches)}")
    para = matches[0]
    ppr = para.find(f"{ET_W}pPr")
    if ppr is None:
        raise RuntimeError("Glossary heading has no paragraph properties; refusing structural rewrite.")
    style = ppr.find(f"{ET_W}pStyle")
    if style is None or style.get(f"{ET_W}val") != "Heading2":
        raise RuntimeError("Unexpected glossary heading paragraph style.")

    spacing = ppr.find(f"{ET_W}spacing")
    if spacing is None:
        raise RuntimeError("Heading paragraph has no explicit spacing element.")
    if spacing.get(f"{ET_W}line") != "240":
        raise RuntimeError("Unexpected heading line spacing; preserving the current 2.0 setting is required.")
    if apply_edit:
        if spacing.get(f"{ET_W}before") not in (None, "0") or spacing.get(f"{ET_W}after") not in (None, "0"):
            raise RuntimeError("The heading spacing no longer matches the logged pre-edit state.")
        spacing.set(f"{ET_W}before", "240")
        spacing.set(f"{ET_W}after", "240")
        if ppr.find(f"{ET_W}keepNext") is None:
            ppr.insert(ppr.index(style) + 1, etree.Element(f"{ET_W}keepNext"))
        updated_xml = etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone="yes")
        parts["word/document.xml"] = updated_xml
        pre_root = etree.fromstring(original_xml)
        pre_text = ["".join(p.xpath(".//w:t/text()", namespaces=NS)) for p in pre_root.xpath("//w:body/w:p", namespaces=NS)]
        post_text = ["".join(p.xpath(".//w:t/text()", namespaces=NS)) for p in root.xpath("//w:body/w:p", namespaces=NS)]
        if pre_text != post_text:
            raise RuntimeError("Text changed during a formatting-only operation.")

        SNAPSHOT.parent.mkdir(parents=True, exist_ok=True)
        copy2(SOURCE, SNAPSHOT)
        with NamedTemporaryFile(prefix="v9_glossary_", suffix=".tmp.docx", dir=SNAPSHOT.parent, delete=False) as tmp:
            temp_path = Path(tmp.name)
        try:
            with ZipFile(temp_path, "w", compression=ZIP_DEFLATED) as zout:
                for item, _ in entries:
                    zout.writestr(item, parts[item.filename])
            with ZipFile(temp_path, "r") as check:
                bad = check.testzip()
            if bad is not None:
                raise RuntimeError(f"Temporary DOCX CRC failure at {bad}")
            os.replace(temp_path, SOURCE)
        finally:
            if temp_path.exists():
                temp_path.unlink()

    final_parts = None
    with ZipFile(SOURCE, "r") as final_zip:
        bad = final_zip.testzip()
        if bad is not None:
            raise RuntimeError(f"Written DOCX CRC failure at {bad}")
        final_parts = {name: final_zip.read(name) for name in ("word/document.xml",)}
    final_root = etree.fromstring(final_parts["word/document.xml"])
    final_paragraphs = final_root.xpath("//w:body/w:p", namespaces=NS)
    final_matches = [p for p in final_paragraphs if "".join(p.xpath(".//w:t/text()", namespaces=NS)) == TARGET_TEXT]
    if len(final_matches) != 1:
        raise RuntimeError(f"Post-write heading text lookup returned {len(final_matches)} matches.")
    ppr_after = final_matches[0].find(f"{ET_W}pPr")
    if ppr_after is None:
        raise RuntimeError("Post-write heading paragraph has no properties.")
    spacing_after = ppr_after.find(f"{ET_W}spacing")
    if (spacing_after.get(f"{ET_W}before"), spacing_after.get(f"{ET_W}after"), spacing_after.get(f"{ET_W}line")) != ("240", "240", "240"):
        raise RuntimeError("Post-write spacing assertion failed.")
    if ppr_after.find(f"{ET_W}keepNext") is None:
        raise RuntimeError("Post-write keep-with-next assertion failed.")

    print(f"snapshot_sha256={digest(SNAPSHOT)}")
    print(f"candidate_sha256={digest(SOURCE)}")
    print(f"snapshot_bytes={SNAPSHOT.stat().st_size}")
    print(f"candidate_bytes={SOURCE.stat().st_size}")
    print("paragraph_text_changes=0")
    print("heading_spacing_before_after_twips=240,240")
    print("heading_keep_next=true")


if __name__ == "__main__":
    main()
