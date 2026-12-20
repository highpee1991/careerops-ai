import base64
from typing import Any

import httpx
import pytest
from alerts import clean_job_url
from feeds import Failure, collect, convert, parse
from gmail_reader import LABEL, read_label
from listings import classify, gate
from test_discovery import NOW, job


@pytest.mark.parametrize(
    ("provider", "url", "expected"),
    [
        (
            "LinkedIn",
            "https://www.linkedin.com/comm/jobs/view/23456?tracking=a",
            "/jobs/view/23456",
        ),
        (
            "Indeed",
            "https://ng.indeed.com/viewjob?jk=12345&tracking=x",
            "/viewjob?jk=12345",
        ),
        ("MyJobMag", "https://www.myjobmag.com/job/cloud?tracking=x", "/job/cloud"),
        (
            "Jobberman",
            "https://www.jobberman.com/listings/devops-role?tracking=x",
            "/listings/devops-role",
        ),
    ],
)
def test_provider_link(provider: str, url: str, expected: str) -> None:
    assert clean_job_url(provider, url).endswith(expected)
    with pytest.raises(ValueError):
        clean_job_url(provider, "https://unrelated.example.org/redirect")


def test_gmail_scope() -> None:
    requests = []

    def handler(req: httpx.Request) -> httpx.Response:
        assert req.method == "GET"
        requests.append(req)
        if "/labels/" in req.url.path:
            return httpx.Response(200, json={"id": "Label_1", "name": LABEL})
        if req.url.path.endswith("/messages"):
            assert req.url.params["labelIds"] == "Label_1"
            return httpx.Response(
                200, json={"messages": [{"id": i} for i in ["aa", "bb", "cc", "dd"]]}
            )
        mid = req.url.path.split("/")[-1]
        data: dict[str, Any] = {
            "id": mid,
            "labelIds": ["Label_1"],
            "sizeEstimate": 2048,
        }
        if req.url.params["format"] == "metadata":
            if mid == "bb":
                data["labelIds"] = []
            sender = "nobody@example.org" if mid == "cc" else "fixture@indeed.com"
            data["payload"] = {"headers": [{"name": "From", "value": sender}]}
        else:
            assert mid in ("aa", "dd")
            data["internalDate"] = "1700000000000"
            body = b"Job Title: Cloud Engineer\nEmployer: Synthetic\nLocation: Nigeria\nhttps://ng.indeed.com/viewjob?jk=12345\nPosted: 2026-12-18\nSummary: synthetic private text"
            data["payload"] = {
                "mimeType": "multipart/alternative",
                "parts": [
                    {"mimeType": "text/plain", "filename": "skip.txt"},
                    {
                        "mimeType": "text/plain",
                        "body": {"data": base64.urlsafe_b64encode(body).decode()},
                    },
                ],
            }
        return httpx.Response(200, json=data)

    with httpx.Client(
        base_url="https://example.org/", transport=httpx.MockTransport(handler)
    ) as client:
        with pytest.raises(ValueError):
            read_label(client, "INBOX", {"fixture@indeed.com": "Indeed"})
        assert not requests
        jobs = read_label(client, "Label_1", {"fixture@indeed.com": "Indeed"})
    assert (
        len(jobs) == 1 and jobs[0].alert_source == "Indeed" and jobs[0].posted is None
    )
    assert jobs[0].received_at and jobs[0].message_hash
    assert "synthetic private text" not in jobs[0].description
    assert classify(jobs[0], NOW) == "Verify date"


def test_paystack_rss() -> None:
    raw = b"<rss><channel><item><title>Senior Platform Security Engineer</title><guid>fake</guid><link>https://careers.paystack.com/jobs/123-test</link><pubDate>Fri, 18 Dec 2026 03:00:00 GMT</pubDate><locations><location>Accra</location><location>Lagos, Nigeria</location></locations></item></channel></rss>"
    r = collect(
        "teamtailor", {"company": "Paystack", "slug": "paystack"}, read=lambda *_: raw
    )
    assert r.status == "success" and classify(r.items[0], NOW) == "Eligible"
    assert (
        collect(
            "teamtailor",
            read=lambda *_: raw.replace(b"careers.paystack.com", b"example.org"),
        ).status
        == "failed"
    )
    with pytest.raises(Failure):
        parse("teamtailor", b"<!DOCTYPE x><rss/>")


@pytest.mark.parametrize(
    ("zones", "outcome"),
    [
        ([0, 1, 2], "Eligible"),
        ([0, 2], "Verify restrictions"),
        ([True], "Verify restrictions"),
    ],
)
def test_zone_evidence(zones: list[int], outcome: str) -> None:
    item = convert(
        "himalayas",
        {
            "locationRestrictions": ["Nigeria"],
            "timezoneRestrictions": zones,
            "guid": "demo",
            "title": "Senior DevOps Engineer",
            "companyName": "Example",
            "applicationLink": "https://example.org/a",
            "description": "Linux",
        },
    )
    assert item.timezone_evidence and gate(item) == outcome
    assert (
        gate(item.model_copy(update={"description": "US only"}))
        == "Incompatible location"
    )


def test_expiry_precedence() -> None:
    assert classify(job(location="Canada", posted="2026-01-01"), NOW) == "Expired"
    assert (
        gate(job(arrangement="Hybrid", remote=True, location="Worldwide")) != "Eligible"
    )


@pytest.mark.parametrize(
    "title",
    [
        "Senior Platform Security Engineer",
        "Linux Administrator",
        "Azure Administrator",
        "CloudOps Engineer",
        "DevOp's Engineer",
    ],
)
def test_alias(title: str) -> None:
    assert gate(job(title=title)) == "Eligible"


def test_ashby_nullable_remote_and_hybrid() -> None:
    row: dict[str, Any] = {
        "id": "abc",
        "title": "Cloud Engineer",
        "location": "Worldwide",
        "jobUrl": "https://example.org/jobs/1",
        "isRemote": None,
        "descriptionPlain": "Linux administration",
        "employmentType": None,
    }
    assert not convert("ashby", row, "Example").remote
    row.update(workplaceType="Hybrid", isRemote=True)
    assert gate(convert("ashby", row, "Example")) != "Eligible"
    row.update(workplaceType="Remote", isRemote=None)
    assert convert("ashby", row, "Example").remote
    row.update(isRemote="maybe")
    with pytest.raises(ValueError):
        convert("ashby", row, "Example")


def test_registry_server_cap() -> None:
    from discover import read_registry

    def handler(request: httpx.Request) -> httpx.Response:
        offset = int(request.url.params["offset"])
        return httpx.Response(
            200, json=[{"i": i} for i in range(offset, min(128, offset + 100))]
        )

    with httpx.Client(
        base_url="https://example.org", transport=httpx.MockTransport(handler)
    ) as client:
        assert [r["i"] for r in read_registry(client)] == list(range(128))
