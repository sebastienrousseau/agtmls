#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Generate a static HTML registry catalog from index/profile/provider metadata."""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import docs_render, site_seo  # noqa: E402  (scripts path first)

OUT = ROOT / "site" / "index.html"

INDEX_STYLE = """
body { font-family: system-ui, -apple-system, Segoe UI, sans-serif; margin: 0; color: #172026; background: #f7f8fa; line-height: 1.55; }
.skip-link { position: absolute; left: -9999px; }
.skip-link:focus { position: static; display: inline-block; padding: 8px 12px; background: #0f172a; color: #ffffff; }
header, main { max-width: 1180px; margin: 0 auto; padding: 24px; }
header { border-bottom: 1px solid #d9dee5; background: #ffffff; max-width: none; }
header > div { max-width: 1180px; margin: 0 auto; }
a { color: #0b4f8a; }
h1 { margin: 0 0 8px; font-size: 32px; }
.summary { display: flex; flex-wrap: wrap; gap: 12px; margin-top: 16px; }
.summary span { background: #e8eef5; border: 1px solid #ccd6e2; padding: 6px 10px; border-radius: 6px; }
section { margin: 28px 0; }
table { width: 100%; border-collapse: collapse; background: #ffffff; border: 1px solid #d9dee5; }
th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid #e5e9ef; vertical-align: top; }
th { background: #eef2f6; }
code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.92em; }
li { margin: 8px 0; }
footer { max-width: 1180px; margin: 0 auto; padding: 0 24px 32px; color: #334155; font-size: 0.92em; }
"""


def esc(value: object) -> str:
    return html.escape(str(value))


def _skill_rows(skills: list[dict[str, object]]) -> str:
    rows = []
    for skill in skills:
        policy = skill.get("safety_policy") or {}
        quality = skill.get("quality") or {}
        rows.append(
            "<tr>"
            f"<td><code>{esc(skill['name'])}</code></td>"
            f"<td>{esc(skill.get('bundle') or 'general')}</td>"
            f"<td>{esc(quality.get('score', 0))}</td>"
            f"<td>{esc(policy.get('risk_level', 'unknown'))}</td>"
            f"<td>{esc(', '.join(skill.get('supported_agents', [])))}</td>"
            f"<td>{esc(', '.join(skill.get('tags', [])))}</td>"
            f"<td><code>{esc(skill['path'])}</code></td>"
            "</tr>"
        )
    return "".join(rows)


def _available_docs() -> list[tuple[str, str, str]]:
    return [(slug, title, rel) for slug, title, rel in docs_render.MANUAL_DOCS if (ROOT / rel).is_file()]


def render() -> str:
    index = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))
    profiles = json.loads((ROOT / "profiles.json").read_text(encoding="utf-8"))["profiles"]
    providers = json.loads((ROOT / "providers.json").read_text(encoding="utf-8"))
    profile_items = "".join(
        f"<li><code>{esc(name)}</code>: {esc(item['description'])}</li>"
        for name, item in sorted(profiles.items())
    )
    provider_items = "".join(
        f"<li><code>{esc(name)}</code>: {esc(item['description'])}</li>"
        for name, item in sorted(providers["export_targets"].items())
    )
    doc_items = "".join(
        f'<li><a href="docs/{esc(slug)}.html">{esc(title)}</a> (<code>{esc(rel)}</code>)</li>'
        for slug, title, rel in _available_docs()
    )
    quality = index.get("quality", {}).get("average_score", 0)
    head = site_seo.render_head(
        title=site_seo.INDEX_TITLE,
        description=site_seo.INDEX_DESCRIPTION,
        canonical_url=f"{site_seo.BASE_URL}/",
        og_type="website",
        style=INDEX_STYLE,
        json_ld=site_seo.index_json_ld(str(index["registry_version"])),
    )
    return (
        f'<!doctype html>\n<html lang="en">\n{head}\n<body>\n'
        '<a class="skip-link" href="#content">Skip to content</a>\n'
        "<header><div>\n"
        "<h1>AgtMLS Registry Catalog</h1>\n"
        "<p>Generated from <code>index.json</code>, <code>profiles.json</code>, and <code>providers.json</code>.</p>\n"
        '<div class="summary">\n'
        f"<span>Version: <code>{esc(index['registry_version'])}</code></span>\n"
        f"<span>Skills: <code>{esc(index['skill_count'])}</code></span>\n"
        f"<span>Commands: <code>{esc(index['command_count'])}</code></span>\n"
        f"<span>Quality: <code>{esc(quality)}</code></span>\n"
        f"<span>Routing: <code>{esc(index['coverage']['routing']['covered'])}/{esc(index['coverage']['routing']['total'])}</code></span>\n"
        f"<span>Behavioral: <code>{esc(index['coverage']['behavioral']['covered'])}/{esc(index['coverage']['behavioral']['total'])}</code></span>\n"
        "</div>\n</div></header>\n"
        '<main id="content">\n'
        "<section>\n<h2>Skills</h2>\n<table>\n"
        "<thead><tr><th>Name</th><th>Bundle</th><th>Quality</th><th>Risk</th><th>Agents</th><th>Tags</th><th>Path</th></tr></thead>\n"
        f"<tbody>\n{_skill_rows(index['skills'])}\n</tbody>\n</table>\n</section>\n"
        f"<section><h2>Documentation Manual</h2><ul>{doc_items}</ul></section>\n"
        f"<section><h2>Profiles</h2><ul>{profile_items}</ul></section>\n"
        f"<section><h2>Export Targets</h2><ul>{provider_items}</ul></section>\n"
        "</main>\n"
        f"{site_seo.AUTHOR_FOOTER}\n"
        "</body>\n</html>\n"
    )


def render_site() -> dict[str, str]:
    """Render `site/index.html`, manual pages, sitemap, robots, llms.txt, and 404."""
    docs = _available_docs()
    slugs = [slug for slug, _, _ in docs]
    return {
        "site/index.html": render(),
        "site/sitemap.xml": site_seo.render_sitemap(slugs),
        "site/robots.txt": site_seo.render_robots(),
        "site/llms.txt": site_seo.render_llms([(slug, title) for slug, title, _ in docs]),
        "site/404.html": site_seo.render_not_found(),
        **docs_render.render_manual_pages(ROOT),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    pages = render_site()
    if args.write:
        for rel, content in sorted(pages.items()):
            path = ROOT / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        extra = len(pages) - 1
        print(f"wrote site/index.html (+{extra} site file(s))")
        return 0
    if args.check:
        stale = [
            rel for rel, content in sorted(pages.items())
            if not (ROOT / rel).is_file() or (ROOT / rel).read_text(encoding="utf-8") != content
        ]
        if stale:
            print(f"FAIL: {', '.join(stale[:5])} missing or stale; run python3 scripts/generate-docs-site.py --write")
            return 1
        print(f"OK: docs site is current ({len(pages)} file(s))")
        return 0
    print(pages["site/index.html"], end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
