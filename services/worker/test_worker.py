from uuid import UUID

import pytest
from pydantic import ValidationError
from worker import Fixture, main, prepare


def test_invalid() -> None:
    with pytest.raises(ValidationError):
        Fixture.model_validate({"jobs": [{}]})


def test_mock() -> None:
    data = Fixture.model_validate(
        {
            "candidate": {"name": "Demo", "skills": ["Linux", "Go"]},
            "jobs": [
                {
                    "source_key": "1",
                    "title": "Cloud",
                    "company": "Example",
                    "location": "NG",
                    "description": "Linux",
                }
            ],
        }
    )
    owner = UUID(int=1)
    rows = prepare(data, owner)
    assert rows == prepare(data, owner)
    assert rows[0]["skills"] == ["Linux"]
    assert rows[0]["synthetic"]
    data.jobs *= 2
    with pytest.raises(ValueError):
        prepare(data, owner)


def test_no_owner(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("sys.argv", ["worker", "seed"])
    monkeypatch.delenv("OWNER_ID", raising=False)
    with pytest.raises(KeyError):
        main()
