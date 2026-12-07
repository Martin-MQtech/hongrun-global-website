#!/usr/bin/env python3
"""
Idempotent Technical SEO Head Optimizer for Hongrun Technology (www.hongrun1995.cn).

1. Converts render-blocking FontAwesome (normalized to 6.5.2) and Google Fonts
   <link rel="stylesheet"> tags to non-blocking media="print" onload="this.media='all'"
   with <noscript> fallbacks.
2. Adds bidirectional hreflang="en" and hreflang="x-default" right after canonical
   for all indexable pages (pages without noindex).
3. Injects missing BreadcrumbList JSON-LD on articles/20261111-brand-film-2026/index.html,
   articles/20261128-sales-engineering-global-market-sync/index.html, and privacy-policy.html.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

FA_640 = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css"
FA_652 = "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css"

BREADCRUMB_TARGETS = {
    "articles/20261111-brand-film-2026/index.html": [
        ("Home", "https://www.hongrun1995.cn/"),
        ("News & Insights", "https://www.hongrun1995.cn/news.html"),
        ("Hongrun 2026 Global Brand Film", "https://www.hongrun1995.cn/articles/20261111-brand-film-2026/"),
    ],
    "articles/20261128-sales-engineering-global-market-sync/index.html": [
        ("Home", "https://www.hongrun1995.cn/"),
        ("News & Insights", "https://www.hongrun1995.cn/news.html"),
        ("Marketing x Engineering Global Market Sync", "https://www.hongrun1995.cn/articles/20261128-sales-engineering-global-market-sync/"),
    ],
    "privacy-policy.html": [
        ("Home", "https://www.hongrun1995.cn/"),
        ("Privacy Policy", "https://www.hongrun1995.cn/privacy-policy.html"),
    ],
    "oem-partner.html": [
        ("Home", "https://www.hongrun1995.cn/"),
        ("OEM / ODM Partnership", "https://www.hongrun1995.cn/oem-partner.html"),
    ],
}


def is_verification_file(path: Path) -> bool:
    name = path.name.lower()
    return name.startswith("yandex_") or name.startswith("google") or name.startswith("baidu")


def convert_non_blocking_css(html: str) -> str:
    # Remove any existing noscript wrapper around these stylesheets before checking,
    # only converting links NOT already inside <noscript> and NOT already having onload=.
    html = html.replace(FA_640, FA_652)

    # Protect <noscript>...</noscript> blocks temporarily so we don't touch fallbacks
    noscript_blocks = []

    def _stash_noscript(m):
        noscript_blocks.append(m.group(0))
        return f"__NOSCRIPT_PLACEHOLDER_{len(noscript_blocks)-1}__"

    working = re.sub(r"<noscript>[\s\S]*?</noscript>", _stash_noscript, html, flags=re.I)

    link_re = re.compile(
        r'<link\b([^>]*href=["\'](https://(?:cdnjs\.cloudflare\.com/ajax/libs/font-awesome/|fonts\.googleapis\.com/css2)[^"\']+)["\'][^>]*)>',
        re.I,
    )

    def _replace_link(m):
        attrs = m.group(1)
        href = m.group(2)
        # Check if stylesheet
        if not re.search(r'rel=["\']stylesheet["\']', attrs, re.I):
            return m.group(0)
        if "onload=" in attrs.lower():
            return m.group(0)
        # Build non-blocking link + noscript fallback
        return (
            f'<link rel="stylesheet" href="{href}" media="print" onload="this.media=\'all\'" />\n'
            f'  <noscript><link rel="stylesheet" href="{href}" /></noscript>'
        )

    working = link_re.sub(_replace_link, working)

    for idx, block in enumerate(noscript_blocks):
        working = working.replace(f"__NOSCRIPT_PLACEHOLDER_{idx}__", block)
    return working


HREFLANG_CLUSTERS = [
    {
        "en": "https://www.hongrun1995.cn/",
        "vi": "https://www.hongrun1995.cn/vi/",
        "es": "https://www.hongrun1995.cn/es/",
    },
    {
        "en": "https://www.hongrun1995.cn/products-hy.html",
        "vi": "https://www.hongrun1995.cn/vi/may-nen-khi-nha-khoa-hy/",
        "es": "https://www.hongrun1995.cn/es/compresores-dentales-sin-aceite-hy/",
    },
    {
        "en": "https://www.hongrun1995.cn/products-hvs.html",
        "vi": "https://www.hongrun1995.cn/vi/he-thong-hut-nha-khoa-hvs/",
        "es": "https://www.hongrun1995.cn/es/succion-dental-central-hvs/",
    },
    {
        "en": "https://www.hongrun1995.cn/articles/20260908-4-to-8-dental-chairs-dual-pump-redundancy/",
        "vi": "https://www.hongrun1995.cn/vi/chon-may-nen-khi-phong-kham-nha-khoa/",
        "es": "https://www.hongrun1995.cn/es/guia-dimensionamiento-compresor-dental/",
    },
    {
        "en": "https://www.hongrun1995.cn/contact.html",
        "vi": "https://www.hongrun1995.cn/vi/bao-gia-lien-he/",
        "es": "https://www.hongrun1995.cn/es/contacto-cotizacion/",
    },
]

URL_TO_CLUSTER = {url: cluster for cluster in HREFLANG_CLUSTERS for url in cluster.values()}


def inject_hreflang(html: str) -> str:
    if re.search(r'<meta[^>]+name=["\']robots["\'][^>]+noindex', html, re.I):
        return html
    canon_m = re.search(
        r'(<link\b[^>]*rel=["\']canonical["\'][^>]*href=["\']([^"\']+)["\'][^>]*>|<link\b[^>]*href=["\']([^"\']+)["\'][^>]*rel=["\']canonical["\'][^>]*>)',
        html,
        re.I,
    )
    if not canon_m:
        return html
    canonical_url = canon_m.group(2) or canon_m.group(3)
    # Remove any existing hreflang tags cleanly to keep idempotent
    html = re.sub(
        r'[ \t]*<link\b[^>]*hreflang=["\'][^"\']+["\'][^>]*>[ \t]*\n?',
        "",
        html,
        flags=re.I,
    )
    canon_m = re.search(
        r'(<link\b[^>]*rel=["\']canonical["\'][^>]*>|<link\b[^>]*href=["\'][^"\']+["\'][^>]*rel=["\']canonical["\'][^>]*>)',
        html,
        re.I,
    )
    if not canon_m:
        return html

    cluster = URL_TO_CLUSTER.get(canonical_url)
    if cluster:
        lines = [f'\n  <link rel="alternate" hreflang="{lang}" href="{u}" />' for lang, u in cluster.items()]
        lines.append(f'\n  <link rel="alternate" hreflang="x-default" href="{cluster["en"]}" />')
        insert_block = "".join(lines)
    else:
        lang_m = re.search(r'<html\b[^>]*\blang=["\']([a-z-]+)["\']', html, re.I)
        page_lang = lang_m.group(1).lower() if lang_m else "en"
        insert_block = (
            f'\n  <link rel="alternate" hreflang="{page_lang}" href="{canonical_url}" />'
            f'\n  <link rel="alternate" hreflang="x-default" href="{canonical_url}" />'
        )
    return html[: canon_m.end()] + insert_block + html[canon_m.end() :]


def inject_missing_breadcrumbs(rel_path: str, html: str) -> str:
    if rel_path not in BREADCRUMB_TARGETS or '"BreadcrumbList"' in html:
        return html
    items = [
        {
            "@type": "ListItem",
            "position": idx + 1,
            "name": name,
            "item": url,
        }
        for idx, (name, url) in enumerate(BREADCRUMB_TARGETS[rel_path])
    ]
    ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": items,
    }
    block = (
        '  <script type="application/ld+json">\n'
        + json.dumps(ld, indent=2, ensure_ascii=False)
        + "\n  </script>\n"
    )
    head_end = re.search(r"</head\s*>", html, re.I)
    if not head_end:
        return html
    return html[: head_end.start()] + block + html[head_end.start() :]


def main():
    files = sorted(
        p for p in ROOT.rglob("*.html") if ".git" not in p.parts and not is_verification_file(p)
    )
    changed = 0
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        orig = p.read_text(encoding="utf-8")
        updated = convert_non_blocking_css(orig)
        updated = inject_hreflang(updated)
        updated = inject_missing_breadcrumbs(rel, updated)
        if updated != orig:
            p.write_text(updated, encoding="utf-8")
            changed += 1
            print(f"[UPDATED] {rel}")
    print(f"Done. Checked {len(files)} HTML files, updated {changed}.")


if __name__ == "__main__":
    main()
