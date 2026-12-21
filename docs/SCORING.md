# Matching and truthfulness

Migration 01800 uses a rolling 336-hour default. A saved publication window overrides it. Aging does not imply closure. Verify stored role and geographic decisions before treating pre-migration listings as qualified.


Hard gates: irrelevant role, internship, confirmed closed/expired, original age beyond the selected window, explicitly incompatible location or authorization. Date-only and ambiguous timestamps require conservative precision handling. Keep original publication date, update date and first discovery separate; a recent update or repost is not proof of fresh publication. Unknown original dates remain Needs Verification. Store UTC, display Africa/Lagos. Recheck posting/apply links before preparing packages where feasible; source failure is not closure.

Scoring initial weights:
- Required technical qualifications 35
- Preferred technical qualifications 15
- Experience and scope/seniority 20
- Responsibilities alignment 15
- Transferable engineering skills 10
- Evidence strength 5

Compute deterministic, versioned score in code from structured requirement assessments and verified fact IDs. Suggested exact=1, supported partial=0.5, missing/unknown=0. Separate project/lab evidence from commercial experience; no years-of-experience invention. Document absent-category treatment (e.g. redistribute absent weights across assessed categories and lower confidence, never silently give full points); avoid double-counting. Mandatory gaps/deal-breakers separate from score; explicit disqualifier blocks eligibility or ready package as appropriate. Assessed jobs get integer 1–100, confidence label, match/gap explanation and breakdown. This is not employer ATS score or hiring probability. Bands 85+ strong, 70–84 good, 55–69 stretch, 1–54 low fit. Keep all eligible jobs visible. Suggested auto-generation threshold >=75 and 10/day initially, configurable including all eligible jobs under explicit cost cap; other jobs remain available/backlogged.

Fact bank: import original CV as immutable private file; extract draft structured skills, employment, dates/titles, independent vs professional projects, metrics, certifications, education and links. User reviews/confirms facts. GitHub/blog/portfolio evidence optional with permission and verification; repository dependency is not proof a skill was personally used. Claim references verified fact IDs and provenance. Draft facts cannot support ready exports.

Automatically select/reorder exact verified fields and approved bullet variants. AI can propose new summary/bullet wording as draft; show supporting fact IDs and change diff; code checks skills/entities/metrics/dates/titles/certifications and project vs employment context. Unsupported claims block ready documents. A semantic validator cannot guarantee arbitrary prose is truthful, so novel rephrasing must be approved before ready export. Preserve original CV and versioned output; no fabricated credentials/jobs/years/metrics, fake keywords or invisible text. Render and validate both PDF and DOCX. Do not mark failed validation/rendering ready.

Adapted from [the build guide](../CareerOps_AI_Codex_Build_Guide.md). These are requirements. See [progress](PROGRESS.md) for implementation status.

## Proposed rubric v1 calculation

Extract distinct requirements with source quotes. Assign each to one category and average its verified credits within that category. Assess evidence strength separately from skill coverage using provenance and context. Give full evidence credit for directly verified support, half for indirect verified support and zero for unsupported claims. Never count the same requirement twice.

For each present category multiply its mean by the specified weight. Divide the sum by the total present weight, multiply by 100, round half up and clamp assessed results to 1–100. Omit a category only when the listing genuinely lacks that criterion. Missing candidate evidence earns zero and keeps the criterion in the denominator. Extraction failure or no assessable requirements leaves the job pending.

Proposed confidence is high for complete, unambiguous assessment, medium when categories are absent and low when evidence or interpretation remains ambiguous. Record reasons. Confidence cannot override an eligibility decision. Version changes to weights, credit rules or rounding.

Example with all categories present in rubric order and means of 1, 0, 0.5, 1, 1 and 1 yields 75. If the employer lists no preferred qualifications, the same remaining evidence gives 75/85 × 100, rounded to 88 with reduced confidence.

## Phase C implementation

The default mock extractor uses a fixed vocabulary, aliases and sentence cues from matching.py. It can miss unfamiliar qualifications, misinterpret prose or treat a mention as a requirement. Read the quoted listing before relying on a match. The optional [Responses structured output](https://developers.openai.com/api/docs/guides/structured-outputs) adapter requests the same requirement schema. It cannot score jobs or approve facts. Code checks vocabulary, quotes and schema and rejects suspicious text. These checks do not guarantee correct interpretation.

The score uses the positive integer weights in config/weights.json, which must total 100. Save a new profile version after changing confirmations. Re-run scoring after changing weights or discovering jobs. The stored rubric includes the v1 algorithm, provider/model and a weight fingerprint. Repeating the same profile, listing and rubric reuses the stored match. Switching back selects the prior result. Changed listing content or profile versions hide stale scores.

A confirmed literal skill earns full credit where context permits. Lab, certificate or education evidence gets partial skill credit. A skill list alone gets at most partial responsibility credit. Professional requirements need employment evidence. Duration requires explicit years tied to the same technology in a confirmed employment line. Never sum periods or infer years from unrelated dates. Unverified, negated or unclassified evidence earns no credit. The evidence component averages the strongest permitted evidence credit per requirement. Confidence is low with any partial evidence or fewer than four assessed categories, medium with four or five complete categories and high with all six and no partial credits. This measures assessment coverage. The score measures fit.

Only Eligible jobs are scored. Missing critical requirements remain visible even for a high score. Pending jobs sort after scored jobs. Neither provider automatically prepares or submits applications.

## Duty-based discovery · 21 December 2026

Search phrases guide retrieval. New automated and manually captured opportunities are assessed locally without a title allowlist. Both categories require duties supported by approved evidence. Direct fit requires employment evidence for a core operational duty. Adjacent / pathway explains how a matching duty could build on transferable experience. Project work, skills and labs never establish professional tenure. Version changes suppress stale fit explanations. Compatibility, geography, work authorization and publication confidence remain separate. No internal transfer or progression is assumed.
