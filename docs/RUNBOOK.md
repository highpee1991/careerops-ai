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

Once the root npm workspace exists, install the missing CLI locally and verify it from PowerShell

```powershell
npm.cmd install --save-dev --save-exact supabase
.\node_modules\.bin\supabase.cmd --version
```

Keep the lockfile and use npm.cmd ci on subsequent clean setups. Avoid global installation. Local Supabase startup requires Docker. Never put real inputs outside private/. Git ignores are a safeguard only. Before any authorized checkpoint inspect git status, git diff --cached --stat and git diff --cached locally for unrelated or private material.
