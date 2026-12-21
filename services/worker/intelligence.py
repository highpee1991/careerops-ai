"""Deterministic discovery preferences and local, consent-based intake."""

import hashlib
import json
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import httpx
from keywords import terms
from listings import Listing, canonical, link, plain

TARGETS: dict[str, list[str]] = json.loads(
    (Path(__file__).parents[2] / "config/taxonomy.json").read_text()
)
SKILLS = [s.removesuffix(" engineer") for s in TARGETS["Skill searches"]]
OPTIONS = {t for group in TARGETS.values() for t in group}


def queries(
    facts: list[dict[str, Any]], prefs: dict[str, Any], defaults: list[str]
) -> list[str]:
    known = {
        s.casefold()
        for s in terms(
            "\n".join(
                f["text"]
                for f in facts
                if f.get("verified") is True
                and f.get("status") in (None, "confirmed")
                and f.get("context") not in ("contact", "name")
            ),
            True,
        )
    }
    generated = [s + " engineer" for s in SKILLS if s in known]
    selected = [s for s in prefs.get("queries", []) if s in OPTIONS]
    blocked = set(prefs.get("exclusions", []))
    # Keep explicit preferences first. On a full page budget, interleave
    # generated skills and configured pathways so neither can crowd out the other.
    candidates = generated + defaults
    if len(set(selected + candidates)) > 15:
        candidates = [
            group[i]
            for i in range(max(len(generated), len(defaults)))
            for group in (defaults, generated)
            if i < len(group)
        ]
    return list(
        dict.fromkeys(
            s
            for s in selected + candidates
            if s.lower() not in blocked
            and (not s.lower().startswith("aws") or "aws" in known)
        )
    )[:15]


def identity(name: str) -> str:
    key = re.sub("[^a-z0-9]", "", name.lower())
    return {
        "teamapt": "moniepoint",
        "teamaptlimited": "moniepoint",
        "moniepointinc": "moniepoint",
    }.get(key, key)


def candidate_rows(
    items: list[Listing], existing: set[str], limit: int = 10
) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for j in items:
        k = identity(j.company)
        if (
            not k
            or k in existing
            or len(j.company) > 160
            or len(out) >= limit
            or "@" in j.company
        ):
            continue
        existing.add(k)
        out.append({"name": j.company, "evidence": j.url.split("?")[0].split("#")[0]})
    return out


def capture(fields: dict[str, str]) -> Listing:
    url = canonical(fields["url"])
    if re.search(
        r"(?i)(?:[?&](?:token|key|auth|email|signature|access_token)=|://(?:localhost|metadata)\.)",
        url,
    ):
        raise ValueError("Private link")
    if (
        not plain(fields["description"])
        or len(url) > 2048
        or len(fields["description"]) > 50000
    ):
        raise ValueError("Invalid capture")
    mode = fields.get("arrangement", "Unspecified")
    if mode not in ("Remote", "Hybrid", "Onsite", "Unspecified"):
        raise ValueError
    return Listing(
        arrangement=mode,
        capture_source=urlsplit(url).hostname or "",
        external_id=hashlib.sha256(url.encode()).hexdigest(),
        url=url,
        title=fields["title"],
        company=fields["company"],
        location=fields["location"],
        description=fields["description"],
        posted=fields.get("posted") or None,
        remote=mode == "Remote"
        or (mode == "Unspecified" and fields.get("remote") == "on"),
        captured_at=datetime.now(UTC).isoformat(),
    )


def mock_alerts(messages: list[dict[str, Any]], label: str) -> list[Listing]:
    """Synthetic parsed alert envelopes only. No Gmail client or mailbox access."""
    seen: set[tuple[str, str]] = set()
    jobs: dict[str, Listing] = {}
    for msg in messages[:100]:
        if (
            not label
            or label not in msg["labels"]
            or msg.get("authorized") is not True
            or msg["provider"] not in ("LinkedIn", "Indeed", "Jobberman", "MyJobMag")
        ):
            continue
        for row in msg["listings"][:25]:
            try:
                j = capture(row)
                key = (msg["id"], j.external_id)
                if key in seen or j.external_id in jobs:
                    continue
                seen.add(key)
                jobs[j.external_id] = j.model_copy(
                    update={
                        "alert_source": msg["provider"],
                        "message_hash": hashlib.sha256(msg["id"].encode()).hexdigest(),
                        "received_at": msg["received"],
                    }
                )
            except (KeyError, ValueError, TypeError):
                continue
    return list(jobs.values())


def control(
    client: httpx.Client, fields: dict[str, str], profile: dict[str, Any]
) -> dict[str, Any]:
    action = fields["operation"]
    if action == "capture":
        from discover import observation
        from keywords import compare

        j = capture(fields)
        path = "rest/v1/job_origins"
        params = {
            "source": "eq.manual",
            "external_id": "eq." + j.external_id,
            "select": "job_id",
        }
        existing = client.get(path, params=params).raise_for_status().json()
        if not existing:
            client.post(
                "rest/v1/rpc/record_listings",
                json={"provider": "manual", "items": [observation(j, profile)]},
            ).raise_for_status()
        origin = existing or client.get(path, params=params).raise_for_status().json()
        job_id = origin[0]["job_id"]
        row = (
            client.get(
                "rest/v1/discovery",
                params={"id": "eq." + job_id, "select": "decision,sources"},
            )
            .raise_for_status()
            .json()[0]
        )
        if profile and not existing:
            compare(client, profile)
        return {"job": job_id, "duplicate": bool(existing or len(row["sources"]) > 1)}
    elif action == "test_board":
        import os
        import socket

        from discover import store
        from feeds import POLICY

        if os.getenv("CAREEROPS_TEST_STACK") == "1":
            raise ValueError
        target = (
            client.get(
                "rest/v1/employers",
                params={"identity_key": "eq." + identity(fields["name"])},
            )
            .raise_for_status()
            .json()[0]
        )
        provider = target["provider"]
        pref = (
            client.get("rest/v1/discovery_preferences").raise_for_status().json()
            or [{}]
        )[0]
        if (
            not target["enabled"]
            or not target["verified_at"]
            or provider in pref.get("paused", [])
        ):
            raise ValueError
        board = next(
            b
            for b in POLICY[provider]["boards"]
            if b["slug"] == target["slug"]
            and b["approved"] is True
            and b["proof"]
            and b["reviewed"]
            and b["domain"]
        )
        with (
            socket.socket() as guard,
            httpx.Client(
                base_url=client.base_url.join("rest/v1/"),
                headers=client.headers,
                timeout=30,
                trust_env=False,
            ) as rest,
        ):
            guard.bind(("127.0.0.1", 32819))
            guard.listen(1)
            if not store(
                rest,
                provider,
                board,
                budget=[1],
                employers={identity(target["name"])},
                frequency=target["hours"],
            ):
                raise ValueError
    elif action == "preferences":
        from feeds import POLICY

        def values(field: str) -> list[str]:
            return list(
                dict.fromkeys(
                    s.strip().lower() for s in fields[field].split(",") if s.strip()
                )
            )

        selected, blocked, paused = (
            values("queries"),
            values("exclusions"),
            values("paused"),
        )
        if (
            set(selected) - OPTIONS
            or set(blocked)
            - OPTIONS
            - {s.lower() for s in POLICY["himalayas"]["queries"]}
            or set(paused) - POLICY.keys()
        ):
            raise ValueError
        client.post(
            "rest/v1/discovery_preferences",
            headers={"Prefer": "resolution=merge-duplicates"},
            json={
                "queries": selected,
                "exclusions": blocked,
                "paused": paused,
                "budget": int(fields["budget"]),
            },
        ).raise_for_status()
    elif action == "employer":
        name = plain(fields["name"])
        k = identity(name)
        record: dict[str, Any] = {
            "priority": int(fields["priority"]),
            "hours": int(fields["hours"]),
            "notes": plain(fields["notes"])[:500],
            "enabled": fields.get("enabled") == "on",
        }
        if fields.get("careers"):
            record["careers"] = link(fields["careers"])
        path = "rest/v1/employers"
        params = {"identity_key": "eq." + k}
        existing = client.get(path, params=params).raise_for_status().json()
        if existing:
            if record["enabled"] and not existing[0]["verified_at"]:
                raise ValueError
            client.patch(path, params=params, json=record).raise_for_status()
        else:
            client.post(path, json={**record, "name": name}).raise_for_status()
    else:
        raise ValueError
    return {"saved": True}
