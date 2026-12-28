/**
 * Hongrun Technology — Universal Mobile Navigation Engine
 * Zero-dependency, accessible, mobile-first navigation drawer with SEO fallback and auto-mount
 */
(function() {
  // Inject robust CSS fallback for drawer transitions
  if (!document.getElementById("mobile-nav-style")) {
    const style = document.createElement("style");
    style.id = "mobile-nav-style";
    style.textContent = `
      #mobile-drawer.hidden { display: none !important; }
      #mobile-drawer:not(.hidden) { display: block !important; }
      #mobile-drawer { z-index: 9995 !important; }
      #mobile-drawer-panel { width: 85% !important; max-width: 24rem; overflow-y: auto; }
      #mobile-drawer-panel.translate-x-full { transform: translateX(100%) !important; }
      #mobile-drawer-panel.translate-x-0 { transform: translateX(0) !important; }
      @media (min-width: 768px) { #mobile-menu-btn { display: none !important; } }
      #floating-whatsapp-btn {
        position: fixed !important;
        bottom: 20px !important;
        right: 20px !important;
        z-index: 9980 !important;
        width: 56px !important;
        height: 56px !important;
        border-radius: 9999px !important;
        background-color: #25D366 !important;
        color: #ffffff !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: 0 12px 28px rgba(37, 211, 102, 0.35) !important;
        transition: transform 0.25s ease, background-color 0.25s ease;
      }
      @media (min-width: 640px) {
        #floating-whatsapp-btn { bottom: 24px !important; right: 24px !important; }
      }
      #floating-whatsapp-btn:hover {
        background-color: #20ba59 !important;
        transform: scale(1.08);
      }
      #floating-whatsapp-btn .hr-wa-ping-wrap {
        position: absolute;
        top: -2px;
        right: -2px;
        width: 14px;
        height: 14px;
        display: flex;
      }
      #floating-whatsapp-btn .hr-wa-ping-dot {
        width: 14px;
        height: 14px;
        border-radius: 9999px;
        background-color: #6ee7b7;
      }
      #floating-whatsapp-btn .hr-wa-tooltip {
        display: none;
        position: absolute;
        right: 68px;
        background-color: #0f172a;
        color: #ffffff;
        font-size: 12px;
        font-weight: 600;
        padding: 6px 12px;
        border-radius: 8px;
        white-space: nowrap;
        box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        pointer-events: none;
      }
      @media (min-width: 768px) {
        #floating-whatsapp-btn:hover .hr-wa-tooltip { display: block; }
      }
    `;
    document.head.appendChild(style);
  }

  const DRAWER_HTML = `
<div id="mobile-drawer" class="fixed inset-0 z-[100] hidden transition-opacity duration-300" aria-modal="true" role="dialog">
  <div id="mobile-drawer-backdrop" class="fixed inset-0 bg-slate-900/60 backdrop-blur-sm"></div>
  <div class="fixed top-0 right-0 bottom-0 w-[85%] max-w-sm bg-white shadow-2xl z-10 flex flex-col justify-between overflow-y-auto transform translate-x-full transition-transform duration-300 ease-in-out" id="mobile-drawer-panel">
    <div>
      <div class="p-4 flex items-center justify-between border-b border-slate-200 bg-slate-100">
        <a href="/" class="flex items-center gap-2">
          <img src="/assets/images/logo_transparent.webp" alt="Hongrun Technology" width="640" height="139" loading="lazy" class="h-10 w-auto object-contain">
        </a>
        <button id="mobile-drawer-close" type="button" class="p-2 text-slate-500 hover:text-slate-900 hover:bg-slate-200 rounded-lg transition" aria-label="Close Mobile Menu">
          <i class="fa-solid fa-xmark text-xl"></i>
        </button>
      </div>
      <nav class="p-4 space-y-1 text-sm font-medium text-slate-700 font-display">
        <a href="/" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">
          <i class="fa-solid fa-house text-slate-400 w-5"></i> Home
        </a>
        <a href="/about.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">
          <i class="fa-solid fa-building text-slate-400 w-5"></i> About Us (30 Years)
        </a>
        <div class="pt-1">
          <div class="flex items-center justify-between px-3 py-2 text-xs font-bold text-slate-400 uppercase tracking-wider">
            <span>Products</span>
            <a href="/products.html" class="text-brand-blue text-[11px] font-semibold hover:underline">All Products &rarr;</a>
          </div>
          <div class="space-y-1 pl-2 border-l-2 border-slate-200 ml-3">
            <a href="/products-hy.html" class="block px-3 py-1.5 text-xs text-slate-600 hover:text-brand-blue hover:bg-slate-50 rounded">HY Dental Compressors (1–10 Chairs)</a>
            <a href="/products-hospital.html" class="block px-3 py-1.5 text-xs text-slate-600 hover:text-brand-blue hover:bg-slate-50 rounded">HW Hospital Scroll Systems</a>
            <a href="/products-hvs.html" class="block px-3 py-1.5 text-xs text-slate-600 hover:text-brand-blue hover:bg-slate-50 rounded">HVS Dental Suction Plants</a>
            <a href="/products-cleanair.html" class="block px-3 py-1.5 text-xs text-slate-600 hover:text-brand-blue hover:bg-slate-50 rounded">HYG/HVTG Clean Air (Model-Specific Dew Point)</a>
            <a href="/products-water.html" class="block px-3 py-1.5 text-xs text-slate-600 hover:text-brand-blue hover:bg-slate-50 rounded">HRC Pure Water &amp; Disinfection</a>
            <a href="/products-core.html" class="block px-3 py-1.5 text-xs text-slate-600 hover:text-brand-blue hover:bg-slate-50 rounded">Core Pump Heads &amp; Spares</a>
          </div>
        </div>
        <a href="/solutions.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition mt-1">
          <i class="fa-solid fa-diagram-project text-slate-400 w-5"></i> Solutions &amp; Sizing
        </a>
        <a href="/news.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">
          <i class="fa-solid fa-newspaper text-slate-400 w-5"></i> News &amp; Whitepapers
        </a>
        <a href="/oem-partner.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">
          <i class="fa-solid fa-handshake text-slate-400 w-5"></i> OEM/ODM Cooperation
        </a>
        <a href="/warranty-policy.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">
          <i class="fa-solid fa-shield-halved text-slate-400 w-5"></i> Warranty Policy
        </a>
        <a href="/hongrun-vs-durr-dental.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg hover:bg-slate-100 hover:text-brand-blue transition">
          <i class="fa-solid fa-scale-balanced text-slate-400 w-5"></i> Hongrun vs. Dürr Dental
        </a>
        <a href="/contact.html" class="flex items-center gap-3 px-3 py-2.5 rounded-lg bg-brand-blue/10 text-brand-blue font-bold transition mt-2">
          <i class="fa-solid fa-file-invoice text-brand-blue w-5"></i> Request a Quote
        </a>
      </nav>
    </div>
    <div class="p-4 border-t border-slate-200 bg-slate-50 space-y-2.5">
      <a href="https://wa.me/8613964416725" target="_blank" rel="noopener noreferrer" class="w-full flex items-center justify-center gap-2 bg-emerald-600 hover:bg-emerald-700 text-white py-2.5 px-4 rounded-lg text-xs font-bold transition shadow-sm">
        <i class="fa-brands fa-whatsapp text-sm"></i> WhatsApp: +86-13964416725
      </a>
      <div>
        <p class="text-[10px] text-slate-400 uppercase tracking-wider mb-1 text-center">Business Inquiry</p>
        <a href="mailto:martinchen@hongrun1995.cn" class="w-full flex items-center justify-center gap-2 border border-slate-300 hover:bg-white text-slate-700 py-2 px-4 rounded-lg text-xs font-medium transition">
          <i class="fa-solid fa-envelope text-slate-400"></i> martinchen@hongrun1995.cn
        </a>
      </div>
      <div class="pt-2 mt-2 border-t border-slate-200 text-center">
        <p class="text-[10px] text-slate-400 uppercase tracking-wider mb-1">General Inquiry</p>
        <a href="mailto:info@hongrun1995.cn" class="text-[11px] text-slate-500 hover:text-brand-blue transition">info@hongrun1995.cn</a>
      </div>
    </div>
  </div>
</div>`;

  function initMobileNav() {
    let drawer = document.getElementById("mobile-drawer");
    if (!drawer) {
      const wrapper = document.createElement("div");
      wrapper.innerHTML = DRAWER_HTML.trim();
      drawer = wrapper.firstElementChild;
      document.body.appendChild(drawer);
    }

    let btn = document.getElementById("mobile-menu-btn");
    if (!btn) {
      const headerOrNav = document.querySelector("nav .max-w-7xl, header .max-w-7xl, nav div.flex, header div.flex");
      if (headerOrNav) {
        btn = document.createElement("button");
        btn.id = "mobile-menu-btn";
        btn.type = "button";
        btn.className = "md:hidden p-2.5 rounded-lg text-slate-700 hover:text-brand-blue hover:bg-slate-300/40 focus:outline-none transition";
        btn.setAttribute("aria-label", "Open Mobile Menu");
        btn.setAttribute("aria-expanded", "false");
        btn.setAttribute("aria-controls", "mobile-drawer");
        btn.innerHTML = '<i id="mobile-menu-icon" class="fa-solid fa-bars text-xl"></i>';
        headerOrNav.appendChild(btn);
      }
    }

    const panel = document.getElementById("mobile-drawer-panel");
    const backdrop = document.getElementById("mobile-drawer-backdrop");
    const closeBtn = document.getElementById("mobile-drawer-close");

    if (!btn || !drawer || !panel) return;

    function openDrawer() {
      drawer.classList.remove("hidden");
      btn.setAttribute("aria-expanded", "true");
      document.body.classList.add("overflow-hidden");
      requestAnimationFrame(() => {
        panel.classList.remove("translate-x-full");
        panel.classList.add("translate-x-0");
      });
    }

    function closeDrawer() {
      panel.classList.remove("translate-x-0");
      panel.classList.add("translate-x-full");
      btn.setAttribute("aria-expanded", "false");
      document.body.classList.remove("overflow-hidden");
      setTimeout(() => {
        drawer.classList.add("hidden");
      }, 300);
    }

    btn.addEventListener("click", function(e) {
      e.stopPropagation();
      const isExpanded = btn.getAttribute("aria-expanded") === "true";
      if (isExpanded) {
        closeDrawer();
      } else {
        openDrawer();
      }
    });

    if (closeBtn) closeBtn.addEventListener("click", closeDrawer);
    if (backdrop) backdrop.addEventListener("click", closeDrawer);

    document.addEventListener("keydown", function(e) {
      if (e.key === "Escape" && !drawer.classList.contains("hidden")) {
        closeDrawer();
      }
    });

    drawer.querySelectorAll("a").forEach(link => {
      link.addEventListener("click", () => {
        closeDrawer();
      });
    });
  }

  function initFloatingWhatsApp() {
    if (document.getElementById("floating-whatsapp-btn")) return;
    const btn = document.createElement("a");
    btn.id = "floating-whatsapp-btn";
    btn.href = "https://wa.me/8613964416725";
    btn.target = "_blank";
    btn.rel = "noopener noreferrer";
    btn.setAttribute("aria-label", "Direct WhatsApp Chat with Hongrun Application Engineers (+86 13964416725)");
    btn.className = "fixed z-40 rounded-full flex items-center justify-center text-white";
    btn.innerHTML = `
      <span class="hr-wa-ping-wrap">
        <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-300 opacity-75"></span>
        <span class="hr-wa-ping-dot relative inline-flex"></span>
      </span>
      <i class="fa-brands fa-whatsapp text-3xl"></i>
      <span class="sr-only">Direct WhatsApp Chat</span>
      <span class="hr-wa-tooltip">
        Chat with Engineering &middot; +86-13964416725
      </span>
    `;
    document.body.appendChild(btn);
  }

  /* ---------------- Site-wide WhatsApp, Email & Form Lead Attribution ----------------
     Automatically pre-fills Site, Category, Page Title, normalized URL, and external
     Referrer into all WhatsApp (+86-13964416725), info@/martinchen@ mailto links, and
     inquiry forms so the team immediately knows where every inquiry originated. */
  function getLeadContext() {
    const rawLang = (document.documentElement.lang || "").toLowerCase();
    const path = (window.location.pathname || "/").toLowerCase();
    const lang = rawLang.indexOf("vi") === 0 || path.indexOf("/vi/") === 0
      ? "vi"
      : (rawLang.indexOf("zh") === 0 ? "zh" : "en");

    let catEn = "Hongrun Official Website";
    let catVi = "Website Chính Thức Hongrun";
    let catZh = "宏润科技官网";

    if (
      path.indexOf("/compare") !== -1 ||
      path.indexOf("-vs-") !== -1 ||
      path.indexOf("cattani") !== -1 ||
      path.indexOf("durr") !== -1 ||
      path.indexOf("atlas-copco") !== -1 ||
      path.indexOf("f-dgsi") !== -1 ||
      path.indexOf("peak-scientific") !== -1
    ) {
      catEn = "Global Benchmark / Technical Case";
      catVi = "So Sánh Chuẩn Quốc Tế / Hồ Sơ Kỹ Thuật";
      catZh = "国际标杆对比 / 技术案例";
    } else if (
      path.indexOf("/articles/") !== -1 ||
      path.indexOf("/blog") !== -1 ||
      path.indexOf("/news") !== -1 ||
      path.indexOf("/standards/") !== -1 ||
      path.indexOf("/troubleshooting/") !== -1
    ) {
      catEn = "Technical Whitepaper / Article";
      catVi = "Tài Liệu Kỹ Thuật / Bài Viết";
      catZh = "技术白皮书 / 专栏文章";
    } else if (
      /(^|[\/\-])hvs([\/\-]|\.|$)/.test(path) ||
      path.indexOf("suction") !== -1 ||
      path.indexOf("succion") !== -1 ||
      path.indexOf("aspiration") !== -1 ||
      path.indexOf("aspiraciya") !== -1 ||
      path.indexOf("shafat") !== -1 ||
      /(^|[\/\-])hut([\/\-]|\.|$)/.test(path)
    ) {
      catEn = "Dental Suction System (HVS)";
      catVi = "Hệ Thống Hút Nha Khoa Trung Tâm (HVS)";
      catZh = "HVS 负压抽吸系统";
    } else if (
      /(^|[\/\-])(hy|hyt|hytg)([\/\-]|\.|$)/.test(path) ||
      path.indexOf("compressor") !== -1 ||
      path.indexOf("compresor") !== -1 ||
      path.indexOf("compresseur") !== -1 ||
      path.indexOf("kompressor") !== -1 ||
      path.indexOf("may-nen-khi") !== -1 ||
      path.indexOf("daghit") !== -1 ||
      path.indexOf("dawaghit") !== -1
    ) {
      catEn = "Oil-Free Dental Air Compressor (HY/HYT)";
      catVi = "Máy Nén Khí Nha Khoa Không Dầu (HY/HYT)";
      catZh = "HY/HYT 无油牙科空压机";
    } else if (
      path.indexOf("/about") !== -1 ||
      path.indexOf("/contact") !== -1 ||
      path.indexOf("/class0") !== -1 ||
      path.indexOf("/warranty") !== -1 ||
      path.indexOf("/privacy") !== -1 ||
      path.indexOf("/oem-") !== -1 ||
      path.indexOf("bao-gia-lien-he") !== -1 ||
      path.indexOf("contacto-cotizacion") !== -1 ||
      path.indexOf("demande-devis-contact") !== -1 ||
      path.indexOf("talab-ard-siar-tawasul") !== -1 ||
      path.indexOf("zapros-ceny-kontakty") !== -1
    ) {
      catEn = "Company & Compliance";
      catVi = "Doanh Nghiệp & Chứng Nhận";
      catZh = "企业实力与合规认证";
    }

    let refHost = "";
    try {
      if (document.referrer) {
        const rHost = new URL(document.referrer).hostname.replace(/^www\./, "").toLowerCase();
        if (rHost && rHost.indexOf("hongrun1995.cn") === -1) {
          refHost = rHost;
          sessionStorage.setItem("hr_first_ref", rHost);
        }
      }
      if (!refHost) {
        refHost = sessionStorage.getItem("hr_first_ref") || "";
      }
    } catch (e) {}

    let title = (document.title || "Hongrun Technology").replace(/\s+/g, " ").trim();
    if (title.length > 90) title = title.slice(0, 87) + "...";

    const cleanPath = window.location.pathname || "/";
    const url = "https://www.hongrun1995.cn" + cleanPath;
    const category = lang === "vi" ? catVi : (lang === "zh" ? catZh : catEn);

    return {
      lang: lang,
      category: category,
      categoryEn: catEn,
      title: title,
      url: url,
      ref: refHost
    };
  }

  function initLeadAttributionLinks() {
    const ctx = getLeadContext();

    let waMsg;
    let mailSubject;
    let mailBody;

    if (ctx.lang === "vi") {
      waMsg =
        "Xin chào Hongrun Tech, tôi liên hệ từ [hongrun1995.cn | " + ctx.category + "]\n" +
        "Trang: " + ctx.title + "\n" +
        "Liên kết: " + ctx.url +
        (ctx.ref ? "\nNguồn: " + ctx.ref : "") +
        "\nTôi muốn hỏi thêm về: ";
      mailSubject = "[hongrun1995.cn | " + ctx.category + "] " + ctx.title;
      mailBody =
        "Xin chào đội ngũ Hongrun Tech,\n\n" +
        "[Website] Hongrun Tech (hongrun1995.cn)\n" +
        "[Danh mục] " + ctx.category + "\n" +
        "[Trang] " + ctx.title + "\n" +
        "[Liên kết] " + ctx.url +
        (ctx.ref ? "\n[Nguồn] " + ctx.ref : "") +
        "\n\nNội dung cần tư vấn:\n";
    } else if (ctx.lang === "zh") {
      waMsg =
        "您好宏润科技，我来自 [hongrun1995.cn | " + ctx.category + "]\n" +
        "页面：" + ctx.title + "\n" +
        "链接：" + ctx.url +
        (ctx.ref ? "\n来源：" + ctx.ref : "") +
        "\n我想咨询：";
      mailSubject = "[hongrun1995.cn | " + ctx.category + "] " + ctx.title;
      mailBody =
        "您好宏润科技团队，\n\n" +
        "【站点】宏润科技 (hongrun1995.cn)\n" +
        "【栏目】" + ctx.category + "\n" +
        "【页面】" + ctx.title + "\n" +
        "【链接】" + ctx.url +
        (ctx.ref ? "\n【来源】" + ctx.ref : "") +
        "\n\n我想咨询的具体需求：\n";
    } else {
      waMsg =
        "Hi Hongrun Tech, reaching out from [hongrun1995.cn | " + ctx.category + "]\n" +
        "Page: " + ctx.title + "\n" +
        "URL: " + ctx.url +
        (ctx.ref ? "\nRef: " + ctx.ref : "") +
        "\nI would like to inquire about: ";
      mailSubject = "[hongrun1995.cn | " + ctx.category + "] " + ctx.title;
      mailBody =
        "Hi Hongrun Tech Team,\n\n" +
        "[Site] Hongrun Tech (hongrun1995.cn)\n" +
        "[Category] " + ctx.category + "\n" +
        "[Page] " + ctx.title + "\n" +
        "[URL] " + ctx.url +
        (ctx.ref ? "\n[Ref] " + ctx.ref : "") +
        "\n\nMy inquiry:\n";
    }

    const waHref = "https://wa.me/8613964416725?text=" + encodeURIComponent(waMsg);
    document.querySelectorAll('a[href*="wa.me/8613964416725"]').forEach(function(a) {
      a.setAttribute("href", waHref);
    });

    const mailQuery = "?subject=" + encodeURIComponent(mailSubject) + "&body=" + encodeURIComponent(mailBody);
    document.querySelectorAll('a[href^="mailto:info@hongrun1995.cn"], a[href^="mailto:martinchen@hongrun1995.cn"]').forEach(function(a) {
      const cur = a.getAttribute("href") || "";
      if (!/[?&]subject=/i.test(cur)) {
        const baseAddr = cur.split("?")[0];
        a.setAttribute("href", baseAddr + mailQuery);
      }
    });

    // Sync attribution metadata into all inquiry forms (e.g. multilingual FormData RFQs)
    document.querySelectorAll("form").forEach(function(form) {
      const fields = {
        source_category: ctx.category,
        source_page: ctx.title,
        source_url: ctx.url,
        first_referrer: ctx.ref || ""
      };
      Object.keys(fields).forEach(function(name) {
        let input = form.querySelector('input[name="' + name + '"]');
        if (!input) {
          input = document.createElement("input");
          input.type = "hidden";
          input.name = name;
          form.appendChild(input);
        }
        input.value = fields[name];
      });
      if (ctx.ref) {
        const refInput = form.querySelector('input[name="referrer_host"]');
        if (refInput && (!refInput.value || refInput.value === "direct")) {
          refInput.value = ctx.ref;
        }
      }
    });
  }

  window.hrGetLeadContext = getLeadContext;

  function initGlobalEnhancements() {
    initMobileNav();
    initFloatingWhatsApp();
    initLeadAttributionLinks();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initGlobalEnhancements);
  } else {
    initGlobalEnhancements();
  }
})();
