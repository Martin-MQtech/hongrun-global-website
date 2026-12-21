#!/usr/bin/env python3
"""
Comprehensive Technical SEO / GEO / AEO & §28/§29 Compliance Audit for Hongrun Technology.
All assertions must pass with exit code 0 before deployment.
"""

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent


def is_verification(p: Path) -> bool:
    n = p.name.lower()
    return n.startswith("yandex_") or n.startswith("google") or n.startswith("baidu")


def url_to_path(url: str) -> Path:
    clean = url.split("#", 1)[0].split("?", 1)[0]
    rel = clean.replace("https://www.hongrun1995.cn/", "", 1)
    if not rel:
        return ROOT / "index.html"
    if rel.endswith("/"):
        return ROOT / rel / "index.html"
    return ROOT / rel


def path_to_url(p: Path) -> str:
    rel = p.relative_to(ROOT).as_posix()
    if rel == "index.html":
        return "https://www.hongrun1995.cn/"
    if rel.endswith("/index.html"):
        return "https://www.hongrun1995.cn/" + rel[: -len("index.html")]
    return "https://www.hongrun1995.cn/" + rel


def main():
    htmls = sorted(p for p in ROOT.rglob("*.html") if ".git" not in p.parts and not is_verification(p))
    print(f"Auditing {len(htmls)} HTML pages...")

    sm_root = ET.parse(ROOT / "sitemap.xml").getroot()
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    sm_urls = [el.text.strip() for el in sm_root.findall(".//s:loc", ns)]
    assert len(sm_urls) == 94, f"Expected 94 sitemap URLs, got {len(sm_urls)}"
    for u in sm_urls:
        lp = url_to_path(u)
        assert lp.exists(), f"Sitemap URL missing local file: {u} -> {lp}"

    html_urls = {path_to_url(p): p for p in htmls}
    inbound = {u: 0 for u in html_urls}
    hreflang_map = {}

    cdn_polyfill_hits = 0
    blocking_css_hits = 0
    jsonld_count = 0
    broken_links = []
    missing_assets = []
    compliance_violations = []

    new_or_edited_check_paths = (
        {
            "index.html",
            "about.html",
            "contact.html",
            "products.html",
            "products-hy.html",
            "products-hvs.html",
            "solutions.html",
            "class0.html",
            "news.html",
            "hongrun-vs-durr-dental.html",
            "tools/dental-air-compressor-calculator/index.html",
        }
        | {f"products/{p.parent.name}/index.html" for p in (ROOT / "products").glob("*/index.html")}
        | {p.relative_to(ROOT).as_posix() for p in (ROOT / "compare").rglob("index.html")}
        | {p.relative_to(ROOT).as_posix() for p in (ROOT / "standards").rglob("index.html")}
        | {p.relative_to(ROOT).as_posix() for p in (ROOT / "troubleshooting").rglob("index.html")}
        | {p.relative_to(ROOT).as_posix() for p in (ROOT / "vi").rglob("index.html")}
        | {p.relative_to(ROOT).as_posix() for p in (ROOT / "es").rglob("index.html")}
        | {p.relative_to(ROOT).as_posix() for p in (ROOT / "ru").rglob("index.html")}
        | {p.relative_to(ROOT).as_posix() for p in (ROOT / "ar").rglob("index.html")}
    | {p.relative_to(ROOT).as_posix() for p in (ROOT / "fr").rglob("index.html")}
    )

    forbidden_terms = ("hyt-300", "20,000h", "30,000h", "20,000 hours", "30,000 hours", "nano-silver", "zero downtime", "hongrun1995.com")
    forbidden_regexes = (
        re.compile(r"\b(?:8,000|10,000|15,000|20,000|30,000)\s*[-–]\s*(?:12,000|15,000|20,000|30,000)\s*h(?:ours)?\b", re.I),
        re.compile(r"\b100%\s*continuous\b", re.I),
    )

    for url, p in html_urls.items():
        rel = p.relative_to(ROOT).as_posix()
        txt = p.read_text(encoding="utf-8")

        # 1. Polyfill check
        assert "@mcp-b/webmcp-polyfill" not in txt, f"CDN polyfill still present in {rel}"
        assert txt.count("webmcp-polyfill.min.js") == 1, f"Expected exactly 1 local polyfill in {rel}"

        # 2. Render-blocking CSS check
        no_ns = re.sub(r"<noscript>[\s\S]*?</noscript>", "", txt, flags=re.I)
        for tag in re.findall(r'<link\b[^>]*rel=["\']stylesheet["\'][^>]*>', no_ns, re.I):
            if ("font-awesome" in tag or "fonts.googleapis.com" in tag) and "onload=" not in tag:
                blocking_css_hits += 1
                print(f"  [BLOCKING CSS] {rel}: {tag}")

        # 3. JSON-LD validation
        for m in re.finditer(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>([\s\S]*?)</script>', txt, re.I):
            jsonld_count += 1
            json.loads(m.group(1))

        # 4. Sitemap URL checks (canonical + hreflang + BreadcrumbList for non-home)
        if url in sm_urls:
            assert f'href="{url}"' in txt or f"href='{url}'" in txt, f"Canonical mismatch in {rel}"
            assert 'hreflang="x-default"' in txt, f"Missing hreflang x-default in {rel}"
            hl_pairs = {}
            for hm in re.finditer(r'<link\b[^>]*rel=["\']alternate["\'][^>]*hreflang=["\']([^"\']+)["\'][^>]*href=["\']([^"\']+)["\']', txt, re.I):
                hl_pairs[hm.group(1).lower()] = hm.group(2)
            assert hl_pairs, f"No hreflang pairs parsed in {rel}"
            hreflang_map[url] = hl_pairs
            if rel != "index.html":
                assert '"BreadcrumbList"' in txt, f"Missing BreadcrumbList in {rel}"

        # 5. Compliance check on new/edited pages
        if rel in new_or_edited_check_paths:
            low = txt.lower()
            low_clean = low.replace("zero downtime is not guaranteed", "").replace("does not guarantee zero downtime", "")
            for term in forbidden_terms:
                haystack = low_clean if term == "zero downtime" else low
                if term in haystack:
                    compliance_violations.append((rel, term))
            for rx in forbidden_regexes:
                haystack_rx = low.replace("100% continuous peak reserve", "")
                m_rx = rx.search(haystack_rx)
                if m_rx:
                    compliance_violations.append((rel, f"regex:{m_rx.group(0)}"))

        # 6. Internal link & image asset checks
        for hm in re.finditer(r'href=["\']([^"\'#?]+)(?:[?#][^"\']*)?["\']', txt):
            href = hm.group(1).strip()
            if not href or href.startswith(("http://", "https://", "mailto:", "tel:", "javascript:", "data:")):
                if href.startswith("https://www.hongrun1995.cn/"):
                    target_u = href
                    if target_u in inbound and target_u != url:
                        inbound[target_u] += 1
                continue
            if href.startswith("/"):
                target_p = ROOT / unquote(href.lstrip("/"))
                target_u = "https://www.hongrun1995.cn" + href
            else:
                target_p = (p.parent / unquote(href)).resolve()
                base_u = url if url.endswith("/") else url.rsplit("/", 1)[0] + "/"
                target_u = base_u + href
            if href.endswith("/"):
                cand = target_p / "index.html"
                if not cand.exists():
                    broken_links.append((rel, href))
            else:
                if not target_p.exists():
                    broken_links.append((rel, href))
            if target_u in inbound and target_u != url:
                inbound[target_u] += 1

        for sm in re.finditer(r'src=["\']([^"\'?#]+)(?:\?[^"\']*)?["\']', txt):
            src = sm.group(1).strip()
            if src.startswith(("http://", "https://", "data:")):
                continue
            sp = (ROOT / unquote(src.lstrip("/"))) if src.startswith("/") else (p.parent / unquote(src)).resolve()
            if not sp.exists():
                missing_assets.append((rel, src))

    # 7. Verify index.html sameAs graph
    idx_txt = (ROOT / "index.html").read_text(encoding="utf-8")
    for anchor in (
        "https://zenodo.org/communities/hongrun-medical/",
        "https://www.crunchbase.com/organization/shandong-hongrun-compressor-technology-co-ltd",
        "https://www.trustpilot.com/review/hongrun1995.cn",
        "https://hrmedaircom.substack.com/",
    ):
        assert anchor in idx_txt, f"Missing sameAs entity in index.html: {anchor}"
    assert "Q141713651" not in idx_txt, "Dead Wikidata entity Q141713651 must not appear in index.html"
    assert "github.com/Martin-MQtech/hongrun-global-website" not in idx_txt, "Public repo URL must not be advertised in index.html sameAs"

    # 8. Verify inbound link thresholds on BOFU pages
    durr_in = inbound["https://www.hongrun1995.cn/hongrun-vs-durr-dental.html"]
    calc_in = inbound["https://www.hongrun1995.cn/tools/dental-air-compressor-calculator/"]
    comp_in = inbound["https://www.hongrun1995.cn/compare/"]
    assert durr_in >= 6, f"Expected >=6 inbound links to hongrun-vs-durr-dental.html, got {durr_in}"
    assert calc_in >= 6, f"Expected >=6 inbound links to calculator, got {calc_in}"
    assert comp_in >= 6, f"Expected >=6 inbound links to /compare/, got {comp_in}"

    # 9. Bidirectional hreflang return-tag verification
    hreflang_clusters_checked = 0
    for url_a, pairs_a in hreflang_map.items():
        for lang_code, url_b in pairs_a.items():
            if lang_code == "x-default":
                assert url_b in hreflang_map, f"x-default target missing from site: {url_b}"
                continue
            assert url_b in hreflang_map, f"hreflang target missing from site: {url_a} -> ({lang_code}) {url_b}"
            assert url_a in hreflang_map[url_b].values(), f"Missing return hreflang link: {url_b} does not link back to {url_a}"
            hreflang_clusters_checked += 1

    assert cdn_polyfill_hits == 0
    assert blocking_css_hits == 0, f"Blocking CSS hits: {blocking_css_hits}"
    assert not broken_links, f"Broken links: {broken_links[:10]}"
    assert not missing_assets, f"Missing assets: {missing_assets[:10]}"
    assert not compliance_violations, f"Compliance violations: {compliance_violations}"

    print(f"ALL CHECKS PASSED:")
    print(f"  - HTML pages audited: {len(htmls)}")
    print(f"  - Sitemap URLs verified: {len(sm_urls)}")
    print(f"  - JSON-LD blocks parsed cleanly: {jsonld_count}")
    print(f"  - Bidirectional hreflang links verified: {hreflang_clusters_checked}")
    print(f"  - CDN polyfills: 0 | Blocking FA/GF CSS: 0 | Broken links: 0 | Missing assets: 0")
    print(f"  - §28/§29 compliance violations on new/edited pages: 0")
    print(f"  - Inbound links -> compare hub: {comp_in} | hongrun-vs-durr-dental.html: {durr_in} | calculator: {calc_in}")


if __name__ == "__main__":
    main()
