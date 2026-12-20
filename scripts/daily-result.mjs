export function dailyResult(result) {
	const scans = [];
	let summary = null;
	for (const line of (result.stdout || "").split(/\r?\n/)) {
		if (line.startsWith("SUMMARY ")) summary = JSON.parse(line.slice(8));
		const match =
			/^([\w:-]+) (success|partial|failed|skipped|deferred)\b(?: pages (\d+) scanned (\d+) retained (\d+) invalid (\d+))?/.exec(
				line,
			);
		if (match)
			scans.push({
				source: match[1],
				status: match[2],
				...(match[3]
					? {
							pages: Number(match[3]),
							scanned: Number(match[4]),
							retained: Number(match[5]),
							invalid: Number(match[6]),
						}
					: {}),
			});
	}
	const failed = result.status !== 0 || !summary;
	const partial = scans.some(
		(s) => s.status === "partial" || s.status === "failed",
	);
	return {
		event: failed ? "failed" : partial ? "partial" : "completed",
		code: failed ? 1 : partial ? 2 : 0,
		scans,
		summary,
	};
}
