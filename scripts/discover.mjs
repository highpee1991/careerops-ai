import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import { parseEnv } from "node:util";

const { SUPABASE_PUBLISHABLE_KEY, OWNER_ID } = parseEnv(
	readFileSync("apps/web/.env.local", "utf8"),
);
assert(OWNER_ID && SUPABASE_PUBLISHABLE_KEY, "Run npm run fixture first");
const res = await fetch(
	"http://127.0.0.1:54321/auth/v1/token?grant_type=password",
	{
		method: "POST",
		redirect: "error",
		headers: {
			apikey: SUPABASE_PUBLISHABLE_KEY,
			"Content-Type": "application/json",
		},
		body: readFileSync("private/demo-owner.json", "utf8"),
		signal: AbortSignal.timeout(10000),
	},
);
assert(res.ok, "Local sign-in failed");
const session = await res.json();
assert(session.user.id === OWNER_ID, "Incorrect local account");
const python =
	process.platform === "win32"
		? ".venv/Scripts/python.exe"
		: ".venv/bin/python";
const run = (args) =>
	spawnSync(python, args, {
		stdio: "inherit",
		env: {
			...process.env,
			OWNER_ID,
			SUPABASE_PUBLISHABLE_KEY,
			OWNER_TOKEN: session.access_token,
		},
	});
const mode = process.argv[2];
if (mode === "--providers") {
	assert(process.argv.length === 3, "Use --providers without extra arguments");
	for (const source of ["jooble", "serpapi"]) {
		const result = run([
			"services/worker/discover.py",
			"--live",
			"--source",
			source,
		]);
		if (result.status !== 0) process.exitCode = 1;
	}
} else if (mode !== "--compare")
	process.exitCode =
		run(["services/worker/discover.py", ...process.argv.slice(2)]).status ?? 1;
if (
	["--compare", "--live", "--providers", "--manual", "--alerts"].includes(mode) &&
	(mode !== "--alerts" || process.exitCode === 0)
) {
	const result = run(["services/worker/keywords.py"]);
	if (result.status !== 0) process.exitCode = 1;
}
