import { cookies } from "next/headers";
import { type NextRequest, NextResponse } from "next/server";
import { allowed, api } from "../../../data";
import { worker } from "../../../worker";

export async function POST(
	req: NextRequest,
	{ params }: { params: Promise<{ id: string }> },
) {
	const { id } = await params;
	const host = req.headers.get("host");
	if (
		!/^[0-9a-f-]{36}$/.test(id) ||
		!host ||
		!/^(127\.0\.0\.1|localhost):\d{1,5}$/.test(host) ||
		req.headers.get("origin") !== `http://${host}`
	)
		return new Response(null, { status: 403 });
	const token = (await cookies()).get("session")?.value;
	if (!token || !(await allowed(token)))
		return new Response(null, { status: 403 });
	let tracker = false;
	const back = (message: string) =>
		NextResponse.redirect(
			new URL(
				tracker
					? `/?tab=applications&job=${id}&result=${message}#applications`
					: `/packet/${id}?result=${message}`,
				`http://${host}`,
			),
			303,
		);
	if (
		!req.headers.has("content-length") ||
		Number(req.headers.get("content-length")) > 1200000
	)
		return back("error");
	try {
		const f = await req.formData();
		const action = f.get("action");
		tracker = f.get("tracker") === "yes";
		if (action === "schedule" || action === "complete") {
			const event = f.get("event"),
				due = f.get("due");
			if (
				typeof event !== "string" ||
				!/^[a-f0-9-]{36}$/.test(event) ||
				(action === "schedule" &&
					(typeof due !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(due)))
			)
				return back("error");
			const r = await api("/rest/v1/rpc/set_follow_up", token, {
				job: id,
				event,
				due: action === "complete" ? null : due,
			});
			return back(
				r.ok ? (action === "complete" ? "complete" : "reminded") : "error",
			);
		}
		if (action === "event") {
			const status = f.get("status");
			if (status === "applied" && f.get("confirmed") !== "yes")
				return back("confirm");
			if (status === "ready") {
				const r = await api(
					`/rest/v1/application_packets?select=id&job_id=eq.${id}&state=eq.ready&limit=1`,
					token,
				);
				if (!r.ok || !(await r.json()).length) return back("blocked");
			}
			const r = await api("/rest/v1/application_events", token, {
				job_id: id,
				status,
				note: f.get("note") || "",
				submission_confirmed: status === "applied",
			});
			return back(r.ok ? "tracked" : "error");
		}
		if (action !== "preview" && action !== "export") return back("error");
		const data: Record<string, unknown> = {
			job: id,
			action,
			token,
			key: process.env.SUPABASE_PUBLISHABLE_KEY,
			owner: process.env.OWNER_ID,
			parent: f.get("profile"),
			revision: f.get("revision"),
			rubric: f.get("rubric"),
		};
		if (action === "preview" && f.has("editing")) {
			const included = f.getAll("include").map(String);
			data.edits = Object.fromEntries(
				included.map((k) => [k, f.get(`text-${k}`)]),
			);
			data.answers = f
				.getAll("answer")
				.map(String)
				.filter((k) => included.includes(k));
		}
		if (action === "export") {
			if (f.get("approved") !== "yes") return back("blocked");
			data.draft = f.get("draft");
			data.approved = true;
		}
		const result = JSON.parse(await worker(data));
		return back(result.saved ? action : "error");
	} catch {
		return back("error");
	}
}
