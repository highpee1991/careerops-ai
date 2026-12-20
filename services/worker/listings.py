import re
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import BaseModel, ConfigDict, field_validator


class Plain(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []
        self.blocked = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in {"script", "style", "iframe"}:
            self.blocked = True

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style", "iframe"}:
            self.blocked = False

    def handle_data(self, data: str) -> None:
        if not self.blocked:
            self.parts.append(data)


def plain(value: str) -> str:
    parser = Plain()
    parser.feed(unescape(value))
    parser.close()
    return " ".join(" ".join(parser.parts).split())


def link(value: str) -> str:
    p = urlsplit(value)
    host = p.hostname or ""
    if (
        p.scheme != "https"
        or p.port not in (None, 443)
        or "@" in p.netloc
        or not re.fullmatch(r"[a-z0-9.-]+\.[a-z]{2,}", host)
        or host.endswith((".local", ".internal", ".localhost"))
        or re.search(r"[\s\\\x00-\x1f]", value)
    ):
        raise ValueError("Unsafe link")
    return value


def canonical(url: str) -> str:
    p = urlsplit(link(url))
    params = [
        (k, v)
        for k, v in parse_qsl(p.query)
        if not k.lower().startswith(("utm_", "gh_src", "referrer"))
    ]
    return urlunsplit(
        (
            "https",
            p.netloc.lower(),
            p.path.rstrip("/"),
            urlencode(sorted(params)),
            p.fragment,
        )
    )


def dates(raw: str | int | None) -> tuple[datetime | None, datetime | None]:
    if not raw:
        return None, None
    try:
        if isinstance(raw, int):
            dt = datetime.fromtimestamp(raw, UTC)
        elif re.fullmatch(r"\d{4}-\d\d-\d\d", raw):
            day = datetime.fromisoformat(raw).replace(tzinfo=UTC)
            return day - timedelta(hours=14), day + timedelta(hours=36) - timedelta(
                microseconds=1
            )
        else:
            try:
                dt = datetime.fromisoformat(raw)
            except ValueError:
                dt = parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            return None, None
        dt = dt.astimezone(UTC)
        return dt, dt
    except (TypeError, ValueError, OverflowError, OSError):
        return None, None


class Listing(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, str_max_length=150000
    )
    external_id: str
    title: str
    company: str
    location: str
    url: str
    description: str = ""
    employment: str = ""
    remote: bool = False
    posted: str | int | None = None
    updated: str | None = None
    expires: str | int | None = None
    timezone_evidence: str = ""
    arrangement: str = ""
    capture_source: str = ""
    feed_date: str | None = None
    captured_at: str | None = None
    alert_source: str | None = None
    message_hash: str | None = None
    received_at: str | None = None
    closed: bool = False
    restrictions: str = ""

    @field_validator(
        "title", "company", "description", "location", "employment", "restrictions"
    )
    @classmethod
    def clean(cls, value: str) -> str:
        return plain(value)

    @field_validator("title", "company", "external_id")
    @classmethod
    def required(cls, value: str) -> str:
        if not value:
            raise ValueError("Missing field")
        return value

    @field_validator("url")
    @classmethod
    def safe(cls, value: str) -> str:
        return link(value)


ROLE = re.compile(
    r"\b(cloud|dev[ -]?ops|devsecops|site reliability|sre|platform (?:security |operations )?engineer\w*|linux (?:systems? )?administrator|cloudops|azure administrator|infrastructure automation|devop['\u2019]s|infrastructure|ci[ /-]*cd|build (?:and )?release|release engineer\w*|build engineer\w*|platform reliability|k8s|terraform|iac|kubernetes|containers?|aws|azure|gcp|systems? engineer\w*|finops)\b",
    re.IGNORECASE,
)


# Restrict exclusion to complete, explicitly labelled foreign office lists.
# City mentions in company boilerplate or open-ended lists are not evidence.
FOREIGN_OFFICE = r"(?:austin, (?:tx|texas)|san francisco, (?:ca|california)|germany|sweden|amsterdam|lisbon|london|paris|dublin|singapore|new york|bengaluru)"
FOREIGN_OFFICE_LIST = re.compile(
    rf"\bavailable locations?\s*[:-]\s*{FOREIGN_OFFICE}(?:,\s*{FOREIGN_OFFICE}){{0,15}}"
    r"(?=\s+(?:about the role|job title|role summary|what you.ll do)\b|$)",
    re.IGNORECASE,
)


def gate(j: Listing) -> str:
    title = j.title.lower()
    overlap = (
        re.search(
            r"\b(?:engineering|engineer|operations|administrator|technical support|sysadmin|architect|developer)\b",
            title,
        )
        and re.search(
            r"\b(support|linux|systems?|deployment|automation|operations|developer (?:platform|experience|productivity)|reliability|production)\b",
            title,
        )
        and len(
            set(
                re.findall(
                    r"\b(?:terraform|aws|azure|kubernetes|docker|ci/cd|devops|linux|gcp|iac)\b",
                    j.description.lower(),
                )
            )
        )
        >= 3
    )
    if (not ROLE.search(title) and not overlap) or re.search(
        r"\b(customer service|administrative assistant|accounting|alliances|partnerships manager|sales|recruiter|marketing|account executive|civil)\b",
        title,
    ):
        return "Outside scope"
    if re.search(r"\b(interns?|internships?)\b", title + " " + j.employment.lower()):
        return "Internship"
    if re.search(r"systems? engineer|finops", title) and not re.search(
        r"cloud|azure|aws|devops|gcp|kubernetes",
        title + " " + j.description,
        re.IGNORECASE,
    ):
        return "Outside scope"
    loc = j.location.lower()
    if (
        loc in {"hybrid", "in-office", "on-site", "onsite"}
        and FOREIGN_OFFICE_LIST.search(j.description)
        and not re.search(
            r"\b(?:nigeria|lagos|abuja|worldwide|africa-wide)\b",
            j.description,
            re.IGNORECASE,
        )
    ):
        return "Incompatible location"
    body = loc + " " + title + " " + j.description.lower()
    if re.search(
        r"\b(?:americas|amer|latam|apac|asia|mexico|china|london|nairobi|san francisco|serbia|brazil|taiwan|japan|poland|argentina|spain|italy|south america|north america)\b",
        j.location,
        re.IGNORECASE,
    ) and not re.search(r"\b(nigeria|lagos|abuja|worldwide|global|africa|emea)\b", loc):
        return "Incompatible location"
    if re.search(
        r"\b(?:u\.s\.|united states|us|uk|eu|canada|india|europe)\s+(?:residents? only|applicants? only|citizens? only)|must (?:be )?(?:located|work|based) (?:within|from|in) (?:the )?(?:u\.s\.|usa?\b|uk\b|united states|canada|europe|india)",
        body,
    ):
        return "Incompatible location"
    if re.search(
        r"\b(us|usa|uk|united states|united kingdom|eu|canada)[ -]+only\b|must (?:live|reside|be based) in (?:the )?(?:us\b|usa|uk\b|united states|canada|europe)|(?:excluding|except|excludes) nigeria",
        body,
    ):
        return "Incompatible location"
    nigeria = bool(re.search(r"\b(nigeria|lagos|abuja|port harcourt|ibadan)\b", loc))
    if not nigeria and (
        re.search(
            r"\b(us|usa|uk|canada|united states|united kingdom|europe|germany|india|australia)\b",
            loc,
        )
        or re.search(r"\b(on[ -]?site|hybrid)\b", loc)
        and loc.strip() not in ("onsite", "hybrid", "on-site")
    ):
        return "Incompatible location"
    if re.search(
        r"\b(?:remote|hybrid)\s*[-:(]\s*(?:india|brazil|germany|united states|united kingdom|london|spain|poland)|\b(?:us|uk|eu|canada|emea)\s*[-:]\s*remote|reside in|living in|work from (?:the )?(?:us|uk|canada|europe)\b",
        body,
    ):
        return "Verify restrictions"
    if re.search(
        r"\b(?:must (?:have|hold)|require[sd]?) (?:a |an )?(?:us|uk|eu|canadian|american) (?:passport|work permit|citizenship|clearance)",
        body,
    ):
        return "Incompatible location"
    if j.restrictions or re.search(
        r"work authori[sz]|visa|sponsor(ship)?\b|residency|citizen|time ?zones?|utc[ +\-]|eligible to work|right to work|must be located|must reside|must be based|only (?:open|available)|work permit|remote\s*[-:]\s*(?:usa?\b|uk\b|canada|europe)|eligible hiring locations|based in|us zone|country restrictions|applicants from|located in",
        body,
    ):
        return "Verify restrictions"
    if re.search(
        r"\b(?:south africa|ghana|kenya|egypt|morocco|germany|france|brazil|india|australia|uk|canada|eu|us|usa|united states|europe)[ -]+(?:residents? |applicants? )?only\b|\b(?:nigeria (?:excluded|ineligible)|not (?:open|available) (?:to|in) nigeria)\b",
        body,
    ):
        return "Incompatible location"
    if re.search(
        r"\b(?:restricted to|candidates (?:in|from)|must (?:live|reside|work)|only (?:hiring|considering|accepting)|limited to|eligible countries|country list)\b",
        body,
    ):
        return "Verify restrictions"
    if j.arrangement in ("Hybrid", "Onsite") and not nigeria:
        return "Verify location"
    if nigeria:
        return "Eligible"
    if re.search(
        r"\b(?:hybrid|on[ -]?site|in.office|select countries|restricted to|only in|excluding|except|not available in)\b",
        body,
    ):
        return "Verify restrictions"
    if (
        j.remote or "remote" in loc or loc.startswith("home based - ")
    ) and re.fullmatch(
        r"(?:home based - |remote[ ,:()\-]*)?(africa|africa-wide|africa remote|worldwide|anywhere in the world|anywhere|global|worldwide remote)\)?",
        loc,
    ):
        return "Eligible"
    return "Verify location"


def classify(j: Listing, now: datetime) -> str:
    early, late = dates(j.posted)
    expiry, _ = dates(j.expires)
    rule = gate(j)
    if j.closed or (expiry and expiry <= now):
        return "Closed"
    cutoff = now - timedelta(hours=168)
    if late and late < cutoff:
        return "Expired"
    if rule not in {"Eligible", "Verify location", "Verify restrictions"}:
        return rule
    if not early or not late or early < cutoff or late > now:
        return "Verify date"
    return rule
