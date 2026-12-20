import assert from "node:assert/strict";
import { dailyResult } from "./daily-result.mjs";
const run = (line, status = 0) =>
	dailyResult({ stdout: line + '\r\nSUMMARY {"active":0}', status });
const row = run(
	"ashby:example partial pages 1 scanned 3 retained 2 invalid 1 discarded text",
);
assert.equal(row.code, 2);
assert.equal(row.event, "partial");
assert.deepEqual(row.scans, [
	{
		source: "ashby:example",
		status: "partial",
		pages: 1,
		scanned: 3,
		retained: 2,
		invalid: 1,
	},
]);
assert.equal(run("example failed", 1).code, 1);
assert.equal(dailyResult({ status: 0, stdout: "" }).code, 1);
assert.equal(run("example success").code, 0);
assert.equal(run("example skipped until tomorrow").scans[0].status, "skipped");
console.log("PASS daily summary, partial, failure and cooldown reporting");
