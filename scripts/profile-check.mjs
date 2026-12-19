// Run only against the dedicated, disposable Phase C stack.
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { setTimeout as wait } from "node:timers/promises";

const win = process.platform === "win32";
const args = ["status", "--workdir", "private/phase-c-check", "-o", "json"];
const cli = spawnSync(
	win ? "cmd.exe" : "supabase",
	win ? ["/d", "/c", `supabase ${args.join(" ")}`] : args,
	{ encoding: "utf8", env: { ...process.env, DO_NOT_TRACK: "1" } },
);
assert(cli.status === 0, "Start the separate Phase C test stack first");
const {
	API_URL: url,
	ANON_KEY: key,
	SERVICE_ROLE_KEY: admin,
} = JSON.parse(cli.stdout);
assert(url === "http://127.0.0.1:55321" && admin && key);
const call = (path, token, body) =>
	fetch(url + path, {
		method: body ? "POST" : "GET",
		redirect: "error",
		headers: {
			apikey: token === admin ? admin : key,
			Authorization: `Bearer ${token}`,
			"Content-Type": "application/json",
			Prefer: "resolution=ignore-duplicates",
		},
		body: body && JSON.stringify(body),
	});
async function identity(label) {
	const path = `private/phase-c-check/${label}.json`;
	if (!existsSync(path))
		writeFileSync(
			path,
			JSON.stringify({
				email: `${label}@example.com`,
				password: randomBytes(20).toString("hex"),
			}),
			{ flag: "wx", mode: 0o600 },
		);
	const creds = JSON.parse(readFileSync(path, "utf8"));
	await call("/auth/v1/admin/users", admin, { ...creds, email_confirm: true });
	const auth = await call("/auth/v1/token?grant_type=password", key, creds);
	assert(auth.ok, "Synthetic sign-in failed");
	const session = await auth.json();
	return { id: session.user.id, token: session.access_token, creds };
}
const a = await identity("career-test"),
	b = await identity("other-test");
assert((await call("/rest/v1/app_owner", admin, { owner_id: a.id })).ok);
const rows = async (table, token = a.token) => {
	const result = await call(`/rest/v1/${table}`, token);
	assert(result.ok, `${table} read failed`);
	return result.json();
};
const current = async () => (await rows("current_profile"))[0];
const items = [
	"Docker required.",
	"Linux required.",
	"Linux required in a lab.",
].map((description, i) => ({
	external_id: String(i),
	identity: `demo${i}`,
	company: "Demo",
	title: `Test DevOps ${i}`,
	canonical: `https://example.com/${i}`,
	url: `https://example.com/${i}`,
	location: "Nigeria",
	rule: i === 2 ? "Verify location" : "Eligible",
	early: new Date().toISOString(),
	late: new Date().toISOString(),
	closed: false,
	description,
}));
assert(
	(
		await call("/rest/v1/rpc/record_listings", a.token, {
			provider: "manual",
			items,
		})
	).ok,
);
const base = "http://127.0.0.1:3280";
const server = spawn(
	process.execPath,
	[
		"../../node_modules/next/dist/bin/next",
		"start",
		"-H",
		"127.0.0.1",
		"-p",
		"3280",
	],
	{
		cwd: "apps/web",
		stdio: "inherit",
		env: {
			...process.env,
			CAREEROPS_TEST_STACK: "1",
			SUPABASE_URL: url,
			SUPABASE_PUBLISHABLE_KEY: key,
			OWNER_ID: a.id,
		},
	},
);
try {
	for (let i = 0; i < 40; i++) {
		if (server.exitCode !== null) throw Error("Test server failed");
		if (await fetch(base).catch(() => null)) break;
		await wait(500);
	}
	const get = async (path, token = a.token) =>
		fetch(base + path, {
			headers: { cookie: `session=${token}` },
			redirect: "manual",
		});
	const submit = async (form, token = a.token) =>
		fetch(`${base}/profile/action`, {
			method: "POST",
			redirect: "manual",
			headers: { cookie: `session=${token}`, origin: base },
			body: form,
		});
	assert.equal((await get("/profile", b.token)).status, 307);
	const cv = new FormData();
	cv.set("action", "import");
	cv.set("parent", (await current())?.id ?? "");
	cv.set("cv", new Blob(["Skills: Linux\nDocker"]), "fictional.txt");
	assert.equal((await submit(cv, b.token)).status, 403);
	const imported = await submit(cv);
	assert(
		imported.headers.get("location")?.includes("saved=1"),
		`Import failed: ${imported.status} ${imported.headers.get("location")}`,
	);
	const first = await current();
	assert(first.facts.length === 2 && first.facts.every((f) => !f.verified));
	assert((await (await get("/profile")).text()).includes("Skills: Linux"));
	const file = `/storage/v1/object/career-masters/${first.master}`;
	assert((await call(file, a.token)).ok);
	assert(!(await call(file, b.token)).ok);
	assert(!(await call(file, a.token, { replace: true })).ok);
	const id = first.facts[0].id;
	const reviewed = await submit(
		new URLSearchParams({
			action: "review",
			parent: first.id,
			confirmed: id,
			[`context-${id}`]: "skills",
		}),
	);
	assert(
		reviewed.headers.get("location")?.includes("saved=1"),
		"Review failed",
	);
	const next = await current();
	assert(
		next.parent_id === first.id &&
			next.facts[0].verified &&
			!next.facts[1].verified,
	);
	const form = new URLSearchParams({ action: "score", parent: next.id });
	for (let i = 0; i < 2; i++)
		assert(
			(await submit(form)).headers.get("location")?.includes("ranked=2"),
			"Scoring failed",
		);
	const matches = await rows(`job_matches?profile_id=eq.${next.id}`);
	assert.deepEqual(
		matches.map((m) => m.score).sort((x, y) => x - y),
		[1, 100],
	);
	for (const table of [
		"job_matches",
		"profile_versions",
		"current_profile",
		"ranked_discovery",
	])
		assert.deepEqual(await rows(table, b.token), []);
	const sample = matches[0];
	assert(
		(
			await call("/rest/v1/job_matches", a.token, {
				profile_id: next.id,
				job_id: sample.job_id,
				revision: sample.revision,
				rubric: "alternate",
				report: {},
				score: 33,
			})
		).ok,
	);
	assert((await rows("ranked_discovery")).some((r) => r.score === 33));
	assert(
		(await submit(form)).headers.get("location")?.includes("ranked=2"),
		"Cached rubric selection failed",
	);
	assert(!(await rows("ranked_discovery")).some((r) => r.score === 33));
	const page = await (await get("/")).text();
	assert(
		page.includes("100") &&
			page.indexOf("Test DevOps 1") < page.indexOf("Test DevOps 0") &&
			page.includes("Mandatory gaps"),
	);
	await submit(new URLSearchParams({ action: "review", parent: next.id }));
	assert((await rows("ranked_discovery")).every((row) => row.score === null));
	console.log(
		"PASS private upload, immutable original, owner isolation, draft review, score order, evidence, rerun and invalidation",
	);
} finally {
	server.kill();
}
