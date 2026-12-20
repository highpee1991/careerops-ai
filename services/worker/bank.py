"""Owner-reviewed changes to one immutable profile snapshot. Never dereference evidence."""

from datetime import UTC, datetime
from typing import Any, Literal
from urllib.parse import urlsplit
from uuid import uuid4

from career import Context, Fact, Strict, review
from listings import link
from pydantic import Field, field_validator

Sections = Literal[
    "identity",
    "summary",
    "employment",
    "skills",
    "projects",
    "education",
    "credentials",
    "leadership",
    "evidence",
]
Status = Literal["unconfirmed", "confirmed", "rejected", "disputed", "unsupported"]


class Preferences(Strict):
    roles: str = ""
    adjacent: str = ""
    specialties: str = ""
    clouds: str = ""
    seniority: str = "Junior, associate, intermediate, mid-level, senior, lead"
    employment: str = ""
    geography: str = "Nigeria first, international remote where Nigeria is eligible"
    arrangements: str = "Onsite, hybrid, remote in Nigeria"
    objectives: str = ""
    days: Literal[1, 3, 7, 14, 21, 30] = 14
    excludeInternships: Literal[True] = True

    @field_validator("*")
    @classmethod
    def bounded(cls, value: Any) -> Any:
        if isinstance(value, str) and len(value) > 800:
            raise ValueError("Preference too long")
        return value


class Entry(Strict):
    section: Sections
    text: str = Field(min_length=1, max_length=4000)
    context: Context = "unspecified"
    source: Literal[
        "Owner",
        "GitHub",
        "Portfolio",
        "Article",
        "Architecture",
        "Demo",
        "Employment",
        "Certificate",
        "Other",
    ] = "Owner"
    urls: str = ""
    note: str = ""
    related: list[str] = Field(default_factory=list, max_length=30)
    conflicts: list[str] = Field(default_factory=list, max_length=10)
    canonical: str = ""
    aliases: str = ""
    category: str = ""
    proficiency: Literal[
        "",
        "Theory",
        "Foundational practice",
        "Guided lab",
        "Independent project",
        "Professional",
        "Advanced demonstrated",
    ] = ""
    project: str = ""
    technologies: str = ""
    contribution: str = ""
    architecture: str = ""
    implementation: str = ""
    deployment: str = ""
    security: str = ""
    challenges: str = ""
    outcomes: str = ""

    @field_validator("*")
    @classmethod
    def bounded(cls, value: Any) -> Any:
        if isinstance(value, str) and (len(value) > 4000 or "\x00" in value):
            raise ValueError("Invalid detail")
        return value

    @field_validator("urls")
    @classmethod
    def safe_urls(cls, value: str) -> str:
        for raw in value.splitlines():
            if raw.strip():
                u = urlsplit(link(raw.strip()))
                if u.query or u.fragment:
                    raise ValueError(
                        "Use public evidence links without query or fragment"
                    )
        return value


class Decision(Strict):
    id: str
    status: Status
    context: Context


def normalized(value: str) -> str:
    return " ".join(value.casefold().split())


def key(f: Fact) -> str:
    return normalized(str(f.details.get("canonical") or f.text))


def check_claim(f: Fact, facts: list[Fact]) -> None:
    if f.context == "unspecified":
        raise ValueError("Choose a context")
    review([f], {f.id: f.context})
    level = f.details.get("proficiency")
    if level == "Professional" and f.context != "employment":
        raise ValueError("Professional experience needs employment context")
    if (
        level
        in ("Theory", "Foundational practice", "Guided lab", "Independent project")
        and f.context == "employment"
    ):
        raise ValueError("Nonprofessional evidence")
    if level == "Advanced demonstrated" and not (
        f.details.get("note", "").strip()
        or f.details.get("urls", "").strip()
        or any(g.verified and g.id in f.details.get("related", []) for g in facts)
    ):
        raise ValueError("Advanced proficiency requires evidence")
    if (
        f.details.get("section") == "projects"
        and f.context == "employment"
        and not f.details.get("contribution", "").strip()
    ):
        raise ValueError("Describe your contribution")
    if any(
        g.status in ("disputed", "unsupported", "rejected")
        and g.id in f.details.get("related", [])
        for g in facts
    ):
        raise ValueError("Resolve linked evidence")
    for other in facts:
        if other.id == f.id or other.status == "rejected":
            continue
        if (
            other.id in f.details.get("conflicts", [])
            or f.id in other.details.get("conflicts", [])
            or (
                other.verified
                and (
                    key(other) == key(f)
                    or normalized(other.text) == normalized(f.text)
                    or other.context == f.context == "name"
                )
            )
        ):
            raise ValueError("Resolve competing evidence first")


def change(
    current: dict[str, Any], payload: dict[str, Any]
) -> tuple[list[Fact], dict[str, Any]]:
    facts = [Fact.model_validate(f) for f in current["facts"]]
    index = {f.id: f for f in facts}
    prefs = Preferences.model_validate(current.get("preferences", {}))
    now = datetime.now(UTC).isoformat()
    op = payload["op"]
    if op == "preferences":
        prefs = Preferences.model_validate(payload["preferences"])
        return facts, prefs.model_dump()
    if op == "edit":
        item = Entry.model_validate(payload["entry"])
        item.text = item.text.strip()
        fid = payload.get("id")
        old = index[fid] if fid else None
        refs = set(item.related + item.conflicts)
        if (
            not item.text
            or not refs <= index.keys()
            or fid in refs
            or set(item.related) & set(item.conflicts)
        ):
            raise ValueError("Invalid claim or reference")
        if any(
            f.id != fid and normalized(f.text) == normalized(item.text) for f in facts
        ):
            raise ValueError("Duplicate claim")
        if old is None:
            if len(facts) >= 300:
                raise ValueError("Profile limit")
            old = Fact(id=str(uuid4()), line=0, kind="statement", text=item.text)
            facts.append(old)
        old.text = item.text
        old.context = item.context
        old.kind = {
            "skills": "skill",
            "projects": "project",
            "credentials": "certificate",
            "employment": "role",
            "education": "education",
            "evidence": "link",
        }.get(item.section, "statement")  # type: ignore[assignment]
        provenance: dict[str, Any] = {
            k: old.details[k]
            for k in ("fragments", "organized", "recordStart")
            if k in old.details
        }
        old.details = item.model_dump(
            exclude={"text", "context"}, exclude_defaults=True
        )
        old.details.update(provenance)
        old.status = "unconfirmed"
        old.verified = False
        old.modified = now
        old.reviewed = ""
        # A changed assertion invalidates prior approvals relying on it.
        changed = {old.id}
    elif op == "decide":
        decisions = [Decision.model_validate(d) for d in payload["decisions"]]
        if not decisions or len({d.id for d in decisions}) != len(decisions):
            raise ValueError("Select unique facts")
        changed = set()
        for d in decisions:
            fact = index[d.id]
            if d.status == "confirmed":
                if fact.status in ("unsupported", "rejected", "disputed"):
                    raise ValueError("Reopen before confirmation")
                if fact.verified and fact.context != d.context:
                    raise ValueError("Edit before changing context")
                fact.context = d.context
                check_claim(fact, facts)
            else:
                changed.add(fact.id)
            fact.status = d.status
            fact.verified = d.status == "confirmed"
            fact.reviewed = now
    else:
        raise ValueError("Unknown change")
    # A new conflict withdraws the previous claim and any claims relying on it.
    for f in facts:
        if f.verified and any(
            g.status != "rejected" and f.id in g.details.get("conflicts", [])
            for g in facts
        ):
            f.verified = False
            f.status = "disputed"
            f.reviewed = now
            changed.add(f.id)
    while changed:
        invalidated = set()
        for f in facts:
            if f.verified and changed.intersection(f.details.get("related", [])):
                f.status = "unconfirmed"
                f.verified = False
                f.reviewed = ""
                invalidated.add(f.id)
        changed = invalidated
    for f in facts:
        f.style = ""
        f.links = []
    return facts, current.get("preferences", {})
