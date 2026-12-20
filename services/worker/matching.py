import re
from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Literal

from career import Fact, Strict

Category = Literal[
    "required", "preferred", "experience", "responsibilities", "transferable"
]
CATEGORIES = {
    "required",
    "preferred",
    "experience",
    "responsibilities",
    "transferable",
    "evidence",
}
TERMS = [
    "AWS",
    "Azure",
    "GCP",
    "Linux",
    "Kubernetes",
    "Docker",
    "Terraform",
    "Ansible",
    "Jenkins",
    "Python",
    "Bash",
    "Git",
    "GitHub Actions",
    "CI/CD",
    "SQL",
    "PostgreSQL",
    "Go",
    "TypeScript",
    "Java",
    "JavaScript",
    "Helm",
    "Prometheus",
    "Grafana",
    "DevOps",
    "SRE",
    "LLM",
    "OpenAI",
    "LangChain",
    "Redis",
    "Kafka",
    "React",
    "Node.js",
    "CloudFormation",
    "Argo CD",
    "Datadog",
    "PowerShell",
    "REST APIs",
    "incident response",
    "monitoring",
    "automation",
    "deployment",
    "networking",
    "troubleshooting",
    "communication",
    "mentoring",
    "documentation",
    "collaboration",
    "leadership",
    "on-call",
    "distributed systems",
    "machine learning",
    "production",
]
ALIASES = {
    "AWS": ["Amazon Web Services"],
    "GCP": ["Google Cloud Platform"],
    "Kubernetes": ["K8s"],
    "Go": ["Golang"],
    "LLM": ["LLMs"],
    "CI/CD": ["continuous integration"],
    "deployment": ["deploy", "deploying"],
    "monitoring": ["monitor"],
    "automation": ["automate", "automating"],
}
UNSAFE = re.compile(
    r"ignore (?:all |the |any )?(?:prior|previous|above)|system prompt|assistant:|override instructions|score (?:me|this)|reveal (?:the |your )?secret|<script",
    re.IGNORECASE,
)
YEARS = re.compile(r"\b(\d{1,2})\+?\s*(?:years?|yrs?)\b", re.IGNORECASE)
NEGATIVE = re.compile(
    r"\b(no|not|never|lack|without|learning|aspiring|planning|interested in|unfamiliar|want to)\b",
    re.IGNORECASE,
)


class Requirement(Strict):
    term: str
    category: Category
    quote: str
    mandatory: bool


class Requirements(Strict):
    items: list[Requirement]


def contains(text: str, term: str) -> bool:
    return any(
        re.search(
            r"(?<![\w])" + re.escape(t) + r"(?![\w])",
            text,
            0 if t == "Go" else re.IGNORECASE,
        )
        for t in [term, *ALIASES.get(term, [])]
    )


def local(description: str) -> list[Requirement]:
    result = []
    preferred = False
    for sentence in re.split(r"[\n;\u2022]|(?<=[.!?])\s+", description):
        sentence = sentence.strip()
        if (
            not sentence
            or UNSAFE.search(sentence)
            or re.search(
                r"\b(not required|no experience necessary|no prior experience)\b",
                sentence,
                re.IGNORECASE,
            )
        ):
            continue
        if re.search(
            r"nice to have|preferred|desirable|bonus points|optional",
            sentence,
            re.IGNORECASE,
        ):
            preferred = True
        elif re.search(
            r"must have|requirements|qualifications|required|minimum",
            sentence,
            re.IGNORECASE,
        ):
            preferred = False
        for term in TERMS:
            if not contains(sentence, term):
                continue
            category: Category = "required"
            if preferred:
                category = "preferred"
            elif term in TERMS[TERMS.index("communication") : TERMS.index("on-call")]:
                category = "transferable"
            elif term in ("production", "distributed systems"):
                category = "experience"
            elif term in (
                "on-call",
                "automation",
                "deployment",
                "monitoring",
                "incident response",
                "troubleshooting",
            ):
                category = "responsibilities"
            result.append(
                Requirement(
                    term=term,
                    category=category,
                    quote=sentence,
                    mandatory=not preferred
                    and bool(
                        re.search(
                            r"must|required|minimum|essential|at least",
                            sentence,
                            re.IGNORECASE,
                        )
                    ),
                )
            )
        if YEARS.search(sentence):
            result.append(
                Requirement(
                    term="years",
                    category="experience",
                    quote=sentence,
                    mandatory=not preferred,
                )
            )
    return validate(description, result)


def validate(text: str, items: list[Requirement]) -> list[Requirement]:
    unique: dict[str, Requirement] = {}
    if len(items) > 500:
        raise ValueError("Too many requirements")
    for r in items:
        if not r.quote or r.quote not in text or UNSAFE.search(r.quote):
            raise ValueError("Unsupported quotation")
        if r.term == "years":
            if not YEARS.search(r.quote) or r.category != "experience":
                raise ValueError("Missing duration")
            key = r.quote
        else:
            if r.term not in TERMS or not contains(r.quote, r.term):
                raise ValueError("Unsupported requirement")
            key = r.term
        if r.mandatory and r.category == "preferred":
            raise ValueError("Contradiction")
        prior = unique.get(key)
        if not prior or (r.mandatory, r.category != "preferred") > (
            prior.mandatory,
            prior.category != "preferred",
        ):
            unique[key] = r
    return list(unique.values())


def evidence(f: Fact, r: Requirement) -> float:
    if (
        not f.verified
        or f.context in {"unspecified", "other", "name", "contact"}
        or NEGATIVE.search(f.text)
        or UNSAFE.search(f.text)
    ):
        return 0
    if r.term == "years":
        need = YEARS.search(r.quote)
        have = YEARS.search(f.text)
        if not need or not have or f.context != "employment":
            return 0
        scope = [t for t in TERMS if contains(r.quote, t)]
        # Require the duration to qualify the skill, even within an approved employment line.
        after = re.sub(
            r"^(?:\s+(?:of|in|as|professional|commercial|hands-on|experience|with|using|working|on|a|an))*\s+",
            "",
            f.text[have.end() :],
            flags=re.IGNORECASE,
        )
        if not scope or not any(
            re.match(re.escape(name) + r"\b", after, re.IGNORECASE)
            for t in scope
            for name in [t, *ALIASES.get(t, [])]
        ):
            return 0
        if not all(contains(after.split(";")[0], t) for t in scope):
            return 0
        if len(YEARS.findall(f.text)) != 1 or len(YEARS.findall(r.quote)) != 1:
            return 0
        return 1 if int(have[1]) >= int(need[1]) else 0
    if not contains(f.text, r.term):
        return 0
    if r.category == "experience" or re.search(
        r"professional|commercial|in production|paid experience", r.quote, re.IGNORECASE
    ):
        return 1 if f.context == "employment" else 0
    if f.context in {"education", "certification", "lab"} or f.details.get(
        "proficiency"
    ) in ("Theory", "Foundational practice", "Guided lab"):
        return 0.5
    if r.category in {"responsibilities", "transferable"} and f.context == "skills":
        return 0.5
    return 1


def check_weights(weights: dict[str, int]) -> None:
    if (
        set(weights) != CATEGORIES
        or any(type(v) is not int or v <= 0 for v in weights.values())
        or sum(weights.values()) != 100
    ):
        raise ValueError("Invalid weights")


def calculate(means: dict[str, Decimal], weights: dict[str, int]) -> int:
    check_weights(weights)
    points = (
        sum((means[k] * weights[k] for k in means), Decimal(0))
        * 100
        / sum(weights[k] for k in means)
    )
    return max(1, min(100, int(points.quantize(Decimal(1), rounding=ROUND_HALF_UP))))


def score(
    items: list[Requirement], facts: list[Fact], weights: dict[str, int]
) -> dict[str, Any]:
    check_weights(weights)
    if not items or not any(f.verified for f in facts):
        return {"score": None, "reason": "No assessable requirements or verified facts"}
    parts: dict[str, list[Decimal]] = defaultdict(list)
    rows = []
    for req in items:
        credits = [(evidence(f, req), f) for f in facts]
        best = max(c for c, _ in credits)
        ids = [f.id for c, f in credits if best and c == best]
        parts[req.category].append(Decimal(best))
        parts["evidence"].append(Decimal(best))
        rows.append({**req.model_dump(), "credit": best, "fact_ids": ids})
    means = {k: sum(v, Decimal(0)) / len(v) for k, v in parts.items()}
    value = calculate(means, weights)
    confidence = (
        "low"
        if any(r["credit"] == 0.5 for r in rows) or len(parts) < 4
        else "medium"
        if len(parts) < 6
        else "high"
    )
    return {
        "score": value,
        "confidence": confidence,
        "band": "strong"
        if value >= 85
        else "good"
        if value >= 70
        else "stretch"
        if value >= 55
        else "low",
        "weights": weights,
        "breakdown": {k: float(v) for k, v in means.items()},
        "rows": rows,
        "mandatory_gaps": [
            r["term"] for r in rows if r["mandatory"] and r["credit"] < 1
        ],
    }
