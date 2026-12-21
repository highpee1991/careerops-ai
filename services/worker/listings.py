import re
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from html import unescape
from html.parser import HTMLParser
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from pydantic import BaseModel, ConfigDict, Field, field_validator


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
    provider_details: dict[str, object] | None = Field(
        default=None, exclude_if=lambda v: v is None
    )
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


DEFAULT_DAYS = 14
WINDOWS = (1, 3, 7, 14, 21, 30)


def publication_days(value: object = None) -> int:
    """Mirror public.publication_days for the saved preferences.days value."""
    return value if type(value) is int and value in WINDOWS else DEFAULT_DAYS


ROLE = re.compile(
    r"\b(?:dev[ -]?ops|devop['’]s|devsecops|site reliability|sre|cloudops|"
    r"platform (?:security |operations |reliability )?engineer\w*|"
    r"(?:cloud|linux|aws|azure|gcp|kubernetes|k8s|terraform|infrastructure|deployment|ci[ /-]*cd) "
    r"(?:(?:infrastructure|platform|systems?|security|operations|support|solutions?|automation|network|deployment) )?"
    r"(?:engineer\w*|administrator|sysadmin|architect|specialist|technician|operations|support)|"
    r"engineer\w*\s*[-,(/]?\s*(?:cloud|infrastructure|platform|linux|deployment)|"
    r"infrastructure automation|build (?:and )?release|release engineer\w*|build engineer\w*)\b",
    re.IGNORECASE,
)
ADJACENT = re.compile(
    r"\b(?:technical support|production support|it support|support engineer|systems? engineer|sysadmin|"
    r"systems? administrator|deployment|technical operations|developer (?:platform|productivity|experience)|"
    r"reliability|automation engineer|finops|infrastructure|platform operations|"
    r"serverless architect|cloud software architect|it operations|devex|mlops|"
    r"workplace engineering|linux kernel|cloud sme|ai compute|observability|"
    r"container images|security automation|zero trust|ci/?cd)\b",
    re.IGNORECASE,
)
DUTY = re.compile(
    r"\b(?:deploy|provision|troubleshoot|administer|maintain|manag|operat|automat|monitor|"
    r"configur|support|build|debug|implement|diagnos|resolv|own|design)\w*\b[^.!?;]{0,85}"
    r"\b(?:cloud (?:infrastructure|services|platforms?|resources?|environments?|deployments?)|"
    r"linux|aws|azure|gcp|terraform|kubernetes|k8s|docker|ci[ /-]*cd|"
    r"infrastructure[ -]as[ -]code|gpu clusters?|container images?)\b",
    re.IGNORECASE,
)
UNRELATED = re.compile(
    r"\b(?:customer service|administrative assistant|accounting|alliances|partnerships|sales|"
    r"recruiter|marketing|account executive|civil|construction|copywriter|recruitment|"
    r"business development|content writer|technical writer|product manager|real estate|talent acquisition|copywriting|journalist)\b",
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


ENGINEERING = re.compile(
    r"\b(?:engineer\w*|architect|developer|technical lead)\b", re.IGNORECASE
)
OPERATIONS = re.compile(
    r"\b(?:own|operate|maintain|provision|administer|automate|manage|run|build|"
    r"take (?:active )?ownership of) (?:the |our |production |shared )*"
    r"(?:devops responsibilities|(?:kubernetes|gpu|eks|gke|aks) clusters?|"
    r"(?:cloud|aws|azure|gcp) infrastructure|ci[ /-]*cd pipelines?|"
    r"terraform modules?|linux servers?|container image pipelines?)\b",
    re.IGNORECASE,
)
HIRING_LIST = re.compile(
    r"\b(?:can (?:only )?be hired in (?:the )?following locations?|"
    r"(?:eligible |permitted )?hiring locations?|only hiring in)\s*[:-]\s*",
    re.IGNORECASE,
)
FOREIGN_HIRING_SITE = (
    rf"(?:{FOREIGN_OFFICE}|sydney|melbourne|canada|usa|uk|spain|ireland)"
)
FOREIGN_HIRING_LIST = re.compile(
    rf"{FOREIGN_HIRING_SITE}(?:(?:\s*,\s*|\s+(?:and |or )?){FOREIGN_HIRING_SITE}){{0,15}}"
    r"(?=$|[.!?](?:\s|$)|\s+(?:why \w+|about the role|what you.ll do)\b)",
    re.IGNORECASE,
)


def has_duty(pattern: re.Pattern[str], description: str) -> bool:
    return any(
        not re.search(
            r"\b(?:not|never|no need to|won't|don't|doesn't)\s+(?:be required to\s+)?$",
            description[max(0, match.start() - 40) : match.start()],
            re.IGNORECASE,
        )
        for match in pattern.finditer(description)
    )


def gate(j: Listing, *, check_role: bool = True) -> str:
    # Evaluate restrictions and duties in snippets without treating them as full descriptions.
    snippet = (j.provider_details or {}).get("snippet")
    if isinstance(snippet, str) and snippet:
        j = j.model_copy(update={"description": f"{j.description} {snippet}".strip()})
    title = j.title.lower()
    if re.search(
        r"\b(?:interns?|internships?)\b", title + " " + j.employment.lower()
    ) or re.search(
        r"\b(?:this (?:role|position|job) is an? (?:paid |unpaid )?internship|employment type:\s*internship)\b",
        j.description,
        re.IGNORECASE,
    ):
        return "Internship"
    if check_role and (
        UNRELATED.search(title)
        or not (
            ROLE.search(title)
            or (ADJACENT.search(title) and has_duty(DUTY, j.description))
            or (ENGINEERING.search(title) and has_duty(OPERATIONS, j.description))
        )
    ):
        return "Outside scope"
    loc = j.location.lower()
    # Some remote feeds label the entire board worldwide despite a narrower job title.
    if re.search(
        r"\|\s*(?:sweden|spain|ireland|germany|uk|united kingdom|usa?|canada|united states)\s*\|\s*remote\s*$",
        title,
    ):
        return "Incompatible location"
    # Permit an explicit worksite when a feed supplies only the arrangement.
    if loc in {"", "on-site", "onsite", "hybrid", "in-office", "remote"}:
        worksite = re.search(
            r"\b(?:job location:|location:|this (?:role|position) is based in|must be based in)\s*"
            r"(lagos|abuja|port harcourt|ibadan|nigeria)\b",
            j.description,
            re.IGNORECASE,
        )
        if worksite:
            loc = f"{loc} {worksite[1].lower()}".strip()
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
    body = f"{loc} {title} {j.description.lower()} {j.restrictions.lower()}"
    body = re.sub(r"\bu\.s\.(?:a\.)?", "us", body)
    # A vacancy-specific hiring list takes precedence over a global feed label.
    uncertain_hiring = False
    for field in (j.description, j.restrictions, j.location):
        for hiring in HIRING_LIST.finditer(field):
            sites = field[hiring.end() :].strip()
            if FOREIGN_HIRING_LIST.match(sites):
                return "Incompatible location"
            if not re.search(
                r"(?:^|,\s*|\s+(?:and|or)\s+)(?:nigeria|lagos|abuja|worldwide|africa)(?=$|[,.!]|\s+(?:and|or)\b)",
                re.split(r"[.!?;]", sites, maxsplit=1)[0].strip(),
                re.IGNORECASE,
            ):
                uncertain_hiring = True
    if re.search(
        r"\b(?:must be (?:a )?(?:us|usa|united states) (?:citizen|resident)|(?:us|usa|united states) (?:residency|residence) required)\b",
        body,
    ):
        return "Incompatible location"
    if re.search(
        r"\b(?:(?:restricted|limited) to (?:the )?(?:us|usa|united states|uk|canada|europe)\b|"
        r"(?:us|usa|united states)[ -](?:residents?|citizens?)\s+only|"
        r"only (?:open to |accepting )?(?:us|usa|united states) (?:residents?|citizens?|applicants?)|"
        r"(?:not open to|not available (?:to|in)|excluding|except|excludes) (?:applicants (?:from|in) )?(?:nigeria|africa)\b|"
        r"(?:applicants|candidates) (?:from|in) (?:nigeria|africa) (?:are |will be )?not (?:eligible|accepted|considered)|"
        r"(?:not accepting|cannot hire|not hiring) (?:candidates |applicants )?(?:in|from) (?:nigeria|africa)|"
        r"nigeria (?:is )?(?:excluded|ineligible))",
        body,
    ):
        return "Incompatible location"
    remote = (
        j.remote
        or j.arrangement.lower() == "remote"
        or bool(re.search(r"\bremote\b", loc + " " + title))
        or loc.startswith("home based - ")
    )
    # Only explicit applicant eligibility is evidence. References to offices or clients are insufficient.
    invitation = re.compile(
        r"\b(?:open to (?:remote )?(?:(?:candidates|applicants) (?:(?:in|from|across|based in) )?)?|"
        r"(?:work|apply) from |hiring (?:in|across) |accept(?:ing)? applications from |"
        r"(?:must (?:be based|reside|live|be located) in )|"
        r"(?:applicants|candidates) (?:from|in|based in) (?=(?:nigeria|africa) (?:are (?:welcome|eligible)|may apply|can apply)))"
        r"(?:nigeria|africa(?:-wide)?|worldwide|anywhere in the world)\b"
    )
    positive = invitation.search(body) and not re.search(
        r"\b(?:not|except|excluding|no|cannot|unable|restricted|limited)\b[^.;]{0,45}\b(?:nigeria|africa|worldwide)\b",
        body,
    )
    invited = remote and positive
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
    nigeria = bool(
        re.search(
            r"\b(nigeria|lagos|lekki|ikeja|abuja|port harcourt|ibadan|enugu|ilorin|kano|kaduna|benin city|abeokuta|uyo|owerri)\b",
            loc,
        )
    )
    if nigeria and not re.search(r"\b(?:not|never) (?:be )?based in\b", body):
        body = re.sub(
            r"\b(?:must be |this (?:role|position) is )?based in (?:lagos|abuja|port harcourt|ibadan|nigeria)\b",
            " ",
            body,
        )
    if positive and (remote or nigeria):
        body = invitation.sub(" ", body)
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
    if re.search(
        r"\b(?:not|never|excluding|except|cannot|unable)\b[^.;]{0,45}\b(?:nigeria|africa|worldwide)\b",
        body,
    ):
        return "Verify restrictions"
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
    if uncertain_hiring:
        return "Verify restrictions"
    if j.arrangement.lower() in ("hybrid", "onsite", "on-site") and not nigeria:
        return "Verify location"
    if nigeria:
        return "Eligible"
    if re.search(
        r"\b(?:not remote|no remote|no international applicants|domestic only)\b", body
    ):
        return "Verify restrictions"
    if re.search(
        r"\b(?:hybrid|on[ -]?site|in.office|select countries|restricted to|only in|excluding|except|not available in)\b",
        body,
    ):
        return "Verify restrictions"
    if invited or (
        remote
        and re.fullmatch(
            r"(?:home based - |remote[ ,:()\-]*)?(africa|africa-wide|africa remote|worldwide|anywhere in the world|anywhere|global|worldwide remote)\)?",
            loc,
        )
    ):
        return "Eligible"
    return "Verify location"


def classify(j: Listing, now: datetime, days: int = DEFAULT_DAYS) -> str:
    early, late = dates(j.posted)
    expiry, _ = dates(j.expires)
    rule = gate(j)
    if j.closed or (expiry and expiry <= now):
        return "Closed"
    now = now.astimezone(UTC)
    cutoff = now - timedelta(days=publication_days(days))
    if late and late < cutoff:
        return "Expired"
    if rule not in {"Eligible", "Verify location", "Verify restrictions"}:
        return rule
    if not early or not late or early < cutoff or late > now:
        return "Verify date"
    return rule
