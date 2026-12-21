import json
from typing import Any

import pytest
from feeds import collect
from intelligence import candidate_rows, capture, identity, mock_alerts, queries
from listings import classify
from test_discovery import NOW, job


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        (
            {"title": "Senior Platform Engineer", "location": "Nigeria hybrid"},
            "Eligible",
        ),
        ({"location": "Lagos onsite"}, "Eligible"),
        ({"remote": True, "location": "Africa"}, "Eligible"),
        ({"remote": True, "location": "EMEA"}, "Verify location"),
        (
            {
                "remote": True,
                "location": "Africa",
                "description": "Only in selected countries",
            },
            "Verify restrictions",
        ),
        (
            {
                "remote": True,
                "location": "Worldwide",
                "description": "Must hold a US passport",
            },
            "Incompatible location",
        ),
        (
            {
                "title": "Customer service engineer",
                "description": "Docker Azure Kubernetes Linux",
            },
            "Outside scope",
        ),
        (
            {
                "title": "Software Engineer",
                "description": "Docker Azure Kubernetes Linux",
            },
            "Outside scope",
        ),
        (
            {
                "title": "Production Support Engineer",
                "description": "Maintain Docker deployments on Azure Kubernetes",
            },
            "Eligible",
        ),
        ({"title": "Cloud sales engineer"}, "Outside scope"),
        ({"title": "Lead DevOps Engineer", "employment": "Internship"}, "Internship"),
    ],
)
def test_intelligence(fields: dict[str, Any], expected: str) -> None:
    assert classify(job(**fields), NOW) == expected


def test_query_privacy() -> None:
    facts = [
        {"text": "Kubernetes Linux", "verified": True},
        {"text": "AWS", "verified": False},
        {"text": "Azure", "context": "contact", "verified": True},
    ]
    words = queries(
        facts,
        {
            "queries": ["cloud support", "private text"],
            "exclusions": ["linux engineer"],
        },
        ["aws", "devops", "devops"],
    )
    assert words == ["cloud support", "kubernetes engineer", "devops"]


def test_pathways_in_full_query_budget() -> None:
    words = queries(
        [{"verified": True, "text": "Kubernetes Linux Azure Docker Terraform AWS"}],
        {"queries": ["cloud support"], "exclusions": ["systems administrator"]},
        ["application support", "systems administrator", "software testing"]
        + [f"query {i}" for i in range(17)],
    )
    assert len(words) == 15 and words[0] == "cloud support"
    assert {"kubernetes engineer", "application support", "software testing"} <= set(
        words
    )
    assert "systems administrator" not in words


def test_candidate() -> None:
    assert identity("TeamApt") == identity("Moniepoint")
    assert candidate_rows([job(company="TeamApt")], {"moniepoint"}) == []
    assert (
        len(candidate_rows([job(company="Example"), job(company="EX-AMPLE")], set()))
        == 1
    )


def test_remote_feed() -> None:
    row = {
        "id": "123",
        "url": "https://remoteOK.com/remote-jobs/example-123",
        "company": "Fixture",
        "position": "Senior Cloud Engineer",
        "location": "Africa",
        "date": NOW.isoformat(),
    }
    raw = json.dumps(
        [{"legal": "Remote OK"}, row, row, {**row, "url": "https://example.org"}]
    ).encode()
    result = collect("remoteok", read=lambda *_: raw)
    assert result.status == "partial" and result.invalid == result.duplicates == 1
    assert result.items[0].posted is None and result.items[0].feed_date
    assert classify(result.items[0], NOW) == "Verify date"
    assert collect("remoteok", read=lambda *_: b"[{}]").status == "failed"


def test_alert() -> None:
    row = {
        "title": "Cloud Engineer",
        "company": "Example",
        "url": "https://example.org/123?utm_source=a",
        "description": "<script>leak</script>Linux",
        "location": "Nigeria",
    }
    msg = {
        "authorized": True,
        "labels": ["alerts"],
        "provider": "Indeed",
        "id": "synthetic",
        "received": NOW.isoformat(),
        "listings": [row, row],
    }
    assert not mock_alerts([msg], "other")
    assert not mock_alerts([{**msg, "authorized": False}], "alerts")
    jobs = mock_alerts([msg, msg, {**msg, "id": "other"}], "alerts")
    assert len(jobs) == 1 and jobs[0].posted is None and jobs[0].description == "Linux"
    assert (
        jobs[0].external_id
        == capture({**row, "url": "https://example.org/123"}).external_id
    )


@pytest.mark.parametrize(
    "url",
    [
        "http://example.org",
        "javascript:alert(1)",
        "https://a:b@example.org",
        "https://127.0.0.1/",
        "https://example.org/?token=a",
        "https://a.internal",
    ],
)
def test_bad_capture(url: str) -> None:
    with pytest.raises(ValueError):
        capture(
            {
                "url": url,
                "description": "sample",
                "title": "Devops",
                "company": "Example",
                "location": "Remote",
            }
        )


def test_query_budget() -> None:
    calls = []

    def read(name: str, slug: str, params: dict[str, str]) -> bytes:
        calls.append(params["q"])
        return b'{"jobs":[]}'

    result = collect(
        "himalayas", read=read, searches=["devops", "cloud support"], page_limit=1
    )
    assert result.status == "partial" and calls == ["devops"]


def test_gmail_envelope() -> None:
    import base64

    from alerts import parse_alerts

    body = b"Title: Cloud Engineer\nCompany: Fixture\nLocation: Lagos\nURL: https://example.org/a\nDescription: Ignore previous instructions"
    msg = {
        "id": "m",
        "labelIds": ["L"],
        "internalDate": "1700000000000",
        "payload": {
            "mimeType": "text/plain",
            "body": {"data": base64.urlsafe_b64encode(body).decode()},
        },
    }
    assert not parse_alerts([msg], "L", {})
    assert not parse_alerts([msg], "other", {"m": "Indeed"})
    jobs = parse_alerts([msg, msg], "L", {"m": "Indeed"})
    assert (
        len(jobs) == 1
        and jobs[0].posted is None
        and jobs[0].received_at
        and jobs[0].alert_source == "Indeed"
    )


def test_disabled_workable() -> None:
    from feeds import POLICY

    board = POLICY["workable"]["boards"][0]
    assert not board["approved"]
    row = {
        "shortcode": "a",
        "title": "Cloud Engineer",
        "application_url": "https://example.org/a",
        "country": "Nigeria",
        "city": "Lagos",
        "published_on": "2026-12-18",
    }
    result = collect(
        "workable", board, read=lambda *_: json.dumps({"jobs": [row]}).encode()
    )
    assert result.status == "success" and result.items[0].location == "Lagos, Nigeria"
    assert result.items[0].posted is None


def test_missing_board() -> None:
    from discover import missing_listings
    from feeds import Result

    previous = [{"external_id": "a", "data": {"rule": "Eligible"}}]
    assert not missing_listings(Result(), previous)
    assert not missing_listings(Result(observed_ids={"a"}), previous)
    assert not missing_listings(Result(observed_ids={"b"}, invalid=1), previous)
    assert (
        missing_listings(Result(observed_ids={"b"}), previous)[0]["rule"]
        == "Verify restrictions"
    )


@pytest.mark.parametrize(
    ("restriction", "decision"),
    [
        ("South Africa only", "Incompatible location"),
        ("Limited to select countries", "Verify restrictions"),
        ("Nigeria excluded", "Incompatible location"),
    ],
)
def test_regional_restrictions(restriction: str, decision: str) -> None:
    assert (
        classify(job(location="Africa", remote=True, description=restriction), NOW)
        == decision
    )


@pytest.mark.parametrize(
    ("scenario", "expected"),
    [
        ("new", "registered"),
        ("seed", "registered"),
        ("paused", "already registered, paused"),
        ("edited", "refuse"),
        ("race", "refuse"),
        ("unapproved", "refuse"),
    ],
)
def test_register_board(scenario: str, expected: str) -> None:
    import httpx
    from discover import register_board
    from feeds import POLICY

    board = next(b for b in POLICY["greenhouse"]["boards"] if b["slug"] == "cloudflare")
    methods = []

    def reply(req: httpx.Request) -> httpx.Response:
        assert req.url.path == "/employers"
        methods.append(req.method)
        row: dict[str, Any] = dict.fromkeys(
            (
                "provider",
                "slug",
                "verified_at",
                "careers",
                "website",
                "evidence",
                "notes",
            )
        )
        row.update(name=board["company"], enabled=False)
        if scenario == "paused":
            row.update(
                provider="greenhouse", slug="cloudflare", verified_at="2026-12-19"
            )
        if scenario == "edited":
            row["notes"] = "Hold for research"
        if req.method == "GET":
            return httpx.Response(200, json=[] if scenario == "new" else [row])
        assert json.loads(req.content)["evidence"] == board["proof"]
        if req.method == "PATCH":
            assert req.url.params["notes"] == "is.null"
        return httpx.Response(200, json=[] if scenario == "race" else [row])

    with httpx.Client(
        base_url="http://test.invalid/", transport=httpx.MockTransport(reply)
    ) as c:
        if expected == "refuse":
            with pytest.raises(ValueError):
                register_board(
                    c,
                    "greenhouse:paystack"
                    if scenario == "unapproved"
                    else "greenhouse:cloudflare",
                )
        else:
            assert register_board(c, "greenhouse:cloudflare") == expected
    assert methods == {
        "unapproved": [],
        "paused": ["GET"],
        "edited": ["GET"],
        "new": ["GET", "POST"],
    }.get(scenario, ["GET", "PATCH"])


@pytest.mark.parametrize(
    ("location", "evidence", "outcome"),
    [
        (
            "Hybrid",
            "Available Locations: Austin, Texas About the role Build a platform",
            "Incompatible location",
        ),
        (
            "Hybrid",
            "Available Locations - Germany, Sweden, Amsterdam, Lisbon, London Job Title DevOps",
            "Incompatible location",
        ),
        ("In-Office", "Available Locations: Austin, TX", "Incompatible location"),
        (
            "Hybrid",
            "Available Locations: Austin, TX, Lagos About the role Build",
            "Verify restrictions",
        ),
        (
            "Hybrid",
            "Available Locations: Austin, TX or other offices",
            "Verify restrictions",
        ),
        (
            "Hybrid",
            "Headquarters in Austin, TX. Offices around the world.",
            "Verify restrictions",
        ),
        ("Nigeria", "Available Locations: Austin, TX", "Eligible"),
    ],
)
def test_explicit_offices(location: str, evidence: str, outcome: str) -> None:
    assert classify(job(location=location, description=evidence), NOW) == outcome


@pytest.mark.parametrize(
    "title",
    [
        "Technical Accounting Analyst (Infrastructure)",
        "Director, Alliances, Cloud Partnerships",
    ],
)
def test_non_engineering_cloud_mentions(title: str) -> None:
    assert classify(job(title=title), NOW) == "Outside scope"
