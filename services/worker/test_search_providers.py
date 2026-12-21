import json
import secrets
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
import pytest
import search_providers as providers
from discover import observation, store
from feeds import POLICY
from listings import classify

NOW = datetime(2026, 12, 21, 12, tzinfo=UTC)
URL = "https://example.org/openings/one"
JOOBLE = {
    "id": 7,
    "title": "Cloud Engineer",
    "location": "Lagos",
    "company": "Example",
    "link": URL,
    "salary": "Negotiable",
    "source": "Example board",
    "type": "Full-time",
    "snippet": "<b>Maintain</b> Linux servers.",
    "updated": "2026-12-21T00:00:00Z",
}
GOOGLE = {
    "job_id": "one",
    "title": "Cloud Engineer",
    "company_name": "Example",
    "location": "Lagos",
    "via": "Example board",
    "share_link": "https://example.org/share",
    "description": "Maintain Linux servers.",
    "detected_extensions": {"posted_at": "2 days ago", "schedule_type": "Full-time"},
    "apply_options": [
        {"title": "Direct", "link": URL},
        {"title": "Board", "link": "https://example.org/b"},
    ],
}
FREE = {"plan_monthly_price": 0, "plan_searches_left": 10, "total_searches_left": 10}


@pytest.fixture(autouse=True)
def isolated(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(providers, "PRIVATE", tmp_path)
    monkeypatch.setenv("CAREEROPS_TEST_STACK", "1")
    for source in ("jooble", "serpapi"):
        monkeypatch.setenv(source.upper() + "_API_KEY", secrets.token_hex(24))


def test_jooble(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(POLICY["jooble"], "queries_per_run", 2)
    pages = []

    def reply(req: httpx.Request) -> httpx.Response:
        assert req.method == "POST" and req.url.host == "ng.jooble.org"
        assert req.url.path.startswith("/api/")
        data = json.loads(req.content)
        assert (
            data["location"] == "Nigeria"
            and data["keywords"] in POLICY["jooble"]["queries"]
        )
        pages.append(data["page"])
        return httpx.Response(200, json={"totalCount": 11, "jobs": [JOOBLE]})

    out = providers.search("jooble", 4, httpx.MockTransport(reply))
    assert out.status == "success" and pages == [1, 1, 2, 2]
    assert len(out.items) == 1 and out.duplicates == 3
    j = out.items[0]
    details = j.provider_details or {}
    assert details["queries"] == providers.rotation(
        "jooble", datetime.now(UTC).date().toordinal()
    )
    assert details["salary"] == "Negotiable" and details["source"] == "Example board"
    assert details["snippet"] == "Maintain Linux servers." and not j.description
    assert j.updated == JOOBLE["updated"] and j.external_id == "7" and j.url == URL
    assert classify(j, NOW) == "Verify date" and observation(j)["early"] is None


def test_serpapi(monkeypatch: pytest.MonkeyPatch) -> None:
    policy = POLICY["serpapi"]
    for field in ("pages", "daily_requests"):
        monkeypatch.setitem(policy, field, 4)
    calls = []

    def reply(req: httpx.Request) -> httpx.Response:
        assert req.url.host == "serpapi.com" and req.method == "GET"
        if req.url.path == "/account.json":
            return httpx.Response(200, json=FREE)
        p = req.url.params
        assert (
            req.url.path == "/search.json"
            and p["engine"] == "google_jobs"
            and p["gl"] == "ng"
            and p["hl"] == "en"
        )
        calls.append((p["q"], p.get("location"), p.get("next_page_token")))
        body: dict[str, Any] = {"jobs_results": [GOOGLE]}
        if len(calls) == 1:
            body["serpapi_pagination"] = {
                "next_page_token": "second",
                "next": "https://example.invalid",
            }
        return httpx.Response(200, json=body)

    out = providers.search("serpapi", 3, httpx.MockTransport(reply))
    assert out.status == "success" and out.duplicates == 2
    nigeria, remote = providers.rotation(
        "serpapi", datetime.now(UTC).date().toordinal()
    )
    assert calls == [
        (nigeria, "Nigeria", None),
        (remote, None, None),
        (nigeria, "Nigeria", "second"),
    ]
    j = out.items[0]
    details = j.provider_details or {}
    assert (
        j.external_id == "one"
        and j.url == URL
        and j.description == GOOGLE["description"]
    )
    assert (
        details["source"] == GOOGLE["via"]
        and details["apply_options"] == GOOGLE["apply_options"]
    )
    assert (
        details["detected_extensions"] == GOOGLE["detected_extensions"]
        and j.posted is None
    )
    other = providers.normalize("jooble", JOOBLE, "Cloud")
    for field in ("canonical", "identity"):
        assert observation(j)[field] == observation(other)[field]
    assert j.capture_source != other.capture_source


@pytest.mark.parametrize("source", ["jooble", "serpapi"])
def test_missing_configuration(source: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(source.upper() + "_API_KEY")
    monkeypatch.delenv("CAREEROPS_TEST_STACK")
    updates = []

    def reply(req: httpx.Request) -> httpx.Response:
        if req.method == "PATCH":
            updates.append(json.loads(req.content))
        return httpx.Response(200, json=[] if req.method == "GET" else [{"id": "run"}])

    with httpx.Client(
        base_url="https://example.invalid", transport=httpx.MockTransport(reply)
    ) as db:
        assert not store(db, source, {})
    assert (
        updates[0]["outcome"] == "failed"
        and "Configuration needed" in updates[0]["detail"]
    )


@pytest.mark.parametrize("source", ["jooble", "serpapi"])
@pytest.mark.parametrize(
    "failure",
    [
        "timeout",
        "connection",
        "401",
        "403",
        "429",
        "500",
        "json",
        "quota",
        "schema",
        "zero",
    ],
)
def test_errors(source: str, failure: str, caplog: pytest.LogCaptureFixture) -> None:
    def reply(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/account.json":
            return httpx.Response(200, json=FREE)
        if failure == "timeout":
            raise httpx.ReadTimeout(str(req.url))
        if failure == "connection":
            raise httpx.ConnectError(str(req.url))
        if failure.isdigit():
            return httpx.Response(int(failure), text=str(req.url))
        if failure == "json":
            return httpx.Response(200, text="invalid")
        if failure == "quota":
            return httpx.Response(200, json={"error": str(req.url)})
        return httpx.Response(
            200, json={} if failure == "schema" else {"jobs": [], "jobs_results": []}
        )

    result = providers.search(
        source, POLICY[source]["pages"], httpx.MockTransport(reply)
    )
    assert result.status == ("success" if failure == "zero" else "failed")
    assert providers.credential(source) not in repr(result) + caplog.text
    assert "https://" not in result.problem


@pytest.mark.parametrize(
    ("fields", "expected"),
    [
        ({}, "Eligible"),
        ({"type": "Internship"}, "Internship"),
        ({"snippet": "This role is an internship."}, "Internship"),
        ({"location": "Remote"}, "Verify location"),
        (
            {"location": "Remote", "snippet": "US residents only"},
            "Incompatible location",
        ),
        ({"datePosted": "2026-11-01"}, "Expired"),
        ({"original_published_at": "2026-11-01"}, "Verify date"),
    ],
)
def test_gates(fields: dict[str, str], expected: str) -> None:
    j = providers.normalize(
        "jooble", {**JOOBLE, "datePosted": "2026-12-18", **fields}, "Cloud"
    )
    assert classify(j, NOW) == expected


def test_persistent_cap(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(POLICY["jooble"], "daily_requests", 1)
    calls = []

    def reply(req: httpx.Request) -> httpx.Response:
        calls.append(req.method)
        return httpx.Response(200, json={"jobs": [JOOBLE], "totalCount": 100})

    for status in ("partial", "failed"):
        assert (
            providers.search("jooble", 4, httpx.MockTransport(reply)).status == status
        )
    assert len(calls) == 1


@pytest.mark.parametrize(
    ("info", "count"),
    [
        ({}, 0),
        ({"plan_monthly_price": 5}, 0),
        ({"plan_searches_left": 1}, 0),
        ({"total_searches_left": 2}, 1),
    ],
)
def test_quota(info: dict[str, int], count: int) -> None:
    calls = []

    def reply(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/account.json":
            return httpx.Response(200, json={**FREE, **info} if info else {})
        calls.append(req.method)
        return httpx.Response(200, json={"jobs_results": []})

    out = providers.search("serpapi", 2, httpx.MockTransport(reply))
    assert len(calls) == count and out.status == ("partial" if count else "failed")


def test_serpapi_daily_cap_includes_account(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(POLICY["serpapi"], "daily_requests", 2)
    calls = []

    def reply(req: httpx.Request) -> httpx.Response:
        calls.append(req.url.path)
        if req.url.path == "/account.json":
            return httpx.Response(200, json=FREE)
        return httpx.Response(
            200,
            json={
                "jobs_results": [GOOGLE],
                "serpapi_pagination": {"next_page_token": "next"},
            },
        )

    result = providers.search("serpapi", 4, httpx.MockTransport(reply))
    assert result.status == "failed" and len(result.items) == 1
    assert calls == ["/account.json", "/search.json"]


@pytest.mark.parametrize("source", ["jooble", "serpapi"])
def test_explicit_only_and_secret_echo(source: str) -> None:
    assert POLICY[source]["explicit_only"] is True
    assert providers.search(source, 1).status == "failed"

    def reply(req: httpx.Request) -> httpx.Response:
        if req.url.path == "/account.json":
            return httpx.Response(200, json=FREE)
        row = {**JOOBLE, **GOOGLE, "title": str(req.url)}
        return httpx.Response(200, json={"jobs": [row], "jobs_results": [row]})

    result = providers.search(source, 1, httpx.MockTransport(reply))
    assert result.status == "failed" and not result.items and result.invalid == 1
    assert providers.credential(source) not in repr(result)


def test_serpapi_remote_is_not_geography() -> None:
    row = {
        **GOOGLE,
        "location": "Remote",
        "detected_extensions": {
            "work_from_home": True,
            "posted_at": "2026-12-20T12:00:00Z",
        },
    }
    item = providers.normalize("serpapi", row, "remote Cloud Engineer worldwide")
    assert classify(item, NOW) == "Verify location"
    item.description = "Open to remote applicants from Nigeria."
    assert classify(item, NOW) == "Eligible"


def test_explicit_page_limit() -> None:
    def reply(req: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"jobs": [JOOBLE], "totalCount": 50})

    out = providers.search("jooble", 1, httpx.MockTransport(reply))
    assert out.pages == 1 and out.status == "partial" and len(out.items) == 1


def test_jooble_rotates_distinct_first_pages() -> None:
    seen = []

    def reply(req: httpx.Request) -> httpx.Response:
        body = json.loads(req.content)
        seen.append((body["keywords"], body["page"]))
        return httpx.Response(200, json={"jobs": [JOOBLE], "totalCount": 45})

    result = providers.search("jooble", 4, httpx.MockTransport(reply))
    assert len(set(seen)) == 4 and all(page == 1 for _, page in seen)
    assert result.duplicates == 3 and len(result.items) == 1
