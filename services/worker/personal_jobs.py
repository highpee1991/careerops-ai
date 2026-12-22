"""Owner-reviewed imports. Never fetch a submitted URL."""

import json
import os
import re
import socket
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID

import httpx
from feeds import POLICY, Throttle, convert, request
from listings import dates, plain


def preview(client: httpx.Client, url: str) -> dict[str, Any]:
    match = re.fullmatch(
        r"https://(?:(?:job-)?boards\.greenhouse\.io/([\w-]+)/jobs/([0-9]{1,20})|jobs\.lever\.co/([\w-]+)/([a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}))/?(?:\?[^#]*)?",
        url.strip(),
    )
    if not match or os.getenv("CAREEROPS_TEST_STACK") == "1":
        return {}
    provider, slug, posting = (
        ("greenhouse", match[1], match[2])
        if match[1]
        else ("lever", match[3], match[4])
    )
    board = next(
        (
            b
            for b in POLICY[provider]["boards"]
            if b["slug"] == slug
            and b["approved"] is True
            and b["proof"]
            and b["reviewed"]
            and b["domain"]
        ),
        None,
    )
    if not board:
        return {}
    pref = client.get("rest/v1/discovery_preferences").raise_for_status().json() or [{}]
    if provider in pref[0].get("paused", []):
        return {}
    employers = (
        client.get(
            "rest/v1/employers",
            params={
                "provider": "eq." + provider,
                "slug": "eq." + slug,
                "enabled": "eq.true",
                "verified_at": "not.is.null",
                "select": "hours",
            },
        )
        .raise_for_status()
        .json()
    )
    if not employers:
        return {}
    name = provider + ":" + slug
    with socket.socket() as guard:
        guard.bind(("127.0.0.1", 32819))
        guard.listen(1)
        last = (
            client.get("rest/v1/source_health", params={"source": "eq." + name})
            .raise_for_status()
            .json()
        )
        now = datetime.now(UTC)
        if last and (
            (last[0]["retry_at"] and datetime.fromisoformat(last[0]["retry_at"]) > now)
            or datetime.fromisoformat(last[0]["started_at"])
            + timedelta(hours=employers[0]["hours"])
            > now
        ):
            return {}
        retry = now + timedelta(hours=POLICY[provider]["cooldown_hours"])
        run = (
            client.post(
                "rest/v1/source_runs",
                headers={"Prefer": "return=representation"},
                json={
                    "source": name,
                    "outcome": "running",
                    "retry_at": retry.isoformat(),
                },
            )
            .raise_for_status()
            .json()[0]
        )
        result: dict[str, Any] = {}
        try:
            result = read_posting(provider, slug, posting, board["company"])
            return result
        except Throttle as limit:
            retry = max(retry, now + timedelta(seconds=min(limit.delay, 31536000)))
            return {}
        finally:
            client.patch(
                "rest/v1/source_runs",
                params={"id": "eq." + run["id"]},
                json={
                    "outcome": "success" if result else "failed",
                    "scanned": int(bool(result)),
                    "pages": 1,
                    "finished_at": datetime.now(UTC).isoformat(),
                    "detail": "Single job preview",
                    "retry_at": retry.isoformat(),
                },
            ).raise_for_status()


def read_posting(
    provider: str, slug: str, posting: str, company: str
) -> dict[str, Any]:
    data = json.loads(
        request(
            provider,
            slug,
            {"mode": "json"} if provider == "lever" else {},
            posting=posting,
        )
    )
    if str(data["id"]) != posting:
        return {}
    if provider == "lever":
        data["descriptionPlain"] = "\n".join(
            [
                data.get("descriptionPlain") or "",
                *(plain(section["content"]) for section in data.get("lists", [])),
                data.get("additionalPlain") or "",
            ]
        )
    job = convert(provider, data, company)
    return {
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "description": job.description,
        "employment": job.employment,
        "source": provider,
        "posted": str(job.posted)[:10] if job.posted and dates(job.posted)[0] else "",
        "arrangement": {
            "remote": "Remote",
            "hybrid": "Hybrid",
            "on-site": "Onsite",
        }.get(data.get("workplaceType"), "Unspecified"),
    }


def save(
    client: httpx.Client, fields: dict[str, str], profile: dict[str, Any]
) -> dict[str, Any]:
    from discover import observation
    from intelligence import capture

    job = capture(fields)
    if not job.title or not job.company or (job.posted and not dates(job.posted)[0]):
        raise ValueError("Check required fields and publication date")
    item = observation(job, profile or None)
    item["salary"] = plain(fields.get("salary", ""))[:200]
    target = str(UUID(fields["job"])) if fields["operation"] == "edit" else None
    result: dict[str, Any] = (
        client.post(
            "rest/v1/rpc/save_personal_job",
            json={"item": item, "target": target, "expected": fields.get("revision")},
        )
        .raise_for_status()
        .json()
    )
    return result
