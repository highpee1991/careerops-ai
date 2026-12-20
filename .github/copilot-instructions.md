# CareerOps AI workspace instructions

## Required context

- Read `AGENTS.md`, `docs/PRODUCT_SPEC.md`, `docs/ROADMAP.md`,
  `docs/PROGRESS.md`, `docs/DECISIONS.md`, and `docs/HANDOFF.md` before
  substantive work.
- Use `CareerOps_AI_Codex_Build_Guide.md` as the authoritative product guide,
  then reconcile it with the owner revision in `docs/PRODUCT_SPEC.md`.
- Read `docs/PRODUCT_AUDIT.md`, `docs/FEATURE_INVENTORY.md`, and the relevant
  design/security policy before editing.

## Operating rules

- Work from verified repository state. Inspect Git status and diffs before
  edits and preserve unrelated user changes.
- Do not commit, push, deploy, provision paid resources, delete files, or
  change machine settings unless the owner explicitly authorizes that action.
- Do not infer permission to connect Gmail or external AI services from
  credential file presence or earlier conditional consent.
- Never send real CV/profile text, owner identifiers, private links, evidence,
  or mailbox content to external/free AI services unless explicit per-request
  consent and quota/billing controls are verified.
- Keep candidate facts owner-controlled. Never approve, reject, or confirm
  claims on the owner's behalf.
- Preserve manual application submission and manual employer outreach.
- Keep deterministic/local fallbacks and no-fabrication validation.

## Implementation expectations

- Prefer surgical changes that fit existing patterns and the documented
  architecture.
- Use existing lockfiles and scripts. Run the smallest relevant checks; report
  skipped or failed checks accurately.
- For the career profile, preserve the immutable source/master, profile
  version chain, stable claim IDs, owner decisions, provenance and evidence
  contexts.
- Do not replace or reinterpret existing profile or discovery behavior merely
  to make an output look better.
- Add or update tests for behavior that changes. Synthetic fixtures only for
  normal development and tests.

## Before stopping

- Summarize verified state, changes, checks, failures, and blockers.
- Do not update progress or handoff records unless explicitly within the
  authorized scope.
