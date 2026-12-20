# Product specification

## Owner revision of 20 December 2026

These are requirements. See [current behavior](PRODUCT_AUDIT.md) and [inventory](FEATURE_INVENTORY.md). This revision supersedes the guide's seven-day product target. Migration 01800 activates the configurable 14-day default locally. No phase transition is implied.

- Operate at zero required API cost. Use local deterministic checks and templates when models are unavailable. No automatic paid fallback, employer contact or submission.
- Make the [verified profile](CAREER_PROFILE.md) the single candidate authority. Imports propose facts for review. Support additional evidence, proficiency, disputes, revision history and owner-only portable JSON. Derive every application independently from verified facts.
- Prioritize Nigeria onsite, hybrid and remote, then compatible African, worldwide and other international remote vacancies. Include junior, associate, intermediate, mid-level, senior and lead roles by duties. Include relevant Azure, systems, IT operations and deployment work. Reject internships and keyword-only commercial, product, sales and ML matches. Check conflicts across titles, employer restrictions and region labels.
- Offer rolling 24 hours, 3, 7, 14, 21 and 30 days, default 14. Store original, updated, first seen, reposted, closing and last verified active time separately. Separate closure from age, unknown geography, unknown activity and publication uncertainty. No discovery or email timestamp may stand in for original publication.
- Supplement the watchlist with permitted broad search and alerts. Prioritize a reviewable, policy-gated URL importer with manual fallback over advanced extension work. Preserve employer provenance, compensation and qualification evidence. Expand tracking and draft assistance only within the existing roadmap and phase gates.

CareerOps AI is a private, single-user, cloud-capable job discovery and application preparation platform focused on Cloud, DevOps, Infrastructure, Platform, Site Reliability, DevSecOps, Cloud Support/Operations, CI/CD, Build/Release, Terraform/IaC, Kubernetes, cloud consulting and genuinely overlapping roles. Include junior through senior and unspecified experience levels; exclude internships, not junior roles. Do not infer professional cloud experience from unrelated employment.

At 09:00 Africa/Lagos (08:00 UTC), run a daily pipeline independently of the user's computer or Codex session. Find every obtainable relevant job from configured authorized sources; normalize, deduplicate, check freshness and location eligibility, extract structured job requirements, rank by genuine candidate evidence, produce truthful tailored documents, persist results privately and deliver a digest. Distinguish new discoveries from already-known fresh jobs. The active view must show all eligible jobs actually discovered within the selected original-publication window (default 14 days), with recent vacancies prioritized within equivalent geographic and evidence bands; a verification queue handles unknowns. A failed source is not a zero-result source. No guarantee of collecting every internet job.

Eligible locations: roles physically located in Nigeria (onsite/hybrid/remote), or international remote roles explicitly accepting Nigeria-based workers. Foreign employers with onsite roles in Nigeria are eligible. Nigerian employers with onsite roles abroad are not. Check worldwide/Africa/EMEA labels against country, residency, time-zone, employment and work authorization restrictions. Remote alone is not enough. Unclear geography or posting dates must enter a separate Needs Verification queue. Never guess immigration or authorization status. Explicit ineligibility cannot become eligible because of a high score.

Never automatically submit any application, contact an employer, accept legal declarations, create job-site accounts or bypass access controls. Prepare a copyable application packet, open the official application URL, and prefill only where permitted and explicitly activated. The user reviews and submits every application. Some websites cannot be automated and require manual field filling/uploads.

Talent Intelligence & Outreach: for each eligible relevant job, identify a short ranked list of relevant recruiting and technical hiring contacts through permitted sources and user-assisted LinkedIn people searches. Help the owner discover and verify current employment, team, relationship to the vacancy, and a published professional contact channel. Prepare individualized cold email, LinkedIn connection/message and follow-up drafts grounded in confirmed profile facts and job evidence. The owner reviews and manually sends each message; no automatic employer messaging, connection requests or unsolicited bulk outreach. Track manually confirmed outreach, responses, opt-outs and follow-up reminders.

# Dashboard and daily operation

- Today (new discoveries), Active (configurable rolling window), Needs Verification, Saved, CV Library, Applications, Profile, Sources, Reports, Settings.
- Table/cards: title, company, location/work mode, actual published date & age, source and official application URL, salary only when listed, score & confidence, eligibility status/reason, strengths/gaps, freshness state, CV readiness and application status. Default order eligible fit score descending then fresh date/stable ID. Filter/search/paginate.
- Job detail: requirement extraction, supporting source excerpts, missing mandatory requirements, score component breakdown, eligibility/date evidence, original description, fraud red flags with evidence, CV before/after, approved DOCX/PDF downloads, optional cover letter/answer packet.
- Profile: upload, confirm facts, career evidence, verified vs draft, screening answers, source and location preferences. No salary floor, visa declaration or contractor preference invented.
- Application tracker: saved, preparing, ready, applied, interview, offer, rejected, archived; notes and timestamps. User manually confirms actual submission. Never-send rule.
- Talent Intelligence & Outreach tab and per-job contacts panel: 2–3 strongest verified relevant contacts by default, prioritize named job poster/assigned recruiter, technical recruiter, engineering manager for the relevant Cloud/DevOps/Platform team, talent acquisition and (for smaller firms) head of engineering/CTO. Rank using evidence of job responsibility, team alignment, current company and public communication channel; grade verification separately. Do not confuse this contact relevance score with candidate/job fit. Show person, current title, company, LinkedIn/professional profile link, source, verification date, fit reason and channel or unavailable. Include owner-assisted LinkedIn search query and manual record approval. Allow copy of job-specific cold email, connection note, LinkedIn message and one respectful follow-up; no mass campaigns or automatic sending. Use actual vacancy title and verified skills/projects only, no invented shared interests, friendship, referral, authority or claim of already applying unless status is confirmed. Suggest outreach statuses: discovered, verified, draft ready, sent (manual), replied, declined, no response, do not contact. Remind rather than send a follow-up, e.g. after 5–7 days if no reply; suppress on opt-out/decline, no duplicate contact-job messages. Daily digest includes contact candidates and drafts pending review, not recipient details or private emails.
- Run health: last successful run, source statuses/timestamps, counts collected/deduped/rejected/new/unknown/scored/generated/failed, partial failure, retry. Digest exact counts incl zero and incomplete sources.
- Sheets/CSV summary: stable job ID, company/title, location/mode, posted/first seen, score/confidence, eligibility, strengths/gaps, source/official URL, CV state, application status, next action. No private CV contents.

Adapted from [the build guide](../CareerOps_AI_Codex_Build_Guide.md). These are requirements. See [progress](PROGRESS.md) for implementation status.

## Daily workflow and acceptance rules

1. Collect the full description where permitted and retain source evidence under the [source policy](SOURCE_POLICY.md). Show coverage gaps and last success even when a provider fails. Never replace failed live results with examples.
2. Include Cloud Security, containers, cloud solutions and genuinely overlapping systems engineering and FinOps roles. Evaluate actual scope across junior, associate, intermediate, mid, senior and unspecified levels. Exclude internships.
3. Classify each canonical job once per evaluation using the rules below. Show evidence excerpts for restrictions, conflicting dates and decisions. Record missing information explicitly.
4. Extract mandatory and preferred requirements with quotes. Rank assessed eligible jobs from 1 to 100 using [verified facts and scoring](SCORING.md). Show pending assessments after ranked jobs. A low score never hides an eligible job.
5. Import PDF, DOCX or TXT privately, preserve the immutable original and require owner confirmation of each fact and its context. Select approved variants automatically. Show changes and supporting fact IDs for new wording and obtain approval before export.
6. Initially prepare up to ten eligible packets per Lagos day at scores of 75 or higher, subject to the spend cap. Keep remaining eligible jobs available on demand. Require explicit cost confirmation for all-eligible generation. Block readiness on unsupported claims, unresolved deal-breakers or failed validation of either format.
7. Offer matching single-column PDF and DOCX downloads, optional evidence-backed cover letter and recruiter note, confirmed screening answers and the official link. Unknown answers stay manual. Only explicit owner confirmation records Applied or Sent. No submission API or automated browser submission.
8. Email only the owner with run counts, incomplete sources and a private dashboard link. Provide CSV. An approved private Sheets mirror uses the canonical job UUID for updates. Exclude personal data, private links and CV content from summaries.

### How a job enters Active

| Evidence | Result |
| --- | --- |
| Confirmed closure or expiry | Closed or expired, retain history |
| Irrelevant, internship, incompatible work restrictions, foreign onsite/hybrid, US-only or UK-only remote | Exclude with reason even when other fields are unknown |
| Unclear sponsorship, residency, location, employment terms or original age | Needs Verification with evidence and the unresolved question |
| Relevant, open, compatible with Nigeria and original age from zero through the selected duration inclusive | Active within window |
| Confirmed open and older than the window | Active outside window, retain tracking |

Use UTC for elapsed time. If the entire possible publication interval is within the window, accept its age. If wholly too old, exclude. Review intervals crossing a boundary, future dates and missing dates. Updates, reposts and first discovery cannot refresh the original age. Re-evaluate as time advances even after source failure.

Today uses the first discovery date in Africa/Lagos and shows the decision alongside each new job. Active includes previously discovered eligible jobs. Saving a job preserves history after it leaves Active. Count these views separately because they overlap.

### Review and privacy

Follow [security controls](SECURITY.md) throughout. Require owner confirmation of contact identity and current employment. Show only verified published business channels and mark missing ones unavailable. Support deletion, suppress declined contacts and deduplicate reminders across sources. Keep contact relevance independent of candidate fit. See the [delivery plan](ROADMAP.md) and [acceptance scenarios](TEST_PLAN.md).

## D.1 expanded discovery

The owner can inspect excluded, uncertain and eligible jobs separately, manage research candidates, pause approved providers, rank search phrases and save permitted job descriptions. Eligible results sort by match score then keyword coverage, publication and ID. Unscored leads remain visible. A role query is never a claim of experience. Include explicit Africa-wide remote coverage with restriction checks. Review [observations and limitations](DISCOVERY_RESEARCH.md) before Phase E.
