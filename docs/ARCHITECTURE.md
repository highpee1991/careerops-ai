# Architecture and stack

- Web: Next.js App Router, TypeScript, Tailwind CSS, optional shadcn/ui. Authenticated dashboard, server-side authorization and validated inputs.
- Pipeline: Python (supported version pinned), Pydantic, httpx/requests, RSS parser, HTML sanitizer, pytest. CLI worker with source adapters. No Redis/Kafka/FastAPI/Kubernetes in the MVP.
- PostgreSQL, authentication and private files: Supabase, local CLI + Docker for development; hosted Supabase later. Versioned migrations and mandatory row-level security tests.
- CV: python-docx plus a consistent PDF renderer such as ReportLab. Generate DOCX/PDF from identical validated content; plain single-column ATS-oriented layout, real extractable text, no hidden keywords/skill bars. Verify output and page breaks.
- AI: mock provider for tests and configurable real OpenAI API provider; schema-constrained extraction and Pydantic/business-rule validation. Select current supported model via config, not a hardcoded retired model. Runtime API usage and Codex coding access are distinct; check billing/possible plan entitlements. Do not require a ChatGPT session to run the worker.
- Scheduler: manual CLI first; private GitHub Actions cron 0 8 * * * and workflow_dispatch as early pilot (schedule can be delayed/dropped). Later Azure Container Apps scheduled job (UTC cron 0 8 * * *) for independent cloud execution. Prevent overlap, retry missed/failed runs, alert for overdue runs. Do not promise exact scheduling.
- Deploy authenticated web on Vercel or Azure; select later. GitHub Actions CI checks lint/types/tests/migrations/security/container build. Terraform only after working MVP, with explicit approval before paid cloud changes.
- Optional Sheets API private summary mirror (upsert by job UUID or regenerate; no duplicates). CSV export always. Supabase is source of truth, not Sheets. No PII/CV contents/private signed links in Sheets.
- Talent Intelligence: Python contact discovery/ranking adapters and a separate Next.js outreach workspace backed by private PostgreSQL records. Provider abstraction and mock fixtures; enable only authorized providers with owner-approved limits/costs. No autonomous sending integration; generate copy-ready drafts and optional owner-initiated mail composer link. Manual sent confirmation and follow-up reminders.
- Daily digest owner-only via authorized configurable email provider. Optional Telegram later; never automatically send messages to employers.

## Proposed repository

    careerops-ai/
      AGENTS.md
      README.md
      .env.example
      .gitignore
      .github/workflows/
      .vscode/
      docs/
        PRODUCT_SPEC.md
        ARCHITECTURE.md
        SOURCE_POLICY.md
        SCORING.md
        SECURITY.md
        DATA_MODEL.md
        ROADMAP.md
        PROGRESS.md
        DECISIONS.md
        HANDOFF.md
        RUNBOOK.md
        TEST_PLAN.md
      apps/web/
      services/worker/
        careerops/
          connectors/
          normalize/
          eligibility/
          matching/
          profile/
          tailoring/
          documents/
          notifications/
          pipeline/
        tests/
      supabase/migrations/
      supabase/tests/
      config/
      fixtures/           # synthetic data only
      infra/terraform/    # later
      scripts/
      private/            # gitignored

Build a working vertical slice before filling every folder with empty placeholders. Record architectural changes in decisions.

Adapted from [the build guide](../CareerOps_AI_Codex_Build_Guide.md). These are requirements. See [progress](PROGRESS.md) for implementation status.

## Execution and trust boundaries

| Component | Responsibility | Boundary |
| --- | --- | --- |
| Next.js server | Validate session, configured owner and input on every read, mutation and download | Resolve owner from authenticated identity. Keep worker secrets out of browser code |
| Python CLI | Fetch through approved adapters, normalize, evaluate, score, render and report | Scope each invocation to the configured owner. Use mocks explicitly for fixtures |
| Supabase | Authoritative records, version history and private objects | Apply migrations, RLS and storage policies. Check owner again before issuing expiring downloads |
| Model adapter | Return structured requirements, evidence excerpts and draft text | Send minimized data only after opt-in. Validate schema and evidence in code. No tools or authority to approve |
| Notification adapter | Deliver the owner's report | Restrict destination to the configured owner. Outreach produces drafts only |

### Recovery and scheduling

Start manually. For the private Actions pilot use workflow_dispatch and UTC cron `0 8 * * *`. Before activating Azure, disable the pilot schedule and verify only one trigger owns daily execution. Monitor missed runs independently of successful completion.

Acquire an owner-scoped run lock and resolve the logical Lagos run date. Record each attempt, checkpoint durable stage results and retry only incomplete work within time, request and spend limits. Preserve partial successes. Advance last full success only after required stages succeed. Show overdue, partial and failed states separately.

Persist delivery intent before sending a digest. Reuse a provider idempotency key where supported. If acceptance is uncertain, flag for reconciliation before resending. Never replay a charge or message blindly. Apply the [data invariants](DATA_MODEL.md) and [test plan](TEST_PLAN.md).

## Phase C design

Use owner-authenticated Next.js forms and a local Python worker for parsing and scoring. Keep immutable originals in a dedicated private bucket. Store draft and reviewed snapshots separately from job matches. Resolve visible scores against the current owner profile and listing revision. Keep external processing optional and independent of CV parsing.

## D.1 discovery flow

The same local worker handles scheduled-ready and selected CLI scans. Source configuration selects fixed endpoints, public search or board traversal, page caps and cooldowns. The employer registry narrows that list. Candidate records and arbitrary URLs cannot add network destinations. Queries use verified facts, the checked-in taxonomy and owner preferences. Only dictionary phrases leave the machine. Up to three provider workers can run with independent page reservations. One board per provider runs at once. The local CLI and dashboard board test share a loopback lock. Database writes serialize by owner and retain source histories.

Manual form submissions go through the authenticated Next route, private worker stdin, Listing validation, observation, record_listings and the existing local comparison path. Existing profile scoring remains owner-controlled. The extension only opens the form. Gmail fixtures stop at Listing. No scheduler, external AI, account or new dependency was added.

## Publication window and stored eligibility

Migration 01800 evaluates original publication age at query time. Dashboard counts follow the effective saved preference. Role and location gates run at ingestion. Deploying a new gate or changing the window cannot update historical decisions on its own. Compare stored decisions with the current offline gate before relying on older results.
