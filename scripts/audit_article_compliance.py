#!/usr/bin/env python3
"""
Article compliance audit — machine-enforced Manual §12 / §17.3 / §17.4 / §21 / §28 / §29.
Usage: python3 scripts/audit_article_compliance.py [article_dir_name]
       (default: 20261209-peak-scientific-laboratory-clean-air)
Every check below maps to a written manual rule. A FAIL means the article drifted
from the manual — fix the article, never weaken the check, without a manual update.
"""
import re, json, os, sys, collections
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
        im = Image.open(p)
        w, hh = im.size
        is_badge = any(k in s for k in ('logo', 'avatar', 'badge'))
        is_cutout = (im.mode in ('RGBA', 'LA')) and max(w, hh) >= 360
        if not is_badge and not is_cutout and max(w, hh) < 1000: small.append((s, w, hh))
    except Exception as e:
        small.append((s, "ERR", str(e)))
chk("B2 Content images >=1000px (cutouts >=360px)", not small, f"small={small[:6]}")
low = html.lower()
bad = ['hyt-300','20,000h','30,000h','20,000 hours','30,000 hours','nano-silver','hongrun1995.com','ce certificate','ce mdr certified','eu mdr certified','ce mdr class iia','notified verification','ce mdr ready','zero downtime','0.01 µm','0.01 μm','0.01 um']
hits = {b: low.count(b) for b in bad if low.count(b)}
chk("B3 Forbidden terms zero", not hits, str(hits))
chk("B4 No superlatives (highest/best)", not re.search(r'\bhighest\b|\bbest\b', low))
chk("B5 No unscoped -40C claim", ('-40°C' not in html) or ('target' in low and 'validated' in low))
chk("B6 Class0 scoped HW only", 'HW-200' in html and 'HW-3600' in html)
chk("B7 No H2 production claim", 'not part of Hongrun' in html or '不在宏润' in html or 'is not part of' in low)
hotlinks = [u for u in re.findall(r'<img[^>]+src="(https?://[^"]+)"', html) if "api.qrserver.com" not in u and "hongrun1995.cn" not in u]
chk("B8 No third-party hotlinked editorial images", not hotlinks, f"hotlinks={hotlinks}")

# B9/B10 — Manual §21.10 Terminology Standard (2026-12-12, 用户裁决: 牙科吸引→抽吸/负压吸引 返工事件)
_cn_part = html.split('id="chinese-version"', 1)[1] if 'id="chinese-version"' in html else ""
_bad_terms = ['牙科吸引', '吸引机房', '吸引机组', '存量基座', '设计入围', '软年', '产能头寸', '扩仓']
_term_hits = {t: _cn_part.count(t) for t in _bad_terms if _cn_part.count(t)}
chk("B9 CN standard terminology (no translationese)", not _term_hits, str(_term_hits))
_untranslated = [w for w in ['staff', 'owns', 'onsite', 'duty', 'credentialing', 'summarised']
                 if re.search(r'[^\x00-\x7f]' + w + '|' + w + r'[^\x00-\x7f]| ' + w + ' ', _cn_part)]
chk("B10 CN no untranslated English words", not _untranslated, str(_untranslated))

# ============ C. Article Design System V3.8.1 (Manual §21.7) ============
chk("C1 Drop caps >= 6 chapters", html.count('class="cap') >= 6, f"n={html.count('class=\"cap')}")
chk("C2 Chapter deks present", html.count('class="dek"') + html.count('class="dek ') >= 6, f"n={html.count('class=\"dek')}")
chk("C3 In-brief box", 'class="brief"' in html)
chk("C4 Exhibit system >= 8 tabs", html.count('exh-tab') >= 8, f"n={html.count('exh-tab')}")
chk("C5 Product names nowrap", html.count('class="nw"') >= 8, f"n={html.count('class=\"nw\"')}")
chk("C6 Exhibits fully visible, no horizontal scroll", 'overflow-x:auto' not in html and 'min-width:720px' not in html and 'svg[viewBox' not in html)
chk("C7 Centered measure 41rem", 'max-width:41rem' in html and 'margin:0 auto 1.35em' in html)
chk("C8 Closing panel EN+CN", html.count('close-panel') >= 2)
chk("C9 CN dark banner (Component 5)", 'cn-banner-dark' in html and 'cn-banner-title-grad' in html)
chk("C10 Real avatar, no letter circle", 'martin_avatar_circle' in html and '>M</div>' not in html)
chk("C11 Share matrix global (EN end)", 'article-share-matrix' in html and 'Global Channels' in html and all(x in html for x in ['fa-linkedin-in','fa-whatsapp','fa-facebook-f','fa-youtube','fa-instagram','fa-telegram']))
chk("C12 Share matrix domestic (CN end)", 'article-share-matrix-cn' in html and all(x in html for x in ['fa-weixin','fa-bilibili','fa-weibo','fa-zhihu','fa-tiktok']))
chk("C13 Inline hex colors (no dynamic bg classes)", 'style="background-color: #07C160' in html and 'bg-[#07C160]' not in html)
chk("C14 WeChat modal + QR", 'wechat-share-modal' in html and 'qrserver.com' in html and 'openWechatShareModal' in html)
_hero = html[:html.find('id="english-version"')] if 'id="english-version"' in html else html[:4000]
c15_ok = _hero.count('href="/news.html?tag=') >= 8
chk("C15 Hero tag band -> keyword hubs", c15_ok, f"heroPills={_hero.count('href="/news.html?tag=')}")
hub = html[html.find('id="topic-tags"'):html.find('</div>', html.find('id="topic-tags"'))]
chk("C16 Taxonomy hub >= 20 tags", 'taxonomy-hub' in html and hub.count('href="/news.html?tag=') >= 20, f"hubTags={hub.count('href=\"/news.html?tag=')}")

chk("C17 Keyword links total >= 55", html.count('href="/news.html?tag=') >= 55, f"total={html.count('href=\"/news.html?tag=')}")

chk("C18 No public corrections log", 'Corrections' not in html and '更正记录' not in html)
chk("C19 Sources & Method present", 'Sources &amp; Method' in html and '来源与方法' in html)
chk("C20 Semantic tables >= 8", html.count('<table') >= 8, f"tables={html.count('<table')}")
c21_ok = 'class="legend' in html and 'lg-grid' in html and html.count('<svg') >= 2
chk("C21 Legend band + rendered chart", c21_ok)

# Chinese mirror — C21 only reads English markers, so the CN half can drift silently.
cn = html.split('id="chinese-version"', 1)[1] if 'id="chinese-version"' in html else ""
chk("C22 CN mirror: legend band", 'lg-grid' in cn and 'lg-num' in cn and 'lg-src' in cn)
chk("C23 CN mirror: chart rendered", '<svg' in cn and '完整图表见英文版' not in cn)
chk("C24 CN mirror: byline CMD only", 'Martin Chen · CMD' in cn and '首席' not in cn)
_en_part = html.split('id="chinese-version"', 1)[0] if 'id="chinese-version"' in html else html
_en_exh, _cn_exh = _en_part.count('class="exh-tab"'), cn.count('class="exh-tab"')
c25_ok = html.count('class="exh-tab"') >= 12 and _en_exh >= 6 and _cn_exh >= 6
chk("C25 Exhibit system mirrored EN+CN", c25_ok, f"EN={_en_exh} CN={_cn_exh}")
c26_ok = cn.count('<figure') >= 1 and cn.count('<table') >= 4 and cn.count('<svg') >= 1
chk("C26 CN visual exhibits mirrored", c26_ok, f"fig={cn.count('<figure')} tbl={cn.count('<table')} svg={cn.count('<svg')}")

# C27 — duplicate components. A component that appears twice is a shipping defect even
# though every presence-only check above still passes (this is how #20 shipped two
# Sources & Method blocks with ALL PASS). Structural components must be exactly-once.
def _txt(m): return re.sub(r"<[^>]+>", "", m.group(1)).strip()
_h = [t for t in (_txt(m) for m in re.finditer(r"<h[2-4][^>]*>(.{0,200}?)</h[2-4]>", html, re.S)) if t]
_dup_h = sorted(k for k, v in collections.Counter(_h).items() if v > 1)
_tabs = [m.group(1).strip() for m in re.finditer(r'class="exh-tab">([^<]+)<', html)]
_dup_t = sorted(k for k, v in collections.Counter(_tabs).items() if v > 1)
_en_part2 = html.split('id="chinese-version"', 1)[0] if 'id="chinese-version"' in html else html
_src_en, _src_cn = _en_part2.count("Sources &amp; Method"), cn.count("中文版来源与方法")
c27_ok = not _dup_h and not _dup_t and _src_en == 1 and _src_cn == 1
chk("C27 No duplicate components", c27_ok, f"dupH={_dup_h[:2]} dupTab={_dup_t[:2]} srcEN={_src_en} srcCN={_src_cn}")

# ============ D. Site integration ============
sm = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
chk("D1 Sitemap has article", SLUG in sm)
news = open(os.path.join(ROOT, "news.html"), encoding="utf-8").read()
chk("D2 News card present", SLUG in news)
chk("D3 News cards tagged (data-tags)", news.count('data-tags="') >= 18, f"n={news.count('data-tags=')}")
chk("D4 News ?tag= filter live", 'Keyword aggregation filter' in news and 'tag-filter-status' in news)
llms = open(os.path.join(ROOT, "llms.txt"), encoding="utf-8").read()
chk("D5 llms.txt item", f"articles/{SLUG}/" in llms)
llmsf = open(os.path.join(ROOT, "llms-full.txt"), encoding="utf-8").read()
chk("D6 llms-full item", f"articles/{SLUG}/" in llmsf)
hrefs = set(re.findall(r'href="(/[^"#]+?\.html?)"', html)) | set(re.findall(r'href="(\.\./\.\./[^"#]+?\.html)"', html))
broken = []
for x in hrefs:
    p = os.path.normpath(os.path.join(ART, x)) if x.startswith("../..") else os.path.join(ROOT, x.lstrip("/"))
    if not os.path.exists(p) and not os.path.exists(p.rstrip("/")): broken.append(x)
chk("D7 Internal .html links resolve", not broken, f"broken={broken[:6]} checked={len(hrefs)}")

# D8–D11: News hub card cover visual deduplication (dHash), cover integrity, card anatomy & count sync
def _dhash(path, size=8):
    im = Image.open(path).convert("L").resize((size + 1, size), Image.Resampling.LANCZOS)
    px = list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
    bits = 0
    for y in range(size):
        for x in range(size):
            bits = (bits << 1) | (1 if px[y * (size + 1) + x] > px[y * (size + 1) + x + 1] else 0)
    return bits

cards = re.findall(r"<article[^>]*>.*?</article>", news, re.S)
card_imgs = []
target_card = ""
for idx, c in enumerate(cards, 1):
    if SLUG in c:
        target_card = c
    m_img = re.search(r'<img[^>]+src="([^"]+)"', c)
    if m_img:
        rel = m_img.group(1).split("?")[0].lstrip("/")
        full = os.path.join(ROOT, rel)
        if os.path.exists(full):
            card_imgs.append((idx, rel, _dhash(full)))

visual_dups = []
for a in range(len(card_imgs)):
    i1, p1, h1 = card_imgs[a]
    for b in range(a + 1, len(card_imgs)):
        i2, p2, h2 = card_imgs[b]
        dist = (h1 ^ h2).bit_count()
        if dist <= 10:
            visual_dups.append(f"#{i1:02d}({os.path.basename(p1)})==#{i2:02d}({os.path.basename(p2)})[d={dist}]")
chk("D8 News covers visually unique (dHash>10)", not visual_dups, f"dups={visual_dups[:4]} checked={len(card_imgs)}")

og_m = re.search(r'property="og:image" content="https://www\.hongrun1995\.cn/([^"]+)"', html)
card_img_m = re.search(r'<img[^>]+src="([^"]+)"', target_card) if target_card else None
og_rel = og_m.group(1).split("?")[0].lstrip("/") if og_m else ""
card_rel = card_img_m.group(1).split("?")[0].lstrip("/") if card_img_m else ""
d9_ok = False
d9_detail = f"og={og_rel} card={card_rel}"
if og_rel and card_rel:
    p_og = os.path.join(ROOT, og_rel)
    p_card = os.path.join(ROOT, card_rel)
    if os.path.exists(p_og) and os.path.exists(p_card):
        w_card = Image.open(p_card).size[0]
        dist_og = (_dhash(p_og) ^ _dhash(p_card)).bit_count()
        d9_ok = (w_card >= 720 and dist_og <= 6)
        d9_detail = f"card_w={w_card} og_card_dhash={dist_og}"
chk("D9 Card cover >=720px & matches og:image", d9_ok, d9_detail)

card_open = target_card.split(">", 1)[0] if target_card else ""
d10_ok = ("blog-card" in card_open and 'data-category="' in card_open and 'data-tags="' in card_open)
chk("D10 News card has blog-card + data-category + data-tags", d10_ok, card_open[:100])

# every card title must use font-display (Oswald) — global heading font; 'font-oswald' is a dead class
card_title_blocks = re.findall(r"<article[^>]*blog-card[^>]*>.*?</article>", news, re.S)
offenders = [c[:100] for c in card_title_blocks
             if not re.search(r'<h3 class="[^"]*font-display', c)]
chk("D12 Card titles use font-display (Oswald), not default sans", not offenders, f"offenders={offenders[:2]} n={len(card_title_blocks)}")

m_all = re.search(r"All Articles \((\d+)\)", news)
m_show = re.search(r"of <strong>(\d+)</strong> insights", news)
n_cards = len(cards)
d11_ok = bool(m_all and m_show and int(m_all.group(1)) == n_cards and int(m_show.group(1)) == n_cards)
chk("D11 News article counts match card count", d11_ok, f"cards={n_cards} all={m_all.group(1) if m_all else '?'} show={m_show.group(1) if m_show else '?'}")

print("\nRESULT:", "ALL PASS" if not fails else f"FAILURES: {fails}")
sys.exit(1 if fails else 0)
