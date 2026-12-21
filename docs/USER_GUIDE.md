# Using CareerOps locally

See the [dashboard, application tracker and extension guide](APPLICATION_TRACKING.md) for filters, manual submission confirmation, reminder dates and supported capture pages.

**Start here.** Open [Career profile](http://127.0.0.1:3000/profile) and open **Personal & professional details**. Your current CV is already stored. Follow [the profile guide](CAREER_PROFILE.md) at your own pace. No external API key is needed. Use Edit to correct a claim or Add fact for a new one. Choose a context and explicitly confirm only accurate wording. Save as unconfirmed never grants approval. Use Download private JSON for a sensitive local snapshot.

## Everyday use

- Open [CareerOps](http://127.0.0.1:3000/). If prompted, sign in with your local demo owner credentials from private/demo-owner.json. Keep these on your computer. This login is separate from Google.
- On the dashboard read **All leads** and the verification reasons. Active uses the original publication time and defaults to 14 rolling days. Change window opens Career preferences with 1, 3, 7, 14, 21 and 30 days available. Saving preferences creates a profile version and may require rescoring. Outside window does not mean closed. Older saved listings can still carry previous role or location decisions. Today's eligible count, new discoveries, keyword overlap and verified compatibility are different measures. Expand filters for role, employer, location, source and date. Check the source link and restrictions before acting.
- Open [Discovery](http://127.0.0.1:3000/discovery#capture). In **Save a permitted job**, supply a public HTTPS job link without tracking, title, employer, location, work arrangement, permitted description and original publication evidence. Include a time zone when known. Leave uncertain dates blank. Save and inspect the receipt. Pasting a URL alone cannot retrieve the listing yet.
- Use the watchlist to search employers, review evidence and pause sources. A new name or careers URL does not approve automation. Test one page only when due. A failed source does not prove a vacancy closed.
- For a confirmed profile and eligible job run local scoring. Open **Application packet & history**, inspect strengths, gaps and required evidence, then build and review a draft. Approve only accurate wording. Download the private CV as PDF and DOCX. The cover letter is a draft in the packet. Check the actual employer destination and submit yourself. Record status manually. Confirm Applied only after you personally submitted.
- If there is no eligible role, the preparation link may be unavailable. No hiring-contact search or outreach generator is available today.

## Optional Chrome installation

1. Leave the local app running and sign in at http://127.0.0.1:3000 in Chrome.
2. Enter chrome://extensions in the address bar. Enable Developer mode, choose **Load unpacked** and select the extension folder inside the careerops-ai project. Select the folder containing manifest.json, not the project root. Pin **Save to CareerOps** from the puzzle menu. For Edge use edge://extensions.
3. Open a public listing you may capture. Click the extension. Supported Paystack and Greenhouse job paths prefill a clean URL. Paystack also sets employer. A supported Unlimit Lever job presents a separate **Read this public Unlimit posting** button for visible text. It may miss fields. Other sites require permitted manual paste. No LinkedIn page extraction.
4. Paste permitted visible details or one JobPosting JSON excerpt, review every field, then select **Review in CareerOps**. Keep the popup open until the local tab is activated. Check and correct the local draft. Nothing is submitted until you confirm the local save.
5. If transfer fails, sign in again at the exact loopback address, reload the extension and reopen the job tab. Use [the same form directly](http://127.0.0.1:3000/discovery#capture) if needed. Avoid sensitive URLs and never capture an application form.

The Edge synthetic transfer passed previously. Chrome's automated unpacked load failed. Manual toolbar use and full live extraction remain to be verified. The app works without the extension. Gmail is also optional. See [integration setup](INTEGRATION_SETUP.md) only when ready.

## Duty-based discovery · 21 December 2026

Search phrases guide retrieval. New automated and manually captured opportunities are assessed locally without a title allowlist. Both categories require duties supported by approved evidence. Direct fit requires employment evidence for a core operational duty. Adjacent / pathway explains how a matching duty could build on transferable experience. Project work, skills and labs never establish professional tenure. Version changes suppress stale fit explanations. Compatibility, geography, work authorization and publication confidence remain separate. No internal transfer or progression is assumed.
On the dashboard open Direct fit or Adjacent / pathway to see eligible listings for the current profile. Read the duty excerpts, approved evidence contexts and gaps. Open Needs Verification for uncertain requirements, timing or location. All leads sorts by publication time with unknown dates last. Older unassessed records can still appear there.

## Saving provider results

Open Jooble leads or Google Jobs leads on the dashboard. Both include eligible and review records with the original source links. Google Jobs can include alternate application links under Listing and source evidence. A provider age label describes the time of capture and cannot prove original publication. Verify original dates, work rights, requirements and deadlines before using the links.

For an intentional live import on the local owner stack, run npm.cmd run discover:providers once. It runs Jooble and SerpApi independently and compares results locally. Each honors pauses, cooldowns and budgets. No scheduler is enabled. The default Jooble rotation uses four distinct first pages before pagination. Google Jobs uses one Nigeria and one remote search plus the free quota lookup. Results already received can be saved even if a later request fails. Check Source status before repeating a scan. Do not reset the private request ledger.

## Discovery review on 21 December 2026

On the dashboard select Application forms, Forms without verified dates or Reviewed leads. Check both Applications and Freshness. A visible form can belong to an old job. Advertised means a listing was observed without a confirmed form. Recheck means the observation is over seven days old. Follow the evidence link and confirm requirements, geography and deadline before applying manually.

## Gmail extraction and employer review, 21 December 2026

Gmail alerts lists recognized leads from approved senders. A single digest can contain multiple listings. CareerOps needs an identifiable title, company, location and direct job link. It ignores redirect-only notices and does not follow links. A message received today cannot establish publication. Check employer evidence before taking action. The labelled import is manual and requires explicit permission.
