# CareerOps AI

Private job discovery and application preparation for a Nigeria-based Cloud and DevOps job seeker. The owner reviews and submits every application and sends all outreach manually.

The bootstrap and master build plan are complete. Application implementation starts with Prompt 2. Start with [session instructions](AGENTS.md) and the [authoritative guide](CareerOps_AI_Codex_Build_Guide.md). From PowerShell in the repository root run

```powershell
node scripts/check.mjs
node scripts/setup.mjs
```

The first checks repository safeguards. The second checks local tools and Docker without installing anything. See the [runbook](docs/RUNBOOK.md) for failures. Keep real files in ignored private/ and secrets out of Git and chat.

- [Product](docs/PRODUCT_SPEC.md), [architecture](docs/ARCHITECTURE.md), [data](docs/DATA_MODEL.md), [matching](docs/SCORING.md)
- [Sources](docs/SOURCE_POLICY.md), [security](docs/SECURITY.md), [tests](docs/TEST_PLAN.md)
- [Roadmap](docs/ROADMAP.md), [progress](docs/PROGRESS.md), [decisions](docs/DECISIONS.md), [next session](docs/HANDOFF.md)
