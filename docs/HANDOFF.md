# Session handoff

2026-12-19 · main · base 8f397a7 · Phase A changes uncommitted

The local synthetic path is working. Docker Supabase is running with two demo jobs and a sample private object. Temporary web servers stopped. Local credentials and web configuration are ignored. See [verification results](PROGRESS.md) and [setup instructions](RUNBOOK.md). Hosted CI remains unverified.

```powershell
git status -sb
git log -3 --oneline
node scripts/setup.mjs
npm.cmd test
npm.cmd run build
node scripts/web-smoke.mjs
npm.cmd run integration
```

If Docker services are stopped use the runbook first. Run `npm.cmd run dev` to inspect the dashboard. Never paste private/demo-owner.json or CLI credentials into chat.

Next authorized phase is Prompt 3. Begin with provider policy metadata, an adapter contract and normalized fixture tests. Keep real ingestion separate from the synthetic-only migration. No external providers have been activated.

Suggested checkpoint — feat: build local owner-only CareerOps dashboard and synthetic worker
