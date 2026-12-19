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
