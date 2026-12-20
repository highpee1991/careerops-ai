// Only the local authenticated review page has a capture form.
if (
	location.origin === "http://127.0.0.1:3000" &&
	location.pathname === "/discovery"
) {
	chrome.runtime.onMessage.addListener((msg, sender, reply) => {
		if (
			sender.id !== chrome.runtime.id ||
			msg.type !== "draft" ||
			location.hash !== "#capture"
		)
			return;
		const form = document.querySelector("#capture form");
		if (!form) {
			reply(false);
			return;
		}
		for (const name of [
			"url",
			"title",
			"company",
			"description",
			"location",
			"posted",
			"arrangement",
		]) {
			const field = form.elements.namedItem(name);
			if (field && typeof msg.fields[name] === "string")
				field.value = msg.fields[name];
		}

		form.elements.namedItem("title").focus();
		reply(true);
	});
}
