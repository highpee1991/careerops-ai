import json
from typing import Any

import pytest
from discover import observation
from feeds import POLICY, collect
from search_providers import rotation
from test_discovery import job

PROFILE: dict[str, Any] = {
    "id": "synthetic-v1",
    "facts": [
        {
            "text": "Maintain Azure cloud infrastructure and Linux servers.",
            "verified": True,
            "context": "employment",
            "status": "confirmed",
        },
        {
            "text": "Lead technical teams and manage IT operations. Coordinate IT projects.",
            "context": "employment",
            "verified": True,
        },
        {
            "text": "Resolve software issues. Provide technical support.",
            "context": "employment",
            "verified": True,
        },
        {
            "text": "Build web applications with Python. Write automated tests.",
            "context": "project",
            "verified": True,
        },
        {"text": "Docker and CI/CD", "context": "lab", "verified": True},
        {"text": "AWS", "context": "employment", "verified": False},
        {
            "text": "Terraform",
            "context": "skills",
            "verified": True,
            "status": "disputed",
        },
        {"text": "Kubernetes", "context": "contact", "verified": True},
    ],
}


@pytest.mark.parametrize(
    "duties",
    [
        "Manage Azure relationships.",
        "Development experience in Azure.",
        "Track record with Azure.",
        "Manage strategic partnerships with Azure.",
    ],
)
def test_incidental_cloud_reference(duties: str) -> None:
    data = observation(job(title="Business partner", description=duties), PROFILE)
    assert data["rule"] in {"Outside scope", "Verify fit"}
    assert not data["opportunity"]["category"]
    assert not data["opportunity"]["evidence"]


def test_title_limits_worldwide_feed() -> None:
    data = observation(
        job(
            title="Platform Engineer | Sweden | Remote",
            location="Anywhere in the World",
            description="Deploy Azure.",
        ),
        PROFILE,
    )
    assert data["rule"] == "Incompatible location"


def test_production_requirements_survive_other_matches() -> None:
    for tools in ("Copilot Studio, Microsoft Foundry and Power Automate", "Docker"):
        result = observation(
            job(
                title="Automation Engineer",
                description=f"Deploy Azure. Required qualifications: demonstrated experience delivering production solutions using {tools}.",
            ),
            PROFILE,
        )
        assert result["rule"] == "Verify fit"
        assert result["opportunity"]["category"] != "Direct fit"
        assert any(
            "production experience" in risk for risk in result["opportunity"]["risks"]
        )


def test_historical_exceptions() -> None:
    commercial = observation(
        job(
            title="Cloud & Strategic Partnerships Manager",
            description="Manage Azure relationships. Drive co-selling and partner-sourced pipeline. Lead engineering teams.",
        ),
        PROFILE,
    )
    assert (
        commercial["rule"] == "Outside scope"
        and not commercial["opportunity"]["evidence"]
    )
    manager = observation(
        job(
            title="Engineering Manager - MLOps",
            description="Manage a distributed team of engineers building machine learning systems.",
        ),
        PROFILE,
    )
    assert manager["opportunity"]["category"] == "Adjacent / pathway"
    amer = observation(
        job(
            title="API Engineer",
            location="Remote, AMER",
            description="Develop Python services. Work from anywhere.",
        ),
        PROFILE,
    )
    assert amer["rule"] == "Incompatible location"


@pytest.mark.parametrize(
    ("title", "duties", "expected"),
    [
        ("Resource specialist", "Provision Azure infrastructure.", "Direct fit"),
        (
            "Quality analyst",
            "Write automated tests for web applications.",
            "Adjacent / pathway",
        ),
        ("Unexpected title", "Develop Python services.", "Adjacent / pathway"),
        (
            "Customer success technician",
            "Resolve software issues and support tickets.",
            "Adjacent / pathway",
        ),
        ("Service coordinator", "Manage IT operations.", "Adjacent / pathway"),
        ("Delivery officer", "Coordinate technical projects.", "Adjacent / pathway"),
        ("Team lead", "Lead technical teams.", "Adjacent / pathway"),
        (
            "Release coordinator",
            "Build CI/CD pipelines with Docker.",
            "Adjacent / pathway",
        ),
        ("Support specialist", "Administer Linux servers.", "Adjacent / pathway"),
    ],
)
def test_duties_not_title(title: str, duties: str, expected: str) -> None:
    data = observation(job(title=title, description=duties), PROFILE)
    fit = data["opportunity"]
    assert data["rule"] == "Eligible" and fit["category"] == expected
    assert fit["evidence"] and all(
        e["duty"] in duties and e["contexts"] for e in fit["evidence"]
    )
    assert fit["profile_id"] == PROFILE["id"]
    assert fit["why"] and any(e["capability"] in fit["why"] for e in fit["evidence"])
    assert "mobility" not in json.dumps(fit)


@pytest.mark.parametrize(
    ("duties", "rule"),
    [
        ("Sell AWS cloud products and manage sales targets.", "Outside scope"),
        ("Write marketing copy about Linux servers and DevOps.", "Outside scope"),
        ("Manage payroll and customer relationships using Azure.", "Outside scope"),
        ("We provide Azure cloud infrastructure.", "Outside scope"),
        ("Do not deploy Azure.", "Outside scope"),
        ("Provision AWS using Terraform and Kubernetes.", "Verify fit"),
        ("Azure experience required.", "Verify fit"),
        ("", "Verify fit"),
    ],
)
def test_no_unsupported_fit(duties: str, rule: str) -> None:
    data = observation(job(title="Cloud Engineer", description=duties), PROFILE)
    assert data["rule"] == rule
    assert not data["opportunity"]["category"] and not data["opportunity"]["evidence"]


@pytest.mark.parametrize(
    ("fields", "rule"),
    [
        ({"employment": "Internship"}, "Internship"),
        ({"location": "Remote", "remote": True}, "Verify location"),
        (
            {
                "location": "Worldwide",
                "remote": True,
                "restrictions": "US residents only",
            },
            "Incompatible location",
        ),
        ({"location": "Lagos", "arrangement": "hybrid"}, "Eligible"),
        ({"location": "Abuja", "arrangement": "onsite"}, "Eligible"),
        ({"location": "Worldwide", "remote": True}, "Eligible"),
        (
            {"title": "Director of Service", "description": "Develop Python services."},
            "Verify fit",
        ),
        (
            {"description": "Deploy Azure. Must have 6 years of Terraform experience."},
            "Verify fit",
        ),
    ],
)
def test_risks(fields: dict[str, Any], rule: str) -> None:
    data = observation(job(**{"description": "Deploy Azure.", **fields}), PROFILE)
    fit = data["opportunity"]
    assert data["rule"] == rule
    if rule == "Verify fit":
        assert fit["risks"] and fit["category"] != "Direct fit"
    if rule in ("Internship", "Incompatible location"):
        assert fit["category"] is None


def test_query_rotation(monkeypatch: pytest.MonkeyPatch) -> None:
    for source in ("jooble", "serpapi"):
        pool = ["a novel discipline", "service delivery", "quality assurance"]
        monkeypatch.setitem(POLICY[source], "queries", pool)
        pages = [rotation(source, i) for i in range(3)]
        assert all(len(page) == (3 if source == "jooble" else 2) for page in pages)
        assert all(any(q in item for page in pages for item in page) for q in pool)
        if source == "serpapi":
            assert all(
                a.endswith(" Nigeria") and b.startswith("remote ") for a, b in pages
            )


def test_board_does_not_drop_unfamiliar_title() -> None:
    payload = json.dumps(
        {
            "jobs": [
                {
                    "id": 1,
                    "jobTitle": "Test designer",
                    "companyName": "Example",
                    "url": "https://example.org/test",
                    "jobDescription": "Write automated tests.",
                }
            ]
        }
    ).encode()
    item = collect("jobicy", read=lambda *_: payload).items[0]
    evidence = observation(item, PROFILE)["opportunity"]["evidence"]
    assert evidence[0]["contexts"] == ["project"]


@pytest.mark.parametrize("source", ["jooble", "serpapi"])
def test_provider_runner_assessment(
    source: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    import discover
    import httpx
    from feeds import Result

    item = job(
        title="Product quality specialist",
        description="Write automated tests.",
        capture_source=source,
    )

    def mock_search(name: str, limit: int) -> Result:
        assert name == source and limit == 1
        return Result(items=[item], pages=1, seen=1)

    monkeypatch.setattr(discover, "search", mock_search)
    saved = []

    def handle(req: httpx.Request) -> httpx.Response:
        if req.method == "GET":
            return httpx.Response(200, json=[])
        if req.url.path.endswith("record_listings"):
            saved.extend(json.loads(req.content)["items"])
        return httpx.Response(200, json=[{"id": "sample"}])

    with httpx.Client(
        base_url="https://example.invalid/", transport=httpx.MockTransport(handle)
    ) as db:
        assert discover.store(db, source, {}, budget=[1], profile=PROFILE)
    assert saved[0]["rule"] == "Eligible"
    assert saved[0]["opportunity"]["category"] == "Adjacent / pathway"
    assert PROFILE["facts"][0]["text"] not in json.dumps(saved)


@pytest.mark.parametrize(
    ("title", "expected"),
    [
        ("Site Reliability Engineer at Example", "Verify fit"),
        ("DevOps and Automation Engineer", "Verify fit"),
        ("Civil Engineer", "Outside scope"),
        ("Software Engineering Intern", "Internship"),
    ],
)
def test_short_advert(title: str, expected: str) -> None:
    listing = job(
        title=title,
        capture_source="jooble",
        provider_details={
            "snippet": "We are recruiting to fill the position below: Job Title: "
            + title
            + " Location: Lagos"
        },
    )
    result = observation(listing, PROFILE)
    assert result["rule"] == expected
    assert (
        not result["opportunity"]["category"] and not result["opportunity"]["evidence"]
    )


def test_lekki_worksite() -> None:
    item = job(location="Lekki", description="Maintain Linux servers.")
    assert observation(item, PROFILE)["rule"] == "Eligible"


@pytest.mark.parametrize("tool", ["Agile", "Tableau", "Power BI"])
def test_tool_alone_does_not_establish_fit(tool: str) -> None:
    listing = job(
        title="Account Representative",
        description=f"Experience with {tool} is required.",
    )
    assert observation(listing, PROFILE)["rule"] == "Outside scope"
