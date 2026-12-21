// Local only. Keep the admin key inside this process and out of Next.js.

import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { setTimeout as wait } from "node:timers/promises";

const win = process.platform === "win32";
const cli = spawnSync(
	win ? "cmd.exe" : "supabase",
	win ? ["/d", "/c", "supabase status -o json"] : ["status", "-o", "json"],
	{ encoding: "utf8", env: { ...process.env, DO_NOT_TRACK: "1" } },
);
if (cli.status !== 0)
	throw Error("Start local Supabase before importing fixtures");
const config = JSON.parse(cli.stdout);
const url = "http://127.0.0.1:54321";
const admin = config.SERVICE_ROLE_KEY;
const key = config.ANON_KEY;
assert(
	config.API_URL === url && admin && key,
	"Unexpected local CLI configuration",
);
async function call(path, token, body, extra = {}) {
	const apiKey = token === admin ? admin : key;
	return fetch(url + path, {
		method: body ? "POST" : "GET",
		redirect: "error",
		signal: AbortSignal.timeout(10000),
		headers: {
			apikey: apiKey,
			Authorization: `Bearer ${token || apiKey}`,
			"Content-Type": "application/json",
			...extra,
		},
		body: body ? JSON.stringify(body) : undefined,
	});
}
async function ok(response) {
	const r = await response;
	if (!r.ok)
		console.error(
			"Service code",
			(
				await r
					.clone()
					.json()
					.catch(() => ({}))
			).error_code,
		);
	if (!r.ok)
		throw Error(`Local request failed: ${new URL(r.url).pathname} ${r.status}`);
	return r;
}
mkdirSync("private", { recursive: true });
async function account(name) {
	const path = `private/${name}.json`;
	if (!existsSync(path))
		writeFileSync(
			path,
			JSON.stringify({
				email: `${name}@example.com`,
				password: randomBytes(24).toString("hex"),
			}),
			{ flag: "wx", mode: 0o600 },
		);
	const creds = JSON.parse(readFileSync(path, "utf8"));
	const create = await call("/auth/v1/admin/users", admin, {
		...creds,
		email_confirm: true,
	});
	if (![422, 409].includes(create.status)) await ok(create);
	const session = await (
		await ok(call("/auth/v1/token?grant_type=password", null, creds))
	).json();
	return { id: session.user.id, token: session.access_token, creds };
}
const owner = await account("demo-owner");
await ok(
	call(
		"/rest/v1/app_owner",
		admin,
		{ owner_id: owner.id },
		{ Prefer: "resolution=ignore-duplicates" },
	),
);
const identities = await (
	await ok(call("/rest/v1/app_owner", owner.token))
).json();
assert(
	identities.length === 1 && identities[0].owner_id === owner.id,
	"Local owner mismatch",
);
const env = {
	OWNER_ID: owner.id,
	SUPABASE_URL: url,
	SUPABASE_PUBLISHABLE_KEY: key,
};
const file = "apps/web/.env.local";
const contents = `${Object.entries(env)
	.map(([k, v]) => `${k}=${v}`)
	.join("\n")}\n`;
if (existsSync(file))
	assert(
		readFileSync(file, "utf8") === contents,
		"Existing local web configuration differs",
	);
else writeFileSync(file, contents, { flag: "wx", mode: 0o600 });
async function seed() {
	const python = win ? ".venv/Scripts/python.exe" : ".venv/bin/python";
	const worker = spawnSync(python, ["services/worker/worker.py", "seed"], {
		stdio: "inherit",
		env: { ...process.env, ...env, OWNER_TOKEN: owner.token },
	});
	assert.equal(worker.status, 0);
	return (await ok(call("/rest/v1/jobs?order=source_key", owner.token))).json();
}
const rows = await seed();
assert.equal(rows.length, 2);
console.log("Local owner credentials saved under private/demo-owner.json");
if (process.argv[2] === "test") {
	assert.deepEqual(await seed(), rows);
	const signup = await call("/auth/v1/signup", null, {
		email: "demo-closed@example.com",
		password: randomBytes(24).toString("hex"),
	});
	assert(
		!signup.ok && (await signup.json()).error_code === "signup_disabled",
		"Expected signup to be disabled",
	);
	const other = await account("demo-secondary");
	const path = `/storage/v1/object/career-private/${owner.id}/sample.json`;
	await ok(
		call(path, owner.token, { synthetic: true }, { "x-upsert": "true" }),
	);
	await ok(call(path, owner.token));
	for (const token of [null, other.token]) {
		const read = await call("/rest/v1/jobs", token);
		if (read.ok) assert.deepEqual(await read.json(), []);
		else assert([401, 403].includes(read.status));
		for (const id of [owner.id, other.id]) {
			const write = await call("/rest/v1/jobs", token, {
				...rows[0],
				id: crypto.randomUUID(),
				source_key: "denied",
				owner_id: id,
			});
			assert([401, 403].includes(write.status));
			const upload = await call(
				`/storage/v1/object/career-private/${id}/denied.json`,
				token,
				{ synthetic: true },
			);
			assert([400, 401, 403].includes(upload.status));
		}
		const download = await call(path, token);
		assert([400, 401, 403, 404].includes(download.status));
	}
	console.log("PASS replay, row and private object access");
	const base = "http://127.0.0.1:3278";
	const web = spawn(
		process.execPath,
		[
			"../../node_modules/next/dist/bin/next",
			"start",
			"-H",
			"127.0.0.1",
			"-p",
			"3278",
		],
		{ cwd: "apps/web", stdio: "inherit" },
	);
	try {
		for (let i = 0; i < 60; i++) {
			if (web.exitCode !== null) throw Error("Web startup failed");
			if (await fetch(base).catch(() => null)) break;
			await wait(500);
		}
		const page = async (cookie) =>
			(await ok(fetch(base, { headers: { cookie } }))).text();
		const post = (fields, cookie = "") =>
			fetch(`${base}/session`, {
				method: "POST",
				redirect: "manual",
				headers: { origin: base, cookie },
				body: new URLSearchParams(fields),
			});
		assert(!(await page("")).includes(rows[0].title));
		assert(!(await page(`session=${other.token}`)).includes(rows[0].title));
		assert(!(await post(other.creds)).headers.has("set-cookie"));
		const login = await post(owner.creds);
		assert.equal(login.status, 303);
		assert.equal(new URL(login.headers.get("location"), base).origin, base);
		assert(login.headers.get("set-cookie")?.includes("HttpOnly"));
		const cookie = login.headers.get("set-cookie")?.split(";")[0];
		assert(cookie?.startsWith("session="), "Owner sign-in failed");
		const html = await page(cookie);
		assert(
			!html.includes(admin) &&
				!html.includes(owner.creds.password) &&
				!html.includes(cookie.slice(8)),
		);
		assert(html.includes("Job dashboard") && html.includes("Follow-ups due"));
		for (const row of rows) assert(!html.includes(row.title));
		const logout = await post({ logout: "1" }, cookie);
		assert(logout.headers.get("set-cookie")?.startsWith("session=;"));
		assert(!(await page("session=")).includes(rows[0].title));
		console.log("PASS sign-in, dashboard and sign-out");
	} finally {
		web.kill();
	}
}
