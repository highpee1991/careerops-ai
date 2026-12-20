# Verified Career Intelligence Profile

## What to do with your current draft

Open [Career profile](http://127.0.0.1:3000/profile). The audit found one stored CV, 88 proposed facts and zero verified facts. This means a review has not been recorded on this version. It says nothing about your abilities. No CV text was needed for this audit.

1. Expand **Optional manual review · switches to the standard template**. Review a small group of lines. Leave headings, incomplete lines, errors and unsupported claims unchecked. Only select a line when its entire wording is accurate.
2. Choose a context for each checked line. Use employment for paid professional duties, project for independent work and lab for exercises. The other choices are name, contact, education, certification, skills and other. Use exactly one name line and at least one contact line for document export. A skill list alone does not establish professional tenure.
3. Choose **Save confirmed facts**. Check the version and badges. Each save creates a new version and treats unchecked lines as unverified on that version. Keep earlier confirmations checked if they remain accurate. Manual review selects the standard CV template and clears original layout metadata on the new version.
4. When satisfied, choose **Score eligible jobs locally**. If there are no eligible jobs, there will be no compatibility score to display. Local scoring may generate private CV pairs for qualifying matches. Nothing is sent.

For a genuinely new master, upload a text-based PDF, DOCX or TXT up to 1 MiB with **Upload and compare jobs**. Scanned and encrypted PDFs are unsupported. This creates a fresh draft and preserves earlier versions. It is not an incremental merge. Do not upload a previously tailored application as the master. If evidence is missing, retain it privately until it can be reviewed. The current UI cannot append a repository or edit an individual extracted assertion. A corrected original can be uploaded and reviewed afresh.

The optional whole-original confirmation on supported layouts marks every extracted line verified and can start scoring. Avoid that shortcut during evidence review. No fact was confirmed by this audit.

## Existing authority and limitations

Supabase profile_versions stores owner, master reference, digest, parent, facts and creation time. current_profile resolves the latest version. career.py stores an ID, source line, text, inferred kind, context, verified boolean and possible style/links. The master is private. Categories include role, skill, date, metric, project, education, certificate, link and statement. These are proposed line classifications. A link does not prove authorship.

intelligence.py uses confirmed terms to supplement discovery queries. matching.py uses verified evidence with context restrictions. packets.py selects approved evidence against the profile and job. The current role gate uses listing rules. keywords.py and private paste comparison include unconfirmed non-identity text. Treat these as draft diagnostics only. New profile versions can supersede earlier confirmations. No independent authority exists in Sheets, AI output or generated documents.

## Next milestone design, pending approval

Extend existing owner-scoped versioning. Keep import proposals distinct from the last confirmed set. Record stable fact ID, revision, subject, exact claim, kind, dates and precision, context, proficiency if explicitly supported, source ID and locator, evidence excerpt/hash, owner decision and timestamp, parent, change reason and superseded reference. Support several evidence items per fact and many claims per source. Record contradictions and revocations. Never manufacture missing dates, seniority, duration or skill proficiency.

| Area | Evidence to review |
|---|---|
| Personal and professional identity | Owner-confirmed name, preferred public channels, professional summary and location, separately controlled for export |
| Employment | Employer, role, dates, responsibilities, verified results with units and scope, leadership and transferable skills |
| Skills and experience | Distinct commercial, independent project, laboratory and theoretical contexts, explicit proficiency, recency and evidence for each |
| Education and development | Qualification, institution, certification, issuer, training, dates and expiry where evidenced |
| Portfolio | Owner-approved GitHub repository and commit or file, portfolio project, blog URL, contribution, authorship and exact supporting passage |
| Preferences | Separate versioned choices for locations, eligibility, work arrangements, job categories, seniority and search window. Preferences never substantiate capabilities |

Start new claims as unconfirmed. Allow explicit owner confirmation, disputed status for conflicts and unsupported status for missing evidence. Preserve a reason and immutable history when a decision changes. Never promote a claim on import or model suggestion. Keep references private. Use pasted evidence or authorized file uploads before any remote connector. Never request repository passwords.

Use one selected confirmed snapshot for query expansion, fit and role analysis, CVs, letters, future outreach and gap analysis. Rebuild each packet from the snapshot and original master, never a previous packet. Trace each claim to evidence IDs. Invalidate affected matches and drafts when facts change. An unverified requirement is a gap, not proof that a candidate lacks a skill.

Offer an owner-only JSON download with schema version, exported time, profile version, source references, facts, evidence relationships, decisions and preferences. Exclude secrets and private storage credentials. Redact identity by default for sharing. Export is a portable snapshot. Any later import must present proposals and reconcile conflicts before changing the authority. No export exists today.

Acceptance requires source-linked partial review, rejected or disputed claims excluded throughout, version rollback via a new revision, safe export and two independent packets with no inherited wording. See [manual checks](MANUAL_ACCEPTANCE_TESTS.md).
