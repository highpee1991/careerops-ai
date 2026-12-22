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
	if (
		!/^application\/x-www-form-urlencoded(?:;|$)/i.test(
			req.headers.get("content-type") || "",
		) ||
		!Number(req.headers.get("content-length")) ||
		Number(req.headers.get("content-length")) > 220000
	)
		return new Response(null, { status: 413 });
	try {
		const fields = Object.fromEntries(new URLSearchParams(await req.text()));
		const output = await worker({
			action: "discovery",
			fields,
			token,
			owner: process.env.OWNER_ID,
			key: process.env.SUPABASE_PUBLISHABLE_KEY,
		});
		if (fields.operation === "preview_url")
			return NextResponse.json(JSON.parse(output));
		if (fields.operation === "rank_jobs") {
			const stats = JSON.parse(output);
			return NextResponse.redirect(
				new URL(
					"/?ranked=" +
						stats.ranked +
						"&pending=" +
						stats.pending +
						"&failed=" +
						stats.failed +
						"#jobs",
					`http://${host}`,
				),
				303,
			);
		}
		if (fields.operation === "capture" || fields.operation === "edit") {
			const result = JSON.parse(output);
			const href = new URL("/", `http://${host}`);
			href.searchParams.set("job", result.job);
			href.searchParams.set(
				"saved",
				result.duplicate
					? "duplicate"
					: fields.operation === "edit"
						? "updated"
						: "saved",
			);
			return NextResponse.redirect(href, 303);
		}
		return NextResponse.redirect(`http://${host}/discovery?saved=1`, 303);
	} catch {
		return new Response(
			"Could not save. Check permitted fields, URL, limits and board verification before retrying.",
			{ status: 400 },
		);
	}
}
