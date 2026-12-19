import argparse
import os
from pathlib import Path
from uuid import UUID

import httpx
from pydantic import BaseModel, ConfigDict, Field


class Record(BaseModel):
    model_config = ConfigDict(
        extra="forbid", str_strip_whitespace=True, str_min_length=1
    )


class Candidate(Record):
    name: str
    skills: list[str]


class Job(Record):
    source_key: str
    title: str
    company: str
    location: str
    description: str


class Fixture(Record):
    candidate: Candidate
    jobs: list[Job] = Field(min_length=1)


class MockProvider:
    def extract(self, job: Job, candidate: Candidate) -> list[str]:
        return [s for s in candidate.skills if s in job.description]


def prepare(data: Fixture, owner: UUID) -> list[dict[str, object]]:
    if len({j.source_key for j in data.jobs}) != len(data.jobs):
        raise ValueError("Duplicate fixture key")
    provider = MockProvider()
    return [
        dict(
            j.model_dump(exclude={"description"}),
            owner_id=str(owner),
            skills=provider.extract(j, data.candidate),
            synthetic=True,
        )
        for j in data.jobs
    ]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=["seed", "validate"])
    args = parser.parse_args()
    data = Fixture.model_validate_json(
        (Path(__file__).parents[2] / "fixtures/demo.json").read_bytes()
    )
    if args.command == "validate":
        print(len(prepare(data, UUID(int=0))), "synthetic jobs validated")
        return
    owner = UUID(os.environ["OWNER_ID"])
    rows = prepare(data, owner)
    with httpx.Client(
        base_url="http://127.0.0.1:54321",
        trust_env=False,
        timeout=10,
        headers={
            "apikey": os.environ["SUPABASE_PUBLISHABLE_KEY"],
            "Authorization": "Bearer " + os.environ["OWNER_TOKEN"],
        },
    ) as client:
        user = client.get("/auth/v1/user").raise_for_status().json()
        if user["id"] != str(owner):
            raise PermissionError("Unexpected fixture owner")
        client.post(
            "/rest/v1/jobs?on_conflict=owner_id,source_key",
            json=rows,
            headers={"Prefer": "resolution=merge-duplicates"},
        ).raise_for_status()
    print(len(rows), "synthetic jobs imported")


if __name__ == "__main__":
    main()
