import "server-only";
import { spawn } from "node:child_process";
import { resolve } from "node:path";
export function worker(input: unknown): Promise<string> {
	const root = resolve(process.cwd(), "../..");
	const python = resolve(
		root,
		process.platform === "win32"
			? ".venv/Scripts/python.exe"
			: ".venv/bin/python",
	);
	return new Promise((done, fail) => {
		const child = spawn(python, ["services/worker/profile_cli.py"], {
			cwd: root,
			timeout: 90000,
			windowsHide: true,
			stdio: ["pipe", "pipe", "ignore"],
			env: {
				NODE_ENV: process.env.NODE_ENV,
				SystemRoot: process.env.SystemRoot,
				PATH: process.env.PATH,
				TEMP: process.env.TEMP,
				TMP: process.env.TMP,
				ProgramFiles: process.env.ProgramFiles,
				PYTHONUTF8: "1",
				CAREEROPS_TEST_STACK: process.env.CAREEROPS_TEST_STACK,
			},
		});
		let out = "";
		child.stdout.on("data", (part) => {
			out += part;
		});
		child.once("error", fail);
		child.stdin.on("error", fail);
		child.once("close", (code) => {
			if (code === 0) done(out);
			else fail(new Error("Worker failed"));
		});
		child.stdin.end(JSON.stringify(input));
	});
}
