# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Stdlib-only Markdown to static HTML renderer for the AgtMLS manual (C2)."""

from __future__ import annotations

import html
import re
from pathlib import Path

MANUAL_DOCS: tuple[tuple[str, str, str], ...] = (
    ("architecture", "Architecture", "docs/ARCHITECTURE.md"),
    ("cli", "CLI Reference", "docs/cli.md"),
    ("comparison", "Ecosystem Comparison", "docs/COMPARISON.md"),
    ("migration", "Migration Guide", "docs/MIGRATION.md"),
    ("packaging", "Packaging and Distribution", "docs/packaging.md"),
    ("publishing", "Publishing", "docs/PUBLISHING.md"),
    ("policies", "Policies", "docs/POLICIES.md"),
    ("ecosystem", "Ecosystem", "docs/ECOSYSTEM.md"),
    ("scorecard", "Scorecard Rubric", "docs/SCORECARD.md"),
    ("implementation-plan", "Implementation Plan", "docs/IMPLEMENTATION-PLAN.md"),
    ("security", "Security Model", "SECURITY.md"),
    ("scope", "Scope and Non-Goals", "SCOPE.md"),
)

AUTHOR_FOOTER = (
    '<footer><p>© 2026 <a href="https://sebastienrousseau.com/" rel="author">'
    "Sebastien Rousseau</a>. Dual-licensed under Apache-2.0 OR MIT.</p></footer>"
)

INLINE_CODE_RE = re.compile(r"`([^`]+)`")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")
HEADING_RE = re.compile(r"^(#{1,4})\s+(.*)$")


def _inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = INLINE_CODE_RE.sub(lambda m: f"<code>{m.group(1)}</code>", escaped)
    escaped = BOLD_RE.sub(lambda m: f"<strong>{m.group(1)}</strong>", escaped)
    return LINK_RE.sub(lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', escaped)


def _flush_paragraph(buf: list[str], out: list[str]) -> None:
    if buf:
        out.append(f"<p>{_inline(' '.join(buf))}</p>")
        buf.clear()


def _flush_list(items: list[str], out: list[str]) -> None:
    if items:
        out.append("<ul>" + "".join(f"<li>{_inline(item)}</li>" for item in items) + "</ul>")
        items.clear()


def markdown_to_html(text: str) -> str:
    """Convert authored Markdown to clean, script-free HTML."""
    out: list[str] = []
    para: list[str] = []
    bullets: list[str] = []
    code_lines: list[str] = []
    in_code = False

    for line in text.splitlines():
        if line.startswith("```"):
            _flush_paragraph(para, out)
            _flush_list(bullets, out)
            if in_code:
                out.append(f"<pre><code>{html.escape(chr(10).join(code_lines))}</code></pre>")
                code_lines.clear()
            in_code = not in_code
            continue
        if in_code:
            code_lines.append(line)
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("<!--"):
            _flush_paragraph(para, out)
            _flush_list(bullets, out)
            continue
        heading = HEADING_RE.match(stripped)
        if heading:
            _flush_paragraph(para, out)
            _flush_list(bullets, out)
            level = len(heading.group(1))
            out.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
        elif stripped.startswith("- "):
            _flush_paragraph(para, out)
            bullets.append(stripped[2:].strip())
        else:
            _flush_list(bullets, out)
            para.append(stripped)

    _flush_paragraph(para, out)
    _flush_list(bullets, out)
    return "\n".join(out)


def render_manual_page(slug: str, title: str, md_text: str) -> str:
    """Render one standalone HTML manual page under `site/docs/<slug>.html`."""
    nav = " | ".join(
        f'<a href="{s}.html">{html.escape(label)}</a>'
        for s, label, _ in MANUAL_DOCS
    )
    body = markdown_to_html(md_text)
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} - AgtMLS Manual</title>
<style>
body {{ font-family: system-ui, -apple-system, Segoe UI, sans-serif; margin: 0; color: #172026; background: #f7f8fa; line-height: 1.55; }}
header, main, footer {{ max-width: 980px; margin: 0 auto; padding: 20px 24px; }}
header {{ background: #ffffff; border-bottom: 1px solid #d9dee5; max-width: none; }}
header > div {{ max-width: 980px; margin: 0 auto; }}
nav {{ font-size: 0.92em; margin-top: 8px; }}
pre {{ background: #eef2f6; padding: 14px; overflow-x: auto; border-radius: 6px; }}
code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.92em; }}
</style>
</head>
<body>
<header><div>
<a href="../index.html">AgtMLS Registry Catalog</a>
<nav>{nav}</nav>
</div></header>
<main data-page="{html.escape(slug)}">
{body}
</main>
{AUTHOR_FOOTER}
</body>
</html>
"""


def render_manual_pages(root: Path) -> dict[str, str]:
    """Return `{rel_path: html_content}` for every available manual document."""
    pages: dict[str, str] = {}
    for slug, title, rel in MANUAL_DOCS:
        src = root / rel
        if src.is_file():
            pages[f"site/docs/{slug}.html"] = render_manual_page(slug, title, src.read_text(encoding="utf-8"))
    return pages
