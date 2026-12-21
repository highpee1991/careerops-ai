# Integration readiness and zero-cost choices

Reviewed 20 December 2026. No new account, subscription, API key, mailbox read or provider activation during this audit. **No key is required now.** Reuse local scoring, employer GET adapters, permitted RSS and owner capture. The next optional connector needs a Desktop OAuth client, not an API key. Defer all other credentials.

## Gmail offline setup and live approval

The existing installed client in config/client_secret.json works directly. An existing private/gmail-client.json takes precedence. Keep both ignored. No mailbox access is authorized by setup. [Google account verification](https://developers.google.com/workspace/gmail/api/reference/rest/v1/users/getProfile) requests only emailAddress under the read-only grant.

1. When ready, open [Google Cloud Console](https://console.cloud.google.com/) and select the same project if it belongs to you. Under **APIs & Services → Library**, find Gmail API and choose Enable if needed. Keep Standard tier. Stop if asked to enable paid billing. No Sheets API, service account or domain delegation.
2. Open **Google Auth Platform → Branding**. If setup is new, choose Get started, enter an app name and your own support and developer contact details. Under **Audience** use External and Testing for personal Gmail. Add your intended account as a test user. Do not publish.
3. In **Data Access**, add only https://www.googleapis.com/auth/gmail.readonly. This [restricted scope](https://developers.google.com/workspace/gmail/api/auth/scopes) allows reading the mailbox broadly. Google does not confine the grant to one label. Parsing message bodies needs more than metadata. No send, write, delete or full mail scope is needed.
4. Under **Clients**, verify the existing **Desktop app**. Only if a replacement is necessary, download JSON and save it as private/gmail-client.json under this project. Keep access restricted to your Windows user. Never paste contents into chat. The [Desktop flow](https://developers.google.com/identity/protocols/oauth2/native-app) uses a random local port at http://127.0.0.1:{port}/ with a trailing slash. No manual Web redirect, localhost:3000 callback or JavaScript origin is required. See [Google's Gmail quickstart](https://developers.google.com/workspace/gmail/api/quickstart/python).
5. In Gmail on the web, create CareerOps, then create JobAlerts nested under it. Manually apply **CareerOps/JobAlerts** only to permitted notifications. Avoid mixed personal threads. Confirm the right to retain job fields. Check each actual sender locally. The connector accepts exact lowercase senders under linkedin.com, indeed.com, jobberman.com and myjobmag.com including their subdomains. An unexpected sending domain needs review. No blanket domain wildcard.
6. In a local Windows terminal run npm.cmd run gmail:setup to create private/gmail-alerts.json. Enter the expected primary Google address and authorized exact senders, then a blank line. Run npm.cmd run gmail:check offline. Existing files require manual editing. Example with the following shape. The placeholder is deliberately invalid. Replace it locally with a confirmed sender. Values are case-sensitive LinkedIn, Indeed, Jobberman or MyJobMag. An optional labelId such as Label_123 must correspond to that exact label. Omit it for name resolution, which lists label IDs and names.

    {"account":"replace@example.invalid","senders":{"replace@example.invalid":"Jobberman"}}

7. **Authorization checkpoint.** With the owner's explicit approval, run npm.cmd run gmail:connect in the project root on Windows. In the Google account chooser select only the intended mailbox and verify the name and read permission. Cancel if anything differs. The flow uses browser consent, PKCE, a random state and a three-minute loopback listener. The connector checks the expected primary address via Google users.getProfile before saving a grant and before listing labels or messages on each read. A successful connect stores a grant and does not validate alert parsing.
8. Only after setup, sender review and specific live authorization, run npm.cmd run gmail:read once. Check aggregate recognized and added counts, source, review state and absence of duplicates without logging messages. Stop on failure. Revoke access via [Google Account connections](https://myaccount.google.com/connections) after the limited test. Never schedule mailbox access as part of discovery.

### Credentials, expiry and remaining risks

There are no Gmail environment variables in this implementation. scripts/discover.mjs uses the existing owner login and local Supabase configuration. OWNER_ID, SUPABASE_URL and SUPABASE_PUBLISHABLE_KEY belong to the local app. OWNER_TOKEN is passed to the worker in memory. Do not add Gmail credentials to browser-visible settings.

The refresh token is protected for the Windows user via DPAPI in private/gmail-refresh.dpapi. Each read exchanges it for an in-memory access token. Access tokens are short-lived. The reader does not renew mid-batch. External Testing grants with Gmail scopes normally expire after seven days and can be revoked earlier. See [Google token expiry](https://developers.google.com/identity/protocols/oauth2). Existing grant files block reconnection. After revocation or invalid_grant, verify the client and intended account, securely archive the obsolete encrypted file outside its active path with owner approval and repeat consent. Do not overwrite a valid grant. The downloaded client remains plaintext on disk.

The reader verifies label name, lists at most 20 message IDs under that label, checks membership, size and sender metadata, then rechecks membership on the full response. It skips large messages and attachment parts, never follows alert URLs and parses bounded plain text and inert HTML cards. Gmail full responses can still contain nested parts. The From header alone cannot authenticate a sender. Require trusted labels and validate authenticated sender evidence before scaling. Only the newest batch is considered, so older alerts can be missed. Known URL patterns and field labels are synthetic-tested, not verified provider templates. Tracking redirects, incomplete cards and unfamiliar formats can produce zero. No raw body is intentionally persisted. A hashed reference and receipt time support provenance. Original date stays unknown. The first authorized read found zero jobs. The revised parser has only synthetic verification. No further mailbox access is authorized.

## Free-service decision table

Published allowances are not guaranteed access. Nigeria availability means explicit country support or evidence of listings as stated. Where card, quota or country details were not documented, treat them as unverified. No signup was used to test them. Personal private use only. A discovery result never grants onward scraping, redistribution, enrichment or training rights.

| Service and evidence | Authentication, free use, card and billing | Nigeria coverage and decision |
|---|---|---|
| [Gmail REST](https://developers.google.com/workspace/gmail/api/reference/quota) | Desktop OAuth. Standard no-cost tier, no paid upgrade needed. Published 1,200,000 quota units per minute per project and 6,000 per user/project. Check actual project limits. | Owner mailbox only. Account availability untested. Use later for authorized labelled alerts. |
| [Sheets](https://developers.google.com/workspace/sheets/api/limits) | OAuth. No extra API charge or paid subscription required. Reads and writes each allow 300/min/project and 60/min/user/project. | No job coverage. Avoid a second profile database and extra scope. |
| [Gemini pricing](https://ai.google.dev/gemini-api/docs/pricing), [regions](https://ai.google.dev/gemini-api/docs/available-regions), [limits](https://ai.google.dev/gemini-api/docs/rate-limits) | API key for eligible free models. Stay unbilled, skip any paid onboarding. Model and project RPM, TPM and daily limits vary. Free content can be used to improve products. | Nigeria listed. No vacancy catalogue. Defer. Never send private facts, CVs, contacts or mail to a free model. |
| [Jooble REST](https://help.jooble.org/en/support/solutions/articles/60001448238-rest-api-documentation), [Nigeria example](https://ng.jooble.org/jdp/6511580209186765973) | Free country-specific key, 100 requests/day, UTC reset. Card and approval conditions unconfirmed. Verify terms for local storage and links. | Nigerian listings exist. Best candidate for a small later key pilot if no billing or payment details are required. Snippets need original checks. |
| [Adzuna terms](https://developer.adzuna.com/docs/terms_of_service) | App ID and key, free evaluation without payment details. Limits shown in account. Personal job search permitted. Separate organizational trial restrictions and written consent requirements. | Nigeria search market unconfirmed. Defer. |
| [JSearch](https://rapidapi.com/letscrape-6bRBa3qguo5/api/jsearch/pricing), [RapidAPI billing](https://docs.rapidapi.com/v2/docs/api-pricing) | Subscription key. Basic 200/month hard request limit, 1,000/hour, potential bandwidth overage beyond 10,240 MB. Freemium card requirement. | Nigeria yield unverified. Exclude under zero-overage policy. |
| [SerpApi](https://serpapi.com/pricing), [Google Jobs](https://serpapi.com/google-jobs-api), [free signup](https://www.serpapi.com/blog/introducing-serpapis-claude-code-plugin/) | Key, ongoing free plan, 250 searches/month and 50/hour, no card advertised. No paid renewal or top-ups. | Nigeria country targeting is possible. Exact jobs inventory and reuse rights untested. Consider only after higher-priority sources. |
| [Google Custom Search](https://developers.google.com/custom-search/v1/overview) | Closed to new customers. Legacy 100 free queries/day until discontinuation on 1 January 2027. | Do not build on it. No general search scraping fallback. |
| [Arbeitnow](https://www.arbeitnow.com/blog/job-board-api) | Public free feed, no key or subscription advertised. Numeric limit and downstream license unconfirmed. | Europe focused. Low priority for Nigeria. |
| [Greenhouse](https://developers.greenhouse.io/job-board.html), [Lever](https://github.com/lever/postings-api), [Ashby](https://developers.ashbyhq.com/docs/public-job-posting-api) | Public board GETs without applicant credentials, card or subscription. Only approved boards. Local six-hour minimum, one page for Greenhouse/Ashby and up to five for Lever. These are local budgets. | Existing Africa and global boards. Preserve original links. Greenhouse first_published can supply evidence. Lever dates unknown here. Ashby last publication alone is insufficient. |
| [Himalayas](https://himalayas.app/api) | Free public access. Optional key offers 60/min and 10,000/day. Lower anonymous limits. Preserve attribution and backlink. | NG country search already works. Audit pagination and verify displayed backlinks before expansion. No key needed yet. |
| [Jobicy](https://jobicy.com/jobs-rss-feed), [Remotive](https://github.com/remotive-com/remote-jobs-api) | Free public reads, no card or wallet needed. Jobicy up to 100/page with cursor. Avoid paid direct ATS links. Remotive recommends at most four reads/day with delayed data. Credit and link to source. | Worldwide leads only after checks. No complete Nigeria coverage. |
| [WWR RSS](https://weworkremotely.com/remote-job-rss-feed), [Teamtailor RSS](https://support.teamtailor.com/en/articles/11171756-rss-feed-how-to-guide), [Paystack](https://careers.paystack.com/jobs), [Remote OK](https://remoteok.com/api) | Reviewed public reads without card/key. Local 6 hours WWR and 12 hours Paystack or Remote OK. Follow attribution and individual terms. Remote OK previously failed. | Nigerian Paystack listings observed. WWR region discrepancies require review. No expansion to arbitrary feeds. |
| [Workable](https://workable.readme.io/reference/jobs) and licensed datasets | SPI needs employer authorization. No appropriate free bulk dataset license established. | Keep Kuda disabled and datasets out until Nigeria rights, quota, cost and provenance are verified. |
| [Local Ollama](https://docs.ollama.com/faq) | Optional local runtime, no hosted API key/card required for local inference. Hardware, energy, model license and context limit apply. Disable cloud features. | No job inventory. Offline option only after install approval and resource review. |

Use deterministic fallback on quota, timeout or refusal. Never switch to a paid endpoint automatically. Recheck documentation and account limits before any pilot.

## 20 December update · worker credentials

The ignored private/.env uses one unquoted NAME=value per line. GEMINI_API_KEY is read by semantic.py. GEMINI_FREE_ONLY=confirmed records owner verification of an unbilled free project. Remove that setting if billing changes. Google controls project billing and the worker cannot verify it. GEMINI_DAILY_LIMIT=3 allows three attempts per rolling 24 hours (range 1–10). GEMINI_INTERVAL_SECONDS=60 sets spacing (minimum 30). A 429 blocks further calls for at least 15 minutes. No retry or provider upgrade. A 25-second HTTP timeout applies. The ignored private/outline.sqlite stores hashes, quota reservations and validated codes. Cache hits require consent too. Review [rate limits](https://ai.google.dev/gemini-api/docs/rate-limits) before any live use.

The installed client from config/client_secret.json was copied to private/gmail-client.json, the existing reader path. This supersedes the earlier missing-file note. No OAuth grant or mailbox read occurred. Originals including config/apis.txt remain ignored. Do not copy values into web environment variables, logs or support messages.

## Explicit discovery providers · 21 December 2026

Set JOOBLE_API_KEY and SERPAPI_API_KEY only in ignored private/.env or in the worker environment. Environment variables take precedence. No web configuration or schema migration is required. Separate 21 December checks verified Jooble Nigeria, SerpApi account access and one Google Jobs Nigeria page. Recheck free quota before future searches. The earlier public pricing estimates do not determine search allowance.

The runner skips both sources in untargeted and scheduled scans. Use the existing local owner stack. Source pauses, cooldowns and the shared page budget still apply. No CV, personal identifier, profile query or application is sent to a provider. Edit the queries array for each provider to configure public search terms across job categories. The UTC-day rotation chooses four Jooble phrases and two SerpApi phrases before pagination. Repeating a scan that day repeats the phrases. See config/sources.json for queries, pages, daily_requests and cooldown_hours.

| Provider | Behavior and limits |
|---|---|
| [Jooble REST](https://help.jooble.org/en/support/solutions/articles/60001448238) | Nigeria regional POST for rotating role queries. Ten results requested per page, four pages per invocation across queries, eight attempts per UTC day locally, six-hour cooldown. Hard ceiling of 100 per day. Only use a Nigerian free key with sufficient remaining allowance. Other clients sharing that key consume the same provider limit. |
| [SerpApi Google Jobs](https://serpapi.com/google-jobs-api) | One Nigerian search with location Nigeria and a separate worldwide remote query without a city filter. Both use gl=ng and hl=en. Two search pages per invocation, six total requests per UTC day including the [free account check](https://serpapi.com/account-api), twelve-hour cooldown. A nonzero or unknown monthly price or missing counters blocks searches. Keep at least one search unused from both plan and total allowance. Other clients may change the balance during a run. |

First pages take priority over pagination. Extra pages require capacity in both budgets. The SQLite counter in ignored private/search-budget.sqlite3 reserves each attempt before sending it. Do not clear the counter or share the same key across independent installations. A page cap can yield a partial scan. HTTP failures, missing configuration and quota errors appear as failed runs with sanitized details. Check Source status on the dashboard after the first attempt.

**Offline checks** from the project root need no provider credentials.

```powershell
.venv\Scripts\python.exe -m pytest -q services/worker/test_search_providers.py
.venv\Scripts\python.exe services/worker/discover.py --help
```

**Live commands for later use only.** Confirm free access, permitted storage and quota before choosing a command. These save listings locally. Do not run them as automated tests. Jooble below makes at most one API request. SerpApi below makes a separate account check plus at most one search. It is not a single-request credential probe. A single page covers only the first query.

```powershell
npm.cmd run discover -- --source jooble --search-pages 1
npm.cmd run discover -- --source serpapi --search-pages 1
```

Omitting the page override permits the configured multi-query run. Inspect Needs verification, the original job links and Listing and source evidence. Jooble update times, relative age labels and search timestamps cannot establish original publication. Unclear remote eligibility remains under review. No job pages are downloaded. Unusable links or missing required employer, title or ID are reported as invalid. Matching IDs keep their query history within a scan. Across providers the existing identity plus canonical URL or substantial identical description rule applies. Different links and shortened descriptions can prevent a safe merge.

## Saving provider results

Open Jooble leads or Google Jobs leads on the dashboard. Both include eligible and review records with the original source links. Google Jobs can include alternate application links under Listing and source evidence. A provider age label describes the time of capture and cannot prove original publication. Verify original dates, work rights, requirements and deadlines before using the links.

For an intentional live import on the local owner stack, run npm.cmd run discover:providers once. It runs Jooble and SerpApi independently and compares results locally. Each honors pauses, cooldowns and budgets. No scheduler is enabled. The default Jooble rotation uses four distinct first pages before pagination. Google Jobs uses one Nigeria and one remote search plus the free quota lookup. Results already received can be saved even if a later request fails. Check Source status before repeating a scan. Do not reset the private request ledger.

## Gmail extraction and employer review, 21 December 2026

Each run examines up to 20 labelled messages and keeps up to 25 distinct links per message. LinkedIn, Indeed, Jobberman and MyJobMag layouts have synthetic tests. Aggregate diagnostics include labelled, approved_sender, oversized, sender_not_approved, no_supported_body, no_valid_listing_or_public_url, repeated_link and messages_with_jobs. A multipart message can count under both text formats. Repeated links within one parsed part are collapsed before counting. No subjects, sender addresses, raw messages or private links belong in diagnostics.

## Discovery follow-up on 21 December 2026

The owner authorized one subsequent labelled batch. LinkedIn ingestion succeeded with 18 distinct links. No additional reads authorized. Keep the grant private and revoke it after testing. Future access requires fresh permission.
