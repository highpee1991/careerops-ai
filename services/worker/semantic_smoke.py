"""One explicit synthetic request. No user file input."""

from io import BytesIO

from original import original
from reportlab.pdfgen.canvas import Canvas  # type: ignore[import-untyped]
from semantic import Row, organize, reconstruct


def fixture() -> list[Row]:
    pdf = BytesIO()
    canvas = Canvas(pdf)
    for lines in [
        [
            "Example Candidate",
            "demo@example.invalid",
            "SUMMARY",
            "Builds tools for",
            "small teams.",
            "WORK EXPERIENCE",
            "Developer | Fictional Widgets",
            "Maintained service dashboards.",
        ],
        [
            "PERSONAL PROJECTS",
            "Independent project | Weather board",
            "Built a dashboard using",
            "Python and SQLite.",
            "LABS",
            "Guided lab on networking.",
            "TECHNICAL SKILLS",
            "Python",
            "Python",
            "EDUCATION",
            "Example University",
            "CERTIFICATIONS",
            "Sample Foundation Certificate",
        ],
    ]:
        for i, line in enumerate(lines):
            canvas.drawString(50, 760 - i * 25, line)
        canvas.showPage()
    canvas.save()
    return [f.model_dump() for f in original(pdf.getvalue(), "pdf")]


if __name__ == "__main__":
    result = organize(reconstruct(fixture()), True, True)
    print(result["provider"], result.get("error", ""))
    for r in result["rows"]:
        print(r["section"], r.get("related"), r["text"])
    if result.get("error"):
        raise SystemExit(1)
