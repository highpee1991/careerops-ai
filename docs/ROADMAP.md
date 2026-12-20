# Delivery order

## Current owner priorities after the 20 December audit

Use this sequence within existing phases. Historical checkpoints below remain evidence. D.1 is open. No authority to start E, provision services or deploy. [Manual tests](MANUAL_ACCEPTANCE_TESTS.md) define the owner checks. At each review update PROGRESS and HANDOFF with actual results, blockers and exact next action. Record design decisions before implementation.

| Order and existing scope | Objective and requirements | Evidence and blocker | Owner check and next action | Persistent record |
|---|---|---|---|---|
| 1 / D.1 review | Secure OAuth files and audit current behavior | 204 blobs checked, no likely OAuth matches. Seven-day SQL parity passed. Web client incompatible. | Review [audit](PRODUCT_AUDIT.md) and A1. Profile implementation authorized and delivered locally. | PRODUCT_AUDIT, FEATURE_INVENTORY |
| 2 / C refinement | Extend verified facts, multiple sources, statuses, preferences and JSON | Implemented locally. 88 existing facts preserved, none confirmed. Owner review pending. | A3. Review the first section and check the private export. | CAREER_PROFILE, DATA_MODEL |
| 3 / D.1 mail | Validate Desktop OAuth, account binding, sender and label controls | Desktop client located in config. Path reconciliation, account check and authorization outstanding. | A9. Resolve account preflight and request approval before the first labelled read. | INTEGRATION_SETUP, SECURITY |
| 4 / B/D.1 | Nigeria priority, role duties, geographic conflict checks and six durations | 14-day simulation gives five apparent passes with conflict risk. No runtime switch. | A8. Create synthetic worldwide/title conflicts and open-outside-window cases first. | DISCOVERY_RESEARCH, SCORING |
| 5 / D.1 capture | Policy-approved URL lookup plus editable fallback | Form and duplicate tests previously passed. No general URL retrieval. | A5 and A10. Start with cached board ID resolution and deny unsupported hosts. | SOURCE_POLICY, USER_GUIDE |
| 6 / B/C optional providers | Free discovery beyond boards and optional model analysis | Research only. Nigeria API rights and reliable quotas unproven. | A2. Compare a permitted sample against Jooble coverage before requesting a key. | INTEGRATION_SETUP |
| 7 / C quality | Validate gap explanations, seniority and context-sensitive fit | Synthetic scoring passed previously. No verified live profile and job pair. | A4. Compare owner-reviewed positives and negatives against the local rubric. | SCORING, TEST_PLAN |
| 8 / D and later talent scope | Evidence-backed packets, letters and future verified hiring-contact drafts | Synthetic packets passed. No contact engine. | A6. Verify one real packet first. Hold contact work for its existing authorization gate. | CAREER_PROFILE, SOURCE_POLICY |
| 9 / E only after review | Improve usability, history and tracking visibility | Current dashboard and manual events are partial. Phase stop applies. | A2 and A6. Review D.1 evidence before proposing E. | USER_GUIDE, MANUAL_ACCEPTANCE_TESTS |
| 10 / F acceptance | Validate complete daily journey, recovery and costs | Prior local task exit 0. Scheduled trigger, live capture and full journey pending. | A1 through A10. Compare scheduled logs with actual eligible yield and review time. No deployment implied. | RUNBOOK, HANDOFF |

Follow the corresponding prompts in the root guide. Each phase requires real checks and a handoff.

- 0 Bootstrap. Verify tooling and persistent context. Stop before application work.
- 1 Master brief. Reconcile requirements, design, acceptance tests and build plan with the owner’s brief.
- 2 A. Lock dependencies and prove an authenticated synthetic dashboard slice with local Supabase, private storage, mock worker, access tests and CI.
- 3 B. Prove one permitted live API through storage and UI, then expand sources. Verify freshness, dedupe, location and partial failures.
- 4 C. Confirm private profile facts and reproduce evidence-based rankings.
- 5 D. Validate claims, approvals and both downloadable formats. Prepare manual packets.
- 6 E. Complete dashboard and tracking, recoverable daily runs, owner reports, CSV and optional approved mirror. Verify actual schedule separately.
- 7 F. Audit MVP, costs, infrastructure plan and rollback. Require deployment approval, then verify monitoring and first hosted run.
- 8 Optional permitted prefill with explicit activation and manual submission.
- 9 Talent intelligence. Verify contact evidence, drafts, manual events and suppression.
- R resumes, H checkpoints and Q audits against actual implementation.

## Build sequence and evidence required to advance

Start with Prompt 2. Keep the first path small enough to exercise locally before adding providers. Follow the [architecture](ARCHITECTURE.md) and record actual results against the [test plan](TEST_PLAN.md).

### A · Local foundation

1. Recheck Docker Linux readiness and supported package versions. Pin tested Node and Python versions and lock dependencies. Install the Supabase CLI locally.
2. Scaffold the web and worker workspaces. Add local configuration, versioned migrations, configured-owner authentication, private storage and policies.
3. Run a mock CLI import twice. Read one clearly labeled synthetic job through the authenticated server. Verify the second run preserves identity and a second user cannot read the row or file.
4. Document clean setup and add CI lint, types, unit, migration and authorization checks. If Docker remains unavailable, finish independent work and explicitly leave database acceptance open.

### B through F · Expand the working path

| Phase | Build in order | Exit evidence |
| --- | --- | --- |
| B | Registry and fixtures, first permitted API, eligibility and dedupe, additional verified feeds and manual imports | Trace a real listing from source to UI. Record provider coverage, blocked sources and partial failures separately |
| C | Reviewable fact bank, mock extraction, validated scoring, optional opted-in provider | Reproduce a ranking from stored versions and show evidence, gaps and confidence |
| D | Approval workflow, paired renderers, private downloads, manual tracker | Demonstrate blocked unsupported claims and inspect both approved files visually and by extracted text |
| E | Complete dashboard, recoverable CLI, owner email and CSV, then private schedule | Demonstrate retry without duplicates, missed-run warning and authorized pilot run. Record dry runs separately |
| F | Audit MVP, compare hosting and cost, validate container and Terraform, plan rollback | Separate plan validation from approved rollout. Verify a hosted run, recovery, monitoring and scheduler cutover |

### Independent extensions

Prompt 8 requires a working manual packet and explicit site permission. Prove safe behavior on synthetic forms before any permitted prefill. Prompt 9 uses canonical jobs, verified facts and private records. It can proceed without form assistance. Verify suppression, draft provenance and manual confirmation with mocks before enabling approved providers. Run Prompt Q before release.

## Phase A implementation checklist

| Step | Evidence to capture before marking complete |
| --- | --- |
| Toolchain | Clean installation from both lockfiles, interpreter and package versions, Docker server readiness |
| Local database | Fresh migrations, private bucket, owner allowlist and explicit denial tests for anonymous and unrelated users |
| Worker | Synthetic candidate and job validated through the CLI, deterministic mock output and unchanged counts on replay |
| Web | Owner signs in and sees persisted fixture records with a synthetic label. Sign-out removes access. Missing configuration and failed reads never produce sample rows |
| CI and handoff | Separate offline lint, type and unit results from Docker integration results and hosted workflow execution |

Keep external AI, live sources, scheduling, real profiles and deployments outside this slice. Track evidence in [progress](PROGRESS.md).

## Current checkpoint

Phase A passed local Windows checks including a Docker restart. CI is defined and awaits a hosted run. See [results](PROGRESS.md). Next is Prompt 3, Phase B. Start with the source registry, normalized record contract and synthetic adapter tests. Review permission and publication semantics before a live request. Preserve the demo path and separate it from live data.

## Phase B checkpoint

Local discovery and the first authenticated live slice are complete. See [coverage and limits](SOURCE_POLICY.md) and [actual run evidence](PROGRESS.md). Additional verified employer boards and permitted Nigerian alerts remain open coverage work. Next is Prompt 4, Phase C, starting with private draft fact import and review using synthetic profiles. Require explicit owner opt-in before external AI processing.

## Phase C delivery plan · Prompt 4

1. Accept a private PDF, DOCX or UTF-8 TXT master. Preserve the original under the owner's ID. Reject unreadable inputs. Extract reviewable drafts with source text.
2. Let the owner classify and confirm individual facts, distinguishing employment, projects, labs and other evidence. Save versioned snapshots. A new draft or a changed snapshot must never inherit stale scores.
3. Extract quoted requirements locally by default. Gate the optional external provider behind explicit consent, a model, an approved source and a spending limit. Keep profile data local.
4. Score only eligible jobs using verified fact IDs. Rank before pagination and explain gaps, category weights and confidence. Test access, malicious text, version changes, score math and the private end-to-end path using synthetic inputs. Stop before document tailoring.

## Phase C checkpoint

Local import, review, deterministic matching, ranked UI and isolated integration checks are complete. External provider tested with a simulated response only. Next is Prompt 5, Phase D. Build evidence-linked approved wording and comparison before generating paired private DOCX/PDF packets. Continue to block unsupported claims and automatic submission.

## Phase D plan

Preserve the original CV. Bind each packet to the current approved facts, listing revision and template. Let the owner review the ordered CV, changes, evidence and draft answers. Render and verify both formats before private release. Provide copyable text, the source application link and a manual event history. Validate on the isolated synthetic stack before updating the main dashboard.

## Phase D checkpoint

Local packet preparation and tracking are implemented. DOCX layout verification passed in LibreOffice on short and multi-page synthetic samples. Prompt 6, Phase E, is next for dashboard completion, CV library, scheduling, run health, owner alerts and exports. Do not activate a schedule or live notification credentials implicitly.

## Usability correction before Phase E

Replace mandatory line-by-line matching with automatic local keyword comparison and one source confirmation for exports. Preserve original CV section order and boundaries. Add a 70+ filter alongside all eligible and verification queues. Expand authorized discovery with Nigeria-targeted searches and verified employer boards. Keep LinkedIn and Indeed user-assisted.

## 19 December 2026 · CV comparison and discovery

Implemented the CV usability correction locally. Next discovery work covers partial source diagnostics and additional permitted regional boards. Continue to separate provisional keyword overlap from verified fit.

## Discovery quality pilot

Use Greenhouse first_published where supplied. Measure additional boards by unique eligible jobs and verified fit per week. Trial adjacent cloud support, Linux administration and deployment roles with explicit relevant stack evidence. Check Nigerian employer career sites first. Preserve current eligibility gates and evaluate aggregator provenance before enabling new feeds.

## D.1 acceptance gate before E

[Research and measurements](DISCOVERY_RESEARCH.md) cover the December pilot. Registry, new board trials, taxonomy, owner capture, mock email, controls and analytics are implemented locally. Validate the corrected Remote OK adapter live after cooldown, resolve partial providers and establish a multi-run trend. Confirm permitted mail formats and live authorization separately. Hold Phase E for owner review. Scheduling activation is still pending.

### 20 December review

D.1 remains open. Follow [acceptance evidence](DISCOVERY_RESEARCH.md) and [current handoff](HANDOFF.md) for remaining verification. An existing 09:00 task is installed. Confirm a scheduled run before accepting. Hold E.
