# Research references and source policy

Existing projects are design references, not evidence every feature works today or that their scraping methods are permitted. Review their licenses before reuse; build a distinct project.

- JobOps — discovery, scoring, CV export, tracking: https://github.com/DaKheera47/job-ops
- JobPilot — scheduled API-first discovery and approval workflow: https://github.com/anthonyturner/jobpilot
- JobSpy — multi-board extraction and practical rate-limit/coverage constraints: https://github.com/speedyapply/JobSpy
- JobSentinel — deduplication, scoring, alerting: https://github.com/cboyd0319/JobSentinel
- OpenApply — verified profile, location/sponsorship, form assistance: https://github.com/aerenengineer/OpenApply
- SimplyApply — structured profile, code-enforced no-fabrication checks: https://github.com/artbyjazi/simply-apply
- JobAgent — fact bank, ATS APIs and human-gated workflow: https://github.com/Nanduu24/jobagent

## Source connector priorities
- Himalayas: https://himalayas.app/docs/remote-jobs-api — country/time-zone restrictions.
- Jobicy: https://jobicy.com/jobs-rss-feed — attribution, documented API/RSS and current rate limits.
- We Work Remotely: https://weworkremotely.com/remote-job-rss-feed — public RSS, DevOps category, attribution.
- Remotive: https://github.com/remotive-com/remote-jobs-api — API, required attribution and 24-hour listing delay; respect redistribution terms.
- Greenhouse: https://docs.greenhouse.io/job-board.html — public board reads for configured employers; updated date is not necessarily published date.
- Lever: https://github.com/lever/postings-api — public board reads for configured company slugs; confirm available date fields.
- Ashby: https://developers.ashbyhq.com/docs/public-job-posting-api — published/listed jobs for configured companies; verify date semantics.
- Nigeria: Jobberman job alerts https://www.jobberman.com/discover/job-alerts-feature and MyJobMag https://www.myjobmag.com/terms. Research HotNigerianJobs, other local boards and Nigerian employer career pages; use approved feeds, alerts or manual imports where permitted. Verify actual availability.
- LinkedIn and Indeed: authorized integrations, permitted user-provided information/manual imports or alerts only. https://www.linkedin.com/legal/user-agreement and https://www.indeed.com/legal. Do not construct unauthorized scraping, login bots or bypass.
- Other candidate sources: Adzuna, JSearch, Jooble, Remote OK, Wellfound, Glassdoor. Verify geography, licensing, cost, attribution and date semantics before enabling. A candidate source is not an implemented integration.

An ATS API serves configured boards, not a universal job search. Maintain an employer registry with provider, company slug/token, canonical employer/domain, approved access method and date coverage. Confirm company career boards before adding them. Stop at blocked requests; respect rate limits and Retry-After. No CAPTCHA solving, stealth automation, proxy rotation to evade blocking, login-wall bypass or stored session-cookie reuse. Public visibility alone is not permission to automate/copy/store content. Verify current terms and API docs before implementing each adapter.

## Contact discovery policy

- Use official job poster/recruiting contact information, company career/team pages, publicly published professional business contact channels and authorized data/search providers whose terms permit this purpose. Preserve source URL, observed date and verification state.
- LinkedIn people search assistance: generate user-clickable search queries for the company and role, explain People/Current company filters, and allow the owner to manually review or import permitted professional profile details. Use an approved LinkedIn integration only if permission and scope are verified. Never scrape LinkedIn, automate a logged-in account, extract private profile fields, bypass access restrictions, auto-connect or auto-message. Official guidance: https://www.linkedin.com/help/linkedin/answer/a525054 and https://www.linkedin.com/help/linkedin/answer/a1341543.
- Prefer explicitly published company recruiting/work channels and business emails. A displayed address must have a reliable source and verification status; do not generate, guess or brute-force possible addresses, probe mail servers, or collect personal/hidden email addresses, personal phone numbers, home addresses or unrelated personal information. If no verified email exists, suggest manual LinkedIn outreach or official recruiting channel.
- Keep relevance and verification confidence separate. Do not claim an employee owns a vacancy unless there is supporting evidence. A person could be a recruiter or manager at the company without responsibility for the job. Reject former employees and flag ambiguous same-name/company matches for review. Respect contact preferences, provider terms and applicable rules. Do not use excessive or bulk unsolicited messaging.

Adapted from [the build guide](../CareerOps_AI_Codex_Build_Guide.md). These are requirements. See [progress](PROGRESS.md) for implementation status.

## Before enabling an adapter

Record the official terms and documentation URLs, review date, approved purpose, allowed destinations, storage rights, attribution, coverage, rate and spend limits, pagination and publication field semantics. Keep unverified providers disabled. Record each employer board separately. Apply the same review to contact enrichment.

Validate response schemas and bound page count, size, duration and retries. Recheck destination safety on redirects. Honor Retry-After on throttling and stop on access denial. Report success with zero rows separately from partial retrieval, invalid data and failure. Never fill gaps with fixtures.

Match stable source identity first, then canonical URLs and corroborating employer, title and location evidence. Preserve distinct requisitions and locations. Flag uncertain duplicates for review. Recheck official links where permitted before preparing packets. A timeout or missing page in a partial feed cannot prove closure.

## Phase B source review · 19 December 2026

See [machine-readable policy](../config/sources.json). Each adapter uses a fixed HTTPS destination in feeds.py. Verify every DNS answer before pinning a public IP with the provider hostname for TLS. Reject redirects. No credentials, paid keys, browser sessions or candidate data go to these providers. Use the original listing link and named credit. Do not syndicate or forward feeds. Keep normalized fields and sanitized description text private.

| Provider and reference | Configured scope | Limits and interpretation |
| --- | --- | --- |
| [Himalayas](https://himalayas.app/docs/remote-jobs-api) | 15 Nigeria-filtered search queries, most recent page per query | Two-hour local cooldown. Preserve applicationLink, visible credit, pubDate seconds and location/timezone restrictions. Suppress expired listing details. Truncation is partial |
| [Jobicy](https://jobicy.com/jobs-rss-feed) | Public engineering filter, up to twelve 100-row cursor pages | Hourly local cooldown, below 30 requests/second. Original pubDate. Public listing links only. Feed window and delay apply. Check up to 100 previously seen IDs on demand |
| [We Work Remotely](https://weworkremotely.com/remote-job-rss-feed) | DevOps and Sysadmin RSS | Six-hour cooldown. Keep item links, RSS pubDate and region. Review conflicts with description |
| [Remotive](https://github.com/remotive-com/remote-jobs-api) | Public feed, up to 500 rows | Six-hour cooldown, 24-hour publication delay. Keep source links and credit. No third-party reposting or signup collection. Zone-less publication times require verification |
| [Greenhouse](https://developers.greenhouse.io/job-board.html) | Board jobs with content | Use first_published where available. Update time alone cannot prove publication |
| [Lever](https://github.com/lever/postings-api) | Global API, up to five pages of 100 published posts | Original date unknown |
| [Ashby](https://developers.ashbyhq.com/docs/public-job-posting-api) | Listed public jobs only | Last publication is insufficient to establish original age |

Greenhouse, Lever and Ashby use reviewed boards in config/sources.json. Paystack is disabled following a 404. Before enabling a board, verify the official employer career site, provider terms and permitted access, then add a board entry with company, domain, slug, proof URL, reviewed date and approved set to true. Coverage varies with public listings, provider availability and validation. Use the standard provider hostname only. A six-hour local cooldown applies per board.

### Nigeria alert plan

Keep Jobberman, MyJobMag, local employers, LinkedIn and Indeed manual until source-specific permission is confirmed. Start with permitted listing fields entered by the owner. Before any mailbox integration, document retention rights, obtain explicit owner authorization and limit reads to the approved label. Extract listing IDs, original timestamps, location evidence and public URLs only. Discard tracking links, attachments, sender identifiers and private message text. Never treat receipt date as publication. Validate and deduplicate through the same pipeline. No mailbox connector is active.

## D.1 additions

See [provider research](DISCOVERY_RESEARCH.md) for access status and data limitations. Keep Remote OK name and followable job links, never use its logo. One API page per 12 hours, feed date only. Grafana Labs and Andela joined the reviewed board list. Workable remains disabled. Unknown rights mean no scanning. A public employer candidate is only a lead. New board approvals require official career-page evidence and provider review in source configuration plus a corresponding reviewed registry entry. TeamApt is an alias of Moniepoint. No mailbox read or automated webpage capture is authorized.

## Second board pilot

Jumia and Cloudflare use only the existing [Greenhouse Job Board API](https://developers.greenhouse.io/job-board.html) public GET with content, one page per board, six-hour minimum interval and no paid services. Keep public listing URLs, employer names and source attribution in private storage. Use first_published only. [Evidence and pilot results](DISCOVERY_RESEARCH.md) describe verification. Neither board grants an assumption of Nigeria eligibility. The registration command accepts a reviewed configuration key, never a caller-supplied destination.

### 20 December approved routes

Use the [regional evidence](DISCOVERY_RESEARCH.md) and exact keys in config/sources.json. Unlimit joins the existing Lever public GET policy. Paystack uses only the fixed Teamtailor RSS endpoint every 12 hours or slower. ALX Africa and Beacon Power Services use the Greenhouse GET policy. Do not retry the former Paystack board.

The only page text adapter is explicit user-click capture of a single published Unlimit posting on jobs.lever.co under the [Lever published jobs policy](https://github.com/lever/postings-api). Recheck origin and UUID path after navigation, read visible role fields only and skip application forms. No hidden metadata extraction. Other structured data must be pasted by the owner. Never follow a pasted link. Verify employer terms before adding any other adapter.

Gmail live checks are on hold under the revised audit boundary. Require explicit authorization, private setup, account verification and owner confirmation of permitted senders. No unattended reads. Save normalized job fields, public link, provider, hashed message reference and receipt timestamp only. Do not store raw email, summaries or attachments. No original publication inferred. Follow [setup](RUNBOOK.md) and revoke after testing.

## Explicit search providers · 21 December 2026

The owner authorized one Jooble Nigeria search and one SerpApi account check on 21 December 2026. Both requests are complete. A separately authorized SerpApi account preflight and one Google Jobs page also completed on 21 December. Further live verification requires new authorization. See [provider controls](INTEGRATION_SETUP.md). Use only the fixed regional Jooble endpoint and SerpApi account and search endpoints. No redirects, arbitrary URL fetching, CV text, automatic applications or scheduled scans. Preserve origin, snippet and update evidence independently. A search location or query keyword cannot establish eligibility. Treat provider results as partial and do not infer publication time from updates, retrieval or relative labels.

## Discovery review on 21 December 2026

[Sand Tech careers](https://www.sandtech.com/careers/) links to its [public Greenhouse board](https://job-boards.greenhouse.io/sandtechholdingslimited). Use only the existing public board GET adapter under the same bounds and cooldown. An owner-reviewed exact requisition and matching identity can link a syndicated record. No automated application-page retrieval or submission.

[GiveDirectly careers](https://www.givedirectly.org/careers/) links to its [Greenhouse board](https://job-boards.greenhouse.io/givedirectly). Use one public GET page per six hours through the existing adapter. Use first_published only. Check each role's restrictions against the employer's [hiring countries](https://perfectwiki.page/p/iOeyfUha_9) manually. Never assume every remote position accepts Nigerian applicants.

## Discovery follow-up on 21 December 2026

[Karat](https://karat.com/become-an-interview-engineer/) links to [Interview Engineering](https://job-boards.greenhouse.io/interviewengineering). [Alpaca](https://alpaca.markets/hiring) links to its [public board](https://job-boards.greenhouse.io/alpaca). Use the existing public Greenhouse adapter, one page per board and six-hour cooldown. Generic company geography is insufficient. The Himalayas search keeps the NG filter and 15-query cap, with explicit preferences first and a mix of technical skill and pathway queries.

## Owner-requested single posting preview, 22 December 2026

Accept only a recognized Greenhouse or Lever public job URL as an identifier. Require a configured, approved, enabled and verified board. Rebuild one [Greenhouse](https://developers.greenhouse.io/job-board.html) or [Lever](https://github.com/lever/postings-api) public job GET on the fixed API host with a validated posting ID. Drop query parameters. Preserve pauses, board frequency, cooldown, run diagnostics, DNS pinning, response limits and redirect refusal. Never request the submitted page, credentials, application fields or authenticated content. A preview saves no vacancy until owner review. Fall back to manual paste on any restriction or failure.
