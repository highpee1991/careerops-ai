# Job dashboard and application tracker

Open [Jobs](http://127.0.0.1:3000/) and [Applications](http://127.0.0.1:3000/?tab=applications) in the local owner workspace. Use Import & sources to add a listing, or Career profile to review evidence and run scoring.

## Find a role

- Jobs found counts all distinct vacancies first added within the last 168 hours, including ones now excluded. Publication freshness still uses the separate rolling setting. The count opens Recently added.
- Suggested results show eligible and review jobs. With a listed location, Suggested includes saved records across decisions so exclusions are visible. Use Active to narrow to eligible jobs. More filters supports employer, role and publication constraints.
- Newest added uses first import time. Highest match sorts current evidence scores high to low, then unscored listings, with newest first on ties. Keyword coverage is separate.
- Countries use explicit listing text and selected Nigerian city names. Other locations includes unclear locations. Remote uses the existing work mode. A remote worksite does not establish work rights. Check the decision and the employer’s restrictions. Internships and excluded jobs never become eligible through filtering.

## Track an application

1. Choose Track application on a job. Record Saved or Preparing to start tracking it. Importing a listing alone does not create an application.
2. Use the existing packet review process before choosing Ready to apply. Open the employer link and submit manually. To record Applied, explicitly confirm you submitted it yourself. No button submits to an employer.
3. In Applications, use Update status for a reply, interview, offer, rejection, withdrawal or archive. View status history shows notes and Lagos timestamps.
4. Choose a follow-up date and Set reminder. There is no default. A reminder is due on that Lagos calendar date and overdue from the next day. Use Mark complete or Reschedule. Follow-up due is a date-based label alongside your current status. A new status retires the previous reminder. Rejected, withdrawn and archived jobs have no active reminders. Nothing sends mail or LinkedIn messages.

One current record per job determines the dashboard. Submitted counts distinct jobs with any confirmed Applied event, including archived jobs. Waiting means the latest status is Applied. Positive responses combine current positive replies, interviews and offers. Interviews and offers are subsets. Rejected and withdrawn counts use current status. These totals overlap with historical submissions and reminders. Do not sum the cards. Marking an interview or offer alone never asserts submission.

## Extension

Reload the unpacked extension from the extension directory after changes and refresh any existing review tab. Sign in at 127.0.0.1:3000. Open a public job page and the popup. Review the cleaned HTTPS URL. Tracking parameters and fragments are removed. Only id, jobId, job_id, jk, gh_jid, job, vjk and requisitionId parameters with simple identifier values are retained. Check manually if a link needs other public parameters. Never paste private links.

- Visible text extraction requires a separate click and is limited to https://jobs.lever.co/unlimit/<lowercase UUID> with an optional trailing slash. The employer comes from the board. The adapter checks the page again after navigation, reads visible headline, category location, workplace type and public description sections. It accepts one unambiguous ISO date or timestamp explicitly labelled Originally posted, First published, Date posted or Posted on in posting date elements. The page may omit these fields. Review the date and leave it blank if unverified.
- Paystack careers job paths and numeric Greenhouse job pages retain the public path for manual entry. Paystack also supplies its board name. All other sites use manual entry with a cleaned URL where safe. No other page text adapter, hidden metadata, network scraping, credentials or cookies are used.
- Optionally paste a permitted JobPosting JSON excerpt. Correct missing fields and choose Review in CareerOps. Confirm the final save in the local import form. The existing route checks duplicates, dates and eligibility. Opening a draft does not save it.

## Verification

Apply migration 02100 after 02000. Run npm.cmd test, npm.cmd run lint, npm.cmd run typecheck and npm.cmd run build. Run supabase/tests/tracker.sql on a migrated synthetic owner stack. It rolls back. On Windows, use node scripts/organized-browser.mjs --tracker with the local Supabase CLI on PATH and the provisioned isolated Phase D.1 profile and credentials. The browser test creates synthetic records only on port 55321. The separate node scripts/browser-extension.mjs check requires port 3000 free for a synthetic receiver.
