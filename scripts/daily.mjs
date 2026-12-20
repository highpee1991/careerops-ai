import { dailyResult } from "./daily-result.mjs";
// One local invocation. Windows Task Scheduler owns missed starts and retries.
import { spawnSync } from "node:child_process";
import { appendFileSync, mkdirSync } from "node:fs";
import { createServer } from "node:net";
import { fileURLToPath } from "node:url";
process.chdir(fileURLToPath(new URL("../", import.meta.url)));
mkdirSync("private", { recursive: true });
const started = new Date();
const log = (event, fields = {}) => {
	const row = {
		at: new Date().toISOString(),
		started: started.toISOString(),
		event,
		...fields,
	};
	appendFileSync("private/daily.jsonl", JSON.stringify(row) + "\n", {
		mode: 0o600,
	});
	console.log(JSON.stringify(row));
};
const lock = createServer((socket) => socket.destroy());
lock.once("error", () => {
	log("locked");
	process.exitCode = 1;
});
lock.listen(32820, "127.0.0.1", () => {
	try {
		log("start");
		const result = spawnSync(
			process.execPath,
			["scripts/discover.mjs", "--live", "--daily"],
			{ encoding: "utf8", windowsHide: true, timeout: 1500000 },
		);
		const { event, code, scans, summary } = dailyResult(result);
		log(event, { scans, summary });
		process.exitCode = code;
	} catch {
		log("failed");
		process.exitCode = 1;
	} finally {
		lock.close();
	}
});
