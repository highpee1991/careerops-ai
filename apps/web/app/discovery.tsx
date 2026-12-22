import Compare from "./compare";
import { api } from "./data";
import { EventForm, stages } from "./tracker";

type Origin = {
	source: string;
	url: string;
	location: string;
	posted: string | number | null;
	updated: string | null;
	restrictions: string;
};

import { Explanation, type Match } from "./match";

type Opportunity = {
	why: string;
	profile_id: string | null;
	category: "Direct fit" | "Adjacent / pathway" | null;
	evidence: { capability: string; contexts: string[]; duty: string }[];
	risks: string[];
	unmatched: string[];
	location: string;
};

function OpportunityEvidence({
	fit,
	profile,
}: {
	fit?: Opportunity;
	profile: string | null;
}) {
	if (!fit || !profile || fit.profile_id !== profile)
		return (
			<p>Fit has not been assessed against the current approved evidence.</p>
		);
	return (
		<section className="my-3 rounded-xl border border-slate-200 p-4">
			<strong>{fit.category ?? "No confirmed fit"}</strong>
			{fit.why && <p>{fit.why}</p>}
			<ul>
				{fit.evidence.map((e) => (
					<li key={e.capability}>
						<b>{e.capability}</b> · approved {e.contexts.join(", ")} evidence
						<blockquote>“{e.duty}”</blockquote>
					</li>
				))}
			</ul>
			<p>
				Location ·{" "}
				{fit.location === "Eligible"
					? "Listing permits Nigeria. Personal work authorization is unverified."
					: fit.location}
			</p>
			{fit.unmatched.length > 0 && (
				<p>No approved evidence found for {fit.unmatched.join(", ")}.</p>
			)}
			{fit.risks.map((r) => (
				<p key={r} className="text-amber-900">
					{r}
				</p>
			))}
		</section>
	);
}

type Row = Match & {
	match_score: Match["score"];
	match_report: Match["report"];
	match_rubric: Match["rubric"];
	editable: boolean;
	application: keyof typeof stages | "untracked";
	availability: string;
	freshness: string;
	checked_at: string | null;
	evidence_url: string | null;
	employer_date: string | null;
	id: string;
	coverage: number | null;
	present: string[] | null;
	missing: string[] | null;
	today: boolean;
	first_seen_at: string;
	earliest: string | null;
	latest: string | null;
	decision: string;
	sources: Origin[];
	current_data: {
		url: string;
		salary?: string;
		employment?: string;
		arrangement?: string;
		capture_source?: string;
		opportunity?: Opportunity;
		title: string;
		company: string;
		location: string;
		description: string;
		provider_details?: {
			partial: boolean;
			source: string;
			snippet: string;
			posted_label?: string;
			apply_options?: { title: string; link: string }[];
		};
		remote: boolean;
	};
};
type Health = {
	state: string;
	retry_at: string | null;
	source: string;
	outcome: string;
	started_at: string;
	scanned: number;
	retained: number;
	invalid: number;
	detail: string;
};
const labels: Record<string, string> = {
	remoteok: "Remote OK",
	wwr: "We Work Remotely",
	himalayas: "Himalayas",
	jooble: "Jooble Nigeria",
	gmail: "Gmail job alerts",
	serpapi: "Google Jobs via SerpApi",
	jobicy: "Jobicy",
	remotive: "Remotive",
	manual: "Manual import",
};
const fields = [
	"providers",
	"employer",
	"title",
	"category",
	"location",
	"mode",
	"experience",
	"application",
];
const decisions = [
	"Eligible",
	"Expired",
	"Verify date",
	"Verify fit",
	"Verify restrictions",
	"Verify location",
	"Internship",
	"Incompatible location",
	"Closed",
	"Outside scope",
];
const views: Record<string, string> = {
	"All saved listings": "",
	"Recently added": "",
	...Object.fromEntries(
		decisions.map((d) => [d, `decision=eq.${encodeURIComponent(d)}`]),
	),
	"My imports": "imported=eq.true",
	"All leads":
		"or=(decision.eq.Eligible,decision.like.Verify*,imported.eq.true)",
	"Application forms": "availability=eq.Form%20visible",
	"Forms without verified dates":
		"availability=eq.Form%20visible&freshness=in.(Date%20unknown,Date%20uncertain,Conflicting%20dates)",
	"Reviewed leads": "checked_at=not.is.null",
	"Gmail alerts": "providers=ilike.*gmail*",
	"Jooble leads":
		"providers=ilike.*jooble*&or=(decision.eq.Eligible,decision.like.Verify*)",
	"Google Jobs leads":
		"providers=ilike.*serpapi*&or=(decision.eq.Eligible,decision.like.Verify*)",
	"Direct fit":
		"decision=eq.Eligible&current_data->opportunity->>category=eq.Direct%20fit",
	"Adjacent / pathway":
		"decision=eq.Eligible&current_data->opportunity->>category=eq.Adjacent%20%2F%20pathway",
	"70%+ keywords": "coverage=gte.70",
	Active: "decision=eq.Eligible",
	Today: "today=eq.true&decision=eq.Eligible",
	"Earlier active": "today=eq.false&decision=eq.Eligible",
	"Needs Verification": "decision=like.Verify*",
	Excluded:
		"decision=not.in.(Eligible,Verify%20location,Verify%20restrictions,Verify%20date,Verify%20fit)",
};
const date = (v: string) =>
	new Date(v).toLocaleString("en-GB", {
		dateStyle: "medium",
		timeStyle: "short",
		timeZone: "Africa/Lagos",
	});
function safe(url: string) {
	try {
		const p = new URL(url);
		return (
			p.protocol === "https:" &&
			!p.username &&
			!p.password &&
			/^[a-z0-9.-]+\.[a-z]{2,}$/.test(p.hostname)
		);
	} catch {
		return false;
	}
}
export default async function Discovery({
	token,
	params,
}: {
	token: string;
	params: Record<string, string | undefined>;
}) {
	const view =
		params.view && Object.hasOwn(views, params.view)
			? params.view
			: params.country
				? "All saved listings"
				: "All leads";
	const job =
		typeof params.job === "string" && /^[a-f0-9-]{36}$/.test(params.job)
			? params.job
			: null;
	const page = Math.min(
		10000,
		Math.max(1, Number.parseInt(params.page || "1", 10) || 1),
	);
	const filters = new URLSearchParams();
	const keep = new URLSearchParams();
	for (const f of [...fields, "score", "since"]) {
		const v = params[f];
		if (typeof v !== "string" || !v || v.length > 100) continue;
		if (f === "score") {
			if (!/^([0-9]{1,2}|100)$/.test(v)) continue;
			filters.set("match_score", `gte.${v}`);
		} else if (f === "since") {
			if (!/^\d{4}-\d{2}-\d{2}$/.test(v) || Number.isNaN(Date.parse(v)))
				continue;
			filters.set("earliest", `gte.${v}T00:00:00+01:00`);
		} else filters.set(f, `ilike.*${v.replace(/[^a-zA-Z0-9 .+-]/g, "")}*`);
		keep.set(f, v);
	}
	const country =
		typeof params.country === "string" &&
		["ng", "uk", "us", "other", "remote"].includes(params.country)
			? params.country
			: "";
	if (country) {
		keep.set("country", country);
		if (country === "remote") filters.set("mode", "eq.Remote");
		else
			filters.set(
				"countries",
				country === "other" ? "eq.{}" : `cs.{${country}}`,
			);
	}
	const order =
		params.sort !== "new"
			? "match_score.desc.nullslast,first_seen_at.desc,id"
			: "first_seen_at.desc,id";
	if (params.sort === "new") keep.set("sort", "new");
	if (view === "Recently added")
		filters.set(
			"first_seen_at",
			`gte.${new Date(Date.now() - 168 * 3600000).toISOString()}`,
		);
	const href = (key: string, num = 1) =>
		`/?view=${encodeURIComponent(key)}&page=${num}&${keep}`;
	let cohort: { new_open: number; new_review: number },
		rows: Row[],
		health: Health[],
		yields: {
			source: string;
			eligible: number;
			relevant: number;
			total: number;
			strong: number;
		}[],
		counts: {
			total: number;
			active: number;
			strong: number;
			review: number;
			promising: number;
			dates: number;
			geography: number;
			today: number;
			previous: number;
			high_fit: number;
			scored: number;
			expired: number;
			publication_days: number;
			excluded: number;
			boards: number;
			registry: number;
		};
	let profileId: string | null = null;
	try {
		const current = await api(
			"/rest/v1/current_profile?select=id&limit=1",
			token,
		);
		if (current.ok) profileId = (await current.json())[0]?.id ?? null;
		if (view === "Direct fit" || view === "Adjacent / pathway")
			filters.set(
				"current_data->opportunity->>profile_id",
				`eq.${profileId ?? "none"}`,
			);
		const [jobs, runs, stats, performance, daily] = await Promise.all([
			api(
				`/rest/v1/personal_jobs?${job ? `id=eq.${job}` : views[view]}&${filters}&order=${order}&limit=11&offset=${(page - 1) * 10}`,
				token,
			),
			api("/rest/v1/discovery_health?order=source", token),
			api("/rest/v1/search_counts", token),
			api("/rest/v1/source_yield", token),
			api("/rest/v1/discovery_cohorts", token),
		]);
		if (!daily.ok || !performance.ok || !jobs.ok || !runs.ok || !stats.ok)
			throw Error();
		[cohort] = await daily.json();
		rows = (await jobs.json()).map((r: Row) => ({
			...r,
			score: r.match_score,
			rubric: r.match_rubric,
			report: r.match_report,
		}));
		health = await runs.json();
		yields = await performance.json();
		[counts] = await stats.json();
	} catch {
		return (
			<p role="alert">
				Discovery unavailable. Verify local migrations and connection.
			</p>
		);
	}
	return (
		<div className="discovery">
			<div className="flex flex-wrap justify-between items-center">
				<h2 id="jobs">Job discovery</h2>
				{job && rows[0] && (
					<article role="status">
						<h2>
							{params.saved === "duplicate"
								? "Duplicate / already saved"
								: params.saved === "updated"
									? "Updated"
									: "Saved"}{" "}
							/{" "}
							{rows[0].decision.startsWith("Verify")
								? "Needs verification"
								: rows[0].decision === "Eligible"
									? "Eligible"
									: "Ineligible"}
						</h2>
						<p>
							{rows[0].decision === "Expired"
								? "Outside window"
								: rows[0].decision}{" "}
							/{" "}
							{rows[0].score == null
								? "Not enough evidence"
								: `Score ${rows[0].score}`}
						</p>
						<a href="/profile">Review facts and run scoring</a> /{" "}
						<a href="/">All leads</a>
					</article>
				)}
			</div>
			<p>
				{counts.active} eligible · {counts.review} need review · {counts.total}{" "}
				found overall
			</p>
			<form
				method="post"
				action="/discovery/action"
				className="flex items-center gap-3 flex-wrap"
			>
				<input type="hidden" name="operation" value="rank_jobs" />
				<button type="submit">Refresh local matches</button>
				<a href="/discovery#capture">Add job</a>
			</form>
			{params.ranked && (
				<p role="status">
					{params.ranked} scored / {params.pending} without enough evidence /{" "}
					{params.failed} failed
				</p>
			)}
			<p>
				Scores compare requirements with approved evidence. They do not predict
				hiring probability or confirm eligibility.
			</p>
			<form className="toolbar" action="/#jobs">
				<label>
					Listed location
					<select name="country" defaultValue={country}>
						<option value="">All locations</option>
						<option value="ng">Nigeria</option>
						<option value="uk">United Kingdom</option>
						<option value="us">United States</option>
						<option value="other">Other locations</option>
						<option value="remote">Remote</option>
					</select>
				</label>
				<label>
					Sort jobs
					<select name="sort" defaultValue={keep.get("sort") || "match"}>
						<option value="new">Newest added</option>
						<option value="match">Highest match</option>
					</select>
				</label>
				<label>
					Results
					<select name="view" defaultValue={params.view ? view : ""}>
						<option value="">Suggested results</option>
						{Object.keys(views).map((k) => (
							<option key={k} value={k}>
								{k === "All leads" ? "Imports, eligible & review" : k}
							</option>
						))}
					</select>
				</label>
				<button type="submit">Show jobs</button>
				<a href="/#jobs">Reset</a>
			</form>
			<p>
				Suggested results show eligible and review jobs, or all records when a
				location is selected. Location is as listed. Remote work does not
				guarantee hiring eligibility. Highest match uses verified scores, with
				unscored jobs last.
			</p>
			<details>
				<summary>Discovery totals and keyword comparison</summary>
				<article className="my-4">
					<h2>
						{counts.active} eligible · {counts.review} need verification
					</h2>
					<p>
						{counts.publication_days ? (
							<>
								Original publication within the last {counts.publication_days}{" "}
								{counts.publication_days === 1 ? "day" : "days"} ·{" "}
								<a href="/profile?section=preferences#review">Change window</a>
							</>
						) : (
							"Legacy window active. Apply discovery migration 01800 to enable the publication setting."
						)}
					</p>
					<p>
						{counts.today} eligible first seen today / {counts.previous} earlier
						active / {counts.scored} scored / {counts.high_fit} scored 70+.
					</p>
					<p>
						{counts.dates} date checks / {counts.geography} geography checks /{" "}
						{counts.review - counts.dates - counts.geography} fit checks /{" "}
						{counts.excluded} excluded / {counts.expired} outside the window.
					</p>
					<p>
						{counts.boards} enabled boards across {counts.registry} employers.{" "}
						{health.filter((h) => h.state === "Failed").length} failed /{" "}
						{health.filter((h) => h.state === "Partial").length} partial /{" "}
						{
							health.filter(
								(h) =>
									!["Paused", "Disabled"].includes(h.state) &&
									h.retry_at &&
									Date.parse(h.retry_at) > Date.now(),
							).length
						}{" "}
						cooling down.
					</p>
					<p>
						{cohort.new_open} first seen today excluding older and closed
						listings, including {cohort.new_review} awaiting review.
					</p>
					<p>
						Of {counts.total} saved listings, {counts.strong} eligible and{" "}
						{counts.promising} unverified roles share at least 70% of detected
						job keywords with your CV.
					</p>
					<p>
						Coverage counts distinct terms from a fixed vocabulary. It includes
						optional skills and does not measure experience, eligibility or ATS
						success.
					</p>
					<Compare />
				</article>
			</details>
			<details>
				<summary>More filters</summary>
				<form>
					<input type="hidden" name="view" value={view} />
					<input type="hidden" name="country" value={country} />
					<input
						type="hidden"
						name="sort"
						value={keep.get("sort") || "match"}
					/>
					<div className="grid gap-3 sm:grid-cols-2">
						{[...fields, "score", "since"].map((f) => (
							<label key={f}>
								{f === "providers"
									? "Source"
									: f === "score"
										? "Minimum score"
										: f === "since"
											? "Published since (Lagos)"
											: f === "mode"
												? "Work mode"
												: f[0].toUpperCase() + f.slice(1)}
								<input
									name={f}
									defaultValue={keep.get(f) ?? ""}
									type={
										f === "since" ? "date" : f === "score" ? "number" : "text"
									}
									maxLength={100}
								/>
							</label>
						))}
					</div>
					<button className="mt-3 mr-4" type="submit">
						Apply filters
					</button>
					<a href="/">Clear</a>
				</form>
			</details>
			<details>
				<summary>Source status · {health.length} feeds and boards</summary>
				<p>
					Workable awaits policy verification. Gmail requires local credentials
					and explicit authorization. Neither runs on schedule.
				</p>
				<p>
					Yield uses all unique saved jobs per source. Shared jobs can appear
					under multiple sources.
				</p>
				<div className="grid gap-3 mt-6 sm:grid-cols-2 lg:grid-cols-4">
					{health.map((h) => (
						<div
							key={h.source}
							className="bg-white border border-slate-200 rounded-xl p-4"
						>
							<strong>{labels[h.source] ?? h.source}</strong>
							<div
								className={
									h.state === "Operational"
										? "text-emerald-800"
										: "text-amber-800"
								}
							>
								{h.state} {h.detail && `· ${h.detail}`}
							</div>
							{["success", "partial"].includes(h.outcome) && (
								<p>
									{h.retained} retained / {h.scanned} scanned
								</p>
							)}
							{h.invalid > 0 && <p>{h.invalid} invalid</p>}
							{yields
								.filter((y) => y.source === h.source)
								.map((y) => (
									<p key={y.source}>
										{y.eligible} eligible / {y.total} unique saved (
										{((100 * y.eligible) / y.total).toFixed(1)}%) / {y.strong}{" "}
										scored 70+ / {y.relevant} relevant including historical
										listings
									</p>
								))}
							{h.retry_at && Date.parse(h.retry_at) > Date.now() && (
								<p>Cooling down until {date(h.retry_at)}</p>
							)}
							{h.started_at && <small>{date(h.started_at)}</small>}
						</div>
					))}
				</div>
			</details>
			<nav aria-label="Quick filters" className="toolbar">
				{[
					"All leads",
					"Active",
					"Needs Verification",
					"Application forms",
					"Gmail alerts",
				].map((key) => (
					<a
						key={key}
						aria-current={view === key ? "page" : undefined}
						href={href(key)}
					>
						{key}
					</a>
				))}
			</nav>
			{view === "Gmail alerts" && (
				<p>
					Only manually imported alerts appear here. Verify each original
					posting date and application route. Email receipt time cannot prove
					freshness.
				</p>
			)}
			{[
				"Application forms",
				"Forms without verified dates",
				"Reviewed leads",
			].includes(view) && (
				<p>
					Form visible means the application form was present when checked.
					Confirm it is still accepting applications. Publication age and
					profile fit are assessed separately.
				</p>
			)}
			{(view === "Jooble leads" || view === "Google Jobs leads") && (
				<p>
					These leads include unverified jobs. Open the listing to check the
					original date, location restrictions and application deadline.
				</p>
			)}
			{!rows.length && (
				<p>
					{health.length
						? "No jobs match these filters. Try All saved listings or reset the location."
						: "No jobs in this view. Reset the filters or import a job."}
				</p>
			)}
			{rows.slice(0, 10).map((row) => {
				const j = row.current_data;
				const hidden =
					["Expired", "Closed"].includes(row.decision) &&
					row.sources.some((s) => s.source === "himalayas");
				return (
					<article key={row.id} className="mb-4">
						<div className="flex flex-wrap justify-between gap-2">
							<small>{hidden ? "Himalayas" : j.company}</small>
							<small>
								{row.decision === "Expired" ? "Outside window" : row.decision}
								{row.today ? " · First seen today" : ""}
							</small>
						</div>
						{!hidden && (
							<>
								<h2>{j.title}</h2>
								<p>
									{row.score == null
										? "Not enough evidence"
										: `Verified match · ${row.score}/100`}
								</p>
								<div className="flex flex-wrap gap-4">
									{safe(j.url) && (
										<a href={j.url} target="_blank" rel="noreferrer">
											Open original listing
										</a>
									)}
									{row.editable && (
										<a href={`/discovery?edit=${row.id}#capture`}>
											Edit imported details
										</a>
									)}
									<a href={`/packet/${row.id}#history`}>Track application</a>
								</div>
								<p>
									{[j.arrangement, j.employment, j.salary, j.capture_source]
										.filter(Boolean)
										.join(" / ")}
								</p>
								<details>
									<summary>Review match</summary>
									<Explanation row={row} />
								</details>
								<details>
									<summary>
										{row.application === "untracked"
											? "Save or update status"
											: `${stages[row.application]?.[0]} / Update status`}
									</summary>
									<EventForm
										id={row.id}
										status={
											row.application === "untracked"
												? undefined
												: row.application
										}
										fromTracker
									/>
								</details>
								<div className="my-3 grid gap-2 rounded-xl border border-slate-200 p-4 sm:grid-cols-2">
									<div>
										<strong>Application availability</strong>
										<p>{row.availability}</p>
										{row.checked_at && (
											<small>Checked {date(row.checked_at)}</small>
										)}
										{row.evidence_url && safe(row.evidence_url) && (
											<p>
												<a
													href={row.evidence_url}
													target="_blank"
													rel="noreferrer"
												>
													{row.availability === "Form visible"
														? "View application form"
														: "Check listing evidence"}{" "}
													↗
												</a>
											</p>
										)}
									</div>
									<div>
										<strong>Freshness</strong>
										<p>{row.freshness}</p>
										{row.employer_date && (
											<small>
												Greenhouse first publication · {date(row.employer_date)}
											</small>
										)}
									</div>
								</div>
								<OpportunityEvidence fit={j.opportunity} profile={profileId} />
								{!j.opportunity && row.present && row.missing && (
									<div className="my-3 p-4 rounded-xl bg-slate-50">
										<strong>
											{row.coverage === null
												? "Fewer than four terms detected"
												: `${row.coverage}% keyword coverage`}{" "}
											· {row.present.length}/
											{row.present.length + row.missing.length}
										</strong>
										<p className="text-emerald-900">
											In your CV · {row.present.join(", ") || "None detected"}
										</p>
										{row.missing.length > 0 && (
											<p className="text-amber-900">
												Missing from CV · {row.missing.join(", ")}
											</p>
										)}
									</div>
								)}
								{row.decision.startsWith("Verify") && (
									<p>
										Check the original listing before applying. Exports are
										locked until eligible.
									</p>
								)}
								{row.decision === "Eligible" && (
									<a href={`/packet/${row.id}`}>
										Application packet &amp; history →
									</a>
								)}
								<p>
									{j.location || "Location unclear"}
									{j.remote ? " · Remote" : ""}
								</p>
							</>
						)}
						<p className="text-sm mt-3">
							Published{" "}
							{row.decision !== "Verify date" &&
							row.earliest &&
							row.earliest === row.latest
								? date(row.earliest)
								: !row.earliest
									? "unknown"
									: "unconfirmed or approximate"}{" "}
							· First seen {date(row.first_seen_at)}
						</p>
						{!hidden &&
							typeof j.provider_details?.posted_label === "string" && (
								<p>
									Provider age label at capture:{" "}
									{j.provider_details.posted_label} (unverified)
								</p>
							)}
						{!hidden && (
							<>
								<div className="flex flex-wrap gap-4 my-3">
									{row.sources.map(
										(s) =>
											safe(s.url) && (
												<a
													key={s.source + s.url}
													href={s.url}
													target="_blank"
													rel="noreferrer"
												>
													{labels[s.source] ?? s.source} ↗
												</a>
											),
									)}
								</div>
								<details>
									<summary>Listing and source evidence</summary>
									{row.sources.map((s) => (
										<p key={s.source + s.url}>
											{s.source} · {s.location || "Unknown location"}{" "}
											{s.restrictions} · Published{" "}
											{typeof s.posted === "number"
												? date(new Date(s.posted * 1000).toISOString())
												: s.posted || "unknown"}{" "}
											· Updated or republished {s.updated || "unknown"}
										</p>
									))}
									{j.provider_details?.partial && (
										<p>
											Partial listing
											{typeof j.provider_details.source === "string" &&
											j.provider_details.source
												? ` via ${j.provider_details.source}`
												: ""}
											. Verify against the original posting.
										</p>
									)}
									{j.provider_details?.apply_options
										?.filter(
											(option, index, options) =>
												safe(option.link) &&
												options.findIndex(
													(other) => other.link === option.link,
												) === index &&
												!row.sources.some((s) => s.url === option.link),
										)
										.map((option) => (
											<p key={option.link}>
												<a href={option.link} target="_blank" rel="noreferrer">
													View listing on {option.title || "another job board"}{" "}
													↗
												</a>
											</p>
										))}
									{typeof j.provider_details?.snippet === "string" &&
										j.provider_details.snippet && (
											<p>Provider snippet — {j.provider_details.snippet}</p>
										)}
									<p className="mt-4 wrap-anywhere">
										{j.description || "No description supplied."}
									</p>
								</details>
							</>
						)}
					</article>
				);
			})}
			<div className="flex gap-4">
				{page > 1 && <a href={href(view, page - 1)}>Previous</a>}
				{rows.length > 10 && <a href={href(view, page + 1)}>Next page →</a>}
			</div>
		</div>
	);
}
