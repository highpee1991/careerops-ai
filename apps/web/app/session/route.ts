import { type NextRequest, NextResponse } from "next/server";
import { allowed, api } from "../data";
export async function POST(req: NextRequest) {
	const host = req.headers.get("host");
	if (!host || !/^(127\.0\.0\.1|localhost):\d{1,5}$/.test(host))
		return new Response(null, { status: 403 });
	const base = `http://${host}`;
	if (req.headers.get("origin") !== base)
		return new Response(null, { status: 403 });
	const form = await req.formData();
	const response = NextResponse.redirect(new URL("/", base), 303);
	if (form.has("logout")) {
		response.cookies.delete("session");
		return response;
	}
	const email = form.get("email"),
		password = form.get("password");
	if (
		typeof email !== "string" ||
		typeof password !== "string" ||
		email.length > 254 ||
		password.length > 256
	)
		return new Response(null, { status: 400 });
	try {
		const res = await api("/auth/v1/token?grant_type=password", undefined, {
			email,
			password,
		});
		if (res.ok) {
			const { access_token: token, expires_in } = await res.json();
			if (token && (await allowed(token))) {
				response.cookies.set("session", token, {
					httpOnly: true,
					sameSite: "strict",
					path: "/",
					maxAge: Math.min(3600, expires_in),
					secure: req.nextUrl.protocol === "https:",
				});
				return response;
			}
		}
	} catch {
		return NextResponse.redirect(new URL("/?error=offline", base), 303);
	}
	return NextResponse.redirect(new URL("/?error=denied", base), 303);
}
