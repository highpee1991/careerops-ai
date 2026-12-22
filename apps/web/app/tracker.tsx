import { api } from "./data";

export const stages = {
	saved: ["Saved", "Review the job and requirements"],
	preparing: ["Preparing", "Finish your application materials"],
	ready: ["Ready to apply", "Submit on the employer site, then confirm here"],
	applied: [
		"Applied / awaiting response",
		"Check for a reply or set a follow-up",
	],
	positive: ["Positive response", "Review the reply and decide how to respond"],
	interview: ["Interview", "Prepare for the next conversation"],
	offer: ["Offer", "Review the terms and response deadline"],
	rejected: ["Rejected", "Record feedback or archive"],
	withdrawn: ["Withdrawn or cancelled", "Archive when finished"],
	archived: ["Archived", "No action needed"],
};
type Stage = keyof typeof stages;
type Item = {
	job_id: string;
	id: string;
	title: string;
	company: string;
	created_at: string;
	applied_at: string | null;
	status: Stage;
	due_on: string | null;
	completed_at: string | null;
	reminder: string | null;
};
type Totals = Record<
	| "recent"
	| "tracked"
	| "submitted"
	| "waiting"
	| "positive"
	| "interviews"
	| "offers"
	| "rejected"
	| "withdrawn"
	| "due"
	| "overdue",
	number
>;
const stamp = (value: string) =>
	new Date(value).toLocaleString("en-GB", {
		dateStyle: "medium",
		timeStyle: "short",
		timeZone: "Africa/Lagos",
	});
const tracker = "/?tab=applications";

export function EventForm({
	id,
	status,
	fromTracker = false,
}: {
	id: string;
	status?: Stage;
	fromTracker?: boolean;
}) {
	return (
		<form className="event-form" action={`/packet/${id}/action`} method="post">
			{fromTracker && <input type="hidden" name="tracker" value="yes" />}
			<label>
				Application status
				<select name="status" defaultValue={status ?? "saved"}>
					{Object.entries(stages).map(([value, [label]]) => (
						<option key={value} value={value}>
							{label}
						</option>
					))}
				</select>
			</label>
			<label>
				Private note (optional)
				<textarea name="note" rows={2} maxLength={1000} />
			</label>
			<label className="check">
				<input type="checkbox" name="confirmed" value="yes" />
				For Applied only, I confirm I submitted this application myself.
			</label>
			<button name="action" value="event" type="submit">
				Record status
			</button>
		</form>
	);
}

export async function Summary({ token }: { token: string }) {
	let saved = 0;
	let t: Totals;
	try {
		const r = await api("/rest/v1/application_totals", token);
		if (!r.ok) throw Error();
		[t] = await r.json();
		const counts = await api(
			"/rest/v1/application_tracker?select=id&status=eq.saved&limit=1",
			token,
			undefined,
			true,
		);
		saved = Number(counts.headers.get("content-range")?.split("/")[1]);
		if (!counts.ok || !Number.isInteger(saved)) throw Error();
		if (!t) throw Error();
	} catch {
		return (
			<p role="alert">
				Application totals unavailable. Refresh when the local database is
				ready.
			</p>
		);
	}
	return (
		<div className="overview">
			<div className="metrics">
				{(
					[
						[
							"Jobs found",
							t.recent,
							"Last 7 days",
							"/?view=Recently+added#jobs",
						],
						[
							"Submitted",
							t.submitted,
							"Confirmed jobs",
							`${tracker}&filter=submitted#applications`,
						],
						[
							"Waiting",
							t.waiting,
							"Awaiting response",
							`${tracker}&filter=applied#applications`,
						],
						[
							"Positive responses",
							t.positive,
							`${t.interviews} interviews · ${t.offers} offers`,
							`${tracker}&filter=responses#applications`,
						],
						[
							"Follow-ups due",
							t.due,
							`${t.overdue} overdue`,
							`${tracker}&filter=due#applications`,
						],
					] as const
				).map(([label, n, detail, url]) => (
					<a
						href={url}
						key={label}
						className={label === "Follow-ups due" && n ? "urgent" : ""}
					>
						{label}
						<b>{n}</b>
						<span>{detail}</span>
					</a>
				))}
			</div>
			<div className="next-step">
				<div>
					<strong>Next action</strong>{" "}
					{t.due ? (
						<a href={`${tracker}&filter=due#applications`}>
							Review {t.due} due follow-up{t.due === 1 ? "" : "s"}
						</a>
					) : t.positive ? (
						<a href={`${tracker}&filter=responses#applications`}>
							Review positive responses
						</a>
					) : t.waiting ? (
						<a href={`${tracker}&filter=applied#applications`}>
							Check replies and reminders
						</a>
					) : (
						<a href="/?view=All+leads#jobs">Review new job leads</a>
					)}
				</div>
				<div>
					<a href={`${tracker}&filter=saved#applications`}>{saved} saved</a> /{" "}
					{t.positive + t.rejected} responses / {t.tracked} tracked ·{" "}
					{t.rejected} rejected · {t.withdrawn} withdrawn or cancelled
				</div>
			</div>
			<details>
				<summary>How counts work</summary>Each tracked job counts once.
				Submitted includes all jobs with a confirmed submission, even if later
				archived. Waiting and responses use the current status. Interviews and
				offers are included in positive responses. Due reminders overlap these
				groups. Jobs found uses the last 168 hours of imports, regardless of
				eligibility. Times are in Lagos.
			</details>
		</div>
	);
}

const notices: Record<string, string> = {
	tracked: "Status recorded. Previous reminders are closed.",
	reminded: "Follow-up updated.",
	complete: "Follow-up completed.",
	confirm: "Confirm you submitted the application before recording Applied.",
	blocked: "Approve a packet before marking it ready to apply.",
	error: "Could not save. Check the current status and date, then retry.",
};
const filters: Record<string, string> = {
	submitted: "applied_at=not.is.null",
	responses: "status=in.(positive,interview,offer)",
	due: "reminder=in.(Overdue,Due%20today)",
};
export async function Applications({
	token,
	params,
}: {
	token: string;
	params: Record<string, string | undefined>;
}) {
	const choice = params.filter || "";
	const page = Math.max(
		1,
		Math.min(10000, Number.parseInt(params.page || "1", 10) || 1),
	);
	const filter = Object.hasOwn(filters, choice)
		? filters[choice]
		: Object.hasOwn(stages, choice)
			? `status=eq.${choice}`
			: "";
	const id =
		typeof params.job === "string" && /^[a-f0-9-]{36}$/.test(params.job)
			? params.job
			: null;
	let items: Item[];
	try {
		const r = await api(
			`/rest/v1/application_tracker?order=due_on.asc.nullslast,created_at.desc,id&limit=11&offset=${(page - 1) * 10}&${id ? `job_id=eq.${id}` : filter}`,
			token,
		);
		if (!r.ok) throw Error();
		items = await r.json();
	} catch {
		return (
			<p role="alert">
				Unable to load applications. Check the local database and refresh.
			</p>
		);
	}
	const result = params.result || "";
	const href = (p: number) =>
		tracker +
		"&filter=" +
		encodeURIComponent(choice) +
		"&page=" +
		p +
		"#applications";
	return (
		<div className="tracker" id="applications">
			<h2>Application tracker</h2>
			<form className="toolbar">
				<input type="hidden" name="tab" value="applications" />
				<label>
					Show applications
					<select name="filter" defaultValue={choice}>
						<option value="">All tracked jobs</option>
						<option value="submitted">Submitted</option>
						<option value="due">Follow-up due</option>
						<option value="responses">All positive responses</option>
						{Object.entries(stages).map(([value, [label]]) => (
							<option key={value} value={value}>
								{label}
							</option>
						))}
					</select>
				</label>
				<button type="submit">Show</button>
				<a href={tracker}>Reset</a>
			</form>
			<p>
				Set a date to get a dashboard reminder. Ready to apply requires an
				approved packet. No default date or automatic messages. A new status
				replaces the previous reminder.
			</p>
			{Object.hasOwn(notices, result) && (
				<p
					role={
						["tracked", "complete", "reminded"].includes(result)
							? "status"
							: "alert"
					}
				>
					{notices[result]}
				</p>
			)}
			{!items.length && (
				<article>
					<h3>No applications in this view</h3>
					<a href="/#jobs">Find a job and choose Track application</a>
				</article>
			)}
			{items.slice(0, 10).map((t) => {
				const due = t.reminder === "Overdue" || t.reminder === "Due today";
				return (
					<article key={t.id} className={due ? "urgent" : ""}>
						<div className="next-step">
							<div>
								<small>{t.company}</small>
								<h3>{t.title}</h3>
							</div>
							<strong>{stages[t.status][0]}</strong>
						</div>
						<p>
							Updated {stamp(t.created_at)} ·{" "}
							{t.applied_at
								? `First submitted ${stamp(t.applied_at)}`
								: "Submission not confirmed"}
						</p>
						<p>
							<b>Next action</b>{" "}
							{due
								? "Follow up manually, then mark complete"
								: stages[t.status][1]}
						</p>
						{!["archived", "rejected", "withdrawn"].includes(t.status) && (
							<form
								className="toolbar"
								action={`/packet/${t.job_id}/action`}
								method="post"
							>
								<input type="hidden" name="tracker" value="yes" />
								<input type="hidden" name="event" value={t.id} />
								<label>
									{t.reminder ? `Follow-up · ${t.reminder}` : "Follow-up date"}
									<input
										name="due"
										type="date"
										required
										defaultValue={t.due_on || ""}
									/>
								</label>
								<button name="action" value="schedule" type="submit">
									{t.due_on ? "Reschedule" : "Set reminder"}
								</button>
								{t.due_on && !t.completed_at && (
									<button
										name="action"
										value="complete"
										formNoValidate
										type="submit"
									>
										Mark complete
									</button>
								)}
								{t.completed_at && (
									<span>Completed {stamp(t.completed_at)}</span>
								)}
							</form>
						)}
						<details>
							<summary>Update status</summary>
							<EventForm id={t.job_id} status={t.status} fromTracker />
						</details>
						<a href={`/packet/${t.job_id}#history`}>View status history</a>
					</article>
				);
			})}
			{page > 1 && <a href={href(page - 1)}>Previous page</a>}{" "}
			{items.length > 10 && <a href={href(page + 1)}>Next page</a>}
		</div>
	);
}
