"""Build the static GitHub Pages site in docs/ from a deepwiki-open cache file (wiki.json)."""

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent
OUT = ROOT / "docs"
REPO = "nareshshah139/Clinic_Management_System"


def blob_url(path: str, ref: str, lines: str | None = None) -> str:
    url = f"https://github.com/{REPO}/blob/{ref}/{path.removeprefix('./').lstrip('/')}"
    if lines:
        start, _, end = lines.partition("-")
        url += f"#L{start}" + (f"-L{end}" if end else "")
    return url


def link_sources(md: str, ref: str) -> str:
    # [path:12-34]() -> line-anchored GitHub link
    md = re.sub(
        r"\[([^\]\s:]+):(\d+(?:-\d+)?)\]\(\)",
        lambda m: f"[{m[1]}:{m[2]}]({blob_url(m[1], ref, m[2])})",
        md,
    )
    # [path]() or [path](path) for repo files -> GitHub link
    md = re.sub(
        r"\[([^\]\s]+)\]\((\1)?\)",
        lambda m: f"[{m[1]}]({blob_url(m[1], ref)})",
        md,
    )
    return md


def page_html(title: str, body_md: str, nav: str, wiki_title: str, page_id: str) -> str:
    source_json = json.dumps(body_md).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><link rel="icon" href="data:,">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · {html.escape(wiki_title)}</title>
<link rel="stylesheet" href="assets/style.css">
</head>
<body data-page="{page_id}">
<button class="nav-toggle" aria-label="Toggle navigation">☰</button>
<nav class="sidebar">{nav}</nav>
<main><article id="content" class="markdown">Loading…</article></main>
<script type="application/json" id="source">{source_json}</script>
<script src="https://cdn.jsdelivr.net/npm/marked@12.0.2/marked.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/dompurify@3.1.6/dist/purify.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/mermaid@10.9.1/dist/mermaid.min.js"></script>
<script src="assets/app.js"></script>
</body>
</html>
"""


def main(ref: str) -> None:
    data = json.loads((ROOT / "wiki.json").read_text())
    structure = data["wiki_structure"]
    pages = data["generated_pages"]
    by_id = {p["id"]: p for p in structure["pages"]}
    sections = {s["id"]: s for s in structure.get("sections") or []}
    order = [pid for sid in structure.get("rootSections") or [] for pid in sections[sid]["pages"]]
    order += [p["id"] for p in structure["pages"] if p["id"] not in order]

    def nav_for(current: str) -> str:
        parts = [
            f'<a class="wiki-title" href="index.html">{html.escape(structure["title"])}</a>',
            f'<p class="wiki-desc">{html.escape(structure.get("description", ""))}</p>',
        ]
        groups = [(sections[s]["title"], sections[s]["pages"]) for s in structure.get("rootSections") or []]
        if not groups:
            groups = [("Pages", order)]
        for name, pids in groups:
            parts.append(f"<h4>{html.escape(name)}</h4><ul>")
            for pid in pids:
                cls = ' class="active"' if pid == current else ""
                parts.append(f'<li><a{cls} href="{pid}.html">{html.escape(by_id[pid]["title"])}</a></li>')
            parts.append("</ul>")
        parts.append(
            f'<p class="meta">Generated with deepwiki-open from '
            f'<a href="https://github.com/{REPO}/tree/{ref}">{REPO}@{ref[:7]}</a></p>'
        )
        return "".join(parts)

    OUT.mkdir(exist_ok=True)
    for pid in order:
        content = link_sources(pages[pid]["content"], ref)
        (OUT / f"{pid}.html").write_text(
            page_html(by_id[pid]["title"], content, nav_for(pid), structure["title"], pid)
        )
    (OUT / "index.html").write_text(
        f'<!doctype html><meta http-equiv="refresh" content="0; url={order[0]}.html">'
        f'<a href="{order[0]}.html">{html.escape(structure["title"])}</a>'
    )
    (OUT / ".nojekyll").write_text("")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
