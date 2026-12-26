# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Stdlib-only Markdown to static HTML renderer for the AgtMLS manual (C2)."""

from __future__ import annotations

import html
import posixpath
import re
from pathlib import Path

from _lib import site_seo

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

REL_TO_SLUG: dict[str, str] = {rel: slug for slug, _, rel in MANUAL_DOCS}
AUTHOR_FOOTER = site_seo.AUTHOR_FOOTER

INLINE_CODE_RE = re.compile(r"`([^`]+)`")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")
LINK_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
IMAGE_RE = re.compile(r"^!\[([^\]]*)\]\((https?://[^)]+)\)$")
HEADING_RE = re.compile(r"^(#{1,4})\s+(.*)$")
TABLE_SEP_RE = re.compile(r"^\|?(?:\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?$")
SLUG_STRIP_RE = re.compile(r"[^a-z0-9 -]+")

MANUAL_STYLE = """
body { font-family: system-ui, -apple-system, Segoe UI, sans-serif; margin: 0; color: #172026; background: #f7f8fa; line-height: 1.6; }
.skip-link { position: absolute; left: -9999px; }
.skip-link:focus { position: static; display: inline-block; padding: 8px 12px; background: #0f172a; color: #ffffff; }
header, main, footer { max-width: 1020px; margin: 0 auto; padding: 20px 24px; }
header { background: #ffffff; border-bottom: 1px solid #d9dee5; max-width: none; }
header > div { max-width: 1020px; margin: 0 auto; }
a { color: #0b4f8a; }
nav { font-size: 0.92em; margin-top: 8px; }
nav a[aria-current="page"] { font-weight: 700; color: #0f172a; text-decoration: none; }
table { width: 100%; border-collapse: collapse; margin: 16px 0; background: #ffffff; border: 1px solid #d9dee5; }
th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid #e5e9ef; vertical-align: top; }
th { background: #eef2f6; }
pre { background: #eef2f6; padding: 14px; overflow-x: auto; border-radius: 6px; }
figure.diagram { margin: 20px 0; border: 1px solid #cbd5e1; border-radius: 12px; overflow: hidden; background: #ffffff; }
figure.diagram img { display: block; width: 100%; height: auto; }
figure.diagram figcaption { padding: 8px 14px; font-size: 0.86em; font-weight: 600; color: #334155; background: #f8fafc; border-top: 1px solid #e2e8f0; }
pre.mermaid-source { margin: 0; background: #0f172a; color: #e2e8f0; border-radius: 0; font-size: 0.9em; }
code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.92em; }
footer { color: #334155; font-size: 0.92em; }
"""


def heading_id(text: str, seen: dict[str, int]) -> str:
    """Return a unique GitHub-compatible anchor slug for a Markdown heading."""
    plain = INLINE_CODE_RE.sub(r"\1", text)
    plain = BOLD_RE.sub(r"\1", plain)
    base = SLUG_STRIP_RE.sub("", plain.lower()).replace(" ", "-") or "section"
    count = seen.get(base, 0)
    seen[base] = count + 1
    return base if count == 0 else f"{base}-{count}"


def resolve_href(target: str, source_rel: str) -> tuple[str, bool]:
    """Resolve a Markdown link target to an HTML href and external-link flag."""
    if target.startswith(("http://", "https://")):
        return target, True
    if target.startswith("#"):
        return target, False
    path_part, _, frag = target.partition("#")
    suffix = f"#{frag}" if frag else ""
    src_dir = posixpath.dirname(source_rel)
    normalized = posixpath.normpath(posixpath.join(src_dir, path_part))
    if normalized in REL_TO_SLUG:
        return f"{REL_TO_SLUG[normalized]}.html{suffix}", False
    return f"{site_seo.REPO_BLOB_URL}/{normalized}{suffix}", True


def _inline(text: str, source_rel: str = "") -> str:
    escaped = html.escape(text)
    escaped = INLINE_CODE_RE.sub(lambda m: f"<code>{m.group(1)}</code>", escaped)
    escaped = BOLD_RE.sub(lambda m: f"<strong>{m.group(1)}</strong>", escaped)

    def _link(match: re.Match[str]) -> str:
        href, external = resolve_href(html.unescape(match.group(2)), source_rel)
        rel_attr = ' rel="noopener noreferrer"' if external else ""
        return f'<a href="{html.escape(href, quote=True)}"{rel_attr}>{match.group(1)}</a>'

    return LINK_RE.sub(_link, escaped)


def _split_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def _flush_paragraph(buf: list[str], out: list[str], source_rel: str) -> None:
    if buf:
        out.append(f"<p>{_inline(' '.join(buf), source_rel)}</p>")
        buf.clear()


def _flush_list(items: list[str], out: list[str], source_rel: str) -> None:
    if items:
        out.append("<ul>" + "".join(f"<li>{_inline(item, source_rel)}</li>" for item in items) + "</ul>")
        items.clear()


def _flush_table(rows: list[str], out: list[str], source_rel: str) -> None:
    if not rows:
        return
    headers = _split_row(rows[0])
    body_rows = [r for r in rows[1:] if not TABLE_SEP_RE.match(r.strip())]
    thead = "".join(f"<th>{_inline(c, source_rel)}</th>" for c in headers)
    tbody = "".join(
        "<tr>" + "".join(f"<td>{_inline(c, source_rel)}</td>" for c in _split_row(row)) + "</tr>"
        for row in body_rows
    )
    out.append(f"<table><thead><tr>{thead}</tr></thead><tbody>{tbody}</tbody></table>")
    rows.clear()


def _flush_all(
    para: list[str], bullets: list[str], table: list[str], out: list[str], source_rel: str
) -> None:
    _flush_paragraph(para, out, source_rel)
    _flush_list(bullets, out, source_rel)
    _flush_table(table, out, source_rel)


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
    width, height = site_seo.IMAGE_DIMENSIONS.get(src, (1600, 989))
    return (
        f'<figure class="diagram"><img src="{safe_src}" alt="{safe_alt}" '
        f'width="{width}" height="{height}" loading="lazy" decoding="async">'
        f"<figcaption>{safe_alt}</figcaption></figure>"
    )


def _handle_prose(
    stripped: str,
    para: list[str],
    bullets: list[str],
    table: list[str],
    out: list[str],
    seen_ids: dict[str, int],
    source_rel: str,
) -> None:
    if not stripped or stripped.startswith("<!--"):
        _flush_all(para, bullets, table, out, source_rel)
        return
    heading = HEADING_RE.match(stripped)
    if heading:
        _flush_all(para, bullets, table, out, source_rel)
        level = len(heading.group(1))
        anchor = heading_id(heading.group(2), seen_ids)
        out.append(f'<h{level} id="{anchor}">{_inline(heading.group(2), source_rel)}</h{level}>')
        return
    img = IMAGE_RE.match(stripped)
    if img:
        _flush_all(para, bullets, table, out, source_rel)
        out.append(_render_image(img.group(1), img.group(2)))
        return
    if stripped.startswith("|") and stripped.endswith("|"):
        _flush_paragraph(para, out, source_rel)
        _flush_list(bullets, out, source_rel)
        table.append(stripped)
    elif stripped.startswith("- "):
        _flush_paragraph(para, out, source_rel)
        _flush_table(table, out, source_rel)
        bullets.append(stripped[2:].strip())
    else:
        _flush_list(bullets, out, source_rel)
        _flush_table(table, out, source_rel)
        para.append(stripped)


def markdown_to_html(text: str, source_rel: str = "") -> str:
    """Convert authored Markdown to clean, script-free HTML."""
    out: list[str] = []
    para: list[str] = []
    bullets: list[str] = []
    table: list[str] = []
    code_lines: list[str] = []
    seen_ids: dict[str, int] = {}
    in_code = False
    code_lang = ""

    for line in text.splitlines():
        if line.startswith("```"):
            _flush_all(para, bullets, table, out, source_rel)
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
        _handle_prose(line.strip(), para, bullets, table, out, seen_ids, source_rel)

    _flush_all(para, bullets, table, out, source_rel)
    return "\n".join(out)


def _nav_links(active_slug: str) -> str:
    parts = []
    for slug, label, _ in MANUAL_DOCS:
        current = ' aria-current="page"' if slug == active_slug else ""
        parts.append(f'<a href="{slug}.html"{current}>{html.escape(label)}</a>')
    return " | ".join(parts)


def render_manual_page(slug: str, label: str, md_text: str, source_rel: str = "") -> str:
    """Render one standalone HTML manual page under `site/docs/<slug>.html`."""
    page_title, description = site_seo.MANUAL_META[slug]
    canonical = f"{site_seo.BASE_URL}/docs/{slug}.html"
    head = site_seo.render_head(
        title=page_title,
        description=description,
        canonical_url=canonical,
        og_type="article",
        style=MANUAL_STYLE,
        json_ld=site_seo.article_json_ld(slug, label, page_title, description),
    )
    body = markdown_to_html(md_text, source_rel=source_rel)
    return (
        f'<!doctype html>\n<html lang="en">\n{head}\n<body>\n'
        '<a class="skip-link" href="#content">Skip to content</a>\n'
        "<header><div>\n"
        '<a href="../">AgtMLS Registry Catalog</a>\n'
        f'<nav aria-label="Manual navigation">{_nav_links(slug)}</nav>\n'
        "</div></header>\n"
        f'<main id="content" data-page="{html.escape(slug)}">\n'
        f"{body}\n"
        "</main>\n"
        f"{AUTHOR_FOOTER}\n"
        "</body>\n</html>\n"
    )


def render_manual_pages(root: Path) -> dict[str, str]:
    """Return `{rel_path: html_content}` for every available manual document."""
    pages: dict[str, str] = {}
    for slug, label, rel in MANUAL_DOCS:
        src = root / rel
        if src.is_file():
            pages[f"site/docs/{slug}.html"] = render_manual_page(
                slug, label, src.read_text(encoding="utf-8"), source_rel=rel
            )
    return pages
