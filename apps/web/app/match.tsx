type Evidence = {
	term: string;
	quote: string;
	mandatory: boolean;
	category: string;
	credit: number;
	fact_ids: string[];
};
export type Match = {
	score: number | null;
	rubric: string | null;
	report: {
		reason?: string;
		confidence: string;
		band: string;
		weights: Record<string, number>;
		breakdown: Record<string, number>;
		rows: Evidence[];
		mandatory_gaps: string[];
	} | null;
};
export function Explanation({ row }: { row: Match }) {
	const m = row.report;
	if (!m || !row.score)
		return (
			<p>
				{m?.reason ||
					"Not enough evidence. Check the description and refresh local matches"}{" "}
				· <a href="/profile">Review profile</a>
			</p>
		);
	return (
		<div className="my-4 p-4 rounded-xl bg-emerald-50">
			<strong>
				{row.score}/100 · {m.band}
			</strong>{" "}
			· {m.confidence} confidence
			<p>Mandatory gaps: {m.mandatory_gaps.join(", ") || "None detected"}</p>
			<details open>
				<summary>Match evidence and gaps</summary>
				<p>
					Internal fit estimate · {row.rubric}. Only detected requirements are
					assessed. Missing categories are excluded from the denominator.
				</p>
				{Object.entries(m.breakdown).map(([key, v]) => (
					<p key={key}>
						{key} · {Math.round(v * 100)}% met · weight {m.weights[key]}
					</p>
				))}
				{m.rows.map((r) => (
					<div className="mt-4 border-t pt-3" key={r.term + r.quote}>
						<b>
							{r.term} ·{" "}
							{r.credit === 1 ? "Matched" : r.credit ? "Partial" : "Missing"}
						</b>{" "}
						· {r.category}
						{r.mandatory ? " · Mandatory" : ""}
						<p className="wrap-anywhere">{r.quote}</p>
						{r.fact_ids.map((id) => (
							<a
								key={id}
								className="mr-3"
								href={`/profile?section=evidence#fact-${id}`}
							>
								Approved fact {id.slice(0, 8)}
							</a>
						))}
					</div>
				))}
			</details>
		</div>
	);
}
