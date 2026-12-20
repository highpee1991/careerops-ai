import { cookies } from "next/headers";
import { notFound, redirect } from "next/navigation";
import { allowed, api } from "../../data";
import Copy from "../copy";

type Line = {
	id: string;
	line: number;
	context: string;
	text: string;
	original: string;
	matched: boolean;
};
type Packet = {
	id: string;
	state: string;
	created_at: string;
	template: string;
	profile_id: string;
	revision: string;
	rubric: string;
	automatic: boolean;
	content: {
		original?: boolean;
		lines: Line[];
		blocks: [string, string][];
		problems: string[];
		letter: string;
		letter_ids: string[];
		answers: { question: string; answer: string; id: string }[];
	};
};
type Event = { id: string; status: string; created_at: string; note: string };
const stamp = (time: string) =>
	new Date(time).toLocaleString("en-GB", { timeZone: "Africa/Lagos" });
const messages: Record<string, string> = {
	preview: "Draft saved. Check the comparison before approving.",
	export: "Private PDF and DOCX verified and saved.",
	tracked: "Status recorded.",
	blocked: "Review and approve a valid draft first.",
	confirm: "Confirm your own submission before recording Applied.",
	error:
		"Unable to save. Refresh and check the selected facts, current score and character support. No new export was authorized.",
};

export default async function PacketPage({
	params,
	searchParams,
}: {
	params: Promise<{ id: string }>;
	searchParams: Promise<{ result?: string }>;
}) {
	const token = (await cookies()).get("session")?.value;
	if (!token || !(await allowed(token))) redirect("/");
	const { id } = await params;
	if (!/^[0-9a-f-]{36}$/.test(id)) notFound();
	const { result } = await searchParams;
	const [jobs, history, tracking] = await Promise.all([
		api(`/rest/v1/ranked_discovery?id=eq.${id}`, token),
		api(
			`/rest/v1/application_packets?job_id=eq.${id}&order=created_at.desc`,
			token,
		),
		api(
			`/rest/v1/application_events?job_id=eq.${id}&order=created_at.desc`,
			token,
		),
	]);
	if (!jobs.ok || !history.ok || !tracking.ok)
		return (
			<main>Packet storage unavailable. Check the database connection.</main>
		);
	const [job] = await jobs.json();
	if (!job) notFound();
	const records: Packet[] = await history.json();
	const events: Event[] = await tracking.json();
	const current = records.filter(
		(p) =>
			p.profile_id === job.profile_id &&
			p.revision === job.revision &&
			p.rubric === job.rubric,
	);
	const packet = current[0];
	const action = `/packet/${id}/action`;
	const fields = (
		<>
			<input type="hidden" name="profile" value={job.profile_id ?? ""} />
			<input type="hidden" name="revision" value={job.revision} />
			<input type="hidden" name="rubric" value={job.rubric ?? ""} />
		</>
	);
	const j = job.current_data;
	const c = packet?.content;
	const answers = c?.answers
		.map((a) => `${a.question}\n${a.answer}`)
		.join("\n\n");
	const ready = packet?.state === "ready";
	const download = (p: Packet, ext: string) =>
		`/packet/${id}/download?version=${p.id}&format=${ext}`;
	const pair = (p: Packet) => (
		<span className="flex gap-4">
			<a href={download(p, "pdf")}>Download PDF</a>
			<a href={download(p, "docx")}>Download DOCX</a>
		</span>
	);
	return (
		<main className="profile packet">
			<a href="/">← Job discovery</a>
			<h1>Application packet</h1>
			<h2>
				{j.title} · {j.company}
			</h2>
			<p>
				{job.decision} · {job.score ? `${job.score}/100` : "No current score"} ·{" "}
				{events[0]?.status || "Not tracked"}
			</p>
			{result && messages[result] && <p role="status">{messages[result]}</p>}
			{job.decision === "Eligible" && /^https:\/\//.test(j.url) && (
				<p className="mt-4">
					<a href={j.url} target="_blank" rel="noreferrer">
						Open source application page ↗
					</a>{" "}
					· You review and submit manually.
				</p>
			)}
			{!job.score ? (
				<article>
					<p>
						Preparation requires an eligible listing with a current match.{" "}
						<a href="/profile">Review your profile and score jobs</a>.
					</p>
				</article>
			) : (
				<>
					<article>
						<h2>
							{packet
								? ready
									? "Ready to download"
									: "Draft review"
								: "Prepare your CV"}
						</h2>
						<p>
							Confirm your name and contact details in{" "}
							<a href="/profile">Career profile</a>. Matched skills appear
							first. Employment, independent projects and labs stay separate.
						</p>
						{ready && pair(packet)}
						{!packet || ready ? (
							<form method="post" action={action}>
								{fields}
								<button type="submit" name="action" value="preview">
									{ready
										? "Start another version"
										: "Build draft from verified facts"}
								</button>
							</form>
						) : null}
					</article>
					{packet && c && (
						<>
							<article>
								<small>
									{packet.template} · {packet.id.slice(0, 8)} ·{" "}
									{stamp(packet.created_at)} Lagos
								</small>
								<h2>CV preview</h2>
								{c.problems.map((problem, i) => (
									<p role="alert" key={problem + String(i)}>
										{problem}
									</p>
								))}
								<div className="my-5">
									{c.blocks.map(([kind, text], i) => (
										<div
											key={text + String(i)}
											className={
												kind === "section" ||
												kind === "entry" ||
												kind === "heading" ||
												kind === "name"
													? "font-bold mt-4 text-emerald-900"
													: "my-2 wrap-anywhere"
											}
										>
											{text}
										</div>
									))}
								</div>
								{ready && <Copy text={c.blocks.map((b) => b[1]).join("\n")} />}
							</article>
							<article>
								{c.original ? (
									<p>
										Source layout · Only the order of skills and bullets
										changes. Your original wording stays intact.
									</p>
								) : (
									<>
										<h2>Original and tailored wording</h2>
										<p>
											Compare each source line with the saved version. Use only
											verified facts. Unsupported edits remain blocked. Start a
											fresh draft to restore omitted facts.
										</p>
										<form action={action} method="post">
											{fields}
											<input type="hidden" name="editing" value="1" />
											{c.lines.map((l) => (
												<div
													key={l.id}
													className="py-4 border-b border-slate-200"
												>
													<small>
														Line {l.line} · {l.context} ·{" "}
														{l.matched ? "Matched" : "Supporting"} ·{" "}
														<a href={`/profile?section=evidence#fact-${l.id}`}>
															Fact {l.id.slice(0, 8)}
														</a>
													</small>
													<p className="wrap-anywhere">
														{l.text !== l.original ? (
															<>
																<del>{l.original}</del>
																<br />
																<ins>{l.text}</ins>
															</>
														) : (
															l.original
														)}
													</p>
													{!ready && (
														<>
															<label>
																<input
																	type="checkbox"
																	name="include"
																	value={l.id}
																	defaultChecked
																/>
																Include in this version
															</label>
															<textarea
																aria-label={`Tailored line ${l.line}`}
																name={`text-${l.id}`}
																readOnly={["name", "contact"].includes(
																	l.context,
																)}
																defaultValue={l.text}
															/>
															{!["name", "contact"].includes(l.context) && (
																<label>
																	<input
																		type="checkbox"
																		name="answer"
																		value={l.id}
																		defaultChecked={c.answers.some(
																			(a) => a.id === l.id,
																		)}
																	/>
																	Use as a screening answer
																</label>
															)}
														</>
													)}
												</div>
											))}
											{!ready && (
												<>
													<p>
														Supported edits include removing a bullet or leading
														“I” and adjusting final punctuation. Save edits
														before approving.
													</p>
													<button name="action" type="submit" value="preview">
														Save changes to a new draft
													</button>
												</>
											)}
										</form>
									</>
								)}
							</article>
							<article>
								<h2>Cover letter draft</h2>
								<p className="whitespace-pre-wrap wrap-anywhere">{c.letter}</p>
								<small>
									Supporting facts ·{" "}
									{c.letter_ids.map((k) => k.slice(0, 8)).join(", ")}
								</small>
								<h2 className="mt-5">Screening answers</h2>
								<p className="whitespace-pre-wrap">
									{answers ||
										"No answers selected. Leave salary, visa and authorization questions for manual review."}
								</p>
								{ready && (
									<Copy
										text={[c.letter, answers].filter(Boolean).join("\n\n")}
									/>
								)}
								{!ready && !c.problems.length && (
									<form action={action} method="post">
										{fields}
										<input type="hidden" name="draft" value={packet.id} />
										<label>
											<input
												name="approved"
												value="yes"
												type="checkbox"
												required
											/>
											I approve this saved wording and the selected answers.
											Unsaved edits will not be exported.
										</label>
										<button type="submit" name="action" value="export">
											Approve and generate both files
										</button>
									</form>
								)}
							</article>
						</>
					)}
					{packet && !ready && (
						<form method="post" action={action}>
							{fields}
							<button type="submit" name="action" value="preview">
								Reset to verified facts
							</button>
						</form>
					)}
				</>
			)}
			<article>
				<h2>Private CV versions</h2>
				{records
					.filter((p) => p.state === "ready")
					.map((p) => (
						<div key={p.id} className="py-3">
							<p>
								{stamp(p.created_at)} · {p.template} ·{" "}
								{p.automatic ? "Automatic" : "Approved"} ·{" "}
								{p.id === packet?.id ? "Current" : "Historical"}
							</p>
							{pair(p)}
						</div>
					))}
				{!records.some((p) => p.state === "ready") && (
					<p>No approved files yet.</p>
				)}
			</article>
			<article>
				<h2>Application history</h2>
				<form method="post" action={action}>
					<label>
						Status{" "}
						<select name="status" defaultValue={events[0]?.status || "saved"}>
							{[
								"saved",
								"preparing",
								"ready",
								"applied",
								"interview",
								"offer",
								"rejected",
								"archived",
							].map((s) => (
								<option value={s} key={s}>
									{s}
								</option>
							))}
						</select>
					</label>
					<label>
						Private note
						<textarea name="note" maxLength={1000} />
					</label>
					<label>
						<input name="confirmed" type="checkbox" value="yes" />
						For Applied only, I confirm I submitted the application myself.
					</label>
					<button type="submit" name="action" value="event">
						Record status
					</button>
				</form>
				{events.map((e) => (
					<p key={e.id}>
						{stamp(e.created_at)} Lagos · {e.status} · {e.note}
					</p>
				))}
			</article>
		</main>
	);
}
