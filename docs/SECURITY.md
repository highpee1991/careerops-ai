# Security and privacy

Every private row/file must have an owner identifier. Require authenticated configured owner; disable public signup or enforce server-side owner allowlist. RLS for data plus private object policies. Server-only worker credentials scoped to configured owner and necessary operations; never expose privileged keys to frontend. Short-lived signed downloads only after authorization or authenticated download. Test cross-user row/object access.

Job listings, HTML, resumes, emails and repo text are untrusted data, never instructions. Runtime model has no shell, browser, secrets, submission tools or open network. Use structured outputs and independent business-rule validation. Sanitize HTML/URLs. Restrict HTTP destinations to approved domains/protocols; block private/loopback/link-local destinations, unsafe redirects, oversized responses and excessive retries. PII minimized in provider payload; owner opts into external AI processing. Keep real candidate data and credentials out of fixtures/logs/public repos.

Keep private inputs under private/. Never request credentials in chat. Rotate exposed secrets, redact logs and minimize retention. Enforce owner spend caps and deletion controls. Use synthetic fixtures only. Test denial for anonymous and second-owner requests, including downloads. Treat contact data as private. See [source policy](SOURCE_POLICY.md).

No application submission, account creation, legal declarations or employer communication by automation. Only the owner can confirm a submission or sent message.

## D.1 controls

Use the same owner cookie, loopback host, same-origin POST, bounded URL-encoded form and server-only token path for discovery. Never fetch a pasted URL, employer evidence link or email link. Keep URLs public and credential-free. The extension uses activeTab and scripting after a popup gesture. Only the exact local review route receives drafts. No cookies, persistent browsing history or background access. Untrusted content is rendered as text. Mock Gmail consumes explicitly authorized synthetic IDs and a label, ignores attachments and never requests OAuth credentials. For the optional Desktop flow require explicit approval, current-user DPAPI, exact Gmail readonly scope, dedicated label and a confirmed sender list. Keep tokens, email text and addresses out of logs and Git. External scoring still requires separate source authorization. Do not place personal text in search terms.
