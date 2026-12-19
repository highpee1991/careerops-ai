import assert from "node:assert/strict";
import { spawn } from "node:child_process";
import { setTimeout as wait } from "node:timers/promises";

const base = "http://127.0.0.1:3279";
const server = spawn(
	process.execPath,
	[
		"../../node_modules/next/dist/bin/next",
		"start",
		"-H",
		"127.0.0.1",
		"-p",
		"3279",
	],
	{
		cwd: "apps/web",
		stdio: "inherit",
		env: {
			...process.env,
			OWNER_ID: "",
			SUPABASE_URL: "",
			SUPABASE_PUBLISHABLE_KEY: "",
		},
	},
);
try {
	for (let i = 0; i < 60; i++) {
		assert.equal(server.exitCode, null);
		if (await fetch(base).catch(() => null)) break;
		await wait(500);
	}
	const res = await fetch(base, { headers: { cookie: "session=invalid" } });
	assert.equal(res.status, 200);
	const html = await res.text();
	assert.match(html, /Sign in/);
	assert.doesNotMatch(html, /Pine Ridge Labs|Orbit Works/);
	const post = (origin) =>
		fetch(`${base}/session`, {
			method: "POST",
			redirect: "manual",
			headers: { origin },
			body: new URLSearchParams({
				email: "demo@example.com",
				password: "invalid",
			}),
		});
	assert.equal((await post("https://example.invalid")).status, 403);
	const denied = await post(base);
	assert.equal(denied.status, 303);
	assert(!denied.headers.has("set-cookie"));
	assert.match(denied.headers.get("location"), /error=offline/);
	console.log(
		"PASS signed-out rendering, missing configuration and cross-origin denial",
	);
} finally {
	server.kill();
}
