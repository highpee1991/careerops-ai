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
