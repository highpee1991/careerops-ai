"""Bounded plain-text Gmail alert parser. No network or credential access."""

import base64
import binascii
import re
from datetime import UTC, datetime
from typing import Any
from urllib.parse import parse_qs, urlsplit

from intelligence import mock_alerts
from listings import Listing

PATHS = {
    "LinkedIn": ("linkedin.com", r"/(?:comm/)?jobs/view/(?:[a-zA-Z0-9-]+-)?([0-9]+)/?"),
    "Indeed": ("indeed.com", r"/viewjob"),
    "Jobberman": ("jobberman.com", r"/listings/[\w-]+/?"),
    "MyJobMag": ("myjobmag.com", r"/job/[\w-]+/?"),
}


def clean_job_url(provider: str, value: str) -> str:
    domain, pattern = PATHS[provider]
    u = urlsplit(value)
    if (
        u.scheme != "https"
        or u.hostname not in {domain, "www." + domain, "ng." + domain}
        or u.username
        or u.password
        or u.port
    ):
        raise ValueError
    found = re.fullmatch(pattern, u.path)
    if not found:
        raise ValueError
    if provider == "LinkedIn":
        return "https://www.linkedin.com/jobs/view/" + found[1]
    if provider == "Indeed":
        key = parse_qs(u.query).get("jk", [""])[0]
        if not re.fullmatch("[a-zA-Z0-9_-]{4,64}", key):
            raise ValueError
        return "https://" + str(u.hostname) + "/viewjob?jk=" + key
    return "https://" + str(u.hostname) + u.path.rstrip("/")


def parse_alerts(
    messages: list[dict[str, Any]], label: str, authorized: dict[str, str]
) -> list[Listing]:
    """Allowlisted Gmail message IDs map to trusted provider names outside the body.

    Test format is a plain text block per listing. Never follow links or use
    receipt time as publication evidence. Reject unrecognized MIME shapes.
    """
    alerts = []
    for msg in messages[:100]:
        try:
            mid = msg["id"]
            if (
                mid not in authorized
                or not label
                or not isinstance(msg.get("labelIds"), list)
                or label not in msg["labelIds"]
            ):
                continue
            part = msg["payload"]
            if part["mimeType"] != "text/plain" or part.get("filename"):
                continue
            encoded = part["body"]["data"]
            if len(encoded) > 100000:
                continue
            body = base64.b64decode(encoded, altchars=b"-_", validate=True).decode(
                "utf8"
            )
            listings = []
            provider = authorized[mid]
            for block in body.replace("\r\n", "\n").split("\n\n")[:25]:
                fields: dict[str, str] = {}
                for line in block.splitlines():
                    k, sep, v = line.partition(":")
                    key = k.strip().lower()
                    if line.startswith("https://"):
                        key, sep, v = "url", ":", line
                    key = {
                        "job title": "title",
                        "employer": "company",
                        "job location": "location",
                        "view job": "url",
                        "summary": "description",
                    }.get(key, key)
                    if sep and key in {
                        "company",
                        "title",
                        "location",
                        "description",
                        "url",
                        "remote",
                        "posted",
                    }:
                        if key in fields:
                            fields.clear()
                            break
                        fields[key] = v.strip()
                if fields:
                    if msg.get("live"):
                        try:
                            fields["url"] = clean_job_url(provider, fields["url"])
                        except (KeyError, ValueError):
                            continue
                        fields.pop("posted", None)
                        # Never persist free-form email summaries or quoted replies.
                        fields["description"] = (
                            "Job alert. Review the original listing."
                        )
                    listings.append(fields)
            alerts.append(
                {
                    "authorized": True,
                    "provider": authorized[mid],
                    "labels": [label],
                    "id": mid,
                    "received": datetime.fromtimestamp(
                        int(msg["internalDate"]) / 1000, UTC
                    ).isoformat(),
                    "listings": listings,
                }
            )
        except (
            TypeError,
            ValueError,
            KeyError,
            AttributeError,
            binascii.Error,
            OSError,
            OverflowError,
        ):
            continue
    return mock_alerts(alerts, label)
