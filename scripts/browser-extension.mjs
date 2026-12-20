// Isolated real Chromium session with a synthetic receiver. No account or application data.
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import { mkdtempSync } from "node:fs";
import { tmpdir } from "node:os";
import { resolve, join } from "node:path";
import { setTimeout as wait } from "node:timers/promises";
import assert from "node:assert/strict";
import { createHash } from "node:crypto";
const chrome = process.argv[2] === "chrome";
const exe = chrome
	? "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
	: "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe";
const ext = resolve("extension");
const profile = mkdtempSync(join(tmpdir(), "careerops-browser-"));
const server = createServer((req, res) => {
	res.setHeader("Content-Type", "text/html");
	res.end(
		'<main id="capture"><form>' +
			[
				"title",
				"company",
				"url",
				"location",
				"arrangement",
				"posted",
				"description",
			]
				.map((k) => '<input name="' + k + '">')
				.join("") +
			"</form></main>",
	);
});
await new Promise((ok, fail) =>
	server.once("error", fail).listen(3000, "127.0.0.1", ok),
);
const child = spawn(
	exe,
	[
		"--headless=new",
		"--no-first-run",
		"--no-default-browser-check",
		"--disable-background-networking",
		"--disable-sync",
		"--user-data-dir=" + profile,
		"--disable-extensions-except=" + ext,
		"--load-extension=" + ext,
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
	console.log((await send("Browser.getVersion")).product);
	await wait(1800);
	const id = createHash("sha256")
		.update(ext, "utf16le")
		.digest("hex")
		.slice(0, 32)
		.replace(/./g, (c) => String.fromCharCode(97 + parseInt(c, 16)));
	const popup = (
		await send("Target.createTarget", {
			url: "chrome-extension://" + id + "/review.html",
		})
	).targetId;
	const session = await attach(popup);
	await wait(1800);
	assert.equal(
		await evaluate(session, "document.title"),
		"Save to CareerOps",
		"Browser did not load the unpacked extension",
	);
	const data = {
		"@type": "JobPosting",
		title: "Synthetic Cloud Engineer",
		description: "Synthetic role",
		url: "https://example.org/jobs/test",
		jobLocation: { address: { addressCountry: "Nigeria" } },
		hiringOrganization: { name: "Example" },
	};
	await evaluate(
		session,
		'document.querySelector("#schema").value=' +
			JSON.stringify(JSON.stringify(data)) +
			'; document.querySelector("#parse").click(); document.querySelector("form").requestSubmit()',
	);
	await wait(3500);
	const target = (await send("Target.getTargets")).targetInfos.find(
		(t) => t.url === "http://127.0.0.1:3000/discovery#capture",
	);
	assert(target, "No review tab");
	const local = await attach(target.targetId);
	assert.equal(
		await evaluate(local, 'document.querySelector("[name=title]").value'),
		data.title,
	);
	console.log(
		"PASS real unpacked review page and local draft transfer with synthetic form",
	);
} finally {
	server.close();
	await send("Browser.close").catch(() => child.kill());
}
