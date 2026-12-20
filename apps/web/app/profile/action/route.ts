import { cookies } from "next/headers";
import { type NextRequest, NextResponse } from "next/server";
import { allowed } from "../../data";
import { worker } from "../../worker";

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
			auto: true,
			owner: process.env.OWNER_ID,
			key: process.env.SUPABASE_PUBLISHABLE_KEY,
			parent: form.get("parent") || null,
		};
		if (action === "compare") {
			const description = form.get("description");
			if (
				typeof description !== "string" ||
				!description.trim() ||
				description.length > 50000
			)
				return new Response(null, { status: 400 });
			return NextResponse.json(
				JSON.parse(await worker({ ...data, description })),
				{ headers: { "Cache-Control": "no-store" } },
			);
		}
		if (action === "manage" || action === "organize") {
			const payload = form.get("payload");
			if (typeof payload !== "string" || payload.length > 80000)
				return new Response(null, { status: 400 });
			data.payload = JSON.parse(payload);
			return NextResponse.json(JSON.parse(await worker(data)), {
				headers: { "Cache-Control": "no-store" },
			});
		}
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
		} else if (
			action !== "score" &&
			action !== "external" &&
			action !== "confirm"
		)
			return new Response(null, { status: 400 });
		if (action === "external" && form.get("consent") !== "yes")
			return back("error=provider");
		const result = JSON.parse(await worker(data));
		if (result.saved) return back("saved=1");
		return back(
			`ranked=${result.ranked}&pending=${result.pending}&failed=${result.failed}&generated=${result.generated}`,
		);
	} catch {
		if (req.headers.get("accept") === "application/json")
			return NextResponse.json(
				{
					error:
						"Check evidence, context and competing claims. Reload if another tab saved changes.",
				},
				{ status: 409 },
			);
		return back("error=worker");
	}
}
