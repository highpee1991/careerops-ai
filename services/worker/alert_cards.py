"""Read bounded job cards as inert text. No browser, link resolution or network."""

import re
from html.parser import HTMLParser

FIELDS = {
    "title": "title",
    "job title": "title",
    "company": "company",
    "employer": "company",
    "location": "location",
    "job location": "location",
}
BLOCKED = {
    "script",
    "style",
    "iframe",
    "blockquote",
    "template",
    "noscript",
    "head",
    "form",
    "svg",
}
BREAK = {
    "p",
    "tr",
    "td",
    "br",
    "div",
    "li",
    "article",
    "h1",
    "h2",
    "h3",
    "h4",
    "hr",
    "span",
    "table",
}
VOID = {
    "img",
    "hr",
    "br",
    "meta",
    "input",
    "link",
    "source",
    "wbr",
    "area",
    "base",
    "col",
    "embed",
    "param",
    "track",
}
CTA = re.compile(r"(?i)(?:view|see|apply|read|learn|save|show)\b.{0,24}$")
UNSAFE = re.compile(
    r"(?i)@|://|[<>]|unsubscribe|manage alerts|privacy policy|sent to|view in browser|recommended for|jobs for you|^hi[, ]|^dear |[\x00-\x1f\u202a-\u202e\u2066-\u2069]"
)


class Cards(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.rows: list[tuple[str, str]] = []
        self.buffer: list[str] = []
        self.href = ""
        self.skipped: list[str] = []

    def flush(self) -> None:
        value = " ".join(" ".join(self.buffer).split())
        if value:
            self.rows.append((value, self.href))
        self.buffer.clear()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = dict(attrs)
        if (
            self.skipped
            or tag in BLOCKED
            or "hidden" in a
            or a.get("aria-hidden") == "true"
            or "gmail_quote" in (a.get("class") or "")
            or re.search(
                r"display\s*:\s*none|visibility\s*:\s*hidden",
                a.get("style") or "",
                re.IGNORECASE,
            )
        ):
            if tag not in VOID:
                self.skipped.append(tag)
            return
        if tag == "a":
            self.flush()
            self.href = a.get("href") or ""
        elif tag in BREAK and not self.href:
            self.flush()

    def handle_endtag(self, tag: str) -> None:
        if self.skipped:
            if tag == self.skipped[-1]:
                self.skipped.pop()
            return
        if tag == "a":
            self.flush()
            self.href = ""
        elif tag in BREAK and not self.href:
            self.flush()

    def handle_data(self, data: str) -> None:
        if not self.skipped:
            self.buffer.append(data)


def safe_fields(fields: dict[str, str]) -> bool:
    return all(
        1 < len(fields.get(key, "")) <= 160
        and not UNSAFE.search(fields[key])
        and not re.search(
            r"(?i)^(?:description|posted|summary|subject|from|to|salary|date|job title|company|employer|location|title):|(?:\d[\s()+-]*){8}",
            fields[key],
        )
        and not CTA.fullmatch(fields[key])
        for key in ("company", "title", "location")
    )


def extract(provider: str, title: str, lines: list[str]) -> dict[str, str]:
    fields = {}
    title = re.sub(r"(?i)^job title:\s*", "", title)
    if provider == "MyJobMag" and " at " in title:
        title, fields["company"] = title.rsplit(" at ", 1)
    fields["title"] = title
    for line in lines:
        if len(line) > 320:
            return {}
        key, sep, value = line.partition(":")
        if sep and key.lower() in FIELDS:
            key = FIELDS[key.lower()]
            if key in fields and fields[key] != value.strip():
                return {}
            fields[key] = value.strip()
        elif "company" not in fields:
            parts = re.split(r"\s+[·•|–]\s+|\s+-\s+", line, maxsplit=1)
            fields["company"] = parts[0]
            if len(parts) > 1:
                fields["location"] = parts[1]
        elif "location" not in fields:
            fields["location"] = line
        if safe_fields(fields):
            return fields
    return {}


def templates(body: str, provider: str, html: bool) -> list[dict[str, str]]:
    if html:
        parser = Cards()
        parser.feed(body)
        parser.close()
        parser.flush()
        rows = parser.rows
    else:
        rows = [
            (s, s if s.startswith("https://") else "")
            for line in body.splitlines()
            if (s := line.strip())
        ]
    results = []
    previous: list[str] = []
    for i, (text, href) in enumerate(rows):
        if not href:
            previous.append(text)
            continue
        if text == href or CTA.fullmatch(text):
            lines = previous[-3:]
            fields = extract(provider, lines[0], lines[1:]) if len(lines) >= 2 else {}
        else:
            lines = []
            for line, link in rows[i + 1 : i + 4]:
                if link:
                    break
                lines.append(line)
            fields = extract(provider, text, lines)
        previous = []
        if fields:
            results.append({**fields, "url": href})
    return results
