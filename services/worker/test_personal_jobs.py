import json
from unittest.mock import patch

import httpx
import pytest
from personal_jobs import preview, read_posting, save
from profile_cli import run_matches


def test_public_preview_and_budget(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CAREEROPS_TEST_STACK", raising=False)
    runs: list[str] = []

    def handle(req: httpx.Request) -> httpx.Response:
        name = req.url.path.split("/")[-1]
        if name == "source_runs":
            runs.append(json.loads(req.content)["outcome"])
            return httpx.Response(200, json=[{"id": "run"}])
        if name == "source_health" and runs:
            return httpx.Response(
                200,
                json=[
                    {
                        "started_at": "2020-01-01T00:00:00Z",
                        "retry_at": "2099-01-01T00:00:00Z",
                    }
                ],
            )
        return httpx.Response(200, json=[{"hours": 6}] if name == "employers" else [])

    data = {
        "id": 123,
        "title": "Support",
        "absolute_url": "https://example.org/123",
        "location": {"name": "Lagos"},
        "content": "<p>Linux required.</p><script>untrusted</script>",
        "updated_at": "2026-12-20",
    }
    with (
        httpx.Client(
            base_url="http://localhost", transport=httpx.MockTransport(handle)
        ) as client,
        patch(
            "personal_jobs.request", return_value=json.dumps(data).encode()
        ) as request,
    ):
        url = "https://job-boards.greenhouse.io/alpaca/jobs/123?utm_medium=test"
        for invalid in [
            "https://localhost/admin",
            url.replace("alpaca", "not-approved"),
            url.replace(".io/", ".io.example.org/"),
        ]:
            assert preview(client, invalid) == {}
        request.assert_not_called()
        result = preview(client, url)
        assert result["description"] == "Linux required."
        assert result["posted"] == ""
        assert preview(client, url) == {}
        request.assert_called_once_with("greenhouse", "alpaca", {}, posting="123")
        assert runs == ["running", "success"]


def test_lever_requirements() -> None:
    data = {
        "id": "abc",
        "text": "Support",
        "hostedUrl": "https://example.org/abc",
        "categories": {},
        "descriptionPlain": "Support role.",
        "lists": [{"content": "<li>Linux required</li>"}],
        "workplaceType": "remote",
    }
    with patch("personal_jobs.request", return_value=json.dumps(data).encode()):
        assert read_posting("lever", "fixture", "wrong", "Company") == {}
        result = read_posting("lever", "fixture", "abc", "Company")
        assert result["arrangement"] == "Remote"
        assert "Linux required" in result["description"]


def test_local_verified_only() -> None:
    def handle(req: httpx.Request) -> httpx.Response:
        if req.method == "GET":
            assert req.url.path.endswith("/personal_jobs")
            return httpx.Response(
                200,
                json=[
                    {
                        "id": "job",
                        "sources": [{"source": "manual"}],
                        "revision": "v",
                        "rubric": None,
                        "current_data": {
                            "description": "Required skills: Linux and Terraform."
                        },
                    }
                ],
            )
        report = json.loads(req.content)["report"]
        assert 1 <= report["score"] <= 100
        assert [r["fact_ids"] for r in report["rows"] if r["credit"]] == [["linux"]]
        assert any(not r["credit"] for r in report["rows"])
        return httpx.Response(201)

    facts = [
        {
            "id": term.lower(),
            "text": term,
            "line": 1,
            "kind": "skill",
            "context": "employment",
            "verified": True,
            "status": status,
        }
        for term, status in [("Linux", "confirmed"), ("Terraform", "disputed")]
    ]
    with httpx.Client(
        base_url="http://localhost", transport=httpx.MockTransport(handle)
    ) as client:
        assert (
            run_matches(
                client, {"id": "profile", "facts": facts}, False, personal="job"
            )["ranked"]
            == 1
        )


@pytest.mark.parametrize("key", ["title", "company", "description", "url"])
def test_required_fields(key: str) -> None:
    fields = {
        "operation": "capture",
        "title": "Support",
        "company": "Employer",
        "description": "Support clients",
        "url": "https://example.org/job",
    }
    fields[key] = " "
    with (
        httpx.Client(
            transport=httpx.MockTransport(lambda req: pytest.fail("Unexpected request"))
        ) as client,
        pytest.raises(ValueError),
    ):
        save(client, fields, {})
