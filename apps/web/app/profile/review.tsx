"use client";
import { useEffect, useState } from "react";
import {
	Context,
	Editor,
	History,
	type Save,
	Settings,
	SourceLines,
} from "./editor";
import {
	group,
	order,
	type Profile,
	type Row,
	type Section,
	sections,
	statuses,
	warnings,
} from "./model";

export default function Review({
	profile,
	initial,
}: {
	profile: Profile;
	initial?: string;
}) {
	const rows = group(profile.facts);
	const first =
		rows.find((f) => f.status === "unconfirmed")?.section ?? "identity";
	const [active, setActive] = useState<Section>(
		order.find((k) => k === initial) ?? first,
	);
	const [q, search] = useState("");
	const [filter, setFilter] = useState("");
	const [page, setPage] = useState(0);
	const [editing, edit] = useState("");
	const [selected, choose] = useState<string[]>([]);
	const [chosen, setContext] = useState<Record<string, string>>({});
	const [error, setError] = useState("");
	const [busy, setBusy] = useState(false);
	const [bulk, review] = useState(false);
	const settingsSaved = Object.keys(profile.preferences).length > 0;
	const alerts = new Map(rows.map((f) => [f.id, warnings(f, rows)]));
	const query = q.toLowerCase().trim();
	const visible = rows.filter(
		(f) =>
			(query
				? JSON.stringify([f.text, f.details, f.kind])
						.toLowerCase()
						.includes(query)
				: f.section === active) &&
			(!filter ||
				(filter === "flags" ? alerts.get(f.id)?.length : f.status === filter)),
	);
	const size = 6;
	const shown = visible.slice(page * size, (page + 1) * size);
	const count = rows.filter((f) => f.verified).length;
	const remaining = rows.filter((f) => f.status === "unconfirmed").length;
	const context = (r: Row) => chosen[r.id] ?? r.context;
	function reset() {
		choose([]);
		review(false);
		setPage(0);
		edit("");
		setError("");
	}
	function go(s: Section) {
		reset();
		setActive(s);
		search("");
		setFilter("");
		window.history.replaceState(null, "", `/profile?section=${s}#review`);
		document.getElementById("review")?.scrollIntoView();
	}
	useEffect(() => {
		const focus = () => {
			const id = location.hash.replace("#fact-", "");
			const row = profile.facts.find((f) => f.id === id);
			if (!row) return;
			const all = group(profile.facts);
			const section = all.find((f) => f.id === id)?.section;
			if (section) {
				setActive(section);
				setPage(
					Math.floor(
						all
							.filter((f) => f.section === section)
							.findIndex((f) => f.id === id) / 6,
					),
				);
				setTimeout(
					() => document.getElementById(`fact-${id}`)?.scrollIntoView(),
					100,
				);
			}
		};
		focus();
		window.addEventListener("hashchange", focus);
		return () => window.removeEventListener("hashchange", focus);
	}, [profile]);
	const save: Save = async (payload, section, anchor) => {
		setBusy(true);
		setError("");
		try {
			const response = await fetch("/profile/action", {
				method: "POST",
				headers: { Accept: "application/json" },
				body: new URLSearchParams({
					action: "manage",
					parent: profile.id,
					payload: JSON.stringify(payload),
				}),
			});
			const data = await response.json();
			if (!response.ok || !data.saved) throw Error();
			const focus = data.added || anchor;
			const pending = data.comparison_pending ? "&comparison=pending" : "";
			location.assign(
				`/profile?saved=1&section=${section}&v=${data.version}${pending}${focus ? `#fact-${focus}` : "#review"}`,
			);
		} catch {
			setBusy(false);
			setError(
				"Could not save. Check for duplicate claims, conflicting references, missing evidence or invalid links. Reload if another tab saved changes.",
			);
		}
	};
	function decide(items: Row[], status: string) {
		if (
			status === "confirmed" &&
			items.some((f) => context(f) === "unspecified")
		) {
			setError("Choose an experience context for each selected claim first.");
			return;
		}
		void save(
			{
				op: "decide",
				decisions: items.map((f) => ({
					id: f.id,
					status,
					context: context(f),
				})),
			},
			items[0].section,
			items[0].id,
		);
	}
	const batch = shown.filter((f) => selected.includes(f.id));
	const next = order[order.indexOf(active) + 1];
	const current = rows.find((f) => f.id === editing);
	return (
		<div id="review" className="bank">
			<div className="bank-top">
				<div>
					<small>YOUR EVIDENCE</small>
					<h2>
						{count} confirmed <span>of {rows.length} facts</span>
					</h2>
					<p>
						{remaining} unconfirmed · {rows.length - count - remaining} held or
						rejected
					</p>
				</div>
				<div>
					<a download href="/profile/export">
						Download private JSON ↓
					</a>
					<p>Includes personal details and all statuses.</p>
				</div>
			</div>
			<progress
				max={rows.length}
				value={rows.length - remaining}
				aria-label="Decisions recorded"
			/>
			<p>
				{rows.length - remaining} of {rows.length} reviewed. Start with one
				section. Section labels are suggestions. Use Edit to move a claim. Save
				a decision to resume later.
			</p>
			<fieldset disabled={busy} className="bank-layout">
				<nav aria-label="Career sections">
					{order.map((s, i) => {
						const facts = rows.filter((f) => f.section === s);
						return (
							<button
								key={s}
								type="button"
								aria-current={active === s ? "step" : undefined}
								onClick={() => go(s)}
							>
								<span>
									{i + 1}. {sections[s]}
								</span>
								<small>
									{s === "preferences"
										? settingsSaved
											? "Saved"
											: "Set up"
										: facts.length
											? facts.filter((f) => f.status !== "unconfirmed").length +
												"/" +
												facts.length
											: "Add"}
								</small>
							</button>
						);
					})}
				</nav>
				<div className="bank-panel">
					<small>SECTION {order.indexOf(active) + 1} / 10</small>
					<h2>{query ? "Search across all facts" : sections[active]}</h2>
					{busy && <p role="status">Saving version…</p>}
					{error && (
						<p className="bank-error" role="alert">
							{error}
						</p>
					)}
					{editing ? (
						<Editor
							key={editing}
							row={current}
							active={current?.section ?? active}
							rows={rows}
							save={save}
							cancel={() => edit("")}
						/>
					) : active === "preferences" ? (
						<Settings profile={profile} save={save} />
					) : (
						<>
							<div className="bank-actions">
								<button type="button" onClick={() => edit("new")}>
									+ Add fact
								</button>
								<button
									type="button"
									className="light"
									onClick={() => {
										go(active);
										setFilter("unconfirmed");
									}}
								>
									Review remaining
								</button>
							</div>
							<div className="bank-grid">
								<label>
									Search all facts
									<input
										type="search"
										placeholder="Skill, project or phrase"
										value={q}
										onChange={(e) => {
											reset();
											search(e.target.value);
										}}
									/>
								</label>
								<label>
									Show
									<select
										value={filter}
										onChange={(e) => {
											reset();
											setFilter(e.target.value);
										}}
									>
										<option value="">All statuses</option>
										{statuses.map((s) => (
											<option key={s}>{s}</option>
										))}
										<option value="flags">Possible conflicts</option>
									</select>
								</label>
							</div>
							<p>
								{visible.length} results ·{" "}
								{rows.filter((f) => f.section === active && f.verified).length}{" "}
								confirmed in this section
							</p>
							{!shown.length && (
								<p className="my-5">
									No matching facts. Clear filters, add a proposal or move on.
								</p>
							)}
							{shown.map((f) => {
								const flags = alerts.get(f.id) ?? [];
								const held = !["confirmed", "unconfirmed"].includes(f.status);
								return (
									<article key={f.id} id={`fact-${f.id}`}>
										<div className="bank-meta">
											<small>
												{f.line ? `CV line ${f.line}` : "Owner entry"} ·{" "}
												{sections[f.section]}
											</small>
											<span data-status={f.status}>{f.status}</span>
										</div>
										{flags.length > 0 && (
											<p className="bank-warn">
												{flags.join(" · ")}. Check the related claims before
												confirming.
											</p>
										)}
										<p className="bank-claim">{f.text}</p>
										{f.details?.fragments?.length ? (
											<SourceLines row={f} />
										) : null}
										{f.details &&
											Object.entries(f.details)
												.filter(
													([k, v]) =>
														![
															"section",
															"fragments",
															"organized",
															"recordStart",
															"groupAfter",
														].includes(k) && Boolean(v),
												)
												.map(([k, v]) => (
													<p key={k}>
														<b>{k}</b> ·{" "}
														{Array.isArray(v)
															? v
																	.map(
																		(id) => rows.find((r) => r.id === id)?.text,
																	)
																	.join(" / ")
															: String(v)}
													</p>
												))}
										{f.reviewed && (
											<small>
												Last reviewed{" "}
												{new Date(f.reviewed).toISOString().slice(0, 10)} ·{" "}
											</small>
										)}
										{f.status === "unconfirmed" ? (
											<>
												<label htmlFor={f.id}>
													Experience context
													<Context
														id={f.id}
														value={context(f)}
														change={(v) => setContext({ ...chosen, [f.id]: v })}
													/>
												</label>
												<label>
													<input
														type="checkbox"
														checked={selected.includes(f.id)}
														onChange={(e) => {
															review(false);
															choose(
																e.target.checked
																	? [...selected, f.id]
																	: selected.filter((id) => id !== f.id),
															);
														}}
													/>
													Include in reviewed selection
												</label>
											</>
										) : (
											<p>Context · {f.context}</p>
										)}
										<div className="bank-actions">
											{f.status === "unconfirmed" && (
												<button
													type="button"
													onClick={() => decide([f], "confirmed")}
												>
													Confirm fact
												</button>
											)}
											<button
												type="button"
												className="light"
												onClick={() => edit(f.id)}
											>
												Edit
											</button>
											{(held || f.verified) && (
												<button
													type="button"
													className="light"
													onClick={() => decide([f], "unconfirmed")}
												>
													Reopen
												</button>
											)}
											{!held && (
												<button
													type="button"
													className="light"
													onClick={() => decide([f], "rejected")}
												>
													Reject
												</button>
											)}
										</div>
										<details>
											<summary>Other decisions</summary>
											<div className="bank-actions">
												{["disputed", "unsupported", "rejected"]
													.filter((s) => s !== f.status)
													.map((s) => (
														<button
															className="light"
															type="button"
															key={s}
															onClick={() => decide([f], s)}
														>
															Mark {s}
														</button>
													))}
											</div>
										</details>
										<History id={f.id} />
									</article>
								);
							})}
							{batch.length > 0 && (
								<div className="bank-bulk">
									<label>
										<input
											type="checkbox"
											checked={bulk}
											onChange={(e) => review(e.target.checked)}
										/>
										I reviewed all {batch.length} selected claims and their
										contexts.
									</label>
									<button
										type="button"
										disabled={!bulk}
										onClick={() => decide(batch, "confirmed")}
									>
										Confirm selected ({batch.length})
									</button>
								</div>
							)}
							<div className="bank-actions">
								{page > 0 && (
									<button
										type="button"
										className="light"
										onClick={() => {
											reset();
											setPage(page - 1);
											document.getElementById("review")?.scrollIntoView();
										}}
									>
										Previous
									</button>
								)}
								{(page + 1) * size < visible.length ? (
									<button
										type="button"
										onClick={() => {
											reset();
											setPage(page + 1);
											document.getElementById("review")?.scrollIntoView();
										}}
									>
										Next facts →
									</button>
								) : (
									next && (
										<button type="button" onClick={() => go(next)}>
											Next section →
										</button>
									)
								)}
							</div>
						</>
					)}
				</div>
			</fieldset>
		</div>
	);
}
