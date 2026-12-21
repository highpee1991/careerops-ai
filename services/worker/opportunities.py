"""Local discovery evidence. Never transmit candidate data or infer career progression."""

import re
from typing import Any

from keywords import terms
from listings import Listing, gate
from matching import NEGATIVE, UNSAFE, YEARS

# Patterns describe work, not job titles. Named technologies also match independently.
ACTIVITIES = {
    "Copilot Studio": r"(?:microsoft )?copilot studio",
    "Microsoft Foundry": r"microsoft (?:ai )?foundry|azure ai foundry",
    "Power Automate": r"(?:microsoft )?power automate",
    "cloud infrastructure": r"cloud (?:infrastructure|resources|services|environments)|virtual machines?|infrastructure as code|kubernetes clusters?",
    "release automation": r"ci[/ -]?cd|release pipelines?|deployment pipelines?|software releases?|release management",
    "service reliability": r"incident response|production incidents?|service reliability|observability|on-call|outages?",
    "systems administration": r"systems? administration|linux servers?|windows servers?|active directory|user accounts?|server administration",
    "technical support": r"(?:it|technical|application|desktop|production|software|end.user|help.?desk) support|support tickets?|software issues?|hardware issues?|help.?desk|troubleshoot(?:ing|ed)? (?:software|network|application|hardware|linux|server)\w*",
    "software testing": r"test (?:cases?|plans?|scripts?|automation|suites?)|automated tests?|regression test\w*|software testing|quality assurance|software defects?",
    "software development": r"software development|web applications?|rest(?:ful)? apis?|software features?|backend services?|frontend components?",
    "IT operations": r"it operations|it services?|technology operations|it infrastructure|it assets?|it systems?",
    "technical leadership": r"(?:engineering|it|technical|software|support) teams?|teams? of (?:software )?engineers|it leadership|technical staff",
    "project delivery": r"(?:software|it|technical|technology|infrastructure) projects?|project delivery|project management|project timelines?",
    "application operations": r"(?:maintain|deploy|monitor|support|troubleshoot)\w* (?:production |business )?(?:software )?applications?\b(?! to\b)|production systems?",
    "access administration": r"access control|access management|permissions?|identity management|user provisioning",
    "network operations": r"network (?:devices?|operations|connectivity|infrastructure|services?|administration)|routers?|switches?",
}
WORK = {
    k: re.compile(r"\b(?:" + v + r")\b", re.IGNORECASE) for k, v in ACTIVITIES.items()
}
ACTION = re.compile(
    r"\b(?:build|built|create|maintain|operate|manag|administ|troubleshoot|resolv|diagnos|fix|support|implement|configure|deploy|automat|provision|monitor|investigat|respond|own|run|test|develop|debug|write|design|deliver|lead|led|supervis|coordinat|oversee|mentor|provid|perform|execut|triage|install|repair|handle|assist|improv|ensure|plan|track|optimis|optimiz)\w*\b",
    re.IGNORECASE,
)
CORE = {
    "cloud infrastructure",
    "release automation",
    "service reliability",
    "AWS",
    "Azure",
    "GCP",
    "Kubernetes",
    "Terraform",
    "CI/CD",
    "Ansible",
    "CloudFormation",
    "GitHub Actions",
    "Docker",
}
GENERIC = {
    "communication",
    "leadership",
    "documentation",
    "collaboration",
    "production",
    "automation",
    "deployment",
    "DevOps",
    "SRE",
    "security",
    "monitoring",
    "mentoring",
    "machine learning",
    "Go",
    "troubleshooting",
    "LLM",
}
NONWORK = re.compile(
    r"\b(?:strategic partnerships?|(?:aws|azure|gcp|vendor|partner) relationships?|provisioned (?:aws )?workspace|track record of (?:selling|driving revenue))\b|"
    r"\b(?:selling|sell|marketing|advertis\w*|recruit\w*|sales|prospecting|payroll|brand awareness|cold calling|our clients|our product|we are a|we provide|customer relationships|commission targets?)\b",
    re.IGNORECASE,
)
SENIOR = re.compile(
    r"\b(?:senior|sr\.?|principal|staff|director|head of|lead|manager)\b", re.IGNORECASE
)
TECH_HINT = re.compile(
    r"\b(?:devops|mlops|sre|site reliability|linux|cloud infrastructure|backend|frontend|software|"
    r"technical support|platform engineering|IT support|IT operations|systems? admin\w*|"
    r"information technology|cybersecurity|network support|forward deployed|QA automation)\b",
    re.IGNORECASE,
)


def capabilities(text: str) -> set[str]:
    return (terms(text) - GENERIC) | {k for k, p in WORK.items() if p.search(text)}


def usefulness(category: str | None, matched: set[str], duties: set[str]) -> str:
    if not category:
        return ""
    skills = ", ".join(sorted(matched)[:3])
    if category == "Direct fit":
        return (
            "Applies established employment experience in "
            + ", ".join(sorted(matched & CORE)[:3])
            + "."
        )
    for capability, benefit in {
        "software testing": "defect isolation and safer releases",
        "technical support": "incident diagnosis and service restoration",
        "systems administration": "server operations and infrastructure maintenance",
        "technical leadership": "technical team coordination",
        "IT operations": "day-to-day service delivery",
        "project delivery": "planning and coordinating technical changes",
        "software development": "building and maintaining software",
        "release automation": "repeatable software delivery",
        "application operations": "hands-on production support",
    }.items():
        if capability in duties:
            return f"Could use {skills} while building experience in {benefit}."
    return f"Could provide practical experience applying {skills} to the duties below."


def approved(profile: dict[str, Any]) -> dict[str, set[str]]:
    known: dict[str, set[str]] = {}
    for fact in profile.get("facts", []):
        context = fact.get("context")
        if (
            fact.get("verified") is not True
            or fact.get("status") not in (None, "confirmed")
            or context
            not in {
                "employment",
                "skills",
                "project",
                "lab",
                "certification",
                "education",
            }
        ):
            continue
        for line in fact["text"].splitlines():
            if NEGATIVE.search(line) or UNSAFE.search(line):
                continue
            for skill in capabilities(line):
                known.setdefault(skill, set()).add(context)
    return known


def assess(
    j: Listing, known: dict[str, set[str]], profile_id: str | None
) -> tuple[str, dict[str, Any]]:
    location = gate(j, check_role=False)
    snippet = (j.provider_details or {}).get("snippet")
    text = j.description + "\n" + (snippet if isinstance(snippet, str) else "")
    # An alert stores no job duties. Its fixed privacy placeholder is not
    # evidence for either a recommendation or a definitive scope exclusion.
    if j.alert_source and j.message_hash:
        text = ""
    # A syndicator's title-only advert supplies no duties. Never use its title as proof.
    if (
        j.capture_source == "jooble"
        and not j.description
        and re.match(
            r"\s*we are recruiting to fill the position below:\s*job title:",
            text,
            re.IGNORECASE,
        )
        and not re.search(
            r"\b(?:responsibilities|duties|requirements)\b", text, re.IGNORECASE
        )
    ):
        text = ""
    duties: set[str] = set()
    required: set[str] = set()
    production_required: set[str] = set()
    examples: dict[str, str] = {}
    core_duties: set[str] = set()
    for clause in re.split(r"[;\n•]|[.!?]\s+", text):
        if (
            NEGATIVE.search(
                re.sub(r"\bmachine[- ]learning\b", "ML", clause, flags=re.IGNORECASE)
            )
            or UNSAFE.search(clause)
            or NONWORK.search(clause)
        ):
            continue
        if re.search(
            r"\b(?:must|required|requires?|experience with|proficien\w+|mandatory)\b",
            clause,
            re.IGNORECASE,
        ):
            required.update(capabilities(clause))
            if re.search(
                r"\bproduction (?:experience|solutions?|deployments?|systems?)\b",
                clause,
                re.IGNORECASE,
            ):
                production_required.update(capabilities(clause))
        for action in ACTION.finditer(clause):
            fragment = clause[action.start() : action.end() + 120]
            if re.match(
                r"(?:track record|development experience|management experience|leadership experience)\b",
                fragment,
                re.IGNORECASE,
            ):
                continue
            found = capabilities(fragment)
            if re.match(
                r"(?:deploy|automat|maintain|build|manag|operate|administ|configure|provision|implement|monitor|own|run|optim|troubleshoot)",
                fragment,
                re.IGNORECASE,
            ):
                core_duties.update(found & CORE)
            for skill in found:
                duties.add(skill)
                examples.setdefault(skill, fragment.strip()[:145])
    matched = duties & known.keys()
    # Channel managers may 'manage AWS' commercially without operating systems.
    commercial = (
        re.search(
            r"\b(?:strategic partnerships?|channel sales|alliances)\b",
            j.title,
            re.IGNORECASE,
        )
        and re.search(
            r"\b(?:partner.sourced pipeline|co.sell\w*|channel revenue|revenue targets?)\b",
            text,
            re.IGNORECASE,
        )
        and not re.search(
            r"\b(?:deploy|administer|troubleshoot|provision|maintain|configure)\w*\b[^.;\n]{0,70}\b(?:servers?|infrastructure|networks?|applications?|clusters?|pipelines?)\b",
            text,
            re.IGNORECASE,
        )
    )
    if commercial:
        matched.clear()
    required_gaps = required - known.keys()
    production_gaps = {
        s for s in production_required if "employment" not in known.get(s, set())
    }
    risks = []
    if production_gaps:
        risks.append(
            "Verify production experience with "
            + ", ".join(sorted(production_gaps)[:8])
        )
    years = YEARS.search(text)
    if years:
        risks.append(
            f"Verify the {years[0]} experience requirement. Tenure is not inferred."
        )
    if SENIOR.search(j.title):
        risks.append(
            "Check seniority and scope of responsibility against your employment history."
        )
    if j.provider_details:
        risks.append("Partial posting. Check the complete requirements.")
    if required_gaps:
        risks.append(
            "Requirements without approved evidence: "
            + ", ".join(sorted(required_gaps)[:8])
        )
    if location.startswith("Verify"):
        risks.append(
            "Confirm Nigerian eligibility and any work authorization restrictions."
        )
    employed = {s for s in matched if "employment" in known[s]}
    leadership = any(
        "employment" in known.get(s, set())
        for s in ("technical leadership", "IT operations", "project delivery")
    )
    level_gap = bool(
        SENIOR.search(j.title)
        and (
            not employed
            or (
                re.search(
                    r"\b(manager|director|head of|lead)\b", j.title, re.IGNORECASE
                )
                and not leadership
            )
        )
    )
    direct = bool(
        core_duties & employed
        and not required_gaps
        and not production_gaps
        and not years
        and not level_gap
    )
    category = None
    rule = location
    if location not in {"Internship", "Incompatible location"}:
        if commercial:
            rule = "Outside scope"
        elif matched:
            category = "Direct fit" if direct else "Adjacent / pathway"
            if not employed:
                risks.append(
                    "No matching employment evidence. Skills, study and projects do not establish professional tenure."
                )
            if (
                years or required_gaps or production_gaps or level_gap
            ) and rule == "Eligible":
                rule = "Verify fit"
        elif (
            not TECH_HINT.search(j.title)
            and text.strip()
            and capabilities(text)
            <= {
                "Agile",
                "Scrum",
                "Tableau",
                "Power BI",
                "project delivery",
                "data engineering",
            }
            and not re.search(
                r"\b(?:technical|software|IT|infrastructure) projects?\b",
                text,
                re.IGNORECASE,
            )
        ):
            rule = "Outside scope"
        elif (
            duties
            or required
            or (
                not text.strip()
                and (
                    not j.provider_details
                    or TECH_HINT.search(j.title)
                    or capabilities(j.title)
                )
            )
            or (
                text.strip()
                and not NONWORK.search(text)
                and not NEGATIVE.search(text)
                and not UNSAFE.search(text)
                and (capabilities(text) or TECH_HINT.search(j.title))
            )
        ):
            risks.append(
                "Insufficient approved evidence for these duties. Review the full posting."
            )
            if rule == "Eligible":
                rule = "Verify fit"
        else:
            rule = "Outside scope"
    evidence = [
        {"capability": s, "contexts": sorted(known[s]), "duty": examples[s]}
        for s in sorted(matched, key=lambda x: (x not in CORE, x not in employed, x))[
            :6
        ]
    ]
    return rule, {
        "profile_id": profile_id,
        "category": category,
        "why": usefulness(category, employed if direct else matched, duties),
        "evidence": evidence,
        "location": location,
        "risks": risks,
        "unmatched": sorted(duties - known.keys())[:8],
    }
