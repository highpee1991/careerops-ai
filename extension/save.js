const form = document.querySelector("form");
const statusLine = document.querySelector("#status");
function set(name, text) {
	const input = form.elements.namedItem(name);
	if (typeof text === "string" && text && !input.value)
		input.value = text.slice(0, input.maxLength);
}
function publicURL(value) {
	const u = new URL(value);
	if (
		u.protocol !== "https:" ||
		u.username ||
		u.password ||
		u.port ||
		!u.hostname.includes(".") ||
		/(?:^|\.)(?:localhost|local|internal)$/.test(u.hostname) ||
		/^(\d+\.){3}\d+$/.test(u.hostname) ||
		/\/(?:oauth|auth|login|reset-password|callback)(?:\/|$)/i.test(u.pathname)
	)
		throw Error();
	u.hash = "";
	for (const key of Array.from(u.searchParams.keys())) {
		if (
			!/^(?:id|job_?id|jk|gh_jid|job|vjk|requisitionid)$/i.test(key) ||
			!u.searchParams.getAll(key).every((v) => /^[\w-]{1,128}$/.test(v))
		)
			u.searchParams.delete(key);
	}
	return u.href;
}
function report() {
	const missing = [
		"url",
		"title",
		"company",
		"location",
		"description",
		"arrangement",
		"posted",
	]
		.filter((key) =>
			["", "Unspecified"].includes(form.elements.namedItem(key).value.trim()),
		)
		.map((key) => (key === "posted" ? "original date" : key));
	document.querySelector("#missing").textContent = missing.length
		? "Missing or unverified · " +
			missing.join(", ") +
			". Leave unknown dates blank."
		: "Check the details and original date before transferring.";
}
form.addEventListener("input", report);
// Runs in the isolated world only after a separate click, with a navigation recheck.
function readUnlimit(expected) {
	if (
		location.origin !== "https://jobs.lever.co" ||
		location.origin + location.pathname !== expected ||
		!/^\/unlimit\/[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}\/?$/.test(
			location.pathname,
		)
	)
		return null;
	function visible(node) {
		if (
			!node?.checkVisibility({
				opacityProperty: true,
				visibilityProperty: true,
			}) ||
			node.closest('[hidden],[aria-hidden="true"],form') ||
			node.querySelector("form,input,textarea")
		)
			return "";
		return node.innerText?.trim() || "";
	}
	const title = visible(document.querySelector(".posting-headline h2"));
	if (!title) return null;
	const description = Array.from(
		document.querySelectorAll(
			".section-wrapper.page-full-width .section.page-centered",
		),
	)
		.filter(
			(node) =>
				!node.querySelector(
					".postings-btn-wrapper,.posting-headline,.posting-footer,button",
				),
		)
		.map(visible)
		.filter(Boolean)
		.join("\n\n");
	const dated = Array.from(
		document.querySelectorAll(
			".posting-headline time, .posting-categories time, .posting-date",
		),
	)
		.map(visible)
		.map(
			(text) =>
				text.match(
					/^(?:originally posted|first published|date posted|posted on)\s*:?\s*(\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}(?::\d{2})?(?:Z|[+-]\d\d:\d\d))?)$/i,
				)?.[1],
		)
		.filter(Boolean);
	const date = dated[0];
	const valid =
		date &&
		Number.isFinite(Date.parse(date)) &&
		new Date(date.slice(0, 10)).toISOString().slice(0, 10) ===
			date.slice(0, 10);
	return {
		posted: valid && new Set(dated).size === 1 ? date : "",
		title,
		location: visible(document.querySelector(".posting-categories .location")),
		mode: visible(
			document.querySelector(".posting-categories .workplaceTypes"),
		),
		description,
	};
}
chrome.tabs
	.query({ active: true, currentWindow: true })
	.then(([tab]) => {
		if (!tab?.url) throw Error();
		const u = new URL(tab.url);
		const url = publicURL(tab.url);
		set("url", url);
		statusLine.textContent =
			"URL captured. This site requires manual entry. Check the link and paste permitted details.";
		report();
		if (
			u.origin === "https://jobs.lever.co" &&
			/^\/unlimit\/[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}\/?$/.test(
				u.pathname,
			)
		) {
			const expected = u.origin + u.pathname;
			set("url", expected);
			set("company", "Unlimit");
			statusLine.textContent =
				"Unlimit listing identified. Select Read to extract visible details.";
			report();
			const button = document.querySelector("#extract");
			button.hidden = false;
			button.style.display = "block";
			button.onclick = async () => {
				try {
					if (form.elements.namedItem("url").value !== expected) throw Error();
					const [{ result }] = await chrome.scripting.executeScript({
						target: { tabId: tab.id },
						func: readUnlimit,
						args: [expected],
					});
					if (!result) throw Error();
					for (const key of ["title", "description", "location", "posted"])
						set(key, result[key]);
					const mode = form.elements.namedItem("arrangement");
					if (
						mode.value === "Unspecified" &&
						["Remote", "Hybrid", "Onsite"].includes(result.mode)
					)
						mode.value = result.mode;
					report();
					statusLine.textContent =
						"Review extracted text. Employer identified from the Unlimit board. Check the original date.";
				} catch {
					statusLine.textContent =
						"Unable to read this listing. Paste permitted text instead.";
				}
			};
		}
		if (
			(u.hostname === "careers.paystack.com" &&
				/^\/jobs\/\d+[-\w]*\/?$/.test(u.pathname)) ||
			(u.hostname === "job-boards.greenhouse.io" &&
				/^\/[\w-]+\/jobs\/\d+\/?$/.test(u.pathname))
		) {
			set("url", u.origin + u.pathname);
			if (u.hostname === "careers.paystack.com") set("company", "Paystack");
			statusLine.textContent =
				"Public job URL selected. Paste only permitted fields.";
		}
	})
	.catch(() => {
		statusLine.textContent =
			"No usable public HTTPS link. Enter a public listing manually.";
		report();
	});
document.querySelector("#parse").onclick = () => {
	try {
		const j = JSON.parse(document.querySelector("#schema").value);
		if (j["@type"] !== "JobPosting") throw Error();
		if (j.url) set("url", publicURL(j.url));
		set("title", j.title);
		set("company", j.hiringOrganization?.name);
		set("posted", j.datePosted);
		const addr = j.jobLocation?.address;
		set(
			"location",
			[addr?.addressLocality, addr?.addressRegion, addr?.addressCountry]
				.filter((x) => typeof x === "string")
				.join(", "),
		);
		if (j.jobLocationType === "TELECOMMUTE")
			form.elements.namedItem("arrangement").value = "Remote";
		set("description", j.description);
		report();
		statusLine.textContent = "Review the excerpt and correct missing fields.";
	} catch {
		statusLine.textContent = "Use one valid JobPosting JSON object.";
	}
};
form.onsubmit = async (e) => {
	e.preventDefault();
	const fields = Object.fromEntries(new FormData(form));
	try {
		if (publicURL(fields.url) !== fields.url) {
			form.elements.namedItem("url").value = publicURL(fields.url);
			statusLine.textContent =
				"Check the cleaned public link and select Review again.";
			return;
		}
		statusLine.textContent = "Opening local review…";
		const tab = await chrome.tabs.create({
			active: false,
			url: "http://127.0.0.1:3000/discovery#capture",
		});
		for (let i = 0; i < 40; i++) {
			await new Promise((done) => setTimeout(done, 200));
			const ok = await chrome.tabs
				.sendMessage(tab.id, { type: "draft", fields })
				.catch(() => undefined);
			if (ok) {
				await chrome.tabs.update(tab.id, { active: true });
				window.close();
				return;
			}
			if (ok === false) break;
		}
		statusLine.textContent =
			"Draft not saved. Sign in locally, then try again.";
	} catch {
		statusLine.textContent =
			"Transfer failed. Check the HTTPS URL and local application.";
	}
};
