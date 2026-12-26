# SPDX-FileCopyrightText: 2026 Sebastien Rousseau
# SPDX-License-Identifier: Apache-2.0 OR MIT
"""SEO, structured-data, and crawlability helpers for the AgtMLS static site."""

from __future__ import annotations

import html
import json

BASE_URL = "https://sebastienrousseau.com/agtmls"
REPO_URL = "https://github.com/sebastienrousseau/agtmls"
REPO_BLOB_URL = f"{REPO_URL}/blob/main"
SITE_NAME = "AgtMLS"
AUTHOR_NAME = "Sebastien Rousseau"
AUTHOR_URL = "https://sebastienrousseau.com/"
LICENSE_URL = "https://www.apache.org/licenses/LICENSE-2.0"
LOGO_SVG_URL = "https://cloudcdn.pro/agtmls/v1/logos/agtmls.svg"
OG_IMAGE_URL = "https://cloudcdn.pro/agtmls/v1/logos/agtmls.png"
OG_IMAGE_ALT = "AgtMLS content-addressed agent skills registry logo"
MODIFIED_DATE = "2026-12-26"
MODIFIED_ISO = "2026-12-26T00:00:00Z"

AUTHOR_FOOTER = (
    '<footer><p>© 2026 <a href="https://sebastienrousseau.com/" rel="author">'
    "Sebastien Rousseau</a>. Dual-licensed under Apache-2.0 OR MIT.</p></footer>"
)

INDEX_TITLE = "AgtMLS Registry Catalog & Agent Skills Manual"
INDEX_DESCRIPTION = (
    "Browse verified AgtMLS agent skills, safety policies, install profiles, "
    "export targets, and the technical manual for Claude, Codex, Aider, and Antigravity."
)

NOT_FOUND_TITLE = "Page Not Found (404) - AgtMLS Registry & Manual"
NOT_FOUND_DESCRIPTION = (
    "The requested AgtMLS registry or documentation page does not exist. "
    "Return to the catalog index to browse verified skills and manual guides."
)

# Each entry maps a manual slug to (page_title [30..60 chars], meta_description [110..160 chars]).
MANUAL_META: dict[str, tuple[str, str]] = {
    "architecture": (
        "AgtMLS Architecture: Five-Layer Design & Data Flow",
        (
            "Explore the five-layer AgtMLS architecture, deterministic content-addressed "
            "digest flow, static security analysis, and polyglot family integration."
        ),
    ),
    "cli": (
        "AgtMLS CLI Reference: Commands, Flags & Exit Codes",
        (
            "Complete command-line reference for agtmls: install, verify, audit, "
            "doctor, export, lockfile management, MCP tools, exit codes, and JSON output."
        ),
    ),
    "comparison": (
        "AgtMLS Ecosystem Comparison vs Agent Skill Tools",
        (
            "Objective comparison of AgtMLS against agent skill managers, prompt "
            "libraries, and MCP registries across digest pinning, auditing, and portability."
        ),
    ),
    "migration": (
        "AgtMLS Migration Guide: Adopting Verified Skills",
        (
            "Step-by-step guide for migrating existing agent skills, commands, and "
            "instructions into lockfile-pinned, digest-verified AgtMLS workspaces."
        ),
    ),
    "packaging": (
        "AgtMLS Packaging: PyPI, Homebrew, Nix & Containers",
        (
            "Install and package AgtMLS across PyPI, uvx, mise, Homebrew, Nix flakes, "
            "OCI container layouts, and offline air-gapped developer environments."
        ),
    ),
    "publishing": (
        "Publishing AgtMLS Releases with Trusted Provenance",
        (
            "Reproducible release guide for AgtMLS: PyPI Trusted Publishers, SSH "
            "signatures, Sigstore SLSA attestations, SBOMs, and OCI container images."
        ),
    ),
    "policies": (
        "AgtMLS Governance, Licensing & Versioning Policies",
        (
            "Review AgtMLS governance rules, Apache-2.0 OR MIT dual licensing, strict "
            "0.0.x SemVer sequencing, deprecation windows, and zero-dependency guarantees."
        ),
    ),
    "ecosystem": (
        "AgtMLS Ecosystem: Eight Polyglot Family Repositories",
        (
            "Overview of the eight lockstep AgtMLS repositories spanning Python, Rust, "
            "WebAssembly, LSP, MCP, GitHub Actions, specification schemas, and scorecards."
        ),
    ),
    "scorecard": (
        "AgtMLS Scorecard Rubric: 10/10 Quality Benchmarks",
        (
            "Engineering and repository quality rubric defining AgtMLS 10/10 criteria "
            "across security, conformance, supply-chain attestations, and coverage."
        ),
    ),
    "implementation-plan": (
        "AgtMLS Implementation Plan & Engineering Roadmap",
        (
            "Detailed AgtMLS engineering roadmap tracking completed milestones, "
            "security controls, polyglot parity, trigger evaluations, and release gates."
        ),
    ),
    "security": (
        "AgtMLS Security Model: Threat Boundaries & Audits",
        (
            "Security policy, threat model, static rule heuristics, verification "
            "boundaries, and private vulnerability disclosure commitments for AgtMLS."
        ),
    ),
    "scope": (
        "AgtMLS Scope & Non-Goals: Registry Design Limits",
        (
            "Clear boundaries of what AgtMLS owns as a stdlib-only, content-addressed "
            "agent skills registry and which runtime concerns stay explicitly out of scope."
        ),
    ),
}

IMAGE_DIMENSIONS: dict[str, tuple[int, int]] = {
    "https://cloudcdn.pro/agtmls/v1/images/layered-architecture-v1.svg": (1600, 1534),
    "https://cloudcdn.pro/agtmls/v1/images/data-flow-v1.svg": (1600, 989),
    "https://cloudcdn.pro/agtmls/v1/images/discipline-pipeline-v1.svg": (1600, 989),
    "https://cloudcdn.pro/agtmls/v1/images/ecosystem-architecture-v1.svg": (1600, 989),
}


def _organization_node() -> dict[str, object]:
    return {
        "@type": "Organization",
        "@id": f"{BASE_URL}/#organization",
        "name": SITE_NAME,
        "url": f"{BASE_URL}/",
        "logo": {
            "@type": "ImageObject",
            "url": OG_IMAGE_URL,
            "width": 512,
            "height": 512,
        },
        "sameAs": [REPO_URL, AUTHOR_URL],
    }


def index_json_ld(version: str) -> dict[str, object]:
    """Return Schema.org WebSite + Organization + SoftwareSourceCode JSON-LD."""
    author = {"@type": "Person", "name": AUTHOR_NAME, "url": AUTHOR_URL}
    publisher = {"@id": f"{BASE_URL}/#organization"}
    return {
        "@context": "https://schema.org",
        "@graph": [
            _organization_node(),
            {
                "@type": "WebSite",
                "name": SITE_NAME,
                "url": f"{BASE_URL}/",
                "description": INDEX_DESCRIPTION,
                "inLanguage": "en",
                "author": author,
                "publisher": publisher,
            },
            {
                "@type": "SoftwareSourceCode",
                "name": SITE_NAME,
                "description": INDEX_DESCRIPTION,
                "programmingLanguage": "Python",
                "version": version,
                "url": f"{BASE_URL}/",
                "codeRepository": REPO_URL,
                "license": LICENSE_URL,
                "image": OG_IMAGE_URL,
                "author": author,
                "publisher": publisher,
            },
        ],
    }


def article_json_ld(slug: str, label: str, title: str, description: str) -> dict[str, object]:
    """Return Schema.org Article + Organization + BreadcrumbList JSON-LD."""
    url = f"{BASE_URL}/docs/{slug}.html"
    author = {"@type": "Person", "name": AUTHOR_NAME, "url": AUTHOR_URL}
    return {
        "@context": "https://schema.org",
        "@graph": [
            _organization_node(),
            {
                "@type": "Article",
                "headline": title,
                "description": description,
                "url": url,
                "mainEntityOfPage": url,
                "image": {
                    "@type": "ImageObject",
                    "url": OG_IMAGE_URL,
                    "width": 512,
                    "height": 512,
                },
                "datePublished": MODIFIED_DATE,
                "dateModified": MODIFIED_DATE,
                "inLanguage": "en",
                "license": LICENSE_URL,
                "author": author,
                "publisher": {"@id": f"{BASE_URL}/#organization"},
                "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": f"{BASE_URL}/"},
            },
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "AgtMLS Registry Catalog", "item": f"{BASE_URL}/"},
                    {"@type": "ListItem", "position": 2, "name": label, "item": url},
                ],
            },
        ],
    }


def render_head(
    *,
    title: str,
    description: str,
    canonical_url: str | None,
    og_type: str,
    style: str,
    json_ld: dict[str, object] | None = None,
    robots: str = "index, follow",
) -> str:
    """Render a complete, SEO-compliant HTML <head> block."""
    t = html.escape(title)
    d = html.escape(description)
    lines = [
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{t}</title>",
        f'<meta name="description" content="{d}">',
        f'<meta name="robots" content="{html.escape(robots)}">',
        f'<meta name="author" content="{AUTHOR_NAME}">',
        '<meta name="theme-color" content="#0f172a">',
        f'<link rel="icon" type="image/svg+xml" href="{LOGO_SVG_URL}">',
        f'<link rel="apple-touch-icon" href="{OG_IMAGE_URL}">',
    ]
    if canonical_url:
        u = html.escape(canonical_url)
        lines.extend([
            f'<link rel="canonical" href="{u}">',
            f'<link rel="alternate" hreflang="en" href="{u}">',
            f'<link rel="alternate" hreflang="x-default" href="{u}">',
            f'<meta property="og:type" content="{html.escape(og_type)}">',
            f'<meta property="og:site_name" content="{SITE_NAME}">',
            '<meta property="og:locale" content="en_US">',
            f'<meta property="og:title" content="{t}">',
            f'<meta property="og:description" content="{d}">',
            f'<meta property="og:url" content="{u}">',
            f'<meta property="og:image" content="{OG_IMAGE_URL}">',
            '<meta property="og:image:type" content="image/png">',
            '<meta property="og:image:width" content="512">',
            '<meta property="og:image:height" content="512">',
            f'<meta property="og:image:alt" content="{OG_IMAGE_ALT}">',
            f'<meta property="og:updated_time" content="{MODIFIED_ISO}">',
            f'<meta property="article:modified_time" content="{MODIFIED_ISO}">',
            '<meta name="twitter:card" content="summary">',
            f'<meta name="twitter:title" content="{t}">',
            f'<meta name="twitter:description" content="{d}">',
            f'<meta name="twitter:image" content="{OG_IMAGE_URL}">',
            f'<meta name="twitter:image:alt" content="{OG_IMAGE_ALT}">',
        ])
    if json_ld is not None:
        encoded = json.dumps(json_ld, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        lines.append(f'<script type="application/ld+json">{encoded}</script>')
    lines.append(f"<style>\n{style.strip()}\n</style>")
    lines.append("</head>")
    return "\n".join(lines)


def render_sitemap(slugs: list[str]) -> str:
    """Render deterministic XML sitemap listing every indexable canonical URL."""
    urls = [f"{BASE_URL}/"] + [f"{BASE_URL}/docs/{slug}.html" for slug in slugs]
    entries = "".join(f"  <url><loc>{html.escape(url)}</loc></url>\n" for url in urls)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}"
        "</urlset>\n"
    )


def render_robots() -> str:
    """Render robots.txt allowing all crawlers and naming the canonical sitemap."""
    return f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}/sitemap.xml\n"


def render_llms(docs: list[tuple[str, str]]) -> str:
    """Render llms.txt listing canonical URLs and concise page summaries."""
    lines = [
        "# AgtMLS",
        "",
        f"> {INDEX_DESCRIPTION}",
        "",
        "## Catalog",
        "",
        f"- [AgtMLS Registry Catalog]({BASE_URL}/): {INDEX_DESCRIPTION}",
        "",
        "## Manual",
        "",
    ]
    for slug, label in docs:
        _, desc = MANUAL_META[slug]
        lines.append(f"- [{label}]({BASE_URL}/docs/{slug}.html): {desc}")
    return "\n".join(lines) + "\n"


def render_not_found() -> str:
    """Render a standalone noindex 404 page linking back to the catalog index."""
    style = (
        "body { font-family: system-ui, -apple-system, Segoe UI, sans-serif; margin: 0; "
        "color: #172026; background: #f7f8fa; line-height: 1.6; }\n"
        "main, footer { max-width: 720px; margin: 0 auto; padding: 32px 24px; }\n"
        "a { color: #0b4f8a; }\n"
        "footer { color: #334155; font-size: 0.92em; }"
    )
    head = render_head(
        title=NOT_FOUND_TITLE,
        description=NOT_FOUND_DESCRIPTION,
        canonical_url=None,
        og_type="website",
        style=style,
        robots="noindex, follow",
    )
    return (
        f"<!doctype html>\n<html lang=\"en\">\n{head}\n<body>\n"
        '<main id="content">\n'
        "<h1>Page Not Found</h1>\n"
        "<p>The requested AgtMLS page could not be found.</p>\n"
        '<p><a href="/agtmls/">Return to the AgtMLS Registry Catalog</a></p>\n'
        "</main>\n"
        f"{AUTHOR_FOOTER}\n"
        "</body>\n</html>\n"
    )
