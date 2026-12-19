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
