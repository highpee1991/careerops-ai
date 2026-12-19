# Decisions

## 2026-12-19 · Bootstrap

Follow the guide's modular monorepo and manual-first sequence. Keep design requirements separate from delivery status. Defer application folders, manifests, lockfiles and provider configuration until their phases.

Use native PowerShell with npm.cmd and dependency-free Node scripts because PowerShell script execution is restricted. Target the installed Node 24 LTS line. Python 3.15 is a candidate pending worker dependency and wheel checks in Phase A. Pin the tested interpreter then. No machine changes required for documentation checks.

## 2026-12-19 · Master brief

Use first discovery in Lagos for Today and rolling original publication age for Active. Keep uncertain dates separate. Preserve pending assessments so a scoring outage cannot hide eligible jobs.

Proposed implementation defaults are documented in [scoring](SCORING.md) and [architecture](ARCHITECTURE.md). Normalize only genuinely absent criteria, round half up and flag ambiguous delivery for reconciliation. Validate these defaults with fixtures in C and E. No provider, hosting purchase or deployment authorized.
