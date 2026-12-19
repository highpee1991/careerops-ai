"""Reconstruct a single-column CV from source paragraphs, retaining original text."""

import re
from io import BytesIO
from urllib.parse import urlsplit

from career import Context, Fact, draft
from pypdf import PdfReader

SECTIONS: dict[str, Context] = {
    "PROFESSIONAL SUMMARY": "other",
    "SUMMARY": "other",
    "PROFILE": "other",
    "TECHNICAL SKILLS": "skills",
    "SKILLS": "skills",
    "PROFESSIONAL EXPERIENCE": "employment",
    "WORK EXPERIENCE": "employment",
    "EXPERIENCE": "employment",
    "SELECTED TECHNICAL PROJECTS": "project",
    "PROJECTS": "project",
    "TECHNICAL PROJECTS": "project",
    "EDUCATION": "education",
    "NATIONAL SERVICE": "other",
    "ADDITIONAL INFORMATION": "other",
    "CERTIFICATIONS": "certification",
    "LABS": "lab",
}


def safe_link(url: str) -> bool:
    parsed = urlsplit(url)
    return (
        parsed.scheme == "https"
        and bool(parsed.hostname)
        and not parsed.username
        and not parsed.password
        and not re.search(r'[\s<>"\\]', url)
    )


def original(blob: bytes, ext: str) -> list[Fact]:
    lines = draft(blob, ext)
    start = next((i for i, f in enumerate(lines) if f.text.upper() in SECTIONS), 0)
    if not 2 <= start <= 6 or not any("@" in f.text for f in lines[1:start]):
        return lines
    section: Context = "other"
    result: list[Fact] = []
    for i, f in enumerate(lines):
        t = f.text
        if i < start:
            if i == 0:
                f.style = "name"
                f.context = "name"
            elif "@" in t or re.search(
                r"https?://|linkedin|github:|\d{4}", t, re.IGNORECASE
            ):
                f.style = "contact"
                f.context = "contact"
                if ext == "pdf" and "linkedin:" in t.lower() and "https://" not in t:
                    page = PdfReader(BytesIO(blob)).pages[0]
                    urls = []
                    for ref in page.get("/Annots", []):
                        a = ref.get_object()
                        action = a.get("/A")
                        if action and action.get_object().get("/S") == "/URI":
                            url = str(action.get_object()["/URI"])
                            if safe_link(url):
                                urls.append((float(a["/Rect"][0]), url))
                    if len(urls) == len(t.split("|")):
                        f.links = [u for _, u in sorted(urls)]
            else:
                f.style = "headline"
                f.context = "other"
        elif t.upper() in SECTIONS:
            section = SECTIONS[t.upper()]
            f.context = "other"
            f.style = "section"
        else:
            f.context = section
            prev = result[-1]
            if re.match(r"^[•*-]\s", t):
                f.style = "bullet"
            elif re.match(r"^[^:]{1,55}:\s", t):
                f.style = "links" if "https://" in t else "label"
            elif "|" in t and section in ("employment", "project"):
                f.style = "entry"
            elif prev.style in ("bullet", "label") or (
                prev.style == "body"
                and section == "other"
                and not prev.text.endswith((".", "!", "?"))
                and "|" not in prev.text
                and result[start].text.upper()
                in ("SUMMARY", "PROFESSIONAL SUMMARY", "PROFILE")
                and sum(x.style == "section" for x in result) == 1
            ):
                prev.text += " " + t
                if len(prev.text) > 4000:
                    raise ValueError("Long paragraph")
                continue
            else:
                f.style = "body"
        result.append(f)
    return result
