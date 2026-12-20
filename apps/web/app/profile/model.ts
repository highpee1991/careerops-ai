export const sections = {
	identity: "Personal & professional details",
	summary: "Professional summary",
	employment: "Employment history",
	skills: "Technical skills",
	projects: "Projects & portfolio",
	education: "Education",
	credentials: "Certifications & training",
	leadership: "Leadership & transferable skills",
	evidence: "Supporting evidence",
	preferences: "Career preferences",
};
export type Section = keyof typeof sections;
export const order = Object.keys(sections) as Section[];
export const statuses = [
	"unconfirmed",
	"confirmed",
	"rejected",
	"disputed",
	"unsupported",
];
export const contexts = [
	"unspecified",
	"name",
	"contact",
	"employment",
	"skills",
	"project",
	"lab",
	"education",
	"certification",
	"other",
];
export const preferences = {
	roles: "Primary target roles",
	adjacent: "Adjacent roles",
	specialties: "Technical specializations",
	clouds: "Preferred cloud platforms",
	seniority: "Seniority levels",
	employment: "Employment types",
	geography: "Geographic preferences",
	arrangements: "Work arrangements",
	objectives: "Career objectives",
};
export const defaults = {
	roles: "",
	adjacent: "",
	specialties: "",
	clouds: "",
	seniority: "Junior, associate, intermediate, mid-level, senior, lead",
	employment: "",
	geography: "Nigeria first, international remote where Nigeria is eligible",
	arrangements: "Onsite, hybrid, remote in Nigeria",
	objectives: "",
	days: 14,
	excludeInternships: true,
};
export type Prefs = typeof defaults;
export type Fact = {
	id: string;
	line: number;
	text: string;
	style?: string;
	kind: string;
	verified: boolean;
	context: string;
	status?: string;
	reviewed?: string;
	modified?: string;
	details?: {
		section?: Section;
		fragments?: { id: string; line: number; text: string }[];
		related?: string[];
		conflicts?: string[];
		[key: string]: unknown;
	};
};
export type Profile = {
	id: string;
	parent_id: string | null;
	created_at: string;
	facts: Fact[];
	preferences: Partial<Prefs>;
};
export type Row = Fact & { section: Section; status: string };
const headings: [Section, RegExp][] = [
	[
		"summary",
		/^(?:professional |career |executive )?(summary|profile|objective|about me)$/i,
	],
	[
		"skills",
		/^(technical |core |key |relevant )?(skills|competencies|expertise|tools|technologies)( & tools)?$/i,
	],
	[
		"employment",
		/^(professional |work |relevant |employment |career )?(experience|history|employment)$/i,
	],
	[
		"projects",
		/^(technical |personal |selected |independent |cloud |key |relevant |professional |featured ){0,3}(projects|portfolio|labs)( & projects)?$/i,
	],
	["education", /^education(al background)?$/i],
	[
		"credentials",
		/^(professional )?(certifications?|courses|training|licenses)(?: (?:and|&) (?:training|certifications?|courses|licenses|education|development))?$/i,
	],
	[
		"leadership",
		/^(leadership|volunteering|transferable skills|soft skills|awards).*$/i,
	],
	["evidence", /^(publications|references|links)$/i],
];
export function group(facts: Fact[]): Row[] {
	let current: Section | undefined;
	const byContext: Record<string, Section> = {
		name: "identity",
		contact: "identity",
		employment: "employment",
		skills: "skills",
		project: "projects",
		lab: "projects",
		education: "education",
		certification: "credentials",
	};
	const byKind: Record<string, Section> = {
		skill: "skills",
		project: "projects",
		education: "education",
		certificate: "credentials",
		link: "evidence",
		role: "employment",
		metric: "employment",
		date: "employment",
	};
	return facts.map((f) => {
		const heading = headings.find(([, r]) =>
			r.test(f.text.trim().replace(/:$/, "")),
		)?.[0];
		if (heading && f.line) current = heading;
		const section =
			f.details?.section ??
			byContext[f.context] ??
			current ??
			(f.line <= 3 || /@/.test(f.text)
				? "identity"
				: (byKind[f.kind] ?? "summary"));
		return {
			...f,
			section,
			status: f.status || (f.verified ? "confirmed" : "unconfirmed"),
		};
	});
}
export function warnings(row: Row, rows: Row[]) {
	const clean = (x: unknown) =>
		String(x ?? "")
			.trim()
			.replace(/\s+/g, " ")
			.toLowerCase();
	const notes = new Set<string>();
	for (const other of rows) {
		if (row.id === other.id || other.status === "rejected") continue;
		if (clean(row.text) === clean(other.text)) notes.add("Duplicate wording");
		if (
			row.details?.canonical &&
			clean(row.details.canonical) === clean(other.details?.canonical)
		)
			notes.add(
				row.details.proficiency !== other.details?.proficiency
					? "Conflicting skill levels"
					: "Repeated skill",
			);
		if (row.context === "name" && other.context === "name")
			notes.add("Multiple name claims");
		if (
			row.details?.conflicts?.includes(other.id) ||
			other.details?.conflicts?.includes(row.id)
		)
			notes.add("Conflicting evidence");
	}
	return [...notes];
}
