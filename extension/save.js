const form = document.querySelector("form");
const statusLine = document.querySelector("#status");
function set(name, text) {
	const input = form.elements.namedItem(name);
	if (typeof text === "string" && text && !input.value)
		input.value = text.slice(0, input.maxLength);
}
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
		return node.innerText.trim();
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
	return {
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
		if (!tab?.url) return;
		const u = new URL(tab.url);
		if (u.protocol !== "https:" || u.username || u.password) return;
		if (
			u.origin === "https://jobs.lever.co" &&
			/^\/unlimit\/[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}\/?$/.test(
				u.pathname,
			)
		) {
			const expected = u.origin + u.pathname;
			set("url", expected);
			set("company", "Unlimit");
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
					for (const key of ["title", "description", "location"])
						set(key, result[key]);
					const mode = form.elements.namedItem("arrangement");
					if (
						mode.value === "Unspecified" &&
						["Remote", "Hybrid", "Onsite"].includes(result.mode)
					)
						mode.value = result.mode;
					statusLine.textContent =
						"Review visible text and fill any gaps. Verify the original date separately.";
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
	.catch(() => {});
document.querySelector("#parse").onclick = () => {
	try {
		const j = JSON.parse(document.querySelector("#schema").value);
		if (j["@type"] !== "JobPosting") throw Error();
		set("url", j.url);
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
		statusLine.textContent = "Review the excerpt and correct missing fields.";
	} catch {
		statusLine.textContent = "Use one valid JobPosting JSON object.";
	}
};
form.onsubmit = async (e) => {
	e.preventDefault();
	const fields = Object.fromEntries(new FormData(form));
	try {
		const u = new URL(fields.url);
		if (u.protocol !== "https:" || u.username || u.password) throw Error();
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
