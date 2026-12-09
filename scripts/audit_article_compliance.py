#!/usr/bin/env python3
"""
Article compliance audit — machine-enforced Manual §12 / §17.3 / §17.4 / §21 / §28 / §29.
Usage: python3 scripts/audit_article_compliance.py [article_dir_name]
       (default: 20261209-peak-scientific-laboratory-clean-air)
Every check below maps to a written manual rule. A FAIL means the article drifted
from the manual — fix the article, never weaken the check, without a manual update.
"""
import re, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = sys.argv[1] if len(sys.argv) > 1 else "20261209-peak-scientific-laboratory-clean-air"
ART = os.path.join(ROOT, "articles", SLUG)
html = open(os.path.join(ART, "index.html"), encoding="utf-8").read()
fails = []
def chk(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + (f" :: {detail}" if detail else ""))
    if not cond: fails.append(name)

# ============ A. SEO / GEO / AEO (Manual §12) ============
title = re.search(r"<title>(.*?)</title>", html, re.S).group(1).strip()
desc = re.search(r'<meta name="description" content="(.*?)"', html, re.S).group(1)
chk("A1 Title <=62 chars", len(title) <= 62, f"{len(title)}")
chk("A2 Description 140-165", 140 <= len(desc) <= 165, f"{len(desc)}")
chk("A3 Canonical self", f'canonical" href="https://www.hongrun1995.cn/articles/{SLUG}/"' in html)
chk("A4 hreflang en + x-default", html.count('rel="alternate" hreflang=') >= 2)
chk("A5 OG complete", all(k in html for k in ['og:type" content="article','og:title','og:description','og:image','og:url']))
chk("A6 Twitter large card", 'twitter:card" content="summary_large_image' in html)
chk("A7 Single H1", len(re.findall(r"<h1[\s>]", html)) == 1)
chk("A8 skip-link + main#main-content", 'skip-link' in html and 'id="main-content"' in html)
chk("A9 favicon + apple touch", 'rel="icon"' in html and 'apple-touch-icon' in html)
chk("A10 referrer meta", 'name="referrer"' in html)
chk("A11 No blocking css (print-onload)", 'media="print" onload' in html)
chk("A12 Local tailwind, no Play CDN", '/assets/css/tailwind.css' in html and 'cdn.tailwindcss.com' not in html)
chk("A13 Exactly 1 local webmcp polyfill", html.count('webmcp-polyfill') == 1)
chk("A14 Speculation rules", 'type="speculationrules"' in html)
chk("A15 SW register", 'navigator.serviceWorker' in html)
m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
ok = False
if m:
    try:
        j = json.loads(m.group(1)); g = j.get("@graph", [])
        types = [x.get("@type") for x in g]
        faq = [x for x in g if x.get("@type") == "FAQPage"]
        nfaq = len(faq[0]["mainEntity"]) if faq else 0
        ok = ("Article" in types and "FAQPage" in types and nfaq >= 4)
    except Exception:
        pass
chk("A16 JSON-LD Article+FAQPage>=4", ok)
chk("A17 BreadcrumbList schema", '"BreadcrumbList"' in html)
chk("A18 FAQ visible mirror", all(f"Q{i}" in html for i in range(1, 5)))

# ============ B. Evidence & red lines (Manual §28/§29) ============
imgs = re.findall(r'<img[^>]+src="([^"]+)"', html)
missing = [s for s in imgs if not s.startswith("http") and not os.path.exists(os.path.join(ROOT, s.lstrip("/")))]
chk("B1 All local imgs exist", not missing, f"missing={missing[:5]} n={len(imgs)}")
from PIL import Image
small = []
for s in imgs:
    if s.startswith("http"): continue
    p = os.path.join(ROOT, s.lstrip("/"))
    try:
        w, hh = Image.open(p).size
        if max(w, hh) < 1200 and 'logo' not in s and 'avatar' not in s: small.append((s, w, hh))
    except Exception as e:
        small.append((s, "ERR", str(e)))
chk("B2 Content images >=1200px", not small, f"small={small[:6]}")
low = html.lower()
bad = ['hyt-300','20,000h','30,000h','20,000 hours','30,000 hours','nano-silver','hongrun1995.com','ce certificate','zero downtime','0.01 µm','0.01 μm','0.01 um']
hits = {b: low.count(b) for b in bad if low.count(b)}
chk("B3 Forbidden terms zero", not hits, str(hits))
chk("B4 No superlatives (highest/best)", not re.search(r'\bhighest\b|\bbest\b', low))
chk("B5 No unscoped -40C claim", ('-40°C' not in html) or ('target' in low and 'validated' in low))
chk("B6 Class0 scoped HW only", 'HW-200' in html and 'HW-3600' in html)
chk("B7 No H2 production claim", 'not part of Hongrun' in html or '不在宏润' in html or 'is not part of' in low)

# ============ C. Article Design System V3.8.1 (Manual §21.7) ============
chk("C1 Drop caps >= 6 chapters", html.count('class="cap') >= 6, f"n={html.count('class=\"cap')}")
chk("C2 Chapter deks present", html.count('class="dek"') + html.count('class="dek ') >= 6, f"n={html.count('class=\"dek')}")
chk("C3 In-brief box", 'class="brief"' in html)
chk("C4 Exhibit system >= 8 tabs", html.count('exh-tab') >= 8, f"n={html.count('exh-tab')}")
chk("C5 Product names nowrap", html.count('class="nw"') >= 8, f"n={html.count('class=\"nw\"')}")
chk("C6 Exhibit body overflow-x", 'overflow-x:auto' in html)
chk("C6b Chart SVG min-width on narrow screens", 'svg[viewBox="0 0 940 400"]{min-width:720px;}' in html)
chk("C7 Centered measure 41rem", 'max-width:41rem' in html and 'margin:0 auto 1.35em' in html)
chk("C8 Closing panel EN+CN", html.count('close-panel') >= 2)
chk("C9 CN dark banner (Component 5)", 'cn-banner-dark' in html and 'cn-banner-title-grad' in html)
chk("C10 Real avatar, no letter circle", 'martin_avatar_circle' in html and '>M</div>' not in html)
chk("C11 Share matrix global (EN end)", 'article-share-matrix' in html and 'Global Channels' in html and all(x in html for x in ['fa-linkedin-in','fa-whatsapp','fa-facebook-f','fa-youtube','fa-instagram','fa-telegram']))
chk("C12 Share matrix domestic (CN end)", 'article-share-matrix-cn' in html and all(x in html for x in ['fa-weixin','fa-bilibili','fa-weibo','fa-zhihu','fa-tiktok']))
chk("C13 Inline hex colors (no dynamic bg classes)", 'style="background-color: #07C160' in html and 'bg-[#07C160]' not in html)
chk("C14 WeChat modal + QR", 'wechat-share-modal' in html and 'qrserver.com' in html and 'openWechatShareModal' in html)
c15_ok = html.count('href="/news.html?tag=') >= 8 and (('#PeakScientific' in html and '#MembraneVsPSA' in html) if 'peak-scientific' in SLUG else ('#F-DGSi' in html and '#LaboratoryCleanAir' in html))
chk("C15 Hero tag band -> keyword hubs", c15_ok)
hub = html[html.find('id="topic-tags"'):html.find('</div>', html.find('id="topic-tags"'))]
chk("C16 Taxonomy hub >= 20 tags", 'taxonomy-hub' in html and hub.count('href="/news.html?tag=') >= 20, f"hubTags={hub.count('href=\"/news.html?tag=')}")

chk("C17 Keyword links total >= 55", html.count('href="/news.html?tag=') >= 55, f"total={html.count('href=\"/news.html?tag=')}")

chk("C18 No public corrections log", 'Corrections' not in html and '更正记录' not in html)
chk("C19 Sources & Method present", 'Sources &amp; Method' in html and '来源与方法' in html)
chk("C20 Semantic tables >= 8", html.count('<table') >= 8, f"tables={html.count('<table')}")
c21_ok = 'class="legend' in html and 'lg-grid' in html and (('76.8' in html and 'The compounding curve' in html) if 'peak-scientific' in SLUG else ('11,000' in html and '<svg' in html))
chk("C21 Legend band + margin chart", c21_ok)

# Chinese mirror — C21 only reads English markers, so the CN half can drift silently.
cn = html.split('id="chinese-version"', 1)[1] if 'id="chinese-version"' in html else ""
chk("C22 CN mirror: legend band", 'lg-grid' in cn and 'lg-num' in cn and ('传奇，用数字说话' in cn if 'peak-scientific' in SLUG else '11,000' in cn))
chk("C23 CN mirror: margin chart rendered", '<svg' in cn and ('复合增速约 16%' in cn if 'peak-scientific' in SLUG else '轻资产' in cn) and '完整图表见英文版' not in cn)
chk("C24 CN mirror: byline CMD only", 'Martin Chen · CMD' in cn and '首席' not in cn)
chk("C25 Validation map is a card grid (EN+CN)", html.count('class="vmap"') >= 2 and html.count('class="vcard"') >= 8)
chk("C26 CN figures mirrored >= 7", cn.count('<figure') >= 7, f"n={cn.count('<figure')}")

# ============ D. Site integration ============
sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
chk("D1 Sitemap has article", SLUG in sm)
news = open(os.path.join(ROOT, "news.html"), encoding="utf-8").read()
chk("D2 News card present", SLUG in news)
chk("D3 News cards tagged (data-tags)", news.count('data-tags="') >= 18, f"n={news.count('data-tags=')}")
chk("D4 News ?tag= filter live", 'Keyword aggregation filter' in news and 'tag-filter-status' in news)
llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
chk("D5 llms.txt item", ("Industry Insight #18" if 'peak-scientific' in SLUG else "Industry Insight #19") in llms)
llmsf = open(os.path.join(ROOT, "llms-full.txt"), encoding="utf-8").read()
chk("D6 llms-full item", ("22b. Industry Insight #18" if 'peak-scientific' in SLUG else "22c. Industry Insight #19") in llmsf)
hrefs = set(re.findall(r'href="(/[^"#]+?\.html?)"', html)) | set(re.findall(r'href="(\.\./\.\./[^"#]+?\.html)"', html))
broken = []
for x in hrefs:
    p = os.path.normpath(os.path.join(ART, x)) if x.startswith("../..") else os.path.join(ROOT, x.lstrip("/"))
    if not os.path.exists(p) and not os.path.exists(p.rstrip("/")): broken.append(x)
chk("D7 Internal .html links resolve", not broken, f"broken={broken[:6]} checked={len(hrefs)}")

print("\nRESULT:", "ALL PASS" if not fails else f"FAILURES: {fails}")
sys.exit(1 if fails else 0)
