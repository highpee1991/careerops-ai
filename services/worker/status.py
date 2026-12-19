"""Refresh only previously discovered Jobicy IDs. Never transmit manual inputs."""

import json
import re
from typing import Any

import httpx
from feeds import Failure, fetch


def reconcile(
    existing: dict[str, dict[str, Any]], payload: bytes
) -> list[dict[str, Any]]:
    rows = json.loads(payload)["jobs"]
    states = {str(x["id"]): x["status"] for x in rows}
    if states.keys() != existing.keys() or len(rows) != len(states):
        raise Failure("Invalid status IDs")
    changes = []
    for key, status in states.items():
        data = existing[key].copy()
        if status == "closed":
            data["closed"] = True
        elif status == "unknown":
            if data["rule"] == "Eligible":
                data["rule"] = "Verify restrictions"
        elif status != "active":
            raise Failure("Unrecognized status")
        if data != existing[key]:
            data["provider_status"] = status
            changes.append(data)
    return changes


def refresh(client: httpx.Client) -> None:
    # Re-check the most recent 100 public listings in a single bounded request.
    records = (
        client.get(
            "job_origins",
            params={
                "source": "eq.jobicy",
                "select": "external_id,data",
                "order": "first_seen_at.desc,external_id",
                "limit": 100,
            },
        )
        .raise_for_status()
        .json()
    )
    existing = {x["external_id"]: x["data"] for x in records}
    if not existing:
        return
    if not all(re.fullmatch("[1-9][0-9]{0,18}", key) for key in existing):
        raise Failure("Invalid Jobicy ID")
    payload = fetch("jobicy_status", "", {"ids": ",".join(existing)})
    changes = reconcile(existing, payload)
    if changes:
        client.post(
            "rpc/record_listings", json={"provider": "jobicy", "items": changes}
        ).raise_for_status()
    print("Jobicy status checked", len(existing), "updated", len(changes))
