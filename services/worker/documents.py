"""Both renderers consume the same ordered, approved plain-text blocks."""

import unicodedata
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

import reportlab  # type: ignore[import-untyped]
from docx import Document
from docx.shared import Mm, Pt, RGBColor
from pypdf import PdfReader
from reportlab.lib.pagesizes import A4  # type: ignore[import-untyped]
from reportlab.lib.styles import ParagraphStyle  # type: ignore[import-untyped]
from reportlab.pdfbase import pdfmetrics  # type: ignore[import-untyped]
from reportlab.pdfbase.ttfonts import TTFont  # type: ignore[import-untyped]
from reportlab.platypus import Paragraph, SimpleDocTemplate  # type: ignore[import-untyped]

Blocks = list[tuple[str, str]]
STYLES = {
    "name": (21, 26, 0, 5, "142F35", True),
    "contact": (10, 14, 0, 3, "354C55", False),
    "heading": (12, 16, 12, 5, "10594F", True),
    "line": (10.5, 15, 0, 5, "1C313A", False),
}


def word(blocks: Blocks) -> bytes:
    doc = Document()
    section = doc.sections[0]
    section.page_height = Mm(297)
    section.page_width = Mm(210)
    section.left_margin = section.right_margin = Mm(20)
    section.top_margin = section.bottom_margin = Mm(18)
    for kind, text in blocks:
        size, lead, before, after, color, bold = STYLES[kind]
        p = doc.add_paragraph(style="Heading 1" if kind == "heading" else "Normal")
        fmt = p.paragraph_format
        fmt.space_before = Pt(before)
        fmt.space_after = Pt(after)
        fmt.line_spacing = Pt(lead)
        fmt.keep_with_next = bold
        fmt.widow_control = True
        run = p.add_run(text)
        run.bold = bold
        run.font.name = "Arial"
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor.from_string(color)
    out = BytesIO()
    doc.save(out)
    return out.getvalue()


def pdf(blocks: Blocks) -> bytes:
    out = BytesIO()
    folder = Path(reportlab.__file__).parent / "fonts"
    for name, filename in [("CVBody", "Vera.ttf"), ("CVBold", "VeraBd.ttf")]:
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(folder / filename)))
    flow = []
    for kind, text in blocks:
        size, lead, before, after, color, bold = STYLES[kind]
        font = "CVBold" if bold else "CVBody"
        glyphs = pdfmetrics.getFont(font).face.charToGlyph
        if any(
            not glyphs.get(ord(c)) or unicodedata.category(c).startswith("C")
            for c in text
        ):
            raise ValueError("Unsupported or hidden characters")
        style = ParagraphStyle(
            kind,
            fontName=font,
            fontSize=size,
            leading=lead,
            textColor="#" + color,
            spaceBefore=before,
            spaceAfter=after,
            keepWithNext=bold,
            allowWidows=0,
            allowOrphans=0,
        )
        flow.append(Paragraph(escape(text), style))
    SimpleDocTemplate(
        out,
        pagesize=A4,
        leftMargin=51,
        rightMargin=51,
        topMargin=45,
        bottomMargin=45,
        title="Curriculum vitae",
    ).build(flow)
    return out.getvalue()


def check(blocks: Blocks, files: dict[str, bytes]) -> None:
    reader = PdfReader(BytesIO(files["pdf"]))
    pages = [p.extract_text() for p in reader.pages]
    paragraphs = [p.text for p in Document(BytesIO(files["docx"])).paragraphs]
    expected = [s for _, s in blocks]
    if not pages or any(not t.strip() for t in pages) or paragraphs != expected:
        raise ValueError("Missing content")

    def compact(s: str) -> str:
        return "".join(s.split())

    if compact("".join(pages)) != compact("".join(expected)):
        raise ValueError("PDF text mismatch")
    if any(len(b) > 1048576 for b in files.values()):
        raise ValueError("Storage size")


def render(blocks: Blocks) -> dict[str, bytes]:
    if (
        not blocks
        or blocks[0][0] != "name"
        or not {"contact", "heading", "line"} <= {k for k, _ in blocks}
    ):
        raise ValueError("Missing section")
    files = {"pdf": pdf(blocks), "docx": word(blocks)}
    check(blocks, files)
    return files
