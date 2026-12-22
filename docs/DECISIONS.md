# Decisions

## 2026-12-19 · Bootstrap

Follow the guide's modular monorepo and manual-first sequence. Keep design requirements separate from delivery status. Defer application folders, manifests, lockfiles and provider configuration until their phases.

Use native PowerShell with npm.cmd and dependency-free Node scripts because PowerShell script execution is restricted. Target the installed Node 24 LTS line. Python 3.15 is a candidate pending worker dependency and wheel checks in Phase A. Pin the tested interpreter then. No machine changes required for documentation checks.

## 2026-12-19 · Master brief

Use first discovery in Lagos for Today and rolling original publication age for Active. Keep uncertain dates separate. Preserve pending assessments so a scoring outage cannot hide eligible jobs.

Proposed implementation defaults are documented in [scoring](SCORING.md) and [architecture](ARCHITECTURE.md). Normalize only genuinely absent criteria, round half up and flag ambiguous delivery for reconciliation. Validate these defaults with fixtures in C and E. No provider, hosting purchase or deployment authorized.

## Phase A local slice

Use a singleton database owner record linked to local Auth. Only the bootstrap runner uses the CLI's local administrative key to create synthetic identities and register the owner. Pass the owner's access token to the Python process so replay and reads use RLS. Next keeps the access token in an HTTP-only cookie and validates identity on each protected request. Require fresh sign-in on expiry. No refresh token persistence.

Use fixed loopback endpoints and a synthetic-only jobs constraint. A later migration must introduce real source provenance before live ingestion. Exercise private Storage with a synthetic JSON object. Defer candidate profile persistence and matching to Phase C. The mock provider finds literal fixture skills only.

## Phase B · 19 December 2026

Preserve the synthetic-only Phase A table. Store discoveries in owner-scoped vacancies, job_origins, job_versions and source_runs. Use a security-invoker RPC for atomic ingestion and security-invoker views for current health and decisions. Source ID wins within a provider. Across origins require matching company, title and location plus a canonical URL or identical substantial description. Keep the earliest known publication interval through reposts. Prefer separate records on ambiguous identity.

Evaluate rolling age at query time. A date without a timezone has a conservative UTC interval. A zone-less clock time stays unknown. Conflicting US location evidence in worldwide feeds goes to verification. Candidate ranking remains deferred. Treat explicit closures and expiry separately from provider failure. Only Jobicy has a dedicated status refresh in this phase.

## Phase C · 19 December 2026

Preserve the complete original privately. Default to reviewable source lines with suggested types and explicit owner-selected contexts. Leave all uploads unconfirmed and avoid guessing employers, years or professional use. Use pypdf and python-docx locally. The Next server invokes the virtual environment worker over standard input without shell arguments containing secrets. This is a local deployment design. Revisit the worker boundary for hosted execution.

Use a separate local test project to keep fictional profile history out of the main account. Choose deterministic local extraction by default. Real extraction requires private configuration, per-run consent and permitted sources. Reuse stored reports when reselecting a rubric.

## Phase D · 19 December 2026

Use one ordered list of validated text blocks for both formats. Prioritize matched sections and skill lines while retaining source order within employment and projects. Keep lab and independent evidence distinct. Name and contact require specific profile contexts and never earn credit. Allow narrow edits such as removing a leading bullet, removing first-person wording or changing terminal punctuation. Save arbitrary proposals as blocked drafts. Approval alone cannot authorize invented facts.

Publish only after paired rendering, extraction checks and both uploads. Authenticate each download and compare its content digest. Existing approved versions remain available as history. Use an explicit action to record Applied. No external document service or employer messaging.

Use headless LibreOffice Writer for repeatable DOCX layout checks. Render only generated synthetic inputs in this check. Use a new temporary office profile per conversion and retain previews in ignored local storage. The hosted workflow runs the automated portion. Native Microsoft Word layout can vary.

## 19 December 2026 · CV comparison and discovery

Use distinct local vocabulary overlap for discovery, including unconfirmed uploads. Require four detected terms for a percentage. Keep verified fit, location, freshness and mandatory requirements separate. Preserve original text and reorder only inside skills and contiguous bullet groups. Re-read the private master and validate its digest at confirmation. Use isolated LibreOffice conversion for source-layout PDFs and retain the standard renderer for manual profiles.

## Discovery audit

Adopt the employer watchlist approach from [Jhunt](https://github.com/ShayanHussainSB/jhunt) and evaluate provenance and employer-link deduplication from [AIHawk](https://github.com/feder-cr/Jobs_Applier_AI_Agent/blob/main/docs/data-sources.md). Treat [JobMatchAI](https://github.com/wadekarg/JobMatchAI) and [Job Tracker](https://github.com/YasminElsaddik/Job-tracker-extension-) as user-assisted capture references. No third-party data import, automatic applications or mailbox integration. Greenhouse first_published is distinct from updated_at.

## 19 December 2026 / D.1

Use reviewed provider configuration as the network allowlist, with owner-managed SQL state for priority, frequency and activation. Restrict generated search text to public phrases. Keep date uncertainty when historical intervals disagree. A new observation cannot rejuvenate an older vacancy. Use an extension launcher without page permissions while extraction rights remain unverified. Keep Gmail offline and defer dataset ingestion. No active schedule was found, so expose the daily command without installing a scheduler. No automatic applications or messages.

## 19 December 2026 / Board registration

Adding reviewed boards should not require a migration per employer. Use explicit local registration after review in the checked-in allowlist. Preserve existing pauses and reject edits that conflict with proof or identity. Restrict office exclusions to labelled, complete lists of recognized foreign locations in nonremote roles. Leave vague, mixed or open-ended evidence in review. Preserve original run metrics when correcting current decisions.

## 20 December 2026 / D.1

Page the registry until empty because PostgREST caps results at 100. Separate provider cooldowns and owner intervals from scan outcomes. Keep tracking identities intact when an older employer posting conflicts with a newer aggregator date. Hold such matches for review. Never promote Ashby last publication to an original date. Use the existing Windows task and keep reads of Gmail manual. The owner approved a local checkpoint and one labelled read conditional on private setup and sender confirmation. No push, deployment or new scheduler.

## 20 December 2026 / revised product and security audit

Preserve existing D.1 work. Treat 14 days as the proposed default and keep the current seven-day runtime until a separately approved change. Track closure, active state, date uncertainty and regional restrictions independently. Require explicit owner confirmation for each candidate claim, with one database-backed career authority. Reuse existing local scoring and approved discovery channels. No paid fallback. Prioritize URL resolution through reviewed source IDs over browser automation.

The supplied OAuth download is a Web client. Keep it private and unchanged. The current installed-client flow needs a separate Desktop client. Do not treat file possession or prior conditional approval as live authorization in this milestone. Confirm mailbox identity before any live message read. No new external accounts, commit, deployment or Phase E work authorized.

## 20 December 2026 / Milestone 2 implemented

Extend the same owner-scoped profile_versions history. Keep personal claims and preference metadata separate within each snapshot. Store references as non-executable text and preview only owner-pasted public repository metadata. Review actions preserve source line and UUID, reset edited assertions and invalidate linked approvals. Effective confirmation drives claims. Keyword overlap explicitly remains a separate diagnostic. Avoid retroactively editing archived files. Use owner-only, no-store JSON snapshots and paged history. Preference windows remain preparatory until discovery work.

Desktop client structure was found in the ignored config/client_secret.json, superseding the previous Web client observation. The other requested config filename is absent. Keep OAuth code disconnected and unchanged until Milestone 3.

## 2026-12-20 · AI Foundation

Use the hosted [Gemini 3.1 Flash-Lite model](https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-lite) via the official generateContent REST endpoint and existing locked httpx. [Structured outputs](https://ai.google.dev/gemini-api/docs/structured-output) constrain classification to an ordered array of existing section codes with an optional adjacency marker. Validate cardinality, scope and values locally. Free-service [terms](https://ai.google.dev/gemini-api/terms) rule out sending personal CV content. Only synthetic examples include prose. The owner pathway exposes a preview of categories and structural signals only. This limits semantic accuracy. Keep exact claim reconstruction, approval, commercial-context restrictions and duplicate/conflict checks local. Existing append-only profile versions carry fragment provenance without a migration. Retain the separate optional job requirements provider and deterministic scoring.

### Discovery publication window · migration 01800

Use the existing owner preference preferences.days (1, 3, 7, 14, 21 or 30), default 14. SQL reads it under owner isolation. The migration writes no profile data. Gate role and location at ingestion, then evaluate the rolling cutoff at query time so an old update cannot reset publication age. The Python classifier accepts the same days value for offline use. The internal Expired decision means outside the window, distinct from Closed. A contradictory publication history requires verification. Keep dated scan summaries historical. Apply the revised owner requirements over the original 168-hour guide.

## 21 December 2026 — discovery evidence

Require operational duties for adjacent titles. A vacancy-specific complete foreign hiring list overrides a worldwide feed label. Ambiguous lists stay in review. Reclassification of existing records remains a separate reviewed operation.

## Explicit search providers · 21 December 2026

The owner authorized one Jooble Nigeria search and one SerpApi account check on 21 December 2026. Both requests are complete. Further live verification requires new authorization. See [provider controls](INTEGRATION_SETUP.md). Use only the fixed regional Jooble endpoint and SerpApi account and search endpoints. No redirects, arbitrary URL fetching, CV text, automatic applications or scheduled scans. Preserve origin, snippet and update evidence independently. A search location or query keyword cannot establish eligibility. Treat provider results as partial and do not infer publication time from updates, retrieval or relative labels.

## Duty-based discovery · 21 December 2026

Search phrases guide retrieval. New automated and manually captured opportunities are assessed locally without a title allowlist. Both categories require duties supported by approved evidence. Direct fit requires employment evidence for a core operational duty. Adjacent / pathway explains how a matching duty could build on transferable experience. Project work, skills and labs never establish professional tenure. Version changes suppress stale fit explanations. Compatibility, geography, work authorization and publication confidence remain separate. No internal transfer or progression is assumed.

## Discovery review on 21 December 2026

Migration 01900 separates time-stamped application observations from rolling publication confidence. Use seven days as the initial recheck interval for application evidence. Explicit closure overrides a prior visible form. Aging alone never closes a job. Require a unique checked board and requisition plus matching identity for the additional cross-source join. Preserve version conflicts for review.

## Gmail account binding on 21 December 2026

Require an exact primary mailbox match before grant storage and before label access. Keep sender settings private and setup offline. Never infer an original posting date from receipt.

## Gmail extraction and employer review, 21 December 2026

Migration 02000 records Gmail imports under the owner lock. Use normalized employer, title and location plus canonical URL, shared recognized requisition link or substantial identical description. Preserve the prior manually verified employer link rule. Ambiguous shared links do not justify a merge. Preserve the stronger source for review when a Gmail alert has no duties. Keep internship and incompatible location exclusions. No retrospective merging or historical reclassification.

## Discovery follow-up on 21 December 2026

A location specific to the requisition outweighs general distributed-work messaging. Commercial partner pipeline ownership is insufficient for operational engineering. Preserve leadership duties around machine learning, while keeping negative claims excluded. Treat explicitly required production tools without employment evidence as fit risks. The 15-query budget interleaves categories when generated searches would crowd out configured duties.

## Personal tracker, 22 December 2026

Keep compatibility separate from eligibility. The owner-scoped personal_jobs view reads local matches for the latest profile and listing revision. Eligible packet gates remain independent. A stale manual edit fails before changing job versions or the application timeline. Reuse the existing application event log, explicit submission confirmation and local follow-ups. No new model or automation.
