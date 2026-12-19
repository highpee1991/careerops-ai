import { spawnSync } from "node:child_process";

const python =
	process.platform === "win32"
		? ".venv/Scripts/python.exe"
		: ".venv/bin/python";
const check = spawnSync(python, ["services/worker/visual_check.py"], {
	stdio: "inherit",
});
if (check.error) throw check.error;
process.exitCode = check.status ?? 1;
