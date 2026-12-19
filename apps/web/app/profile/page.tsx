import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { allowed, api } from "../data";

type Fact = {
	id: string;
	line: number;
	text: string;
	style?: string;
	kind: string;
	verified: boolean;
	context: string;
};
type Profile = { id: string; created_at: string; facts: Fact[] };
const errors: Record<string, string> = {
	size: "Choose a nonempty file up to 1 MiB.",
	context: "Choose the context for every checked fact.",
	worker:
		"Could not finish. Reload and check the file, evidence context or worker settings. Scanned and encrypted PDFs are unsupported.",
	provider: "Explicit permission is required.",
};
export default async function ProfilePage({
	searchParams,
}: {
	searchParams: Promise<Record<string, string>>;
}) {
	const token = (await cookies()).get("session")?.value;
	if (!token || !(await allowed(token))) redirect("/");
	const res = await api(
		"/rest/v1/current_profile?select=id,created_at,facts",
		token,
	);
	if (!res.ok) return <main>Profile unavailable. Check local migrations.</main>;
	const [p]: Profile[] = await res.json();
	const confirmed = p?.facts.filter((f) => f.verified).length || 0;
	const query = await searchParams;
	const parent = <input type="hidden" name="parent" value={p?.id || ""} />;
	return (
		<main className="profile">
			<a href="/">← Job discovery</a>
			<h1>Career profile</h1>
			<p>
				Upload once to compare job keywords locally. Confirm your original for
				evidence scoring and exports. Missing tools stay out of your CV.
			</p>
			{query.error && (
				<p role="alert">{errors[query.error] || "Request failed."}</p>
			)}
			{query.saved && (
				<p role="status">
					Profile saved. <a href="/">View keyword matches →</a>
				</p>
			)}
			{query.ranked !== undefined && (
				<p role="status">
					{query.ranked} ranked · {query.pending} pending · {query.failed}{" "}
					failed or blocked · {query.generated || "0"} new CV pairs.{" "}
					<a href="/">View matches →</a>
				</p>
			)}
			<article className="my-5">
				<form
					action="/profile/action"
					method="post"
					encType="multipart/form-data"
				>
					{parent}
					<input type="hidden" name="action" value="import" />
					<h2>{p ? "Import a new version" : "Import your CV"}</h2>
					<label>
						PDF with selectable text, DOCX or UTF-8 TXT · 1 MiB maximum
						<input type="file" name="cv" required accept=".pdf,.docx,.txt" />
					</label>
					<p className="my-3">
						Each upload starts a fresh draft. Earlier versions are retained.
					</p>
					<button type="submit">Upload and compare jobs</button>
				</form>
			</article>
			{p && (
				<>
					<article>
						<h2>
							{confirmed ? "Confirmed profile" : "Your CV is ready to compare"}
						</h2>
						<a href="/">See keyword matches →</a>
						{!confirmed &&
							(p.facts[0].style === "name" ||
								(p.facts[0].style === undefined &&
									p.facts.some((f) => f.text === "TECHNICAL SKILLS"))) && (
								<form className="my-4" action="/profile/action" method="post">
									{parent}
									<p>
										Keep your headings, dates, roles and projects. Relevant
										skills and bullets move up within their own groups. Original
										wording stays intact.
									</p>
									<p>
										Confirm only if the original file is accurate. Scoring can
										generate up to ten private document pairs daily for eligible
										roles scoring 75 or more with no mandatory gaps.
									</p>
									<button name="action" value="confirm" type="submit">
										I confirm my original CV · Score jobs
									</button>
								</form>
							)}
						<p>
							Version {p.id.slice(0, 8)} ·{" "}
							{new Date(p.created_at).toLocaleString("en-GB", {
								timeZone: "Africa/Lagos",
							})}{" "}
							Lagos
						</p>
						<p className="my-3">
							Your original stays private. Nothing is submitted to employers.
						</p>
						{confirmed > 0 && (
							<>
								<form action="/profile/action" method="post">
									{parent}
									<button type="submit" name="action" value="score">
										Score eligible jobs locally
									</button>
								</form>
								<details className="mt-4">
									<summary>Optional OpenAI extraction</summary>
									<form action="/profile/action" method="post">
										{parent}
										<label>
											<input
												type="checkbox"
												required
												name="consent"
												value="yes"
											/>{" "}
											Allow approved job descriptions to go to OpenAI for this
											run. Charges may apply. Requires private configuration. CV
											facts stay local.
										</label>
										<button type="submit" name="action" value="external">
											Run configured provider
										</button>
									</form>
								</details>
							</>
						)}
					</article>
					<details className="mt-4">
						<summary>
							Optional manual review · switches to the standard template
						</summary>
						<form method="post" action="/profile/action">
							{parent}
							<input type="hidden" name="action" value="review" />
							<h2 className="mt-8">Review extracted lines</h2>
							<p>
								Check only accurate statements and choose their context. Leave
								headings and uncertain claims unchecked. For exports, confirm
								one name and at least one contact line with their own contexts.
								Scoring can generate up to 10 private CV pairs per day for
								eligible matches at 75 or above. Unchecking a fact removes its
								approval in the next version.
							</p>
							{p.facts.map((f) => (
								<article className="my-3" key={f.id} id={`fact-${f.id}`}>
									<small>
										Line {f.line} · {f.kind} ·{" "}
										{f.verified ? "Verified" : "Draft"}
									</small>
									<label className="wrap-anywhere">
										<input
											type="checkbox"
											name="confirmed"
											value={f.id}
											defaultChecked={f.verified}
										/>
										{f.text}
									</label>
									<select
										name={`context-${f.id}`}
										defaultValue={f.context}
										aria-label={`Evidence context for line ${f.line}`}
									>
										{[
											"unspecified",
											"name",
											"contact",
											"employment",
											"project",
											"lab",
											"skills",
											"education",
											"certification",
											"other",
										].map((c) => (
											<option key={c} value={c}>
												{c === "unspecified" ? "Choose context" : c}
											</option>
										))}
									</select>
								</article>
							))}
							<div className="sticky bottom-0 py-4 bg-white text-center">
								<button type="submit">Save confirmed facts</button>
							</div>
						</form>
					</details>
				</>
			)}
		</main>
	);
}
