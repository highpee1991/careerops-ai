import json
import socket
import time
from datetime import UTC, datetime, timedelta
from typing import Any

import feeds
import httpx
import pytest
from discover import observation
from listings import Listing, canonical, classify, plain
from pydantic import ValidationError

NOW = datetime(2026, 12, 19, 8, tzinfo=UTC)
URL = "https://example.org/jobs/1"


def job(**updates: Any) -> Listing:
    return Listing.model_validate(
        {
            "external_id": "demo",
            "title": "Senior DevOps Engineer",
            "company": "Example",
            "location": "Lagos",
            "url": URL,
            "posted": NOW.isoformat(),
            **updates,
        }
    )


@pytest.mark.parametrize(
    ("updates", "expected"),
    [
        ({"posted": (NOW - timedelta(hours=336)).isoformat()}, "Eligible"),
        ({"posted": (NOW - timedelta(hours=336, seconds=1)).isoformat()}, "Expired"),
        ({"posted": "2026-12-05"}, "Verify date"),
        ({"posted": "2026-12-03"}, "Expired"),
        ({"posted": None, "updated": NOW.isoformat()}, "Verify date"),
        ({"posted": "2026-12-19T01:00:00"}, "Verify date"),
        ({"posted": (NOW + timedelta(hours=1)).isoformat()}, "Verify date"),
        ({"location": "Remote, AMER"}, "Incompatible location"),
        ({"location": "Mexico", "remote": True}, "Incompatible location"),
        (
            {"location": "Home based - Americas; Home based - EMEA", "remote": True},
            "Verify location",
        ),
        (
            {
                "title": "Support Engineer",
                "description": "Troubleshoot Linux servers in Azure",
            },
            "Eligible",
        ),
        ({"title": "Junior Cloud Engineer"}, "Eligible"),
        ({"title": "DevOps intern"}, "Internship"),
        ({"employment": "Internship"}, "Internship"),
        ({"title": "Marketing Manager"}, "Outside scope"),
        ({"location": "US-only remote"}, "Incompatible location"),
        ({"location": "London, UK hybrid"}, "Incompatible location"),
        ({"remote": True, "location": "Worldwide"}, "Eligible"),
        ({"remote": True, "location": "Remote"}, "Verify location"),
        ({"remote": True, "location": "EMEA"}, "Verify location"),
        (
            {
                "remote": True,
                "location": "Worldwide",
                "description": "Headquarters: Remote - USA",
            },
            "Verify restrictions",
        ),
        (
            {
                "remote": True,
                "location": "Worldwide",
                "description": "Must reside in the US",
            },
            "Incompatible location",
        ),
        ({"restrictions": "UTC+9"}, "Verify restrictions"),
        ({"closed": True}, "Closed"),
        ({"expires": int(NOW.timestamp())}, "Closed"),
    ],
)
def test_policy(updates: dict[str, Any], expected: str) -> None:
    assert classify(job(**updates), NOW) == expected


def test_parse() -> None:
    assert plain("<div>Hi<script>evil()</script><b>open") == "Hi open"
    assert canonical(URL + "?utm_source=demo") == URL
    assert (
        observation(job())["identity"] != observation(job(location="Abuja"))["identity"]
    )
    for url in [
        "http://example.org",
        "https://127.0.0.1/x",
        "javascript:alert(1)",
        "https://x@example.org",
    ]:
        with pytest.raises(ValidationError):
            job(url=url)
    with pytest.raises(feeds.Failure):
        feeds.parse("wwr", b"<!DOCTYPE rss><rss/>")


def test_adapters() -> None:
    stamp = NOW.isoformat()
    gh = feeds.convert(
        "greenhouse",
        {
            "id": 1,
            "title": "SRE",
            "location": {"name": "Nigeria"},
            "absolute_url": URL,
            "updated_at": stamp,
        },
        "Example",
    )
    earlier = (NOW - timedelta(days=15)).isoformat()
    prior = feeds.convert(
        "greenhouse",
        {
            "id": 2,
            "title": "SRE",
            "location": {"name": "Nigeria"},
            "absolute_url": URL,
            "updated_at": stamp,
            "first_published": earlier,
        },
        "Example",
    )
    assert prior.posted == earlier and prior.updated == stamp
    assert classify(prior, NOW) == "Expired"
    lever = feeds.convert(
        "lever",
        {
            "id": "1",
            "text": "SRE",
            "categories": {"location": "Nigeria"},
            "hostedUrl": URL,
        },
        "Example",
    )
    ash = feeds.convert(
        "ashby",
        {
            "id": "1",
            "title": "SRE",
            "location": "Nigeria",
            "jobUrl": URL,
            "publishedAt": stamp,
        },
        "Example",
    )
    for item in [gh, lever, ash]:
        assert classify(item, NOW) == "Verify date"
    wwr, _ = feeds.parse(
        "wwr",
        b"<rss><channel><item><title>Example: SRE</title><link>https://example.org/job</link></item></channel></rss>",
    )
    assert feeds.convert("wwr", wwr[0]).company == "Example"
    assert feeds.convert(
        "remotive",
        {
            "id": 1,
            "title": "SRE",
            "company_name": "Example",
            "url": URL,
            "description": "Linux",
        },
    ).remote
    assert (
        feeds.convert(
            "himalayas",
            {
                "guid": "1",
                "title": "SRE",
                "companyName": "Example",
                "locationRestrictions": ["Nigeria"],
                "applicationLink": URL,
                "description": "Linux",
            },
        ).url
        == URL
    )


def test_partial(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(time, "sleep", lambda _: None)

    def pages(n: str, slug: str, p: dict[str, str]) -> bytes:
        if p.get("cursor") == "next":
            raise httpx.ReadTimeout("timeout")
        return json.dumps(
            {
                "jobs": [
                    {
                        "id": 1,
                        "jobTitle": "SRE",
                        "companyName": "Demo",
                        "url": URL,
                        "jobDescription": "Linux",
                    }
                ],
                "nextCursor": "next",
            }
        ).encode()

    result = feeds.collect("jobicy", read=pages)
    assert (
        result.status == "partial"
        and len(result.items) == 1
        and result.problem == "ReadTimeout"
    )
    assert feeds.collect("jobicy", read=lambda *_: b'{"jobs":[]}').status == "success"
    assert feeds.collect("jobicy", read=lambda *_: b"{}").status == "failed"
    assert feeds.collect("jobicy", read=lambda *_: b'{"jobs":[{}]}').invalid == 1


def test_rate(monkeypatch: pytest.MonkeyPatch) -> None:
    original = feeds.request
    waits: list[int] = []

    def rate(*args: Any) -> bytes:
        if not waits:
            raise feeds.Throttle(7)
        return b"ok"

    monkeypatch.setattr(time, "sleep", waits.append)
    monkeypatch.setattr(feeds, "request", rate)
    assert feeds.fetch("jobicy", "", {}) == b"ok" and waits == [7]
    monkeypatch.setattr(
        socket, "getaddrinfo", lambda *a, **kw: [(0, 0, 0, 0, ("127.0.0.1", 443))]
    )
    with pytest.raises(feeds.Failure):
        original("jobicy", "", {})


def test_status() -> None:
    from status import reconcile

    data = observation(job())
    existing = {"1": data, "2": data, "3": data}
    changes = reconcile(
        existing,
        b'{"jobs":[{"id":1,"status":"closed"},{"id":2,"status":"unknown"},{"id":3,"status":"active"}]}',
    )
    assert changes[0]["closed"]
    assert not changes[1]["closed"] and changes[1]["rule"] == "Verify restrictions"
    with pytest.raises(feeds.Failure):
        reconcile(existing, b'{"jobs":[]}')


def test_manual_store() -> None:
    from discover import store

    saved: list[dict[str, Any]] = []

    def reply(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("source_health"):
            return httpx.Response(200, json=[])
        body = json.loads(request.content)
        if request.url.path.endswith("record_listings"):
            assert body["provider"] == "manual"
            saved.extend(body["items"])
        if request.method == "PATCH":
            assert body["outcome"] == "success"
        return httpx.Response(200, json=[{"id": "demo"}])

    with httpx.Client(
        base_url="http://test.invalid/", transport=httpx.MockTransport(reply)
    ) as client:
        assert store(client, "manual", {}, [job(posted=None)])
    assert saved[0]["early"] is None and saved[0]["rule"] == "Eligible"
    assert saved[0]["url"] == URL


@pytest.mark.parametrize(
    ("age", "fields", "expected"),
    [
        (10, {"location": "Nigeria", "arrangement": "Onsite"}, "Eligible"),
        (
            15,
            {
                "location": "Nigeria",
                "updated": NOW.isoformat(),
                "captured_at": NOW.isoformat(),
            },
            "Expired",
        ),
        (
            2,
            {
                "location": "Worldwide",
                "remote": True,
                "description": "Open to applicants from Nigeria.",
            },
            "Eligible",
        ),
        (
            2,
            {
                "location": "Worldwide",
                "remote": True,
                "description": "Restricted to US residents.",
            },
            "Incompatible location",
        ),
        (2, {"location": "Lagos, Nigeria", "arrangement": "Hybrid"}, "Eligible"),
        (
            None,
            {
                "location": "Lagos",
                "updated": NOW.isoformat(),
                "feed_date": NOW.isoformat(),
            },
            "Verify date",
        ),
        (2, {"title": "DevOps Internship"}, "Internship"),
        (
            2,
            {
                "title": "Technical Support Analyst",
                "description": "Troubleshoot customer cloud infrastructure and provision AWS resources.",
            },
            "Eligible",
        ),
        (
            2,
            {
                "title": "Cloud Payroll Coordinator",
                "description": "Use cloud software to manage payroll.",
            },
            "Outside scope",
        ),
        (
            2,
            {"title": "Support Engineer", "description": "Linux Azure Docker"},
            "Outside scope",
        ),
        (
            2,
            {
                "location": "Remote",
                "remote": True,
                "description": "Open to candidates across Africa.",
            },
            "Eligible",
        ),
        (
            2,
            {
                "location": "Remote",
                "remote": True,
                "description": "Our customers are in Nigeria and Africa.",
            },
            "Verify location",
        ),
        (
            2,
            {
                "location": "Remote",
                "remote": True,
                "description": "Applicants from Nigeria are not eligible.",
            },
            "Incompatible location",
        ),
        (
            2,
            {
                "location": "Worldwide",
                "remote": True,
                "description": "Not open to applicants from Nigeria.",
            },
            "Incompatible location",
        ),
        (
            2,
            {
                "location": "Remote",
                "remote": True,
                "description": "Open to candidates based in Nigeria.",
            },
            "Eligible",
        ),
        (
            2,
            {
                "location": "Remote",
                "remote": True,
                "description": "Open to candidates worldwide.",
            },
            "Eligible",
        ),
        (2, {"location": "Abuja (Remote)", "remote": True}, "Eligible"),
        (2, {"location": "Remote - South Africa", "remote": True}, "Verify location"),
        (
            2,
            {
                "location": "Worldwide",
                "remote": True,
                "description": "Only applicants based in Canada may apply.",
            },
            "Verify restrictions",
        ),
        (
            2,
            {
                "location": "Remote",
                "remote": True,
                "description": "Open to applicants from Nigeria. Must reside in the US.",
            },
            "Incompatible location",
        ),
        (
            2,
            {
                "location": "Remote",
                "remote": True,
                "description": "Open to Nigeria. Requires US citizenship.",
            },
            "Incompatible location",
        ),
        (
            2,
            {"location": "Nigeria", "description": "Must be based in Nigeria."},
            "Eligible",
        ),
        (2, {"title": "Linux Systems Engineer"}, "Eligible"),
        (2, {"title": "Deployment Engineer"}, "Eligible"),
        (2, {"title": "Cloud Infrastructure Engineer"}, "Eligible"),
        (2, {"title": "Site Reliability Engineer"}, "Eligible"),
        (2, {"title": "Platform Engineer"}, "Eligible"),
        (
            2,
            {"location": "Hybrid", "description": "Job location: Abuja, Nigeria"},
            "Eligible",
        ),
        (
            2,
            {"location": "Remote", "description": "Must be based in Lagos."},
            "Eligible",
        ),
        (
            2,
            {
                "remote": True,
                "location": "Worldwide",
                "description": "Must be a US resident.",
            },
            "Incompatible location",
        ),
        (
            2,
            {
                "remote": True,
                "location": "Worldwide",
                "description": "No international applicants.",
            },
            "Verify restrictions",
        ),
        (2, {"title": "Technical Writer - DevOps"}, "Outside scope"),
    ],
)
def test_discovery_window(
    age: int | None, fields: dict[str, Any], expected: str
) -> None:
    published = (NOW - timedelta(days=age)).isoformat() if age is not None else None
    item = job(posted=published, **fields)
    assert classify(item, NOW) == expected
    data = observation(item)
    assert data["posted"] == published and data["updated"] == item.updated
    assert data["rule"] == (
        "Eligible" if expected in ("Expired", "Verify date") else expected
    )


@pytest.mark.parametrize("days", [1, 3, 7, 14, 21, 30])
def test_configured_window(days: int) -> None:
    from bank import Preferences

    days = Preferences.model_validate({"days": days}).days
    cutoff = NOW - timedelta(days=days)
    assert classify(job(posted=cutoff.isoformat()), NOW, days) == "Eligible"
    assert (
        classify(job(posted=(cutoff - timedelta(seconds=1)).isoformat()), NOW, days)
        == "Expired"
    )
    assert classify(job(posted=cutoff.date().isoformat()), NOW, days) == "Verify date"


def test_default_agrees_with_saved_preference() -> None:
    from bank import Preferences
    from listings import publication_days

    assert publication_days() == Preferences().days == 14
    for invalid in (True, 0, 8, -1, 31, "7"):
        assert publication_days(invalid) == 14


@pytest.mark.parametrize(
    ("title", "description", "expected"),
    [
        (
            "Serverless Architect (AWS)",
            "Design cloud infrastructure and maintain CI/CD.",
            "Eligible",
        ),
        ("Principal Cloud Software Architect", "Build Terraform modules.", "Eligible"),
        ("IT Operations Manager", "Own cloud infrastructure.", "Eligible"),
        (
            "Senior Backend Engineer",
            "Take active ownership of DevOps responsibilities.",
            "Eligible",
        ),
        ("Software Engineer - DevEx", "Automate CI/CD pipelines.", "Eligible"),
        ("Backend Engineer", "Experience with AWS and Kubernetes.", "Outside scope"),
        ("Partnerships Manager", "Manage AWS infrastructure.", "Outside scope"),
        ("Product Manager", "Own cloud infrastructure.", "Outside scope"),
        (
            "SRE",
            "This position can be hired in the following locations: Singapore Sydney Melbourne Why Example?",
            "Incompatible location",
        ),
        (
            "SRE",
            "Hiring locations: Singapore, Sydney and Melbourne.",
            "Incompatible location",
        ),
        (
            "SRE",
            "Hiring locations: Singapore, other regions on request.",
            "Verify restrictions",
        ),
        ("SRE", "Hiring locations: Lagos, Singapore.", "Eligible"),
        ("SRE", "Hiring locations: Singapore, Lagos.", "Eligible"),
        ("SRE", "Hiring locations: South Africa.", "Verify restrictions"),
        ("Backend Engineer", "You will not own cloud infrastructure.", "Outside scope"),
        (
            "IT Operations Manager",
            "We never manage AWS infrastructure.",
            "Outside scope",
        ),
        ("SRE", "Our offices are in Singapore and Sydney.", "Eligible"),
    ],
)
def test_adjacent_and_worldwide(title: str, description: str, expected: str) -> None:
    item = job(
        title=title,
        description=description,
        location="Anywhere in the World",
        remote=True,
    )
    assert observation(item)["rule"] == expected
    assert classify(item, NOW) == expected
