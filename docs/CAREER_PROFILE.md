# Verified Career Intelligence Profile

Milestone 2 · 20 December 2026 · [Open your profile](http://127.0.0.1:3000/profile)

## Start with one section

The existing local profile has a master CV and 88 proposed facts. There is no need to upload it again. No real claim was changed or approved during implementation.

1. Open **Personal & professional details**. Review each statement against the original. The page suggests sections from headings, context and inferred kind. These groupings do not establish truth. Select **Edit** to correct wording, move a line or link evidence.
2. For a correct claim choose the appropriate experience context and **Confirm fact**. Use name for one name line and contact for at least one contact line before CV export. Keep unrelated experience separate. Headings and uncertain lines can remain unconfirmed.
3. To review several facts, choose the context of each, check **Include in reviewed selection** individually and acknowledge the selection before **Confirm selected**. Only selected visible rows participate. There is no automatic bulk approval. Navigation discards unsaved selections. Each save records a new version, so return to the same section or use **Review remaining** later.
4. **Reject** an inaccurate line. **Other decisions** holds disputed or unsupported assertions. **Reopen** returns a decision to review. Saving a correction always produces an unconfirmed proposal. Previously confirmed dependents can be reopened when linked evidence changes.
5. Search across the profile or filter the current section by status or possible conflicts. Six rows are shown per page. Completion measures decisions, including rejected and held claims. Verified totals are separate. The version history on each line loads ten snapshots at a time.
6. Select **Score eligible jobs locally** after review. An updated profile requires rescoring. Scores use confirmed evidence only. A private keyword comparison may use unconfirmed wording but excludes held and rejected claims. It is a vocabulary diagnostic, never an ATS rating. No eligible job means no compatibility result.

Individual decisions switch to the standard CV layout. The master and archived versions remain intact. Supported untouched layouts retain a separate explicit original-wide confirmation option. It approves every extracted original line and can generate private documents. Use the section workflow for incremental review. Importing a replacement master starts a fresh active fact set, including removal of added entries from the active set. Old versions remain in the database. Never use a tailored packet as a new master.

## Adding evidence

| Section | What to enter |
|---|---|
| Personal & professional details | Name and approved public contact lines. Keep private identifiers out of application wording. |
| Professional summary | One substantiated career statement at a time. Other context is retained for review and excluded from standard CV blocks. |
| Employment history | Role, employer, dates, responsibility or verified outcome as separate statements. Use employment only for actual professional work. |
| Technical skills | Select Add fact, enter the skill in the claim itself, then canonical label, aliases, category and supported proficiency. Associate jobs, projects or evidence below. |
| Projects & portfolio | Record project name, claim, technologies, personal contribution, architecture, implementation, deployment, security, challenges, outcomes and links. |
| Education | Confirm institution, qualification and date only when supported. |
| Certifications & training | Record completed training separately from credentials earned. Use certification or education as appropriate. |
| Leadership & transferable skills | Link each claim to its real setting. Do not turn leadership in one field into tenure in another. |
| Supporting evidence | Identify a GitHub repository, portfolio, article, architecture note, demo, employment or certification source. Add a permitted excerpt and clean public HTTPS URLs, one per line. |
| Career preferences | Save roles, adjacent roles, technical interests, cloud platforms, seniority, employment types, locations, work arrangements, objectives and desired window. Discovery reads this window from the current saved preferences. Default 14 days. Saving creates a new version and can require rescoring. |

Use **Add fact → Save as unconfirmed**. Review the saved claim, details and relationships before confirming. Select related facts with Ctrl or Command. Use the conflict list for mutually incompatible assertions. Reject an incorrect alternative or correct the relationship before confirming. Warnings cover repeated wording, repeated canonical skill names, proficiency discrepancies, multiple names and explicit conflicts. They cannot detect every semantic contradiction.

The optional GitHub preview accepts pasted public repository JSON with private set to false, name and a public github.com repository URL in html_url. It proposes name, link and description note. It never fetches or runs a repository, imports dependency lists as skills or infers authorship. Write your own contribution. Other sources use owner-permitted paste. Do not enter credentials or private signed links.

Choose Theory, Foundational practice, Guided lab, Independent project, Professional, Advanced demonstrated or leave unspecified. Professional requires employment context. Earlier practice levels cannot use employment. Advanced requires a note, link or confirmed reference. This is owner attestation, not third-party verification. Skills mentioned only in notes, aliases, project stacks or preferences do not earn credit. Put an actual supported claim in its own reviewed line. Experience duration requires explicit employment evidence.

## Data and portability

Migration 20261220001700_profile_review.sql adds preferences JSONB and a parent check to the existing profile_versions chain. The current_profile view keeps owner-scoped access. There is no duplicate candidate table or rewritten master. Existing IDs, text, source line and prior master reference remain. Added rows receive UUIDs and use line zero. Claim metadata, decisions, modification and review times are stored with the snapshot. A stale write requires reload. The existing limit is 300 total facts. The latest version is the active source. A second browser may still display an old version until refreshed.

**Download private JSON** retrieves the current owner snapshot including personal information, claims of all statuses, source references and preferences. It excludes session tokens, master storage path, raw CV bytes and owner ID. Store it privately. It is neither anonymized nor a second authority. Per-fact history is accessible separately. There is no automatic restore from export.

Scoring, search-term generation and packet assembly use confirmed claim text with context gates. Standard templates use supported contexts only. Changed claims do not rewrite previously exported files. Review any prior document again before use. No recruiter outreach, external model or Gmail connection is part of this milestone.

See [manual checks](MANUAL_ACCEPTANCE_TESTS.md) and [inventory](FEATURE_INVENTORY.md).

## 20 December update · organized review

Open [/profile](http://127.0.0.1:3000/profile). Local organization starts automatically for an existing master. Check the source lines and contexts inside each section. Several original lines can form one sentence. Labels and exact duplicate source wording are suppressed in this view. The raw editor and original remain available. Check the full source for missed headings or separate roles that used identical wording.

Optional Gemini grouping displays the complete outgoing category outline. Review it, confirm unbilled free quota and sharing, then select Group with Gemini. The result identifies local rules, live output or cache. Gemini can suggest adjacent relationships and classify ambiguous supporting evidence. It cannot supply claim text or validate proficiency. Owner preferences and levels remain explicit in the editor.

Choose Edit or dispute, then Edit on the source entry to correct wording. Changes reopen the assertion and can invalidate dependent approvals. Resolve unspecified contexts and confirm either a reviewed section or all remaining reviewed claims. Held evidence stays separate. Only the first source ID remains active after a merge. The remaining IDs, lines and wording are retained in details.fragments and earlier versions. Use the evidence editor for advanced level justification and employment contributions. Save preferences separately. Re-score after saving. Keyword overlap remains an exploratory view and includes draft wording. Scored matches and document evidence require confirmation.
