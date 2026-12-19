"use client";
import { useState } from "react";
export default function Copy({ text }: { text: string }) {
	const [label, setLabel] = useState("Copy text");
	return (
		<button
			type="button"
			onClick={async () => {
				try {
					await navigator.clipboard.writeText(text);
					setLabel("Copied");
				} catch {
					setLabel("Select the text to copy manually");
				}
			}}
		>
			{label}
		</button>
	);
}
