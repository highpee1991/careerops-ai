# Windows development

Run from the existing repository root in PowerShell. No installation or secrets are needed for the bootstrap scripts.

```powershell
git status --short --branch
git log -3 --oneline
node scripts/check.mjs
node scripts/setup.mjs
```

Both scripts signal failure with a nonzero exit. Setup probes the selected Node 24 line, Python 3.11–3.15 candidates and a Linux Docker server. It does not establish package compatibility. If sandbox aliases fail, verify python --version and py --version in host PowerShell. Use npm.cmd with restricted execution policy.

If Docker reports a missing pipe, start Docker Desktop from Start, select Linux containers and wait for readiness. Retry

```powershell
docker info --format '{{.ServerVersion}} {{.OSType}}'
node scripts/setup.mjs
```

If still blocked, check [Docker Windows requirements](https://docs.docker.com/desktop/setup/install/windows-install/) including servicing status, virtualization and backend. Build 19045 alone does not prove support. Do not change system settings without permission.

## Phase A only

[Node releases](https://nodejs.org/en/about/previous-releases) list 24 as LTS. It meets the [Next.js minimum](https://nextjs.org/docs/app/getting-started/installation) of 20.9 and [Supabase CLI minimum](https://supabase.com/docs/guides/local-development/cli/getting-started) of 20. Check [Python support](https://devguide.python.org/versions/) and test worker dependencies before pinning.

The CLI is pinned in the root workspace. Verify it after installing the lockfile.

```powershell
npm.cmd ci
.\node_modules\.bin\supabase.cmd --version
```

Keep the lockfile and use npm.cmd ci on subsequent clean setups. Avoid global installation. Local Supabase startup requires Docker. Never put real inputs outside private/. Git ignores are a safeguard only. Before any authorized checkpoint inspect git status, git diff --cached --stat and git diff --cached locally for unrelated or private material.

## Phase A local walkthrough

Use the pinned Python 3.15.0 and Node 24.21.0 on Windows. Keep Docker Desktop running with Linux containers. From a clean checkout run these commands in the root. Skip virtual environment creation if already present.

```powershell
npm.cmd ci
python -m venv .venv
.\.venv\Scripts\python -m pip install --only-binary=:all: -r services/worker/requirements.lock
.\.venv\Scripts\python -m pip check
npm.cmd test
npm.cmd run lint
npm.cmd run typecheck
.\.venv\Scripts\ruff check services/worker
.\.venv\Scripts\ruff format --check services/worker
.\.venv\Scripts\python -m mypy --strict services/worker
.\.venv\Scripts\python -m pytest -q services/worker
.\.venv\Scripts\python services/worker/worker.py validate
npm.cmd run build
node scripts/web-smoke.mjs
```

Start the dedicated local stack. First startup downloads Docker images and applies migrations. Keep CLI output private because it may include local keys.

```powershell
npm.cmd run supabase -- start
npm.cmd run integration
npm.cmd run dev
```

Integration seeds two synthetic vacancies twice, exercises owner and denial paths, and launches a temporary production server on port 3278. For a normal import without the tests use `npm.cmd run fixture`. Both commands are for this disposable local project only. They create synthetic local Auth users as needed and store generated credentials under ignored private/. The runner refuses to overwrite conflicting web configuration.

Open http://127.0.0.1:3000 and use the credentials from private/demo-owner.json locally. Look for the synthetic label, two vacancies and mock skill tags. Sign out and revisit the page. The sign-in form should return. Sessions expire after at most one hour. Use Ctrl+C to stop Next and `npm.cmd run supabase -- stop` to stop local services without requesting volume removal. Never expose this development stack publicly.

## Phase B discovery

Start Docker and local Supabase using the Phase A instructions. Existing Phase A installations keep their owner and data. Run the additive migrations before discovery. Fresh Supabase startup applies them automatically.

```powershell
npm.cmd run supabase -- migration up
npm.cmd run fixture
npm.cmd run discover
npm.cmd run check:jobicy
npm.cmd run dev
```

Use the fixture command once to initialize local owner credentials on a new machine. Explicit discovery initiates live public reads. There is no background schedule. The optional Jobicy status check only sends previously discovered Jobicy numeric IDs. Check the dashboard at http://127.0.0.1:3000 and reload after each run. Today includes all newly retained records regardless of eligibility. Active is evaluated on each request. A partial source can supply records. Review the cause before retrying. The worker skips feeds still cooling down. A skipped run does not refresh results.

For a permitted manual import, put a UTF-8 JSON array in ignored private/listings.json and run `npm.cmd run import`. Use a stable external_id for edits. Include title, company, location and HTTPS listing URL. Supply the original timestamp with offset or null. Use closed only for confirmed closure. The following illustrates the schema with fictional data. Keep synthetic test examples out of the live database.

```json
[{
  "external_id": "example-board-123",
  "company": "Example Employer",
  "title": "Cloud Engineer",
  "location": "Lagos, Nigeria",
  "url": "https://example.org/careers/123",
  "description": "Permitted listing text",
  "remote": false,
  "posted": null,
  "closed": false
}]
```

To check database behavior after owner initialization, run the following transactional test. It rolls back synthetic rows.

```powershell
Get-Content -Raw supabase/tests/discovery.sql | docker exec -i supabase_db_careerops-ai psql -U postgres -v ON_ERROR_STOP=1 -q -o /dev/null
```

## Phase C · private profile and fit scores

For an existing installation, install the updated worker lockfile, start local Supabase if necessary and apply the additive migrations. Stop any running Next server before rebuilding.

```powershell
.\.venv\Scripts\python -m pip install --only-binary=:all: -r services/worker/requirements.lock
npm.cmd run supabase -- migration up
npm.cmd run build
npm.cmd run dev
```

1. Sign in at http://127.0.0.1:3000 and open **Career profile & scoring**. Use the owner-only local installation on a trusted computer. Anyone with the demo credentials or local admin access can access private data.
2. Upload selectable-text PDF, DOCX or UTF-8 TXT up to 1 MiB. Limits are 30 PDF pages, 300 nonempty extracted lines, 4,000 characters per line and 100,000 total characters. No OCR. Extraction reads DOCX paragraphs and table cells. Check line breaks, order and omissions.
3. Confirm only accurate complete lines. Select employment, project, lab, skills, certification, education or other context. Leave ambiguous lines unchecked. Re-import a corrected document to change text. Save the review. Each upload and review creates a retained version.
4. Click **Score eligible jobs locally** and open Active. Expand match evidence and follow a fact link to its profile line. No profile data is sent to an AI provider. Re-run after new jobs or approvals. Jobs with no recognized requirements stay pending. A local request times out after 90 seconds. Retry to reuse completed matches.

### Optional provider

Default local scoring requires no keys. Only after checking source rights, provider terms and actual model pricing, configure ignored private/ai.json locally with fields consent (boolean), approved_sources (exact source names in a JSON array), model (supported structured-output model ID), key (private API key), daily_cap_cents and max_request_cents (positive integer US cents). Keep keys out of chat, Git and the web workspace. Empty or missing configuration cannot make paid calls. The UI also requires opt-in on each external run.

Only a single explicitly permitted origin can be sent. Himalayas and mixed origins are blocked. The request contains extraction instructions and at most 8,000 description characters with basic contact and URL redaction. It requests at most 1,800 output tokens, no tools and store=false. Redaction cannot guarantee removal of all personal references. Check the [API documentation](https://developers.openai.com/api/docs/guides/structured-outputs) before enabling.

Set max_request_cents to a conservative upper bound for the configured model. A local SQLite ledger reserves that amount per attempt before network access, including failures, and stops at the Lagos-day cap. This is a reservation limit, not a provider billing guarantee. Keep the ledger intact. No paid call was made during development.

### Isolated profile test

With a production build available, use a separate local project for fictional uploads. Run from PowerShell. Keep CLI output private.

```powershell
$testDir = 'private/phase-c-check/supabase'
New-Item -ItemType Directory -Force $testDir | Out-Null
Copy-Item supabase/migrations $testDir -Recurse -Force
(Get-Content supabase/config.toml -Raw).Replace('careerops-ai','careerops-phase-c-check').Replace('54321','55321').Replace('54322','55322') | Set-Content "$testDir/config.toml" -Encoding ascii
npm.cmd run supabase -- start --workdir private/phase-c-check
npm.cmd run supabase -- migration up --workdir private/phase-c-check
npm.cmd run test:profile
npm.cmd run supabase -- stop --workdir private/phase-c-check
```

The test checks the dedicated API port 55321 and starts a temporary web server on 3280. It does not import into the main profile.

## Phase D · application packets

On an existing installation update the worker lockfile, apply migrations and rebuild using the Phase C commands above. ReportLab renders the PDF with its bundled Vera fonts. The DOCX uses native paragraphs and headings. The local app requires the Python virtual environment even in production build mode.

1. Sign in and open Career profile. Confirm exactly one name line and at least one contact line using their corresponding contexts. Confirm career evidence separately. Save and rescore. These identity fields appear in private files and do not affect scoring.
2. Scoring can generate up to ten new automatic pairs per Lagos day for eligible matches at 75 or higher with no mandatory gaps and at least one included match. The worker selects exact confirmed lines. It skips previously prepared job and profile revisions. Automatic generation is local and does not send documents.
3. Open Application packet & history on a job card. A current eligible match is required for preparation. Build a draft or start another version. Compare the original and proposed lines. Uncheck unwanted lines and select optional screening answers. Save changes before approving. Reset restores the verified lines.
4. Review the saved preview and evidence before approving both files. Unsupported edits cannot be approved. To substantiate a genuinely new assertion, import the correct source CV, review the new facts and rescore. Missing mandatory evidence, unsupported glyphs or mismatched extraction block release. Check the two downloads in your own PDF viewer and Word before use.
5. Review draft cover text and answers and copy them as needed. Unknown salary, authorization and declaration answers remain manual. Open the provider link yourself. There are no submission, legal acceptance or messaging actions. After personally submitting, select Applied, confirm submission and record the status. The event history stays separate from file readiness.

Run the isolated test in the Phase C section after copying all migrations. The extended test covers Phase D automatically. Each file is limited to 1 MiB. An interrupted upload may leave an inaccessible, unreferenced object. No automatic deletion or cleanup is performed.

## DOCX visual inspection

Install LibreOffice Writer and the locked Python packages. On Windows the check discovers the standard Program Files installation or soffice on PATH. Run `npm.cmd run check:layout` from the repository root. Each run generates short and long synthetic CVs, converts their DOCX files through headless LibreOffice with an isolated temporary profile, and writes comparison PDFs and page images under ignored private/layout-checks/. Review every PNG for clipping, overlaps, spacing and legibility. Files named with “native” are the direct PDF exports. The other PDFs are LibreOffice previews. No real profile or database is accessed.

The command checks whitespace-normalized text, pagination, blank pages, heading placement and ink within the outer 28 points. Automated tests cannot verify every layout issue. Check the final CV in the intended reader before applying.

## 19 December 2026 · CV comparison and discovery

Use /profile to upload and compare immediately. For recognized single-column CVs confirm the source once to score eligible jobs. Earlier compatible uploads can use the same confirmation. Manual line review switches to the standard template. Source-layout export requires LibreOffice and uses Calibri where installed. Replacing the source creates a new version. The dashboard supports private unsaved description comparison and a 70% keyword view. Check eligibility separately.

Run npm.cmd run supabase -- migration up before the first comparison. Run npm.cmd run discover for approved feeds subject to cooldowns, or npm.cmd run compare to refresh local keyword overlap only. Scoring confirmed evidence remains available from /profile. See the current Windows task below.

## D.1 operations

Start Docker and the existing local Supabase stack. Run npm.cmd run supabase -- migration up, then npm.cmd run dev. Open http://127.0.0.1:3000/discovery after local sign-in. Use the watchlist to edit notes, priority, hours and activation. Test one page only when due. New candidates cannot be enabled merely with a URL. For a newly verified board, record dated proof, company, domain, slug and approval in config/sources.json then use npm.cmd run register:board -- greenhouse:cloudflare (substitute the exact reviewed provider:slug). This local command supports approved Greenhouse, Lever and Ashby boards. It registers a new employer or untouched seed, preserves paused rows and refuses conflicting records. Run it for Cloudflare on fresh installations. Check the resulting watchlist before the first scan. Never set a third-party hostname in an endpoint.

- npm.cmd run discover uses all enabled targets. A provider error is reported even when others succeed.
- npm.cmd run discover -- --source greenhouse:grafanalabs selects one reviewed board. Use --source greenhouse for that provider or --source remoteok after its retry time.
- npm.cmd run discover -- --concurrency 2 permits two distinct providers simultaneously. Default one, maximum three, up to 50 pages by default, 15-minute dispatch cutoff, bounded network retries and provider cooldowns. The budget counts pages, not retry attempts. Port 32819 must be free. A CLI run and board test exclude each other.
- npm.cmd run discover:daily runs immediately, even before 09:00. Windows controls the scheduled start. Do not enable a second schedule.
- npm.cmd run check:jobicy checks existing Jobicy IDs. Lack of an item on a limited page never proves closure. Do not bypass cooldowns.
- npm.cmd run compare refreshes keyword comparisons. Use the profile page for owner-requested scoring. Manual imports remain subject to all gates.

### D.1 local installation and review

Run npm.cmd run supabase -- migration up. On a new owner stack use npm.cmd run register:board -- greenhouse:cloudflare and repeat for greenhouse:alxafrica, greenhouse:beaconpowerservices and lever:unlimit. Reviewed Paystack RSS metadata comes from 01400. Check /discovery for owner edits and pauses.

1. Run npm.cmd run dev. Sign in at http://127.0.0.1:3000 and check that /discovery shows Save a permitted job.
2. In Chrome open chrome://extensions and enable Developer mode. In Edge open edge://extensions and enable Developer mode. In each browser choose Load unpacked and select the repository extension folder containing manifest.json. Pin Save to CareerOps. Reload it after changes and reopen the job tab.
3. Open a permitted public job such as [Unlimit Senior Platform Engineer](https://jobs.lever.co/unlimit/8a6a5159-277b-4053-8f2b-784a2e26a0e3) if still listed. Open the popup and explicitly select Read this public Unlimit posting. Check employer, role, city and description against the visible listing. Leave the date blank without evidence. On other sites use permitted paste or a single JobPosting JSON excerpt. Never import private links, account screens or application forms.
4. Choose Review in CareerOps. Confirm the local origin, correct fields and check that nothing saved automatically. To verify without writing, stop before saving. To test a real permitted save, confirm the form and inspect the resulting decision, source URL and score state. Repeat the same manual URL for duplicate status. Unknown dates should stay under review. Signed-out transfers should fail. Sign in and reopen the popup.
5. Follow Career profile to confirm real facts and request local scoring. Eligible matches show evidence, strengths, gaps and mandatory issues. Review any packet before approving the paired PDF and DOCX. Use the official employer link and track your own action manually. No application is sent.

With port 3000 free, node scripts/browser-extension.mjs exercises Edge against a synthetic receiver. Append chrome to try Chrome. A headless load failure requires the manual steps above. The harness never signs in or saves. Verify the Unlimit adapter manually in each browser.

### Gmail offline setup and live approval

The replacement installed client is now present in config/client_secret.json. No mailbox access is authorized by this discovery. Follow [current setup](INTEGRATION_SETUP.md). Do not connect or read until explicit live authorization, account preflight and sender confirmation. No recurring grant for agent use. The [Google setup guide](https://developers.google.com/workspace/gmail/api/quickstart/python) and [scope list](https://developers.google.com/workspace/gmail/api/auth/scopes) describe the required Desktop client.

1. In Gmail create the parent label CareerOps and nested JobAlerts. Manually label only permitted job notices. Confirm provider retention rights and exact senders. No broad inbox filter.
2. In a Google Cloud project you control enable Gmail API under APIs & Services. In Google Auth Platform configure Branding and Audience. For an external testing app add your account under Test users. Under Data Access add only https://www.googleapis.com/auth/gmail.readonly. Google grants mailbox-wide read access. The client enforces [label filtering](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users.messages/list).
3. Use the existing Desktop client in config/client_secret.json. The optional private/gmail-client.json takes precedence. Run npm.cmd run gmail:setup then npm.cmd run gmail:check locally. This creates private/gmail-alerts.json with a senders object mapping exact lowercase approved addresses to Jobberman, MyJobMag, LinkedIn or Indeed. Example shape only, replace the placeholder locally before use.

    {"account":"replace@example.invalid","senders":{"replace@example.invalid":"Jobberman"}}

4. Run npm.cmd run gmail:connect locally. Review the consent screen and approve only read access. Loopback PKCE stores a user-encrypted refresh token in private/gmail-refresh.dpapi. Never share files, callback links or tokens. If a grant already exists, stop and check it first.
5. Once configured and senders confirmed, run npm.cmd run gmail:read exactly once. An optional labelId in the settings avoids listing label names. Otherwise the client resolves the exact label by metadata. It checks up to 20 labelled message headers and processes bounded matching plain text and HTML, skipping attachment parts and never following links. Check recognized and newly added counts and review results. Unrecognized templates, missing fields and redirects can produce zero. Do not infer successful parsing from OAuth. Do not retry without approval. Revoke the connection in Google Account under third-party connections after the test. Keep all private files out of Git.

### Windows daily discovery

The existing CareerOps AI - Daily Discovery task targets scripts/daily.mjs at 09:00 Lagos (08:00 UTC). Inspect with Get-ScheduledTask -TaskName 'CareerOps AI - Daily Discovery' and Get-ScheduledTaskInfo -TaskName 'CareerOps AI - Daily Discovery'. Never register a duplicate. scripts/register-daily.ps1 is for a separately approved first installation only. Manual npm.cmd run discover:daily starts immediately. npm.cmd run discover -- --source lever:unlimit selects a single board. Neither reads mail.

Inspect Get-Content private/daily.jsonl -Tail 4 and source_runs. Exit 0 means completed, including cooldown skips. Exit 2 means partial and 1 means failed or locked. Check individual source status even if a later retry skipped it. A second daily worker cannot bind port 32820. Worker scans and board tests share 32819. Successful rows survive another source failing. Retry only due sources after checking discovery_health.retry_at. A powered-off or sleeping computer cannot scan. Missed starts require an available logged-in session, Docker, Supabase and connectivity. Check task history after wake. A cloud cutover would disable the local trigger first, use one 08:00 UTC job, an owner-scoped worker identity, a shared database lease, persistent cooldowns and monitored summaries. No cloud resources provisioned.

## Verify migration 01800 locally

Already applied on the working database on 20 December 2026. Use node_modules\.bin\supabase.cmd migration list --local to confirm the ledger. Do not replay an applied migration. Check the publication window on the dashboard and compare search_counts with discovery_filters grouped by decision in the same owner context. Active plus review plus outside window plus other exclusions must equal total. Today counts first discovery. No source scan, credential access or profile save is needed. Do not treat historical eligibility flags as current validation.

## Saving provider results

Open Jooble leads or Google Jobs leads on the dashboard. Both include eligible and review records with the original source links. Google Jobs can include alternate application links under Listing and source evidence. A provider age label describes the time of capture and cannot prove original publication. Verify original dates, work rights, requirements and deadlines before using the links.

For an intentional live import on the local owner stack, run npm.cmd run discover:providers once. It runs Jooble and SerpApi independently and compares results locally. Each honors pauses, cooldowns and budgets. No scheduler is enabled. The default Jooble rotation uses four distinct first pages before pagination. Google Jobs uses one Nigeria and one remote search plus the free quota lookup. Results already received can be saved even if a later request fails. Check Source status before repeating a scan. Do not reset the private request ledger.

## Discovery review on 21 December 2026

Apply migration 01900 after 01800 before starting the updated web build. Run supabase/tests/discovery.sql on the isolated test database. Inspect public.discovery_review in owner context. Manual evidence is appended to public.vacancy_checks with job_id, availability and HTTPS evidence_url. Supply board and requisition together only after checking the exact employer URL and identity. Checks have no dashboard editor. Never edit the original date to match an update. Verify the three review filters after npm.cmd run build and npm.cmd run start -w web.

## Gmail extraction and employer review, 21 December 2026

Apply 02000 after 01900 before using the new Gmail import. Run .venv/Scripts/python.exe -m pytest -q services/worker and the rollback checks in supabase/tests/discovery.sql on an isolated migrated stack. Never run gmail:read as a smoke test without specific approval. Review aggregate diagnostics and the Gmail alerts view. Unique alert links, linked origins and new jobs are separate counts. A repeated import needs its own authorization.
