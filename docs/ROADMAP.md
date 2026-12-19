# Delivery order

Follow the corresponding prompts in the root guide. Each phase requires real checks and a handoff.

- 0 Bootstrap. Verify tooling and persistent context. Stop before application work.
- 1 Master brief. Reconcile requirements, design, acceptance tests and build plan with the owner’s brief.
- 2 A. Lock dependencies and prove an authenticated synthetic dashboard slice with local Supabase, private storage, mock worker, access tests and CI.
- 3 B. Prove one permitted live API through storage and UI, then expand sources. Verify freshness, dedupe, location and partial failures.
- 4 C. Confirm private profile facts and reproduce evidence-based rankings.
- 5 D. Validate claims, approvals and both downloadable formats. Prepare manual packets.
- 6 E. Complete dashboard and tracking, recoverable daily runs, owner reports, CSV and optional approved mirror. Verify actual schedule separately.
- 7 F. Audit MVP, costs, infrastructure plan and rollback. Require deployment approval, then verify monitoring and first hosted run.
- 8 Optional permitted prefill with explicit activation and manual submission.
- 9 Talent intelligence. Verify contact evidence, drafts, manual events and suppression.
- R resumes, H checkpoints and Q audits against actual implementation.

## Build sequence and evidence required to advance

Start with Prompt 2. Keep the first path small enough to exercise locally before adding providers. Follow the [architecture](ARCHITECTURE.md) and record actual results against the [test plan](TEST_PLAN.md).

### A · Local foundation

1. Recheck Docker Linux readiness and supported package versions. Pin tested Node and Python versions and lock dependencies. Install the Supabase CLI locally.
2. Scaffold the web and worker workspaces. Add local configuration, versioned migrations, configured-owner authentication, private storage and policies.
3. Run a mock CLI import twice. Read one clearly labeled synthetic job through the authenticated server. Verify the second run preserves identity and a second user cannot read the row or file.
4. Document clean setup and add CI lint, types, unit, migration and authorization checks. If Docker remains unavailable, finish independent work and explicitly leave database acceptance open.

### B through F · Expand the working path

| Phase | Build in order | Exit evidence |
| --- | --- | --- |
| B | Registry and fixtures, first permitted API, eligibility and dedupe, additional verified feeds and manual imports | Trace a real listing from source to UI. Record provider coverage, blocked sources and partial failures separately |
| C | Reviewable fact bank, mock extraction, validated scoring, optional opted-in provider | Reproduce a ranking from stored versions and show evidence, gaps and confidence |
| D | Approval workflow, paired renderers, private downloads, manual tracker | Demonstrate blocked unsupported claims and inspect both approved files visually and by extracted text |
| E | Complete dashboard, recoverable CLI, owner email and CSV, then private schedule | Demonstrate retry without duplicates, missed-run warning and authorized pilot run. Record dry runs separately |
| F | Audit MVP, compare hosting and cost, validate container and Terraform, plan rollback | Separate plan validation from approved rollout. Verify a hosted run, recovery, monitoring and scheduler cutover |

### Independent extensions

Prompt 8 requires a working manual packet and explicit site permission. Prove safe behavior on synthetic forms before any permitted prefill. Prompt 9 uses canonical jobs, verified facts and private records. It can proceed without form assistance. Verify suppression, draft provenance and manual confirmation with mocks before enabling approved providers. Run Prompt Q before release.
