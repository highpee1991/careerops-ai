"""Explicit Windows-only Gmail read. No scheduled or unattended mailbox access."""

import base64
import hashlib
import json
import os
import re
import secrets
import subprocess
import time
import webbrowser
from email.utils import parseaddr
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlencode, urlsplit

import httpx
from alerts import parse_alerts
from listings import Listing

PRIVATE = Path(__file__).parents[2] / "private"
LABEL = "CareerOps/JobAlerts"
SCOPE = "https://www.googleapis.com/auth/gmail.readonly"
TOKEN = PRIVATE / "gmail-refresh.dpapi"
DOMAINS = {
    "LinkedIn": "linkedin.com",
    "Indeed": "indeed.com",
    "Jobberman": "jobberman.com",
    "MyJobMag": "myjobmag.com",
}


def protect(value: str, decode: bool = False) -> str:
    if os.name != "nt":
        raise ValueError("Windows user encryption required")
    cmd = "$ErrorActionPreference='Stop';$v=[Console]::In.ReadToEnd();"
    if decode:
        cmd += (
            "$s=ConvertTo-SecureString $v;[Net.NetworkCredential]::new('', $s).Password"
        )
    else:
        cmd += (
            "ConvertFrom-SecureString (ConvertTo-SecureString $v -AsPlainText -Force)"
        )
    result = subprocess.run(
        [
            str(
                Path(os.environ["SystemRoot"])
                / "System32/WindowsPowerShell/v1.0/powershell.exe"
            ),
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            cmd,
        ],
        input=value,
        text=True,
        capture_output=True,
        timeout=15,
        check=True,
    )
    if not result.stdout.strip():
        raise ValueError("Token protection failed")
    return result.stdout.strip()


def token_request(data: dict[str, str]) -> dict[str, Any]:
    with httpx.Client(timeout=20, trust_env=False, follow_redirects=False) as client:
        body: dict[str, Any] = (
            client.post("https://oauth2.googleapis.com/token", data=data)
            .raise_for_status()
            .json()
        )
        if set(body.get("scope", "").split()) != {SCOPE}:
            raise ValueError("Unexpected grant")
        return body


def credentials() -> dict[str, str]:
    config = json.loads((PRIVATE / "gmail-client.json").read_text(encoding="utf8"))[
        "installed"
    ]
    return {key: config[key] for key in ("client_id", "client_secret")}


def connect() -> None:
    config = credentials()
    if TOKEN.exists() or os.name != "nt":
        raise ValueError("Existing connection or unsupported OS")
    state = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    challenge = (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .decode()
        .rstrip("=")
    )
    codes: list[str] = []

    class Callback(BaseHTTPRequestHandler):
        timeout = 5

        def log_message(self, format: str, *args: Any) -> None:
            return

        def do_GET(self) -> None:
            u = urlsplit(self.path)
            q = parse_qs(u.query)
            ok = (
                self.headers.get("Host") == f"127.0.0.1:{server.server_port}"
                and u.path == "/"
                and q.get("state") == [state]
                and bool(q.get("code"))
            )
            if ok:
                codes.append(q["code"][0])
            self.send_response(200 if ok else 400)
            self.send_header("Cache-Control", "no-store")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(b"Return to CareerOps to check connection status.")

    with HTTPServer(("127.0.0.1", 0), Callback) as server:
        redirect = f"http://127.0.0.1:{server.server_port}/"
        url = "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(
            {
                "client_id": config["client_id"],
                "scope": SCOPE,
                "response_type": "code",
                "access_type": "offline",
                "prompt": "consent",
                "redirect_uri": redirect,
                "state": state,
                "code_challenge": challenge,
                "code_challenge_method": "S256",
            }
        )
        if not webbrowser.open(url):
            raise ValueError
        server.timeout = 2
        end = time.monotonic() + 180
        while not codes and time.monotonic() < end:
            server.handle_request()
    grant = token_request(
        {
            **config,
            "code": codes[0],
            "redirect_uri": redirect,
            "code_verifier": verifier,
            "grant_type": "authorization_code",
        }
    )
    encrypted = protect(grant["refresh_token"])
    with TOKEN.open("x", encoding="ascii") as f:
        f.write(encrypted)
    print("Read-only grant saved for the current Windows user. No messages read.")


def plain_part(part: dict[str, Any], depth: int = 0) -> dict[str, Any] | None:
    if depth > 4 or part.get("filename") or part.get("body", {}).get("attachmentId"):
        return None
    if part.get("mimeType") == "text/plain":
        return part
    if part.get("mimeType") in (
        "multipart/alternative",
        "multipart/mixed",
        "multipart/related",
    ):
        for child in part.get("parts", [])[:10]:
            found = plain_part(child, depth + 1)
            if found:
                return found
    return None


def read_label(api: httpx.Client, label: str, senders: dict[str, str]) -> list[Listing]:
    # Use an owner-provided label ID. Never enumerate other labels or inbox contents.
    if not re.fullmatch(r"Label_[0-9]+", label) or not senders:
        raise ValueError

    def get(path: str, **params: str) -> dict[str, Any]:
        with api.stream("GET", path, params=params) as response:
            response.raise_for_status()
            buf = bytearray()
            for chunk in response.iter_bytes():
                buf.extend(chunk)
                if len(buf) > 1200000:
                    raise ValueError("Response too large")
            data: dict[str, Any] = json.loads(buf)
            return data

    if get("labels/" + label, fields="id,name").get("name") != LABEL:
        raise ValueError("Unexpected label")
    jobs: dict[str, Listing] = {}
    selected = get(
        "messages", labelIds=label, maxResults="20", fields="messages/id,nextPageToken"
    )
    for item in selected.get("messages", [])[:20]:
        mid = item["id"]
        if not re.fullmatch("[0-9a-fA-F]{1,64}", mid):
            continue
        path = "messages/" + mid
        meta = get(
            path,
            format="metadata",
            metadataHeaders="From",
            fields="id,labelIds,sizeEstimate,payload/headers",
        )
        if (
            label not in meta.get("labelIds", [])
            or meta.get("sizeEstimate", 1000000) > 500000
        ):
            continue
        headers = [
            h["value"]
            for h in meta.get("payload", {}).get("headers", [])
            if h["name"].lower() == "from"
        ]
        if len(headers) != 1:
            continue
        sender = parseaddr(headers[0])[1].lower()
        provider = senders.get(sender, "")
        domain = sender.partition("@")[2]
        if provider not in DOMAINS or not (
            domain == DOMAINS[provider] or domain.endswith("." + DOMAINS[provider])
        ):
            continue
        msg = get(
            path,
            format="full",
            fields="id,labelIds,internalDate,payload(mimeType,filename,body/data,parts)",
        )
        if msg.get("id") != mid or label not in msg.get("labelIds", []):
            continue
        part = plain_part(msg.get("payload", {}))
        if not part:
            continue
        msg["payload"] = part
        msg["live"] = True
        for job in parse_alerts([msg], label, {mid: provider}):
            # Alerts cannot prove original dates, and receipt is never a substitute.
            jobs.setdefault(
                job.external_id,
                job.model_copy(
                    update={
                        "posted": None,
                        "restrictions": "Email alert / verify employer evidence",
                    }
                ),
            )
    if selected.get("nextPageToken"):
        print(
            "Alert batch capped at 20. Older labelled messages remain unread by this run."
        )
    return list(jobs.values())


def read() -> list[Listing]:
    prefs = json.loads((PRIVATE / "gmail-alerts.json").read_text(encoding="utf8"))
    token = token_request(
        {
            **credentials(),
            "grant_type": "refresh_token",
            "refresh_token": protect(TOKEN.read_text(encoding="ascii"), True),
        }
    )
    with httpx.Client(
        base_url="https://gmail.googleapis.com/gmail/v1/users/me/",
        headers={"Authorization": "Bearer " + token["access_token"]},
        timeout=20,
        trust_env=False,
        follow_redirects=False,
    ) as api:
        label = prefs.get("labelId")
        if not label:
            labels = (
                api.get("labels", params={"fields": "labels(id,name)"})
                .raise_for_status()
                .json()
            )
            label = next(row["id"] for row in labels["labels"] if row["name"] == LABEL)
        return read_label(api, label, prefs["senders"])


if __name__ == "__main__":
    try:
        connect()
    except Exception:  # noqa: BLE001 - avoid OAuth secrets in errors
        raise SystemExit(
            "Connection unavailable. Check local Desktop client, existing grant, consent and callback."
        ) from None
