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
IMAGE_RE = re.compile(r"^!\[([^\]]*)\]\((https?://[^)]+)\)$")
HEADING_RE = re.compile(r"^(#{1,4})\s+(.*)$")
TABLE_SEP_RE = re.compile(r"^\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?$")


def _inline(text: str) -> str:
    escaped = html.escape(text)
    escaped = INLINE_CODE_RE.sub(lambda m: f"<code>{m.group(1)}</code>", escaped)
    escaped = BOLD_RE.sub(lambda m: f"<strong>{m.group(1)}</strong>", escaped)
    return LINK_RE.sub(lambda m: f'<a href="{m.group(2)}">{m.group(1)}</a>', escaped)


def _split_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _flush_paragraph(buf: list[str], out: list[str]) -> None:
    if buf:
        out.append(f"<p>{_inline(' '.join(buf))}</p>")
        buf.clear()


def _flush_list(items: list[str], out: list[str]) -> None:
    if items:
        out.append("<ul>" + "".join(f"<li>{_inline(item)}</li>" for item in items) + "</ul>")
        items.clear()


def _flush_table(rows: list[str], out: list[str]) -> None:
    if not rows:
        return
    headers = _split_row(rows[0])
    body_rows = [r for r in rows[1:] if not TABLE_SEP_RE.match(r.strip())]
    thead = "".join(f"<th>{_inline(c)}</th>" for c in headers)
    tbody = "".join(
        "<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in _split_row(row)) + "</tr>"
        for row in body_rows
    )
    out.append(f"<table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>")
    rows.clear()


def _flush_all(para: list[str], bullets: list[str], table: list[str], out: list[str]) -> None:
    _flush_paragraph(para, out)
    _flush_list(bullets, out)
    _flush_table(table, out)


def _render_code_block(lang: str, code_lines: list[str]) -> str:
    escaped = html.escape("\n".join(code_lines))
    if lang == "mermaid":
        return (
            '<figure class="diagram"><figcaption>Mermaid diagram</figcaption>'
            f'<pre class="mermaid-source"><code>{escaped}</code></pre></figure>'
        )
    return f"<pre><code>{escaped}</code></pre>"


def _render_image(alt: str, src: str) -> str:
    safe_alt = html.escape(alt)
    safe_src = html.escape(src)
    return (
        f'<figure class="diagram"><img src="{safe_src}" alt="{safe_alt}">'
        f"<figcaption>{safe_alt}</figcaption></figure>"
    )


def _handle_prose(
    stripped: str, para: list[str], bullets: list[str], table: list[str], out: list[str]
) -> None:
    if not stripped or stripped.startswith("<!--"):
        _flush_all(para, bullets, table, out)
        return
    heading = HEADING_RE.match(stripped)
    if heading:
        _flush_all(para, bullets, table, out)
        level = len(heading.group(1))
        out.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
        return
    img = IMAGE_RE.match(stripped)
    if img:
        _flush_all(para, bullets, table, out)
        out.append(_render_image(img.group(1), img.group(2)))
        return
    if stripped.startswith("|") and stripped.endswith("|"):
        _flush_paragraph(para, out)
        _flush_list(bullets, out)
        table.append(stripped)
    elif stripped.startswith("- "):
        _flush_paragraph(para, out)
        _flush_table(table, out)
        bullets.append(stripped[2:].strip())
    else:
        _flush_list(bullets, out)
        _flush_table(table, out)
        para.append(stripped)


def markdown_to_html(text: str) -> str:
    """Convert authored Markdown to clean, script-free HTML."""
    out: list[str] = []
    para: list[str] = []
    bullets: list[str] = []
    table: list[str] = []
    code_lines: list[str] = []
    in_code = False
    code_lang = ""

    for line in text.splitlines():
        if line.startswith("```"):
            _flush_all(para, bullets, table, out)
            if in_code:
                out.append(_render_code_block(code_lang, code_lines))
                code_lines.clear()
                code_lang = ""
            else:
                code_lang = line[3:].strip().lower()
            in_code = not in_code
            continue
        if in_code:
            code_lines.append(line)
            continue
        _handle_prose(line.strip(), para, bullets, table, out)

    _flush_all(para, bullets, table, out)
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
body {{ font-family: system-ui, -apple-system, Segoe UI, sans-serif; margin: 0; color: #172026; background: #f7f8fa; line-height: 1.6; }}
header, main, footer {{ max-width: 1020px; margin: 0 auto; padding: 20px 24px; }}
header {{ background: #ffffff; border-bottom: 1px solid #d9dee5; max-width: none; }}
header > div {{ max-width: 1020px; margin: 0 auto; }}
nav {{ font-size: 0.92em; margin-top: 8px; }}
table {{ width: 100%; border-collapse: collapse; margin: 16px 0; background: #ffffff; border: 1px solid #d9dee5; }}
th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid #e5e9ef; vertical-align: top; }}
th {{ background: #eef2f6; }}
pre {{ background: #eef2f6; padding: 14px; overflow-x: auto; border-radius: 6px; }}
figure.diagram {{ margin: 20px 0; border: 1px solid #cbd5e1; border-radius: 12px; overflow: hidden; background: #ffffff; }}
figure.diagram img {{ display: block; width: 100%; height: auto; }}
figure.diagram figcaption {{ padding: 8px 14px; font-size: 0.86em; font-weight: 600; color: #334155; background: #f8fafc; border-top: 1px solid #e2e8f0; }}
pre.mermaid-source {{ margin: 0; background: #0f172a; color: #e2e8f0; border-radius: 0; font-size: 0.9em; }}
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
