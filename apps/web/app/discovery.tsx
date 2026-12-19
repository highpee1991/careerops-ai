import { api } from "./data";

type Origin = {
	source: string;
	url: string;
	location: string;
	posted: string | number | null;
	updated: string | null;
	restrictions: string;
};

import { Explanation, type Match } from "./match";

type Row = Match & {
	id: string;
	today: boolean;
	first_seen_at: string;
	earliest: string | null;
	latest: string | null;
	decision: string;
	sources: Origin[];
	current_data: {
		title: string;
		company: string;
		location: string;
		description: string;
		remote: boolean;
	};
};
type Health = {
	source: string;
	outcome: string;
	started_at: string;
	scanned: number;
	retained: number;
	invalid: number;
	detail: string;
};
const labels: Record<string, string> = {
	wwr: "We Work Remotely",
	himalayas: "Himalayas",
	jobicy: "Jobicy",
	remotive: "Remotive",
	manual: "Manual import",
};
const views: Record<string, string> = {
	Active: "decision=eq.Eligible",
	Today: "today=eq.true",
	"Needs Verification": "decision=like.Verify*",
	Excluded:
		"decision=not.in.(Eligible,Verify%20location,Verify%20restrictions,Verify%20date)",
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
	params: { view?: string; page?: string };
}) {
	const view =
		params.view && Object.hasOwn(views, params.view) ? params.view : "Active";
	const page = Math.min(
		10000,
		Math.max(1, Number.parseInt(params.page || "1", 10) || 1),
	);
	const href = (key: string, num = 1) =>
		`/?view=${encodeURIComponent(key)}&page=${num}`;
	let rows: Row[], health: Health[];
	try {
		const [jobs, runs] = await Promise.all([
			api(
				`/rest/v1/ranked_discovery?${views[view]}&order=score.desc.nullslast,latest.desc.nullslast,id&limit=11&offset=${(page - 1) * 10}`,
				token,
			),
			api("/rest/v1/source_health?order=source", token),
		]);
		if (!jobs.ok || !runs.ok) throw Error();
		rows = await jobs.json();
		health = await runs.json();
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
				<h1>Job discovery</h1>
				<a href="/profile">Career profile &amp; scoring →</a>
			</div>
			<p>Nigeria & worldwide remote · All times in Lagos</p>
			<div className="grid gap-3 mt-6 sm:grid-cols-2 lg:grid-cols-4">
				{health.map((h) => (
					<div
						key={h.source}
						className="bg-white border border-slate-200 rounded-xl p-4"
					>
						<strong>{labels[h.source] ?? h.source}</strong>
						<div
							className={
								h.outcome === "success" ? "text-emerald-800" : "text-amber-800"
							}
						>
							{h.outcome} {h.detail && `· ${h.detail}`}
						</div>
						{["success", "partial"].includes(h.outcome) && (
							<p>
								{h.retained} retained / {h.scanned} scanned
							</p>
						)}
						{h.invalid > 0 && <p>{h.invalid} invalid</p>}
						<small>{date(h.started_at)}</small>
					</div>
				))}
			</div>
			<nav className="flex flex-wrap gap-2 my-6">
				{Object.keys(views).map((key) => (
					<a
						key={key}
						aria-current={view === key ? "page" : undefined}
						href={href(key)}
					>
						{key}
					</a>
				))}
			</nav>
			{!rows.length && (
				<p>
					{health.length
						? "No listings in this view. Check source status above."
						: "No sources have run yet."}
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
								{row.decision}
								{row.today ? " · New today" : ""}
							</small>
						</div>
						{!hidden && (
							<>
								<h2>{j.title}</h2>
								{row.decision === "Eligible" && <Explanation row={row} />}
								<p>
									{j.location || "Location unclear"}
									{j.remote ? " · Remote" : ""}
								</p>
							</>
						)}
						<p className="text-sm mt-3">
							Published{" "}
							{row.earliest && row.earliest === row.latest
								? date(row.earliest)
								: "unconfirmed or approximate"}{" "}
							· First seen {date(row.first_seen_at)}
						</p>
						{!hidden && (
							<>
								<div className="flex gap-4 my-3">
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
