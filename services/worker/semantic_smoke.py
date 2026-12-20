"""One explicit synthetic request. No user file input."""

from io import BytesIO
from time import perf_counter

from original import original
from reportlab.pdfgen.canvas import Canvas  # type: ignore[import-untyped]
from semantic import Row, organize, reconstruct


def fixture_pdf(clarification: bool = False) -> bytes:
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
            *(["Exposure: Linux"] if clarification else []),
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
    return pdf.getvalue()


def fixture() -> list[Row]:
    return [f.model_dump() for f in original(fixture_pdf(), "pdf")]


if __name__ == "__main__":
    raw = fixture()
    start = perf_counter()
    rows = reconstruct(raw)
    local = organize(rows)
    print(
        "Local ms",
        round((perf_counter() - start) * 1000, 2),
        "entries",
        len(raw),
        "claims",
        len(local["rows"]),
    )
    start = perf_counter()
    result = organize(rows, True, True)
    print(
        "Request ms",
        round((perf_counter() - start) * 1000, 2),
        "input,output,total",
        result.get("usage"),
        "model codes",
        result.get("rawCodes"),
    )
    print(result["provider"], result.get("error", ""))
    for r in result["rows"]:
        print(r["section"], r.get("related"), r["text"])
    if result.get("error"):
        raise SystemExit(1)
