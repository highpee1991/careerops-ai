import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const manifest = JSON.parse(readFileSync("extension/manifest.json", "utf8"));
assert.equal(manifest.manifest_version, 3);
for (const key of [
	"permissions",
	"host_permissions",
	"content_scripts",
	"externally_connectable",
])
	assert(!manifest[key]);
let click;
const opened = [];
vm.runInNewContext(readFileSync("extension/save.js", "utf8"), {
	chrome: {
		action: {
			onClicked: {
				addListener(handler) {
					click = handler;
				},
			},
		},
		tabs: {
			create({ url }) {
				opened.push(url);
			},
		},
	},
});
assert.deepEqual(opened, []);
click({ url: "https://example.org/jobs/private" });
assert.deepEqual(opened, ["http://127.0.0.1:3000/discovery#capture"]);
console.log("PASS explicit click only, no page access or credential transfer");
