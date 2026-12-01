#!/usr/bin/env python3
"""
Panawan Frozen: site builder
============================
Every HTML page in website/ is built from ONE layout (head, header, footer, phone action bar)
plus that page's content file in src/pages/. Edit the layout here once and every page updates.

    python3 src/build.py

  src/icons.svg          icon sprite (inlined on every page)
  src/pages/*.html       page content (only what goes inside <main>)
  website/styles.css     the single stylesheet used by every page
  website/script.js      menu, open/closed status, copy address, photo viewer, fade-in

All links use root paths ("/images/…", "/en/…"), so pages work at any depth on panawanfrozen.com.
Only client-confirmed facts go in here. Do not add the owner's name, IC number or photo.
"""
import hashlib, html as H, json, re
from pathlib import Path

SRC = Path(__file__).resolve().parent
OUT = SRC.parent / "website"
SITE = "https://panawanfrozen.com"
WA = "60163190181"
MAPS = "https://maps.app.goo.gl/8m6KXHT8XwysZDTY9"

# Google Tag Manager container (GA4 is configured INSIDE this container, never as a separate gtag.js).
# Empty = no tracking code is output and the privacy pages say the site uses no analytics.
GTM_ID = "GTM-MLTWR4RK"

def gtm_head():
    if not GTM_ID:
        return ""
    return ("  <!-- Google Tag Manager -->\n"
            "  <script>(function(w,d,s,l,i){w[l]=w[l]||[];w[l].push({'gtm.start':\n"
            "  new Date().getTime(),event:'gtm.js'});var f=d.getElementsByTagName(s)[0],\n"
            "  j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=\n"
            "  'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);\n"
            f"  }})(window,document,'script','dataLayer','{GTM_ID}');</script>\n"
            "  <!-- End Google Tag Manager -->\n")

def gtm_body():
    if not GTM_ID:
        return ""
    return ("  <!-- Google Tag Manager (noscript) -->\n"
            f'  <noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" '
            'height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>\n'
            "  <!-- End Google Tag Manager (noscript) -->\n\n")

# Privacy-policy wording that depends on whether analytics is installed.
ANALYTICS = {
    "ms": {"clause": ", dan tidak menggunakan alat analitik",
           "para": ('<p>Kami menggunakan Google Analytics melalui Google Tag Manager untuk memahami cara pelawat menggunakan laman web ini, '
                    'seperti halaman yang dilihat, jenis peranti dan anggaran lokasi. Ini menggunakan kuki. Maklumat ini tidak mengenal pasti anda '
                    'dan membantu kami menambah baik laman ini. Anda boleh menyekat kuki melalui tetapan pelayar atau memasang '
                    '<a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">alat tambah Google Analytics Opt-out<span class="sr-only"> (tab baru)</span></a>. '
                    'Lihat <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">dasar privasi Google<span class="sr-only"> (tab baru)</span></a>.</p>')},
    "en": {"clause": ", and uses no analytics tools",
           "para": ('<p>We use Google Analytics, through Google Tag Manager, to understand how visitors use this website, such as which pages are viewed, '
                    'the type of device and approximate location. This uses cookies. The information does not identify you and helps us improve the site. '
                    'You can block cookies in your browser settings or install the '
                    '<a href="https://tools.google.com/dlpage/gaoptout" target="_blank" rel="noopener">Google Analytics opt-out browser add-on<span class="sr-only"> (new tab)</span></a>. '
                    'See <a href="https://policies.google.com/privacy" target="_blank" rel="noopener">Google’s privacy policy<span class="sr-only"> (new tab)</span></a>.</p>')},
}

def analytics_text(content, lang):
    a = ANALYTICS[lang]
    return (content.replace("{{analytics_clause}}", "" if GTM_ID else a["clause"])
                   .replace("{{analytics_para}}", ("        " + a["para"] + "\n") if GTM_ID else ""))
ICONS = (SRC / "icons.svg").read_text().rstrip()
DRAFT = ('  <!-- DRAF / DRAFT PREVIEW: keep search engines out. REMOVE this line when launching on panawanfrozen.com -->\n'
         '  <meta name="robots" content="noindex, nofollow">\n')

# ------------------------------------------------------------------ words used by the layout
T = {
    "ms": {
        "home": "/", "skip": "Langkau ke kandungan", "main": "utama", "home_word": "Utama",
        "brand_label": "Panawan Frozen, laman utama", "open": "Buka menu", "nav_label": "Menu utama",
        "lang_label": "Pilih bahasa", "newtab": "tab baru", "crumbs": "Laluan halaman", "updated": "Dikemas kini",
        "wa_text": "Hai%20Panawan%20Frozen%2C%20saya%20ingin%20bertanya.",
        "nav": [("/#produk", "Produk"), ("/#borong", "Borong"), ("/#kedai", "Kedai Kami"), ("/tentang-kami/", "Tentang Kami")],
        "legal_label": "Maklumat syarikat",
        "legal": [("/privasi/", "Dasar Privasi"), ("/terma/", "Terma Penggunaan")],
        "tagline": "Produk frozen berbaloi untuk semua isi rumah. Runcit &amp; borong di Pekan Nabawan.",
        "f_links_label": "Pautan footer", "contact": "Hubungi kami", "phone": "Telefon", "visit": "Lawati kedai",
        "maps": "Buka di Google Maps", "hours": "Waktu operasi",
        "hours_rows": [("Isnin – Sabtu", "8:00 pagi – 7:00 malam"), ("Ahad", "Tutup")],
        "copyright": "Panawan Enterprise (No. Lesen Perniagaan: NBW/2023/992). Hak cipta terpelihara.",
        "quick": "Tindakan pantas", "call": "Telefon", "directions": "Arah", "dir_sr": "ke kedai (Google Maps, tab baru)",
    },
    "en": {
        "home": "/en/", "skip": "Skip to content", "main": "main", "home_word": "Home",
        "brand_label": "Panawan Frozen, home page", "open": "Open menu", "nav_label": "Main menu",
        "lang_label": "Choose language", "newtab": "new tab", "crumbs": "Breadcrumb", "updated": "Last updated",
        "wa_text": "Hi%20Panawan%20Frozen%2C%20I%20have%20an%20enquiry.",
        "nav": [("/en/#products", "Products"), ("/en/#wholesale", "Wholesale"), ("/en/#store", "Our Store"), ("/en/about/", "About Us")],
        "legal_label": "Company information",
        "legal": [("/en/privacy/", "Privacy Policy"), ("/en/terms/", "Terms of Use")],
        "tagline": "Good-value frozen food for every household. Retail &amp; wholesale in Pekan Nabawan.",
        "f_links_label": "Footer links", "contact": "Contact us", "phone": "Telephone", "visit": "Visit the store",
        "maps": "Open in Google Maps", "hours": "Opening hours",
        "hours_rows": [("Monday – Saturday", "8:00 am – 7:00 pm"), ("Sunday", "Closed")],
        "copyright": "Panawan Enterprise (Business Licence No. NBW/2023/992). All rights reserved.",
        "quick": "Quick actions", "call": "Call", "directions": "Directions", "dir_sr": "to the store (Google Maps, new tab)",
    },
}

CUR = ' aria-current="page"'

def icon(name):
    return f'<svg aria-hidden="true" focusable="false"><use href="#{name}"/></svg>'

LOGO = ('<img class="{cls}" src="/images/logo-400.webp" srcset="/images/logo-400.webp 1x, /images/logo-800.webp 2x" '
        'alt="Panawan Frozen – Kedai Runcit &amp; Sejuk Beku" width="400" height="133"{lazy}>')

# ------------------------------------------------------------------ layout pieces
def header(lang, path, alt):
    t = T[lang]
    links = "\n".join(
        f'        <a href="{h}"{CUR if h == path else ""}>{n}</a>' for h, n in t["nav"])
    bm, en = (path, alt) if lang == "ms" else (alt, path)
    bm_cur = ' aria-current="page"' if lang == "ms" else ""
    en_cur = ' aria-current="page"' if lang == "en" else ""
    return f"""  <header class="site-header">
    <div class="container header-inner">
      <a href="{t['home']}" class="brand" aria-label="{t['brand_label']}">
        {LOGO.format(cls="brand-logo", lazy="")}
      </a>

      <button type="button" class="nav-toggle" aria-expanded="false" aria-controls="menu" aria-label="{t['open']}">
        <span class="nav-toggle-label" aria-hidden="true">Menu</span>
        <span class="nav-toggle-icon" aria-hidden="true"><span></span><span></span><span></span></span>
      </button>

      <nav id="menu" class="site-nav" aria-label="{t['nav_label']}">
{links}
        <div class="lang-switch" role="group" aria-label="{t['lang_label']}">
          <a href="{bm}"{bm_cur} lang="ms" hreflang="ms" aria-label="Bahasa Melayu">BM</a>
          <a href="{en}"{en_cur} lang="en" hreflang="en" aria-label="English">EN</a>
        </div>
        <a class="btn btn-wa btn-sm" href="https://wa.me/{WA}?text={t['wa_text']}" target="_blank" rel="noopener">{icon('i-wa')}WhatsApp<span class="sr-only"> ({t['newtab']})</span></a>
      </nav>
    </div>
  </header>
"""

def footer(lang, path):
    t = T[lang]
    nav = "".join(f'<a href="{h}">{n}</a>' for h, n in t["nav"][:3])
    legal = "".join(f'<a href="{h}"{CUR if h == path else ""}>{n}</a>' for h, n in t["legal"])
    hours = "\n".join(f"          <div><dt>{d}</dt><dd>{h}</dd></div>" for d, h in t["hours_rows"])
    return f"""  <footer class="site-footer">
    <div class="container footer-grid">
      <div class="f-brand">
        <p class="footer-brand">{LOGO.format(cls="footer-logo", lazy=' loading="lazy"')}</p>
        <p class="f-tagline">{t['tagline']}</p>
        <nav class="f-links" aria-label="{t['f_links_label']}">{nav}</nav>
      </div>

      <div class="f-col">
        <h2 class="f-title">{t['contact']}</h2>
        <a class="f-contact" href="https://wa.me/{WA}" target="_blank" rel="noopener">
          <span class="f-ic f-ic-wa">{icon('i-wa')}</span>
          <span><small>WhatsApp</small>016-319 0181</span><span class="sr-only"> ({t['newtab']})</span>
        </a>
        <a class="f-contact" href="tel:+6087366181">
          <span class="f-ic">{icon('i-phone')}</span>
          <span><small>{t['phone']}</small>087-366181</span>
        </a>
      </div>

      <div class="f-col">
        <h2 class="f-title">{t['visit']}</h2>
        <address class="f-addr">Lot 9 &amp; 10, Block B, Ground Floor,<br>SEDCO Shophouse, Pekan Nabawan,<br>89957 Nabawan, Sabah</address>
        <a class="f-maps" href="{MAPS}" target="_blank" rel="noopener">{icon('i-pin')}{t['maps']}<span class="sr-only"> ({t['newtab']})</span></a>
      </div>

      <div class="f-col">
        <h2 class="f-title">{t['hours']}</h2>
        <dl class="f-hours">
{hours}
        </dl>
      </div>
    </div>
    <div class="container footer-bottom">
      <nav class="f-legal" aria-label="{t['legal_label']}">{legal}</nav>
      <p>© <span id="tahun">2026</span> {t['copyright']}</p>
    </div>
  </footer>

  <nav class="action-bar" aria-label="{t['quick']}">
    <a class="ab-wa" href="https://wa.me/{WA}?text={t['wa_text']}" target="_blank" rel="noopener">{icon('i-wa')}<span>WhatsApp</span><span class="sr-only"> ({t['newtab']})</span></a>
    <a href="tel:+6087366181">{icon('i-phone')}<span>{t['call']}</span><span class="sr-only"> 087-366181</span></a>
    <a href="{MAPS}" target="_blank" rel="noopener">{icon('i-pin')}<span>{t['directions']}</span><span class="sr-only"> {t['dir_sr']}</span></a>
  </nav>
"""

def page_head(lang, title, lead, updated, crumbs=True):
    t = T[lang]
    c = (f'        <ol class="crumbs" aria-label="{t["crumbs"]}"><li><a href="{t["home"]}">{t["home_word"]}</a></li>'
         f'<li aria-current="page">{title}</li></ol>\n') if crumbs else ""
    u = f'\n        <p class="page-updated">{t["updated"]}: {updated}</p>' if updated else ""
    return f"""    <section class="page-head">
      <div class="container">
{c}        <h1>{title}</h1>
        <p class="page-lead">{lead}</p>{u}
      </div>
    </section>
"""

def head(lang, p, canonical, alternates, jsonld):
    t = T[lang]
    robots = '  <meta name="robots" content="noindex">\n' if p["key"] == "404" else DRAFT
    links = ""
    if canonical:
        links = (f'  <link rel="canonical" href="{SITE}{canonical}">\n'
                 f'  <link rel="alternate" hreflang="ms" href="{SITE}{alternates["ms"]}">\n'
                 f'  <link rel="alternate" hreflang="en" href="{SITE}{alternates["en"]}">\n'
                 f'  <link rel="alternate" hreflang="x-default" href="{SITE}{alternates["ms"]}">\n\n'
                 f'  <meta property="og:type" content="website">\n'
                 f'  <meta property="og:locale" content="{"ms_MY" if lang == "ms" else "en_MY"}">\n'
                 f'  <meta property="og:title" content="{p["doc_title"]}">\n'
                 f'  <meta property="og:description" content="{p["description"]}">\n'
                 f'  <meta property="og:url" content="{SITE}{canonical}">\n'
                 f'  <meta property="og:site_name" content="Panawan Frozen">\n'
                 f'  <meta property="og:image" content="{SITE}/images/share-preview.jpg">\n'
                 f'  <meta property="og:image:width" content="1200">\n'
                 f'  <meta property="og:image:height" content="630">\n'
                 f'  <meta name="twitter:card" content="summary_large_image">\n')
    preload = ('  <link rel="preload" as="image" media="(min-width: 641px)" href="/images/hero-tote.webp" type="image/webp">\n'
               '  <link rel="preload" as="image" media="(max-width: 640px)" href="/images/hero-scene-640.webp" type="image/webp" '
               'imagesrcset="/images/hero-scene-640.webp 640w, /images/hero-scene.webp 1000w" imagesizes="100vw">\n'
               if p["key"] == "home" else "")
    ld = "".join('  <script type="application/ld+json">\n' + json.dumps(d, ensure_ascii=False, indent=2) + "\n  </script>\n" for d in jsonld)
    desc = f'  <meta name="description" content="{p["description"]}">\n' if p.get("description") else ""
    return f"""<!doctype html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
{gtm_head()}  <title>{p['doc_title']}</title>
{desc}{robots}  <meta name="theme-color" content="#12305f">
{links}
  <link rel="icon" href="/favicon-32.png" type="image/png" sizes="32x32">
  <link rel="apple-touch-icon" href="/apple-touch-icon.png">
  <link rel="preload" href="/fonts/plus-jakarta-sans-latin.woff2" as="font" type="font/woff2" crossorigin>
{preload}  <link rel="stylesheet" href="/styles.css">
{ld}</head>
"""

# ------------------------------------------------------------------ FAQ (shown on the home page)
FAQ = {
    "ms": [
        ("Apakah barang yang dijual?",
         "<p>Makanan sejuk beku (ayam, daging, makanan laut, sosej dan nugget), barang dapur harian seperti mi, sos, rempah dan makanan tin, serta biskut, minuman, susu dan keperluan bayi.</p>"),
        ("Bolehkah saya membeli secara borong?",
         "<p>Boleh. Kami membekalkan kedai runcit, restoran dan sekolah. WhatsApp senarai pesanan anda, kami sediakan pesanan, dan anda ambil di kedai.</p><p>Terma kredit tersedia untuk pelanggan borong, tertakluk kepada kelulusan.</p>"),
        ("Adakah anda menyediakan penghantaran?",
         "<p>Buat masa ini kami tidak menyediakan perkhidmatan penghantaran. Semua pesanan, termasuk pesanan borong, diambil di kedai.</p>"),
        ("Adakah kedai dibuka pada cuti umum?",
         "<p>Kami dibuka Isnin hingga Sabtu, 8:00 pagi hingga 7:00 malam, dan tutup pada hari Ahad. Waktu pada cuti umum mungkin berbeza, jadi WhatsApp kami untuk kepastian.</p>"),
        ("Apakah cara bayaran yang diterima?",
         "<p>Tunai, Boost, DuitNow dan kad debit atau kredit.</p>"),
        ("Bagaimanakah cara menghubungi kedai?",
         f'<p><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp 016-319 0181<span class="sr-only"> (tab baru)</span></a> atau telefon <a href="tel:+6087366181">087-366181</a> pada waktu operasi.</p>'),
    ],
    "en": [
        ("What do you sell?",
         "<p>Frozen food (chicken, meat, seafood, sausages and nuggets), kitchen groceries such as noodles, sauces, spices and canned food, plus biscuits, drinks, milk and baby care.</p>"),
        ("Can I buy wholesale?",
         "<p>Yes. We supply grocery shops, restaurants and schools. WhatsApp us your order list, we prepare it, and you collect it at the store.</p><p>Credit terms are available for wholesale customers, subject to approval.</p>"),
        ("Do you deliver?",
         "<p>Not at the moment. All orders, including wholesale orders, are collected at the store.</p>"),
        ("Are you open on public holidays?",
         "<p>We are open Monday to Saturday, 8:00 am to 7:00 pm, and closed on Sundays. Hours on public holidays may differ, so WhatsApp us to check.</p>"),
        ("Which payment methods do you accept?",
         "<p>Cash, Boost, DuitNow and debit or credit cards.</p>"),
        ("How do I contact the store?",
         f'<p><a href="https://wa.me/{WA}" target="_blank" rel="noopener">WhatsApp 016-319 0181<span class="sr-only"> (new tab)</span></a> or call <a href="tel:+6087366181">087-366181</a> during opening hours.</p>'),
    ],
}

def faq_section(lang):
    sid, title = ("soalan-lazim", "Soalan lazim") if lang == "ms" else ("faq", "Frequently asked questions")
    items = "\n".join(f'          <details><summary>{q}</summary><div class="faq-a">{a}</div></details>' for q, a in FAQ[lang])
    return f"""    <!-- ============ {'SOALAN LAZIM' if lang == 'ms' else 'FAQ'} ============ -->
    <section class="reveal section" id="{sid}" aria-labelledby="{sid}-tajuk">
      <div class="container">
        <h2 class="section-title" id="{sid}-tajuk">{title}</h2>
        <div class="faq">
{items}
        </div>
      </div>
    </section>
"""

def faq_ld(lang):
    def plain(s):
        s = re.sub(r'<span class="sr-only">.*?</span>', "", s)
        return re.sub(r"\s+", " ", H.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": plain(a)}} for q, a in FAQ[lang]]}

def store_ld(lang):
    return {
        "@context": "https://schema.org", "@type": "GroceryStore", "@id": f"{SITE}/#store",
        "name": "Panawan Frozen", "legalName": "Panawan Enterprise",
        "logo": f"{SITE}/images/logo-800.png", "url": f"{SITE}/" if lang == "ms" else f"{SITE}/en/",
        "image": f"{SITE}/images/peti-sejuk-beku.jpg",
        "description": ("Kedai runcit dan borong makanan sejuk beku serta barangan keperluan harian di Pekan Nabawan, Sabah." if lang == "ms"
                        else "Retail and wholesale store for frozen food and daily groceries in Pekan Nabawan, Sabah."),
        "foundingDate": "2023", "telephone": ["+60163190181", "+6087366181"],
        "address": {"@type": "PostalAddress", "streetAddress": "Lot 9 & 10, Block B, Ground Floor, SEDCO Shophouse, Pekan Nabawan",
                    "postalCode": "89957", "addressLocality": "Nabawan", "addressRegion": "Sabah", "addressCountry": "MY"},
        "geo": {"@type": "GeoCoordinates", "latitude": 5.0445256, "longitude": 116.432565},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
                                       "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
                                       "opens": "08:00", "closes": "19:00"}],
        "areaServed": ["Nabawan", "Sook", "Sapulut"],
        "paymentAccepted": "Tunai, Boost, DuitNow, Kad Debit, Kad Kredit" if lang == "ms" else "Cash, Boost, DuitNow, Debit Card, Credit Card",
        "hasMap": MAPS, "priceRange": "RM", "currenciesAccepted": "MYR",
    }

def crumb_ld(lang, title, path):
    t = T[lang]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": t["home_word"], "item": SITE + t["home"]},
        {"@type": "ListItem", "position": 2, "name": title, "item": SITE + path}]}

# ------------------------------------------------------------------ the pages
UPDATED = {"ms": "1 Disember 2026", "en": "1 December 2026"}
PAGES = [
    # key, lang, path, alternate path, <title>, description, h1 (inner pages), lead, show updated?
    dict(key="home", lang="ms", path="/", alt="/en/",
         doc_title="Panawan Frozen | Kedai Runcit &amp; Sejuk Beku, Pekan Nabawan",
         description="Kedai runcit &amp; sejuk beku di Pekan Nabawan, Sabah. Ayam, daging, makanan laut, nugget &amp; barang dapur. Runcit &amp; borong untuk Nabawan, Sook, Sapulut."),
    dict(key="home", lang="en", path="/en/", alt="/",
         doc_title="Panawan Frozen | Groceries &amp; Frozen Food, Pekan Nabawan",
         description="Grocery &amp; frozen food store in Pekan Nabawan, Sabah. Chicken, meat, seafood, nuggets &amp; daily groceries. Retail &amp; wholesale for Nabawan, Sook, Sapulut."),
    dict(key="about", lang="ms", path="/tentang-kami/", alt="/en/about/", title="Tentang Kami",
         doc_title="Tentang Kami | Panawan Frozen",
         description="Kenali Panawan Frozen, kedai runcit &amp; sejuk beku di Pekan Nabawan, Sabah, sejak 2023.",
         h1="Tentang Panawan Frozen", lead="Kedai runcit dan sejuk beku di Pekan Nabawan, melayani Nabawan, Sook dan Sapulut sejak 2023."),
    dict(key="about", lang="en", path="/en/about/", alt="/tentang-kami/", title="About Us",
         doc_title="About Us | Panawan Frozen",
         description="Meet Panawan Frozen, a grocery &amp; frozen food store in Pekan Nabawan, Sabah, since 2023.",
         h1="About Panawan Frozen", lead="A grocery and frozen food store in Pekan Nabawan, serving Nabawan, Sook and Sapulut since 2023."),
    dict(key="privacy", lang="ms", path="/privasi/", alt="/en/privacy/", title="Dasar Privasi",
         doc_title="Dasar Privasi | Panawan Frozen",
         description="Dasar privasi Panawan Frozen (Panawan Enterprise) selaras dengan Akta Perlindungan Data Peribadi 2010.",
         h1="Dasar Privasi", lead="Bagaimana kami mengendalikan data peribadi anda, selaras dengan Akta Perlindungan Data Peribadi 2010.", updated=True),
    dict(key="privacy", lang="en", path="/en/privacy/", alt="/privasi/", title="Privacy Policy",
         doc_title="Privacy Policy | Panawan Frozen",
         description="Privacy policy of Panawan Frozen (Panawan Enterprise) under Malaysia's Personal Data Protection Act 2010.",
         h1="Privacy Policy", lead="How we handle your personal data, in line with Malaysia’s Personal Data Protection Act 2010.", updated=True),
    dict(key="terms", lang="ms", path="/terma/", alt="/en/terms/", title="Terma Penggunaan",
         doc_title="Terma Penggunaan | Panawan Frozen",
         description="Terma penggunaan laman web Panawan Frozen (Panawan Enterprise).",
         h1="Terma Penggunaan", lead="Terma ringkas untuk penggunaan laman web ini.", updated=True),
    dict(key="terms", lang="en", path="/en/terms/", alt="/terma/", title="Terms of Use",
         doc_title="Terms of Use | Panawan Frozen",
         description="Terms of use for the Panawan Frozen (Panawan Enterprise) website.",
         h1="Terms of Use", lead="Short terms for using this website.", updated=True),
    dict(key="404", lang="ms", path="/404.html", alt="/en/", title="Halaman tidak dijumpai",
         doc_title="Halaman tidak dijumpai | Panawan Frozen",
         h1="Halaman tidak dijumpai", lead="Maaf, halaman yang anda cari tiada atau telah dialihkan."),
]

# Cache-busting: every local CSS/JS/image link gets ?v=<first 8 chars of the file's md5>.
# Browsers may keep these files for days (see .htaccess), so a changed file must get a new URL.
ASSET_RE = re.compile(r'(?<=["\s,])(/(?:images/[^"\s,?]+|styles\.css|script\.js|favicon-32\.png|apple-touch-icon\.png))(?=["\s,])')

def version_assets(doc):
    def tag(m):
        f = OUT / m.group(1).lstrip("/")
        if not f.is_file():
            return m.group(1)
        return f'{m.group(1)}?v={hashlib.md5(f.read_bytes()).hexdigest()[:8]}'
    return ASSET_RE.sub(tag, doc)

def out_file(path):
    if path.endswith(".html"):
        return OUT / path.lstrip("/")
    return OUT / path.lstrip("/") / "index.html"

def build(p):
    lang, key, path = p["lang"], p["key"], p["path"]
    t = T[lang]
    content_file = SRC / "pages" / (f"{key}.{lang}.html" if key != "404" else "404.html")
    content = analytics_text(content_file.read_text().rstrip() + "\n", lang)

    if key == "home":
        main = content.replace("{{faq}}", faq_section(lang))
        jsonld = [store_ld(lang), faq_ld(lang)]
        canonical, alts = path, {"ms": "/", "en": "/en/"}
    else:
        main = (page_head(lang, p["h1"], p["lead"], UPDATED[lang] if p.get("updated") else "", crumbs=key != "404")
                + f'\n    <div class="container page-body">\n{content}    </div>\n')
        if key == "404":
            jsonld, canonical, alts = [], None, None
        else:
            jsonld = [crumb_ld(lang, p["title"], path)]
            canonical = path
            alts = {"ms": path if lang == "ms" else p["alt"], "en": path if lang == "en" else p["alt"]}

    doc = (head(lang, p, canonical, alts, jsonld)
           + "<body>\n\n" + gtm_body() + "  " + ICONS.replace("\n", "\n  ") + "\n\n"
           + f'  <a class="skip-link" href="#{t["main"]}">{t["skip"]}</a>\n\n'
           + header(lang, path, p["alt"])
           + f'\n  <main id="{t["main"]}">\n\n{main}\n  </main>\n\n'
           + footer(lang, path)
           + '\n  <script src="/script.js"></script>\n</body>\n</html>\n')
    doc = version_assets(doc)
    f = out_file(path)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(doc)
    print("built", f.relative_to(OUT.parent))

if __name__ == "__main__":
    for page in PAGES:
        build(page)
