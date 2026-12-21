import argparse
import json
import os
import re
import socket
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime, timedelta
from typing import Any

import httpx
from feeds import POLICY, ROOT, Result, collect
from intelligence import candidate_rows, identity, queries
from listings import Listing, canonical, dates, gate, link
from opportunities import approved, assess
from pydantic import TypeAdapter, ValidationError
from search_providers import search
from status import refresh


def read_registry(client: httpx.Client) -> list[dict[str, Any]]:
    registry: list[dict[str, Any]] = []
    while True:
        rows = (
            client.get(
                "employers",
                params={
                    "select": "provider,slug,enabled,verified_at,priority,hours,identity_key",
                    "order": "identity_key",
                    "limit": 100,
                    "offset": len(registry),
                },
            )
            .raise_for_status()
            .json()
        )
        registry.extend(rows)
        if not rows:
            return registry


def observation(
    j: Listing,
    profile: dict[str, Any] | None = None,
    known: dict[str, set[str]] | None = None,
) -> dict[str, Any]:
    early, late = dates(j.posted)
    expiry, _ = dates(j.expires)
    extra = {}
    if profile is None:
        rule = gate(j)
    else:
        rule, extra["opportunity"] = assess(
            j, known if known is not None else approved(profile), profile.get("id")
        )
    return dict(
        j.model_dump(),
        identity=json.dumps(
            [s.casefold().strip() for s in [j.company, j.title, j.location]]
        ),
        canonical=canonical(j.url),
        early=early.isoformat() if early else None,
        late=late.isoformat() if late else None,
        expiry=expiry.isoformat() if expiry else None,
        rule=rule,
        **extra,
    )


def missing_listings(
    result: Result, previous: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Only a complete, nonempty employer snapshot can signal disappearance."""
    if result.status != "success" or not result.observed_ids:
        return []
    return [
        {
            **row["data"],
            "rule": "Verify restrictions",
            "provider_status": "missing from board",
        }
        for row in previous
        if row["external_id"] not in result.observed_ids
        and row["data"].get("rule") == "Eligible"
        and not row["data"].get("closed")
    ]


def store(
    client: httpx.Client,
    source: str,
    board: dict[str, str],
    manual: list[Listing] | None = None,
    searches: list[str] | None = None,
    budget: list[int] | None = None,
    employers: set[str] | None = None,
    frequency: int = 0,
    profile: dict[str, Any] | None = None,
) -> bool:
    name = source + (":" + board["slug"] if board else "")
    last = (
        client.get("source_health", params={"source": "eq." + name})
        .raise_for_status()
        .json()
    )
    if frequency and last:
        previous = datetime.fromisoformat(last[0]["started_at"])
        if previous + timedelta(hours=frequency) > datetime.now(UTC):
            print(name, "deferred by employer frequency")
            return True
    if (
        last
        and last[0]["retry_at"]
        and datetime.fromisoformat(last[0]["retry_at"]) > datetime.now(UTC)
    ):
        print(
            name, "skipped until", last[0]["retry_at"], "previous:", last[0]["outcome"]
        )
        return True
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
        if manual is not None:
            result = Result(items=manual, seen=len(manual), pages=1)
        elif source in {"jooble", "serpapi"}:
            result = search(source, budget[0] if budget else POLICY[source]["pages"])
        else:
            result = collect(
                source,
                board,
                searches=searches,
                page_limit=budget[0] if budget else 100,
            )
        known = approved(profile) if profile else {}
        records = []
        retained = []
        for item in result.items:
            record = observation(item, profile, known)
            if (
                record["rule"] == "Outside scope"
                and manual is None
                and source not in {"jooble", "serpapi"}
            ):
                result.irrelevant += 1
                for concept in (
                    "devops",
                    "cloud",
                    "platform",
                    "infrastructure",
                    "linux",
                    "security",
                    "support",
                    "reliability",
                ):
                    if concept in item.title.casefold():
                        result.near_misses[concept] = (
                            result.near_misses.get(concept, 0) + 1
                        )
                continue
            records.append(record)
            retained.append(item)
        result.items = retained
        if records:
            client.post(
                "rpc/record_listings",
                json={
                    "provider": name,
                    "items": records,
                },
            ).raise_for_status()
            saved = len(result.items)
    except (httpx.HTTPError, ValueError) as error:
        result.problem = "Storage: " + type(error).__name__
    if budget:
        budget[0] -= max(result.pages, 1)
    metrics: dict[str, Any] = {
        "duplicates": result.duplicates,
        **{"miss_" + k: v for k, v in result.near_misses.items()},
        "irrelevant": result.irrelevant,
        "unlisted": result.unlisted,
        "valid": result.seen - result.invalid - result.unlisted,
    }
    if not saved and result.status == "success":
        metrics.update(
            {
                "new": 0,
                "known": 0,
                "unique": 0,
                "fresh": 0,
                "strong": 0,
                "decisions": {},
            }
        )
    if saved and employers is not None:
        try:
            quality = (
                client.post("rpc/run_quality", json={"run_id": run["id"]})
                .raise_for_status()
                .json()
            )
            metrics.update(quality)
            metrics["duplicates"] += saved - quality["unique"]
            candidates = candidate_rows(result.items, employers)
            if candidates:
                client.post(
                    "employers",
                    headers={"Prefer": "resolution=ignore-duplicates"},
                    json=candidates,
                ).raise_for_status()
        except (httpx.HTTPError, KeyError, ValueError, TypeError):
            result.problem = (
                result.problem + " Registry or analytics incomplete"
            ).strip()
    if result.invalid_fields:
        result.problem = (
            result.problem
            + " Invalid: "
            + json.dumps(result.invalid_fields, sort_keys=True)
        ).strip()
    if (
        source in {"greenhouse", "ashby", "lever"}
        and board
        and result.observed_ids
        and result.status == "success"
    ):
        try:
            previous = (
                client.get(
                    "job_origins",
                    params={
                        "source": "eq." + name,
                        "data->>rule": "eq.Eligible",
                        "select": "external_id,data",
                        "limit": 100,
                    },
                )
                .raise_for_status()
                .json()
            )
            missing = missing_listings(result, previous)
            if missing:
                client.post(
                    "rpc/record_listings", json={"provider": name, "items": missing}
                ).raise_for_status()
            metrics["missing_review"] = len(missing)
        except (httpx.HTTPError, ValueError, KeyError, TypeError):
            result.problem = "Board reconciliation incomplete"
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
            "metrics": metrics,
            "finished_at": datetime.now(UTC).isoformat(),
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


def register_board(client: httpx.Client, target: str) -> str:
    """Register one explicitly reviewed target, never overwrite edits or resume a pause."""
    source, _, slug = target.partition(":")
    if source not in {"greenhouse", "lever", "ashby"} or not re.fullmatch(
        "[a-zA-Z0-9_-]+", slug
    ):
        raise ValueError("Unknown target")
    matches = [
        b
        for b in POLICY[source]["boards"]
        if b.get("slug") == slug and b.get("approved") is True
    ]
    if len(matches) != 1:
        raise ValueError("Board not approved")
    board = matches[0]
    if not all(board.get(k) for k in ("proof", "domain", "company", "reviewed")):
        raise ValueError("Incomplete review")
    proof = link(board["proof"])
    site = link("https://" + board["domain"])
    reviewed = datetime.strptime(board["reviewed"], "%Y-%m-%d").replace(tzinfo=UTC)
    key = identity(board["company"])
    if not key or reviewed > datetime.now(UTC):
        raise ValueError("Invalid review")
    params = {"identity_key": "eq." + key}
    rows = client.get("employers", params=params).raise_for_status().json()
    values = {
        "provider": source,
        "slug": slug,
        "verified_at": reviewed.isoformat(),
        "enabled": True,
        "evidence": proof,
        "website": site,
        "careers": proof,
    }
    if not rows:
        client.post(
            "employers", json={**values, "name": board["company"]}
        ).raise_for_status()
        return "registered"
    row = rows[0]
    if (row["provider"], row["slug"]) == (source, slug) and row["verified_at"]:
        return "already enabled" if row["enabled"] else "already registered, paused"
    empty = (
        "provider",
        "slug",
        "verified_at",
        "careers",
        "website",
        "evidence",
        "notes",
    )
    if (
        row["name"] != board["company"]
        or row["enabled"]
        or any(row[k] is not None for k in empty)
    ):
        raise ValueError("Existing employer needs review")
    result = client.patch(
        "employers",
        params={
            **params,
            **{k: "is.null" for k in empty},
            "enabled": "eq.false",
            "name": "eq." + board["company"],
        },
        headers={"Prefer": "return=representation"},
        json=values,
    ).raise_for_status()
    if len(result.json()) != 1:
        raise ValueError("Employer changed during review")
    return "registered"


def main() -> None:
    parser = argparse.ArgumentParser()
    args = parser.add_mutually_exclusive_group(required=True)
    args.add_argument("--live", action="store_true")
    args.add_argument(
        "--manual", action="store_true", help="Import permitted private/listings.json"
    )
    args.add_argument("--register", metavar="provider:slug")
    args.add_argument("--alerts", action="store_true")
    args.add_argument("--status", action="store_true")
    parser.add_argument("--source", help="Approved provider or provider:slug")
    parser.add_argument(
        "--search-pages",
        type=int,
        choices=range(1, 101),
        metavar="1..100",
        help="Lower the Jooble or SerpApi search page cap",
    )
    parser.add_argument(
        "--daily", action="store_true", help="Include scheduled summary"
    )
    parser.add_argument("--concurrency", type=int, choices=(1, 2, 3), default=1)
    options = parser.parse_args()
    if options.search_pages and (
        options.source not in ("jooble", "serpapi") or not options.live or options.daily
    ):
        parser.error("--search-pages requires an explicit Jooble or SerpApi search")
    guard = socket.socket()
    try:
        guard.bind(("127.0.0.1", 32819))
        guard.listen(1)
    except OSError:
        parser.error("Another discovery run is active or local lock port unavailable")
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
        if options.register:
            try:
                print(options.register, register_board(client, options.register))
            except (ValueError, httpx.HTTPError, KeyError):
                parser.error(
                    "Registration refused. Check approval, duplicate targets and existing employer edits."
                )
            return
        if options.alerts:
            from gmail_reader import read

            try:
                alerts = read()
                fresh = []
                for job in alerts:
                    prior = (
                        client.get(
                            "job_origins",
                            params={
                                "source": "in.(manual,gmail)",
                                "external_id": "eq." + job.external_id,
                                "select": "external_id",
                                "limit": 1,
                            },
                        )
                        .raise_for_status()
                        .json()
                    )
                    if not prior:
                        fresh.append(job)
                if fresh:
                    client.post(
                        "rpc/record_listings",
                        json={
                            "provider": "gmail",
                            "items": [observation(j) for j in fresh],
                        },
                    ).raise_for_status()
                print(
                    "Recognized",
                    len(alerts),
                    "alerts. Added",
                    len(fresh),
                    "for verification.",
                )
            except Exception:  # noqa: BLE001 - no mail or tokens in errors
                parser.error(
                    "Alert read failed. Check local grant, label and sender settings."
                )
            return
        if options.status:
            refresh(client)
            return
        profiles = client.get("current_profile").raise_for_status().json()
        profile = profiles[0] if profiles else {}
        if manual is not None:
            success = store(client, "manual", {}, manual, profile=profile)
        else:
            prefs = (
                client.get("discovery_preferences").raise_for_status().json() or [{}]
            )[0]
            words = []
            if options.source in (None, "himalayas"):
                words = queries(
                    profiles[0]["facts"] if profiles else [],
                    prefs,
                    POLICY["himalayas"]["queries"],
                )
            registry = read_registry(client)
            known = {e["identity_key"] for e in registry}
            approved = {
                (e["provider"], e["slug"]): e
                for e in registry
                if e["enabled"] and e["verified_at"]
            }
            plan = []
            for source, policy in POLICY.items():
                if policy.get("explicit_only") and (
                    options.source != source or options.daily or not options.live
                ):
                    continue
                if source in prefs.get("paused", []) or (
                    source == "himalayas" and not words
                ):
                    continue
                for board in policy.get("boards", [{}]):
                    name = source + (":" + board["slug"] if board else "")
                    if options.source and options.source not in (source, name):
                        continue
                    entry = approved.get((source, board.get("slug")), {})
                    if "boards" in policy and not (
                        entry
                        and board.get("approved") is True
                        and all(
                            board.get(k)
                            for k in ("company", "slug", "domain", "proof", "reviewed")
                        )
                    ):
                        continue
                    plan.append(
                        (
                            entry.get("priority", 50),
                            source,
                            board,
                            entry.get("hours", 0),
                        )
                    )
            if options.source and not plan:
                parser.error("Unknown or disabled target")
            remaining = int(prefs.get("budget", 50))
            if options.search_pages:
                remaining = min(remaining, options.search_pages)
            end = time.monotonic() + 900
            success = True
            pending = sorted(plan, key=lambda row: -row[0])
            # One active target per provider. Reserve page allowances before dispatch.
            with ThreadPoolExecutor(max_workers=options.concurrency) as pool:
                while pending:
                    if remaining <= 0 or time.monotonic() > end:
                        print("Run budget exhausted, remaining targets deferred")
                        success = False
                        break
                    busy: set[str] = set()
                    batch = []
                    for task in pending.copy():
                        _, source, board, hours = task
                        if source in busy:
                            continue
                        busy.add(source)
                        pending.remove(task)
                        pages = min(remaining, int(POLICY[source]["pages"]))
                        remaining -= pages
                        allowance = [pages]
                        future = pool.submit(
                            store,
                            client,
                            source,
                            board,
                            None,
                            words if source == "himalayas" else None,
                            allowance,
                            known.copy(),
                            hours,
                            profile,
                        )
                        batch.append((future, source, allowance))
                        if len(busy) == options.concurrency or remaining <= 0:
                            break
                    for future, source, allowance in batch:
                        try:
                            success = future.result() and success
                            remaining += allowance[0]
                        except Exception as exc:  # noqa: BLE001 - isolate provider failures, log only type
                            print(source, "failed", type(exc).__name__)
                            success = False
            if options.daily:
                summary = client.get("search_counts").raise_for_status().json()[0]
                summary.update(
                    client.get("discovery_cohorts").raise_for_status().json()[0]
                )
                print("SUMMARY", json.dumps(summary))
        if not success:
            raise SystemExit(1)


if __name__ == "__main__":
    main()
