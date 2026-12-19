import { createHash } from "node:crypto";
import { cookies } from "next/headers";
import { allowed, api } from "../../../data";
export async function GET(
	req: Request,
	{ params }: { params: Promise<{ id: string }> },
) {
	const { id } = await params;
	const url = new URL(req.url);
	const format = url.searchParams.get("format");
	const packet = url.searchParams.get("version");
	const denied = () => new Response(null, { status: 404 });
	if (
		!packet ||
		![packet, id].every((x) => /^[a-f0-9-]{36}$/.test(x)) ||
		(format !== "docx" && format !== "pdf")
	)
		return denied();
	const token = (await cookies()).get("session")?.value;
	if (!token || !(await allowed(token))) return denied();
	const response = await api(
		`/rest/v1/application_packets?select=hashes&id=eq.${packet}&job_id=eq.${id}&state=eq.ready`,
		token,
	);
	if (!response.ok) return denied();
	const [record] = await response.json();
	if (!record) return denied();
	const file = await api(
		`/storage/v1/object/career-packets/${process.env.OWNER_ID}/${packet}.${format}`,
		token,
	);
	if (!file.ok) return denied();
	const bytes = await file.arrayBuffer();
	if (
		createHash("sha256").update(Buffer.from(bytes)).digest("hex") !==
		record.hashes[format]
	)
		return denied();
	return new Response(bytes, {
		headers: {
			"Content-Type":
				format === "pdf"
					? "application/pdf"
					: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
			"Content-Disposition": `attachment; filename="CareerOps-${packet.slice(0, 8)}.${format}"`,
			"Cache-Control": "private, no-store",
			"X-Content-Type-Options": "nosniff",
		},
	});
}
