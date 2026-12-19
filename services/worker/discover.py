import argparse
import json
import os
import re
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx
from feeds import POLICY, ROOT, Result, collect
from listings import Listing, canonical, dates, gate
from pydantic import TypeAdapter, ValidationError
from status import refresh


def observation(j: Listing) -> dict[str, Any]:
    early, late = dates(j.posted)
    expiry, _ = dates(j.expires)
    return dict(
        j.model_dump(),
        identity=json.dumps(
            [s.casefold().strip() for s in [j.company, j.title, j.location]]
        ),
        canonical=canonical(j.url),
        early=early.isoformat() if early else None,
        late=late.isoformat() if late else None,
        expiry=expiry.isoformat() if expiry else None,
        rule=gate(j),
    )


def store(
    client: httpx.Client,
    source: str,
    board: dict[str, str],
    manual: list[Listing] | None = None,
) -> bool:
    name = source + (":" + board["slug"] if board else "")
    last = (
        client.get("source_health", params={"source": "eq." + name})
        .raise_for_status()
        .json()
    )
    if (
        last
        and last[0]["retry_at"]
        and datetime.fromisoformat(last[0]["retry_at"]) > datetime.now(UTC)
    ):
        print(
            name, "skipped until", last[0]["retry_at"], "previous:", last[0]["outcome"]
        )
        return str(last[0]["outcome"]) in {"success", "partial"}
    wait = POLICY[source]["cooldown_hours"] if source != "manual" else 0
    retry = datetime.now(UTC) + timedelta(hours=wait)
    run = (
        client.post(
            "source_runs",
            headers={"Prefer": "return=representation"},
            json={"source": name, "outcome": "running", "retry_at": retry.isoformat()},
        )
        .raise_for_status()
        .json()[0]
    )
    result = Result()
    saved = 0
    try:
        result = (
            collect(source, board)
            if manual is None
            else Result(items=manual, seen=len(manual), pages=1)
        )
        if result.items:
            client.post(
                "rpc/record_listings",
                json={
                    "provider": name,
                    "items": [observation(j) for j in result.items],
                },
            ).raise_for_status()
            saved = len(result.items)
    except (httpx.HTTPError, ValueError) as error:
        result.problem = "Storage: " + type(error).__name__
    delay = re.search(r"429 wait (\d+)", result.problem)
    if delay:
        retry = max(
            retry, datetime.now(UTC) + timedelta(seconds=min(int(delay[1]), 31536000))
        )
    outcome = "failed" if result.problem.startswith("Storage:") else result.status
    client.patch(
        "source_runs",
        params={"id": "eq." + run["id"]},
        json={
            "outcome": outcome,
            "scanned": result.seen,
            "retained": saved,
            "pages": result.pages,
            "invalid": result.invalid,
            "detail": result.problem,
            "retry_at": retry.isoformat(),
        },
    ).raise_for_status()
    print(
        name,
        outcome,
        "pages",
        result.pages,
        "scanned",
        result.seen,
        "retained",
        saved,
        "invalid",
        result.invalid,
        result.problem,
        flush=True,
    )
    return outcome != "failed"


def main() -> None:
    parser = argparse.ArgumentParser()
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--live", action="store_true")
    args.add_argument(
        "--manual", action="store_true", help="Import permitted private/listings.json"
    )
    args.add_argument("--status", action="store_true")
    options = parser.parse_args()
    manual = None
    if options.manual:
        path = ROOT / "private/listings.json"
        if path.stat().st_size > 5000000:
            parser.error("Manual file too large")
        try:
            manual = TypeAdapter(list[Listing]).validate_json(path.read_bytes())
        except ValidationError:
            parser.error("Invalid listing. Check the runbook format.")
    with httpx.Client(
        base_url="http://127.0.0.1:54321/rest/v1/",
        trust_env=False,
        timeout=30,
        headers={
            "apikey": os.environ["SUPABASE_PUBLISHABLE_KEY"],
            "Authorization": "Bearer " + os.environ["OWNER_TOKEN"],
        },
    ) as client:
        if (
            client.get("app_owner").raise_for_status().json()[0]["owner_id"]
            != os.environ["OWNER_ID"]
        ):
            raise PermissionError
        if options.status:
            refresh(client)
            return
        if manual is not None:
            success = store(client, "manual", {}, manual)
        else:
            outcomes = []
            for source, policy in POLICY.items():
                for board in policy.get("boards", [{}]):
                    if "boards" in policy and not (
                        board.get("approved") is True
                        and all(
                            board.get(k)
                            for k in ["company", "slug", "domain", "proof", "reviewed"]
                        )
                    ):
                        continue
                    outcomes.append(store(client, source, board))
            success = all(outcomes)
        if not success:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
