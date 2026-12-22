"use client";
import { useState } from "react";

export type ImportRow = {
	id: string;
	revision: string;
	current_data: Record<string, string>;
};
export function ImportForm({ edit }: { edit?: ImportRow }) {
	const [message, setMessage] = useState("");
	const [readUrl, setReadUrl] = useState("");
	const [busy, setBusy] = useState(false);
	const j = edit?.current_data;
	async function read(form: HTMLFormElement) {
		const url = form.elements.namedItem("url") as HTMLInputElement;
		if (!url.reportValidity()) return;
		if (readUrl && readUrl !== url.value) {
			setMessage("Clear the previous draft before reading another listing.");
			return;
		}
		setBusy(true);
		setMessage("Checking the public posting…");
		try {
			const response = await fetch("/discovery/action", {
				method: "POST",
				body: new URLSearchParams({ operation: "preview_url", url: url.value }),
			});
			if (!response.ok) throw Error();
			const fields = await response.json();
			if (!fields.title) throw Error();
			setReadUrl(url.value);
			for (const name of [
				"title",
				"company",
				"description",
				"posted",
				"employment",
				"location",
				"arrangement",
				"source",
			]) {
				const input = form.elements.namedItem(name) as HTMLInputElement;
				if (fields[name] && (!input.value || input.value === "Unspecified"))
					input.value = fields[name];
			}
			setMessage(
				"Review the details before saving. Existing entries were kept.",
			);
		} catch {
			setMessage(
				"Could not read this listing. Paste the job text and fill in the required fields below.",
			);
		} finally {
			setBusy(false);
		}
	}
	return (
		<article id="capture">
			<h2>{edit ? "Edit imported details" : "Add a job"}</h2>
			<p>
				Use a public HTTPS listing. We can check verified Greenhouse and Lever
				boards. A check uses the board cooldown. For other sites, paste the
				details yourself. Leave unknown fields blank.
			</p>
			<form
				method="post"
				action="/discovery/action"
				onSubmit={async (e) => {
					e.preventDefault();
					if (readUrl) {
						const input = e.currentTarget.elements.namedItem(
							"url",
						) as HTMLInputElement;
						if (input.value !== readUrl) {
							setMessage(
								"The URL changed. Clear the draft and read the new listing.",
							);
							return;
						}
					}
					const body = new URLSearchParams();
					for (const [k, v] of new FormData(e.currentTarget))
						body.set(k, String(v));
					setBusy(true);
					setMessage("Saving and checking your match…");
					try {
						const res = await fetch("/discovery/action", {
							method: "POST",
							body,
						});
						if (!res.redirected || !res.ok) throw Error();
						window.location.assign(res.url);
					} catch {
						setMessage(
							"Could not confirm save. Check the public URL and fields, or reopen the job if it changed.",
						);
						setBusy(false);
					}
				}}
			>
				<input
					type="hidden"
					name="operation"
					value={edit ? "edit" : "capture"}
				/>
				{edit && (
					<>
						<input type="hidden" name="job" value={edit.id} />
						<input type="hidden" name="revision" value={edit.revision} />
					</>
				)}
				<fieldset disabled={busy} className="grid gap-3 min-w-0 sm:grid-cols-2">
					<label className="sm:col-span-2">
						Public job URL
						<input
							type="url"
							name="url"
							required
							maxLength={2048}
							readOnly={!!edit}
							defaultValue={j?.url}
						/>
					</label>
					{!edit && (
						<button
							type="button"
							onClick={(e) => {
								if (e.currentTarget.form) void read(e.currentTarget.form);
							}}
						>
							Read listing
						</button>
					)}
					<p className="sm:col-span-2" role="status">
						{message}
					</p>
					<label>
						Job title
						<input
							name="title"
							required
							maxLength={250}
							defaultValue={j?.title}
						/>
					</label>
					<label>
						Company
						<input
							name="company"
							required
							maxLength={160}
							defaultValue={j?.company}
						/>
					</label>
					<label className="sm:col-span-2">
						Job description or requirements
						<textarea
							required
							name="description"
							rows={7}
							maxLength={50000}
							defaultValue={j?.description}
						/>
					</label>
					<p className="sm:col-span-2">Optional details</p>
					<label>
						Location
						<input name="location" maxLength={400} defaultValue={j?.location} />
					</label>
					<label>
						Work arrangement
						<select
							name="arrangement"
							defaultValue={j?.arrangement || "Unspecified"}
						>
							{["Unspecified", "Remote", "Hybrid", "Onsite"].map((v) => (
								<option key={v}>{v}</option>
							))}
						</select>
					</label>
					<label>
						Salary
						<input name="salary" maxLength={200} defaultValue={j?.salary} />
					</label>
					<label>
						Employment type
						<input
							name="employment"
							maxLength={120}
							defaultValue={j?.employment}
						/>
					</label>
					<label>
						Original posting date
						<input
							name="posted"
							type="date"
							defaultValue={j?.posted?.slice(0, 10)}
						/>
					</label>
					<label>
						Source
						<input
							name="source"
							maxLength={100}
							defaultValue={j?.capture_source}
						/>
					</label>
					<button type="submit">{edit ? "Save changes" : "Save job"}</button>
					{!edit && (
						<button
							type="reset"
							onClick={() => {
								setReadUrl("");
								setMessage("");
							}}
						>
							Clear draft
						</button>
					)}
					<a href="/#jobs">Back to jobs</a>
				</fieldset>
			</form>
		</article>
	);
}
