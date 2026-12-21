# Discovery research and evidence

Reviewed 19 December 2026. Public documentation, repositories and sample payloads are untrusted. No external source code, dataset or candidate content was copied into the product. Review decisions apply to a private reader. Distribution, AI training, posting, form submission and paid access require separate review.

## Checkpoints and comparison

Plan and execution order followed the baseline, adapter and evidence changes, live source trials, registry, taxonomy, mock alerts, manual capture, extension, analytics and acceptance. Git base main e770f96. Use these database checkpoints to distinguish refresh effects from expansion.

| UTC on 19 December | Unique | Eligible | Expired | Location excluded | Intern | Verify date | Verify restrictions | Missing dates across all decisions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 19:53:46 before requests | 268 | 2 | 90 | 99 | 7 | 62 | 8 | 100 |
| 19:55:41 existing sources refreshed | 316 | 2 | 213 | 79 | 7 | 6 | 9 | 19 |
| 20:10:27 after expansion | 323 | 2 | 220 | 79 | 7 | 6 | 9 | 19 |

The historical count of 88 expired and 10 restriction reviews had changed by audit time. Each discovery row has one final decision. Closed and expired take priority in SQL, followed by scope exclusions, uncertain dates and geographic review. Diagnostics such as missing dates overlap. At the end 84 rows had their entire date range inside 168 hours, 19 lacked dates and 220 were stale. Two qualified, neither newly discovered or scored. Eligibility yield changed from 0.75% to 0.62%. The refresh supplied first publication on all 81 Canonical observations. The queue decrease of 56 is unrelated to adding Grafana. Different run times, new postings, newly populated fields, cooldowns and cached classifications prevent a controlled attribution. No backfill of historical run metrics or blanket reclassification of archived records.

| Live target | Fetched / retained | Interpretation |
| --- | --- | --- |
| Himalayas | 279 / 59 | Partial, 15-query cap |
| Jobicy | 290 / 64 | Three pages |
| WWR | 180 / 74 | One RSS window |
| Remotive | 13 / 0 | No retained roles |
| Greenhouse Moniepoint, Canonical | 58 / 0 and 320 / 81 | Successful |
| Lever Binance, Sysdig | 4 / 0 and 33 / 3 | Original dates unresolved |
| Ashby M-KOPA, Supabase | 51 / 8 and 83 / 8 | Partial, 24 invalid on each, investigate safely |
| [Grafana](https://grafana.com/about/careers/open-positions/) | 104 / 7 | Redirect to [reviewed board](https://job-boards.greenhouse.io/grafanalabs), seven new expired posts |
| [Andela](https://www.andela.com/for-talent) | 0 / 0 | Official link to [Ashby](https://jobs.ashbyhq.com/andela), successful empty response |
| [Remote OK](https://remoteok.com/api) | 99 / 0 | Failed validation on mixed-case host. Corrected and tested offline. Retry after source_health.retry_at. |

Retained counts include repeat observations. Final inventory has 118 names, 8 reviewed enabled boards and 110 inactive research entries including Paystack. TeamApt maps to Moniepoint. Seed names are leads, with no assertion of hiring or Nigeria eligibility.

## Code and dataset review

Last push dates from the GitHub repository API measure activity only. Licenses refer to code. No dependency or code reuse was required.

| Project and files inspected | Evidence and trade-offs | Decision |
| --- | --- | --- |
| [AIHawk builder](https://github.com/feder-cr/Jobs_Applier_AI_Agent/blob/main/pipeline/build.py), [source parity tests](https://github.com/feder-cr/Jobs_Applier_AI_Agent/blob/main/tests/test_data_sources.py) | MIT, pushed Dec 10. Multiple upstream snapshots and normalization, searchable catalogue with term and age tests. Deduplicating direct application links is useful, snapshot timing and upstream licenses vary. | Adapt provenance and source inventory checks. Reject bulk import and automatic submissions. |
| [JobMatchAI content](https://github.com/wadekarg/JobMatchAI/blob/main/content.js), [matcher](https://github.com/wadekarg/JobMatchAI/blob/main/deterministicMatcher.js) | Sep 8, no reuse license identified. Cached URL analysis, visa hints, deterministic topic and synonym mapping with optional AI. DOM drift, false positives, form and model data risks. | Independently implement bounded terms and human review. No injected scripts, copied logic or automatic answers. |
| [jhunt store](https://github.com/ShayanHussainSB/jhunt/blob/main/store/jobs.js), [extension](https://github.com/ShayanHussainSB/jhunt/blob/main/extension/content.js) | MIT, Dec 14. Local job state, separate heavy fields, dashboard and browser capture. ATS watchlists concentrate scans. Employer mappings age and injected UI expands trust. | Adapt reviewed boards and selected scans, keep owner-scoped Postgres and explicit capture. |
| [Job Tracker background](https://github.com/YasminElsaddik/Job-tracker-extension-/blob/main/background.js), [popup](https://github.com/YasminElsaddik/Job-tracker-extension-/blob/main/popup.js) | Sep 7, no reuse license identified. Supported-site checks and duplicate detection before external logging. Credentials and destination access increase exposure. | Adapt deliberate save and server deduplication. No external sheet or extension tokens. |

[AIHawk dataset](https://huggingface.co/datasets/feder-cr/jobs) was available as Parquet. Repository metadata reported 21,698,039,576 bytes used across storage, not a single-download estimate. Viewer indicated about 52.5M rows. Latest observed modification Dec 19 at 15:55 UTC. Multiple dated builds do not establish cadence. [Preview](https://datasets-server.huggingface.co/first-rows?dataset=feder-cr%2Fjobs&config=default&split=train) was limited to the first 50 analyzed rows. Fields were url, title, company, location, country, posted_at and description. All 50 had distinct URLs and nonempty posted_at, with 19 distinct date values and 35 location strings. Examples span Singapore and Brazil. This ordered sample cannot measure global duplicates, original employer authority or Nigerian coverage. There was no row-level origin/license field and no clear downstream grant in dataset metadata. The code license does not confer listing rights. Reject ingestion pending rights, original dates and a cost-bounded delta feed.

## Provider decisions

Read the [source controls](SOURCE_POLICY.md) and [configuration](../config/sources.json) together. Enabled public reads use no paid plan or credentials. Keep provider name and source link. Local cooldowns and page budgets are safety limits. Where official numerical rates, downstream rights, costs, attribution or authentication remain uncertain, do not infer unrestricted access. No unpublished APIs, private endpoints or general crawling.

| Provider and official reference | Access, data and status |
| --- | --- |
| [Himalayas](https://himalayas.app/docs/remote-jobs-api) | Enabled free public search, country, query, restrictions, original date. Shared anonymous allowance. Respect 429, attribution and AI exclusions. |
| [Jobicy](https://jobicy.com/jobs-rss-feed) | Enabled public API, engineering cursor and explicit status. Hourly local minimum. Publication delay and feed horizon apply. |
| [WWR](https://weworkremotely.com/remote-job-rss-feed), [Remotive](https://github.com/remotive-com/remote-jobs-api) | Enabled attributed RSS and delayed JSON respectively. Six hours locally. Remotive prohibits third-party redistribution and signup harvesting. |
| [Remote OK](https://remoteok.com/api) | Public feed enabled for retest. Followable Remote OK listing credit, no logo. One page per 12 hours. Date retained as feed evidence only. |
| [Arbeitnow](https://www.arbeitnow.com/blog/job-board-api) | Verified public free keyless ATS feed, disabled due to European focus and uncertain original dates. Private custom feed paid. |
| [RemoteFirstJobs](https://remotefirstjobs.com/terms), [Working Nomads](https://www.workingnomads.com/api/exposed_jobs/) | Under investigation. Terms or endpoint availability do not establish reuse permission, current limits and attribution. |
| [Wellfound](https://wellfound.com/terms), [YC Jobs](https://www.ycombinator.com/jobs) | Manual permitted fields only. No verified general read integration. |
| [Jobberman](https://www.jobberman.com/terms), [MyJobMag](https://www.myjobmag.com/terms), [Hot Nigerian Jobs](https://www.hotnigerianjobs.com/), [OfferZen](https://www.offerzen.com/terms), [AfriJobs](https://www.afrijobs.net/) | Manual where permitted. No verified public redistribution or automation grant. Some terms pages inaccessible. Recheck direct employer links first. |
| [LinkedIn](https://www.linkedin.com/legal/user-agreement), [Indeed](https://www.indeed.com/legal) | Automated web access excluded. Authorized alert fixtures only, no logged-in collection. Mail access requires separate authorization and provider review. |
| [Greenhouse](https://developers.greenhouse.io/job-board.html), [Lever](https://github.com/lever/postings-api), [Ashby](https://developers.ashbyhq.com/docs/public-job-posting-api) | Enabled reviewed public postings GET only, six-hour local cooldown. Only Greenhouse first_published used as original among these three. No application APIs. |
| [Workable](https://workable.readme.io/reference/jobs-1) | Public account endpoint documented. [Kuda](https://www.kuda.com/careers/) links to [Workable](https://apply.workable.com/kuda/). Adapter fixture only. Verify third-party use, quota and republication semantics before enabling. |
| [SmartRecruiters](https://developers.smartrecruiters.com/docs/posting-api), [Teamtailor](https://docs.teamtailor.com/) | Credentials required for evaluated API paths. No tenant authorization. |
| [Recruitee](https://docs.recruitee.com/), [Personio](https://developer.personio.de/docs/retrieving-open-job-positions), [Workday](https://www.workday.com/en-us/legal.html) | Under investigation. Personio offers employer-enabled XML. Verify employer agreement and data rights. No general permission for tenant endpoints established. |
| [Paystack](https://paystack.com/careers), [Flutterwave](https://careers.flutterwave.com/) | Manual only. Previous Paystack board failed. Flutterwave page could not be verified. Never guess a replacement slug. |

## Next study

Compare seven successful scans per target, deduplicate canonical jobs, and rank boards by new eligible and scored relevant jobs. Collect only sanitized validation categories for Ashby failures. Inspect realistic authorized alert samples before claiming parser support. Resolve incomplete provider policy fields before activation.

## D.1.2 second pilot, 19 December 2026

Before requests at 20:20 UTC there were 323 unique listings, 221 expired, 8 restriction reviews and 2 eligible. One more role had aged out since 20:10. Remote OK and the three Ashby targets remained on cooldown. No retries were attempted.

- [Jumia Nigeria careers](https://group.jumia.com/careers?location=nigeria) and [Jumia Greenhouse](https://job-boards.greenhouse.io/jumia) listed the same Nigeria transport and supply chain vacancies. Public Greenhouse scan fetched 26, all outside scope, zero invalid.
- [Cloudflare careers](https://www.cloudflare.com/careers/jobs/) links to [Cloudflare Greenhouse](https://boards.greenhouse.io/cloudflare). One public API scan fetched 561, including 495 outside scope, 66 new canonical records, 0 invalid, 61 expired and 5 fresh. One fresh role failed location initially. Review of four pending roles found two foreign hybrid office lists and two unrelated functions. Cached history was preserved. Run metrics remain the original scan snapshot. Neither employer produced a new eligible job.
- [Workable Job Board terms](https://jobs.workable.com/terms) and [customer terms](https://www.workable.com/terms) did not establish a clear third-party aggregation grant or appropriate polling limits for Kuda. The documented endpoint remains fixture-only. [Flutterwave Nigeria careers](https://www.flutterwave.com/ng/careers) is a usable manual reference. Its availability alone does not authorize an adapter.

At 20:26 UTC there were 389 jobs with 88 in the publication window. Exclusive decisions were 282 expired, 82 incompatible, 7 internships, 2 outside scope, 6 date reviews, 8 restriction reviews and 2 eligible. Seed plus reviewed registry totalled 118 employers, 10 enabled. Avoid extrapolating yield from one scan.
## 20 December D.1 acceptance audit, Lagos morning

The 268 and 389 snapshots are historical. At session start migration 01400 had already changed the data to 390 jobs, 128 employers and 13 enabled boards. The Jobicy pilot scanned 289, filtered 266 and rediscovered 23 including one then eligible. Paystack RSS added a Senior DevOps Engineer listing including Lagos, originally dated June 6 and expired. ALX Africa (14) and Beacon Power Services (5) returned only off-scope roles. The old Paystack Greenhouse failure is disabled.

### Live observations this session

| Board | Raw | Invalid | Normalized | Off scope | Retained | New | Currently eligible |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Andela | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| M-KOPA | 52 | 24 | 28 | 28 | 0 | 0 | 0 |
| Supabase | 83 | 0 | 83 | 69 | 14 | 7 | 0 |
| Unlimit | 48 | 0 | 48 | 46 | 2 | 2 | 0 |
| Total | 183 | 24 | 159 | 143 | 16 | 9 | 0 |

The M-KOPA partial reported 24 remote validation errors and three off-scope security title hits. Only field names and counts were retained. The raw invalid types remain unknown. Nullable flags now preserve jobs without assuming remote eligibility. Explicit Hybrid overrides the boolean. Supabase succeeded after this change. M-KOPA needs another scan after cooldown. Unlisted records now have a separate counter. Historical raw bodies and rejected titles are unavailable. These four requests cannot establish recall across the market.

The local REST limit of 100 truncated a worker request for 500 employers. Supabase and Sysdig fell beyond the first page. Paging to exhaustion restored Supabase. Regression covers 128 rows. Jobicy requests engineering in batches of 100 by cursor. Lever offsets by 100 up to five pages. Himalayas searches NG by recent query with a bounded first page per query, so a truncated search remains partial. Remotive caps at 500. No absence on limited pages proves closure. Role aliases include CloudOps, platform security and Linux administration. Adjacent support or deployment titles need technical evidence. Date-only inputs use a conservative timezone interval, zone-less timestamps stay unknown and UTC times are compared with 168 hours including the boundary.

### Why the previous two leads are held

Jobicy status checked all 71 IDs with no status changes. Both earlier role rules remained Eligible at source. Both employer boards contradict original freshness.

- [Canonical Engineering Manager](https://job-boards.greenhouse.io/canonical/jobs/4810491) has an identical body and first publication on 17 March 2023. [Jobicy](https://jobicy.com/jobs/161669-engineering-manager-mlops-analytics-2) shows 13 December 2026 03:32:16 UTC. Migration 01400 already held it at session start.
- [Supabase AI Platform Engineer](https://jobs.ashbyhq.com/supabase/3b5d54ca-741b-45ac-bd3f-31605a0d3541) was live in the Ashby response with last publication 31 July 2026. [Jobicy](https://jobicy.com/jobs/155385-ai-platform-engineer) shows 16 December 02:56:11 UTC. The 10,720 and 10,656 character descriptions match after folding case and stripping punctuation and whitespace. [Ashby semantics](https://developers.ashbyhq.com/docs/public-job-posting-api) support prior existence only. Migration 01500 sends matching worldwide roles to date review and preserves tracking. Neither employer page was used for submission.

At 03:42 Lagos there were 399 origins and 399 database jobs, with 29 repeated employer/title groups. Distinct locations and source identities can represent the same opportunity. The two pairs above remain separate records. 87 date intervals fit the window, 28 lack dates and 284 expired. Exclusive decisions were 284 expired, 82 incompatible, 7 internships, 2 outside scope, 17 date checks, 7 restriction checks and zero eligible or scored. Nine first seen today all need review. Three review rows meet 70% keyword overlap. No current profile facts were verified. Samples include Agentic AI Lead in Nigeria (expired), Supabase API Engineer (AMER), Binance Accelerator Program (internship), Senior Director Alliances Cloud & Platform Partnerships (off scope), Unlimit Senior Platform Engineer (Belgrade, missing date, no Nigerian clearance) and M-KOPA Lead Security Engineer (Nigeria, restrictions unresolved). Review precedence can mask additional barriers.

### Regional batches

The registry contains 14 reviewed boards, four manual records, eight evidence leads and 103 awaiting research. The last group needs individual review. Current dashboard health shows 16 successful targets including zero-yield scans, two partial, one failed and one disabled. Registry totals exclude general feeds.

- [Paystack](https://careers.paystack.com/jobs) uses [Teamtailor RSS](https://support.teamtailor.com/en/articles/11171756-rss-feed-how-to-guide). [ALX](https://careers.alxafrica.com/) and [Beacon Power Services](https://beaconpowerservices.com/en/about/careers) use reviewed Greenhouse keys. [Unlimit](https://www.unlimit.com/careers/) identifies Nigeria and Kenya and links to jobs.lever.co/unlimit. The [published postings API](https://github.com/lever/postings-api) permits third-party access. Both retained infrastructure and platform jobs list Belgrade. The employer footprint alone confers no eligibility.
- [Jobberman](https://www.jobberman.com/), [MyJobMag digest](https://www.myjobmag.com/featured-email), [Hot Nigerian Jobs](https://www.hotnigerianjobs.com/hotfacts/privacy/) and [TechCabal](https://techcabal.com/jobs/) offer research or alert routes. Use permitted manual fields only until rights are confirmed. Hot Nigerian Jobs and TechCabal have no mail adapter. [Workable](https://workable.readme.io/reference/jobs) requires r_jobs for its SPI. Keep Kuda disabled.
- Next manual candidates include [Access Bank](https://careers.accessbankplc.com/), [IHS Towers](https://www.ihstowers.com/join-us/careers-faqs), [Wave security](https://www.wave.com/en/careers/) and [PawaPay](https://www.pawapay.io/careers/). Wave lists African hiring locations without Nigeria for the reviewed security role. Check direct ATS evidence before enabling. Queue MTN, MainOne, SystemSpecs, Moove and managed IT, consulting, data-centre and cybersecurity employers for deeper review. Cloud, software, infrastructure, e-commerce and logistics coverage remains uneven.

Follow-up at 03:45 Lagos confirmed the second omitted board Sysdig. All 33 normalized, 30 off scope and three previously known incompatible roles. Across the five live scans that makes 216 raw, 24 invalid, 192 normalized, 173 off scope, 19 retained, ten known and nine new. The 399 database jobs did not increase on the replay.

## Local activation snapshot, 20 December 2026, 16:20 Lagos

The 14-day window exposed five previously aged-out remote listings. None had an explicit Nigeria, Lagos or Abuja location label. Applying the current Python gate to their stored data in memory returned four Outside scope and one Verify restrictions. Zero of these five passed that check. This snapshot does not measure all opportunities in Nigeria. No external listings were fetched.

## Offline historical reconciliation · 20 December 2026, 16:26 Lagos

Replayed the current worker gate on all 401 origins for 401 vacancies. All parsed. The baseline SQL projection matched every working discovery decision. Substituting 250 proposed rules in a read-only query changed 105 dashboard decisions. The other 145 changes remained behind the age cutoff. Seven new role/location passes were all outside the window.

| Dashboard decision | Stored | Proposed |
|---|---:|---:|
| Eligible | 5 | 0 |
| Verify date | 19 | 17 |
| Verify restrictions | 36 | 19 |
| Verify location | 1 | 1 |
| Outside window | 235 | 235 |
| Incompatible location | 96 | 16 |
| Outside scope | 2 | 106 |
| Internship | 7 | 7 |

Four current passes are country-specific application security roles. The remaining SRE listing combines a worldwide label with general hybrid wording. Verify the role-specific arrangement before deciding. Several newly excluded titles concern cloud architecture or infrastructure. Audit scope precision before a bulk change. A changed exclusion reason does not establish a positive match. No writes or external verification.

## Historical review applied on 20 December 2026

Local main 84e552be8167d90989d33d891c70acd204a80fc9 with pending discovery edits. Supersedes the dry run. Reviewed 104 scope changes and one SRE against cached evidence. Kept 15 location exclusions and nine verification decisions for plausible adjacent roles. Applied 80 outside-scope rules and one incompatible location (SRE hiring list specifies Singapore, Sydney and Melbourne) to job_origins.data.rule only after rollback rehearsal and snapshot checks. Private historical-audit.csv records the 105 decisions. Left 145 age-masked differences untouched.

Fresh owner session verified all 401 stored rules against the review and baseline. search_counts, discovery_filters and decision_counts agree at 14 days. Eligible 0, verification 45 (18 date and 27 geography), outside window 235, other exclusions 121 (82 scope, 32 location, 7 internships). Database views checked, browser rendering untested. No provider calls or profile changes. These historical decisions may be overwritten on re-ingestion.

Next task is to add synthetic worker regression tests for the missed adjacent duties and explicit hiring lists before any source refresh. Run .venv\Scripts\python.exe -m pytest services/worker/test_discovery.py and npm.cmd test. Git checkpoint, coverage measurement, connectors and scoring remain pending.

## Saved discovery results on main acd5d30, 21 December 2026

Owner requested actual additions. Baseline 401 saved, 44 review, zero eligible. Jooble returned 40 results over four pages, 17 duplicates, 23 new jobs. Google Jobs returned ten unique jobs before the second search failed with a generic transport or response error. The first page persisted and the failed source status was retained. No retry. The free allowance was checked first and the local SerpApi daily budget was exhausted. Four approved Greenhouse boards added 37 records. Only the 70 new records were reassessed. Updated 22 classification and explanation fields without changing profile data or the 401 older vacancies.

Final 471 saved, 55 review, 265 outside window, 151 otherwise excluded and zero eligible. Of 70 additions, 11 are review leads (8 Jooble, 2 Google Jobs, 1 Moniepoint), 28 outside window, 31 otherwise excluded. None of the 33 aggregator listings had a verified original date. No job was submitted. Provider links and relative ages need independent confirmation. Source-run counters reflect ingestion, dashboard counts reflect corrections.

Local edits diversify Jooble first pages, narrow the broad IT leadership phrase, report transport errors safely, preserve incomplete technical ads for review, improve location recognition, reject weak signals, and add provider views and a manual two-source command. 268 worker tests, Ruff, strict mypy, production build, TypeScript, lint and a mocked two-source command passed. Authenticated local dashboard verified 8 Jooble cards, 2 Google Jobs cards and 0 active. The combined command was simulated after the real individual imports. No automatic schedule.

Next task is to verify original publication and current application availability for the Renmoney SRE lead from permitted employer evidence before marking it eligible. Keep the 105 historical comparisons separate. Safe check is .venv\Scripts\python.exe -m pytest -q services/worker. No further live requests in this session.

## Verification of 11 imported review leads on 21 December 2026

Main acd5d308390466fce07d5bf933c68dbcf0255490 with pending local discovery changes. [Review by vacancy](LEAD_VERIFICATION_20261221.md) records exact links, date confidence, application availability and verification rules. Three employer forms visible, four additional hiring-channel leads and four unconfirmed current routes. The only verified original date was 15 December for Moniepoint / TeamApt 4034390101. Fit, work rights and travel still require review. No changes to job decisions, candidate evidence, provider configuration or application state. Check documentation with npm.cmd test.

Next task is to review a permitted, dated employer record for the Talent Hackers Cloud / Deployment Engineer contract sHDejl54LA against the current posting before any freshness decision. Keep the other unknown dates in review and the 105 older classifications separate.

## Discovery review on 21 December 2026

[Review of 11 leads](LEAD_VERIFICATION_20261221.md) found two exact first-publication timestamps. The Sand Tech board returned 34 records, 29 retained, 28 new and one linked to Jooble. All 29 were older than the configured 14 days. No incremental fresh eligible leads.
