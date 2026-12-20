"use client";
import { useEffect, useState } from "react";
import { contexts, order, type Section, sections } from "./model";

type Claim = {
	id: string;
	ids: string[];
	lines: number[];
	section: Section;
	text: string;
	context: string;
	verified: boolean;
	held: boolean;
	related?: boolean;
	level: string;
};
type Plan = {
	provider: string;
	rows: Claim[];
	outline: unknown[];
	error?: string;
};
async function post(parent: string, action: string, payload: unknown) {
	const form = new FormData();
	form.set("parent", parent);
	form.set("action", action);
	form.set("payload", JSON.stringify(payload));
	const response = await fetch("/profile/action", {
		method: "POST",
		body: form,
		headers: { Accept: "application/json" },
	});
	if (!response.ok) throw Error();
	return response.json();
}

export default function Organized({ parent }: { parent: string }) {
	const [plan, setPlan] = useState<Plan>();
	const [error, warn] = useState("");
	const [busy, wait] = useState(false);
	const [chosen, choose] = useState<Record<string, string>>({});
	const [consent, allow] = useState(false);
	useEffect(() => {
		let active = true;
		post(parent, "organize", {})
			.then((data) => {
				if (active) setPlan(data);
			})
			.catch(() => {
				if (active)
					warn(
						"Could not organize this version. Reload or use the evidence editor.",
					);
			});
		return () => {
			active = false;
		};
	}, [parent]);
	if (!plan)
		return <p role="status">{error || "Organizing your evidence locally…"}</p>;
	const rows = plan.rows.filter((r) => !r.held);
	const held = plan.rows.filter((r) => r.held);
	const pending = rows.filter((r) => !r.verified);
	const context = (r: Claim) => chosen[r.id] ?? r.context;
	async function run(claims?: Claim[]) {
		wait(true);
		warn("");
		allow(false);
		try {
			if (!claims) {
				setPlan(await post(parent, "organize", { consent: "outline-free" }));
				return;
			}
			const result = await post(parent, "manage", {
				op: "approve",
				claims: claims.map((r) => ({
					id: r.id,
					ids: r.ids,
					section: r.section,
					related: r.related,
					context: context(r),
				})),
			});
			if (!result.saved) throw Error();
			location.assign(`/profile?saved=1&v=${result.version}`);
		} catch {
			warn(
				"Request failed. Reload to check this version and resolve competing claims in the evidence editor.",
			);
		} finally {
			wait(false);
		}
	}
	function approval(items: Claim[], label: string) {
		if (!items.length) return null;
		const unresolved = items.filter((r) => context(r) === "unspecified").length;
		return (
			<div className="my-3">
				{unresolved > 0 && (
					<p>Choose a context for {unresolved} remaining claims.</p>
				)}
				<button
					type="button"
					disabled={busy || !!unresolved}
					onClick={() => {
						if (
							window.confirm(
								"Approve all " +
									items.length +
									" reviewed claims in this selection for scoring and documents?",
							)
						)
							void run(items);
					}}
				>
					{label} ({items.length})
				</button>
			</div>
		);
	}
	return (
		<section id="organized" className="my-6">
			<h2>Review your career profile</h2>
			<p role="status">
				<strong>{plan.provider}</strong> · {rows.length - pending.length}{" "}
				approved · {pending.length} awaiting review
			</p>
			<p>
				Check the wording and context before approving. Headings and repeated
				source lines stay in the original. Skills alone do not prove
				professional experience.
			</p>
			<details className="my-4">
				<summary>Optional Gemini grouping · preview shared data</summary>
				<p>
					Google receives only the ordered categories below. Free services may
					use inputs for improvement. CV text, names, IDs and links stay local.
				</p>
				<pre className="max-h-48 overflow-auto whitespace-pre-wrap">
					{JSON.stringify(plan.outline, null, 2)}
				</pre>
				<label>
					<input
						type="checkbox"
						checked={consent}
						onChange={(e) => allow(e.target.checked)}
					/>{" "}
					I permit sharing this outline once and confirm free quota with billing
					disabled.
				</label>
				<button type="button" disabled={!consent || busy} onClick={() => run()}>
					Group with Gemini
				</button>
			</details>
			{(error || plan.error) && (
				<p role="alert">{error || plan.error} Check the local review below.</p>
			)}
			{order.map((s) => {
				const group = rows.filter((r) => r.section === s);
				if (!group.length) return null;
				return (
					<details
						key={s}
						className="my-2 rounded-lg border p-4"
						open={s === pending[0]?.section}
					>
						<summary className="cursor-pointer font-semibold">
							{sections[s]} · {group.filter((r) => !r.verified).length} pending
						</summary>
						{group.map((r) => (
							<article
								key={r.id}
								className={
									r.related ? "ml-5 border-l-2 pl-3 py-2" : "mt-3 border-t py-3"
								}
							>
								<p className="whitespace-pre-wrap break-words">{r.text}</p>
								<small>
									{r.lines[0]
										? `Source lines ${r.lines.join(", ")}`
										: "Owner entry"}{" "}
									{r.level} {r.related && " · Related to preceding evidence"}
								</small>
								<div className="flex flex-wrap items-center gap-3">
									{r.verified ? (
										<strong>Approved · {r.context}</strong>
									) : (
										<label>
											{context(r) === "unspecified"
												? s === "identity"
													? "Is this your name, contact information or headline? "
													: s === "skills"
														? "Was this theory, a guided lab or an independent project? "
														: "Where did you demonstrate this? "
												: "Context "}
											<select
												value={context(r)}
												onChange={(e) =>
													choose({ ...chosen, [r.id]: e.target.value })
												}
											>
												{contexts
													.filter(
														(c) => c !== "employment" || s === "employment",
													)
													.map((c) => (
														<option key={c} value={c}>
															{c === "unspecified" ? "Choose…" : c}
														</option>
													))}
											</select>
										</label>
									)}
									{r.ids.map((id, i) => (
										<a key={id} href={`/profile?section=${s}#fact-${id}`}>
											Edit or dispute
											{r.ids.length > 1 ? ` part ${i + 1}` : ""}
										</a>
									))}
								</div>
							</article>
						))}
						{approval(
							group.filter((r) => !r.verified),
							"Approve reviewed section",
						)}
					</details>
				);
			})}
			{approval(pending, "Approve complete reviewed profile")}
			<a href="/profile?section=preferences#review">
				Review career preferences
			</a>
			{held.length > 0 && (
				<details>
					<summary>Rejected, disputed or unsupported ({held.length})</summary>
					{held.map((r) => (
						<p key={r.id}>
							<a href={`/profile?section=${r.section}#fact-${r.id}`}>
								{r.text}
							</a>
						</p>
					))}
				</details>
			)}
		</section>
	);
}
