// Run only against the dedicated, disposable Phase D.1 stack.
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { resolve } from "node:path";
import { readFileSync, writeFileSync } from "node:fs";
import { setTimeout as wait } from "node:timers/promises";

const win = process.platform === "win32";
const stack = "private/phase-d1-check";
const args = ["status", "--workdir", stack, "-o", "json"];
const cli = spawnSync(
	win ? "cmd.exe" : "supabase",
	win ? ["/d", "/c", `supabase ${args.join(" ")}`] : args,
	{ encoding: "utf8", env: { ...process.env, DO_NOT_TRACK: "1" } },
);
assert(cli.status === 0, "Start the separate Phase D.1 test stack first");
const { API_URL: url, ANON_KEY: key } = JSON.parse(cli.stdout);
assert(url === "http://127.0.0.1:55321" && key);
const base = "http://127.0.0.1:3280";
const startServer = () =>
	spawn(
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

const login = await fetch(url + "/auth/v1/token?grant_type=password", {
	method: "POST",
	headers: { apikey: key, "Content-Type": "application/json" },
	body: readFileSync(stack + "/career-test.json", "utf8"),
});
assert(login.ok);
const creds = await login.json(),
	a = { id: creds.user.id };
const rows = async (path) => {
	const response = await fetch(url + "/rest/v1/" + path, {
		headers: { apikey: key, Authorization: "Bearer " + creds.access_token },
	});
	assert(response.ok);
	return response.json();
};
const current = async () => (await rows("current_profile"))[0];
if (!process.argv.includes("--tracker")) assert(
	(await rows("ranked_discovery?decision=eq.Eligible&select=id")).length,
	"Need eligible synthetic jobs",
);
assert(!(await fetch(base).catch(() => null)), "Test port occupied");
const server = startServer();
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
const chrome = process.argv[2] === "chrome";
const exe = chrome
	? "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
	: "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";

const profile = mkdtempSync(join(tmpdir(), "careerops-browser-"));
const child = spawn(
	exe,
	[
		"--headless=new",
		"--no-first-run",
		"--no-default-browser-check",
		"--disable-background-networking",
		"--disable-sync",
		"--user-data-dir=" + profile,
		"--remote-debugging-pipe",
		"about:blank",
	],
	{ windowsHide: true, stdio: ["ignore", "ignore", "ignore", "pipe", "pipe"] },
);
let seq = 0,
	buffer = "";
const pending = new Map();
child.stdio[4].setEncoding("utf8").on("data", (part) => {
	buffer += part;
	const lines = buffer.split("\0");
	buffer = lines.pop();
	for (const line of lines) {
		const msg = JSON.parse(line);
		if (pending.has(msg.id)) pending.get(msg.id)(msg);
	}
});
function send(method, params = {}, sessionId) {
	const id = ++seq;
	return new Promise((ok, fail) => {
		const timer = setTimeout(
			() => fail(Error("Browser timed out at " + method)),
			12000,
		);
		pending.set(id, (m) => {
			clearTimeout(timer);
			pending.delete(id);
			if (m.error) fail(Error(m.error.message));
			else ok(m.result);
		});
		child.stdio[3].write(
			JSON.stringify({ id, method, params, sessionId }) + "\0",
		);
	});
}
const attach = async (targetId) =>
	(await send("Target.attachToTarget", { targetId, flatten: true })).sessionId;
const evaluate = async (id, expression) =>
	(await send("Runtime.evaluate", { expression, returnByValue: true }, id))
		.result.value;
try {
	const sid = await attach(
		(await send("Target.createTarget", { url: "about:blank" })).targetId,
	);
	await send("Network.enable", {}, sid);
	await send(
		"Network.setCookie",
		{ name: "session", url: base, value: creds.access_token, httpOnly: true },
		sid,
	);
	const check = (expr) => evaluate(sid, expr);
	async function until(expr) {
		for (let i = 0; i < 75; i++) {
			await wait(400);
			if (await check(expr).catch(() => false)) return;
		}
		throw Error("Timeout " + expr);
	}
	for (let n = 0; n < 40; n++) {
		if (await fetch(base).catch(() => null)) break;
		await wait(400);
	}
	assert.equal(server.exitCode, null);
	if (process.argv.includes("--tracker")) {
		const {verifyTracker} = await import("./tracker-browser.mjs");
		await verifyTracker({url,key,creds,rows,send,sid,base,until,check});
	} else {
	await send("Page.navigate", { url: base + "/profile" }, sid);
	await until('!!document.querySelector("input[name=cv]")');

	if (!process.argv.includes("--check-saved")) {
		const path = join(profile, "example.pdf");
		const fixture = spawnSync(resolve(".venv/Scripts/python.exe"), [
			"-c",
			"import sys;sys.path.insert(0,'services/worker');from semantic_smoke import fixture_pdf;sys.stdout.buffer.write(fixture_pdf(True))",
		]);
		assert.equal(fixture.status, 0);
		writeFileSync(path, fixture.stdout);
		const { root } = await send("DOM.getDocument", {}, sid);
		const { nodeId } = await send(
			"DOM.querySelector",
			{ nodeId: root.nodeId, selector: "input[name=cv]" },
			sid,
		);
		await send("DOM.setFileInputFiles", { nodeId, files: [path] }, sid);
		await check(
			'document.querySelector("input[name=cv]").form.requestSubmit()',
		);
		await until(
			'location.search.includes("saved=1") && !!document.querySelector("#organized select")',
		);
		const has = (word) =>
			'document.querySelector("#organized")?.innerText.includes(' +
			JSON.stringify(word) +
			")";
		const click = async (word) =>
			check(
				'window.confirm=()=>true;Array.from(document.querySelectorAll("#organized button")).find(b=>b.textContent.includes("' +
					word +
					'")).click()',
			);
		assert(await check(has("Review required")));
		assert(await check(has("Exposure: Linux")));
		assert(
			await check(
				'Array.from(document.querySelectorAll("#organized button")).find(b=>b.textContent.includes("complete")).disabled',
			),
		);
		await click("Save organized");
		await until(has("Saved master"));
		const saved = await current();
		assert.equal(saved.facts.length, 12);
		assert(!saved.facts.some((f) => f.verified));
		await send("Page.reload", { ignoreCache: true }, sid);
		await wait(1200);
		await until(has("Saved master"));
		assert.equal((await current()).id, saved.id);
		assert.equal(await check('document.querySelectorAll(".bank").length'), 0);
		console.log(
			"PASS upload, clarification gate, save without approval and reload",
		);
		await check(
			'const el=document.querySelector("#organized select");el.value="skills";el.dispatchEvent(new Event("change",{bubbles:true}))',
		);
		await wait(500);
		await click("Save organized");
		await until(
			has("Saved master") +
				' && !document.querySelector("#organized select") && !(' +
				has("Save organized profile") +
				")",
		);
		await click("section");
		await until(has("2 of 12 approved"));
		assert(await check(has("Review required")));
		await click("complete");
		await until('!!document.querySelector("[data-approved=true]")');
		const approved = await current();
		assert.equal(approved.facts.filter((f) => f.verified).length, 12);
		const merged = approved.facts.find(
			(f) => f.text === "Built a dashboard using Python and SQLite.",
		);
		assert.equal(merged.context, "project");
		console.log("PASS clarification, partial and complete approval");
		await check(
			'document.querySelector("#organized details.profile-tools summary").click()',
		);
		await check(
			'document.querySelector("a[href$=\\"#fact-' +
				merged.id +
				'\\"]").click()',
		);
		await until('!!document.querySelector(location.hash+" .bank-claim")');
		assert(
			await check(
				'document.querySelector(location.hash).textContent.includes("Original CV evidence")',
			),
		);
		await check(
			'Array.from(document.querySelector(location.hash).querySelectorAll("button")).find(b=>b.textContent.trim()==="Edit").click()',
		);
		await until('!!document.querySelector(".bank-edit textarea[name=text]")');
		await check(
			'const field=document.querySelector(".bank-edit textarea[name=text]");field.value="Pending change with Kubernetes";field.dispatchEvent(new Event("input",{bubbles:true}));document.querySelector(".bank-edit button[type=submit]").click()',
		);
		await until(
			'location.search.includes("saved=1") && !!document.querySelector(location.hash+" .bank-claim")',
		);
		const latest = await current();
		assert.equal(latest.parent_id, approved.id);
		assert(
			latest.facts.some(
				(f) =>
					f.id === merged.id &&
					f.text === "Pending change with Kubernetes" &&
					!f.verified &&
					f.details.fragments.length === 2,
			),
		);
		assert.equal(latest.facts.filter((f) => f.verified).length, 11);
		console.log(
			"PASS fragment source, correction, version history and approval invalidation",
		);
		await send("Page.navigate", { url: base + "/profile" }, sid);
		await until(has("11 of 12 approved"));
		await check('document.querySelector("button[value=score]").click()');
		await until('location.search.includes("ranked=")');
	}
	const latest = await current();
	assert(
		latest.facts.some(
			(f) => f.text === "Pending change with Kubernetes" && !f.verified,
		),
	);
	const matches = await rows("job_matches?profile_id=eq." + latest.id);
	const ids = matches.flatMap((m) => m.report.rows.flatMap((r) => r.fact_ids));
	assert(
		ids.length &&
			ids.every((id) => latest.facts.some((f) => f.id === id && f.verified)),
	);
	console.log(
		"PASS current-version matches",
		matches.length,
		"verified references",
		ids.length,
	);
	const job = matches.find((m) => m.score >= 75);
	assert(job);
	await send("Page.navigate", { url: base + "/" }, sid);
	await until('!!document.querySelector("a[href*=\\"#fact-\\"]")');
	await check('document.querySelector("a[href*=\\"#fact-\\"]").click()');
	await until(
		'location.hash.startsWith("#fact-")&&!!document.querySelector(location.hash+" .bank-claim")',
	);
	console.log("PASS match evidence navigation");
	await send("Page.navigate", { url: base + "/packet/" + job.job_id }, sid);
	await until('!!document.querySelector("button[value=preview]")');
	if (!(await check('!!document.querySelector("a[href*=\\"#fact-\\"]")'))) {
		await check('document.querySelector("button[value=preview]").click()');
	}
	await until('!!document.querySelector("a[href*=\\"#fact-\\"]")');
	const packets = await rows(
		"application_packets?profile_id=eq." +
			latest.id +
			"&job_id=eq." +
			job.job_id,
	);
	assert(packets.length);
	for (const { content } of packets) {
		assert(
			content.lines.every((l) =>
				latest.facts.some(
					(f) =>
						f.id === l.id &&
						f.verified &&
						f.text === l.text &&
						f.context === l.context,
				),
			),
		);
		for (const ctx of ["employment", "project", "lab", "education"])
			assert(content.lines.some((l) => l.context === ctx));
	}
	await check('document.querySelector("a[href*=\\"#fact-\\"]").click()');
	await until(
		'location.hash.startsWith("#fact-")&&!!document.querySelector(location.hash+" .bank-claim")',
	);
	console.log("PASS tailored packet context, approval and evidence navigation");
	}
} finally {
	server.kill();
	await send("Browser.close").catch(() => child.kill());
}
