from collections import Counter

from keywords import overlap, terms
from original import original
from packets import prepare


def test_compare() -> None:
    known = terms(
        "Azure, Linux, PostgreSQL\nNo experience with AWS\nhttps://example.org/docker",
        True,
    )
    assert overlap(known, "Azure Linux Postgres AWS k8s k8s") == {
        "coverage": 60,
        "present": ["Azure", "Linux", "PostgreSQL"],
        "missing": ["AWS", "Kubernetes"],
    }
    assert overlap(known, "Linux")["coverage"] is None
    assert not terms("JavaScript") & {"Java"}
    assert not terms("continuous integration") & {"CI/CD"}


def test_preserve() -> None:
    data = b"Example Name\nada@example.org\nTECHNICAL SKILLS\nTools: Git\nCloud: Azure\nPROFESSIONAL EXPERIENCE\nEmployer | Engineer\n- Used Linux\nfor servers.\n- Managed Azure deployments.\nPROJECTS\nExample | Student\n- Azure project."
    facts = original(data, "txt")
    assert not any(f.verified for f in facts)
    assert facts[-1].context == "project"
    for f in facts:
        f.verified = True
        f.status = "confirmed"
    job = {
        "decision": "Eligible",
        "score": 80,
        "profile_id": "p",
        "current_data": {
            "title": "Engineer",
            "company": "Test",
            "description": "Azure Kubernetes",
        },
        "report": {"mandatory_gaps": [], "rows": [{"fact_ids": [facts[4].id]}]},
    }
    profile = {"id": "p", "facts": [f.model_dump() for f in facts]}
    content = prepare(profile, job)
    lines = [s for _, s in content["blocks"]]
    assert not content["problems"]
    assert Counter(lines) == Counter(f.text for f in facts)
    assert lines[3] == "Cloud: Azure"
    assert lines[7:9] == ["- Managed Azure deployments.", "- Used Linux for servers."]
    assert lines[-1] == "- Azure project."
    edits = {f.id: f.text for f in facts}
    edits[facts[4].id] += ", Kubernetes"
    assert prepare(profile, job, edits)["problems"]
