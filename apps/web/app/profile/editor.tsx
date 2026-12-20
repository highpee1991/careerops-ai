"use client";
import { useState } from "react";
import {
	contexts,
	defaults,
	order,
	type Profile,
	preferences,
	type Row,
	type Section,
	sections,
} from "./model";

export type Save = (
	payload: unknown,
	section: Section,
	anchor?: string,
) => Promise<void>;
export function Context({
	id,
	value,
	change,
}: {
	id: string;
	value: string;
	change: (s: string) => void;
}) {
	return (
		<select
			name="context"
			id={id}
			aria-label="Experience context"
			value={value}
			onChange={(e) => change(e.target.value)}
		>
			{contexts.map((c) => (
				<option key={c} value={c}>
					{c === "unspecified" ? "Choose context" : c}
				</option>
			))}
		</select>
	);
}
export function Settings({ profile, save }: { profile: Profile; save: Save }) {
	const values = { ...defaults, ...profile.preferences };
	return (
		<form
			onSubmit={(e) => {
				e.preventDefault();
				const data = new FormData(e.currentTarget);
				void save(
					{
						op: "preferences",
						preferences: {
							...Object.fromEntries(data),
							days: Number(data.get("days")),
							excludeInternships: true,
						},
					},
					"preferences",
				);
			}}
		>
			<p>
				Discovery uses the rolling publication window below. Changing it saves a
				new preference version and can require fresh scoring. Other preferences
				do not change discovery. Internships are excluded.
			</p>
			<div className="bank-grid">
				{(Object.keys(preferences) as (keyof typeof preferences)[]).map(
					(key) => (
						<label key={key}>
							{preferences[key]}
							<input name={key} maxLength={800} defaultValue={values[key]} />
						</label>
					),
				)}
				<label>
					Publication window
					<select name="days" defaultValue={values.days}>
						{[1, 3, 7, 14, 21, 30].map((n) => (
							<option key={n} value={n}>
								{n === 1 ? "24 hours" : `${n} days`}
							</option>
						))}
					</select>
				</label>
			</div>
			<button className="mt-5" type="submit">
				Save preferences
			</button>
		</form>
	);
}
const fields = {
	canonical: "Canonical skill name",
	aliases: "Aliases",
	category: "Skill category",
	project: "Project name",
	technologies: "Technologies used",
	contribution: "My contribution",
	architecture: "Architecture",
	implementation: "Implementation",
	deployment: "Deployment",
	security: "Security considerations",
	challenges: "Challenges solved",
	outcomes: "Outcomes with evidence",
};
export function SourceLines({ row }: { row: Row }) {
	const parts = row.details?.fragments;
	if (!parts?.length)
		return <p>{row.line ? `Source: CV line ${row.line}` : "Owner entry"}</p>;
	return (
		<div className="my-3">
			<b>Original CV evidence</b>
			{parts.map((part) => (
				<p key={part.id}>
					Line {part.line} · {part.text}
				</p>
			))}
		</div>
	);
}

export function Editor({
	row,
	active,
	rows,
	save,
	cancel,
}: {
	row?: Row;
	active: Section;
	rows: Row[];
	save: Save;
	cancel: () => void;
}) {
	const [section, setSection] = useState(active);
	const [context, setContext] = useState(row?.context ?? "unspecified");
	const d = row?.details ?? {};
	const [importState, setImportState] = useState("");
	return (
		<form
			className="bank-edit"
			onSubmit={(e) => {
				e.preventDefault();
				const form = new FormData(e.currentTarget);
				const entry = {
					...Object.fromEntries(form),
					related: form.getAll("related"),
					conflicts: form.getAll("conflicts"),
				};
				void save({ op: "edit", id: row?.id, entry }, section, row?.id);
			}}
		>
			<h2>{row ? "Correct this fact" : "Add a proposed fact"}</h2>
			{row && <SourceLines row={row} />}
			{section === "projects" && !row && (
				<details>
					<summary>Import a permitted public GitHub repository excerpt</summary>
					<p>
						Paste one public repository JSON object. Only its name, description
						and public link are proposed. Write your own contribution
						separately.
					</p>
					<textarea aria-label="Repository JSON" maxLength={65000} rows={3} />
					<button
						type="button"
						className="light"
						onClick={(e) => {
							const form = e.currentTarget.form;
							if (!form) return;
							try {
								const repo = JSON.parse(
									form.querySelector<HTMLTextAreaElement>(
										'[aria-label="Repository JSON"]',
									)?.value || "",
								);
								if (
									repo.private !== false ||
									typeof repo.name !== "string" ||
									typeof repo.html_url !== "string" ||
									!/^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/?$/.test(
										repo.html_url,
									)
								)
									throw Error();
								for (const [key, value] of Object.entries({
									project: repo.name,
									urls: repo.html_url,
									note: repo.description,
								})) {
									const input = form.elements.namedItem(key);
									if (
										input instanceof HTMLTextAreaElement &&
										!input.value &&
										typeof value === "string"
									)
										input.value = value.slice(0, 4000);
								}
								const source = form.elements.namedItem("source");
								if (source instanceof HTMLSelectElement)
									source.value = "GitHub";
								setImportState(
									"Check the proposed metadata and write your own claim.",
								);
							} catch {
								setImportState(
									"Use a public GitHub repository JSON object or paste permitted details manually.",
								);
							}
						}}
					>
						Fill project details
					</button>
					<p aria-live="polite">{importState}</p>
				</details>
			)}
			<p>
				Use one claim per entry. Only the claim itself can become CV wording.
				Editing resets approval. Pasted evidence stays private and links are
				never fetched.
			</p>
			<div className="bank-grid">
				<label>
					Section
					<select
						name="section"
						value={section}
						onChange={(e) => setSection(e.target.value as Section)}
					>
						{order.slice(0, -1).map((s) => (
							<option key={s} value={s}>
								{sections[s]}
							</option>
						))}
					</select>
				</label>
				<label htmlFor="edit-context">
					Experience context
					<Context id="edit-context" value={context} change={setContext} />
				</label>
			</div>
			<label>
				{section === "projects"
					? "Project description and your role"
					: "Claim or corrected wording"}
				<textarea
					required
					name="text"
					rows={3}
					maxLength={4000}
					defaultValue={row?.text}
				/>
			</label>
			{(section === "skills" || section === "projects") && (
				<div className="bank-grid">
					{Object.entries(fields)
						.filter(
							([k]) =>
								["canonical", "aliases", "category"].includes(k) ===
								(section === "skills"),
						)
						.map(([k, label]) => (
							<label key={k} htmlFor={k}>
								{label}
								{section === "skills" ? (
									<input
										name={k}
										id={k}
										maxLength={300}
										defaultValue={String(d[k] ?? "")}
									/>
								) : (
									<textarea
										rows={2}
										name={k}
										id={k}
										maxLength={4000}
										defaultValue={String(d[k] ?? "")}
									/>
								)}
							</label>
						))}
					{section === "skills" && (
						<label>
							Proficiency
							<select
								name="proficiency"
								defaultValue={String(d.proficiency ?? "")}
							>
								{[
									"",
									"Theory",
									"Foundational practice",
									"Guided lab",
									"Independent project",
									"Professional",
									"Advanced demonstrated",
								].map((l) => (
									<option key={l} value={l}>
										{l || "Unspecified"}
									</option>
								))}
							</select>
						</label>
					)}
				</div>
			)}
			{section === "skills" && (
				<p>
					Professional requires employment context. Advanced requires evidence.
					Repository dependencies alone do not demonstrate your skills.
				</p>
			)}
			<label>
				Evidence source
				<select name="source" defaultValue={String(d.source ?? "Owner")}>
					{[
						"Owner",
						"GitHub",
						"Portfolio",
						"Article",
						"Architecture",
						"Demo",
						"Employment",
						"Certificate",
						"Other",
					].map((s) => (
						<option key={s}>{s}</option>
					))}
				</select>
			</label>
			<label>
				Public HTTPS evidence URLs, one per line without tracking or query
				parameters
				<textarea
					rows={2}
					maxLength={4000}
					name="urls"
					defaultValue={String(d.urls ?? "")}
				/>
			</label>
			<label>
				Evidence note or permitted excerpt from a public project
				<textarea
					name="note"
					rows={3}
					maxLength={4000}
					defaultValue={String(d.note ?? "")}
				/>
			</label>
			{rows.length > 1 && (
				<div className="bank-grid">
					{(["related", "conflicts"] as const).map((k) => (
						<label key={k} htmlFor={k}>
							{k === "related"
								? "Linked projects, jobs or evidence"
								: "Conflicting claims"}
							<select multiple size={5} name={k} defaultValue={d[k] ?? []}>
								{rows
									.filter((f) => f.id !== row?.id)
									.map((f) => (
										<option key={f.id} value={f.id}>
											{sections[f.section]} · {f.text.slice(0, 110)}
										</option>
									))}
							</select>
						</label>
					))}
				</div>
			)}
			<p>
				Hold Ctrl or Command to select several references. Mark a conflict only
				when both claims cannot be true.
			</p>
			<div className="bank-actions">
				<button type="submit">Save as unconfirmed</button>
				<button type="button" className="light" onClick={cancel}>
					Cancel
				</button>
			</div>
		</form>
	);
}

export function History({ id }: { id: string }) {
	const [records, setRecords] = useState<
		{ version: string; at: string; entry: Row }[]
	>([]);
	const [offset, setOffset] = useState(0);
	const [error, setError] = useState(false);
	return (
		<details>
			<summary>Version history</summary>
			{records.map((r) => (
				<div className="my-3" key={r.version}>
					<small>
						{new Date(r.at).toLocaleString()} · {r.entry.status} ·{" "}
						{r.entry.context}
					</small>
					<p>{r.entry.text}</p>
				</div>
			))}
			{error && <p role="alert">Sign in and try again.</p>}
			{offset >= 0 && (
				<button
					type="button"
					className="light"
					onClick={async () => {
						try {
							const result = await fetch(
								"/profile/export?fact=" +
									encodeURIComponent(id) +
									"&offset=" +
									offset,
								{ cache: "no-store" },
							);
							if (!result.ok) throw Error();
							const data = await result.json();
							setRecords([...records, ...data.records]);
							setOffset(data.more ? offset + 10 : -1);
							setError(false);
						} catch {
							setError(true);
						}
					}}
				>
					{offset ? "Earlier versions" : "Show snapshots"}
				</button>
			)}
		</details>
	);
}
