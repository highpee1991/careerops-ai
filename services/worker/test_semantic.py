import json
from pathlib import Path

import httpx
import pytest
import semantic as s
from bank import change
from semantic_smoke import fixture
from structured_ai import Completion, StructuredProvider


def test_two_pages() -> None:
    raw = fixture()
    rows = s.reconstruct(raw)
    assert len(rows) == 11
    assert [r["context"] for r in rows[5:8]] == ["project", "project", "lab"]
    assert rows[6]["text"] == "Built a dashboard using Python and SQLite."
    assert "Python" not in json.dumps(s.outline(rows))
    assert "example.invalid" not in json.dumps(s.outline(rows))
    assert not any(f["verified"] for f in raw)
    current = {"facts": raw}
    with pytest.raises(ValueError):
        s.approve(current, {"claims": [dict(rows[6], context="employment")]})
    approved, _ = s.approve(current, {"claims": rows})
    assert sum(f.verified for f in approved) == 11
    primary = next(f for f in approved if f.id == rows[6]["id"])
    assert [p["id"] for p in primary.details["fragments"]] == rows[6]["ids"]
    edited, _ = change(
        {"facts": [f.model_dump() for f in approved]},
        {
            "op": "edit",
            "id": primary.id,
            "entry": {
                "section": "projects",
                "text": "Revised project",
                "context": "project",
            },
        },
    )
    revised = next(f for f in edited if f.id == primary.id)
    assert (
        not revised.verified
        and revised.details["fragments"] == primary.details["fragments"]
    )
    assert sum(f.verified for f in edited) == 10
    assert not any(f["verified"] for f in raw)


def test_invalid_and_held() -> None:
    raw = fixture()
    raw[0]["status"] = "disputed"
    rows = s.reconstruct(raw)
    assert rows[0]["held"]
    assert len(s.outline(rows)) == len(rows) - 1
    for codes in (
        ["skills"],
        ["Invented certificate"] * (len(rows) - 1),
        [{"text": "Python"}] * (len(rows) - 1),
    ):
        with pytest.raises(ValueError):
            s.apply_plan(rows, codes)
    planned = s.apply_plan(rows, ["employment+"] * (len(rows) - 1))
    assert planned[6]["context"] == "project" and planned[6]["section"] == "projects"


@pytest.mark.parametrize("mode", ["ok", "quota", "timeout", "invalid"])
def test_provider(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, mode: str) -> None:
    monkeypatch.setattr(s, "ROOT", tmp_path)
    monkeypatch.delenv("CAREEROPS_TEST_STACK", raising=False)
    folder = tmp_path / "private"
    folder.mkdir()
    (folder / ".env").write_text("GEMINI_API_KEY=fixture\nGEMINI_FREE_ONLY=confirmed")
    rows = s.reconstruct(fixture())
    calls = []

    def fake(key: str, items: list[s.Row], provider: StructuredProvider) -> Completion:
        calls.append(key)
        if mode == "quota":
            raise httpx.HTTPStatusError(
                "fixture",
                request=httpx.Request("POST", "https://example.invalid"),
                response=httpx.Response(429),
            )
        if mode == "timeout":
            raise httpx.ReadTimeout("fixture")
        if mode == "invalid":
            return Completion([])
        return Completion([i["section"] for i in items])

    monkeypatch.setattr(s, "generate", fake)
    assert s.organize(rows)["provider"] == "Local rules" and not calls
    first = s.organize(rows, True)
    second = s.organize(rows, True)
    assert len(calls) == 1
    if mode == "ok":
        assert "live" in first["provider"] and "cached" in second["provider"]
    else:
        assert first["error"] and second["error"] and first["rows"] == rows


def test_saved_review_keeps_held_claims_and_blocks_unresolved_context() -> None:
    raw = fixture()
    raw[-1]["status"] = "unsupported"
    raw.append(
        dict(
            raw[-1],
            id="ambiguous",
            status="unconfirmed",
            text="Exposure: Linux",
            line=99,
        )
    )
    saved, _ = s.materialize({"facts": raw}, {})
    current = {"facts": [f.model_dump() for f in saved]}
    rows = s.reconstruct(current["facts"])
    assert all(f.details["organized"] and not f.verified for f in saved)
    assert rows[-1]["context"] == "unspecified"
    assert rows[-2]["held"]
    for claim in rows[-2:]:
        with pytest.raises(ValueError):
            s.approve(current, {"claims": [claim]})
    partial, _ = s.approve(current, {"claims": rows[:2]})
    assert [f.id for f in partial if f.verified] == [r["id"] for r in rows[:2]]
    assert partial[-2].status == "unsupported"
    assert partial[-1].context == "unspecified"
