import base64
import hashlib
import json
import os
import sys
from datetime import UTC, datetime
from typing import Any
from uuid import uuid4

import httpx
from career import Fact, draft, review
from keywords import compare
from matching import check_weights, score
from original import original
from provider import ROOT, requirements


def run_matches(
    client: httpx.Client,
    profile: dict[str, Any],
    external: bool,
    *,
    personal: str | None = None,
) -> dict[str, int]:
    if personal is not None and external:
        raise ValueError("Local comparison only")
    facts = [
        Fact.model_validate(f)
        for f in profile["facts"]
        if f.get("status") in (None, "confirmed")
    ]
    facts = [f for f in facts if f.verified]
    if not facts:
        raise ValueError("Review facts first")
    weights = json.loads((ROOT / "config/weights.json").read_text())
    check_weights(weights)
    config = json.loads((ROOT / "private/ai.json").read_text()) if external else {}
    if external and (not config or os.getenv("CAREEROPS_TEST_STACK") == "1"):
        raise ValueError("Missing AI settings")
    provider = "openai:" + config["model"] if external else "mock"
    rubric = (
        "v1:"
        + provider
        + ":"
        + hashlib.sha256(json.dumps(weights, sort_keys=True).encode()).hexdigest()[:12]
    )
    offset = 0
    stats = {"ranked": 0, "pending": 0, "failed": 0}
    while True:
        rows = (
            client.get(
                "rest/v1/ranked_discovery"
                if personal is None
                else "rest/v1/personal_jobs",
                params={
                    **(
                        {"decision": "eq.Eligible"}
                        if personal is None
                        else {"id": "eq." + personal}
                        if personal
                        else {
                            "or": "(decision.eq.Eligible,decision.like.Verify*,providers.like.*manual*)"
                        }
                    ),
                    "order": "id",
                    "offset": offset,
                    "limit": 50,
                },
            )
            .raise_for_status()
            .json()
        )
        for row in rows:
            if row.get("match_rubric", row["rubric"]) == rubric:
                stats[
                    "ranked" if row.get("match_score", row["score"]) else "pending"
                ] += 1
                continue
            try:
                if external and len(row["sources"]) != 1:
                    raise ValueError("Mixed provenance")
                if row["rubric"]:
                    identity = {
                        "profile_id": profile["id"],
                        "job_id": row["id"],
                        "revision": row["revision"],
                        "rubric": rubric,
                    }
                    cached = (
                        client.patch(
                            "rest/v1/job_matches",
                            params={
                                **{k: "eq." + v for k, v in identity.items()},
                                "select": "score",
                            },
                            json={"selected_at": "now"},
                            headers={"Prefer": "return=representation"},
                        )
                        .raise_for_status()
                        .json()
                    )
                    if cached:
                        stats["ranked" if cached[0]["score"] else "pending"] += 1
                        continue
                items = requirements(
                    row["current_data"]["description"],
                    row["sources"][0]["source"],
                    config,
                )
                report = score(items, facts, weights)
                record = {
                    "job_id": row["id"],
                    "profile_id": profile["id"],
                    "revision": row["revision"],
                    "rubric": rubric,
                    "score": report["score"],
                    "report": report,
                }
                client.post(
                    "rest/v1/job_matches",
                    json=record,
                    headers={"Prefer": "resolution=ignore-duplicates"},
                ).raise_for_status()
                stats["ranked" if report["score"] else "pending"] += 1
            except (ValueError, httpx.HTTPError, KeyError, TypeError):
                stats["failed"] += 1
        if len(rows) < 50:
            break
        offset += 50
    return stats


def execute(client: httpx.Client, data: dict[str, Any]) -> dict[str, Any]:
    owner = client.get("auth/v1/user").raise_for_status().json()["id"]
    if (
        owner != data["owner"]
        or not client.get("rest/v1/app_owner").raise_for_status().json()
    ):
        raise PermissionError
    if (
        data["action"] == "discovery"
        and data["fields"].get("operation") == "preview_url"
    ):
        from personal_jobs import preview

        return preview(client, data["fields"]["url"])
    profiles = client.get("rest/v1/current_profile").raise_for_status().json()
    current = profiles[0] if profiles else {}
    if data["action"] == "discovery":
        from intelligence import control

        op = data["fields"]["operation"]
        if op == "rank_jobs":
            return run_matches(client, current, False, personal="")
        saved = control(client, data["fields"], current)
        if op in ("capture", "edit") and current:
            try:
                result = run_matches(client, current, False, personal=saved["job"])
                saved["pending"] = bool(result["failed"])
            except (ValueError, httpx.HTTPError, KeyError, TypeError):
                saved["pending"] = True
        return saved
    if data["action"] == "compare":
        from keywords import overlap, terms

        known = terms(
            "\n".join(
                f["text"]
                for f in current["facts"]
                if f["context"] not in ("name", "contact")
                and f.get("status") not in ("disputed", "unsupported", "rejected")
            ),
            True,
        )
        return overlap(known, data["description"])
    if data.get("parent") != current.get("id"):
        raise ValueError("Stale form")
    action = data["action"]
    preferences = current.get("preferences", {})
    if action in ("review", "confirm") and any(
        f.get("details") or f.get("reviewed") for f in current.get("facts", [])
    ):
        raise ValueError("Use individual decisions for reviewed profiles")
    if action in ("preview", "export"):
        from packets import packet_action

        return packet_action(client, owner, current, data)
    if action == "organize":
        from semantic import organize, reconstruct

        result_plan = organize(
            reconstruct(current["facts"]),
            data["payload"].get("consent") == "outline-free",
        )
        result_plan["stored"] = all(
            f.get("details", {}).get("organized") for f in current["facts"]
        ) and not data["payload"].get("consent")
        return result_plan
    if action == "manage":
        from bank import change
        from semantic import approve, materialize

        mutate = {"approve": approve, "save-organized": materialize}.get(
            data["payload"]["op"], change
        )
        facts, preferences = mutate(current, data["payload"])
        path = current["master"]
        digest = current["digest"]
    elif action == "import":
        blob = base64.b64decode(data["file"], validate=True)
        ext = data["ext"]
        facts = original(blob, ext) if data.get("auto") else draft(blob, ext)
        path = f"{owner}/{uuid4()}.{ext}"
        digest = hashlib.sha256(blob).hexdigest()
        client.post(
            "storage/v1/object/career-masters/" + path,
            content=blob,
            headers={"Content-Type": "application/octet-stream"},
        ).raise_for_status()
    elif action == "confirm":
        path = current["master"]
        digest = current["digest"]
        blob = (
            client.get("storage/v1/object/career-masters/" + path)
            .raise_for_status()
            .content
        )
        if hashlib.sha256(blob).hexdigest() != digest:
            raise ValueError("Changed file")
        facts = original(blob, path.rsplit(".", 1)[-1])
        if not facts[0].style:
            raise ValueError("Unrecognized layout")
        previous_ids = {(f["line"], f["text"]): f["id"] for f in current["facts"]}
        reviewed_at = datetime.now(UTC).isoformat()
        for f in facts:
            f.id = previous_ids.get((f.line, f.text), f.id)
            f.reviewed = reviewed_at
            f.verified = True
            f.status = "confirmed"
    elif action == "review":
        facts = review(
            [Fact.model_validate(f) for f in current["facts"]], data["choices"]
        )
        for f in facts:
            f.style = ""
            f.links = []
        digest = current["digest"]
        path = current["master"]
    elif action in ("score", "external"):
        from packets import automatic_packets

        result = run_matches(client, current, action == "external")
        result["generated"] = automatic_packets(client, current)
        return result
    else:
        raise ValueError("Unknown command")
    record = {
        "master": path,
        "digest": digest,
        "parent_id": current.get("id"),
        "preferences": preferences,
        "facts": [f.model_dump() for f in facts],
    }
    client.post("rest/v1/profile_versions", json=record).raise_for_status()
    if data.get("auto"):
        latest = client.get("rest/v1/current_profile").raise_for_status().json()[0]
        if latest["parent_id"] != record["parent_id"] or latest["digest"] != digest:
            raise ValueError("Stale version")
        if action == "manage":
            response: dict[str, Any] = {"saved": True, "version": latest["id"]}
            if len(facts) > len(current["facts"]):
                response["added"] = facts[-1].id
            try:
                compare(client, latest)
            except httpx.HTTPError:
                response["comparison_pending"] = True
            return response
        compare(client, latest)
        if action == "confirm":
            from packets import automatic_packets

            stats = run_matches(client, latest, False)
            stats["generated"] = automatic_packets(client, latest)
            return stats
    return {"saved": True}


if __name__ == "__main__":
    try:
        data = json.load(sys.stdin.buffer)
        with httpx.Client(
            base_url="http://127.0.0.1:55321/"
            if os.getenv("CAREEROPS_TEST_STACK") == "1"
            else "http://127.0.0.1:54321/",
            timeout=20,
            trust_env=False,
            headers={"apikey": data["key"], "Authorization": "Bearer " + data["token"]},
        ) as client:
            print(json.dumps(execute(client, data)))
    except Exception:  # noqa: BLE001
        # Never include document text, tokens or validation errors in logs.
        sys.exit(1)
