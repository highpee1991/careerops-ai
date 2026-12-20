import { cookies } from "next/headers";
import { redirect } from "next/navigation";
import { allowed, api } from "../data";
import type { Profile } from "./model";
import Organized from "./organized";
import Review from "./review";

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
		"/rest/v1/current_profile?select=id,parent_id,created_at,facts,preferences",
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
				Review the claims behind your scores and application documents. Only
				confirmed evidence can be used in a CV. Keyword coverage may include
				drafts and is not a fit score.
			</p>
			{query.error && (
				<p role="alert">{errors[query.error] || "Request failed."}</p>
			)}
			{query.comparison === "pending" && (
				<p role="alert">
					Your decisions were saved. Keyword comparison is pending. Run npm.cmd
					run compare locally to refresh it.
				</p>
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
			{p && (
				<>
					<Organized key={p.id} parent={p.id} />
					{!confirmed && !query.layout && (
						<p>
							<a href="/profile?layout=original">
								Review original layout options
							</a>
						</p>
					)}
					<details id="manual" open={!!query.section}>
						<summary>
							Evidence editor, decisions, history and career preferences
						</summary>
						<Review profile={p} initial={query.section} />
					</details>
					<p className="my-4">
						Individual review uses the standard layout. Earlier versions and
						your original file stay private. Saving changes requires fresh
						scoring.
					</p>
				</>
			)}
			<details open={!p}>
				<summary>
					{p ? "Replace master CV with a new draft" : "Import your first CV"}
				</summary>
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
							Each upload replaces the active facts, including additions.
							Earlier versions are retained. Do not upload a tailored CV.
						</p>
						<button type="submit">Upload and compare jobs</button>
					</form>
				</article>
			</details>
			{p && (
				<article>
					<h2>
						{confirmed ? "Confirmed profile" : "Your CV is ready to compare"}
					</h2>
					<a href="/">See keyword matches →</a>
					{query.layout === "original" &&
						!confirmed &&
						!p.facts.some((f) => f.reviewed || f.details?.section) &&
						(p.facts[0].style === "name" ||
							(p.facts[0].style === undefined &&
								p.facts.some((f) => f.text === "TECHNICAL SKILLS"))) && (
							<form className="my-4" action="/profile/action" method="post">
								{parent}
								<p>
									Keep your headings, dates, roles and projects. Relevant skills
									and bullets move up within their own groups. Original wording
									stays intact.
								</p>
								<p>
									This confirms every original line. Use only after reviewing
									the entire original. Scoring can generate up to ten private
									document pairs daily for eligible roles scoring 75 or more
									with no mandatory gaps.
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
			)}
		</main>
	);
}
