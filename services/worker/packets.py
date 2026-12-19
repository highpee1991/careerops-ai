"""Private application preparation. All HTTP operations use the local owner client."""

import hashlib
import re
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import UUID, uuid4

import httpx
from career import Fact
from documents import Blocks, render

TEMPLATE = "single-column-v1"
HEADINGS = {
    "skills": "Technical skills",
    "employment": "Professional experience",
    "project": "Independent projects",
    "lab": "Labs and practice",
    "certification": "Certifications",
    "education": "Education",
}
Json = dict[str, Any]


def permitted(f: Fact, value: str) -> bool:
    # Closed set of edits. Free text remains review-only even if the client asks to approve it.
    if value == f.text:
        return True
    if f.context not in {"employment", "project", "lab", "skills"} or f.kind in {
        "role",
        "certificate",
        "date",
        "link",
    }:
        return False
    cleaned = re.sub(r"^[-•]\s+", "", f.text)
    options = {cleaned, cleaned.removeprefix("I "), cleaned.rstrip(".") + "."}
    for opening, replacement in [
        ("I was responsible for ", "Responsible for "),
        ("I worked on ", "Worked on "),
        ("I contributed to ", "Contributed to "),
    ]:
        if cleaned.startswith(opening):
            options.add(replacement + cleaned[len(opening) :])
    if cleaned.endswith("."):
        options.add(cleaned[:-1])
    if cleaned.startswith("I "):
        options.add(cleaned[2:3].upper() + cleaned[3:])
    return value in options and bool(value)


def prepare(
    profile: Json,
    job: Json,
    edits: dict[str, str] | None = None,
    answers: list[str] | None = None,
) -> Json:
    facts = [Fact.model_validate(f) for f in profile["facts"]]
    selected = {
        f.id: f
        for f in facts
        if f.verified and (f.style or f.context in {*HEADINGS, "name", "contact"})
    }
    if not selected:
        raise ValueError("No verified evidence")
    if edits is None:
        edits = {k: v.text for k, v in selected.items()}
    if not edits.keys() <= selected.keys() or not set(answers or []) <= edits.keys():
        raise ValueError("Unverified evidence")
    if (
        job["decision"] != "Eligible"
        or not job.get("score")
        or profile["id"] != job["profile_id"]
    ):
        raise ValueError("Stale match")
    gaps = job["report"]["mandatory_gaps"]
    problems = ["Mandatory gap: " + s for s in gaps]
    matched = {k for r in job["report"]["rows"] for k in r["fact_ids"]}
    ordered = sorted((selected[k] for k in edits), key=lambda f: f.line)
    lines: list[Json] = []
    for f in ordered:
        text = edits[f.id].strip()
        if not permitted(f, text):
            problems.append(f"Unsupported wording on line {f.line}")
        if f.context == "employment" and re.search(
            r"\b(personal project|independent project|homelab|lab|coursework)\b",
            text,
            re.IGNORECASE,
        ):
            problems.append("Invalid employment context")
        lines.append(
            {
                "id": f.id,
                "line": f.line,
                "context": f.context,
                "original": f.text,
                "text": text,
                "matched": f.id in matched,
            }
        )
    names = [l for l in lines if l["context"] == "name"]
    contacts = [l for l in lines if l["context"] == "contact"]
    if len(names) != 1:
        problems.append("Confirm exactly one name in your profile")
    if not contacts:
        problems.append("Confirm a contact line in your profile")
    blocks: Blocks = [(l["context"], l["text"]) for l in names + contacts]
    body: list[Json] = []
    # Keep employment and project chronology intact. Prioritize matched skill lines.
    focused = {l["context"] for l in lines if l["matched"]}
    for ctx, heading in sorted(
        HEADINGS.items(), key=lambda item: item[0] not in focused
    ):
        group = [l for l in lines if l["context"] == ctx]
        if not group:
            continue
        if ctx == "skills":
            group.sort(key=lambda l: not l["matched"])
        blocks.append(("heading", heading))
        blocks.extend(("line", l["text"]) for l in group)
        body.extend(group)
    links = {}
    if facts[0].style:
        from keywords import terms

        if edits.keys() != selected.keys() or any(
            edits[k] != f.text for k, f in selected.items()
        ):
            problems.append(
                "Keep the source CV intact. Upload a corrected original to change wording."
            )
        wanted = terms(job["current_data"].get("description", ""))
        # Stable reordering inside each skills list and each uninterrupted bullet list.
        from itertools import groupby

        blocks = []
        for (style, context), chunk in groupby(
            ordered, key=lambda f: (f.style, f.context)
        ):
            batch = list(chunk)
            if style == "bullet" or context == "skills":
                batch.sort(key=lambda f: -len(terms(f.text, True) & wanted))
            blocks.extend((f.style, edits[f.id]) for f in batch)
        links = {f.text: f.links for f in ordered if f.links}
    for requirement in job["report"]["rows"]:
        if requirement.get("mandatory") and not set(
            requirement["fact_ids"]
        ).intersection(edits):
            problems.append("Missing required evidence: " + requirement["term"])
    if not body:
        problems.append("No verified career details")
    if not any(l["matched"] for l in body):
        problems.append("No matched evidence included")
    body.sort(key=lambda l: not l["matched"])
    details = job["current_data"]
    relevant = [l for l in body if l["matched"]][:3]
    examples = "\n".join(HEADINGS[l["context"]] + " — " + l["text"] for l in relevant)
    letter = (
        f"Dear hiring team,\n\nI am interested in the {details['title']} role at {details['company']}. Here are relevant details from my background.\n\n{examples}\n\nThank you for considering my application.\n\n"
        + (names[0]["text"] if names else "")
    )
    responses = [
        {
            "id": l["id"],
            "question": "What relevant "
            + HEADINGS[l["context"]].lower()
            + " can you share?",
            "answer": l["text"],
        }
        for l in body
        if l["id"] in (answers or [])
    ]
    return {
        "lines": lines,
        "problems": problems,
        "blocks": blocks,
        "original": bool(facts[0].style),
        "links": links,
        "letter": letter,
        "letter_ids": [l["id"] for l in relevant + names],
        "answers": responses,
        "company": details["company"],
        "title": details["title"],
    }


def approve(profile: Json, job: Json, draft: Json, approved: bool) -> Json:
    if not approved or draft["state"] != "draft" or draft["template"] != TEMPLATE:
        raise ValueError("Approval required")
    for field in ("profile_id", "revision", "rubric"):
        if draft[field] != job[field]:
            raise ValueError("Stale draft")
    if draft["job_id"] != job["id"]:
        raise ValueError("Wrong job")
    old = draft["content"]
    content = prepare(
        profile,
        job,
        {line["id"]: line["text"] for line in old["lines"]},
        [a["id"] for a in old["answers"]],
    )
    if content["problems"] or content["lines"] != old["lines"]:
        raise ValueError("Unsupported content")
    return content


def save(
    client: httpx.Client,
    owner: str,
    job: Json,
    content: Json,
    draft_id: str | None = None,
    automatic: bool = False,
) -> None:
    packet = str(uuid4())
    ready = automatic or bool(draft_id)
    record: Json = {
        "id": packet,
        "job_id": job["id"],
        "profile_id": job["profile_id"],
        "revision": job["revision"],
        "rubric": job["rubric"],
        "state": "ready" if ready else "draft",
        "automatic": automatic,
        "draft_id": draft_id,
        "template": TEMPLATE,
        "content": content,
    }
    if ready:
        if content["problems"] or (
            automatic and any(l["text"] != l["original"] for l in content["lines"])
        ):
            raise ValueError("Blocked")
        if content.get("original"):
            from original_render import source_render

            files = source_render(content["blocks"], content["links"])
        else:
            files = render(content["blocks"])
        record["hashes"] = {}
        for ext, blob in files.items():
            client.post(
                f"storage/v1/object/career-packets/{owner}/{packet}.{ext}",
                content=blob,
                headers={"Content-Type": "application/octet-stream"},
            ).raise_for_status()
            record["hashes"][ext] = hashlib.sha256(blob).hexdigest()
    client.post("rest/v1/application_packets", json=record).raise_for_status()


def packet_action(client: httpx.Client, owner: str, profile: Json, data: Json) -> Json:
    job_id = str(UUID(data["job"]))
    job = (
        client.get("rest/v1/ranked_discovery", params={"id": "eq." + job_id})
        .raise_for_status()
        .json()[0]
    )
    if data["revision"] != job["revision"] or data["rubric"] != job["rubric"]:
        raise ValueError("Listing changed")
    if data["action"] == "preview":
        content = prepare(profile, job, data.get("edits"), data.get("answers"))
        save(client, owner, job, content)
    elif data["action"] == "export":
        draft_id = str(UUID(data["draft"]))
        draft = (
            client.get("rest/v1/application_packets", params={"id": "eq." + draft_id})
            .raise_for_status()
            .json()[0]
        )
        content = approve(profile, job, draft, data.get("approved") is True)
        save(client, owner, job, content, draft_id)
    else:
        raise ValueError("Action")
    return {"saved": True}


def automatic_packets(client: httpx.Client, profile: Json) -> int:
    if not {"name", "contact"} <= {
        f["context"] for f in profile["facts"] if f["verified"]
    }:
        return 0
    today = (datetime.now(UTC) + timedelta(hours=1)).date().isoformat()
    used = (
        client.get(
            "rest/v1/application_packets",
            params={
                "select": "id",
                "automatic": "eq.true",
                "created_at": "gte." + today + "T00:00:00+01:00",
            },
        )
        .raise_for_status()
        .json()
    )
    if len(used) >= 10:
        return 0
    jobs = (
        client.get(
            "rest/v1/ranked_discovery",
            params={
                "score": "gte.75",
                "decision": "eq.Eligible",
                "order": "score.desc,latest.desc,id",
            },
        )
        .raise_for_status()
        .json()
    )
    count = 0
    for job in jobs:
        if count + len(used) >= 10:
            break
        params = {
            "select": "id",
            "job_id": "eq." + job["id"],
            "revision": "eq." + job["revision"],
            "profile_id": "eq." + profile["id"],
            "limit": 1,
        }
        if (
            client.get("rest/v1/application_packets", params=params)
            .raise_for_status()
            .json()
        ):
            continue
        content = prepare(profile, job)
        if content["problems"]:
            continue
        save(client, profile["owner_id"], job, content, automatic=True)
        count += 1
    return count
