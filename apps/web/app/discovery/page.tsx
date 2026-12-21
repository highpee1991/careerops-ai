import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import taxonomy from "../../../../config/taxonomy.json";
import { allowed, api } from "../data";

type Employer = {
	reason: string;
	name: string;
	careers: string | null;
	notes: string | null;
	verified_at: string | null;
	enabled: boolean;
	priority: number;
	hours: number;
	provider: string | null;
	slug: string | null;
	total: number;
	eligible: number;
	fresh: number;
	relevant: number;
	last_success: string | null;
	last_failure: string | null;
	failure: string | null;
	evidence: string | null;
};
type Run = {
	retry_at: string | null;
	id: string;
	source: string;
	outcome: string;
	started_at: string;
	finished_at: string | null;
	scanned: number;
	invalid: number;
	retained: number;
	metrics:
		| null
		| (Record<string, number> & { decisions?: Record<string, number> });
	detail: string;
};
type Prefs = {
	queries: string[];
	exclusions: string[];
	paused: string[];
	budget: number;
};
const date = (s: string | null) =>
	s ? new Date(s).toLocaleString("en-GB", { timeZone: "Africa/Lagos" }) : "—";
function Editor({ row }: { row?: Employer }) {
	return (
		<form method="post" action="/discovery/action">
			<input type="hidden" name="operation" value="employer" />
			<label>
				Company
				<input
					name="name"
					required
					maxLength={160}
					defaultValue={row?.name}
					readOnly={!!row}
				/>
			</label>
			<label>
				Careers page
				<input name="careers" type="url" defaultValue={row?.careers ?? ""} />
			</label>
			<label>
				Review notes
				<input name="notes" maxLength={500} defaultValue={row?.notes ?? ""} />
			</label>
			<label>
				Priority (0–100)
				<input
					name="priority"
					type="number"
					min="0"
					max="100"
					defaultValue={row?.priority ?? 50}
					required
				/>
			</label>
			<label>
				Hours between scans (6–720)
				<input
					type="number"
					name="hours"
					min="6"
					max="720"
					defaultValue={row?.hours ?? 6}
					required
				/>
			</label>
			{row?.verified_at && (
				<label>
					<input
						className="inline w-auto"
						name="enabled"
						type="checkbox"
						defaultChecked={row.enabled}
					/>{" "}
					Enable reviewed board
				</label>
			)}
			<button type="submit" className="mt-4">
				Save employer
			</button>
		</form>
	);
}
export default async function Controls({
	searchParams,
}: {
	searchParams: Promise<{ saved?: string; company?: string; offset?: string }>;
}) {
	const token = (await cookies()).get("session")?.value;
	if (!token || !(await allowed(token))) redirect("/");
	const { saved, company = "", offset } = await searchParams;
	const start = Math.max(
		0,
		Math.min(50000, Number.parseInt(offset || "0", 10) || 0),
	);
	async function get<T>(path: string): Promise<T[]> {
		const r = await api(`/rest/v1/${path}`, token);
		if (!r.ok) throw Error("Check local discovery migrations");
		return r.json();
	}
	const term =
		typeof company === "string"
			? company.replace(/[^a-zA-Z0-9 -]/g, "").slice(0, 80)
			: "";
	const [employers, runs, [prefs], counts, trends] = await Promise.all([
		get<Employer>(
			"employer_review?order=enabled.desc,priority.desc,name&limit=26&offset=" +
				start +
				"&name=ilike.*" +
				encodeURIComponent(term) +
				"*",
		),
		get<Run>("source_runs?order=started_at.desc&limit=40"),
		get<Prefs>("discovery_preferences"),
		get<{ decision: string; total: number }>(
			"decision_counts?order=total.desc",
		),
		get<{
			source: string;
			scans: number;
			failures: number;
			added: number | null;
			repeated: number | null;
			expired: number | null;
			incompatible: number | null;
			eligible: number | null;
			strong: number | null;
		}>("provider_trends?order=source"),
	]);
	return (
		<main className="discovery space-y-5">
			<a href="/">← Job discovery</a>
			<h1>Discovery controls</h1>
			{saved === "1" && (
				<p role="status">
					Saved. Review jobs and verification queues on the dashboard.
				</p>
			)}
			<article>
				<h2>Decisions now</h2>
				<div className="flex flex-wrap gap-3 mt-3">
					{counts.map((c) => (
						<a
							key={c.decision}
							href={`/?view=${encodeURIComponent(c.decision)}`}
						>
							{c.decision} · {c.total}
						</a>
					))}
				</div>
			</article>
			<article id="capture">
				<details open>
					<summary>Save a permitted job</summary>
					<p>
						Use a public HTTPS listing link without tracking or credentials.
						Leave the original timestamp blank if uncertain. No page will be
						fetched.
					</p>
					<form method="post" action="/discovery/action">
						<input type="hidden" name="operation" value="capture" />
						<label>
							Job URL
							<input type="url" required name="url" maxLength={2048} />
						</label>
						<label>
							Job title
							<input name="title" required maxLength={250} />
						</label>
						<label>
							Employer
							<input name="company" required maxLength={160} />
						</label>
						<label>
							Location as posted
							<input name="location" required maxLength={400} />
						</label>
						<label>
							Work arrangement
							<select
								name="arrangement"
								className="block w-full border rounded p-2"
							>
								<option>Unspecified</option>
								<option>Remote</option>
								<option>Hybrid</option>
								<option>Onsite</option>
							</select>
						</label>
						<label>
							Original publication with time zone
							<input
								name="posted"
								placeholder="YYYY-MM-DDThh:mm:ssZ"
								maxLength={60}
							/>
						</label>
						<label>
							Permitted description
							<textarea
								className="block border rounded p-3 w-full"
								name="description"
								rows={5}
								required
								maxLength={50000}
							/>
						</label>
						<button className="mt-4" type="submit">
							Confirm and save job
						</button>
					</form>
				</details>
			</article>
			<article>
				<details>
					<summary>Search preferences &amp; source pauses</summary>
					{Object.entries(taxonomy).map(([category, words]) => (
						<p className="mt-3" key={category}>
							<b>{category}</b> ? {words.join(", ")}
						</p>
					))}
					<p>
						Comma-separated, highest priority first. Only public search phrases
						are accepted. Verified skills and defaults fill spare slots.
						Exclusions affect searches, never hide eligible results.
					</p>
					<form method="post" action="/discovery/action">
						<input type="hidden" name="operation" value="preferences" />
						<label>
							Himalayas priority queries
							<input
								name="queries"
								defaultValue={prefs?.queries.join(", ")}
								placeholder="cloud support, linux administrator, devops"
							/>
						</label>
						<label>
							Exclude queries
							<input
								name="exclusions"
								defaultValue={prefs?.exclusions.join(", ")}
							/>
						</label>
						<label>
							Pause providers (jooble, serpapi, himalayas, jobicy, wwr,
							remoteok, remotive, greenhouse, lever, ashby, teamtailor)
							<input name="paused" defaultValue={prefs?.paused.join(", ")} />
						</label>
						<label>
							Page budget per run
							<input
								name="budget"
								type="number"
								min="1"
								max="100"
								required
								defaultValue={prefs?.budget ?? 50}
							/>
						</label>
						<button type="submit" className="mt-4">
							Save preferences
						</button>
					</form>
				</details>
			</article>
			<article>
				<h2>Employer watchlist</h2>
				<p>
					Research candidates stay offline until their board and use rights are
					reviewed. Counts reflect unique board jobs. Relevant means eligible
					with a score of at least 70.
				</p>
				<details>
					<summary>Add a candidate</summary>
					<Editor />
				</details>
				<form className="flex items-end gap-2 mb-4">
					<label>
						Find employer
						<input name="company" defaultValue={term} />
					</label>
					<button type="submit">Search</button>
				</form>
				{employers.slice(0, 25).map((e) => (
					<details key={e.name}>
						<summary>
							{e.name} ·{" "}
							{e.enabled
								? "Enabled"
								: e.verified_at
									? "Paused"
									: "Needs verification"}{" "}
							· {e.eligible} eligible
						</summary>
						<p className="break-all">
							{e.reason} / {e.provider} {e.slug} {e.evidence}
						</p>
						<p>
							{e.total} jobs · {e.fresh} fresh · {e.relevant} relevant
						</p>
						<p>
							Last success {date(e.last_success)} · Last failure{" "}
							{date(e.last_failure)} {e.failure}
						</p>
						{e.enabled && (
							<form method="post" action="/discovery/action">
								<input type="hidden" name="operation" value="test_board" />
								<input type="hidden" name="name" value={e.name} />
								<button type="submit">Test one page when due</button>
							</form>
						)}
						<Editor row={e} />
					</details>
				))}
				{[start - 25, start + 25].map(
					(n) =>
						n >= 0 &&
						(n < start || employers.length > 25) && (
							<a
								className="mr-4"
								key={n}
								href={`?company=${encodeURIComponent(term)}&offset=${n}`}
							>
								{n < start ? "Previous" : "Next"}
							</a>
						),
				)}
			</article>
			<article>
				<h2>Last seven measured scans per source</h2>
				<p>
					Repeated observations count again on each scan. Strong matches use
					scores available at scan time. Failed requests lack job counts.
				</p>
				{trends.map((t) => (
					<details key={t.source}>
						<summary>
							{t.source} / {t.scans} scans / {t.failures} failed /{" "}
							{t.added ?? "unknown"} new
						</summary>
						<p>
							Known {t.repeated ?? "unknown"} / outside the window at scan time{" "}
							{t.expired ?? (t.added === null ? "unknown" : 0)} / incompatible{" "}
							{t.incompatible ?? (t.added === null ? "unknown" : 0)} / eligible{" "}
							{t.eligible ?? (t.added === null ? "unknown" : 0)} / strong{" "}
							{t.strong ?? "unknown"}
						</p>
					</details>
				))}
			</article>
			<article>
				<h2>Recent scans (Lagos)</h2>
				<p>
					Expand a run for its final decisions and overlapping diagnostics.
					Dashes indicate unavailable metrics.
				</p>
				{runs.map((r) => (
					<details key={r.id}>
						<summary>
							{date(r.started_at)} · {r.source} · {r.outcome} ·{" "}
							{r.metrics?.new ?? "—"} new
						</summary>
						<p>
							{r.scanned} scanned · {r.retained} retained · {r.invalid} invalid
							·{" "}
							{r.finished_at
								? `${Math.round(
										(Date.parse(r.finished_at) - Date.parse(r.started_at)) /
											1000,
									)}s`
								: "—"}{" "}
							{r.detail}{" "}
							{r.retry_at && (
								<span>Provider cooldown ends {date(r.retry_at)}</span>
							)}
						</p>
						{Object.entries(r.metrics?.decisions ?? {}).map(([k, v]) => (
							<small className="mr-3" key={k}>
								{k} {v}
							</small>
						))}
						<p>
							{Object.entries(r.metrics ?? {})
								.filter(([k]) => k !== "decisions")
								.map(([k, v]) => `${k} ${v}`)
								.join(" · ")}
						</p>
					</details>
				))}
			</article>
		</main>
	);
}
