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
        ({"posted": (NOW - timedelta(hours=168)).isoformat()}, "Eligible"),
        ({"posted": (NOW - timedelta(hours=168, seconds=1)).isoformat()}, "Expired"),
        ({"posted": "2026-12-12"}, "Verify date"),
        ({"posted": "2026-12-10"}, "Expired"),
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
            {"title": "Support Engineer", "description": "Linux Azure Docker"},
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
    earlier = (NOW - timedelta(days=8)).isoformat()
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
