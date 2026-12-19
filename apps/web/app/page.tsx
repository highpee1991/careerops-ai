import { cookies } from "next/headers";
import { allowed, api } from "./data";
import Discovery from "./discovery";

type Job = {
	id: string;
	title: string;
	company: string;
	location: string;
	skills: string[];
};
async function load(token?: string): Promise<Job[] | null | "offline"> {
	if (!token) return null;
	try {
		if (!(await allowed(token))) return null;
	} catch {
		return null;
	}
	try {
		const res = await api(
			"/rest/v1/jobs?select=id,title,company,location,skills&synthetic=eq.true&order=source_key",
			token,
		);
		return res.ok ? await res.json() : "offline";
	} catch {
		return "offline";
	}
}
export default async function Home({
	searchParams,
}: {
	searchParams: Promise<{ error?: string; view?: string; page?: string }>;
}) {
	const error = (await searchParams).error;
	const token = (await cookies()).get("session")?.value;
	const jobs = await load(token);
	if (!jobs || !token)
		return (
			<main>
				<section>
					<small>OWNER ACCESS</small>
					<h1>Sign in</h1>
					<p>Sign in with your local owner account.</p>
					<form method="post" action="/session">
						<label>
							Email
							<input
								required
								type="email"
								name="email"
								autoComplete="username"
							/>
						</label>
						<label>
							Password
							<input
								required
								type="password"
								name="password"
								autoComplete="current-password"
							/>
						</label>
						{error && (
							<p role="alert">
								{error === "offline"
									? "Local service unavailable."
									: "Owner access denied."}
							</p>
						)}
						<button className="mt-6 w-full" type="submit">
							Open workspace →
						</button>
					</form>
				</section>
			</main>
		);
	return (
		<main>
			<div className="flex items-center justify-between">
				<small>PRIVATE WORKSPACE</small>
				<form action="/session" method="post">
					<button type="submit" name="logout">
						Sign out
					</button>
				</form>
			</div>
			<Discovery token={token} params={await searchParams} />
			<details className="mt-10">
				<summary>SYNTHETIC DATA · Demo workspace</summary>
				{jobs === "offline" ? (
					<p role="alert">Could not load jobs. Check local Supabase.</p>
				) : (
					<>
						<p>
							{jobs.length
								? jobs.length +
									" sample vacancies · Skills identified by the mock worker"
								: "No sample vacancies imported yet."}
						</p>
						<div className="grid gap-4 mt-8 md:grid-cols-2">
							{jobs.map((job) => (
								<article key={job.id}>
									<small>{job.company}</small>
									<h2>{job.title}</h2>
									<p>{job.location}</p>
									<ul className="flex flex-wrap gap-2 mt-5">
										{job.skills.map((s) => (
											<li key={s}>{s}</li>
										))}
									</ul>
								</article>
							))}
						</div>
					</>
				)}
			</details>
		</main>
	);
}
