import { cookies } from "next/headers";
import { allowed } from "./data";
import Discovery from "./discovery";

import { Applications, Summary } from "./tracker";
export default async function Home({
	searchParams,
}: {
	searchParams: Promise<Record<string, string | undefined>>;
}) {
	const error = (await searchParams).error;
	const token = (await cookies()).get("session")?.value;
	const params = await searchParams;
	const tracking = params.tab === "applications";
	const jobs = token && (await allowed(token).catch(() => false));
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
		<main className="discovery workspace">
			<div className="next-step">
				<h1>Job dashboard</h1>
				<form action="/session" method="post">
					<button type="submit" name="logout">
						Sign out
					</button>
				</form>
			</div>
			<nav aria-label="Workspace" className="toolbar">
				<a href="/" aria-current={!tracking ? "page" : undefined}>
					Jobs
				</a>
				<a
					href="/?tab=applications"
					aria-current={tracking ? "page" : undefined}
				>
					Applications
				</a>
				<a href="/discovery#capture">Add job</a>
				<a href="/discovery">Sources</a>
				<a href="/profile">Career profile</a>
			</nav>
			<Summary token={token} />
			{tracking ? (
				<Applications token={token} params={params} />
			) : (
				<Discovery token={token} params={params} />
			)}
		</main>
	);
}
