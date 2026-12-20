import { cookies } from "next/headers";
import { allowed, api } from "../../data";
import { defaults, group, type Profile } from "../model";

export async function GET(req: Request) {
	const token = (await cookies()).get("session")?.value;
	if (!token || !(await allowed(token)))
		return new Response(null, { status: 403 });
	const query = new URL(req.url).searchParams;
	const fact = query.get("fact");
	const offset = Number(query.get("offset") || 0);
	if (!Number.isSafeInteger(offset) || offset < 0)
		return new Response(null, { status: 400 });
	const table = fact ? "profile_versions" : "current_profile";
	const result = await api(
		"/rest/v1/" +
			table +
			"?select=id,parent_id,created_at,facts,preferences&order=created_at.desc,id.desc&limit=" +
			(fact ? 10 : 1) +
			"&offset=" +
			(fact ? offset : 0),
		token,
	);
	if (!result.ok) return new Response(null, { status: 503 });
	const versions: Profile[] = await result.json();
	const headers = {
		"Cache-Control": "private, no-store",
		"X-Content-Type-Options": "nosniff",
	};
	if (fact)
		return Response.json(
			{
				more: versions.length === 10,
				records: versions.flatMap((v) => {
					const entry = group(v.facts).find((f) => f.id === fact);
					return entry ? [{ version: v.id, at: v.created_at, entry }] : [];
				}),
			},
			{ headers },
		);
	const profile = versions[0];
	if (!profile) return new Response(null, { status: 404 });
	return Response.json(
		{
			schema: "careerops.profile.v1",
			exportedAt: new Date().toISOString(),
			version: profile.id,
			parent: profile.parent_id,
			createdAt: profile.created_at,
			preferences: { ...defaults, ...profile.preferences },
			preferencesSaved: Object.keys(profile.preferences).length > 0,
			facts: group(profile.facts).map((f) => ({
				...f,
				origin: f.line ? `Master CV line ${f.line}` : "Owner entry",
			})),
		},
		{
			headers: {
				...headers,
				"Content-Disposition": 'attachment; filename="career-profile.json"',
			},
		},
	);
}
