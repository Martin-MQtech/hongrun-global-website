#!/usr/bin/env python3
"""
SSOT Static Generator for Hongrun Technology (www.hongrun1995.cn).

Reads assets/data/catalog_ssot.json and generates:
  1. 10 verified SKU pages: /products/<slug>/index.html
  2. 10 clean Markdown mirrors: /products/<slug>/index.md
  3. Machine-readable catalog API: /api/v1/catalog.json
"""

import html
import json
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SSOT_PATH = ROOT / "assets" / "data" / "catalog_ssot.json"

COMMON_NAV_DRAWER = """<a href="#main-content" class="skip-link">Skip to main content</a>

<!-- ===================== NAVBAR ===================== -->
<nav class="fixed w-full z-50 bg-gradient-to-r from-slate-200 via-slate-100 to-slate-200 border-b border-slate-400 shadow-md">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex justify-between items-center h-20">
    <a href="/"><img src="/assets/images/logo_transparent.webp" alt="Hongrun Technology — Medical Air Systems" class="h-14 w-auto object-contain" decoding="async" width="640" height="139" /></a>
    <div class="hidden md:flex space-x-8 items-center">
      <a class="text-brand-dark hover:text-brand-blue transition font-display text-base font-medium tracking-wide uppercase" href="/about.html">About</a>
      <a class="text-brand-blue font-display text-base font-semibold tracking-wide uppercase border-b-2 border-brand-blue pb-1" href="/products.html">Products</a>
      <a class="text-brand-dark hover:text-brand-blue transition font-display text-base font-medium tracking-wide uppercase" href="/solutions.html">Solutions</a>
      <a class="inline-flex items-center gap-1 text-brand-dark hover:text-brand-blue transition font-display text-base font-medium tracking-wide uppercase" href="/news.html"><i class="fa-solid fa-newspaper text-sm text-brand-blue"></i> News &amp; Insights</a>
      <a class="bg-brand-blue hover:bg-brand-deep text-white px-4 py-2 rounded-md font-semibold text-xs tracking-wider uppercase transition shadow-sm" href="/contact.html" data-cta-source="navbar">Request a Quote</a>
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
        <a href="/" class="flex items-center gap-2">
          <img src="/assets/images/logo_transparent.webp" alt="Hongrun Technology" class="h-10 w-auto object-contain" width="640" height="139">
        </a>
        <button id="mobile-drawer-close" type="button" class="p-2 text-slate-500 hover:text-slate-900 hover:bg-slate-200 rounded-lg transition" aria-label="Close Mobile Menu">
          <i class="fa-solid fa-xmark text-xl"></i>
        </button>
      </div>
      <nav class="p-4 space-y-1 text-sm font-medium text-slate-700 font-display">
        <a href="/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition"><i class="fa-solid fa-house text-slate-400 w-5"></i> Home</a>
        <a href="/about.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition"><i class="fa-solid fa-building text-slate-400 w-5"></i> About Us (30 Years)</a>
        <a href="/products.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition"><i class="fa-solid fa-cubes text-slate-400 w-5"></i> All Products</a>
        <a href="/tools/dental-air-compressor-calculator/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition"><i class="fa-solid fa-calculator text-slate-400 w-5"></i> Sizing Calculator</a>
        <a href="/hongrun-vs-durr-dental.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition"><i class="fa-solid fa-scale-balanced text-slate-400 w-5"></i> Hongrun vs. Dürr Dental</a>
        <a href="/solutions.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition"><i class="fa-solid fa-diagram-project text-slate-400 w-5"></i> Solutions &amp; Sizing</a>
        <a href="/news.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition"><i class="fa-solid fa-newspaper text-slate-400 w-5"></i> News &amp; Whitepapers</a>
        <a href="/contact.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg bg-brand-blue/10 text-brand-blue font-bold transition mt-2"><i class="fa-solid fa-file-invoice text-brand-blue w-5"></i> Request a Quote</a>
      </nav>
    </div>
    <div class="p-4 border-t border-slate-200 bg-slate-50 space-y-2.5">
      <a href="https://wa.me/8613964416725" target="_blank" rel="noopener noreferrer" class="w-full flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white py-2.5 px-4 rounded-lg text-xs font-bold transition shadow-sm"><i class="fa-brands fa-whatsapp text-sm"></i> WhatsApp</a>
      <a href="mailto:martinchen@hongrun1995.cn" class="w-full flex items-center justify-center gap-2 border border-slate-300 hover:bg-white text-slate-700 py-2 px-4 rounded-lg text-xs font-medium transition"><i class="fa-solid fa-envelope text-slate-400"></i> martinchen@hongrun1995.cn</a>
    </div>
  </div>
</div>"""

COMMON_FOOTER = """<footer class="bg-slate-900 text-slate-300 pt-16 pb-8 border-t border-slate-800">
  <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
    <div class="grid md:grid-cols-4 gap-10 mb-12">
      <div class="md:col-span-2">
        <div class="flex flex-wrap items-end gap-3 sm:gap-5 mb-4">
          <img src="/assets/images/logo_transparent.webp" alt="Hongrun Technology — International" class="h-14 w-auto object-contain brightness-0 invert opacity-95" decoding="async" loading="lazy" width="640" height="139" />
          <img src="/assets/images/banners/logo_cn_orange.webp" alt="宏润科技 — China" class="h-14 w-auto bg-white/95 rounded-lg px-2 py-1 shadow-md" decoding="async" loading="lazy" width="200" height="61" />
        </div>
        <p class="text-sm leading-relaxed max-w-sm text-slate-400">30+ years of precision engineering. TÜV Rheinland ISO 8573-1 total-oil Class 0, certificate AK 50528335 0001 / report CN21HFR2 001, applies only to complete HW-200 through HW-3600 oil-free scroll units; it does not cover HY/HYT/HYTG, HYG/HVTG, bare ZB/4V heads, HVS, HRC, competitors or incomplete OEM assemblies. Class 0 does not prove sterility or microbial control.</p>
        <div class="mt-4 text-xs text-slate-400 space-y-1.5 border-t border-slate-800/80 pt-3">
          <p><i class="fa-solid fa-location-dot text-brand-blue mr-1.5" aria-hidden="true"></i> National High-Tech Industrial Development Zone, Zibo, Shandong 255000, China</p>
          <p><i class="fa-solid fa-phone text-brand-blue mr-1.5" aria-hidden="true"></i> Hotline / WhatsApp: <a href="https://wa.me/8613964416725" class="hover:text-white transition">WhatsApp</a> &middot; Tel: +86-533-3580000</p>
          <p><i class="fa-solid fa-envelope text-brand-blue mr-1.5" aria-hidden="true"></i> Email: <a href="mailto:martinchen@hongrun1995.cn" class="hover:text-white transition">Email Engineering</a></p>
        </div>
      </div>
      <div>
        <h3 class="text-white font-display font-semibold uppercase tracking-wider mb-5 text-sm">Products</h3>
        <ul class="space-y-3 text-sm">
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/products-hy.html">Piston Oil-Free Compressors (HY)</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/products-hospital.html">Scroll Compressors &amp; Hospital (HW/HBG)</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/products-hvs.html">Dental Vacuum Systems (HVS)</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/products-cleanair.html">Clean Compressed Air Source (HYG/HVTG)</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/products-water.html">Purified Water Systems (HRC)</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/products-core.html">Core Components &amp; Spares</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition font-medium text-sky-400" href="/products.html">Full Catalog &amp; Sizing Hub &rarr;</a></li>
        </ul>
      </div>
      <div>
        <h4 class="text-white font-display font-semibold uppercase tracking-wider mb-5 text-sm">Tools &amp; Resources</h4>
        <ul class="space-y-3 text-sm">
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/tools/dental-air-compressor-calculator/">Dental Sizing Calculator</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/compare/">Brand Comparisons Hub</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/hongrun-vs-durr-dental.html">Hongrun vs. Dürr Dental</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/standards/iso-8573-1-class-0-medical-air/">ISO 8573-1 Class 0 Guide</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/troubleshooting/water-moisture-in-dental-air-lines/">Water in Air Lines Fix</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/vi/">Tiếng Việt (/vi/)</a> &middot; <a class="text-slate-400 hover:text-sky-400 transition" href="/es/">Español (/es/)</a></li>
          <li><a class="text-slate-400 hover:text-sky-400 transition" href="/contact.html">Contact Engineering Team</a></li>
        </ul>
      </div>
    </div>
    <div class="border-t border-slate-800 pt-6 pb-2 text-center space-y-2">
      <p class="text-xs text-slate-400">&copy; 2026 Hongrun Compressor Technology Co., Ltd. &middot; Zibo, Shandong, China &middot; All Rights Reserved.</p>
      <p class="text-[11px] text-slate-500 max-w-4xl mx-auto leading-relaxed">ISO 13485:2016 &middot; NMPA Class II &middot; T&Uuml;V Total-Oil Class 0 (Complete HW-200&ndash;HW-3600 Only) &middot; CE MDR EU 2017/745 Verification &middot; <a href="/about.html#certifications" class="hover:text-slate-300 underline transition">Scope &amp; Credentials</a></p>
    </div>
  </div>
</footer>
<script src="/assets/js/lightbox.js" defer></script>
<script>
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function() {
      navigator.serviceWorker.register('/sw.js').catch(function(){});
    });
  }
</script>"""


def build_faqs(prod: dict, scope: dict) -> list[dict]:
    model = prod["model"]
    if prod["category_type"] == "compressor":
        faqs = [
            {
                "q": f"What dental clinic size is the Hongrun {model} designed for?",
                "a": prod["direct_answer"],
            },
            {
                "q": f"What are the core electrical and airflow specifications of the {model}?",
                "a": f"{model} operates on {prod['voltage']} with {prod['power_kw']} kW power, {prod['pump_head']} pump configuration, {prod['air_flow_lpm']} L/min displacement up to {prod['max_pressure_mpa']} MPa, a {prod['tank_l']} receiver, {prod['weight_kg']} kg weight, and {prod['dimensions_mm']} mm footprint.",
            },
            {
                "q": f"Does the TÜV ISO 8573-1 Class 0 certificate cover the {model} piston compressor?",
                "a": f"No. {scope['tuv_class_0']} {model} uses an oil-free wobble-piston design and should be evaluated with its model-specific air-quality test documentation.",
            },
            {
                "q": f"How should clinics plan preventive maintenance for the {model}?",
                "a": scope["ptfe_policy"],
            },
        ]
    else:
        faqs = [
            {
                "q": f"What dental clinic applications is the Hongrun {model} intended for?",
                "a": prod["direct_answer"],
            },
            {
                "q": f"What are the verified electrical, power, and acoustic ratings for {model}?",
                "a": f"{model} uses {prod['pump_head']} architecture on {prod['voltage']} with {prod['power_kw']} kW motor power, {prod['noise_db']} rated acoustic level, and {prod['weight_kg']} kg weight. Final airflow and vacuum curve must be confirmed per project.",
            },
            {
                "q": f"Does {model} carry TÜV ISO 8573-1 Class 0 certification or guarantee zero infection?",
                "a": f"No. {scope['tuv_class_0']} Aerosol-control and separation performance for {model} depend on the selected configuration and installation.",
            },
            {
                "q": f"How do I size pipework and confirm {model} suitability for my dental clinic?",
                "a": "Submit your operatory count, simultaneous usage expectations, pipe run lengths, and wet/semi-dry drainage layout via our sizing calculator or engineering contact desk for model-specific curve verification.",
            },
        ]
    return faqs


def render_sku_html(prod: dict, by_slug: dict, scope: dict) -> str:
    slug = prod["slug"]
    model = prod["model"]
    canonical = f"https://www.hongrun1995.cn/products/{slug}/"
    md_url = f"https://www.hongrun1995.cn/products/{slug}/index.md"
    img_abs = f"https://www.hongrun1995.cn{prod['image']}"
    faqs = build_faqs(prod, scope)

    spec_rows = [
        ("Model Code", model),
        ("Product Series / Category", prod["category"]),
        ("Target Clinic Scale", prod["chair_capacity"]),
        ("Voltage", prod["voltage"]),
        ("Power (kW)", prod["power_kw"]),
        ("Pump Head Configuration", prod["pump_head"]),
        ("Max Pressure / Vacuum", prod["max_pressure_mpa"] + (" MPa" if prod["category_type"] == "compressor" else "")),
        ("Catalogue Air Flow (L/min)", prod["air_flow_lpm"] + (" L/min" if prod["category_type"] == "compressor" else "")),
        ("Receiver / Separation", prod["tank_l"] + (" L" if prod["tank_l"].isdigit() else "")),
        ("Acoustic Rating", prod["noise_db"]),
        ("Weight (kg)", prod["weight_kg"] + " kg"),
        ("Dimensions (mm)", prod["dimensions_mm"]),
    ]
    if prod.get("one_head_out_lpm"):
        spec_rows.insert(8, ("One-Head-Out Remaining Flow", prod["one_head_out_lpm"]))

    table_rows_html = "\n".join(
        f'              <tr class="border-b border-slate-200 even:bg-slate-50"><th scope="row" class="py-3 px-4 text-left text-xs font-bold uppercase tracking-wide text-slate-600 w-1/3">{html.escape(k)}</th><td class="py-3 px-4 text-sm font-medium text-slate-900">{html.escape(v)}</td></tr>'
        for k, v in spec_rows
    )

    faq_blocks_html = "\n".join(
        f"""        <div class="bg-white rounded-xl border border-slate-200 p-6 shadow-sm">
          <h3 class="text-base font-bold text-brand-dark">{html.escape(f['q'])}</h3>
          <p class="text-sm text-slate-600 mt-2 leading-relaxed">{html.escape(f['a'])}</p>
        </div>"""
        for f in faqs
    )

    related_cards_html = "\n".join(
        f"""          <a href="/products/{rs}/" class="block p-4 bg-white rounded-xl border border-slate-200 hover:border-brand-blue hover:shadow-md transition">
            <div class="text-xs font-bold text-brand-blue uppercase tracking-wider">{html.escape(by_slug[rs]['category'])}</div>
            <div class="text-lg font-extrabold text-brand-dark font-display mt-1">{html.escape(by_slug[rs]['model'])}</div>
            <div class="text-xs text-slate-500 mt-1">{html.escape(by_slug[rs]['chair_capacity'])} &middot; {html.escape(by_slug[rs]['power_kw'])} kW</div>
          </a>"""
        for rs in prod["related_slugs"]
        if rs in by_slug
    )

    articles_html = "\n".join(
        f'          <li><a href="{html.escape(a["url"])}" class="text-sm font-semibold text-brand-blue hover:underline">{html.escape(a["title"])} &rarr;</a></li>'
        for a in prod["related_articles"]
    )

    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "BreadcrumbList",
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": "https://www.hongrun1995.cn/"},
                    {"@type": "ListItem", "position": 2, "name": "Products", "item": "https://www.hongrun1995.cn/products.html"},
                    {"@type": "ListItem", "position": 3, "name": prod["parent_label"], "item": prod["parent_url"]},
                    {"@type": "ListItem", "position": 4, "name": model, "item": canonical},
                ],
            },
            {
                "@type": "Product",
                "@id": f"{canonical}#product",
                "name": prod["title"],
                "sku": model,
                "mpn": model,
                "alternateName": prod["aliases"],
                "image": img_abs,
                "description": prod["meta_description"],
                "category": f"Medical Devices > Dental Equipment > {prod['category']}",
                "brand": {"@type": "Brand", "name": "Hongrun Technology"},
                "manufacturer": {"@id": "https://www.hongrun1995.cn/#organization"},
                "additionalProperty": [
                    {"@type": "PropertyValue", "name": "Power", "value": f"{prod['power_kw']} kW"},
                    {"@type": "PropertyValue", "name": "Voltage", "value": prod["voltage"]},
                    {"@type": "PropertyValue", "name": "Target Chairs", "value": prod["chair_capacity"]},
                    {"@type": "PropertyValue", "name": "Pump Architecture", "value": prod["pump_head"]},
                ],
                "potentialAction": {
                    "@type": "Action",
                    "name": f"Request Quote for {model}",
                    "target": f"https://www.hongrun1995.cn/contact.html?product={model}",
                },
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

    title_tag = prod["title"]
    if len(title_tag) > 60:
        title_tag = f"Hongrun {model} | {prod['parent_label']}"

    return f"""<!DOCTYPE html>
<html lang="en" class="scroll-smooth">
<head>
  <meta charset="utf-8" />
  <meta name="yandex-verification" content="e998580dfb4c996e" />
  <meta name="msvalidate.01" content="6CB32A6B15E1111CA13C138053971828" />
  <meta name="google-site-verification" content="6jSfneuss2ZWdiFsCAH0cTCQnOGi_gYVczNariqLqo8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(title_tag)}</title>
  <meta name="description" content="{html.escape(prod['meta_description'])}" />
  <meta name="keywords" content="{html.escape(', '.join(prod['aliases']))}, {html.escape(prod['category'])}, Hongrun Technology" />
  <link rel="canonical" href="{canonical}" />
  <link rel="alternate" hreflang="en" href="{canonical}" />
  <link rel="alternate" hreflang="x-default" href="{canonical}" />
  <link rel="alternate" type="text/markdown" href="{md_url}" title="{html.escape(model)} Markdown Specification" />

  <meta property="og:site_name" content="Hongrun Technology" />
  <meta property="og:title" content="{html.escape(title_tag)}" />
  <meta property="og:description" content="{html.escape(prod['meta_description'])}" />
  <meta property="og:image" content="{img_abs}" />
  <meta property="og:url" content="{canonical}" />
  <meta property="og:type" content="product" />

  <meta name="twitter:card" content="summary_large_image" />
  <meta name="twitter:title" content="{html.escape(title_tag)}" />
  <meta name="twitter:description" content="{html.escape(prod['meta_description'])}" />
  <meta name="twitter:image" content="{img_abs}" />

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
  <!-- WebMCP AI Agent Protocol (W3C webmachinelearning/webmcp) -->
  <script src="/assets/js/webmcp-polyfill.min.js" defer></script>
  <script src="/assets/js/webmcp-tools.js" defer></script>
</head>
<body class="font-sans text-slate-800 bg-slate-50 antialiased">
{COMMON_NAV_DRAWER}

<main id="main-content" tabindex="-1" class="pt-20">
  <section class="bg-gradient-to-br from-slate-900 via-brand-deep to-brand-blue text-white py-12">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <nav aria-label="Breadcrumb" class="text-xs text-sky-200 mb-4 flex flex-wrap items-center gap-2">
        <a href="/" class="hover:text-white">Home</a><span>/</span>
        <a href="/products.html" class="hover:text-white">Products</a><span>/</span>
        <a href="{html.escape(prod['parent_url'].replace('https://www.hongrun1995.cn', ''))}" class="hover:text-white">{html.escape(prod['parent_label'])}</a><span>/</span>
        <span class="text-white font-semibold">{html.escape(model)}</span>
      </nav>
      <div class="grid lg:grid-cols-12 gap-8 items-center">
        <div class="lg:col-span-7">
          <span class="inline-block px-3 py-1 rounded-full bg-white/15 border border-white/25 text-xs font-semibold uppercase tracking-wider mb-3">{html.escape(prod['category'])}</span>
          <h1 class="text-3xl sm:text-4xl lg:text-5xl font-extrabold font-display tracking-tight">{html.escape(prod['title'])}</h1>
          <p class="mt-4 text-base text-blue-100 leading-relaxed max-w-2xl">{html.escape(prod['meta_description'])}</p>
          <div class="mt-6 flex flex-wrap gap-3">
            <a href="/contact.html?product={html.escape(model)}" class="bg-gradient-to-r from-brand-accent to-brand-gold hover:from-brand-blue hover:to-brand-deep text-white px-6 py-3 rounded-md font-bold text-sm shadow-lg transition inline-flex items-center gap-2">Request OEM / Clinic Quote <i class="fa-solid fa-arrow-right"></i></a>
            <a href="/tools/dental-air-compressor-calculator/" class="bg-white/10 hover:bg-white/20 border border-white/30 text-white px-5 py-3 rounded-md font-semibold text-sm transition inline-flex items-center gap-2"><i class="fa-solid fa-calculator"></i> Open Sizing Calculator</a>
            <a href="index.md" class="bg-slate-900/40 hover:bg-slate-900/60 border border-white/20 text-sky-200 px-4 py-3 rounded-md font-mono text-xs transition inline-flex items-center gap-1.5">LLM Markdown</a>
          </div>
        </div>
        <div class="lg:col-span-5">
          <div class="bg-white rounded-2xl p-6 shadow-2xl border border-slate-200 flex items-center justify-center">
            <img src="{html.escape(prod['image'])}" alt="Hongrun {html.escape(model)} medical dental system" class="max-h-72 w-auto object-contain cursor-zoom-in" data-zoom="true" width="800" height="800" />
          </div>
        </div>
      </div>
    </div>
  </section>

  <section class="py-12">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid lg:grid-cols-12 gap-8">
      <div class="lg:col-span-8 space-y-8">
        <div class="bg-white rounded-2xl border border-slate-200 p-6 sm:p-8 shadow-sm">
          <h2 class="text-2xl font-extrabold font-display text-brand-dark">What dental clinic size is the Hongrun {html.escape(model)} designed for?</h2>
          <p class="mt-3 text-base text-slate-700 leading-relaxed bg-sky-50/70 border-l-4 border-brand-blue p-4 rounded-r-lg">{html.escape(prod['direct_answer'])}</p>
          <p class="mt-3 text-xs text-slate-500">Model aliases &amp; common buyer search codes: <span class="font-mono text-slate-700">{html.escape(', '.join(prod['aliases']))}</span>. {html.escape(scope['sizing_assumption'])}</p>
        </div>

        <div class="bg-white rounded-2xl border border-slate-200 overflow-hidden shadow-sm">
          <div class="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
            <h2 class="text-lg font-bold font-display uppercase tracking-wide">{html.escape(model)} Verified Engineering Specifications</h2>
            <span class="text-xs text-sky-300 font-mono">SSOT Verified Data</span>
          </div>
          <div class="overflow-x-auto">
            <table class="w-full border-collapse">
              <tbody>
{table_rows_html}
              </tbody>
            </table>
          </div>
        </div>

        <div class="bg-amber-50 border border-amber-200 rounded-2xl p-6 space-y-3">
          <h2 class="text-lg font-bold font-display text-slate-900">Certification Scope &amp; Preventive Maintenance Boundaries</h2>
          <p class="text-sm text-slate-700 leading-relaxed"><strong>TÜV Class 0 Scope:</strong> {html.escape(scope['tuv_class_0'])}</p>
          <p class="text-sm text-slate-700 leading-relaxed"><strong>Sealing Components &amp; Inspection:</strong> {html.escape(scope['ptfe_policy'])}</p>
        </div>

        <div class="space-y-4">
          <h2 class="text-2xl font-extrabold font-display text-brand-dark">Engineering Q&amp;A for {html.escape(model)}</h2>
{faq_blocks_html}
        </div>
      </div>

      <aside class="lg:col-span-4 space-y-6">
        <div class="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
          <h3 class="text-base font-bold font-display uppercase tracking-wide text-brand-dark mb-3">Compare &amp; Calculate</h3>
          <p class="text-xs text-slate-600 mb-4 leading-relaxed">Verify chair demand, one-head-out reserve, and 2&times; fill-time diagnostics with our interactive engineering toolkit.</p>
          <div class="space-y-2.5">
            <a href="https://wa.me/8613964416725?text={urllib.parse.quote('Hi Hongrun Engineering, I am evaluating ' + m['name'] + '. Please share the datasheet, voltage options, and quotation.')}" target="_blank" rel="noopener noreferrer" class="w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold transition shadow-sm"><i class="fa-brands fa-whatsapp text-sm"></i> WhatsApp This Model</a>
            <a href="mailto:martinchen@hongrun1995.cn?subject={urllib.parse.quote('SKU Inquiry: ' + m['name'])}&amp;body={urllib.parse.quote('Hello Hongrun Engineering Team,\n\nI am evaluating: ' + m['name'] + '\nChair count / Application: \nVoltage & Frequency (50/60Hz): \nCountry: \n')}" class="w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-lg border border-brand-blue bg-sky-50 hover:bg-brand-blue hover:text-white text-brand-blue text-xs font-bold transition"><i class="fa-solid fa-envelope"></i> Email Engineering</a>
            <a href="/tools/dental-air-compressor-calculator/" class="w-full flex items-center justify-between px-4 py-2.5 rounded-lg bg-brand-blue text-white text-xs font-bold hover:bg-brand-deep transition"><span>Dental Sizing Calculator</span><i class="fa-solid fa-arrow-right"></i></a>
            <a href="/hongrun-vs-durr-dental.html" class="w-full flex items-center justify-between px-4 py-2.5 rounded-lg border border-slate-300 text-slate-700 text-xs font-bold hover:border-brand-blue hover:text-brand-blue transition"><span>Hongrun vs. Dürr Dental</span><i class="fa-solid fa-scale-balanced"></i></a>
            <a href="/api/v1/catalog.json" class="w-full flex items-center justify-between px-4 py-2.5 rounded-lg border border-slate-200 bg-slate-50 text-slate-600 text-xs font-mono hover:border-brand-blue transition"><span>/api/v1/catalog.json</span><i class="fa-solid fa-code"></i></a>
          </div>
        </div>

        <div class="bg-white rounded-2xl border border-slate-200 p-6 shadow-sm">
          <h3 class="text-base font-bold font-display uppercase tracking-wide text-brand-dark mb-3">Technical Whitepapers</h3>
          <ul class="space-y-2.5">
{articles_html}
          </ul>
        </div>

        <div class="space-y-3">
          <h3 class="text-base font-bold font-display uppercase tracking-wide text-brand-dark">Related Hongrun Models</h3>
{related_cards_html}
        </div>
      </aside>
    </div>
  </section>
</main>

{COMMON_FOOTER}
</body>
</html>
"""


def render_sku_markdown(prod: dict, scope: dict) -> str:
    slug = prod["slug"]
    model = prod["model"]
    canonical = f"https://www.hongrun1995.cn/products/{slug}/"
    faqs = build_faqs(prod, scope)
    lines = [
        f"# {prod['title']}",
        "",
        f"- Canonical URL: {canonical}",
        f"- Category: {prod['category']}",
        f"- Model Aliases: {', '.join(prod['aliases'])}",
        f"- Target Clinic Scale: {prod['chair_capacity']}",
        "",
        "## Direct Answer",
        prod["direct_answer"],
        "",
        "## Verified Specifications",
        "| Parameter | Value |",
        "| :--- | :--- |",
        f"| Model | {model} |",
        f"| Voltage | {prod['voltage']} |",
        f"| Power (kW) | {prod['power_kw']} |",
        f"| Pump Head | {prod['pump_head']} |",
        f"| Max Pressure / Vacuum | {prod['max_pressure_mpa']} |",
        f"| Air Flow (L/min) | {prod['air_flow_lpm']} |",
    ]
    if prod.get("one_head_out_lpm"):
        lines.append(f"| One-Head-Out Remaining Flow | {prod['one_head_out_lpm']} |")
    lines.extend([
        f"| Tank / Separation | {prod['tank_l']} |",
        f"| Noise | {prod['noise_db']} |",
        f"| Weight (kg) | {prod['weight_kg']} |",
        f"| Dimensions (mm) | {prod['dimensions_mm']} |",
        "",
        "## Compliance & Maintenance Boundaries",
        f"- TÜV Class 0 Scope: {scope['tuv_class_0']}",
        f"- PTFE Sealing Policy: {scope['ptfe_policy']}",
        f"- Sizing Assumption: {scope['sizing_assumption']}",
        "",
        "## Technical FAQ",
    ])
    for f in faqs:
        lines.append(f"### {f['q']}\n{f['a']}\n")
    return "\n".join(lines)


def main():
    ssot = json.loads(SSOT_PATH.read_text(encoding="utf-8"))
    products = ssot["products"]
    scope = ssot["compliance_scope"]
    by_slug = {p["slug"]: p for p in products}

    api_catalog = {
        "schema_version": ssot["schema_version"],
        "updated_at": ssot["updated_at"],
        "organization": ssot["organization"],
        "compliance_scope": scope,
        "tools": [
            {
                "name": "Dental Air Compressor Sizing & 2x Fill-Time Calculator",
                "url": "https://www.hongrun1995.cn/tools/dental-air-compressor-calculator/",
                "markdown_url": "https://www.hongrun1995.cn/tools/dental-air-compressor-calculator/index.md",
            }
        ],
        "products": [],
    }

    for p in products:
        out_dir = ROOT / "products" / p["slug"]
        out_dir.mkdir(parents=True, exist_ok=True)
        html_str = render_sku_html(p, by_slug, scope)
        md_str = render_sku_markdown(p, scope)
        (out_dir / "index.html").write_text(html_str, encoding="utf-8")
        (out_dir / "index.md").write_text(md_str, encoding="utf-8")

        api_entry = dict(p)
        api_entry["url"] = f"https://www.hongrun1995.cn/products/{p['slug']}/"
        api_entry["markdown_url"] = f"https://www.hongrun1995.cn/products/{p['slug']}/index.md"
        api_catalog["products"].append(api_entry)

    api_dir = ROOT / "api" / "v1"
    api_dir.mkdir(parents=True, exist_ok=True)
    (api_dir / "catalog.json").write_text(json.dumps(api_catalog, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated {len(products)} SKU HTML pages, {len(products)} Markdown mirrors, and api/v1/catalog.json.")


if __name__ == "__main__":
    main()
