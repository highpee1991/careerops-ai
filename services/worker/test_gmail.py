import base64
import json
import sys
from pathlib import Path

import gmail_reader as mail
import httpx
import pytest
from discover import observation
from listings import Listing


def fixture_batch() -> list[Listing]:
    """Transport fixture shared with the rollback database ingestion check."""

    def handler(req: httpx.Request) -> httpx.Response:
        assert req.method == "GET"
        path = req.url.path
        if path == "/labels/Label_1":
            return httpx.Response(200, json={"id": "Label_1", "name": mail.LABEL})
        if path == "/messages":
            assert req.url.params["labelIds"] == "Label_1"
            assert req.url.params["maxResults"] == "20"
            return httpx.Response(200, json={"messages": [{"id": k} for k in "abcdef"]})
        mid = path.split("/")[-1]
        data = {
            "id": mid,
            "labelIds": ["Label_1"],
            "internalDate": "1700000000000",
            "sizeEstimate": 600000 if mid == "c" else 5000,
        }
        if req.url.params["format"] == "metadata":
            sender = "unapproved@example.org" if mid == "b" else "alerts@indeed.com"
            return httpx.Response(
                200,
                json={
                    **data,
                    "payload": {"headers": [{"name": "From", "value": sender}]},
                },
            )
        assert mid in "adef"
        html = "".join(
            f'<a href="https://ng.indeed.com/viewjob?jk=demo{i}&amp;tracking=private">Support Engineer {i}</a><p>Example Group</p><p>Lagos</p>'
            for i in range(2)
        )
        if mid == "e":
            html = "<p>Unrecognized template</p>"
        part = {
            "mimeType": "text/html",
            "body": {
                "data": base64.urlsafe_b64encode(html.encode()).decode().rstrip("=")
            },
        }
        if mid == "d":
            part["filename"] = "attachment.html"
        return httpx.Response(
            200,
            json={**data, "payload": {"mimeType": "multipart/mixed", "parts": [part]}},
        )

    with httpx.Client(
        base_url="https://example.org/", transport=httpx.MockTransport(handler)
    ) as client:
        return mail.read_label(client, "Label_1", {"alerts@indeed.com": "Indeed"})


def test_batch_diagnostics(capsys: pytest.CaptureFixture[str]) -> None:
    jobs = fixture_batch()
    log = capsys.readouterr().out
    for field in (
        "labelled=6",
        "sender_not_approved=1",
        "oversized=1",
        "no_supported_body=1",
        "no_valid_listing_or_public_url=1",
        "messages_with_jobs=2",
        "repeated_link=2",
    ):
        assert field in log
    assert len(jobs) == 2
    for job in jobs:
        record = observation(job, {})
        assert record["rule"] == "Verify restrictions"
        assert not record["opportunity"]["category"]
    assert all(v.posted is None and v.message_hash for v in jobs)
    assert "@" not in log and "Engineer" not in log and "https" not in log
    assert "private" not in json.dumps([observation(j, {}) for j in jobs])


def test_desktop_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    private = tmp_path / "private"
    private.mkdir()
    monkeypatch.setattr(mail, "PRIVATE", private)
    config = tmp_path / "config"
    config.mkdir()
    data = {"client_id": "fixture", "client_secret": "dummy"}
    (config / "client_secret.json").write_text(json.dumps({"installed": data}))
    assert mail.credentials() == data
    (private / "gmail-client.json").write_text("{}")
    with pytest.raises(KeyError):
        mail.credentials()


@pytest.mark.parametrize(
    "sender",
    [
        "*@indeed.com",
        "test@fakeindeed.com",
        "test@linkedin.com",
        "test@indeed.com.invalid",
    ],
)
def test_sender(sender: str) -> None:
    with pytest.raises(ValueError):
        mail.validate({"account": "owner@example.org", "senders": {sender: "Indeed"}})


def test_wrong_mailbox_stops_before_labels(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    token = tmp_path / "dummy"
    token.write_text("fixture")
    monkeypatch.setattr(mail, "TOKEN", token)
    monkeypatch.setattr(mail, "settings", lambda: {"account": "owner@example.org"})
    monkeypatch.setattr(mail, "protect", lambda *args: "dummy")
    monkeypatch.setattr(mail, "credentials", dict)
    monkeypatch.setattr(mail, "token_request", lambda data: {"access_token": "dummy"})

    def handler(request: httpx.Request) -> httpx.Response:
        assert request.url.path == "/profile"
        assert request.url.params["fields"] == "emailAddress"
        return httpx.Response(200, json={"emailAddress": "other@example.org"})

    monkeypatch.setattr(
        mail,
        "mailbox",
        lambda token: httpx.Client(
            base_url="https://example.org/", transport=httpx.MockTransport(handler)
        ),
    )
    with pytest.raises(ValueError, match="Unexpected mailbox"):
        mail.read()


def test_setup(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(mail, "PRIVATE", tmp_path)
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    entries = iter(["Owner@example.org", "notice@alerts.indeed.com", ""])
    monkeypatch.setattr("builtins.input", lambda prompt: next(entries))
    mail.setup()
    assert mail.settings() == {
        "account": "owner@example.org",
        "senders": {"notice@alerts.indeed.com": "Indeed"},
    }
    with pytest.raises(SystemExit):
        mail.setup()
