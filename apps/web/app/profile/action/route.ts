import { spawn } from "node:child_process";
import { resolve } from "node:path";
import { cookies } from "next/headers";
import { type NextRequest, NextResponse } from "next/server";
import { allowed } from "../../data";

function worker(input: unknown): Promise<string> {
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
export async function POST(req: NextRequest) {
	const host = req.headers.get("host");
	if (
		!host ||
		!/^(127\.0\.0\.1|localhost):\d{1,5}$/.test(host) ||
		req.headers.get("origin") !== `http://${host}`
	)
		return new Response(null, { status: 403 });
	const token = (await cookies()).get("session")?.value;
	if (!token || !(await allowed(token)))
		return new Response(null, { status: 403 });
	const back = (query: string) =>
		NextResponse.redirect(new URL(`/profile?${query}`, `http://${host}`), 303);
	if (
		!req.headers.has("content-length") ||
		Number(req.headers.get("content-length")) > 1200000
	)
		return back("error=size");
	try {
		const form = await req.formData();
		const action = form.get("action");
		const data: Record<string, unknown> = {
			action,
			token,
			owner: process.env.OWNER_ID,
			key: process.env.SUPABASE_PUBLISHABLE_KEY,
			parent: form.get("parent") || null,
		};
		if (action === "import") {
			const file = form.get("cv");
			if (!(file instanceof File) || file.size > 1048576 || !file.size)
				return back("error=size");
			data.ext = file.name.split(".").pop()?.toLowerCase();
			data.file = Buffer.from(await file.arrayBuffer()).toString("base64");
		} else if (action === "review") {
			data.choices = Object.fromEntries(
				form.getAll("confirmed").map((id) => [id, form.get(`context-${id}`)]),
			);
			if (Object.values(data.choices as object).includes("unspecified"))
				return back("error=context");
		} else if (action !== "score" && action !== "external")
			return new Response(null, { status: 400 });
		if (action === "external" && form.get("consent") !== "yes")
			return back("error=provider");
		const result = JSON.parse(await worker(data));
		if (result.saved) return back("saved=1");
		return back(
			`ranked=${result.ranked}&pending=${result.pending}&failed=${result.failed}`,
		);
	} catch {
		return back("error=worker");
	}
}
