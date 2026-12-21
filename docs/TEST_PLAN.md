# Verification by milestone

Use synthetic inputs in CI. Label permitted live checks separately and record commands, failures and skips.

- Bootstrap. Check required docs, local links, template values, ignore exceptions and tool availability.
- A. Lint, types, unit tests, clean migration replay and mock worker to dashboard. Deny anonymous and cross-owner row, object and download access. Inspect client bundle and logs for secrets.
- B. Freeze UTC time at the 336-hour default and either side. Repeat at 1, 3, 7, 14, 21 and 30 days. Test date-only ambiguity, updated-only, reposts, closure, multiple origins and distinct locations. Include internships, junior and senior roles, Nigeria, compatible global, US-only and unknown remote. Exercise malformed HTML, blocked redirects, private IPs, pagination, 429, timeouts and partial failure versus zero.
- C. Verify exact, partial, unknown and absent categories, stable ranking, mandatory gaps and lab versus commercial years. Reject injected instructions and invalid schemas.
- D. Block invented skills, numbers, dates, titles, credentials, context changes and unapproved wording. Compare extracted DOCX/PDF text, special characters, long page breaks and visual layout. Reject failed renders and unauthorized downloads.
- E/F. Verify all eligible records remain visible, stable sorting, run locks, retries, missed runs, budget limits, digest privacy and export idempotency. Check container build, backup recovery, rollback and actual hosted run separately.
- Forms and outreach. Use synthetic forms. Check no submission or sending path. Test same-name collisions, stale/former staff, unrelated and assigned recruiters, unavailable email, evidence, injection, duplicate contacts, owner isolation, manual confirmation, replies and opt-outs.

## Acceptance examples

Use owner A, unrelated user B and anonymous requests. Freeze evaluation at 12 December 2026 08:00 UTC. Each row describes an expected result, not a completed test.

| Phase | Input or action | Expected observation |
| --- | --- | --- |
| A | Replay one synthetic import and fetch its row and object as each identity | One labeled job for A. B and anonymous requests denied even with the UUID |
| B | Compatible job published 5 December at 08:00 UTC, then advance one second | Active at exactly 336 hours on 19 December at 08:00 UTC, then outside the window. A fresh update cannot restore it |
| B | Only 5 December supplied without a time | Needs Verification because the interval straddles the cutoff |
| B | Lagos onsite junior, worldwide senior explicitly accepting Nigeria, UK-only remote, ambiguous EMEA and internship | First two eligible, UK-only and internship excluded, EMEA queued with evidence |
| B | Two feeds share a requisition, a separate location has another ID, a third feed times out | Two jobs with provenance, partial run and no false closure |
| C | Replay the [rubric example](SCORING.md) with missing candidate skills versus absent employer preferences | Scores 75 and 88 respectively. Show reduced confidence for omitted category |
| D | Eleven eligible jobs scoring 75 and one scoring 74 with enough budget | At most ten automatic packets, remainder available. Replays respect the same daily cap |
| D | Change one metric after approval or fail PDF rendering | No ready packet. Preserve original and prior approved versions |
| E | Discover at 23:30 UTC, repeat after midnight UTC | Same Lagos discovery day, one new job. Later days retain fresh jobs only in Active among the two views |
| E | Interrupt after persistence, restart twice, then simulate uncertain digest delivery | No duplicate records, charges or blind resend. Show unresolved delivery |
| F | Move the scheduled trigger from Actions to Azure | Only one active scheduler. Record actual execution and alert on overdue run |
| 8 | Unclear permission or a form control that may submit | Manual packet only. No automated interaction |
| 9 | Same contact across two boards declines after a manually confirmed message | One contact-job pair, no reminder or further outreach. Digest contains counts only |

## Phase A failure checks

- Start with no configured owner. Both the server and worker must refuse access. A client-supplied owner ID cannot grant access.
- Verify row reads and writes, private object reads and writes, and download authorization with owner, second-user and anonymous identities. Test direct API access independently of the UI.
- Distinguish an empty database from a failed query. Sign out and revisit the protected route. No previous owner's data should appear.
- Reject malformed fixture input before persistence. Repeat valid input and verify stable IDs, record counts and deterministic mock output.

## Phase B evidence

Python tests cover the seven adapter shapes, mocked manual writes, invalid and empty envelopes, HTML/XML handling, unsafe links and IPs, pagination failure, throttling, role, date and geography boundaries, and Jobicy status reconciliation. The [transactional database test](../supabase/tests/discovery.sql) exercises replay, cutoff, multiple origins, repost age, location separation, versions, closure and owner isolation. Live provider reads remain outside CI. Inspect each signed-in view after a permitted local run and confirm private rows never appear signed out.

## Phase C acceptance

Exercise all three import formats and invalid inputs with fictional data. Confirm a subset, check that unverified claims cannot earn points, test project versus commercial experience, years, mandatory gaps, missing categories, weight overrides, injection attempts and provider validation. Check owner isolation, score ordering, stale results and pending assessments. Never test with the owner's CV or paid requests.

## Phase D acceptance

Attempt unsupported skill, title, date, metric, credential, experience and context changes. Check unapproved text, missing facts, stale versions, failed rendering and gaps. Compare extracted text with the approved source across long and short DOCX/PDF examples. Exercise anonymous and cross-owner downloads, explicit applied confirmation and private version history.

## Phase D evidence

The automated suite covers altered titles, dates, employers, certifications, metrics, skills, years, missing evidence, context changes, unapproved wording, hidden characters, required sections, long text, special characters, automatic allowance and partial upload failure. The isolated profile workflow checks automatic generation, a saved punctuation variant, answer selection, approval, both authenticated downloads, anonymous and second-user denial, and manual submission confirmation. Visual inspection of a fictional PDF passed. Word automation stalled during DOCX rendering, so Word pagination remains visually unverified.

## Phase D layout verification follow-up

Run npm.cmd run check:layout after renderer changes and inspect all generated page images. Windows LibreOffice 26.8.3.1 and the native PDF renderer both produced one page for the short sample and two for the long sample. All six pages passed automated checks and visual review. Native Word rendering remains untested.

## D.1 checks

Run npm.cmd test, npm.cmd run lint, npm.cmd run typecheck, npm.cmd run build, node scripts/web-smoke.mjs and npm.cmd run integration. Run locked worker checks as above. The extension test mocks only the action and tabs APIs. Gmail tests use synthetic base64url text envelopes, no accounts. The SQL test covers duplicate replay, historical conflict, the exact time boundary and isolation.

For a fresh D.1 test stack, use the Phase C instructions with private/phase-d1-check and project careerops-phase-d1-check on ports 55321 and 55322. Only one test stack may occupy these ports. Set $env:CAREEROPS_DISCOVERY_TEST='1' before npm.cmd run test:profile in that shell. Run Get-Content supabase/tests/discovery.sql -Raw | docker exec -i supabase_db_careerops-phase-d1-check psql -U postgres -v ON_ERROR_STOP=1 -q -o /dev/null. The transactional SQL test rolls back. The profile suite retires its previous synthetic postings and uses a distinct batch identity. Repeat tests consume the ten-packet daily limit. Preserve it and use a fresh isolated stack or wait for the next day. No production fixture reset.

## Board registration and office evidence

Exercise new employer insertion, untouched seed update, repeated registration, paused targets, conflicting edits, disabled targets and a concurrent change. Test ambiguous hybrid locations, foreign office lists, Nigeria alternatives and nonengineering cloud mentions. Verify failed scans have unknown outcome counts while successful empty scans report zero. Rerun the profile suite after dashboard changes.

## D.1 live acceptance follow-up

Run npm.cmd test for receiver isolation, adapter navigation guards and daily output parsing. Follow [browser and Gmail instructions](RUNBOOK.md). Real Edge synthetic transfer, manual toolbar tests and authenticated save are separate checks. Use the SQL rollback suite after 01600 to test owner isolation and publication conflicts. Check the registry beyond row 100, nullable Ashby booleans and Hybrid handling with the worker suite. Record scheduler exit, actual trigger time, source outcomes and eligible yield independently.

### Milestone 2

Apply 01700 on the dedicated stack before npm.cmd run test:profile. Run the suite only with at least three unused automatic packet slots. It restarts only the synthetic web server. Check Get-Content supabase/tests/profile_review.sql -Raw | docker exec -i supabase_db_careerops-phase-d1-check psql -U postgres -v ON_ERROR_STOP=1 -q -o /dev/null after creating the synthetic profile. This separate transactional test rolls back. A3 in [manual acceptance](MANUAL_ACCEPTANCE_TESTS.md) covers the UI.

## Gmail extraction and employer review, 21 December 2026

Use the synthetic HTTP transport in test_gmail.fixture_batch. Six messages cover a rejected sender, oversized message, attachment, unsupported template and two matching HTML digests. Expect two unique vacancies. On an isolated database in a rollback transaction, submit the resulting observation objects to record_alerts, confirm two unknown dates in discovery_review, and replay for zero additions. The discovery SQL fixture separately checks a four-source match, different requisition IDs and retained richer evidence.
