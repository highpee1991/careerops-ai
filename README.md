# CareerOps AI

Private job discovery and application preparation for a Nigeria-based Cloud and DevOps job seeker. The owner reviews and submits every application and sends all outreach manually.

The local dashboard supports private discovery and evidence-based matching. After sign-in, open [Career profile](http://127.0.0.1:3000/profile), import a CV, confirm accurate facts and score eligible jobs locally. See [scoring limits](docs/SCORING.md). Public feeds and manual imports remain separate from the two synthetic demo jobs. Follow the [local walkthrough](docs/RUNBOOK.md) for installation and tests. With dependencies and Supabase running, use `npm.cmd run fixture` then `npm.cmd run dev`. Open http://127.0.0.1:3000 and use private/demo-owner.json locally. Run `npm.cmd run discover` for an explicit public feed refresh. Existing installations must apply the [Phase B and C migrations](docs/RUNBOOK.md) first. Review [source coverage](docs/SOURCE_POLICY.md) before use. Start with [session instructions](AGENTS.md) and the [authoritative guide](CareerOps_AI_Codex_Build_Guide.md). From PowerShell in the repository root run

```powershell
node scripts/check.mjs
node scripts/setup.mjs
```

The first checks repository safeguards. The second checks local tools and Docker without installing anything. See the [runbook](docs/RUNBOOK.md) for failures. Keep real files in ignored private/ and secrets out of Git and chat.

- [Product](docs/PRODUCT_SPEC.md), [architecture](docs/ARCHITECTURE.md), [data](docs/DATA_MODEL.md), [matching](docs/SCORING.md)
- [Sources](docs/SOURCE_POLICY.md), [security](docs/SECURITY.md), [tests](docs/TEST_PLAN.md)
- [Roadmap](docs/ROADMAP.md), [progress](docs/PROGRESS.md), [decisions](docs/DECISIONS.md), [next session](docs/HANDOFF.md)

## Application packets

After scoring, open Application packet & history from a job card. Confirm name and contact lines in Career profile before preparing private PDF and DOCX files. Review the [runbook](docs/RUNBOOK.md) for supported edits, download checks and manual submission tracking.
