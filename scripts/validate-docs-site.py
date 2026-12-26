#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""Validate generated static docs site and SEO/crawlability invariants."""

from __future__ import annotations

import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from _lib import docs_render, site_seo  # noqa: E402  (scripts path first)

SITE = ROOT / "site" / "index.html"
# Every published page names its author and links the name
# (~/Code/AGENTS.md section 7.1.2).
AUTHOR_LINE = '© 2026 <a href="https://sebastienrousseau.com/" rel="author">Sebastien Rousseau</a>'

TITLE_RE = re.compile(r"<title>([^<]+)</title>", re.IGNORECASE)
DESC_RE = re.compile(r'<meta\s+name="description"\s+content="([^"]*)"', re.IGNORECASE)
H1_RE = re.compile(r"<h1\b", re.IGNORECASE)
IMG_RE = re.compile(r"<img\b([^>]*)>", re.IGNORECASE)
INDEX_HREF_RE = re.compile(r'href="[^"]*index\.html(?:#[^"]*)?"', re.IGNORECASE)
PRE_CODE_RE = re.compile(r"<(?:pre|code)\b[^>]*>.*?</(?:pre|code)>", re.IGNORECASE | re.DOTALL)
RAW_MD_LINK_RE = re.compile(r"\[[^\]]+\]\([^)]+\)")

REQUIRED_INDEX_NEEDLES = (
    "AgtMLS Registry Catalog",
    "Documentation Manual",
    "Quality",
    "Export Targets",
    "cross-language-port",
    "providers.json",
    AUTHOR_LINE,
)


def _valid_json_ld(body: str) -> bool:
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return False
    return isinstance(data, dict) and data.get("@context") == "https://schema.org"


class _ScriptInspector(HTMLParser):
    """HTMLParser that permits only closed, inline Schema.org JSON-LD blocks."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.in_script = False
        self.is_json_ld = False
        self.buf: list[str] = []
        self.unsafe = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "script":
            return
        self.in_script = True
        self.buf.clear()
        attr_map = {k.lower(): (v or "").lower() for k, v in attrs}
        self.is_json_ld = attr_map.get("type") == "application/ld+json" and "src" not in attr_map
        if not self.is_json_ld:
            self.unsafe = True

    def handle_data(self, data: str) -> None:
        if self.in_script:
            self.buf.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() != "script" or not self.in_script:
            return
        if self.is_json_ld and not _valid_json_ld("".join(self.buf)):
            self.unsafe = True
        self.in_script = False


def script_errors(label: str, text: str) -> list[str]:
    """Allow only valid Schema.org JSON-LD blocks; reject all executable scripts."""
    inspector = _ScriptInspector()
    inspector.feed(text)
    inspector.close()
    if inspector.unsafe or inspector.in_script:
        return [f"{label} must remain static without inline scripts"]
    return []


def _check_title_and_desc(
    label: str, text: str, seen_titles: set[str], seen_descs: set[str]
) -> list[str]:
    errors: list[str] = []
    title_m = TITLE_RE.search(text)
    if not title_m:
        errors.append(f"{label} missing <title>")
    else:
        title = html.unescape(title_m.group(1)).strip()
        if not (30 <= len(title) <= 60):
            errors.append(f"{label} title length {len(title)} outside 30..60")
        if title in seen_titles:
            errors.append(f"{label} duplicate title {title!r}")
        seen_titles.add(title)

    desc_m = DESC_RE.search(text)
    if not desc_m:
        errors.append(f"{label} missing meta description")
    else:
        desc = html.unescape(desc_m.group(1)).strip()
        if not (110 <= len(desc) <= 160):
            errors.append(f"{label} meta description length {len(desc)} outside 110..160")
        if desc in seen_descs:
            errors.append(f"{label} duplicate meta description")
        seen_descs.add(desc)
    return errors


def _check_images_and_links(label: str, text: str) -> list[str]:
    errors: list[str] = []
    if INDEX_HREF_RE.search(text):
        errors.append(f"{label} links to index.html instead of directory URL")
    for match in IMG_RE.finditer(text):
        attrs = match.group(1).lower()
        for attr in ("alt=", "width=", "height="):
            if attr not in attrs:
                errors.append(f"{label} image missing {attr[:-1]} attribute")
    stripped = PRE_CODE_RE.sub("", text)
    if RAW_MD_LINK_RE.search(stripped):
        errors.append(f"{label} contains unconverted Markdown link")
    return errors


def page_seo_errors(
    label: str,
    text: str,
    canonical: str,
    seen_titles: set[str],
    seen_descs: set[str],
) -> list[str]:
    """Validate canonical, social tags, heading structure, scripts, and links."""
    errors = _check_title_and_desc(label, text, seen_titles, seen_descs)
    errors += script_errors(label, text)
    errors += _check_images_and_links(label, text)
    if len(H1_RE.findall(text)) != 1:
        errors.append(f"{label} must have exactly one <h1>")
    required_tags = (
        f'<link rel="canonical" href="{canonical}">',
        f'<meta property="og:url" content="{canonical}">',
        '<meta property="og:image" content="',
        '<meta name="twitter:card" content="',
        '<link rel="icon"',
        '<script type="application/ld+json">',
    )
    for tag in required_tags:
        if tag not in text:
            errors.append(f"{label} missing {tag!r}")
    return errors


def manual_problems(
    seen_titles: set[str] | None = None, seen_descs: set[str] | None = None
) -> list[str]:
    errors: list[str] = []
    titles = seen_titles if seen_titles is not None else set()
    descs = seen_descs if seen_descs is not None else set()
    for slug, _, rel in docs_render.MANUAL_DOCS:
        if not (ROOT / rel).is_file():
            continue
        page = ROOT / "site" / "docs" / f"{slug}.html"
        label = f"site/docs/{slug}.html"
        if not page.is_file():
            errors.append(f"{label} missing")
            continue
        body = page.read_text(encoding="utf-8")
        if AUTHOR_LINE not in body:
            errors.append(f"{label} missing author attribution")
        canonical = f"{site_seo.BASE_URL}/docs/{slug}.html"
        errors += page_seo_errors(label, body, canonical, titles, descs)
    return errors


def _sitemap_errors(expected_urls: list[str]) -> list[str]:
    path = ROOT / "site" / "sitemap.xml"
    if not path.is_file():
        return ["site/sitemap.xml missing"]
    try:
        tree = ET.fromstring(path.read_text(encoding="utf-8"))
    except ET.ParseError:
        return ["site/sitemap.xml invalid XML"]
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text or "" for el in tree.findall("sm:url/sm:loc", ns)]
    if locs != expected_urls:
        return ["site/sitemap.xml URLs do not match canonical site pages"]
    return []


def _not_found_errors() -> list[str]:
    path = ROOT / "site" / "404.html"
    if not path.is_file():
        return ["site/404.html missing"]
    text = path.read_text(encoding="utf-8")
    errors = script_errors("site/404.html", text)
    if '<meta name="robots" content="noindex, follow">' not in text:
        errors.append("site/404.html missing noindex robots tag")
    if AUTHOR_LINE not in text:
        errors.append("site/404.html missing author attribution")
    return errors


def aux_problems(expected_urls: list[str]) -> list[str]:
    """Validate sitemap.xml, robots.txt, llms.txt, and 404.html."""
    errors = _sitemap_errors(expected_urls)
    errors += _not_found_errors()
    robots = ROOT / "site" / "robots.txt"
    if not robots.is_file() or f"Sitemap: {site_seo.BASE_URL}/sitemap.xml" not in robots.read_text(encoding="utf-8"):
        errors.append("site/robots.txt missing or missing sitemap directive")
    llms = ROOT / "site" / "llms.txt"
    if not llms.is_file() or f"{site_seo.BASE_URL}/" not in llms.read_text(encoding="utf-8"):
        errors.append("site/llms.txt missing or missing canonical home URL")
    return errors


def main() -> int:
    errors: list[str] = []
    seen_titles: set[str] = set()
    seen_descs: set[str] = set()
    if not SITE.exists():
        errors.append("site/index.html missing")
    else:
        text = SITE.read_text(encoding="utf-8")
        for needle in REQUIRED_INDEX_NEEDLES:
            if needle not in text:
                errors.append(f"site/index.html missing {needle!r}")
        errors += page_seo_errors("site/index.html", text, f"{site_seo.BASE_URL}/", seen_titles, seen_descs)
    errors += manual_problems(seen_titles, seen_descs)
    expected_urls = [f"{site_seo.BASE_URL}/"] + [
        f"{site_seo.BASE_URL}/docs/{slug}.html"
        for slug, _, rel in docs_render.MANUAL_DOCS
        if (ROOT / rel).is_file()
    ]
    errors += aux_problems(expected_urls)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        print()
        print(f"FAIL: {len(errors)} docs site issue(s)")
        return 1
    print("OK: docs site valid")
    return 0


if __name__ == "__main__":
    sys.exit(main())
