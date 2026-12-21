import base64

import pytest
from alerts import parse_alerts
from listings import Listing


def read(
    body: str, provider: str = "LinkedIn", mime: str = "text/html"
) -> list[Listing]:
    msg = {
        "labelIds": ["Label_1"],
        "id": "abc",
        "live": True,
        "internalDate": "1700000000000",
        "payload": {
            "mimeType": mime,
            "body": {
                "data": base64.urlsafe_b64encode(body.encode()).decode().rstrip("=")
            },
        },
    }
    return parse_alerts([msg], "Label_1", {"abc": provider})


@pytest.mark.parametrize(
    ("provider", "url", "card"),
    [
        (
            "Indeed",
            "https://ng.indeed.com/viewjob?jk=test123&src=tracking",
            "<a href='{url}'>Infrastructure Engineer</a><div>Example</div><div>Lagos</div>",
        ),
        (
            "Jobberman",
            "https://www.jobberman.com/listings/example-123",
            "<a href='{url}'>Infrastructure Engineer</a><p>Company: Example</p><p>Location: Lagos</p>",
        ),
        (
            "MyJobMag",
            "https://www.myjobmag.com/job/example-123",
            "<a href='{url}'>Infrastructure Engineer at Example</a><div>Lagos</div>",
        ),
        (
            "LinkedIn",
            "https://www.linkedin.com/comm/jobs/view/123?src=tracking",
            "<a href='{url}'><b>Infrastructure Engineer</b></a><p>Example &middot; Lagos</p>",
        ),
    ],
)
def test_cards(provider: str, url: str, card: str) -> None:
    first = card.format(url=url)
    second = card.format(url=url.replace("123", "456")).replace(
        "Infrastructure", "Support"
    )
    jobs = read(first + first + second, provider)
    assert [j.title for j in jobs] == ["Infrastructure Engineer", "Support Engineer"]
    assert all(
        j.company == "Example"
        and j.location == "Lagos"
        and j.posted is None
        and "tracking" not in j.url
        for j in jobs
    )


def test_private_and_misleading_html() -> None:
    card = '<a href="https://linkedin.com/jobs/view/123">Engineer</a><div>Example</div><p>Lagos</p>'
    for bad in [
        "<blockquote>" + card + "</blockquote>",
        "<div hidden>" + card + "</div>",
        card.replace("Example", "private@example.org"),
        card.replace("linkedin.com", "linkedin.com.invalid"),
        card.replace("jobs/view/123", "redirect"),
        card.replace("Lagos", "Unsubscribe"),
    ]:
        assert not read(bad)


def test_plain_digest() -> None:
    jobs = read(
        "Engineer\nExample\nLagos\nhttps://linkedin.com/jobs/view/123\nTester\nFixture\nAbuja\nhttps://linkedin.com/jobs/view/234",
        mime="text/plain",
    )
    assert [j.company for j in jobs] == ["Example", "Fixture"]


def test_no_unstructured_summary_or_quoted_alert() -> None:
    for prefix in ["Summary: confidential", "From: Private", "Phone 123456789"]:
        assert not read(
            f"{prefix}\nExample\nLagos\nhttps://linkedin.com/jobs/view/123",
            mime="text/plain",
        )
    assert not read(
        "On Monday wrote:\nTitle: Engineer\nCompany: Example\nLocation: Lagos\nhttps://linkedin.com/jobs/view/123",
        mime="text/plain",
    )
