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
