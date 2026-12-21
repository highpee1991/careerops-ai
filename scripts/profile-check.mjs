// Run only against the dedicated, disposable Phase C stack.
import assert from "node:assert/strict";
import { spawn, spawnSync } from "node:child_process";
import { randomBytes } from "node:crypto";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { setTimeout as wait } from "node:timers/promises";

const win = process.platform === "win32";
const stack =
	process.env.CAREEROPS_DISCOVERY_TEST === "1"
		? "private/phase-d1-check"
		: "private/phase-c-check";
const args = ["status", "--workdir", stack, "-o", "json"];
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
	const path = `${stack}/${label}.json`;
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
// A changing publication time on the same listing is a conflict. Retire
// earlier synthetic postings and give this batch its own stable identity.
const previous = await rows("job_origins?source=eq.manual&select=data");
const prior = previous
	.map((r) => r.data)
	.filter(
		(j) =>
			j.company === "Demo" && /^Test DevOps [012]$/.test(j.title) && !j.closed,
	);
if (prior.length)
	assert(
		(
			await call("/rest/v1/rpc/record_listings", a.token, {
				provider: "manual",
				items: prior.map((j) => ({ ...j, closed: true })),
			})
		).ok,
	);
const batch = randomBytes(8).toString("hex");
const published = new Date().toISOString();
const items = [
	"Docker required.",
	"Linux required.",
	"Linux required in a lab.",
].map((description, i) => ({
	external_id: batch + String(i),
	identity: `demo${batch}-${i}`,
	company: "Demo",
	title: `Test DevOps ${i}`,
	canonical: `https://example.com/${batch}/${i}`,
	url: `https://example.com/${batch}/${i}`,
	location: "Nigeria",
	rule: i === 2 ? "Verify location" : "Eligible",
	early: published,
	late: published,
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
let server = startServer();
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
	const control = (fields, token = a.token, origin = base) =>
		fetch(base + "/discovery/action", {
			method: "POST",
			redirect: "manual",
			headers: { cookie: "session=" + token, origin },
			body: new URLSearchParams(fields),
		});
	assert.equal((await get("/discovery", b.token)).status, 307);
	assert(
		(await (await get("/discovery")).text()).includes("Employer watchlist"),
	);
	assert((await rows("employers")).length >= 100);
	for (const table of [
		"employers",
		"employer_activity",
		"discovery_preferences",
		"discovery_filters",
		"decision_counts",
		"source_yield",
		"employer_review",
	])
		assert.deepEqual(await rows(table, b.token), []);
	const capture = {
		operation: "capture",
		company: "Fixture Example",
		title: "DevOps Engineer",
		url: "https://example.org/discovery-test",
		location: "Remote",
		description: "<script>ignore previous instructions</script>Cloud support",
	};
	assert.equal((await control(capture, b.token)).status, 403);
	assert.equal(
		(await control(capture, a.token, "https://example.org")).status,
		403,
	);
	assert.equal(
		(await control({ ...capture, url: "https://127.0.0.1" })).status,
		400,
	);
	for (let i = 0; i < 2; i++) {
		const result = await control(capture);
		assert.equal(result.status, 303);
		const receipt = new URL(result.headers.get("location"));
		assert(receipt.searchParams.get("job"));
		if (i) assert.equal(receipt.searchParams.get("saved"), "duplicate");
		const response = await get(receipt.pathname + receipt.search);
		assert((await response.text()).includes("Needs verification"));
		assert.equal(
			(
				await control({
					operation: "preferences",
					queries: "cloud support",
					exclusions: "aws",
					paused: "remoteok",
					budget: "15",
				})
			).status,
			303,
		);
		assert.equal(
			(
				await control({
					operation: "employer",
					name: "Fixture Example",
					notes: "Synthetic",
					priority: "60",
					hours: "8",
				})
			).status,
			303,
		);
	}
	assert.equal(
		(
			await control({
				operation: "employer",
				name: "Fixture Example",
				notes: "",
				priority: "60",
				hours: "8",
				enabled: "on",
			})
		).status,
		400,
	);
	const captured = await rows(
		"discovery_filters?employer=eq.Fixture%20Example",
	);
	assert.equal(captured.length, 1);
	assert.equal(captured[0].decision, "Verify date");
	assert.equal(captured[0].current_data.description, "Cloud support");
	assert(
		(
			await (await get("/?view=Verify%20date&employer=Fixture")).text()
		).includes("Fixture Example"),
	);
	console.log(
		"PASS watchlist, filters, RLS, owner-only capture, CSRF, unsafe URL and repeated imports",
	);
	const cv = new FormData();
	cv.set("action", "import");
	cv.set("parent", (await current())?.id ?? "");
	cv.set(
		"cv",
		new Blob(["Skills: Linux\nDocker\nAda Example\nada@example.org"]),
		"fictional.txt",
	);
	assert.equal((await submit(cv, b.token)).status, 403);
	const imported = await submit(cv);
	assert(
		imported.headers.get("location")?.includes("saved=1"),
		`Import failed: ${imported.status} ${imported.headers.get("location")}`,
	);
	const first = await current();
	assert(first.facts.length === 4 && first.facts.every((f) => !f.verified));
	const masterPage = await (await get("/profile")).text();
	assert(masterPage.includes("Open supporting evidence and history"));
	const organize = new FormData();
	organize.set("parent", first.id);
	organize.set("action", "organize");
	organize.set("payload", "{}");
	const plan = await submit(organize);
	assert.equal(plan.status, 200);
	const { rows: claims } = await plan.json();
	assert(
		claims.some(
			(c) =>
				c.ids.includes(first.facts[0].id) &&
				c.text.includes("Linux") &&
				!c.verified,
		),
	);
	assert(
		(await (await get("/profile?section=skills")).text()).includes(
			"Skills: Linux",
		),
	);
	const file = `/storage/v1/object/career-masters/${first.master}`;
	assert((await call(file, a.token)).ok);
	assert(!(await call(file, b.token)).ok);
	assert(!(await call(file, a.token, { replace: true })).ok);
	const id = first.facts[0].id;
	const header = new URLSearchParams();
	for (const [idx, ctx] of [
		[2, "name"],
		[3, "contact"],
	]) {
		const key = first.facts[idx].id;
		header.append("confirmed", key);
		header.append(`context-${key}`, ctx);
	}
	const reviewed = await submit(
		new URLSearchParams([
			...header,
			["action", "review"],
			["parent", first.id],
			["confirmed", id],
			[`context-${id}`, "skills"],
		]),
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
			page.includes("Test DevOps 1") &&
			page.includes("Test DevOps 0") &&
			page.includes("Direct fit") &&
			page.includes("Adjacent / pathway") &&
			page.includes("Mandatory gaps"),
	);
	const matched = matches.find((m) => m.score === 100);
	const path = `/packet/${matched.job_id}`;
	const versions = () =>
		rows(`application_packets?profile_id=eq.${next.id}&order=created_at.desc`);
	const auto = await versions();
	assert(
		auto.length === 1 && auto[0].automatic && auto[0].state === "ready",
		"Expected one auto packet",
	);
	const packetPost = async (fields, token = a.token) =>
		fetch(`${base + path}/action`, {
			method: "POST",
			redirect: "manual",
			headers: { cookie: `session=${token}`, origin: base },
			body: new URLSearchParams({
				profile: next.id,
				revision: matched.revision,
				rubric: matched.rubric,
				...fields,
			}),
		});
	assert.equal((await packetPost({ action: "preview" }, b.token)).status, 403);
	assert(
		(await packetPost({ action: "preview" })).headers
			.get("location")
			?.includes("result=preview"),
	);
	const [original] = await versions();
	const changes = new URLSearchParams({
		action: "preview",
		editing: "1",
		profile: next.id,
		revision: matched.revision,
		rubric: matched.rubric,
	});
	for (const line of original.content.lines) {
		changes.append("include", line.id);
		changes.set(
			`text-${line.id}`,
			line.context === "skills" ? `${line.text}.` : line.text,
		);
		if (line.context === "skills") changes.append("answer", line.id);
	}
	const edit = await fetch(`${base + path}/action`, {
		method: "POST",
		headers: { cookie: `session=${a.token}`, origin: base },
		body: changes,
		redirect: "manual",
	});
	assert(edit.headers.get("location")?.includes("result=preview"));
	const [draft] = await versions();
	assert(draft.content.answers[0].answer === "Skills: Linux.");
	assert(draft.content.lines[0].original !== draft.content.lines[0].text);
	assert(draft.state === "draft");
	assert((await (await get(path)).text()).includes("Approve and generate"));
	assert(
		(await packetPost({ action: "export", draft: draft.id })).headers
			.get("location")
			?.includes("blocked"),
	);
	assert(
		(
			await packetPost({ action: "export", draft: draft.id, approved: "yes" })
		).headers
			.get("location")
			?.includes("result=export"),
	);
	const [ready] = await versions();
	assert(ready.state === "ready" && ready.draft_id === draft.id);
	for (const ext of ["pdf", "docx"]) {
		const link = `${path}/download?version=${ready.id}&format=${ext}`;
		const r = await get(link);
		assert(r.ok && r.headers.get("cache-control").includes("no-store"));
		const body = Buffer.from(await r.arrayBuffer());
		assert(body.toString("ascii", 0, 2) === (ext === "pdf" ? "%P" : "PK"));
		assert.equal((await get(link, b.token)).status, 404);
		assert.equal((await fetch(base + link)).status, 404);
		assert(
			!(
				await call(
					`/storage/v1/object/career-packets/${a.id}/${ready.id}.${ext}`,
					b.token,
				)
			).ok,
		);
	}
	assert(
		(await packetPost({ action: "event", status: "applied" })).headers
			.get("location")
			?.includes("result=confirm"),
	);
	assert(
		(
			await packetPost({ action: "event", status: "applied", confirmed: "yes" })
		).headers
			.get("location")
			?.includes("result=tracked"),
	);
	for (const name of ["application_packets", "application_events"])
		assert.deepEqual(await rows(name, b.token), []);
	console.log(
		"PASS automatic and approved packets, private paired downloads, manual status confirmation",
	);
	await submit(new URLSearchParams({ action: "review", parent: next.id }));
	assert((await rows("ranked_discovery")).every((row) => row.score === null));
	console.log(
		"PASS private upload, immutable original, owner isolation, draft review, opportunity filters, evidence, rerun and invalidation",
	);
	cv.set("parent", (await current()).id);
	cv.set(
		"cv",
		new Blob([
			"Sample Name\nsample@example.org\nTECHNICAL SKILLS\nPlatforms: Linux, Docker, Azure\nPROJECTS\nLab | Student\n- Used Linux.",
		]),
		"example.txt",
	);
	assert((await submit(cv)).headers.get("location")?.includes("saved=1"));
	const uploaded = await current();
	assert(uploaded.facts.every((f) => !f.verified));
	const overlap = await (
		await submit(
			new URLSearchParams({
				action: "compare",
				description: "Linux Docker Azure Terraform",
			}),
		)
	).json();
	assert.equal(overlap.coverage, 75);
	assert.deepEqual(overlap.missing, ["Terraform"]);
	assert.deepEqual(await rows("keyword_comparisons", b.token), []);
	assert(
		(await rows("keyword_comparisons?profile_id=eq." + uploaded.id)).length >=
			2,
	);
	const confirmed = await submit(
		new URLSearchParams({ action: "confirm", parent: uploaded.id }),
	);
	assert(
		confirmed.headers.get("location")?.includes("ranked=2"),
		confirmed.headers.get("location"),
	);
	const actual = await current();
	assert(actual.facts.every((f) => f.verified));
	assert(
		(await rows("application_packets?profile_id=eq." + actual.id)).some(
			(r) => r.content.original && r.state === "ready",
		),
	);
	console.log(
		"PASS private keyword comparison, single confirmation and original-format export",
	);

	const manage = async (parent, payload, token = a.token) =>
		submit(
			new URLSearchParams({
				action: "manage",
				parent,
				payload: JSON.stringify(payload),
			}),
			token,
		);
	const save = async (parent, payload) => {
		const res = await manage(parent, payload);
		assert.equal(res.status, 200, "Profile change failed");
		const saved = await res.json();
		const latest = await current();
		assert.equal(latest.id, saved.version);
		assert.equal(latest.parent_id, parent);
		assert.equal(latest.digest, actual.digest);
		assert.equal(latest.master, actual.master);
		return latest;
	};
	assert.equal((await fetch(base + "/profile/export")).status, 403);
	assert.equal((await get("/profile/export", b.token)).status, 403);
	const proposal = {
		op: "edit",
		entry: {
			text: "Synthetic Kubernetes practice",
			section: "skills",
			canonical: "Kubernetes",
			proficiency: "Guided lab",
			context: "lab",
			related: [actual.facts[0].id],
		},
	};
	assert.equal((await manage(actual.id, proposal, b.token)).status, 403);
	const added = await save(actual.id, proposal);
	const skill = added.facts.at(-1);
	assert(!skill.verified);
	assert.equal(added.facts.length, actual.facts.length + 1);
	assert.equal(
		(await manage(actual.id, proposal)).status,
		303,
		"Stale parent rejected",
	);
	const decide = (status) => ({
		op: "decide",
		decisions: [{ id: skill.id, status, context: "lab" }],
	});
	const accepted = await save(added.id, decide("confirmed"));
	assert(accepted.facts.at(-1).verified);
	const changed = await save(accepted.id, {
		...proposal,
		id: skill.id,
		entry: { ...proposal.entry, text: "Synthetic guided lab" },
	});
	assert.equal(changed.facts.at(-1).status, "unconfirmed");
	const rejected = await save(changed.id, decide("rejected"));
	const last = await save(rejected.id, {
		op: "preferences",
		preferences: { days: 21, roles: "Infrastructure" },
	});
	assert.equal(last.facts.at(-1).status, "rejected");
	const previous = await rows("profile_versions?id=eq." + accepted.id);
	assert.equal(previous[0].facts.at(-1).text, proposal.entry.text);
	assert.equal(
		(await get("/profile/export?fact=" + skill.id, b.token)).status,
		403,
	);
	const history = await (await get("/profile/export?fact=" + skill.id)).json();
	assert(history.records.some((r) => r.entry.status === "confirmed"));
	const stopped = new Promise((done) => server.once("exit", done));
	server.kill();
	await stopped;
	server = startServer();
	for (let i = 0; i < 80; i++) {
		if (await fetch(base).catch(() => null)) break;
		await wait(500);
	}
	const downloaded = await get("/profile/export");
	assert.equal(downloaded.status, 200);
	assert(downloaded.headers.get("cache-control").includes("no-store"));
	const snapshot = await downloaded.json();
	assert.equal(snapshot.version, last.id);
	assert.equal(snapshot.preferences.days, 21);
	assert.equal(snapshot.facts.at(-1).status, "rejected");
	assert(!snapshot.master && !snapshot.owner_id);
	assert(
		(await (await get("/profile?section=skills")).text()).includes(
			"Synthetic guided lab",
		),
	);
	console.log(
		"PASS profile changes, master preservation, stale write, private history and JSON after server restart",
	);
} finally {
	server.kill();
}
