"""Opt-in search adapters. Only fixed endpoints receive credentials."""

import json
import os
import re
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from typing import Any

import httpx
from feeds import POLICY, ROOT, Result
from listings import Listing, dates, link, plain

PRIVATE = ROOT / "private"


class Failure(Exception):
    """Only constant messages and HTTP status codes can cross the runner boundary."""


def credential(source: str) -> str:
    name = source.upper() + "_API_KEY"
    value = os.getenv(name)
    if value is None and (PRIVATE / ".env").is_file():
        for line in (PRIVATE / ".env").read_text(encoding="utf-8-sig").splitlines():
            if line.startswith(name + "="):
                value = line.partition("=")[2].strip().strip("\"'")
                break
    if not value or not re.fullmatch(r"[A-Za-z0-9_-]+", value):
        raise Failure("Configuration needed: " + name)
    return value


def reserve(source: str, limit: int) -> bool:
    # Commit before dispatch. Failed attempts and process restarts cannot refund a slot.
    PRIVATE.mkdir(exist_ok=True)
    day = datetime.now(UTC).date().isoformat()
    with closing(sqlite3.connect(PRIVATE / "search-budget.sqlite3")) as db, db:
        db.execute(
            "create table if not exists usage(source text, day text, used integer, primary key(source,day))"
        )
        return (
            db.execute(
                "insert into usage values(?,?,1) on conflict(source,day) do update set used=used+1 where used<?",
                (source, day, limit),
            ).rowcount
            == 1
        )


def request(transport: httpx.BaseTransport, req: httpx.Request) -> dict[str, Any]:
    # Direct transport avoids HTTP client's INFO request URL logging and redirects.
    req.extensions["timeout"] = httpx.Timeout(15, read=35).as_dict()
    response = transport.handle_request(req)
    try:
        if response.status_code != 200:
            raise Failure(f"Provider HTTP {response.status_code}")
        raw = bytearray()
        for chunk in response.iter_bytes():
            if len(raw) + len(chunk) > 5_000_000:
                raise Failure("Response too large")
            raw.extend(chunk)
        data = json.loads(raw)
        if not isinstance(data, dict) or data.get("error") or data.get("errors"):
            raise Failure("Provider error or quota restriction")
        return data
    finally:
        response.close()


def allowance(transport: httpx.BaseTransport, key: str) -> int:
    info = request(
        transport,
        httpx.Request(
            "GET", "https://serpapi.com/account.json", params={"api_key": key}
        ),
    )
    left = info.get("plan_searches_left")
    total = info.get("total_searches_left")
    if (
        type(info.get("plan_monthly_price")) not in (int, float)
        or info.get("plan_monthly_price") != 0
        or type(left) is not int
        or type(total) is not int
        or min(left, total) <= 1
    ):
        raise Failure("Free search quota unavailable or unverified")
    return min(left, total) - 1


def absolute(value: Any) -> str | None:
    if isinstance(value, str) and dates(value)[0]:
        return value
    return None


def normalize(source: str, row: dict[str, Any], query: str) -> Listing:
    jooble = source == "jooble"
    ext = row.get("detected_extensions") or {}
    options = row.get("apply_options") or []
    if not isinstance(ext, dict) or not isinstance(options, list):
        raise TypeError
    links = []
    for item in options:
        try:
            links.append(
                {"title": plain(item.get("title") or ""), "link": link(item["link"])}
            )
        except (KeyError, AttributeError, ValueError, TypeError):
            continue
    identifier = row.get("id" if jooble else "job_id")
    if type(identifier) not in (str, int):
        raise ValueError
    original = row.get("link" if jooble else "share_link")
    url = original if jooble or not links else links[0]["link"]
    if not isinstance(url, str):
        raise TypeError
    snippet = plain(row.get("snippet") or "")
    posted = ext.get("posted_at", row.get("posted_at")) if not jooble else None
    candidates = {
        v
        for raw in (
            row.get("datePosted"),
            row.get("original_published_at"),
            posted,
            row.get("posted_at") if not jooble else None,
        )
        if (v := absolute(raw))
    }
    location = row.get("location") or ""
    details: dict[str, Any] = {
        "queries": [query],
        "source": plain(row.get("source" if jooble else "via") or ""),
        "original_url": link(original) if original else None,
        "salary": row.get("salary", ext.get("salary")),
        "snippet": snippet,
        "partial": True,
        "apply_options": links,
        "detected_extensions": ext,
        "original_dates": sorted(candidates),
        "posted_label": posted,
    }
    return Listing(
        external_id=str(identifier),
        title=row["title"],
        company=row["company" if jooble else "company_name"],
        location=location,
        url=url,
        description=row.get("description") or "",
        employment=(row.get("type") if jooble else ext.get("schedule_type")) or "",
        remote=ext.get("work_from_home") is True
        or bool(re.search(r"\bremote\b", location, re.IGNORECASE)),
        posted=next(iter(candidates)) if len(candidates) == 1 else None,
        updated=row.get("updated"),
        capture_source=source,
        provider_details=details,
    )


def page(
    transport: httpx.BaseTransport,
    source: str,
    key: str,
    query: str,
    cursor: str,
    number: int,
) -> tuple[list[Any], str]:
    if source == "jooble":
        data = request(
            transport,
            httpx.Request(
                "POST",
                "https://ng.jooble.org/api/" + key,
                json={
                    "keywords": query,
                    "location": "Nigeria",
                    "page": number,
                    "ResultOnPage": 10,
                },
            ),
        )
        rows = data.get("jobs")
        more = number * 10 < int(data.get("totalCount", 0))
        token = str(number + 1) if more else ""
    else:
        params = {
            "engine": "google_jobs",
            "q": query,
            "gl": "ng",
            "hl": "en",
            "api_key": key,
        }
        if "remote" not in query.lower():
            params["location"] = "Nigeria"
        if cursor:
            params["next_page_token"] = cursor
        data = request(
            transport,
            httpx.Request("GET", "https://serpapi.com/search.json", params=params),
        )
        if data.get("search_metadata", {}).get("status", "Success") != "Success":
            raise Failure("Search did not complete")
        rows = data.get("jobs_results")
        token = data.get("serpapi_pagination", {}).get("next_page_token", "")
    if not isinstance(rows, list) or not isinstance(token, str) or len(token) > 8192:
        raise Failure("Invalid search response")
    return rows, token if rows else ""


def rotation(source: str, day: int) -> list[str]:
    """Diversify first pages before following pagination within the same budget."""
    pool = list(
        dict.fromkeys(q.strip() for q in POLICY[source]["queries"] if q.strip())
    )
    if not pool:
        raise Failure("Configuration needed: search queries")
    if source == "serpapi":
        return [
            pool[day % len(pool)] + " Nigeria",
            "remote " + pool[(day + 1) % len(pool)] + " worldwide",
        ]
    width = min(len(pool), int(POLICY[source].get("queries_per_run", 2)))
    return [pool[(day * width + i) % len(pool)] for i in range(width)]


def search(
    source: str, page_limit: int, transport: httpx.BaseTransport | None = None
) -> Result:
    out = Result()
    try:
        if source not in {"jooble", "serpapi"} or (
            transport is None and os.getenv("CAREEROPS_TEST_STACK") == "1"
        ):
            raise Failure("Live search disabled")
        key = credential(source)
        policy = POLICY[source]
        limit = min(100, int(policy["daily_requests"]))
        cap = min(page_limit, int(policy["pages"]), limit)
        if cap < 1:
            raise Failure("Search budget disabled")
        pending = [
            (q, "", 1) for q in rotation(source, datetime.now(UTC).date().toordinal())
        ]
        unique: dict[str, Listing] = {}
        visited: set[tuple[str, str]] = set()
        with transport or httpx.HTTPTransport(trust_env=False, retries=0) as http:
            if source == "serpapi":
                if not reserve(source, limit):
                    raise Failure("Daily request limit reached")
                cap = min(cap, allowance(http, key))
            while pending and out.pages < cap:
                query, cursor, number = pending.pop(0)
                if not reserve(source, limit):
                    raise Failure("Daily request limit reached")
                out.pages += 1
                rows, token = page(http, source, key, query, cursor, number)
                for row in rows:
                    out.seen += 1
                    try:
                        if not isinstance(row, dict) or key in json.dumps(
                            row, ensure_ascii=False
                        ):
                            raise ValueError
                        job = normalize(source, row, query)
                        if key in job.model_dump_json():
                            raise ValueError
                    except (ValueError, KeyError, TypeError, AttributeError):
                        out.invalid += 1
                        continue
                    previous = unique.get(job.external_id)
                    if previous is not None:
                        out.duplicates += 1
                        details = previous.provider_details or {}
                        queries = details["queries"]
                        if isinstance(queries, list) and query not in queries:
                            queries.append(query)
                        if previous.posted != job.posted:
                            previous.posted = None
                        continue
                    unique[job.external_id] = job
                    out.observed_ids.add(job.external_id)
                    out.items.append(job)
                if token:
                    if (query, token) in visited:
                        raise Failure("Repeated pagination token")
                    visited.add((query, token))
                    pending.append((query, token, number + 1))
        if out.invalid:
            out.problem = "Invalid listing fields"
        elif pending:
            out.problem = "Search budget reached"
    except Failure as exc:
        out.problem = str(exc)
        out.failed = True
    except httpx.TimeoutException:
        out.problem = "Provider timeout"
        out.failed = True
    except httpx.TransportError:
        out.problem = "Provider connection failed"
        out.failed = True
    except (json.JSONDecodeError, UnicodeError):
        out.problem = "Invalid provider JSON"
        out.failed = True
    except Exception:  # noqa: BLE001 - exceptions can contain credential-bearing URLs
        out.problem = "Provider connection, configuration or response failure"
        out.failed = True
    return out
