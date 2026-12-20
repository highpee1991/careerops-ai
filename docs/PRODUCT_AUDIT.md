# CareerOps AI readiness review

Historical baseline only. For current Milestone 2 behavior see [profile guide](CAREER_PROFILE.md), [integration setup](INTEGRATION_SETUP.md) and [handoff](HANDOFF.md).

20 December 2026 · main at 51dfe5f · D.1 remains open

**First action** — [review the existing draft](CAREER_PROFILE.md). The system already has a CV. There is no need for a new upload, an AI key or a Gmail connection to review it.

## Scope and security

This milestone changes documentation and ignore rules only. The application stayed running. No mail, new account, paid provider, application submission, deployment, migration or fact confirmation was performed. No private text was used for web research.

The local config/client_secret.json exists. Its top-level type is web. The connector reads installed. The explicit ignore rule was already in the working copy. The audit retained it and added coverage for downloaded OAuth variants, token caches, DPAPI, sender configuration and private key formats. The path was absent from the index, staged diff and available all-ref and reflog history. A pattern-only review of 204 historical and index blobs found zero common Google secret/token matches. No index removal, deletion or history rewrite was necessary. This cannot certify other clones, screenshots or prior external sharing. Ignore rules are local until committed, do not encrypt files and do not protect forced additions. Keep personal documents and all new credentials under private/. If exposure is discovered, revoke grants and replace the affected credentials before reuse. Treat any login password shared outside the local machine as exposed. No credential values belong in documentation.

## Database evidence

Read-only PostgreSQL transaction at 04:55 UTC (05:55 Lagos), migration 01600. The previous handoff recorded 399 jobs. The current database contains 401 vacancy IDs and 583 historical versions. Counts change over time. One master, one profile version, 88 facts, zero verified, 138 stored keyword comparisons, zero match records, packets, tracking events or Gmail origins. Comparisons may include historical rows. There is no evidence-based live score. Three review jobs meet the keyword threshold only.

The simulation reran the SELECT defining discovery in 01500 as a CTE in a read-only transaction, changing only the two 168-hour cutoffs to 336 hours. The 168-hour control reproduced every stored view decision (zero differences). All exclusion, closure, conflicting employer evidence, date precision and geographic rules were retained. No state was saved.

| Exclusive decision | Current 7 days | Proposed 14 days |
|---|---:|---:|
| Outside age cutoff, currently labelled Expired | 296 | 232 |
| Incompatible location | 72 | 96 |
| Internship | 7 | 7 |
| Outside scope | 2 | 2 |
| Verify date | 17 | 19 |
| Verify restrictions | 7 | 39 |
| Verify location | 0 | 1 |
| Eligible by existing logic | 0 | 5 |
| Total | 401 | 401 |

75 to 139 date intervals fit fully inside the window, before additional checks. Thirty have no earliest timestamp. Of the extra 64 records, 24 fail geography, 35 require review and five pass mechanically. No closure can be inferred from crossing the age boundary. Do not interpret the 232 as closed.

**The five are unsafe to count as Nigeria-compatible.** They all came from We Work Remotely with a worldwide feed label. Four Grafana Labs AI Staff Application Security Engineer titles explicitly name Sweden, Spain, Ireland or Germany. The Fastly Senior Site Reliability Engineer description contains an Australia remote header. [Fastly's own openings](https://www.fastly.com/about/careers/current-openings) show location-specific roles with that title. A headquarters line alone cannot settle eligibility. Verify the exact requisition. These five represent two role titles and zero confirmed Nigerian opportunities in this review. No application readiness inferred. The audit left live rules untouched.

## Why LinkedIn looks different

There is no LinkedIn search integration or live alert history. The watchlist contains 129 employers and 14 enabled boards. Of 20 health rows, 16 are operational, two partial (Himalayas and M-KOPA), one failed (Remote OK), one disabled (former Paystack board). Success can mean zero jobs. A country-specific search truncated to its first page per term and capped feeds cannot recover every local vacancy. No comparison against private LinkedIn activity was attempted.

37 stored origins mention Nigeria, Lagos or Abuja in the location field, 35 from Himalayas, one each manual and Paystack. Ten have dates in the proposed window, all from Himalayas. All ten still need restriction review. This is a text sample, not a measure of every Nigeria-compatible posting. Inspect the actual restriction sentences before changing gates. Generic visa, time-zone and company-location language can trigger review. Current broad cloud and infrastructure keywords can also overselect unrelated roles. Earlier rejected payloads were not retained, so recall is unknown.

Next collect a small owner-selected benchmark of permitted Nigerian job URLs. Record which were discoverable, retrieved, normalized, grouped, excluded or held and why. Compare unique verified opportunities, false positives, missed known opportunities, time to review and truthful packet completion. Keep sources, queries, timestamps and denominators. A larger scraped or stored total cannot establish success.

## Proposed Nigeria-first changes

1. Rank Nigerian onsite, hybrid and remote roles first. Then rank explicitly compatible Africa-wide remote, worldwide remote and other verified international remote roles. Check title, location, employer restrictions, residency, work authorization and hours together. Never infer eligibility from employer country or EMEA. A conflicting signal goes to review. Distinguish boilerplate from mandatory restrictions.
2. Include junior through lead levels. Exclude internships and unrelated commercial, product management or ML roles despite keyword overlap. Require operational duties for adjacent cloud support, systems, IT operations, Azure, platform, deployment and SRE matches. Explain the quoted duties and missing evidence.
3. Use 24 hours, 3, 7, 14, 21 or 30 rolling days with 14 as proposed default. Store UTC, display Lagos. Keep original, update, repost, first seen, close and last verified active timestamps separate. An observation is not a live-status check. Track open within window, open outside, confirmed closed/expired, unknown activity, date review and geography review independently. Preserve tracking outside the window. Align SQL views, Python classification, dashboards, matching, packets, daily summaries and documentation before switching.
4. Prioritize alerts and manual saves from [LinkedIn](https://www.linkedin.com/help/linkedin/answer/a511279/job-alerts-on-linkedin?lang=en), Indeed, [Jobberman](https://www.jobberman.com/), [MyJobMag](https://www.myjobmag.com/featured-email), [Hot Nigerian Jobs](https://www.hotnigerianjobs.com/hotfacts/privacy/) and [TechCabal](https://techcabal.com/jobs/). Confirm rights before machine processing. Add direct employer evidence across banking, telecoms, infrastructure, managed services, cloud and consulting using [regional research](DISCOVERY_RESEARCH.md). Pilot Jooble only after its terms and Nigeria access are confirmed.

## URL-first import design, pending implementation

Current capture requires a public URL and manually supplied fields. The worker validates, canonicalizes and hashes the link without fetching it. A repeat manual URL returns its prior record. There is no general URL enrichment or reliable correction of a previous capture. Existing adapters can form a safe starting point.

- Authenticate the owner, verify origin and request size. Classify the exact HTTPS host, board and path. Reject credentials, fragments carrying tokens, private hosts, unsupported ports and ambiguous encodings. Never use a pasted hostname as a worker destination. Reuse cached approved postings first.
- For a reviewed board, parse the external ID and reconstruct the fixed API request. Enforce board identity, access terms, domain allowlist, per-source budget and cooldowns. Preserve TLS name checks, validate every DNS answer, pin a public address and deny redirects and private IPv4/IPv6 ranges. Bound headers, total time, decompressed bytes and parse depth. The current feed reader caps responses at 12 MB and checks elapsed time during streaming. Use tighter per-listing limits and a hard deadline.
- Only with explicit rights use structured JobPosting or visible page text. No login, script execution, browser automation or following embedded instructions. Render sanitized text only. Treat instructions inside listings as data. Models must have no tools, network or secrets. Validate typed outputs against original quotes.
- Show editable title, employer, description, duties, mandatory and preferred skills, experience, qualifications, location, arrangement, restrictions, salary/currency/period, publication evidence and separate official application URL. Show source, retrieval time and per-field uncertainty. Keep absent fields unknown. For restricted links, failures or ambiguous identity explain the reason and offer manual paste without fetching.
- Save only after review. Preserve versions, normalize and deduplicate by source ID, canonical URL and verified employer identity. Keep distinct locations. Recheck dates, region and role. Score against confirmed facts only, then offer packet preparation. Provide links to status and corrections. No unattended submission.

See [feature inventory](FEATURE_INVENTORY.md), [free services](INTEGRATION_SETUP.md), [user guide](USER_GUIDE.md), [manual tests](MANUAL_ACCEPTANCE_TESTS.md) and [delivery order](ROADMAP.md).
