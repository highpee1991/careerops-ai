import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const manifest = JSON.parse(readFileSync("extension/manifest.json", "utf8"));
assert.equal(manifest.manifest_version, 3);
assert.deepEqual(manifest.permissions, ["activeTab", "scripting"]);
assert.equal(manifest.action.default_popup, "review.html");
assert.deepEqual(manifest.content_scripts, [
	{
		matches: ["http://127.0.0.1/discovery*"],
		js: ["receive.js"],
	},
]);
for (const key of [
	"host_permissions",
	"externally_connectable",
	"background",
	"optional_permissions",
	"optional_host_permissions",
])
	assert(!manifest[key]);
const receiver = readFileSync("extension/receive.js", "utf8");
for (const origin of [
	"https://example.org",
	"http://127.0.0.1:8888",
	"http://127.0.0.1:3000",
]) {
	let receive;
	const input = { focus() {} };
	vm.runInNewContext(receiver, {
		location: { origin, pathname: "/discovery", hash: "#capture" },
		chrome: {
			runtime: {
				id: "own",
				onMessage: {
					addListener(fn) {
						receive = fn;
					},
				},
			},
		},
		document: {
			querySelector() {
				return {
					elements: {
						namedItem() {
							return input;
						},
					},
				};
			},
		},
	});
	if (origin !== "http://127.0.0.1:3000") {
		assert(!receive);
		continue;
	}
	const draft = {
		type: "draft",
		fields: { title: "Synthetic role", token: "ignored" },
	};
	receive(draft, { id: "other" }, assert.fail);
	assert.equal(input.value, undefined);
	receive(draft, { id: "own" }, assert.ok);
	assert.equal(input.value, "Synthetic role");
}
console.log(
	"PASS popup permissions, receiver origin, sender and draft field isolation",
);

// Verify the adapter cannot follow a navigation or inspect a different board.
const popup = readFileSync("extension/save.js", "utf8");
const extract = popup.slice(
	popup.indexOf("function readUnlimit"),
	popup.indexOf("chrome.tabs"),
);
const path = "/unlimit/12345678-1234-1234-1234-123456789abc";
const location = { origin: "https://jobs.lever.co", pathname: path };
const expected = location.origin + path;
const node = (innerText, visible = true) => ({
	innerText,
	checkVisibility: () => visible,
	closest: () => null,
	querySelector: () => null,
});
const document = {
	querySelector: () => node("Synthetic title"),
	querySelectorAll: () => [
		node("Synthetic description"),
		node("private", false),
	],
};
const read = vm.runInNewContext(extract + "\nreadUnlimit", {
	document,
	location,
});
assert.equal(read(expected).description, "Synthetic description");
location.pathname = path + "/apply";
assert.equal(read(expected), null);
location.pathname = path.replace("unlimit", "another");
assert.equal(read(location.origin + location.pathname), null);
location.origin = "https://example.org";
location.pathname = path;
assert.equal(read(location.origin + path), null);
console.log("PASS employer, page path, visibility and navigation guards");

async function openPopup(url) {
	const inputs = {};
	const field = (name) =>
		(inputs[name] ??= {
			value: name === "arrangement" ? "Unspecified" : "",
			maxLength: 50000,
			style: {},
		});
	const form = { elements: { namedItem: field }, addEventListener() {} };
	const dom = {
		querySelector(selector) {
			if (selector === "form") return form;
			if (selector.includes(".posting-headline h2")) return node("Engineer");
			if (selector.includes("workplaceTypes")) return node("Hybrid");
			if (selector.includes(".location")) return node("London");
			return field(selector);
		},
		querySelectorAll(selector) {
			return selector.includes("time")
				? [node("Originally posted: 2026-12-03"), node("Updated: 2026-12-04")]
				: [node("Public duties"), node("Hidden content", false)];
		},
	};
	let calls = 0;
	vm.runInNewContext(popup, {
		document: dom,
		location: new URL(url),
		URL,
		chrome: {
			tabs: { query: async () => [{ url, id: 12 }] },
			scripting: {
				executeScript: async ({ func, args }) => {
					calls++;
					return [{ result: func(...args) }];
				},
			},
		},
	});
	await new Promise((resolve) => setImmediate(resolve));
	assert.equal(calls, 0);
	return field;
}
const supported = await openPopup(expected + "?utm_source=test");
assert.equal(supported("url").value, expected);
assert.equal(supported("company").value, "Unlimit");
await supported("#extract").onclick();
for (const [name, value] of Object.entries({
	title: "Engineer",
	location: "London",
	arrangement: "Hybrid",
	description: "Public duties",
	posted: "2026-12-03",
}))
	assert.equal(supported(name).value, value);
supported("title").value = "Corrected title";
await supported("#extract").onclick();
assert.equal(supported("title").value, "Corrected title");
const manual = await openPopup(
	"https://example.org/jobs?id=44&token=private#fragment",
);
assert.equal(manual("url").value, "https://example.org/jobs?id=44");
assert.equal(manual("#extract").onclick, undefined);
assert.equal(manual("posted").value, "");
assert(manual("#missing").textContent.includes("original date"));
assert.equal(
	(await openPopup("https://name:password@example.org/")).call(null, "url")
		.value,
	"",
);
console.log(
	"PASS visible draft, explicit dates, editable review and safe manual fallback",
);
