"""Local term overlap. No proof of experience or eligibility is implied."""

import os
import re
from typing import Any

import httpx
from matching import ALIASES, NEGATIVE, TERMS, UNSAFE

EXTRA = [
    "Azure Monitor",
    "Azure DevOps",
    "Key Vault",
    "Azure Container Registry",
    "Azure Container Instances",
    "Log Analytics",
    "Huawei Cloud",
    "DNS",
    "TLS",
    "SSL",
    "Linux",
    "Windows",
    "Supabase",
    "Next.js",
    "Express.js",
    "Tailwind CSS",
    "Vercel",
    "Prisma",
    "Cloudinary",
    "Stripe",
    "GitHub",
    "GitLab",
    "Bitbucket",
    "Jira",
    "TCP/IP",
    "VPN",
    "IAM",
    "CloudWatch",
    "EKS",
    "ECS",
    "AKS",
    "EC2",
    "S3",
    "Lambda",
    "MySQL",
    "MongoDB",
    "DynamoDB",
    "Elasticsearch",
    "Nginx",
    "Apache",
    "C#",
    "C++",
    "Rust",
    "PHP",
    "Ruby",
    "Rails",
    "Angular",
    "Vue.js",
    "Django",
    "FastAPI",
    "Flask",
    "Spring Boot",
    ".NET",
    "Laravel",
    "Spark",
    "Airflow",
    "Snowflake",
    "Power BI",
    "Tableau",
    "OpenStack",
    "Ubuntu",
    "Pulumi",
    "OpenShift",
    "VMware",
    "Infrastructure as Code",
    "GitOps",
    "microservices",
    "load balancing",
    "security",
    "observability",
    "logging",
    "debugging",
    "technical support",
    "system administration",
    "cloud computing",
    "containers",
    "serverless",
    "virtual networks",
    "firewalls",
    "cloud infrastructure",
    "disaster recovery",
    "data engineering",
    "MLOps",
    "DevSecOps",
    "unit testing",
    "integration testing",
    "Agile",
    "Scrum",
]
ALIASES_LOCAL = {
    **ALIASES,
    "CI/CD": ["CI CD", "CI-CD"],
    "PostgreSQL": ["Postgres"],
    "REST APIs": ["REST API", "RESTful APIs"],
    "Infrastructure as Code": ["IaC"],
    "GCP": ["Google Cloud", "Google Cloud Platform"],
    "Node.js": ["NodeJS"],
    "Next.js": ["NextJS"],
}
PATTERNS = {
    t: re.compile(
        r"(?<![\w])(?:"
        + "|".join(re.escape(a) for a in [t, *ALIASES_LOCAL.get(t, [])])
        + r")(?![\w])",
        re.IGNORECASE if t != "Go" else 0,
    )
    for t in TERMS + EXTRA
}


def terms(text: str, cv: bool = False) -> set[str]:
    plain = re.sub(r"https?://\S+|\S+@\S+", " ", text, flags=re.IGNORECASE)
    if cv:
        plain = "\n".join(
            line
            for line in plain.splitlines()
            if not NEGATIVE.search(line.replace("machine learning", ""))
            and not UNSAFE.search(line)
        )
    return {term for term, pattern in PATTERNS.items() if pattern.search(plain)}


def overlap(known: set[str], description: str) -> dict[str, Any]:
    wanted = terms(description)
    found = known & wanted
    return {
        "coverage": 100 * len(found) // len(wanted) if len(wanted) >= 4 else None,
        "present": sorted(found),
        "missing": sorted(wanted - known),
    }


def compare(client: httpx.Client, profile: dict[str, Any]) -> int:
    known = terms(
        "\n".join(
            f["text"]
            for f in profile["facts"]
            if f["context"] not in ("name", "contact", "other", "unspecified")
            and f.get("verified") is True
            and f.get("status") in (None, "confirmed")
        ),
        True,
    )
    offset = 0
    while True:
        rows = (
            client.get(
                "rest/v1/ranked_discovery",
                params={
                    "select": "id,revision,current_data",
                    "or": "(decision.eq.Eligible,decision.like.Verify*)",
                    "order": "id",
                    "offset": offset,
                    "limit": 50,
                },
            )
            .raise_for_status()
            .json()
        )
        records = [
            dict(
                job_id=r["id"],
                profile_id=profile["id"],
                revision=r["revision"],
                **overlap(known, r["current_data"]["description"] or ""),
            )
            for r in rows
        ]
        if records:
            client.post(
                "rest/v1/keyword_comparisons",
                json=records,
                headers={"Prefer": "resolution=merge-duplicates"},
            ).raise_for_status()
        offset += len(rows)
        if len(rows) < 50:
            return offset


if __name__ == "__main__":
    with httpx.Client(
        base_url="http://127.0.0.1:54321/",
        trust_env=False,
        timeout=30,
        headers={
            "apikey": os.environ["SUPABASE_PUBLISHABLE_KEY"],
            "Authorization": "Bearer " + os.environ["OWNER_TOKEN"],
        },
    ) as client:
        profiles = client.get("rest/v1/current_profile").raise_for_status().json()
        if profiles:
            print("Compared", compare(client, profiles[0]), "listings locally")
