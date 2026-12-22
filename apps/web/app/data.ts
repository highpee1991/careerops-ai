import "server-only";
export async function api(
	path: string,
	token?: string,
	body?: unknown,
	count = false,
) {
	const key = process.env.SUPABASE_PUBLISHABLE_KEY;
	if (
		!key ||
		!process.env.OWNER_ID ||
		process.env.SUPABASE_URL !==
			(process.env.CAREEROPS_TEST_STACK === "1"
				? "http://127.0.0.1:55321"
				: "http://127.0.0.1:54321")
	)
		throw Error("Run npm run fixture first");
	return fetch(process.env.SUPABASE_URL + path, {
		method: body ? "POST" : "GET",
		cache: "no-store",
		redirect: "error",
		headers: {
			apikey: key,
			...(count ? { Prefer: "count=exact" } : {}),
			"Content-Type": "application/json",
			...(token ? { Authorization: `Bearer ${token}` } : {}),
		},
		body: body ? JSON.stringify(body) : undefined,
		signal: AbortSignal.timeout(8000),
	});
}
export async function allowed(token: string) {
	const res = await api("/auth/v1/user", token);
	return res.ok && (await res.json()).id === process.env.OWNER_ID;
}
