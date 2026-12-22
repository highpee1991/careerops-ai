import assert from "node:assert/strict";
export async function verifyTracker({
	url,
	key,
	creds,
	rows,
	send,
	sid,
	base,
	until,
	check,
}) {
	assert.equal(url, "http://127.0.0.1:55321");
	const prefix = "Fixture" + Date.now();
	const items = [
		"Lagos, Nigeria",
		"Bristol, United Kingdom",
		"Remote, United States",
		"Abuja, Nigeria",
		"Ibadan, Nigeria",
	].map((location, i) => ({
		external_id: prefix + i,
		identity: prefix + i,
		canonical: "https://example.org/" + prefix + i,
		url: "https://example.org/" + prefix + i,
		title: "Support " + i,
		company: prefix,
		location,
		description: "Synthetic support role.",
		closed: false,
		remote: i === 2,
		rule: i === 1 || i === 2 ? "Incompatible location" : "Eligible",
		early: new Date(Date.now() - i * 86400000).toISOString(),
		late: new Date(Date.now() - i * 86400000).toISOString(),
	}));
	for (const batch of [items.slice(0, 3), items.slice(3, 4), items.slice(4)]) {
		const insert = await fetch(url + "/rest/v1/rpc/record_listings", {
			method: "POST",
			headers: {
				apikey: key,
				Authorization: "Bearer " + creds.access_token,
				"Content-Type": "application/json",
			},
			body: JSON.stringify({ provider: "fixture-ui", items: batch }),
		});
		assert(insert.ok);
	}
	const [job] = await rows(
		"job_browser?select=id&employer=eq." + prefix + "&title=eq.Support%204",
	);
	const [profile] = await rows("current_profile?select=id");
	assert(profile, "Use a synthetic profile on the isolated stack");
	for (const [i, score] of [
		[0, 91],
		[3, 55],
	]) {
		const [candidate] = await rows(
			"job_browser?select=id,revision&employer=eq." +
				prefix +
				"&title=eq.Support%20" +
				i,
		);
		const res = await fetch(url + "/rest/v1/job_matches", {
			method: "POST",
			headers: {
				apikey: key,
				Authorization: "Bearer " + creds.access_token,
				"Content-Type": "application/json",
			},
			body: JSON.stringify({
				job_id: candidate.id,
				revision: candidate.revision,
				profile_id: profile.id,
				rubric: "synthetic",
				score,
				report: {
					mandatory_gaps: [],
					breakdown: {},
					weights: {},
					rows: [],
					band: "Fixture",
					confidence: "Synthetic",
				},
			}),
		});
		assert(res.ok);
	}
	async function visit(path, selector) {
		await send("Page.navigate", { url: base + path }, sid);
		await until(
			"location.pathname+location.search===" +
				JSON.stringify(path) +
				" && !!document.querySelector(" +
				JSON.stringify(selector) +
				")",
		);
		assert(
			await check("document.documentElement.scrollWidth<=innerWidth+1"),
			"Overflow " + path,
		);
	}
	const post = async (data) => {
		const r = await fetch(base + "/packet/" + job.id + "/action", {
			method: "POST",
			headers: { Origin: base, Cookie: "session=" + creds.access_token },
			body: new URLSearchParams({ tracker: "yes", ...data }),
			redirect: "manual",
		});
		assert.equal(r.status, 303);
		return new URL(r.headers.get("location")).searchParams.get("result");
	};
	for (const width of [1280, 375]) {
		await send(
			"Emulation.setDeviceMetricsOverride",
			{ width, height: 850, deviceScaleFactor: 1, mobile: width === 375 },
			sid,
		);
		await visit("/discovery", "#capture form");
		await visit("/?country=ng&employer=" + prefix, "article.mb-4");
		assert.equal(
			await check('document.querySelector("article.mb-4 h2").innerText'),
			"Support 0",
		);
		for (const country of ["ng", "uk", "us"])
			for (const sort of ["new", "match"]) {
				await visit(
					"/?country=" + country + "&sort=" + sort + "&employer=" + prefix,
					"article.mb-4",
				);
				const titles = await check(
					'Array.from(document.querySelectorAll("article.mb-4 h2"),h=>h.innerText)',
				);
				assert.deepEqual(
					titles,
					country === "ng"
						? sort === "new"
							? ["Support 4", "Support 3", "Support 0"]
							: ["Support 0", "Support 3", "Support 4"]
						: [country === "uk" ? "Support 1" : "Support 2"],
				);
				if (country !== "ng")
					assert(
						await check(
							'document.body.innerText.includes("Incompatible location")',
						),
					);
			}
	}
	await visit("/packet/" + job.id, "#history");
	assert.equal(await post({ action: "event", status: "applied" }), "confirm");
	assert.equal(
		(await rows("application_events?job_id=eq." + job.id)).length,
		0,
	);
	for (const status of ["saved", "preparing", "applied"])
		assert.equal(
			await post({ action: "event", status, confirmed: "yes" }),
			"tracked",
		);
	const [item] = await rows("application_tracker?job_id=eq." + job.id);
	const path = "/?tab=applications&job=" + job.id;
	for (const [action, due, text] of [
		["schedule", "2001-01-01", "Overdue"],
		["complete", "", "Completed"],
		["schedule", "2099-01-01", "Scheduled"],
	]) {
		assert.equal(
			await post({ event: item.id, action, due }),
			action === "complete" ? "complete" : "reminded",
		);
		await visit(path + "&result=" + text, ".tracker article");
		assert(
			await check(
				'document.querySelector(".tracker article").innerText.includes(' +
					JSON.stringify(text) +
					")",
			),
		);
	}
	const [totals] = await rows("application_totals");
	assert.deepEqual(
		await check(
			'Array.from(document.querySelectorAll(".metrics b"),n=>Number(n.innerText))',
		),
		[
			totals.recent,
			totals.submitted,
			totals.waiting,
			totals.positive,
			totals.due,
		],
	);
	await send(
		"Emulation.setDeviceMetricsOverride",
		{ width: 1280, height: 900, deviceScaleFactor: 1, mobile: false },
		sid,
	);
	await visit("/?tab=applications", ".tracker article");
	for (const status of [
		"positive",
		"interview",
		"offer",
		"rejected",
		"withdrawn",
		"archived",
	]) {
		assert.equal(await post({ action: "event", status }), "tracked");
		const [latest] = await rows("application_tracker?job_id=eq." + job.id);
		assert.equal(latest.status, status);
		assert.equal(latest.reminder, null);
	}
	assert.equal(
		(await rows("application_events?job_id=eq." + job.id)).length,
		9,
	);
	await visit("/discovery", "#capture form");
	await check(
		`document.querySelector('[name="url"]').value='https://example.org/unsupported';document.querySelector('#capture button').click();true`,
	);
	await until(
		"document.querySelector('#capture [role=status]').innerText.includes('Paste')",
	);
	// Only the preview response is synthetic. Save, database and ranking are real.
	await check(`(()=>{
const form=document.querySelector("#capture form");
const original=window.fetch;
window.fetch=async (...args)=>{
window.fetch=original;
if(args[1].body.get("operation")!=="preview_url")throw Error();
return Response.json({title:"Preview title",company:"Synthetic preview",description:"Linux required. Terraform required."});
};
form.elements.url.value="https://job-boards.greenhouse.io/alpaca/jobs/${Date.now()}";
form.querySelector("button").click();
return true;
})()`);
	await until(
		"document.querySelector('#capture [name=title]').value==='Preview title'",
	);
	await check(
		`document.querySelector('#capture [name=title]').value='Reviewed role';document.querySelector('#capture form').requestSubmit();true`,
	);
	await until(
		"location.search.includes('saved=saved')&&document.body.innerText.includes('Reviewed role')",
	);
	assert(await check("document.body.innerText.includes('Review match')"));
	for (const outcome of ["saved", "duplicate"]) {
		const response = await fetch(base + "/discovery/action", {
			method: "POST",
			headers: { Origin: base, Cookie: "session=" + creds.access_token },
			body: new URLSearchParams({
				operation: "capture",
				url: "https://example.org/capture/" + prefix,
				title: "Support Engineer",
				company: prefix,
				location: "Lagos, Nigeria",
				description: "Required skills: Linux, AWS, Docker and Terraform.",
				arrangement: "Onsite",
				posted: "",
			}),
			redirect: "manual",
		});
		assert.equal(response.status, 303);
		const target = new URL(response.headers.get("location"));
		assert.equal(target.searchParams.get("saved"), outcome);
		const [captured] = await rows(
			"job_browser?select=freshness,decision&id=eq." +
				target.searchParams.get("job"),
		);
		assert.equal(captured.freshness, "Date unknown");
		assert.notEqual(captured.decision, "Eligible");
		const id = target.searchParams.get("job");
		const [before] = await rows("personal_jobs?id=eq." + id);
		assert(before.editable);
		assert(
			before.match_score >= 1 && before.match_score <= 100,
			"Local match on undated job",
		);
		assert(before.match_report.rows.length);
		assert.equal(before.application, "saved");
		assert.equal((await rows("application_events?job_id=eq." + id)).length, 1);
		if (outcome === "duplicate") {
			await visit("/discovery?edit=" + id, "#capture form");
			assert.equal(
				await check("document.querySelector('#capture [name=title]').value"),
				"Support Engineer",
			);
			const update = () =>
				fetch(base + "/discovery/action", {
					method: "POST",
					headers: { Origin: base, Cookie: "session=" + creds.access_token },
					body: new URLSearchParams({
						operation: "edit",
						job: id,
						revision: before.revision,
						url: before.current_data.url,
						title: "Edited Support",
						company: prefix,
						description: "Synthetic duties.",
						salary: "Fixture salary",
					}),
					redirect: "manual",
				});
			assert.equal((await update()).status, 303);
			assert.equal((await update()).status, 400);
			const [after] = await rows("personal_jobs?id=eq." + id);
			assert.equal(after.current_data.salary, "Fixture salary");
			assert.equal(after.match_score, null);
			assert.equal(after.application, "saved");
			assert.equal(after.first_seen_at, before.first_seen_at);
			assert.equal(after.current_data.location, "");
			await visit("/?job=" + id, "article.mb-4");
			assert(
				await check('document.body.innerText.includes("Not enough evidence")'),
			);
		}
	}
	console.log(
		"PASS dashboard, regional sorts, restricted jobs, history and reminders at 375px and 1280px",
	);
}
