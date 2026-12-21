import json
import re
import socket
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from email.utils import parsedate_to_datetime
from ipaddress import ip_address
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

import httpx
from listings import Listing, gate
from pydantic import ValidationError

ROOT = Path(__file__).parents[2]
POLICY = json.loads((ROOT / "config/sources.json").read_text(encoding="utf8"))
ENDPOINTS = {
    "teamtailor": "https://careers.paystack.com/jobs.rss",
    "workable": "https://www.workable.com/api/accounts/{slug}",
    "remoteok": "https://remoteok.com/api",
    "himalayas": "https://himalayas.app/jobs/api/search",
    "jobicy": "https://jobicy.com/api/jobs",
    "jobicy_status": "https://jobicy.com/api/jobs/status",
    "wwr": "https://weworkremotely.com/categories/remote-devops-sysadmin-jobs.rss",
    "remotive": "https://remotive.com/api/remote-jobs",
    "greenhouse": "https://boards-api.greenhouse.io/v1/boards/{slug}/jobs",
    "lever": "https://api.lever.co/v0/postings/{slug}",
    "ashby": "https://api.ashbyhq.com/posting-api/job-board/{slug}",
}


class Failure(Exception):
    pass


def request(name: str, slug: str, params: dict[str, str]) -> bytes:
    if name == "teamtailor" and slug != "paystack":
        raise Failure("Unreviewed RSS site")
    if "{slug}" in ENDPOINTS[name] and not re.fullmatch("[a-zA-Z0-9_-]+", slug):
        raise Failure("Invalid board")
    url = urlsplit(ENDPOINTS[name].format(slug=slug))
    host = url.netloc
    answers = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    ips = [ip_address(str(a[4][0])) for a in answers]
    if not ips or any(not ip.is_global or ip.is_multicast for ip in ips):
        raise Failure("Blocked IP")
    ip = min(ips, key=lambda a: a.version)
    address = str(ip) if ip.version == 4 else f"[{ip}]"
    # Pin the checked address, retaining the provider name for TLS and HTTP.
    with httpx.Client(timeout=15, trust_env=False, follow_redirects=False) as c:
        start = time.monotonic()
        with c.stream(
            "GET",
            f"https://{address}{url.path}",
            params=params,
            headers={
                "Host": host,
                "User-Agent": "CareerOps/0.2 personal job reader",
                "Accept-Encoding": "identity",
            },
            extensions={"sni_hostname": host},
        ) as res:
            if res.status_code == 429:
                raw = res.headers.get("Retry-After", "5")
                try:
                    delay = int(raw)
                except ValueError:
                    try:
                        delay = (
                            int(
                                (
                                    parsedate_to_datetime(raw) - datetime.now(UTC)
                                ).total_seconds()
                            )
                            + 1
                        )
                    except (TypeError, ValueError):
                        delay = 60
                raise Throttle(max(1, delay))
            if res.status_code in {500, 502, 503, 504}:
                raise httpx.NetworkError("Temporary server failure")
            if res.status_code != 200:
                raise Failure(f"HTTP {res.status_code}")
            buf = bytearray()
            for chunk in res.iter_bytes(65536):
                buf.extend(chunk)
                if len(buf) > 12000000 or time.monotonic() - start > 45:
                    raise Failure("Response limit")
            return bytes(buf)


class Throttle(Exception):
    def __init__(self, delay: int):
        self.delay = delay


def fetch(name: str, slug: str, params: dict[str, str]) -> bytes:
    for attempt in range(3):
        try:
            return request(name, slug, params)
        except Throttle as exc:
            if attempt == 2 or exc.delay > 15:
                raise Failure(f"429 wait {exc.delay}s") from exc
            time.sleep(max(exc.delay, 2**attempt))
        except (httpx.TimeoutException, httpx.NetworkError, socket.gaierror):
            if attempt == 2:
                raise
            time.sleep(2**attempt)
    raise Failure("Retry limit")


def convert(n: str, x: dict[str, Any], company: str = "") -> Listing:
    if n == "teamtailor":
        if not x["link"].startswith("https://careers.paystack.com/jobs/"):
            raise ValueError("Unexpected RSS listing")
        return Listing(
            external_id=x.get("guid") or x["link"],
            title=x["title"],
            company=company,
            location=x.get("location") or x.get("locations") or "",
            url=x["link"],
            description=x.get("description", ""),
            posted=x.get("pubDate"),
            remote=x.get("remote", "").lower() in {"true", "fully", "remote"},
        )
    if n == "workable":
        return Listing(
            external_id=x["shortcode"],
            title=x["title"],
            company=company,
            description=x.get("description") or "",
            url=x["application_url"],
            location=", ".join(
                v for v in (x.get("city"), x.get("state"), x.get("country")) if v
            ),
            remote=x.get("telecommuting") is True,
            feed_date=x.get("published_on"),
            employment=x.get("employment_type") or "",
        )
    if n == "remoteok":
        url = x["url"]
        if (
            not url.lower().startswith("https://remoteok.com/remote-jobs/")
            or not str(x["id"]).isdigit()
        ):
            raise ValueError("Unexpected listing link")
        return Listing(
            external_id=str(x["id"]),
            title=x["position"],
            company=x["company"],
            location=x.get("location") or "Remote",
            url=url,
            description=x.get("description") or "",
            remote=True,
            feed_date=x.get("date"),
        )
    if n == "wwr":
        org, sep, title = x["title"].partition(":")
        return Listing(
            external_id=x.get("guid") or x["link"],
            title=title if sep else org,
            company=org if sep else x["company"],
            location=x.get("region", ""),
            url=x["link"],
            description=x.get("description", ""),
            remote=True,
            posted=x.get("pubDate"),
        )
    if n == "himalayas":
        zones = x.get("timezoneRestrictions") or []
        places = [
            p if isinstance(p, str) else p["name"] for p in x["locationRestrictions"]
        ]
        location = (
            "Nigeria" if "Nigeria" in places else ", ".join(places) or "Worldwide"
        )
        return Listing(
            external_id=x["guid"],
            title=x["title"],
            company=x["companyName"],
            location=location,
            url=x["applicationLink"],
            description=x["description"],
            employment=x.get("employmentType") or "",
            posted=x.get("pubDate"),
            expires=x.get("expiryDate"),
            remote=True,
            restrictions=str(zones)
            if zones
            and not (
                location == "Nigeria"
                and isinstance(zones, list)
                and all(type(z) in (int, float) and -12 <= z <= 14 for z in zones)
                and 1 in zones
            )
            else "",
            timezone_evidence=str(zones) if zones else "",
        )
    if n == "jobicy":
        return Listing(
            external_id=str(x["id"]),
            title=x["jobTitle"],
            company=x["companyName"],
            location=x.get("jobGeo") or "",
            url=x["url"],
            description=x["jobDescription"],
            posted=x.get("pubDate"),
            remote=True,
            employment=str(x.get("jobType", "")),
        )
    if n == "remotive":
        return Listing(
            external_id=str(x["id"]),
            title=x["title"],
            company=x["company_name"],
            location=x.get("candidate_required_location") or "",
            url=x["url"],
            description=x["description"],
            posted=x.get("publication_date"),
            remote=True,
            employment=x.get("job_type") or "",
        )
    if n == "greenhouse":
        return Listing(
            external_id=str(x["id"]),
            title=x["title"],
            company=company,
            location=x["location"]["name"],
            url=x["absolute_url"],
            description=x.get("content") or "",
            posted=x.get("first_published"),
            updated=x.get("updated_at"),
        )
    if n == "lever":
        cat = x["categories"]
        return Listing(
            external_id=x["id"],
            title=x["text"],
            company=company,
            location=cat.get("location", ""),
            url=x["hostedUrl"],
            description=x.get("descriptionPlain", ""),
            employment=cat.get("commitment", ""),
            remote=x.get("workplaceType") == "remote",
        )
    if n == "ashby":
        # Hybrid postings can also carry isRemote. A null flag proves nothing.
        workplace = x.get("workplaceType")
        flag = x.get("isRemote")
        if flag is not None and type(flag) is not bool:
            raise ValueError("Invalid remote flag")
        return Listing(
            external_id=x["id"],
            title=x["title"],
            company=company,
            location=x["location"],
            url=x["jobUrl"],
            description=x.get("descriptionPlain", ""),
            updated=x.get("publishedAt"),
            remote=workplace == "Remote" or (not workplace and flag is True),
            arrangement=workplace
            if workplace in ("Remote", "Hybrid", "Onsite")
            else "",
            employment=x.get("employmentType") or "",
        )
    raise Failure("Unknown adapter")


def parse(n: str, raw: bytes) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    if n in {"wwr", "teamtailor"}:
        xml = raw.decode("utf-8-sig")
        if "<!DOCTYPE" in xml.upper() or "<!ENTITY" in xml.upper() or "\x00" in xml:
            raise Failure("Unsafe XML")
        channel = ET.fromstring(xml).find("channel")
        if channel is None:
            raise Failure("Expected RSS")
        if n == "teamtailor":
            rows = []
            for item in channel.findall("item"):
                row = {el.tag.split("}")[-1]: (el.text or "").strip() for el in item}
                locations = [
                    (el.text or "").strip()
                    for el in item.iter()
                    if el.tag.split("}")[-1] in ("location", "city", "country")
                    and (el.text or "").strip()
                ]
                if locations:
                    row["location"] = ", ".join(dict.fromkeys(locations))
                rows.append(row)
            return rows, {}
        return [
            {child.tag.split("}")[-1]: child.text or "" for child in item}
            for item in channel.findall("item")
        ], {}
    body = json.loads(raw)
    if n == "remoteok":
        if (
            not isinstance(body, list)
            or not body
            or not isinstance(body[0], dict)
            or "Remote OK" not in str(body[0].get("legal", ""))
        ):
            raise Failure("Missing Remote OK attribution notice")
        return body[1:], {}
    rows = body if n == "lever" else body["jobs"]
    if not isinstance(rows, list):
        raise Failure("Invalid envelope")
    return rows, {} if n == "lever" else body


@dataclass
class Result:
    failed: bool = False
    items: list[Listing] = field(default_factory=list)
    seen: int = 0
    pages: int = 0
    observed_ids: set[str] = field(default_factory=set)
    near_misses: dict[str, int] = field(default_factory=dict)
    invalid_fields: dict[str, int] = field(default_factory=dict)
    duplicates: int = 0
    irrelevant: int = 0
    unlisted: int = 0
    invalid: int = 0
    problem: str = ""

    @property
    def status(self) -> str:
        if self.failed:
            return "failed"
        if self.problem or self.invalid:
            return (
                "partial"
                if self.pages and (self.seen > self.invalid or not self.invalid)
                else "failed"
            )
        return "success"


def collect(
    n: str,
    board: dict[str, str] | None = None,
    read: Callable[[str, str, dict[str, str]], bytes] = fetch,
    searches: list[str] | None = None,
    page_limit: int = 100,
) -> Result:
    board = board or {}
    params = {
        "himalayas": {"limit": "20"},
        "jobicy": {"count": "100", "industry": "engineering"},
        "lever": {"mode": "json", "limit": "100"},
        "workable": {"details": "true"},
        "greenhouse": {"content": "true"},
        "remotive": {"limit": "500"},
    }.get(n, {})
    out = Result()
    seen_ids = out.observed_ids
    truncated = False
    try:
        words = POLICY[n].get("queries", []) if searches is None else searches
        cap = min(page_limit, POLICY[n]["pages"])
        if n == "himalayas":
            cap = min(cap, len(words))
        for page in range(cap):
            if page:
                time.sleep(1)
            if n == "himalayas":
                params = {
                    "country": "NG",
                    "sort": "recent",
                    "q": words[page],
                    "ai_training": "hide",
                }
            rows, meta = parse(n, read(n, board.get("slug", ""), params))
            if n == "himalayas" and len(rows) < meta.get("totalCount", 0):
                truncated = True
            out.pages += 1
            for row in rows:
                out.seen += 1
                try:
                    if n == "ashby" and row.get("isListed") is not True:
                        out.unlisted += 1
                        continue
                    item = convert(n, row, board.get("company", ""))
                    if item.external_id in seen_ids:
                        out.duplicates += 1
                        continue
                    seen_ids.add(item.external_id)
                    if gate(item) != "Outside scope":
                        out.items.append(item)
                    else:
                        out.irrelevant += 1
                        # Count only allowlisted concepts, never external title text.
                        for concept in (
                            "devops",
                            "cloud",
                            "platform",
                            "infrastructure",
                            "linux",
                            "security",
                            "support",
                            "reliability",
                        ):
                            if concept in item.title.casefold():
                                out.near_misses[concept] = (
                                    out.near_misses.get(concept, 0) + 1
                                )
                except (KeyError, ValueError, AttributeError, TypeError) as exc:
                    out.invalid += 1
                    reason = type(exc).__name__
                    if isinstance(exc, ValidationError):
                        field_name = str(exc.errors(include_input=False)[0]["loc"][0])
                        if field_name in Listing.model_fields:
                            reason = field_name
                    out.invalid_fields[reason] = out.invalid_fields.get(reason, 0) + 1
            if n == "jobicy" and meta.get("hasMore") and not meta.get("nextCursor"):
                raise Failure("Missing cursor")
            if n == "jobicy" and meta.get("nextCursor"):
                params["cursor"] = meta["nextCursor"]
            elif n == "himalayas":
                continue
            elif n == "lever" and len(rows) == 100:
                params["skip"] = str(out.seen)
            else:
                break
        else:
            if n != "himalayas" or truncated or cap < len(words):
                out.problem = "Page cap reached"
    except Failure as e:
        out.problem = str(e)
    except (
        OSError,
        httpx.HTTPError,
        ValueError,
        KeyError,
        TypeError,
        ET.ParseError,
    ) as e:
        out.problem = type(e).__name__
    return out
