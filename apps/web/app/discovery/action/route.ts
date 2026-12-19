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
		await worker({
			action: "discovery",
			fields,
			token,
			owner: process.env.OWNER_ID,
			key: process.env.SUPABASE_PUBLISHABLE_KEY,
		});
		return NextResponse.redirect(`http://${host}/discovery?saved=1`, 303);
	} catch {
		return new Response(
			"Could not save. Check permitted fields, URL, limits and board verification before retrying.",
			{ status: 400 },
		);
	}
}
