# Functionality inventory

Baseline audit at 51dfe5f, revised for Milestone 2 after 502ee58. Paths in the first table are relative to apps/web/app. All private screens and actions use the configured owner session. Signed-out GET / returned 200, /profile and /discovery redirected with 307. Previous synthetic acceptance evidence is distinguished from real use. See [manual checks](MANUAL_ACCEPTANCE_TESTS.md) for safe steps.

## User screens and server handlers

Jooble Nigeria and SerpApi Google Jobs are explicit worker targets. The dashboard reports attempts under Source status and shows partial evidence on the current observation. See [limits and local setup](INTEGRATION_SETUP.md). Jooble Nigeria returned a live page. SerpApi account access and one Google Jobs Nigeria results page were verified separately.

| Access and purpose | Files and behavior | Status, limits and acceptance |
|---|---|---|
| GET / and POST /session | page.tsx, session/route.ts, data.ts, layout.tsx, globals.css. Local owner password exchange, HTTP-only strict session, owner check, sign-out. | Implemented. Use local demo credentials privately. A1. No public service. |
| GET / with view, filters or job | discovery.tsx, match.tsx. Current counts, source health, yield, search, paging, verification, eligibility, source links, saved import receipt and match explanation. | Live data. Today and eligible are different. Expired conflates age with status. No general job editor. A2. |
| Private text comparison | compare.tsx and POST /profile/action. Pasted job text versus profile vocabulary. | Local, no key. Includes draft terms. A3. No semantic match. |
| GET /profile and POST /profile/action | profile/page.tsx, profile/action/route.ts, worker.ts. Upload, review, whole-source confirmation when available, local score, comparison and optional external run. | Live draft. Manual review and scoring previously tested synthetically. External route needs private provider config and opt-in. A3–A4. |
| GET /discovery and POST /discovery/action | discovery/page.tsx, discovery/action/route.ts. Capture, employer edits, one-page test, preferences, pauses, current decisions and run history. | Implemented. Source tests are live and limited. No general URL retrieval. No per-job remote access from pasted URLs. A2, A5. |
| GET /packet/[id] | packet/[id]/page.tsx, packet/copy.tsx. Replace id with a vacancy ID via an eligible card. See source lines, selected answers, letter, versions, exports and status. | Synthetic verification. No current live eligible job. Direct historical access and discoverability after aging need review. A6. |
| POST /packet/[id]/action | packet/[id]/action/route.ts. Preview, save changes as draft, approve/export and record events. | Implemented. Applied requires explicit confirmation. No application submission. A6. |
| GET /packet/[id]/download?version=…&format=pdf or docx | packet/[id]/download/route.ts. Authenticated private version download. | Synthetic paired CV retrieval verified. No standalone cover-letter download established. A6. |
| Future surfaces | No dedicated route for a standalone settings suite, contact intelligence, outreach drafts, Sheets sync or digest delivery. | Not started or planned. Do not infer functionality from the build guide. |

## Worker and AI behavior

The Next server invokes Python via worker.ts and profile_cli.py with authenticated data over stdin. There is no independent public Python HTTP API. The scheduled CLI runs separately. Paths below are relative to services/worker.

| Feature and source | Implementation, credentials and status |
|---|---|
| Profile and original layout — career.py, original.py | Extract CV lines and structure, assign proposed kinds and contexts. Store a private master and version. Manual verification available. bank.py supports owner entries, references, decisions, dispute review and versioning. Owner only. A3. |
| Query generation and capture — intelligence.py | Owner preferences plus selected confirmed terms and defaults. Validates capture and candidate registry identity. No key. Manual repeated URL returns existing ID. A2, A5. |
| Feed access — feeds.py, discover.py, status.py | Fixed provider endpoints, DNS checks, public address pinning, timeout, bounded pages, retries, de-duplication, Jobicy status, board registration and reconciliation. Public read adapters plus local owner authentication. Mixed live results in [audit](PRODUCT_AUDIT.md). A2, A7. |
| Normalization and classification — listings.py, config/taxonomy.json | Sanitized text, URL cleanup, precision intervals and deterministic role/geography rules. No AI. Salary, qualifications, separate application destination and complete requirement fields are not guaranteed. A5, A8. |
| Keyword coverage — keywords.py | Fixed vocabulary, percentage when at least four job terms are detected, otherwise unknown. Non-identity text can be unverified. Stored and ad hoc comparisons. A3. |
| Requirement extraction — provider.py, matching.py | Local pattern matching is the default, even though the rubric names it mock. Optional OpenAI Responses extraction uses approved job descriptions, source checks, spend reservation, quote validation and consent. No private/ai.json found. Never assume Codex supplies a runtime key. A4. |
| Fit scoring — matching.py, profile_cli.py, config/weights.json | Eligible only. Evidence category weights are required 35, preferred 15, experience 20, responsibilities 15, transferable 10 and evidence 5. Reweights assessed categories. No assessable evidence can remain pending. Reports include confidence, quote-backed gaps and fact IDs. Profile, revision and rubric constrain reuse. No score is a hiring probability. A4. |
| CVs, letter and answers — packets.py, documents.py, original_render.py | Uses verified lines from the master version, fixed letter and answer templates and constrained edits. Automatic pairs require eligible score at least 75, qualifying evidence and no mandatory gaps, up to ten daily. Manual path requires approval. Original layout depends on a supported file and LibreOffice. No API key. A6. |
| Mail — gmail_reader.py, alerts.py, intelligence.py | Real Windows OAuth and label reader code with synthetic-tested parsers. Desktop client present in config. Account binding and first connection verified. Initial read found zero vacancies. HTML, multiple cards, diagnostics and cross-source links passed synthetic checks. A9. |
| Legacy fixture — worker.py | Synthetic records for foundation tests. Independent of the live vacancy pipeline. Do not treat examples as matches. |
| Contact discovery, professional identity verification and cold outreach | No implemented worker or handler. Packet salutation is generic. Planned evidence-backed suggestion and drafting only. Sending and submission remain manual. |

There is no installed application integration for embeddings, a vector index, local LLM, autonomous semantic ranking or generative CV rewriting. The optional OpenAI extractor is the only identified feature needing an external model credential. A failed optional request can leave a failed or pending row. Run local scoring separately. Future optional analysis should operate on permitted redacted job text, provide source spans and confidence and fall back to local rules. Never let a model approve facts, override eligibility or initiate networking. Keep free-tier data use and licenses under review.

## Data services

Local Supabase provides Auth, PostgREST, PostgreSQL, private Storage and RLS. The web tier uses the publishable key and owner session. No administrator key belongs in the browser. The migrations in supabase/migrations define the following public objects through 01700.

| Objects | Function and review |
|---|---|
| app_owner, jobs | Configured owner gate and separate fixture rows. A1. |
| vacancies, job_origins, job_versions, record_listings | Canonical IDs, source snapshots and historical evidence. Similar cross-source reposts can remain separate. A5, A8. |
| discovery, decision_counts, discovery_cohorts, discovery_filters, search_counts, job_search | Current decisions, daily cohorts and filters. A2, A8. |
| source_runs, source_health, discovery_health, run_quality, provider_trends, source_yield | Last status, effective retry, run metrics, trends and lifetime yield. A2, A7. |
| employers, discovery_preferences, employer_activity, employer_review | Watchlist, reviewed keys, priority and owner controls. seed_discovery, board_review, review_jumia_seed and africa_inventory provide initial data and safeguards. A2. |
| profile_versions, current_profile, keyword_comparisons, job_matches, ranked_discovery | Private master history, draft and confirmed facts, current ranking. A3, A4. |
| application_packets, application_events, packet_limit | Versioned drafts, private CV storage references, daily limit and manual status events. A6. |

## Scripts and extension

| Location | Access, status and acceptance |
|---|---|
| scripts/setup.mjs, local.mjs | Prerequisite probe and local owner/fixture setup. npm.cmd run fixture or integration writes test data and can update credentials. Not needed for profile review. |
| scripts/discover.mjs | npm.cmd run discover, compare, check:jobicy, register:board and import use local owner credentials. Manual file route reads private/listings.json. Public provider runs use cooldowns. gmail:read uses the separate private grant. gmail:connect invokes gmail_reader.py directly. A5, A7, A9. |
| scripts/daily.mjs, daily-result.mjs, register-daily.ps1 | npm.cmd run discover:daily runs immediately. Existing Windows task at 09:00 Lagos. Local lock, private JSONL and partial status. Installer requires separate approval. No hosted scheduler. A7. |
| scripts/check.mjs, check-extension.mjs, check-daily.mjs | npm.cmd test checks docs, placeholders, ignore cases and synthetic extension and daily guards. No live services. |
| scripts/web-smoke.mjs, profile-check.mjs, check-layout.mjs and services/worker/visual_check.py | Signed-out rendering, separate synthetic profile/packet stack and LibreOffice rendering. Prior regression evidence in [progress](PROGRESS.md). Use the [test plan](TEST_PLAN.md). |
| services/worker/test_*.py, supabase/tests/discovery.sql, .github/workflows/ci.yml | Worker fixtures, transactional SQL checks and CI definition. A previous local pass does not establish remote CI or production readiness. |
| extension/manifest.json, review.html, save.js, receive.js and scripts/browser-extension.mjs | Manual MV3 popup, activeTab and scripting, explicit Unlimit adapter, supported URL prefill, pasted JSON and draft receiver on exact local route. No browser password or cookie permission. Edge synthetic receiver passed previously. Chrome automation failed. Install and check A10. |

The zero-cost baseline requires no Sheets, Gemini, OpenAI, RapidAPI or paid search account. See [integration decisions](INTEGRATION_SETUP.md).

## Milestone 2 profile routes

GET /profile uses profile/model.ts, review.tsx and editor.tsx for ten sections, six-item paging, search, filtering, reviewed selections, progress, evidence links, project metadata preview, decisions and preferences. POST /profile/action with manage passes bounded edits to profile_cli.py and bank.py via the existing server worker. Each change appends a snapshot. Migration 01800 uses the saved publication window in live local discovery. Every request requires the owner. See [profile guide](CAREER_PROFILE.md).

GET /profile/export returns a private no-store JSON download. The fact and offset parameters return paged history restricted to that same owner. No storage credentials or original CV bytes. This supersedes the earlier absence of an evidence editor and JSON export. Owner acceptance remains open.

## Discovery follow-up on 21 December 2026

Gmail updated live result supersedes the initial zero. One authorized read produced 18 unique LinkedIn vacancies. Direct discovery includes Karat and Alpaca. See [history](HISTORICAL_REVIEW.md) and [lead checks](LEAD_VERIFICATION_20261221.md).
