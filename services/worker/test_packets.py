from io import BytesIO
from typing import Any

import httpx
import pytest
from career import draft, review
from documents import Blocks, check, render
from packets import TEMPLATE, approve, prepare, save
from pypdf import PdfReader


def sample() -> tuple[dict[str, Any], dict[str, Any]]:
    facts = draft(
        b"Ada Example\nada@example.org\nDocker\nLinux\nI built a Linux lab in 2025.\nEngineer at Example 2023\nCourse certificate\nUnconfirmed",
        "txt",
    )
    contexts = [
        "name",
        "contact",
        "skills",
        "skills",
        "lab",
        "employment",
        "certification",
    ]
    facts = review(facts, {f.id: c for f, c in zip(facts, contexts, strict=False)})
    profile = {"id": "example", "facts": [f.model_dump() for f in facts]}
    job = {
        "id": "job",
        "profile_id": "example",
        "decision": "Eligible",
        "score": 80,
        "revision": "version",
        "rubric": "v1",
        "report": {
            "rows": [{"fact_ids": [facts[3].id, facts[4].id]}],
            "mandatory_gaps": [],
        },
        "current_data": {"title": "Cloud engineer", "company": "Example Systems"},
    }
    return profile, job


def proposal(job: dict[str, Any], content: dict[str, Any]) -> dict[str, Any]:
    return {
        **job,
        "job_id": job["id"],
        "state": "draft",
        "template": TEMPLATE,
        "content": content,
    }


@pytest.mark.parametrize(
    ("index", "claim"),
    [
        (3, "Linux and Kubernetes"),
        (4, "Built a Linux lab in 2024."),
        (4, "Managed 200 production nodes."),
        (4, "5 years of professional Linux experience."),
        (5, "Director at Example 2023"),
        (5, "Engineer at Other 2023"),
        (6, "AWS Certified Solutions Architect"),
    ],
)
def test_unsupported(index: int, claim: str) -> None:
    profile, job = sample()
    edits = {f["id"]: f["text"] for f in profile["facts"] if f["verified"]}
    edits[profile["facts"][index]["id"]] = claim
    content = prepare(profile, job, edits)
    assert any("Unsupported" in p for p in content["problems"])
    with pytest.raises(ValueError):
        approve(profile, job, proposal(job, content), True)


def test_review() -> None:
    profile, job = sample()
    edits = {f["id"]: f["text"] for f in profile["facts"] if f["verified"]}
    lab = profile["facts"][4]["id"]
    edits[lab] = "Built a Linux lab in 2025."
    content = prepare(profile, job, edits, [lab])
    assert content["answers"][0]["id"] == lab and content["blocks"][3][1] == "Linux"
    assert "Labs and practice" in content["letter"]
    assert "Unconfirmed" not in str(content)
    packet = proposal(job, content)
    assert approve(profile, job, packet, True) == content
    with pytest.raises(ValueError):
        approve(profile, job, packet, False)
    with pytest.raises(ValueError):
        approve(profile, {**job, "revision": "changed"}, packet, True)
    content["lines"][4]["context"] = "employment"
    with pytest.raises(ValueError):
        approve(profile, job, packet, True)
    with pytest.raises(ValueError):
        prepare(profile, job, {profile["facts"][-1]["id"]: "Unconfirmed"})
    job["report"]["mandatory_gaps"] = ["Docker"]
    assert prepare(profile, job)["problems"]
    with pytest.raises(ValueError):
        prepare(profile, {**job, "decision": "Closed"})


def test_files() -> None:
    profile, job = sample()
    blocks: Blocks = prepare(profile, job)["blocks"]
    blocks.extend(
        ("line", f"Project {i} — CI/CD & Linux <testing> · 98% availability, café.")
        for i in range(110)
    )
    files = render(blocks)
    assert len(PdfReader(BytesIO(files["pdf"])).pages) >= 2
    with pytest.raises(ValueError):
        check(blocks[:-1], files)
    with pytest.raises(ValueError):
        render(blocks[1:])
    with pytest.raises(ValueError):
        render([*blocks, ("line", "hidden\u200bkeyword")])


def test_partial_storage_failure() -> None:
    profile, job = sample()
    calls = []

    def respond(req: httpx.Request) -> httpx.Response:
        calls.append(req.url.path)
        return httpx.Response(503 if req.url.path.endswith("docx") else 200)

    with (
        httpx.Client(
            base_url="http://local.invalid", transport=httpx.MockTransport(respond)
        ) as client,
        pytest.raises(httpx.HTTPStatusError),
    ):
        save(client, "owner", job, prepare(profile, job), automatic=True)
    assert len(calls) == 2 and all("career-packets" in p for p in calls)


def test_automatic_limit(monkeypatch: pytest.MonkeyPatch) -> None:
    import packets

    profile, job = sample()
    profile["owner_id"] = "synthetic"
    generated = []

    def capture(
        client: httpx.Client,
        owner: str,
        record: dict[str, Any],
        content: dict[str, Any],
        automatic: bool,
    ) -> None:
        assert automatic and not content["problems"]
        generated.append(record["id"])

    monkeypatch.setattr(packets, "save", capture)

    def respond(req: httpx.Request) -> httpx.Response:
        if req.url.path.endswith("ranked_discovery"):
            assert req.url.params["score"] == "gte.75"
            return httpx.Response(200, json=[{**job, "id": str(i)} for i in range(12)])
        return httpx.Response(
            200, json=[{"id": "existing"}] if "automatic" in req.url.params else []
        )

    with httpx.Client(
        base_url="http://local.invalid", transport=httpx.MockTransport(respond)
    ) as client:
        assert packets.automatic_packets(client, profile) == 9
    assert len(generated) == 9


def test_omitting_necessary_evidence() -> None:
    profile, job = sample()
    job["report"]["rows"][0].update({"mandatory": True, "term": "Linux"})
    edits = {f["id"]: f["text"] for f in profile["facts"][:3]}
    assert (
        "Missing required evidence: Linux" in prepare(profile, job, edits)["problems"]
    )
