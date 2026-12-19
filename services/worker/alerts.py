"""Offline Gmail API fixtures only. No transport or credential support."""

import base64
import binascii
from datetime import UTC, datetime
from typing import Any

from intelligence import mock_alerts
from listings import Listing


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
            for block in body.replace("\r\n", "\n").split("\n\n")[:25]:
                fields: dict[str, str] = {}
                for line in block.splitlines():
                    k, sep, v = line.partition(":")
                    key = k.strip().lower()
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
