// No access to page content, cookies, tab URLs or credentials.
chrome.action.onClicked.addListener(() => {
	chrome.tabs.create({ url: "http://127.0.0.1:3000/discovery#capture" });
});
