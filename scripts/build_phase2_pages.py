#!/usr/bin/env python3
"""
Phase 2 Content Expansion Static Generator for Hongrun Technology (www.hongrun1995.cn).

Generates from assets/data/phase2_content_ssot.json:
  1. /compare/ Hub + 6 Competitor Comparison pages (+ index.md mirrors)
  2. 4 Engineering Standards & Clinical Troubleshooting pages (+ index.md mirrors)
  3. 5 Vietnamese (/vi/) + 5 Spanish (/es/) localized pages (+ index.md mirrors)
  4. llms-vi.txt & llms-es.txt
"""

import html
import json
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "assets" / "data" / "phase2_content_ssot.json"

UI_COPY = {
    "en": {
        "nav_about": "About",
        "nav_products": "Products",
        "nav_solutions": "Solutions",
        "nav_news": "News & Insights",
        "nav_cta": "Request a Quote",
        "home": "Home",
        "cta_title": "Verify Model Documentation for Your Project",
        "cta_sub": "Share your clinic chair count, electrical grid (50/60Hz), and local compliance requirements for a tailored engineering checklist.",
        "cta_btn": "Request Quote",
        "calc_btn": "Sizing Calculator",
        "faq_heading": "Technical Questions & Answers",
    },
    "vi": {
        "nav_about": "Giới Thiệu",
        "nav_products": "Sản Phẩm HY",
        "nav_solutions": "Chọn Công Suất",
        "nav_news": "Hút HVS",
        "nav_cta": "Báo Giá Ngay",
        "home": "Trang Chủ",
        "cta_title": "Nhận Tư Vấn Cấu Hình & Báo Giá Theo Từng Model",
        "cta_sub": "Gửi số ghế nha khoa, điện áp địa phương và nhu cầu máy sấy/hút để đội ngũ kỹ thuật đối chiếu tài liệu chính xác.",
        "cta_btn": "Gửi Yêu Cầu Báo Giá",
        "calc_btn": "Công Cụ Tính Lưu Lượng",
        "faq_heading": "Câu Hỏi Kỹ Thuật Thường Gặp",
    },
    "es": {
        "nav_about": "Nosotros",
        "nav_products": "Compresores HY",
        "nav_solutions": "Dimensionamiento",
        "nav_news": "Succión HVS",
        "nav_cta": "Cotizar Ahora",
        "home": "Inicio",
        "cta_title": "Verifique la Documentación de Cada Modelo",
        "cta_sub": "Comparta el número de sillones, voltaje local (50/60 Hz) y requerimientos clínicos para recibir una propuesta técnica verificada.",
        "cta_btn": "Solicitar Cotización",
        "calc_btn": "Calculadora de Aire",
        "faq_heading": "Preguntas Técnicas Frecuentes",
    },
}


def get_nav_and_footer(lang: str) -> tuple[str, str]:
    u = UI_COPY[lang]
    if lang == "vi":
        links = ("/vi/", "/vi/may-nen-khi-nha-khoa-hy/", "/vi/chon-may-nen-khi-phong-kham-nha-khoa/", "/vi/he-thong-hut-nha-khoa-hvs/", "/vi/bao-gia-lien-he/")
    elif lang == "es":
        links = ("/es/", "/es/compresores-dentales-sin-aceite-hy/", "/es/guia-dimensionamiento-compresor-dental/", "/es/succion-dental-central-hvs/", "/es/contacto-cotizacion/")
    else:
        links = ("/about.html", "/products.html", "/solutions.html", "/news.html", "/contact.html")

    nav = f"""<a href="#main-content" class="skip-link">Skip to main content</a>
<nav class="fixed w-full z-50 bg-gradient-to-r from-slate-200 via-slate-100 to-slate-200 border-b border-slate-400 shadow-md">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex justify-between items-center h-20">
    <a href="{links[0] if lang != 'en' else '/'}"><img src="/assets/images/logo_transparent.webp" alt="Hongrun Technology — Medical Air Systems" class="h-14 w-auto object-contain" decoding="async" width="640" height="139" /></a>
    <div class="hidden md:flex space-x-6 items-center">
      <a class="text-brand-dark hover:text-brand-blue transition font-display text-sm font-medium tracking-wide uppercase" href="{links[0]}">{u['nav_about']}</a>
      <a class="text-brand-dark hover:text-brand-blue transition font-display text-sm font-medium tracking-wide uppercase" href="{links[1]}">{u['nav_products']}</a>
      <a class="text-brand-dark hover:text-brand-blue transition font-display text-sm font-medium tracking-wide uppercase" href="{links[2]}">{u['nav_solutions']}</a>
      <a class="text-brand-dark hover:text-brand-blue transition font-display text-sm font-medium tracking-wide uppercase" href="{links[3]}">{u['nav_news']}</a>
      <span class="text-xs font-mono text-slate-500 border-l border-slate-300 pl-3 flex items-center gap-1.5">
        <a href="/" class="hover:text-brand-blue">EN</a>&middot;<a href="/vi/" class="hover:text-brand-blue">VI</a>&middot;<a href="/es/" class="hover:text-brand-blue">ES</a>
      </span>
      <a class="bg-brand-blue hover:bg-brand-deep text-white px-4 py-2 rounded-md font-semibold text-xs tracking-wider uppercase transition shadow-sm" href="{links[4]}" data-cta-source="navbar">{u['nav_cta']}</a>
    </div>
    <button id="mobile-menu-btn" type="button" class="md:hidden p-2.5 rounded-lg text-slate-700 hover:text-brand-blue hover:bg-slate-300/40 focus:outline-none transition" aria-label="Open Mobile Menu" aria-expanded="false" aria-controls="mobile-drawer">
      <i id="mobile-menu-icon" class="fa-solid fa-bars text-xl"></i>
    </button>
  </div>
</nav>
<div id="mobile-drawer" class="fixed inset-0 z-[60] hidden transition-opacity duration-300" aria-modal="true" role="dialog">
  <div id="mobile-drawer-backdrop" class="fixed inset-0 bg-slate-900/60 backdrop-blur-sm"></div>
  <div class="fixed top-0 right-0 bottom-0 w-[85%] max-w-sm bg-white shadow-2xl z-10 flex flex-col justify-between overflow-y-auto transform translate-x-full transition-transform duration-300 ease-in-out" id="mobile-drawer-panel">
    <div>
      <div class="p-4 flex items-center justify-between border-b border-slate-200 bg-slate-100">
        <a href="/"><img src="/assets/images/logo_transparent.webp" alt="Hongrun Technology" class="h-10 w-auto object-contain" width="640" height="139" /></a>
        <button id="mobile-drawer-close" type="button" class="p-2 text-slate-500 hover:text-slate-900 hover:bg-slate-200 rounded-lg transition" aria-label="Close Mobile Menu"><i class="fa-solid fa-xmark text-xl"></i></button>
      </div>
      <nav class="p-4 space-y-1 text-sm font-medium text-slate-700 font-display">
        <a href="/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">English Home (/)</a>
        <a href="/vi/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">Tiếng Việt (/vi/)</a>
        <a href="/es/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">Español (/es/)</a>
        <a href="/products.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">Products Hub</a>
        <a href="/compare/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">Brand Comparisons</a>
        <a href="/tools/dental-air-compressor-calculator/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">Sizing Calculator</a>
        <a href="{links[4]}" class="flex items-center gap-3 px-3 py-2.5 rounded-lg bg-brand-blue/10 text-brand-blue font-bold transition mt-2">{u['nav_cta']}</a>
      </nav>
    </div>
  </div>
</div>"""

    footer = """<footer class="bg-slate-900 text-slate-300 pt-14 pb-8 border-t border-slate-800">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <div class="grid md:grid-cols-4 gap-8 mb-10">
      <div class="md:col-span-2">
        <div class="flex flex-wrap items-end gap-3 mb-4">
          <img src="/assets/images/logo_transparent.webp" alt="Hongrun Technology" class="h-12 w-auto object-contain brightness-0 invert opacity-95" loading="lazy" width="640" height="139" />
        </div>
        <p class="text-xs leading-relaxed text-slate-400 max-w-md">TÜV Rheinland ISO 8573-1 total-oil Class 0 (certificate AK 50528335 0001 / report CN21HFR2 001, &lt;0.003 mg/m&sup3;) applies only to complete HW-200 through HW-3600 oil-free scroll units; it does not cover HY/HYT/HYTG piston compressors, HVS suction units, HYG/HVTG stations, HRC water systems, or bare ZB/4V heads, and does not prove sterility.</p>
      </div>
      <div>
        <h3 class="text-white font-display font-semibold uppercase tracking-wider mb-4 text-xs">Technical Hubs</h3>
        <ul class="space-y-2 text-xs">
          <li><a href="/products.html" class="text-slate-400 hover:text-sky-400">All Product Lines</a></li>
          <li><a href="/compare/" class="text-slate-400 hover:text-sky-400">Brand Comparisons</a></li>
          <li><a href="/tools/dental-air-compressor-calculator/" class="text-slate-400 hover:text-sky-400">Sizing Calculator</a></li>
          <li><a href="/standards/iso-8573-1-class-0-medical-air/" class="text-slate-400 hover:text-sky-400">ISO 8573-1 Class 0 Guide</a></li>
          <li><a href="/troubleshooting/water-moisture-in-dental-air-lines/" class="text-slate-400 hover:text-sky-400">Water in Air Lines Fix</a></li>
        </ul>
      </div>
      <div>
        <h3 class="text-white font-display font-semibold uppercase tracking-wider mb-4 text-xs">Global &amp; Regional</h3>
        <ul class="space-y-2 text-xs">
          <li><a href="/" class="text-slate-400 hover:text-sky-400">English Portal (/)</a></li>
          <li><a href="/vi/" class="text-slate-400 hover:text-sky-400">Tiếng Việt (/vi/)</a></li>
          <li><a href="/es/" class="text-slate-400 hover:text-sky-400">Español (/es/)</a></li>
          <li><a href="/contact.html" class="text-slate-400 hover:text-sky-400">Contact / RFQ</a></li>
        </ul>
      </div>
    </div>
    <div class="border-t border-slate-800 pt-6 pb-2 text-center space-y-2">
      <p class="text-xs text-slate-400">&copy; 2026 Hongrun Compressor Technology Co., Ltd. &middot; Zibo, Shandong, China &middot; All Rights Reserved.</p>
      <p class="text-[11px] text-slate-500 max-w-4xl mx-auto leading-relaxed">ISO 13485:2016 &middot; NMPA Class II &middot; T&Uuml;V Total-Oil Class 0 (Complete HW-200&ndash;HW-3600 Only) &middot; CE MDR EU 2017/745 Verification &middot; <a href="/about.html#certifications" class="hover:text-slate-300 underline transition">Scope &amp; Credentials</a></p>
    </div>
  </div>
</footer>
<script>
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function() {
      navigator.serviceWorker.register('/sw.js').catch(function(){});
    });
  }
</script>"""
    return nav, footer


def render_page(
    lang: str,
    url_path: str,
    title: str,
    meta_desc: str,
    h1: str,
    badge: str,
    question_h2: str,
    direct_answer: str,
    rows: list,
    faqs: list,
    links: list,
    breadcrumbs: list,
    table_headers: tuple,
    extra_cards_html: str = "",
    contact_form_cfg: dict | None = None,
) -> tuple[str, str]:
    canonical = f"https://www.hongrun1995.cn{url_path}"
    md_url = f"{canonical}index.md"
    nav, footer = get_nav_and_footer(lang)
    u = UI_COPY[lang]

    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": idx + 1, "name": b[0], "item": b[1]}
                    for idx, b in enumerate(breadcrumbs)
                ],
            },
            {
                "@type": "TechArticle" if not contact_form_cfg else "ContactPage",
                "@id": f"{canonical}#article",
                "headline": h1,
                "name": title,
                "description": meta_desc,
                "inLanguage": lang,
                "author": {"@id": "https://www.hongrun1995.cn/#organization"},
                "publisher": {"@id": "https://www.hongrun1995.cn/#organization"},
                "datePublished": "2026-12-07",
                "dateModified": "2026-12-07",
            },
            {
                "@type": "FAQPage",
                "@id": f"{canonical}#faq",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": f["q"],
                        "acceptedAnswer": {"@type": "Answer", "text": f["a"]},
                    }
                    for f in faqs
                ],
            },
        ],
    }

    rows_html = "\n".join(
        f'<tr class="border-b border-slate-200 even:bg-slate-50">'
        + "".join(
            f'<td class="py-3 px-4 text-sm {"font-bold text-slate-900" if i == 0 else "text-slate-700"}">{html.escape(str(c))}</td>'
            for i, c in enumerate(r)
        )
        + "</tr>"
        for r in rows
    )

    headers_html = "".join(
        f'<th scope="col" class="py-3 px-4 text-left text-xs font-bold uppercase tracking-wider">{html.escape(h)}</th>'
        for h in table_headers
    )

    faqs_html = "\n".join(
        f"""        <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 class="text-base font-bold text-brand-dark">{html.escape(f['q'])}</h3>
          <p class="text-sm text-slate-600 mt-2 leading-relaxed">{html.escape(f['a'])}</p>
        </div>"""
        for f in faqs
    )

    links_html = "\n".join(
        f'          <a href="{html.escape(lk["url"])}" class="px-4 py-2.5 rounded-lg bg-white border border-slate-200 hover:border-brand-blue text-xs font-bold text-brand-blue transition shadow-sm">{html.escape(lk["label"])} &rarr;</a>'
        for lk in links
    )

    bc_nav_html = "<span>/</span>".join(
        (f'<a href="{html.escape(b[1].replace("https://www.hongrun1995.cn", "")) or "/"}" class="hover:text-white">{html.escape(b[0])}</a>'
         if i < len(breadcrumbs) - 1
         else f'<span class="text-white font-semibold">{html.escape(b[0])}</span>')
        for i, b in enumerate(breadcrumbs)
    )

    form_html = ""
    if contact_form_cfg:
        fl = contact_form_cfg
        form_html = f"""
      <div class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm">
        <form id="localRfqForm" action="https://formspree.io/f/mqazkndr" method="post" class="space-y-4">
          <input type="hidden" name="_subject" value="Multilingual Engineering RFQ ({lang.upper()})"/>
          <input type="hidden" name="lead_source" value="multilingual-{lang}-rfq"/>
          <input type="hidden" name="landing_page" value=""/>
          <input type="hidden" name="referrer_host" value=""/>
          <input type="hidden" name="utm_source" value=""/>
          <input type="hidden" name="utm_medium" value=""/>
          <input type="hidden" name="utm_campaign" value=""/>
          <div class="grid md:grid-cols-2 gap-4">
            <div><label class="block text-xs font-bold text-slate-700 mb-1">{html.escape(fl['name'])}</label><input required name="name" type="text" class="w-full px-3 py-2.5 rounded-lg border border-slate-300 text-sm"/></div>
            <div><label class="block text-xs font-bold text-slate-700 mb-1">{html.escape(fl['email'])}</label><input required name="email" type="email" class="w-full px-3 py-2.5 rounded-lg border border-slate-300 text-sm"/></div>
          </div>
          <div class="grid md:grid-cols-3 gap-4">
            <div><label class="block text-xs font-bold text-slate-700 mb-1">{html.escape(fl['country'])}</label><input name="country" type="text" class="w-full px-3 py-2.5 rounded-lg border border-slate-300 text-sm"/></div>
            <div><label class="block text-xs font-bold text-slate-700 mb-1">{html.escape(fl['product'])}</label><select name="product" class="w-full px-3 py-2.5 rounded-lg border border-slate-300 text-sm bg-white"><option>HY / HYT Dental Compressor</option><option>HVS Dental Suction</option><option>HW Hospital Scroll System</option><option>HYG Clean Air Dryer</option><option>OEM / Distributor</option></select></div>
            <div><label class="block text-xs font-bold text-slate-700 mb-1">{html.escape(fl['chairs'])}</label><input name="chair_capacity" type="text" class="w-full px-3 py-2.5 rounded-lg border border-slate-300 text-sm"/></div>
          </div>
          <div><label class="block text-xs font-bold text-slate-700 mb-1">{html.escape(fl['message'])}</label><textarea required name="message" rows="4" class="w-full px-3 py-2.5 rounded-lg border border-slate-300 text-sm"></textarea></div>
          <div class="flex flex-wrap items-center gap-4">
            <button type="submit" class="bg-brand-blue hover:bg-brand-deep text-white font-bold text-sm px-6 py-3 rounded-lg transition cursor-pointer">{html.escape(fl['submit'])}</button>
            <a href="https://wa.me/8613964416725" target="_blank" rel="noopener noreferrer" class="text-sm font-bold text-emerald-700 hover:underline">WhatsApp: +86-13964416725</a>
          </div>
          <p id="localRfqStatus" class="text-xs font-semibold hidden"></p>
        </form>
        <script>
        document.getElementById("localRfqForm").addEventListener("submit", function(e) {{
          e.preventDefault();
          var f = e.target, st = document.getElementById("localRfqStatus");
          var data = new FormData(f);
          fetch(f.action, {{ method: "POST", body: data, headers: {{ "Accept": "application/json" }} }})
            .then(function(r) {{
              if (!r.ok) throw new Error("HTTP " + r.status);
              st.className = "text-xs font-semibold text-emerald-700";
              st.textContent = {json.dumps(fl['success'])};
              f.reset();
            }})
            .catch(function() {{
              st.className = "text-xs font-semibold text-amber-700";
              st.textContent = {json.dumps(fl['error'])};
            }});
        }});
        </script>
      </div>"""

    html_out = f"""<!DOCTYPE html>
<html lang="{lang}" class="scroll-smooth">
<head>
  <meta charset="utf-8" />
  <meta name="yandex-verification" content="e998580dfb4c996e" />
  <meta name="msvalidate.01" content="6CB32A6B15E1111CA13C138053971828" />
  <meta name="google-site-verification" content="6jSfneuss2ZWdiFsCAH0cTCQnOGi_gYVczNariqLqo8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(meta_desc)}" />
  <link rel="canonical" href="{canonical}" />
  <link rel="alternate" type="text/markdown" href="{md_url}" title="Markdown Version" />

  <meta property="og:site_name" content="Hongrun Technology" />
  <meta property="og:title" content="{html.escape(title)}" />
  <meta property="og:description" content="{html.escape(meta_desc)}" />
  <meta property="og:image" content="https://www.hongrun1995.cn/assets/images/products/hy-family-portfolio.jpg" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:type" content="article" />

  <link rel="icon" type="image/png" href="/assets/images/favicon/favicon-32.png" />
  <link rel="apple-touch-icon" href="/assets/images/favicon/apple-touch-icon.png" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="" />
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&family=Roboto:wght@400;500;700&display=swap" media="print" onload="this.media='all'" />
  <noscript><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Oswald:wght@400;500;600;700&family=Roboto:wght@400;500;700&display=swap" /></noscript>
  <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" media="print" onload="this.media='all'" />
  <noscript><link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.2/css/all.min.css" /></noscript>
  <link rel="stylesheet" href="/assets/css/tailwind.css" />
  <link rel="manifest" href="/manifest.json" />
  <meta name="theme-color" content="#0284C7" />
  <meta name="referrer" content="strict-origin-when-cross-origin" />
  <script src="/assets/js/mobile-nav.js" defer></script>
  <script src="/assets/js/cookie-consent.js" defer></script>

  <script type="application/ld+json">
{json.dumps(graph, indent=2, ensure_ascii=False)}
  </script>
</head>
<body class="font-sans text-slate-800 bg-slate-50 antialiased">
{nav}

<main id="main-content" tabindex="-1" class="pt-20">
  <section class="bg-gradient-to-br from-slate-900 via-brand-deep to-brand-blue text-white py-12">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <nav aria-label="Breadcrumb" class="text-xs text-sky-200 mb-3 flex flex-wrap items-center gap-2">{bc_nav_html}</nav>
      <span class="inline-block px-3 py-1 rounded-full bg-white/15 border border-white/25 text-xs font-semibold uppercase tracking-wider mb-3">{html.escape(badge)}</span>
      <h1 class="text-3xl sm:text-4xl lg:text-5xl font-extrabold font-display tracking-tight max-w-4xl">{html.escape(h1)}</h1>
      <p class="mt-3 text-base text-blue-100 max-w-3xl">{html.escape(meta_desc)}</p>
    </div>
  </section>

  <section class="py-10">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
      <div class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm">
        <h2 class="text-2xl font-extrabold font-display text-brand-dark">{html.escape(question_h2)}</h2>
        <p class="mt-3 text-base text-slate-700 leading-relaxed bg-sky-50 border-l-4 border-brand-blue p-4 rounded-r-lg">{html.escape(direct_answer)}</p>
      </div>

{extra_cards_html}

      <div class="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm">
        <div class="overflow-x-auto">
          <table class="w-full border-collapse">
            <thead class="bg-slate-900 text-white"><tr>{headers_html}</tr></thead>
            <tbody>
{rows_html}
            </tbody>
          </table>
        </div>
      </div>

{form_html}

      <div class="space-y-4">
        <h2 class="text-2xl font-extrabold font-display text-brand-dark">{html.escape(u['faq_heading'])}</h2>
{faqs_html}
      </div>

      <div class="flex flex-wrap gap-3">
{links_html}
      </div>

      <div class="bg-gradient-to-br from-brand-blue to-brand-deep rounded-2xl p-8 text-white flex flex-col md:flex-row items-start md:items-center justify-between gap-6">
        <div>
          <h2 class="text-2xl font-extrabold font-display">{html.escape(u['cta_title'])}</h2>
          <p class="text-blue-100 text-sm mt-1 max-w-2xl">{html.escape(u['cta_sub'])}</p>
        </div>
        <div class="flex flex-wrap gap-3 shrink-0">
          <a href="https://wa.me/8613964416725?text={urllib.parse.quote('Hello Hongrun Engineering, I am inquiring regarding: ' + h1)}" target="_blank" rel="noopener noreferrer" class="bg-emerald-600 hover:bg-emerald-700 text-white px-5 py-3 rounded-md font-bold text-sm shadow-lg inline-flex items-center gap-2 transition"><i class="fa-brands fa-whatsapp text-base"></i> WhatsApp</a>
          <a href="mailto:martinchen@hongrun1995.cn?subject={urllib.parse.quote('Inquiry: ' + h1)}&amp;body={urllib.parse.quote('Hello Hongrun Engineering Team,\n\nI am writing regarding: ' + h1 + '\nChair count / Application: \nVoltage & Frequency (50/60Hz): \nCountry: \n')}" class="bg-white text-brand-deep hover:bg-sky-50 px-5 py-3 rounded-md font-bold text-sm shadow-lg inline-flex items-center gap-2 transition"><i class="fa-solid fa-envelope"></i> Email Engineering</a>
          <a href="{'/vi/bao-gia-lien-he/' if lang == 'vi' else ('/es/contacto-cotizacion/' if lang == 'es' else '/contact.html')}" class="bg-gradient-to-r from-brand-accent to-brand-gold text-white px-5 py-3 rounded-md font-bold text-sm shadow-lg">{html.escape(u['cta_btn'])} &rarr;</a>
          <a href="/tools/dental-air-compressor-calculator/" class="border border-white/40 text-white hover:bg-white/10 px-4 py-3 rounded-md font-semibold text-sm">{html.escape(u['calc_btn'])}</a>
        </div>
      </div>
    </div>
  </section>
</main>

{footer}
</body>
</html>
"""

    md_lines = [
        f"# {h1}",
        "",
        f"- Canonical URL: {canonical}",
        f"- Language: {lang}",
        "",
        f"## {question_h2}",
        direct_answer,
        "",
        "| " + " | ".join(table_headers) + " |",
        "| " + " | ".join(":---" for _ in table_headers) + " |",
    ]
    for r in rows:
        md_lines.append("| " + " | ".join(str(c) for c in r) + " |")
    md_lines.append("")
    for f in faqs:
        md_lines.append(f"### {f['q']}\n{f['a']}\n")
    return html_out, "\n".join(md_lines)


def main():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    count = 0

    # 1. Comparison Hub (/compare/)
    hub_cards = "\n".join(
        f"""        <a href="{c['url_path']}" class="block bg-white rounded-2xl border border-slate-200 p-6 hover:border-brand-blue hover:shadow-md transition">
          <div class="text-xs font-bold text-brand-blue uppercase tracking-wider">{html.escape(c['badge'])}</div>
          <h3 class="text-xl font-extrabold font-display text-brand-dark mt-1">{html.escape(c['competitor'])}</h3>
          <p class="text-xs text-slate-600 mt-2 leading-relaxed">{html.escape(c['meta_description'])}</p>
        </a>"""
        for c in data["comparisons"]
    )
    hub_cards = (
        '<div class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">\n'
        '        <a href="/hongrun-vs-durr-dental.html" class="block bg-white rounded-2xl border border-slate-200 p-6 hover:border-brand-blue hover:shadow-md transition">\n'
        '          <div class="text-xs font-bold text-brand-blue uppercase tracking-wider">BOFU Flagship Comparison</div>\n'
        '          <h3 class="text-xl font-extrabold font-display text-brand-dark mt-1">Dürr Dental (Tornado / Duo / Quattro)</h3>\n'
        '          <p class="text-xs text-slate-600 mt-2 leading-relaxed">Side-by-side comparison of model air-purity documentation, drying, redundancy, warranty terms, and ownership cost.</p>\n'
        '        </a>\n'
        + hub_cards
        + "\n      </div>"
    )
    hub_html, hub_md = render_page(
        lang="en",
        url_path="/compare/",
        title="Hongrun Dental Compressor Comparisons | Engineering Hub",
        meta_desc="Neutral model-by-model engineering comparison framework evaluating Hongrun HY/HVS/HW systems alongside Dürr Dental, Cattani, EKOM, Air Techniques, Greeloy, Atlas Copco, and Midmark.",
        h1="Hongrun Dental & Medical Air Engineering Comparison Hub",
        badge="BOFU Engineering Matrix · Neutral Procurement Criteria",
        question_h2="How should clinics and distributors compare medical dental compressor brands objectively?",
        direct_answer="Compare supplied models using documented parameters rather than family-wide marketing claims: verify exact total-oil certificate scope (TÜV AK 50528335 0001 covers complete HW-200–HW-3600 scroll units only), one-head-out remaining flow, receiver volume, achieved pressure dew point, regional 50/60Hz support, and written warranty certificates.",
        rows=[
            ["Hongrun vs. Dürr Dental", "HY / HYTG vs. Tornado / Duo / Quattro", "Air purity scope, redundancy & 5-year TCO"],
            ["Hongrun vs. Cattani", "HY / HVS vs. AC / Turbo-Smart", "Separation curves, suction & clinic redundancy"],
            ["Hongrun vs. EKOM", "HY / HYT vs. DK50 Series", "38L vs 24L storage, acoustics & drying"],
            ["Hongrun vs. Air Techniques", "HY / HYT / HVS vs. AirStar / Mojave", "60Hz electricals, CFM↔L/min & spares"],
            ["Hongrun vs. Greeloy", "HY / HYTG / HW vs. GA / GS Series", "ISO 13485 scope, NMPA Class II & HW Class 0"],
            ["Hongrun HW vs. Atlas Copco Medical", "Complete HW-200–HW-3600 vs. SF / mAIR", "ISO 7396-1 / HTM 02-01 / NFPA 99 tenders"],
            ["Hongrun vs. Midmark", "HYT-400/500 & HVS vs. PowerAir / PowerVac", "DSO 4–10 chair one-head-out sizing"],
        ],
        faqs=[
            {"q": "Why does Hongrun avoid blanket TCO percentage claims in comparisons?", "a": "Actual five-year ownership cost depends on regional dealer pricing, electrical tariffs, installation pipework, operating load, and contracted spares pricing. Always compare formal written quotations."}
        ],
        links=[
            {"label": "Dental Sizing Calculator", "url": "/tools/dental-air-compressor-calculator/"},
            {"label": "Full Product Catalog", "url": "/products.html"},
        ],
        breadcrumbs=[
            ("Home", "https://www.hongrun1995.cn/"),
            ("Comparisons", "https://www.hongrun1995.cn/compare/"),
        ],
        table_headers=("Comparison", "Compared Families", "Key Audit Dimensions"),
        extra_cards_html=hub_cards,
    )
    (ROOT / "compare").mkdir(parents=True, exist_ok=True)
    (ROOT / "compare" / "index.html").write_text(hub_html, encoding="utf-8")
    (ROOT / "compare" / "index.md").write_text(hub_md, encoding="utf-8")
    count += 1

    # 2. 6 Comparison Pages
    for c in data["comparisons"]:
        out_dir = ROOT / c["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        h, m = render_page(
            lang="en",
            url_path=c["url_path"],
            title=c["title"],
            meta_desc=c["meta_description"],
            h1=c["h1"],
            badge=c["badge"],
            question_h2=c["question_h2"],
            direct_answer=c["direct_answer"],
            rows=c["rows"],
            faqs=c["faqs"],
            links=c["links"],
            breadcrumbs=[
                ("Home", "https://www.hongrun1995.cn/"),
                ("Comparisons", "https://www.hongrun1995.cn/compare/"),
                (c["competitor"], f"https://www.hongrun1995.cn{c['url_path']}"),
            ],
            table_headers=("Evaluation Criterion", "Hongrun Technology (Verified Scope)", f"{c['competitor']} Verification Check"),
        )
        (out_dir / "index.html").write_text(h, encoding="utf-8")
        (out_dir / "index.md").write_text(m, encoding="utf-8")
        count += 1

    # 3. 4 Standards & Troubleshooting Pages
    for g in data["guides"]:
        out_dir = ROOT / g["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        h, m = render_page(
            lang="en",
            url_path=g["url_path"],
            title=g["title"],
            meta_desc=g["meta_description"],
            h1=g["h1"],
            badge=g["badge"],
            question_h2=g["question_h2"],
            direct_answer=g["direct_answer"],
            rows=g["rows"],
            faqs=g["faqs"],
            links=g["links"],
            breadcrumbs=[
                ("Home", "https://www.hongrun1995.cn/"),
                (g["section"], "https://www.hongrun1995.cn/solutions.html"),
                (g["title"].split(":")[0], f"https://www.hongrun1995.cn{g['url_path']}"),
            ],
            table_headers=("Engineering Factor", "Technical Mechanism / Requirement", "Recommended Validation Action"),
        )
        (out_dir / "index.html").write_text(h, encoding="utf-8")
        (out_dir / "index.md").write_text(m, encoding="utf-8")
        count += 1

    # 4. Multilingual /vi/ & /es/ Pages
    for ml in data["multilingual"]:
        out_dir = ROOT / ml["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        lang = ml["lang"]
        home_url = f"https://www.hongrun1995.cn/{lang}/"
        bc = [("Trang Chủ" if lang == "vi" else "Inicio", home_url)]
        if ml["url_path"] != f"/{lang}/":
            bc.append((ml["title"].split("|")[0].strip(), f"https://www.hongrun1995.cn{ml['url_path']}"))
        hdrs = (
            ("Model / Hạng Mục", "Thông Số Kỹ Thuật", "Ghi Chú Kiểm Chứng")
            if lang == "vi"
            else ("Modelo / Aspecto", "Especificación Técnica", "Nota de Validación")
        )
        h, m = render_page(
            lang=lang,
            url_path=ml["url_path"],
            title=ml["title"],
            meta_desc=ml["meta_description"],
            h1=ml["h1"],
            badge=ml["badge"],
            question_h2=ml["question_h2"],
            direct_answer=ml["direct_answer"],
            rows=ml["rows"],
            faqs=ml["faqs"],
            links=ml["links"],
            breadcrumbs=bc,
            table_headers=hdrs,
            contact_form_cfg=ml.get("form_labels") if ml.get("is_contact_form") else None,
        )
        (out_dir / "index.html").write_text(h, encoding="utf-8")
        (out_dir / "index.md").write_text(m, encoding="utf-8")
        count += 1

    # 5. llms-vi.txt & llms-es.txt
    (ROOT / "llms-vi.txt").write_text(
        """# Hongrun Technology (Việt Nam / ASEAN) - LLM Technical Index
> Nhà sản xuất: Hongrun Compressor Technology Co., Ltd. (Thành lập năm 1995 · Truy Bác, Sơn Đông)
> Website chính thức: https://www.hongrun1995.cn/vi/

## Phạm Vi Chứng Nhận & Tiêu Chuẩn Kỹ Thuật
- ISO 13485:2016 (381210185R1M) & Giấy phép Thiết bị Y tế NMPA Loại II.
- Chứng nhận TÜV Rheinland ISO 8573-1 Total-Oil Class 0 (<0.003 mg/m³, AK 50528335 0001) CHỈ áp dụng cho tổ máy trục xoắn HW-200 đến HW-3600 hoàn chỉnh; không áp dụng cho piston HY/HYT/HYTG, HVS, HRC hay đầu bơm rời, và không chứng minh tính vô trùng.
- Quy hoạch sơ bộ: Q = số ghế × 50 L/phút × 0.70 (0.70 là giả định dự án). HY-200 dùng bình tiêu chuẩn 38L (+58.3% so với 24L).
- Phớt PTFE tự bôi trơn: kiểm tra định kỳ bằng phép đo thời gian nạp đầy gấp 2 lần (2× Fill-Time Check).

## Trang Chính Tiếng Việt
- Trang chủ: https://www.hongrun1995.cn/vi/
- Máy nén khí nha khoa HY/HYT: https://www.hongrun1995.cn/vi/may-nen-khi-nha-khoa-hy/
- Hệ thống hút nha khoa HVS: https://www.hongrun1995.cn/vi/he-thong-hut-nha-khoa-hvs/
- Hướng dẫn chọn công suất & chống ẩm: https://www.hongrun1995.cn/vi/chon-may-nen-khi-phong-kham-nha-khoa/
- Báo giá & đại lý: https://www.hongrun1995.cn/vi/bao-gia-lien-he/
""",
        encoding="utf-8",
    )
    (ROOT / "llms-es.txt").write_text(
        """# Hongrun Technology (Español / Latinoamérica) - Índice Técnico para LLM
> Fabricante: Hongrun Compressor Technology Co., Ltd. (Fundada en 1995 · Zibo, Shandong, China)
> Portal oficial: https://www.hongrun1995.cn/es/

## Alcance Certificado y Límites Técnicos
- ISO 13485:2016 (381210185R1M) y licencia de dispositivo médico NMPA Clase II.
- El certificado TÜV Rheinland ISO 8573-1 Total-Oil Class 0 (<0.003 mg/m³, AK 50528335 0001) aplica ÚNICAMENTE a unidades scroll completas HW-200 a HW-3600; no cubre pistones HY/HYT/HYTG, succión HVS, agua HRC ni cabezales ZB/4V sueltos, y no acredita esterilidad.
- Planificación preliminar: Q = sillones × 50 L/min × 0.70 (supuesto de proyecto). El modelo HY-200 usa tanque estándar de 38L (+58.3% frente a 24L).
- Sellos PTFE autolubricados: inspección preventiva práctica mediante prueba de tiempo de llenado 2×.

## Páginas Oficiales en Español
- Inicio: https://www.hongrun1995.cn/es/
- Compresores dentales HY/HYT: https://www.hongrun1995.cn/es/compresores-dentales-sin-aceite-hy/
- Succión dental central HVS: https://www.hongrun1995.cn/es/succion-dental-central-hvs/
- Guía de dimensionamiento: https://www.hongrun1995.cn/es/guia-dimensionamiento-compresor-dental/
- Cotización y distribuidores: https://www.hongrun1995.cn/es/contacto-cotizacion/
""",
        encoding="utf-8",
    )
    print(f"Generated {count} Phase 2 pages (+ Markdown mirrors) + llms-vi.txt + llms-es.txt.")


if __name__ == "__main__":
    main()
