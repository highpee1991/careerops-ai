# Decisions

## 2026-12-19 · Bootstrap

Follow the guide's modular monorepo and manual-first sequence. Keep design requirements separate from delivery status. Defer application folders, manifests, lockfiles and provider configuration until their phases.

Use native PowerShell with npm.cmd and dependency-free Node scripts because PowerShell script execution is restricted. Target the installed Node 24 LTS line. Python 3.15 is a candidate pending worker dependency and wheel checks in Phase A. Pin the tested interpreter then. No machine changes required for documentation checks.

## 2026-12-19 · Master brief

Use first discovery in Lagos for Today and rolling original publication age for Active. Keep uncertain dates separate. Preserve pending assessments so a scoring outage cannot hide eligible jobs.

Proposed implementation defaults are documented in [scoring](SCORING.md) and [architecture](ARCHITECTURE.md). Normalize only genuinely absent criteria, round half up and flag ambiguous delivery for reconciliation. Validate these defaults with fixtures in C and E. No provider, hosting purchase or deployment authorized.

## Phase A local slice

Use a singleton database owner record linked to local Auth. Only the bootstrap runner uses the CLI's local administrative key to create synthetic identities and register the owner. Pass the owner's access token to the Python process so replay and reads use RLS. Next keeps the access token in an HTTP-only cookie and validates identity on each protected request. Require fresh sign-in on expiry. No refresh token persistence.

Use fixed loopback endpoints and a synthetic-only jobs constraint. A later migration must introduce real source provenance before live ingestion. Exercise private Storage with a synthetic JSON object. Defer candidate profile persistence and matching to Phase C. The mock provider finds literal fixture skills only.

## Phase B · 19 December 2026

Preserve the synthetic-only Phase A table. Store discoveries in owner-scoped vacancies, job_origins, job_versions and source_runs. Use a security-invoker RPC for atomic ingestion and security-invoker views for current health and decisions. Source ID wins within a provider. Across origins require matching company, title and location plus a canonical URL or identical substantial description. Keep the earliest known publication interval through reposts. Prefer separate records on ambiguous identity.

Evaluate rolling age at query time. A date without a timezone has a conservative UTC interval. A zone-less clock time stays unknown. Conflicting US location evidence in worldwide feeds goes to verification. Candidate ranking remains deferred. Treat explicit closures and expiry separately from provider failure. Only Jobicy has a dedicated status refresh in this phase.

## Phase C · 19 December 2026

Preserve the complete original privately. Default to reviewable source lines with suggested types and explicit owner-selected contexts. Leave all uploads unconfirmed and avoid guessing employers, years or professional use. Use pypdf and python-docx locally. The Next server invokes the virtual environment worker over standard input without shell arguments containing secrets. This is a local deployment design. Revisit the worker boundary for hosted execution.

Use a separate local test project to keep fictional profile history out of the main account. Choose deterministic local extraction by default. Real extraction requires private configuration, per-run consent and permitted sources. Reuse stored reports when reselecting a rubric.
