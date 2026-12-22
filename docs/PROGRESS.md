# Progress

2026-12-19 · Prompt 0

- Completed repository inspection and guide review, operating rules, reference docs, tracking, ignore rules, placeholder configuration and read-only scripts.
- In progress. No active application work.
- Blocked. Docker Linux server unavailable. Supabase CLI absent, installation deferred to Phase A.
- Not started. Prompt 1 and all implementation phases. No application tests, migrations, live sources or CI run.

Windows 10 Pro build 19045, Windows PowerShell 5.1 Restricted. Git 2.56.0.windows.2, Node v24.21.0, npm.cmd 11.19.0, Docker CLI 29.8.2 and Compose v5.5.1 returned versions. Python alias failed in sandbox. Host python and py both returned 3.15.0. Host docker info failed with missing dockerDesktopLinuxEngine pipe.

## Check results

- node scripts/check.mjs passed documentation, local links, template values and Git ignore cases.
- node scripts/setup.mjs on host exited 1. Six tool probes passed. Docker server probe failed.
- git diff --exit-code passed for tracked files. git diff --cached --stat was empty. git status -sb -uall showed 18 new bootstrap files.

## 2026-12-19 · Prompt 1

- Completed master brief reconciliation, eligibility and review rules, design boundaries, data identities, scoring example, adapter policy, phased delivery and acceptance scenarios.
- In progress. No implementation underway.
- Blocked for Phase A. Host node scripts/setup.mjs exited 1. Six version probes passed and the Docker Linux server probe failed. Local Supabase CLI installation remains deferred.
- Not started. Prompts 2–9, application tests, provider verification, CI and deployment.
- Verification. node scripts/check.mjs passed documentation, links, placeholder and ignore cases. git diff --exit-code passed for tracked files. No staged changes. Bootstrap and planning files remain untracked.

## Phase A readiness review

- Completed. Prompts 0 and 1 pushed to main at 8f397a7. Updated roadmap, access and failure scenarios and handoff.
- Verification. Host node scripts/setup.mjs passed all seven checks including Docker 29.8.2 linux. The prior Docker blocker is resolved. node scripts/check.mjs and git diff --check passed.
- Pending scope clarification. Application code, project-local dependencies, local Supabase and integration tests have not started.

## 2026-12-19 · Prompt 2 results

- Completed locally. Pinned Node workspace and Python environment, Supabase CLI 3.7.0 stack and migration, owner registration and RLS, private Storage, deterministic mock CLI, two synthetic jobs, authenticated dashboard, CI definition and runbook.
- Verified clean temporary installs with npm ci and pip install -r services/worker/requirements.lock plus pip check. npm reported zero vulnerabilities. npm test, lint, typecheck and production build passed. Ruff check and format, strict mypy, worker validate and pytest passed (3 tests).
- Local troubleshooting. Replaced obsolete inbucket config, enabled the Auth email provider while keeping signup disabled, corrected loopback origin validation and handled failed identity checks before rendering the dashboard. Sandbox loopback EACCES required host test execution.
- node scripts/web-smoke.mjs passed with no configuration. npm run integration passed on Docker and again after restart. Verified signup denial, stable double import, anonymous and second-user read/write denial for rows and objects, owner access, sign-in redirect, authenticated HTML secret checks and sign-out.
- No active local blockers. Hosted Actions execution, manual visual review and Linux lockfile validation remain unverified. No production deployment. Phase B and later work have not started.

## 2026-12-19 · Prompt 3

- Completed locally. Four public adapters, three configurable ATS adapters, manual JSON import, source health, canonical records, evidence, version history and four authenticated dashboard views. Both additive migrations applied without resetting Phase A.
- Live pilot. Himalayas scanned 100 and retained 6 across five pages, partial at cap. Jobicy scanned 258 and retained 23 across three pages. We Work Remotely scanned 190 and retained 41. Remotive scanned 13 and retained zero. Retained observations include exclusions. Jobicy status checked 23 IDs with no changes. A repeat run skipped all four feeds during cooldown.
- Snapshot. 561 scanned, 70 retained observations, 66 canonical records. One eligible, nine requiring verification, seven internships, 15 incompatible locations and 34 expired. Two worldwide tags conflicted with US descriptions and were reclassified. Web checks confirmed all four authenticated views using live stored records.
- Checks passed. Python pytest 30, Ruff and strict mypy, Next production build, web smoke, npm integration and transactional SQL tests. Hosted Actions not run. Manual persistence tested with a mocked HTTP transport. No real manual input or configured employer boards.
- Limitations. Role and location filters are rules and require review. Some omissions and duplicates are possible. No guarantee of coverage or current availability. No background worker, live Nigeria alert access, real candidate processing or fit ranking. No blocking installation issues.

## Phase C start

Prompt 4 authorized. Phase B work remains in the working tree. Updated the roadmap, architecture and acceptance tests before implementing the profile and matching workflow.

## 19 December 2026 · Phase C results

- Completed private master storage and append-only profile snapshots, line review, context selection, mock and optional schema-constrained extraction, versioned matching, weight configuration and ranked explanations. Migrations 00400 and 00500 applied locally.
- Passed 39 Python tests including synthetic PDF, DOCX and TXT parsing, years and context, unsupported claims, mandatory gaps, provider contract and budget. Ruff, strict mypy, TypeScript and production build passed.
- npm run test:profile passed on a separate local stack using a fictional TXT upload, private object read/write checks, draft and review, owner isolation, eligibility filtering, repeat scoring, cached rubric switching, rank order and invalidation. The isolated stack was stopped with test data preserved. Main dashboard restarted. Web smoke and npm run integration passed.
- No real profile imported. No external AI request, live billing test, hosted CI or deployment. No active local blockers. Phase D unstarted.

## 19 December 2026 · Phase D

- Completed evidence-backed packet drafts, controlled wording review, ordered CV sections, paired private exports, automatic generation on scoring, cover and answer drafts, provider links and manual tracking. Applied the packet migration on the isolated project and main local database.
- Verified 51 Python tests, Ruff, strict mypy, pip check, web build and signed-out smoke test. npm run test:profile passed on the isolated stack with synthetic records. The test stack was stopped and the main dashboard restarted. No real CV processed or application submitted during testing.
- PDF visually inspected. Both file formats passed text checks. Microsoft Word automation stalled and was stopped without a visual DOCX result. Hosted CI not run. No Phase E work started.

## 19 December 2026 · Phase D visual verification complete

Installed LibreOffice 26.8.3.1 via WinGet with installer hash verification. npm.cmd run check:layout passed on both fictional CVs. Visually inspected all six pages across LibreOffice DOCX previews and native PDFs. No visible clipping, overlap, missing glyphs or detached headings. Page breaks matched. No real CV was used. Hosted CI and Microsoft Word-specific rendering remain unverified.

## 19 December 2026 · CV comparison and discovery

Completed local CV comparison, one confirmation for recognized layouts, original-format DOCX/PDF, paste comparison, 70% filter and expanded live discovery. Applied migrations through 00800 locally and on the isolated test stack. The supplied PDF was inspected privately. LibreOffice reconstruction retained two pages and all source text after whitespace normalization. No user facts were approved or applications sent.

Passed 57 Python tests, Ruff, strict mypy, npm test, lint, typecheck, production build, web smoke, isolated profile workflow with source export and owner isolation, and signed-in dashboard checks. Test database stopped. Main dashboard running. Partial coverage remains on Ashby and Himalayas. Paystack disabled after 404. LinkedIn and Indeed remain user-assisted. Hosted CI, employer ATS acceptance and Phase E remain outstanding.

## 19 December 2026 · Discovery audit

Reviewed four GitHub references. Of 268 stored rows, 99 failed location, 88 expired, 7 internships, 10 restrictions unresolved, 62 dates unknown, 2 eligible. All 56 Canonical date reviews matched older first publications in the public feed. Added Greenhouse first_published support and regression coverage. Ruff, strict mypy and 57 tests passed. No new source enabled. Existing records await refresh. Phase E remains unstarted.

Local checkpoint on 19 December 2026 covers Phase D packets and discovery updates. Lint, typecheck, npm test and 57 worker tests passed. Discovery refresh remains pending. Phase E remains unstarted.

## 19 December 2026 / Phase D.1 acceptance review

Base main e770f96. Local changes uncommitted. See [research and comparison](DISCOVERY_RESEARCH.md). Baseline reproduced at 268 jobs, 2 eligible. After existing feed refresh and new board pilots, 323 jobs, 2 eligible, 6 date reviews, zero new eligible. Registry has 118 employers with eight reviewed enabled boards. Migrations 00900 through 01100 applied on the main local and isolated stacks. Implemented manual owner import, watchlist, preferences, selected scans, capped concurrency, historical date conflict checks, analytics and filters. Missing board observations queue restriction review only on complete nonempty snapshots, bounded to 100 previously eligible records. Jobicy keeps its explicit status path.

Verified 57 baseline and 85 final Python tests. Ruff, strict mypy, pip check, lint, typecheck, Next build, npm test, signed-out smoke, local integration, SQL rollback checks and fresh isolated profile/packet integration passed. Sandbox loopback denial was retried with permission. Fixed the conflicting synthetic date fixture. Repeated testing reached the original stack's daily packet cap. Preserved its data and verified a clean 11-migration D.1 stack instead. New adapter validation and missing-board checks have offline coverage. No installed browser test or live email test. No new external account, paid call, scheduled task, deployment or push.

Incomplete acceptance. Remote OK needs a successful post-fix live retest. Ashby partial records and multi-run usefulness need further investigation. Workable and real email templates are disabled. Provider policies and employer verification remain incomplete. Browser workflow is a manual launcher. No live schedule, multi-host locking or complete incremental feed support. Phase E remains unstarted.

## 19 December 2026 / D.1.2 continued

Reproduced 85 worker tests and 323 jobs at session start. Verified Jumia and Cloudflare, added reviewed-board registration with pause and edit protection, and corrected unknown trend values and cooldown display. Both scans succeeded. Current totals are 389 jobs, 2 eligible and 10 enabled boards out of 118. Seven cached decisions gained history without changing first or last observation. Migrations through 20261219001300 applied locally and on the D.1 stack. Final worker suite 100 passing after aligning three ambiguous hybrid expectations with the existing restriction queue. Ruff, strict mypy, formatting, npm test, lint, typecheck, build, rollback SQL and isolated profile and packet integration passed. No new dependency or commit.

D.1.2 remains open for Remote OK and Ashby after cooldown. Workable pending authorization evidence. Longitudinal yield and installed browser validation remain outstanding. Gmail is mock-only. Phase E unstarted.

## D.1 Git checkpoint

Prepared the D.1.2 changes following e770f96 for the requested main branch push. The remaining provider cooldowns and Phase E stop still apply.

## 20 December 2026 / D.1 acceptance review

Completed locally on main after a5bc02c. Reconciled the existing uncommitted capture, Gmail, Windows task and 01400 work. Fixed the 100-row registry cutoff, nullable Ashby flags and historical employer date conflicts. Added Unlimit and current source/cohort reporting. Local and isolated databases now through 01600. [Funnel evidence](DISCOVERY_RESEARCH.md) covers five scans, 216 raw, 19 retained, nine new. 399 saved job IDs, 129 employers, 14 enabled boards, 284 expired, 91 other exclusions, 24 review and zero eligible. No current verified facts. Two former leads active on Jobicy require date review.

Checks passed in the workspace with 117 pytest tests, Ruff, strict mypy (25 files), npm.cmd test, lint, typecheck, production build, integration, web smoke, transactional SQL, isolated discovery/profile suite including repeated imports, evidence, paired downloads, tracking and source-layout export. An elevated pytest run had two fixture setup errors. The normal workspace run passed twice. The obsolete launcher assertion and a Ruff fixture violation were corrected. Edge 159 real unpacked extension passed synthetic receiver transfer. Chrome 159 failed automatic unpacked loading. No real toolbar or employer extraction acceptance claimed.

Open work includes M-KOPA nullable field validation on the next permitted scan, Remote OK retest, Himalayas truncation, additional employer research, installed-browser checks and observing the actual scheduled trigger. Windows task pre-existed, Ready with previous exit zero. Gmail code and synthetic checks only. Owner authorized one labelled read after setup and sender confirmation. No credentials or connection. No live packet or CV download without eligible work and verified facts. Phase E unstarted. Owner authorized local commit only.

## 20 December 2026 / security and readiness milestone

Completed the [product audit](PRODUCT_AUDIT.md), [feature inventory](FEATURE_INVENTORY.md), [profile plan](CAREER_PROFILE.md), [integration review](INTEGRATION_SETUP.md), [user guide](USER_GUIDE.md) and [manual checks](MANUAL_ACCEPTANCE_TESTS.md). Updated existing policies, requirements and roadmap. Only docs and ignore rules changed. Preserved pre-existing ignore edits and the separate generated apps/web/AGENTS.md file. No commit.

Verified the requested local Web client is ignored, absent from index and available Git history. Zero common OAuth matches across 204 blobs. Private token and document ignore samples passed. node scripts/check.mjs and git diff --check passed. Existing local GET / returned 200 and private routes 307 signed out. Read-only database parity control had zero discrepancies. One draft master, 88 unverified facts, 401 jobs, no matches, packets or Gmail origins. The 14-day projection gave five apparent matches, all needing geographic review. No code, schema, app restart, mailbox, paid API or live provider run. Full build, worker, profile and browser suites were not repeated during this documentation-only audit.

In progress D.1. Blocked on owner profile confirmation, approval for next implementation and separate Gmail prerequisites. Prior provider partials, Chrome and scheduled-trigger verification remain open. Unstarted revised window, URL-first import, evidence editor, export and optional provider pilots. Phase E remains on hold.

## Audit Git checkpoint

Owner authorized commit and push on main following 51dfe5f. Extended ignore coverage for prefixed Gmail client downloads in config. Verified both local OAuth paths are excluded. The next product task remains owner review of the verified profile plan. No live integration or deployment is part of the Git checkpoint.

## Milestone 2 / 20 December 2026

Implemented the versioned Verified Career Intelligence Profile locally. [Profile guide](CAREER_PROFILE.md) and [manual acceptance](MANUAL_ACCEPTANCE_TESTS.md) supersede the earlier flat-list instructions. Added section-level, individual and selected review, correction and dispute workflows, structured skill/project evidence, preferences, owner-only export, version history and downstream safeguards. Applied 01700 on both local databases. Comparison of the active ID, master path, source digest and all facts before and after migration matched. Final owner read found one master and 88 facts, zero confirmed. No owner career changes, mail access, billing, submission, deployment or push.

Verified 126 worker tests, Ruff, strict mypy for 27 files, npm.cmd test, lint, typecheck, production build, local integration, signed-out smoke, four layout render checks, transactional discovery and profile SQL, isolated test:profile including actual test-server restart and private JSON. The sandbox initially blocked smoke traffic and the permitted local retry passed. An older original-layout test fixture was updated to express its explicit synthetic confirmation. Final production build passed. The extended profile suite passed once before the final reference handling, grouping and original-ID refinements. A second run was withheld with 9 of 10 daily test packets used. Final Edge 159 synthetic browser checks passed navigation, project JSON preview, saved preferences, 390px width, fact creation and reviewed selection. Live app and owner export both HTTP 200. No private data printed. Interactive owner acceptance is pending.

Credential check found an installed OAuth client in config/client_secret.json. config/privategmail-client.json absent. Both ignored and absent from index and available history including remote-tracking references. Connector still expects private/gmail-client.json. Remote main and local HEAD were both 502ee58. Milestone 2 changes remain local and unstaged. Prior generated apps/web/AGENTS.md left untouched. Next Milestone 3 Gmail preflight awaits authorization. Live eligibility remains seven days. Phase E unstarted.

## Milestone 2 Git checkpoint

Owner authorized the profile implementation commit and push to origin/main following 502ee58. npm.cmd test passed before staging. Credentials and generated apps/web/AGENTS.md remain outside this checkpoint.

## 2026-12-20 · AI Foundation and Intelligent Career Profile · partial acceptance

- Completed local key setup, grouped source review, consent-bound Gemini outline planning, cache, quota controls, versioned section and complete approvals. Synthetic two-page PDF produced 11 claims. A single live Gemini response associated employer and project evidence correctly and separated a lab. The smoke used synthetic text after local joining. Owner requests omit prose. Later outline signals and the free-only setting were tested offline.
- Passed 132 worker tests, strict mypy, Ruff checks and formatting, npm tests, lint, types, production build, web smoke, local integration, discovery SQL and four layout checks. Edge on the isolated stack approved two then eight claims, checked mobile width, opened the editor and edited one claim leaving seven approved. Local owner read-only preview showed 88 original entries, 72 review items, three unresolved contexts and zero approvals.
- GitHub run 50605781330 failed in Offline checks with exit 1. Public annotations lacked command detail. Corrected reproducible formatting failures in alerts.py and feeds.py. No remote rerun. Full test:profile rerun deferred due to the isolated daily packet allowance. No live provider rerun.
- Pending owner review, semantic quality for ambiguous unlabeled material and verification of scored documents after review. Full personal-text cloud interpretation is blocked by free-service data restrictions. Gmail authorization, SerpApi and Jooble activation and the next milestone remain unstarted.

## 20 December 2026 · reconciliation after 301659e

- Verified local main and GitHub main at 301659e. Despite its Copilot title the commit includes grouped profile rendering, save-organized, materialize, approval and scoring changes, the structured provider interface, Gemini transport and synthetic fixture changes. Avoid rebuilding them.
- The local version history now shows 88 entries with three approvals becoming 71 organized claims retaining three approvals, then 71 approved. One owner and one master. The running site returned 200 for profile and export, 71 approved claims, 15 display groups, stored true and zero pending. Earlier 72-item preview and zero-approval notes are historical. This establishes persistence, not semantic quality or owner acceptance.
- Current eligible count, linked matches and linked packets are all zero. The SQL window remains 168 hours. No discovery refresh, real scoring, mailbox or cloud requests to AI during this audit.
- GitHub Actions 50620438969 failed Offline checks and skipped layout and database steps. Local npm test, lint, typecheck, strict mypy and 132 pytest cases passed. Ruff check failed FURB167 at semantic.py line 100. Ruff format check failed semantic.py and semantic_smoke.py. Build, integration, browser and packet tests were not rerun during this audit.
- Previous authorized synthetic Gemini call measured 1219.54 ms and 573 tokens. Eleven section codes matched the locally prepared fixture. A proposed cross-context lab join was blocked. No comparable Groq or Ollama result. No further live request authorized. Remaining work includes actual browser regression coverage and evidence-based scoring or export acceptance. Later integrations and Phase E remain on hold.

### Profile presentation update after 301659e

Implemented the requested Master Career Profile overview using existing records, with a live status badge, summary, organization and role table, skill tags, featured project, repository and clarification area. Details, corrections, approval, import and scoring remain available. No owner decisions changed. Local Edge verified the approved badge, three jobs in six cells, skill preview, repository link and expandable tools. No horizontal overflow at 1280, 517, 390 or 320 pixels. Typecheck and production build passed. Visual owner acceptance and the previous end-to-end checkpoints remain open.

### Profile workflow verification on main at 7652dd8

- Read-only Edge checks against the running owner site before and after synthetic testing returned the same saved version and identical overview content across cache-bypassing refreshes. 71 organized and verified claims, three jobs in the employment table, no unresolved context selectors, no default evidence editor. Owner version count stayed at 18 and the latest timestamp did not change. No owner profile writes or external AI calls.
- Fixed match and packet evidence links to open the editor before targeting the claim. Rendered stored fragment wording and line numbers in the evidence view and edit form. Corrected lint and formatting of the clarification rule and fixture without changing classification. Added scripts/organized-browser.mjs and a held/ambiguous claim regression.
- On isolated migration 01700, Edge uploaded a two-page synthetic PDF, saved and refreshed 12 pending claims, resolved an ambiguity, approved 2 then 12, corrected a merged claim and retained 11 approvals. Two matches used the new version, with one verified evidence reference. Both links opened the source. The generated packet had ten verified entries with unchanged IDs, wording and contexts. PDF and DOCX had distinct employment, project, lab and education headings and excluded the pending edit. Repeated the flow with manual draft preview after the automatic budget was consumed.
- Passed 133 worker tests, strict mypy, Ruff lint and format, npm test, web lint, typecheck, build, web smoke, transactional profile_review.sql and focused browser regression. The broader test:profile suite was not run because only one automatic slot remained at the outset. No later milestone started. Owner acceptance remains open.

### Owner review after 7652dd8

Owner approved moving forward from the improved profile workflow. No separate manual line-by-line sign-off claimed. Live scoring and tailoring remain unverified against real vacancies. Verification fixes are still uncommitted. Next priority is offline mail readiness. Desktop client present, sender settings and refresh grant absent. No mailbox access.

### Discovery eligibility and freshness · synthetic implementation checkpoint

Based on main 84e552be8167d90989d33d891c70acd204a80fc9. Added migration 01800, rolling original-date boundaries, dashboard and source statistics, stricter geographic and role checks, and regression coverage. No credentials, live provider calls, real profile access or persistent migration. Profile acceptance is preserved.

Passed 172 worker tests, Ruff checks and format, strict mypy, frontend lint, typecheck and production build. Python observations matched the SQL discovery view for 32 synthetic scenarios including the nine requested. Transactional discovery.sql passed on isolated phase-d1-check with migration 01800 and rollback verified. Dashboard rendered against stub data across all six windows including failed source counts. No live yield measurement. Activation pending. No mail or additional discovery provider work.

### Migration 01800 activated locally on 20 December 2026

At main 84e552be8167d90989d33d891c70acd204a80fc9 plus the local discovery changes, verified the pending ledger and applied only 20261220001800 to the working local database. All 18 profile versions had an identical combined fingerprint before and after. All 71 claims remain approved. No window override. Source runs remained at 38. No provider, mailbox, scoring, credential or listing changes.

Read-only SQL and dashboard component rendering with local view results agreed. Before and after at 16:20 Lagos, total 401 unchanged, eligible 0 to 5, verification 22 to 56, outside window 301 to 235, other exclusions 78 to 105. The revised gate accepted none of the five stored passes. Historical gate reconciliation remains open. No new integration started.

### Offline reconciliation from 84e552b

Read-only comparison completed at 16:26 Lagos on 20 December. Validated 401 rows, 250 proposed origin changes and 105 projected dashboard changes. Proposed totals are zero eligible, 37 to verify, 235 outside window and 129 otherwise excluded. Private CSV verified and ignored. No database updates, profile changes, live calls or scoring. Historical writes pending review.

## Historical review applied on 20 December 2026

Local main 84e552be8167d90989d33d891c70acd204a80fc9 with pending discovery edits. Supersedes the dry run. Reviewed 104 scope changes and one SRE against cached evidence. Kept 15 location exclusions and nine verification decisions for plausible adjacent roles. Applied 80 outside-scope rules and one incompatible location (SRE hiring list specifies Singapore, Sydney and Melbourne) to job_origins.data.rule only after rollback rehearsal and snapshot checks. Private historical-audit.csv records the 105 decisions. Left 145 age-masked differences untouched.

Fresh owner session verified all 401 stored rules against the review and baseline. search_counts, discovery_filters and decision_counts agree at 14 days. Eligible 0, verification 45 (18 date and 27 geography), outside window 235, other exclusions 121 (82 scope, 32 location, 7 internships). Database views checked, browser rendering untested. No provider calls or profile changes. These historical decisions may be overwritten on re-ingestion.

Next task is to add synthetic worker regression tests for the missed adjacent duties and explicit hiring lists before any source refresh. Run .venv\Scripts\python.exe -m pytest services/worker/test_discovery.py and npm.cmd test. Git checkpoint, coverage measurement, connectors and scoring remain pending.

## Discovery Git checkpoint and local CI · 20 December 2026

Checkpoint on main after 84e552be8167d90989d33d891c70acd204a80fc9. Identify the commit with git log -1 --oneline -- supabase/migrations/20261220001800_discovery_window.sql. Historical database edits and private audit files stay local.

Passed installed dependency check, npm tests, lint, TypeScript, Ruff checks, strict mypy, 172 worker tests, four synthetic layout checks, production build and web smoke. Isolated D1 stack upgraded from 01700 to 01800 and passed discovery SQL. A temporary integration copy targeting D1 with synthetic accounts and process-only web configuration passed replay, access isolation, login, dashboard and logout. No clean Linux install or hosted CI run. Extra npm run test:profile passed discovery checks then failed at scripts/profile-check.mjs line 270 expecting literal Skills: Linux on /profile. Later assertions did not run.

Next task is to verify the synthetic skills evidence in the accepted profile interface and reconcile that assertion. Reproduce in PowerShell with $env:CAREEROPS_DISCOVERY_TEST='1' then npm.cmd run test:profile. Push and hosted CI, classifier regressions, coverage measurement and connectors remain pending.

## 21 December 2026 — profile regression and eligibility checks

Main after c44ce48. The default page loads organized rows asynchronously. The isolated D1 profile check now verifies the source ID and unapproved Linux claim from organize and the original line in the skills editor. Full test passed including restart and private history. Run $env:CAREEROPS_DISCOVERY_TEST='1' then npm.cmd run test:profile only with the isolated D1 stack.

Added duty-based adjacent engineering review and vacancy hiring-list checks. Complete recognized foreign-only hiring lists override worldwide labels. Unrecognized lists require verification. 189 worker tests passed including 17 new synthetic cases. Ruff and strict mypy passed. No historical writes, real profile changes, source refresh or provider access. GitHub Actions must be checked for the pushed SHA via git rev-parse HEAD. Next task after CI is a read-only comparison of the revised rules with the 105 private audit decisions before any source refresh. Coverage and connector work remain pending.

### Hosted CI follow-up on main, 21 December

Pushed c44ce48 and d42efe9. Run 50727384158 failed TS2307 before build. The profile stylesheet was tracked but framework types depended on generated next-env.d.ts. Added apps/web/framework.d.ts referencing Next types. Reproduced one error with generated files excluded, then zero after the fix. Check the replacement run for git rev-parse HEAD before the offline audit.

### Hosted database check on main

Run 50727693005 on 54a91f8 passed offline checks and document layouts, then Docker could not bind 54322 on the runner. Use database port 25432 in the disposable CI checkout only. Local config and REST API port remain unchanged. Verify the final run for the workflow commit with git log -1 --oneline -- .github/workflows/ci.yml and GitHub Actions.

## Jooble Nigeria and SerpApi Google Jobs · 21 December 2026

Main e22d4df99c82eeb9354228494a060323955d3c0a with local milestone edits. Previous GitHub Actions run 50728051171 succeeded for that base. These new edits have only been checked locally.

- Jooble Nigeria is implemented with fixed regional POST, page numbers, snippet and salary attribution, separate update time and unknown publication fallback. Eight daily requests locally with a hard 100 ceiling. Key setting present, validity and regional access unverified.
- SerpApi is implemented with a free account check, separate Nigeria and worldwide remote queries, bounded page tokens, nested posting evidence and application options. Six daily requests including account lookups. Key setting present, actual quota and access unverified.
- Both are explicit only. No live calls, credentials in output, daily sweep, new billing, historical rewrites or master profile changes. Provider permissions, inventory and actual yields remain unverified. Different links and incomplete evidence can prevent cross-source merges. No application links are fetched.
- Files include config/sources.json, services/worker/{search_providers,discover,feeds,listings,test_search_providers}.py, apps/web/app/discovery.tsx, apps/web/app/discovery/page.tsx, supabase/tests/discovery.sql and the integration setup, source policy, inventory, roadmap, decisions, progress and handoff documents.
- Passed 230 Python tests including 41 new synthetic cases, Ruff, strict mypy, web lint, typecheck, build, signed-out smoke and isolated rollback SQL covering replay, attribution, unknown dates and failed versus successful health. No real credentials used by automated tests.
- Safe local checks are .venv\Scripts\python.exe -m pytest -q services/worker/test_search_providers.py and npm.cmd test. See [setup and request limits](INTEGRATION_SETUP.md). Keep other milestones on hold.
- One next task is to verify a single Jooble Nigeria page after confirming the regional free key, remaining quota and permission to retain results. Check date verification and source health before any wider run.

## Broad discovery and pathway opportunities · 21 December 2026

Main e22d4df99c82eeb9354228494a060323955d3c0a with local provider and pathway changes. No live searches, profile edits, re-imports, historical writes or deployment.

- config/sources.json and services/worker/search_providers.py rotate two phrases per UTC day within unchanged budgets. Jooble covers Nigeria. SerpApi runs one Nigerian and one worldwide remote query. No CV text is sent.
- services/worker/feeds.py, discover.py, intelligence.py, listings.py, keywords.py and opportunities.py compare duties locally with approved capabilities. New source observations carry versioned evidence and gaps. Profile-aware discovery bypasses the legacy standalone title screen.
- apps/web/app/discovery.tsx adds Direct fit and Adjacent / pathway views and publication-first ordering. Evidence uses the most recent origin. Older records need reassessment before they receive current labels.
- services/worker/test_opportunities.py, test_search_providers.py, supabase/tests/discovery.sql and scripts/profile-check.mjs cover the revised flow. All 259 worker tests, strict mypy, Ruff, web lint, typecheck, build, isolated rollback SQL and authenticated dashboard route checks passed. Route checks verified loading on the synthetic D1 stack. They did not measure live yield or exercise the full profile suite.
- English duty patterns can miss unfamiliar wording. Short snippets, seniority and work rights may need review. Provider credential validity and live coverage remain untested.
- Safe checks are .venv\Scripts\python.exe -m pytest -q services/worker and npm.cmd test. See [user guide](USER_GUIDE.md) and [search controls](INTEGRATION_SETUP.md).
- One next task is a read-only comparison of new duty-based decisions against the 105 cached audit records. Live provider checks and broader discovery remain pending.

## Provider verification on main after e22d4df - 21 December 2026

Both server-side settings were present. One authorized Jooble Nigeria POST for DevOps Engineer returned HTTP 200. All ten rows normalized and all lacked trustworthy original dates. They require date verification if otherwise eligible. One SerpApi account GET returned HTTP 200 with zero monthly price and 249 searches remaining at the check. Google Jobs search access is mock-tested only. The account lookup used the one authorized SerpApi request. No retries, paid calls, saved listings, changes to the approved profile or full scans. The private request counter recorded both attempts.

Provider scope covers config/sources.json, services/worker/{discover,feeds,listings,search_providers,test_search_providers}.py, both discovery dashboard files, supabase/tests/discovery.sql and provider documentation. The separate pathway classifier and scoring edits remain local. Offline checks passed for 41 provider cases, including bounded searches, error sanitization, deduplication and date handling. Run .venv\Scripts\python.exe -m pytest -q services/worker/test_search_providers.py and npm.cmd test. See [setup](INTEGRATION_SETUP.md). Locate this checkpoint with git log -1 --oneline -- services/worker/search_providers.py.

Next provider task is a separately authorized single Google Jobs results page after a fresh free allowance check. Do not repeat the Jooble probe or assume the current quota from this snapshot.

## Pathway checkpoint on main after e1cf32c

Provider commit e1cf32c passed GitHub Actions run 50732129303. This checkpoint includes the remaining duty-based discovery, approved evidence, dashboard, regression and documentation changes. Find its SHA with git log -1 --oneline -- services/worker/opportunities.py. Earlier pending-commit notes are historical. The combined worker suite passed 259 tests, and isolated D1 checks verified review status and dashboard routes. No additional provider requests or historical updates.

Next task is a read-only comparison with the 105 cached audit records before changing historical classifications. Run .venv\Scripts\python.exe -m pytest -q services/worker/test_opportunities.py first. Live Google Jobs verification remains pending separate authorization.

## SerpApi live page verified on main acd5d308390466fce07d5bf933c68dbcf0255490, 21 December 2026

The owner authorized this one-page check. Free account preflight returned HTTP 200 with 249 searches available before the search. Google Jobs returned HTTP 200 for IT leadership Nigeria, location Nigeria, gl=ng, hl=en. Ten unique results normalized, zero invalid and zero duplicates. All had IDs, attribution, employer, location, description, apply options and an HTTPS link. No links were opened. Six had posting labels. None supplied a reliable original publication date. Five passed geography alone, two required restriction checks and three needed location checks. No fit, freshness or application eligibility was established. Partial means another page was available and the one-page cap stopped pagination.

All 41 mocked provider tests passed. No retry, additional search, post-search quota lookup, saved listings, profile access or provider key output. Only the local request counter changed outside these notes. Safe check is .venv\Scripts\python.exe -m pytest -q services/worker/test_search_providers.py. Next task is a read-only comparison of the 105 cached audit decisions with the pathway classifier. Wider live discovery remains pending.

## Saved discovery results on main acd5d30, 21 December 2026

Owner requested actual additions. Baseline 401 saved, 44 review, zero eligible. Jooble returned 40 results over four pages, 17 duplicates, 23 new jobs. Google Jobs returned ten unique jobs before the second search failed with a generic transport or response error. The first page persisted and the failed source status was retained. No retry. The free allowance was checked first and the local SerpApi daily budget was exhausted. Four approved Greenhouse boards added 37 records. Only the 70 new records were reassessed. Updated 22 classification and explanation fields without changing profile data or the 401 older vacancies.

Final 471 saved, 55 review, 265 outside window, 151 otherwise excluded and zero eligible. Of 70 additions, 11 are review leads (8 Jooble, 2 Google Jobs, 1 Moniepoint), 28 outside window, 31 otherwise excluded. None of the 33 aggregator listings had a verified original date. No job was submitted. Provider links and relative ages need independent confirmation. Source-run counters reflect ingestion, dashboard counts reflect corrections.

Local edits diversify Jooble first pages, narrow the broad IT leadership phrase, report transport errors safely, preserve incomplete technical ads for review, improve location recognition, reject weak signals, and add provider views and a manual two-source command. 268 worker tests, Ruff, strict mypy, production build, TypeScript, lint and a mocked two-source command passed. Authenticated local dashboard verified 8 Jooble cards, 2 Google Jobs cards and 0 active. The combined command was simulated after the real individual imports. No automatic schedule.

Next task is to verify original publication and current application availability for the Renmoney SRE lead from permitted employer evidence before marking it eligible. Keep the 105 historical comparisons separate. Safe check is .venv\Scripts\python.exe -m pytest -q services/worker. No further live requests in this session.

## Verification of 11 imported review leads on 21 December 2026

Main acd5d308390466fce07d5bf933c68dbcf0255490 with pending local discovery changes. [Review by vacancy](LEAD_VERIFICATION_20261221.md) records exact links, date confidence, application availability and verification rules. Three employer forms visible, four additional hiring-channel leads and four unconfirmed current routes. The only verified original date was 15 December for Moniepoint / TeamApt 4034390101. Fit, work rights and travel still require review. No changes to job decisions, candidate evidence, provider configuration or application state. Check documentation with npm.cmd test.

Next task is to review a permitted, dated employer record for the Talent Hackers Cloud / Deployment Engineer contract sHDejl54LA against the current posting before any freshness decision. Keep the other unknown dates in review and the 105 older classifications separate.

## Discovery review on 21 December 2026

Main based on acd5d308390466fce07d5bf933c68dbcf0255490. Migration 01900 active locally. [11 reviewed leads](LEAD_VERIFICATION_20261221.md) include three visible forms, four advertised and four unconfirmed. Two verified publication dates, nine unknown. Sand Tech added 28 distinct records and dated one existing lead. Dashboard totals were 499 saved, 0 active, 50 needing verification, 151 excluded and 298 aged out. Private compatibility notes cover all 11. No profile changes or applications.

Read-only reassessment of 105 historical records projects 86 location exclusions, 15 restriction checks, one fit check, one outside scope and two aged out. 80 decisions would change. Twelve possible pathways, zero eligible. No bulk writes. Private files compatibility-20261221.md and pathway-reassessment-20261221.csv remain outside Git.

Passed 273 worker tests, Ruff, strict mypy, isolated discovery SQL, npm.cmd test, lint, typecheck, production build and web smoke. Local authenticated dashboard returned three application forms spanning three distinct freshness states, one undated form, ten reviewed cards on the first page and zero active. Manual application checks need refreshing after seven days. No new paid searches or scheduled runs.

Next task is to review the 80 proposed changes against current origin checksums before authorizing historical updates. Run git status -sb and .venv/Scripts/python.exe -m pytest -q services/worker. Keep Phase E on hold.

## Gmail offline implementation on 21 December 2026

Local main based on c99f203e70515043ab84677061c77ce96bac2d19. Added offline setup and preflight, existing Desktop client fallback, approved sender validation, primary mailbox check before grant storage and every read, profile-based review and Gmail alerts filter. Desktop client detected. No private sender settings or grant. No live connection, Gmail requests, profile edits or imported messages. Real template yield unknown. Plain text only, up to 20 labelled messages.

Passed 280 worker tests, Ruff, strict mypy, npm.cmd test, lint, production build and signed-in local Gmail filter. Next task is owner configuration via npm.cmd run gmail:setup followed by npm.cmd run gmail:check. Follow [setup](INTEGRATION_SETUP.md). Obtain explicit approval before connecting and reading. A9 remains pending. Historical decision review, remaining original dates, employer expansion and discovery acceptance remain open. Phase E on hold.

### Gmail setup checkpoint on 21 December 2026

Main c99f203. Owner completed local setup. npm.cmd run gmail:check passed for Windows, Desktop client and account/sender configuration. No grant present. All 24 targeted Gmail and acceptance tests passed. Next task is explicit live authorization before npm.cmd run gmail:connect. No mailbox access at this checkpoint.

### Gmail connection attempt on 21 December 2026

Main c99f203. Owner authorized connection and one labelled import. The three-minute consent attempt ended without a saved grant. The connector returned a generic failure, so the exact browser outcome is unknown. Offline setup still passes, 24 targeted tests passed, and the local baseline was 499 vacancies with zero Gmail origins. No message read or import attempted. Next task is to confirm the browser outcome with the owner and retry npm.cmd run gmail:connect when ready. Only after a verified grant run npm.cmd run gmail:read once and compare aggregate local counts.
Owner confirmed Google 403 access_denied for developer-approved testers only. Next task is for the owner to add the configured account under Google Auth Platform > Audience > Test users in the Desktop client's project, then retry consent. Keep the project in Testing.

### Gmail consent retry after tester registration

Main c99f203. Google read-only consent and expected account verification succeeded. Windows-encrypted grant saved outside Git. All 24 targeted tests passed. Docker Desktop engine was offline and automatic review blocked startup pending owner approval. No messages read. Next restore the local database with approval, verify counts and run npm.cmd run gmail:read once under the existing authorization.

### Gmail single live import completed

Main c99f203. After owner approval, started Docker Desktop and restored CareerOps. Verified local sign-in. One authorized npm.cmd run gmail:read succeeded after account and label verification. Zero alerts recognized, zero additions, 499 vacancies before and after, zero Gmail origins. 50 existing listings compared locally. No message counts or rejection reasons reported, so the cause is unknown. A9 positive import remains unverified. Authorization consumed. Revoke the test grant via Google Account connections. No further reads without explicit authorization.

Next task is to add aggregate counters for labelled messages, sender matches, usable plain text and recognized listings with synthetic fixtures before requesting a new test. Keep messages and addresses private. Pending historical review, date verification, employer expansion and discovery acceptance remain open.

## Gmail extraction and employer review, 21 December 2026

Main based on c99f203e70515043ab84677061c77ce96bac2d19. Migration 02000 applied locally. Added inert HTML and plain-text digest parsing for four alert providers, aggregate skip diagnostics, bounded extraction and cross-source duplicate detection. No new live Gmail access. The prior zero-result read remains the only live trial. A9 positive live yield is unverified. No profile edits, outreach or applications.

Passed 288 worker tests, Ruff and strict mypy, web lint, typecheck and production build. Six synthetic messages yielded two unique alerts in isolated database date review. Replay added zero. Cross-source, ownership and freshness SQL tests passed and rolled back. The signed-in dashboard showed four application forms including GiveDirectly and zero working Gmail jobs.

[Historical review](HISTORICAL_REVIEW.md) confirmed 105 checksums. Of 80 changes, 77 are supported and three held. None applied. [Vacancy review](LEAD_VERIFICATION_20261221.md) retains nine unverified originals. GiveDirectly added four jobs, one fresh. Latest local totals were 503 saved, 51 in review, 301 outside the rolling window, 151 excluded and zero eligible.

Next task is to review individual work authorization and the five-year professional and three-year technical delivery requirements for GiveDirectly 4765036005 against approved evidence. Use the Application forms view. Keep the three historical exceptions, any bulk application of the 77, further employer evidence and positive Gmail acceptance pending. No additional mailbox reads without fresh authorization. Phase E remains on hold. Safe check is .venv/Scripts/python.exe -m pytest -q services/worker.

## Discovery follow-up on 21 December 2026

Main 12bfc2d3598e10b2a9d6a48c219dc6385b4838ac plus local changes. Owner authorized one Gmail import. Three approved LinkedIn digests produced 18 distinct new jobs, 12 UK and six US. Both stored pages verified. No further reads. The approved profile was read locally only. GiveDirectly remains a pathway pending hands-on tenure, rights and travel. See ignored private/givedirectly-review-4765036005.md.

Applied 77 supported decisions and resolved three exceptions. See [historical outcomes](HISTORICAL_REVIEW.md). [Nine dates](LEAD_VERIFICATION_20261221.md) remain unknown. Verified a fifth application form. Karat and Alpaca scanned 20 and 76 records, retaining 9 and 71. The Nigeria-filtered Himalayas run reached the 15-page cap, 284 results, 139 retained, 98 net additions. Partial coverage. One initial Microsoft AI recommendation lacked required production-tool evidence and was moved to fit review. No eligibility threshold was lowered.

Latest total 699 saved, 101 review, 423 outside window, 175 excluded including internships, zero fully eligible. Verified authenticated dashboard with five forms, 18 stored Gmail records and zero active. Remaining work includes better Nigerian yield, exact original dates and individual fit confirmation. Phase E stays on hold. Next task is to confirm the GiveDirectly hands-on timeline, personal work authorization and up to 20% international travel. Use npm.cmd test and .venv/Scripts/python.exe -m pytest -q services/worker. No new mail access, application or profile change.

Verification passed on 21 December 2026. 291 worker tests, Ruff lint and formatting, strict mypy, web lint and TypeScript, npm.cmd test and git diff --check. Local changes remain uncommitted. The one-time Gmail permission is spent.

## Dashboard, application tracking and extension capture

Main implementation f84cfbc7aee9cf1e59bedf0e6b5eb566297e0012 was pushed to origin/main and matched git ls-remote. Migration 02100 is active on the local app and the isolated stack. Existing events remain append-only. The earlier discovery changes in the working tree are outside this milestone and were left unstaged.

Open Jobs to sort by first import or highest current evidence score. Select a listed location and Show jobs. Use Track application to record a status, then Applications to set, complete or reschedule a reminder. Only confirmed Applied events count as submissions. Due is a Lagos calendar reminder on the current event, with no automatic date or message. Ready still requires an approved packet. Reload the unpacked extension to capture cleaned links. Only the exact public Unlimit UUID path supports click-to-read. See [usage, count definitions and limitations](APPLICATION_TRACKING.md).

Passed npm.cmd test, lint, typecheck and production build, plus Ruff, strict mypy and 291 local worker tests in the existing working tree. Synthetic tracker SQL passed on the isolated database. Headless Edge at 375 and 1280 pixels verified dashboard totals, mixed scores and nulls, both sorts in three countries, location restrictions, Applied confirmation, timestamps, reminders, manual save and duplicate replay. Synthetic adapter tests covered visible dates, navigation guards, edits and fallback. Edge also passed unpacked draft transfer to a synthetic receiver. No live extraction, job search, mail read, application or deployment. Git whitespace checks passed.

Remaining limitation - country labels depend on listed location text. Unsupported pages need manual details and some links require manual correction after query cleanup. Next task is owner acceptance of the Jobs and Applications flow using one synthetic application on the isolated stack. Recheck with node scripts/organized-browser.mjs --tracker using the local CLI on PATH. Stop here pending review.

## Personal job tracker, 22 December 2026

Branch `main` from `3c33c676440ff6b410cb99bf46ee72d356f51f3b`. Find this milestone with `git log -1 --oneline -- supabase/migrations/20261222002200_personal_jobs.sql`. Migration 02200 is active on the isolated stack and local database. Signed-out loopback check returned 200.

- Add job opens `/discovery#capture`. Read one enabled and verified Greenhouse or Lever job, review the draft or paste public details manually. Save records an initial Saved event. Duplicate URLs reuse a job. Edit standalone imports with a revision check. The original URL stays fixed and multi-source records remain protected.
- Imports and edits run local matching against approved evidence. Highest match is the default. Use Newest added for chronological order. Refresh local matches after profile changes for eligible, verification and manual jobs. Review match shows requirements, gaps and fact links. A comparison never clears eligibility flags. Use the job status form and Applications for history, confirmed submissions and follow-ups.
- Passed 298 worker tests, Ruff lint and format, strict mypy, npm test, lint, typecheck, production build, signed-out smoke and isolated discovery, tracker and profile review SQL suites. Synthetic browser tests at 375 and 1280 px covered ranking, reminders and history. Also checked draft editing, manual fallback, duplicate handling, missing dates, stale edits and score invalidation. Rerun with `node scripts/organized-browser.mjs --tracker` after building with the isolated synthetic stack available and local Supabase CLI on PATH.
- Limits remain on extraction. Provider responses were mocked. Live availability was not tested. Unknown or conflicting dates stay uncertain. Prior extension and documentation work is separate. No real profile tests, live discovery, mailbox, external AI, submission or outreach. AI and automation remain paused.

**One next task** - Owner acceptance of the tracker. Save a public vacancy of your choice, inspect its match, record Preparing and reload Applications to confirm its history.
