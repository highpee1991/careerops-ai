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
const worker = spawnSync(
	python,
	["services/worker/discover.py", ...process.argv.slice(2)],
	{
		stdio: "inherit",
		env: {
			...process.env,
			OWNER_ID,
			SUPABASE_PUBLISHABLE_KEY,
			OWNER_TOKEN: session.access_token,
		},
	},
);
process.exitCode = worker.status ?? 1;
