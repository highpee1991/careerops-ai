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
