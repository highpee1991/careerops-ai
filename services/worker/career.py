import re
from io import BytesIO
from typing import Any, Literal
from uuid import uuid4
from zipfile import ZipFile

from docx import Document
from pydantic import BaseModel, ConfigDict, Field, model_validator
from pypdf import PdfReader


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


Context = Literal[
    "name",
    "contact",
    "unspecified",
    "employment",
    "project",
    "lab",
    "education",
    "certification",
    "skills",
    "other",
]


class Fact(Strict):
    id: str
    text: str = Field(min_length=1, max_length=4000)
    line: int
    kind: Literal[
        "skill",
        "role",
        "date",
        "project",
        "metric",
        "education",
        "certificate",
        "link",
        "statement",
    ]
    context: Context = "unspecified"
    verified: bool = False
    style: str = ""
    links: list[str] = Field(default_factory=list)
    status: (
        Literal["confirmed", "unconfirmed", "rejected", "disputed", "unsupported"]
        | None
    ) = None
    reviewed: str = ""
    modified: str = ""
    details: dict[str, Any] = Field(default_factory=dict)

    @model_validator(mode="after")
    def align_decision(self) -> "Fact":
        if self.status is None:
            self.status = "confirmed" if self.verified else "unconfirmed"
        elif self.status != "confirmed" or not self.verified:
            self.verified = False
            if self.status == "confirmed":
                self.status = "unconfirmed"
        return self


def extract(blob: bytes, ext: str) -> str:
    if not 0 < len(blob) <= 1048576:
        raise ValueError("File size")
    if ext == "txt":
        text = blob.decode("utf-8-sig")
    elif ext == "docx":
        with ZipFile(BytesIO(blob)) as z:
            if (
                len(z.infolist()) > 400
                or sum(f.file_size for f in z.infolist()) > 12000000
            ):
                raise ValueError("Archive limits")
        doc = Document(BytesIO(blob))
        text = "\n".join(
            [p.text for p in doc.paragraphs]
            + [cell.text for t in doc.tables for row in t.rows for cell in row.cells]
        )
    elif ext == "pdf" and blob.startswith(b"%PDF-"):
        pdf = PdfReader(BytesIO(blob))
        if pdf.is_encrypted or len(pdf.pages) > 30:
            raise ValueError("Unsupported PDF")
        text = "\n".join(p.extract_text() for p in pdf.pages)
    else:
        raise ValueError("Format")
    if not text.strip() or len(text) > 100000 or "\x00" in text:
        raise ValueError("No readable text")
    return text


def draft(blob: bytes, ext: str) -> list[Fact]:
    facts = []
    for i, line in enumerate(extract(blob, ext).splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        f = Fact(id=str(uuid4()), text=line, line=i, kind="statement")
        s = line.lower()
        if "https://" in s:
            f.kind = "link"
        elif "certifi" in s:
            f.kind = "certificate"
        elif re.search(r"university|bachelor|degree|diploma|education", s):
            f.kind = "education"
        elif re.search(r"project|homelab|lab\b", s):
            f.kind = "project"
        elif re.search("engineer|developer|analyst|administrator|consultant", s):
            f.kind = "role"
        elif re.search(r"\d+%", s):
            f.kind = "metric"
        elif re.search(r"\b(?:19|20)\d\d\b", s):
            f.kind = "date"
        elif re.search(r"skills?|technologies|tools", s):
            f.kind = "skill"
        facts.append(f)
    if not 0 < len(facts) <= 300:
        raise ValueError("Line limit")
    return facts


def review(facts: list[Fact], choices: dict[str, str]) -> list[Fact]:
    if not choices.keys() <= {f.id for f in facts}:
        raise ValueError("Unknown facts")
    result = []
    for f in facts:
        ctx = choices.get(f.id, "unspecified")
        if ctx == "employment" and re.search(
            r"\b(personal project|lab|homelab|coursework|independent project)\b",
            f.text,
            re.IGNORECASE,
        ):
            raise ValueError("Project evidence")
        result.append(
            Fact.model_validate(
                {
                    **f.model_dump(),
                    "context": ctx,
                    "verified": ctx != "unspecified",
                    "status": "confirmed" if ctx != "unspecified" else "unconfirmed",
                }
            )
        )
    return result
