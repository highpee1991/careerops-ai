"""Explicit Windows-only Gmail read. No scheduled or unattended mailbox access."""

import base64
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import time
import webbrowser
from collections import Counter
from collections.abc import Iterator
from email.utils import getaddresses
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
    path = PRIVATE / "gmail-client.json"
    if not path.exists():
        path = PRIVATE.parent / "config" / "client_secret.json"
    config = json.loads(path.read_text(encoding="utf8-sig"))["installed"]
    if not all(
        isinstance(config.get(k), str) and config[k].strip()
        for k in ("client_id", "client_secret")
    ):
        raise ValueError
    return {key: config[key] for key in ("client_id", "client_secret")}


def validate(prefs: dict[str, Any]) -> None:
    address = r"[a-z0-9._%+-]+@[a-z0-9-]+(?:\.[a-z0-9-]+)+"
    if not re.fullmatch(address, prefs["account"]) or prefs["account"].endswith(
        ".invalid"
    ):
        raise ValueError
    if "labelId" in prefs and not re.fullmatch(r"Label_[0-9]+", prefs["labelId"]):
        raise ValueError
    if not isinstance(prefs["senders"], dict) or not prefs["senders"]:
        raise ValueError
    for sender, provider in prefs["senders"].items():
        if (
            not re.fullmatch(address, sender)
            or provider not in DOMAINS
            or not ("." + sender.split("@")[1]).endswith("." + DOMAINS[provider])
        ):
            raise ValueError


def settings() -> dict[str, Any]:
    prefs: dict[str, Any] = json.loads(
        (PRIVATE / "gmail-alerts.json").read_text(encoding="utf8-sig")
    )
    validate(prefs)
    return prefs


def verify_account(api: httpx.Client, account: str) -> None:
    found = (
        api.get("profile", params={"fields": "emailAddress"})
        .raise_for_status()
        .json()
        .get("emailAddress")
    )
    if not isinstance(found, str) or found.lower() != account:
        raise ValueError("Unexpected mailbox")


def mailbox(token: str) -> httpx.Client:
    return httpx.Client(
        base_url="https://gmail.googleapis.com/gmail/v1/users/me/",
        headers={"Authorization": "Bearer " + token},
        timeout=20,
        trust_env=False,
        follow_redirects=False,
    )


def connect() -> None:
    prefs = settings()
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
    with mailbox(grant["access_token"]) as api:
        verify_account(api, prefs["account"])
    encrypted = protect(grant["refresh_token"])
    with TOKEN.open("x", encoding="ascii") as f:
        f.write(encrypted)
    print("Read-only grant saved for the current Windows user. No messages read.")


def body_parts(part: dict[str, Any], depth: int = 0) -> Iterator[dict[str, Any]]:
    if depth > 4 or part.get("filename") or part.get("body", {}).get("attachmentId"):
        return
    if any(
        h.get("name", "").lower() == "content-disposition"
        and h.get("value", "").lower().strip().startswith("attachment")
        for h in part.get("headers", [])
    ):
        return
    mime = part.get("mimeType", "").lower()
    if mime in ("text/plain", "text/html"):
        if part.get("body", {}).get("data"):
            yield part
    elif mime in ("multipart/alternative", "multipart/mixed", "multipart/related"):
        for child in part.get("parts", [])[:10]:
            yield from body_parts(child, depth + 1)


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
    stats: Counter[str] = Counter()
    for item in selected.get("messages", [])[:20]:
        stats["labelled"] += 1
        mid = item["id"]
        if not re.fullmatch("[0-9a-fA-F]{1,64}", mid):
            stats["invalid_id"] += 1
            continue
        path = "messages/" + mid
        meta = get(
            path,
            format="metadata",
            metadataHeaders="From",
            fields="id,labelIds,sizeEstimate,payload/headers",
        )
        if meta.get("id") != mid or label not in meta.get("labelIds", []):
            stats["label_or_id_changed"] += 1
            continue
        if meta.get("sizeEstimate", 1000000) > 500000:
            stats["oversized"] += 1
            continue
        headers = [
            h["value"]
            for h in meta.get("payload", {}).get("headers", [])
            if h["name"].lower() == "from"
        ]
        addresses = getaddresses(headers)
        if len(headers) != 1 or len(addresses) != 1:
            stats["invalid_sender"] += 1
            continue
        sender = addresses[0][1].lower()
        provider = senders.get(sender, "")
        domain = sender.partition("@")[2]
        if provider not in DOMAINS or not (
            domain == DOMAINS[provider] or domain.endswith("." + DOMAINS[provider])
        ):
            stats["sender_not_approved"] += 1
            continue
        stats["approved_sender"] += 1
        msg = get(
            path,
            format="full",
            fields="id,labelIds,internalDate,payload(mimeType,filename,body(data,attachmentId),parts)",
        )
        if msg.get("id") != mid or label not in msg.get("labelIds", []):
            stats["label_or_id_changed"] += 1
            continue
        formats = set()
        recognized = False
        unique: set[str] = set()
        for part in body_parts(msg.get("payload", {})):
            formats.add(part["mimeType"])
            envelope = {**msg, "payload": part, "live": True}
            for job in parse_alerts([envelope], label, {mid: provider}):
                recognized = True
                if job.external_id not in unique and len(unique) >= 25:
                    stats["message_limit"] += 1
                    continue
                unique.add(job.external_id)
                if job.external_id in jobs:
                    stats["repeated_link"] += 1
                    continue
                jobs[job.external_id] = job.model_copy(
                    update={
                        "posted": None,
                        "restrictions": "Email alert / verify employer evidence",
                    }
                )
        for mime in formats:
            stats[mime] += 1
        if not formats:
            stats["no_supported_body"] += 1
        elif not recognized:
            stats["no_valid_listing_or_public_url"] += 1
        else:
            stats["messages_with_jobs"] += 1
    print(
        "Gmail diagnostics (aggregate only)",
        " ".join(
            f"{k}={stats[k]}"
            for k in sorted(
                set(stats) | {"labelled", "approved_sender", "messages_with_jobs"}
            )
        ),
    )
    if selected.get("nextPageToken"):
        print(
            "Alert batch capped at 20. Older labelled messages remain unread by this run."
        )
    return list(jobs.values())


def read() -> list[Listing]:
    prefs = settings()
    token = token_request(
        {
            **credentials(),
            "grant_type": "refresh_token",
            "refresh_token": protect(TOKEN.read_text(encoding="ascii"), True),
        }
    )
    with mailbox(token["access_token"]) as api:
        verify_account(api, prefs["account"])
        label = prefs.get("labelId")
        if not label:
            labels = (
                api.get("labels", params={"fields": "labels(id,name)"})
                .raise_for_status()
                .json()
            )
            label = next(row["id"] for row in labels["labels"] if row["name"] == LABEL)
        return read_label(api, label, prefs["senders"])


def setup() -> None:
    path = PRIVATE / "gmail-alerts.json"
    if path.exists() or not sys.stdin.isatty():
        raise SystemExit(
            "Use a local terminal. Edit existing private/gmail-alerts.json manually."
        )
    account = (
        input("Expected primary Google email address (never enter a password): ")
        .strip()
        .lower()
    )
    senders: dict[str, str] = {}
    print(
        "Only enter approved job alert senders from LinkedIn, Indeed, MyJobMag or Jobberman."
    )
    while sender := input("Exact sender email (blank to finish): ").strip().lower():
        domain = sender.partition("@")[2]
        provider = next(
            (
                name
                for name, host in DOMAINS.items()
                if domain == host or domain.endswith("." + host)
            ),
            None,
        )
        if not provider:
            raise SystemExit("Unsupported sender. Settings were not saved.")
        senders[sender] = provider
    prefs = {"account": account, "senders": senders}
    validate(prefs)
    PRIVATE.mkdir(exist_ok=True)
    with path.open("x", encoding="utf8") as file:
        json.dump(prefs, file, indent=2)
    print("Saved private settings locally. No Google connection made.")


def check() -> int:
    ready = os.name == "nt"
    print("Windows encryption platform:", "available" if ready else "unsupported")
    for name, load in (
        ("Desktop OAuth client", credentials),
        ("Account and approved senders", settings),
    ):
        try:
            load()
            print(name, "configured")
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            ready = False
            print(name, "missing or invalid")
    print("Local grant file:", "present, unverified" if TOKEN.is_file() else "absent")
    return 0 if ready else 1


if __name__ == "__main__":
    try:
        if sys.argv[1:] == ["--check"]:
            raise SystemExit(check())
        if sys.argv[1:] == ["--setup"]:
            setup()
        elif sys.argv[1:] == ["--connect"]:
            connect()
        else:
            raise SystemExit("Choose --setup, --check or --connect.")
    except Exception:  # noqa: BLE001 - avoid OAuth secrets in errors
        raise SystemExit(
            "Connection unavailable. Check local Desktop client, existing grant, consent and callback."
        ) from None
