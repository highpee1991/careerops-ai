"use client";
import { useState } from "react";
export default function Compare() {
	const [result, setResult] = useState<{
		coverage: number | null;
		present: string[];
		missing: string[];
	} | null>(null);
	const [error, setError] = useState(false);
	return (
		<details className="mt-4">
			<summary>Compare a job description from another board</summary>
			<p>
				Search{" "}
				<a
					href="https://www.linkedin.com/jobs/search/?keywords=DevOps&location=Nigeria&f_TPR=r604800"
					target="_blank"
					rel="noreferrer"
				>
					LinkedIn ↗
				</a>{" "}
				or{" "}
				<a
					href="https://ng.indeed.com/jobs?q=cloud+engineer&fromage=7"
					target="_blank"
					rel="noreferrer"
				>
					Indeed ↗
				</a>
				. Paste a description you have permission to use. This check stays local
				and is not saved.
			</p>
			<form
				onSubmit={async (e) => {
					e.preventDefault();
					setError(false);
					setResult(null);
					try {
						const res = await fetch("/profile/action", {
							method: "POST",
							body: new FormData(e.currentTarget),
							redirect: "error",
						});
						if (!res.ok) throw Error();
						setResult(await res.json());
					} catch {
						setError(true);
					}
				}}
			>
				<input type="hidden" name="action" value="compare" />
				<textarea
					aria-label="Job description"
					placeholder="Paste the job requirements here"
					className="block border rounded-xl p-3 w-full my-3"
					name="description"
					required
					rows={5}
					maxLength={50000}
					onChange={() => setResult(null)}
				/>
				<button type="submit">Compare with my CV</button>
			</form>
			{error && (
				<p role="alert">
					Check the description and upload your CV in Career profile first.
				</p>
			)}
			{result && (
				<div role="status">
					<strong>
						{result.coverage === null
							? "Fewer than four terms detected"
							: `${result.coverage}% keyword coverage`}
					</strong>
					<p>In your CV · {result.present.join(", ") || "None detected"}</p>
					<p>
						Missing from CV · {result.missing.join(", ") || "None detected"}
					</p>
				</div>
			)}
		</details>
	);
}
