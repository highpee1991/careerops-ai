import type { Section } from "./model";
import type { Claim } from "./organized";
import styles from "./overview.module.css";

function records(rows: Claim[]) {
	const groups = new Map<string, Claim[]>();
	for (const row of rows) {
		const group = groups.get(row.record) ?? [];
		group.push(row);
		groups.set(row.record, group);
	}
	return Array.from(groups.values());
}

function employment(text: string) {
	const [first, second] = text.split("|").map((s) => s.trim());
	if (!second || /\b(?:19|20)\d{2}\b/.test(second)) return [text];
	const role =
		/\b(?:engineer|officer|manager|developer|administrator|analyst|specialist|consultant|designer|intern|technician|director|lead|architect)\b/i;
	if (role.test(first) && !role.test(second)) return [second, first];
	if (role.test(second) && !role.test(first)) return [first, second];
	return [text];
}

function Project({ group }: { group: Claim[] }) {
	const [title, ...description] = group[0].text.split("|").map((t) => t.trim());
	const repository = group.flatMap(
		(r) =>
			r.text.match(/https:\/\/github\.com\/[\w-]+\/[\w.-]+(?=$|[\s|),/])/gi) ??
			[],
	)[0];
	const bullets = group
		.slice(1)
		.filter(
			(r) =>
				!r.text.includes("https://") &&
				!/^(tech(nology)? stack|technologies|tools)\s*:/i.test(r.text),
		);
	return (
		<div className={styles.project}>
			<h3>{title}</h3>
			{description.length > 0 && <p>{description.join(" · ")}</p>}
			<ul>
				{bullets.slice(0, 4).map((r) => (
					<li key={r.id}>{r.text.replace(/^[•*-]\s+/, "")}</li>
				))}
			</ul>
			{repository && (
				<a href={repository} target="_blank" rel="noopener noreferrer">
					View project repository
				</a>
			)}
			{group.length > 5 && (
				<details>
					<summary>All project evidence</summary>
					{group.slice(1).map((r) => (
						<p key={r.id}>{r.text}</p>
					))}
				</details>
			)}
		</div>
	);
}
export default function Overview({
	rows,
	status,
	questions,
}: {
	rows: Claim[];
	status: string;
	questions: React.ReactNode;
}) {
	const part = (s: Section) => rows.filter((r) => r.section === s);
	const identity = part("identity");
	const name = identity.find((r) => r.context === "name")?.text;
	const headline = identity
		.find((r) => r.context === "other" && !/@|https?:/.test(r.text))
		?.text.split("|")[0]
		.trim();
	const summary = part("summary")
		.map((r) => r.text)
		.join(" ");
	const intro = summary.match(/^.*?[.!?](?=\s|$)/)?.[0] ?? summary;
	const jobs = records(part("employment"));
	const skills = part("skills").map((r) =>
		r.text
			.replace(/^[^:]{1,48}:\s*/, "")
			.split(/[,;|]\s*(?![^()]*\))/)
			.map((v) => v.trim())
			.filter(Boolean),
	);
	const tags = Array.from(new Set(skills.flat()));
	const preview = Array.from(
		new Set(skills.flatMap((g) => g.slice(0, 2))),
	).slice(0, 12);
	const projects = records(part("projects"));
	return (
		<div className={styles.sheet}>
			<div className={styles.top}>
				<svg
					aria-hidden="true"
					width="22"
					height="24"
					viewBox="0 0 24 24"
					fill="none"
					stroke="currentColor"
					strokeWidth="2"
					strokeLinecap="round"
				>
					<circle cx="12" cy="7" r="4" />
					<path d="M4.5 21a7.5 7.5 0 0 1 15 0" />
				</svg>
				<div>
					<h1>Master Career Profile</h1>
					<p>{[name, headline].filter(Boolean).join(" · ")}</p>
				</div>
				<span className={styles.badge} data-approved={status === "Approved"}>
					{status}
				</span>
			</div>
			{summary && (
				<div className={styles.block}>
					<h2>Professional Summary</h2>
					<p>{intro}</p>
					{summary.length > intro.length && (
						<details>
							<summary>Full summary</summary>
							<p>{summary.slice(intro.length).trim()}</p>
						</details>
					)}
				</div>
			)}
			{jobs.length > 0 && (
				<div className={styles.block}>
					<h2>Employment Experience</h2>
					<table>
						<thead>
							<tr>
								<th>Organization</th>
								<th>Role</th>
							</tr>
						</thead>
						<tbody>
							{jobs.map(([job]) => {
								const [company, role] = employment(job.text);
								return (
									<tr key={job.id}>
										<td colSpan={role ? 1 : 2}>{company}</td>
										{role && <td>{role}</td>}
									</tr>
								);
							})}
						</tbody>
					</table>
				</div>
			)}
			{tags.length > 0 && (
				<div className={styles.block}>
					<h2>Technical Skills</h2>
					<div className={styles.tags}>
						{preview.map((t) => (
							<span key={t}>{t}</span>
						))}
					</div>
					{tags.length > preview.length && (
						<details>
							<summary>All technical skills</summary>
							{part("skills").map((r) => (
								<p key={r.id}>{r.text}</p>
							))}
						</details>
					)}
				</div>
			)}
			{projects.length > 0 && (
				<div className={styles.block}>
					<h2>Featured Project</h2>
					<Project group={projects[0]} />
					{projects.length > 1 && (
						<details>
							<summary>Other projects ({projects.length - 1})</summary>
							{projects.slice(1).map((g) => (
								<Project key={g[0].id} group={g} />
							))}
						</details>
					)}
				</div>
			)}
			<div className={styles.block}>
				<h2>Questions requiring clarification</h2>
				<div className={styles.questions}>{questions}</div>
			</div>
			{(["education", "credentials", "leadership"] as const).map(
				(s) =>
					part(s).length > 0 && (
						<div key={s} className={styles.block}>
							<h2>
								{
									{
										education: "Education",
										credentials: "Certifications & Training",
										leadership: "Leadership & Transferable Skills",
									}[s]
								}
							</h2>
							{part(s).map((r) => (
								<p key={r.id}>{r.text}</p>
							))}
						</div>
					),
			)}
		</div>
	);
}
