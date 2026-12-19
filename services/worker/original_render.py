"""Generate Word first, then use a private LibreOffice profile for an identical PDF."""

import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from unicodedata import category

from documents import Blocks, check
from docx import Document
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from original import safe_link
from visual_check import office


def source_render(blocks: Blocks, links: dict[str, list[str]]) -> dict[str, bytes]:
    doc = Document()
    page = doc.sections[0]
    page.page_width = Pt(612)
    page.page_height = Pt(792)
    page.top_margin = Pt(40)
    page.bottom_margin = Pt(36)
    page.left_margin = page.right_margin = Pt(49)
    for kind, text in blocks:
        if any(category(c).startswith("C") for c in text):
            raise ValueError("Hidden characters")
        p = doc.add_paragraph()
        fmt = p.paragraph_format
        size, lead, before, after = {
            "name": (21, 26, 0, 1),
            "headline": (10.5, 13, 0, 1),
            "contact": (8.5, 11, 0, 1),
            "section": (11, 14, 5, 4),
            "entry": (10, 12, 3, 2),
            "links": (8.5, 11, 0, 2),
        }.get(kind, (9.5, 11.5, 0, 2))
        fmt.line_spacing = Pt(lead)
        fmt.space_before = Pt(before)
        fmt.space_after = Pt(after)
        fmt.keep_with_next = kind in {"section", "entry", "links"}
        fmt.keep_together = True
        if kind in {"name", "headline", "contact"}:
            fmt.alignment = 1
        if kind == "bullet":
            fmt.left_indent = Pt(11)
            fmt.first_line_indent = Pt(-11)
        if kind == "section":
            fmt.page_break_before = text.upper() == "SELECTED TECHNICAL PROJECTS"
            border = OxmlElement("w:pBdr")
            line = OxmlElement("w:bottom")
            for key, val in {
                "val": "single",
                "sz": "5",
                "space": "1",
                "color": "AAB7C4",
            }.items():
                line.set(qn("w:" + key), val)
            border.append(line)
            p._p.get_or_add_pPr().insert_element_before(border, "w:spacing")
        parts: list[tuple[str, str]] = []
        if kind == "contact" and text in links:
            for i, item in enumerate(text.split("|")):
                label, sep, value = item.partition(": ")
                if i:
                    parts.append(("|", ""))
                parts.extend([(label + sep, ""), (value, links[text][i])])
        else:
            for piece in re.split(r"(https://[^\s|]+)", text):
                parts.append(
                    (
                        piece,
                        piece
                        if piece.startswith("https://") and safe_link(piece)
                        else "",
                    )
                )
        for piece, url in parts:
            if not piece:
                continue
            run = p.add_run(piece)
            run.font.name = "Calibri"
            run.font.size = Pt(size)
            run.bold = kind in {"name", "headline", "section", "entry"}
            run.font.color.rgb = RGBColor.from_string(
                "0563C1" if url else "1F374E" if kind == "section" else "000000"
            )
            if url:
                if not safe_link(url):
                    raise ValueError("Unsafe link")
                run.underline = True
                link = OxmlElement("w:hyperlink")
                link.set(
                    qn("r:id"),
                    p.part.relate_to(
                        url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True
                    ),
                )
                link.append(run._r)
                p._p.append(link)
    with TemporaryDirectory() as folder:
        path = Path(folder)
        doc.save(str(path / "cv.docx"))
        subprocess.run(
            [
                str(office()),
                "-env:UserInstallation=" + (path / "office").as_uri(),
                "--headless",
                "--convert-to",
                "pdf",
                "--outdir",
                folder,
                str(path / "cv.docx"),
            ],
            check=True,
            timeout=30,
            capture_output=True,
        )
        files = {ext: (path / ("cv." + ext)).read_bytes() for ext in ("docx", "pdf")}
        check(blocks, files)
        return files
