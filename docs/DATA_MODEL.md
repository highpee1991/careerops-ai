## Suggested data model
UUIDs, timestamps stored UTC, unique constraints, indexes, foreign keys, versioned records, retention policy and idempotency keys.
- profiles, profile_versions, career_facts, approved_bullet_variants, evidence_sources
- sources, employer_boards, source_runs, search_runs
- jobs (canonical), job_sources (multiple origins), job_versions, eligibility_decisions
- job_requirements, job_matches (profile version + job version + rubric version), match_evidence
- application_packages, generated_documents (private paths/hashes/versions), application_events
- preferences, confirmed_screening_answers, notification_runs
- professional_contacts, contact_sources, job_contact_matches, outreach_drafts, outreach_events, contact_suppressions, followup_tasks (owner-scoped, with normalized company/contact IDs for dedupe)
Contact records: business name/title, current company, professional profile URL if permitted, explicitly published work email or public recruiting URL if available, evidence URL, observed date, verification state, relationship-to-job reason, relevance score, confidence, contact status and suppression. Never store hidden/private contact information. Outreach events: vacancy/contact/channel, draft version, factual evidence IDs, created/sent/response timestamps (sent only after manual confirmation), status, next reminder and opt-out. Prevent repeat outreach to the same person about the same position and duplicate contacts across listings.

Every private row/file must have an owner identifier. Require authenticated configured owner; disable public signup or enforce server-side owner allowlist. RLS for data plus private object policies. Server-only worker credentials scoped to configured owner and necessary operations; never expose privileged keys to frontend. Short-lived signed downloads only after authorization or authenticated download. Test cross-user row/object access.

Jobs: title, company, location/country, work mode, employment type, level, salary/currency/period only if explicitly published, posted_at with precision and source evidence, last_updated_at, first_seen_at, last_seen_at, source IDs/URLs, canonical/apply URL, sanitized description, requirements, open/closed status, date confidence, eligibility reason/quote, fit score/breakdown/confidence, matched/missing skills, provenance and trust flags. Null means unknown. Never invent data.

Adapted from [the build guide](../CareerOps_AI_Codex_Build_Guide.md). These are requirements. See [progress](PROGRESS.md) for implementation status.

## Identity and replay rules

Include owner_id in private uniqueness constraints and enforce owner-consistent references. Authorize rows and object paths independently.

| Record | Identity and update rule |
| --- | --- |
| Daily run and stage | Owner, logical date and run purpose identify the run. Track attempts separately. Key stage output by run, stage, subject and input version |
| Source observation | Provider, board and stable listing ID identify an origin. Preserve canonical URL, first and last seen, original date precision and supporting quote |
| Canonical job | Stable UUID across origins. Version material changes. Preserve original age and application history through reposts |
| Eligibility and match | Store evaluation time, reasons and rule version. Reuse matches only for the same profile, job and rubric versions |
| Packet | Bind job, profile, approved content and template versions. Store hashes for both formats. Never overwrite the master |
| Contact and outreach | Resolve verified identity within employer, then link to canonical job. Keep draft versions and manual events. Check suppression before each suggestion or reminder |
| Notification | One logical digest per run and owner channel. Persist delivery status and provider reference separately from attempts |

Use null for unknown values. Track retention preferences, deletion of private artifacts and minimal suppression state. Never merge people on name alone.

## Phase C records

The private career-masters bucket accepts new objects in the configured owner's folder. Authenticated clients have no overwrite or delete policy. Each upload generates a new object path and SHA-256 digest. profile_versions is append-only with parent ID, master path and a JSON snapshot of line-based facts. Each fact carries a stable ID, extracted line number, original text, proposed kind, context and approval state. Import creates new IDs. Review keeps the IDs and changes the snapshot.

job_matches references the owner, vacancy and profile version. The listing revision is the SHA-256 digest of the selected normalized source record. Reports include category results, weights, source quotes, evidence IDs and mandatory gaps. Only selected_at can change. current_profile and ranked_discovery are security-invoker views.

## Phase D records

application_packets stores a draft or ready snapshot keyed to the owner, vacancy, profile, exact listing revision, match rubric and single-column template. Drafts retain original and edited lines, contexts, evidence IDs and blocking reasons. A manual release points to its approved draft. Each pair has two SHA-256 digests. The private career-packets bucket uses owner UUID and immutable packet UUID paths. Object reads require a matching ready row. RLS scopes packet and event history to the owner. The daily automatic limit is enforced in the database and worker.

application_events stores append-only manual statuses, timestamps, notes and submission confirmation. Applied requires an explicit confirmation flag. Creating an export does not record submission.

## 19 December 2026 · CV comparison and discovery

Owner-scoped keyword_comparisons bind term sets and optional percentages to profile, vacancy and revision. Security-invoker job_search and search_counts expose current comparisons for eligible and verification rows. Source profiles store paragraph styles and contact links with facts. Historical packet content retains its own ordered blocks.

## D.1 additive migrations

20261219000900 adds employers, discovery_preferences, run metrics, completion times, historical publication conflict review, decision_counts and run_quality. The seed covers existing and new owners. Employer keys normalize case and punctuation. Provider plus slug is unique per owner. Unknown geography, teams, industry and hiring evidence remain null until researched. Source and slug identify board integration. The employer_activity view from 20261219001000 derives scan history and unique counts. discovery_filters exposes employer, mode, title, category, experience, provider list and latest manual application state. Migration 20261219001100 records the Andela review and Kuda candidate link and provides last-seven measured provider_trends. Views use security invoker. Legacy metrics remain null.

A final decision is exclusive. Run diagnostics can overlap. New means canonical first_seen_at during the scan. Known is the remainder of observed canonical IDs. Duplicate observations within a run and irrelevant titles are separate. Strong means score at least 70 at scan time. The keyword coverage threshold on the dashboard is independent. Precision is represented by the stored UTC interval. Conflicting observations require review unless already excluded or stale. Content history is retained.

## D.1 second pilot

20261219001200 associates the untouched Jumia seed with the reviewed Greenhouse board. Cloudflare is registered through the authenticated CLI. 20261219001300 updates cached Cloudflare rules with explicit office or scope evidence, preserving observation timestamps and appending seven changed versions locally. Three older reclassifications remain expired under SQL precedence. Source history remains a snapshot at scan time.

## D.1 acceptance views

01400 adds employer review reasons, regional seeds, historical date checks, search totals and source yield. 01500 adds conservative Ashby date conflicts for long matching worldwide descriptions. 01600 adds discovery_health (last outcome, configuration state and later of local interval and source retry), discovery_cohorts (first seen today excluding closed and expired) and per-source relevant counts excluding internships and out-of-scope origin rules. Views use caller privileges. Source yield uses lifetime distinct job IDs per source. A job can have more than one source. Search totals represent current decisions. Run metrics are immutable observations at scan time.

## Milestone 2 / migration 01700

profile_versions now includes non-null preferences JSONB with empty default and a 16 KB bound. current_profile is refreshed with security_invoker. The new insert trigger serializes writes per owner and rejects stale parents. Facts keep stable IDs through section-level edits. details holds optional skill/project fields, linked IDs, references and source notes. Status, reviewed and modified coexist with the legacy verified flag. Legacy booleans are interpreted on read. No historical rewrite or additional candidate table. The existing 300-fact limit remains.

## Discovery window 20261220001800

The security-invoker function public.publication_days() resolves current_profile.preferences.days or 14. search_counts.publication_days exposes the effective value. discovery, employer_activity and run_quality use elapsed 24-hour periods. No tables or profile rows were rewritten. The stored job_origins.data.rule is evaluated by the worker at ingestion, separately from the dynamic SQL age calculation.
