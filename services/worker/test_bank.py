from copy import deepcopy
from typing import Any

import pytest
from bank import change
from career import Fact
from intelligence import queries
from matching import Requirement, evidence
from packets import prepare
from test_packets import sample


def save(profile: dict[str, Any], **payload: Any) -> dict[str, Any]:
    facts, prefs = change(profile, payload)
    return {**profile, "facts": [f.model_dump() for f in facts], "preferences": prefs}


def add(profile: dict[str, Any], text: str, **kwargs: Any) -> dict[str, Any]:
    return save(profile, op="edit", entry={"text": text, "section": "skills", **kwargs})


def decision(
    f: dict[str, Any], status: str = "confirmed", context: str = "skills"
) -> dict[str, str]:
    return {"id": f["id"], "status": status, "context": context}


def decide(profile: dict[str, Any], *changes: dict[str, str]) -> dict[str, Any]:
    return save(profile, op="decide", decisions=list(changes))


def test_append_partial_and_correct() -> None:
    p, _ = sample()
    before = deepcopy(p)
    p2 = add(
        p,
        "Kubernetes",
        canonical="Kubernetes",
        aliases="k8s",
        category="Platforms",
        proficiency="Guided lab",
    )
    assert p == before
    f = p2["facts"][-1]
    assert f["line"] == 0 and not f["verified"]
    assert p2["facts"][:-1] == p["facts"]
    with pytest.raises(ValueError):
        decide(p2, decision(f, context="employment"))
    p3 = decide(p2, decision(f, context="lab"))
    assert p3["facts"][-1]["verified"] and p3["facts"][-1]["reviewed"]
    assert p3["facts"][0]["verified"]
    p4 = save(
        p3,
        op="edit",
        id=f["id"],
        entry={"section": "skills", "text": "Kubernetes coursework"},
    )
    edited = p4["facts"][-1]
    assert edited["id"] == f["id"] and not edited["verified"] and edited["modified"]
    assert p3["facts"][-1]["text"] == "Kubernetes"


@pytest.mark.parametrize("status", ["unsupported", "disputed", "rejected"])
def test_held_claim_cannot_leak(status: str) -> None:
    p, job = sample()
    item = p["facts"][2]
    updated = decide(p, decision(item, status))
    assert updated["facts"][2]["status"] == status
    with pytest.raises(ValueError):
        decide(updated, decision(item))
    updated["facts"][2]["verified"] = True  # contradictory legacy flag must fail closed
    content = prepare(updated, job)
    assert "Docker" not in content["letter"]
    assert all(line["id"] != item["id"] for line in content["lines"])
    assert not any("docker" in x.lower() for x in queries(updated["facts"], {}, []))


def test_conflicting_and_duplicate_claims() -> None:
    p, _ = sample()
    with pytest.raises(ValueError):
        add(p, "  dOCker  ")
    linux = p["facts"][3]
    new = add(p, "Linux administration", canonical="Linux", proficiency="Theory")
    with pytest.raises(ValueError):
        decide(new, decision(new["facts"][-1]))
    held = add(p, "Incompatible assertion", conflicts=[linux["id"]])
    assert held["facts"][3]["status"] == "disputed" and not held["facts"][3]["verified"]
    with pytest.raises(ValueError):
        decide(held, decision(held["facts"][-1]))
    with pytest.raises(ValueError):
        add(p, "Tool", related=["missing"])


def test_project_evidence_and_bulk() -> None:
    p, _ = sample()
    project = add(
        p,
        "Local project",
        section="projects",
        project="Demo",
        source="GitHub",
        urls="https://github.com/example/demo",
        contribution="Configured tests",
        technologies="Terraform",
    )
    proof = project["facts"][-1]
    skill = add(
        project,
        "Kubernetes",
        related=[proof["id"]],
        proficiency="Advanced demonstrated",
    )
    claim = skill["facts"][-1]
    with pytest.raises(ValueError):
        decide(skill, decision(claim))
    approved = decide(skill, decision(proof, context="project"), decision(claim))
    assert all(f["verified"] for f in approved["facts"][-2:])
    assert not any("terraform" in x.lower() for x in queries(approved["facts"], {}, []))
    held = decide(approved, decision(proof, "unsupported"))
    assert not held["facts"][-1]["verified"]
    for url in [
        "http://127.0.0.1/",
        "javascript:alert(1)",
        "https://example.org/?token=private",
    ]:
        with pytest.raises(ValueError):
            add(p, "Demo", urls=url)


def test_prefs_are_separate_from_evidence() -> None:
    p, _ = sample()
    saved = save(p, op="preferences", preferences={"roles": "DevOps"})
    assert (
        saved["preferences"]["days"] == 14
        and saved["preferences"]["excludeInternships"]
    )
    assert saved["facts"] == p["facts"]
    with pytest.raises(ValueError):
        save(p, op="preferences", preferences={"days": 11})
    with pytest.raises(ValueError):
        save(p, op="preferences", preferences={"excludeInternships": False})
    with pytest.raises(ValueError):
        add(p, "Cloud", verified=True)


def test_practice_not_employment_or_advanced() -> None:
    profile, _ = sample()
    edited = add(profile, "Kubernetes", proficiency="Foundational practice")
    accepted = decide(edited, decision(edited["facts"][-1]))
    fact = Fact.model_validate(accepted["facts"][-1])
    required = Requirement(
        term="Kubernetes",
        quote="Kubernetes required",
        category="required",
        mandatory=True,
    )
    assert evidence(fact, required) == 0.5
    assert evidence(fact, required.model_copy(update={"category": "experience"})) == 0


def test_conflict_reopens_dependents() -> None:
    p, _ = sample()
    target = p["facts"][3]
    new = add(p, "Synthetic evidence", related=[target["id"]])
    approved = decide(new, decision(new["facts"][-1]))
    linked = add(approved, "Conflicting record", conflicts=[target["id"]])
    assert linked["facts"][-2]["status"] == "unconfirmed"
    with pytest.raises(ValueError):
        decide(linked, decision(linked["facts"][-2]))
