#!/usr/bin/env python3
"""Builds the static site into _site/. Standard library only.

    python3 build.py            # build
    python3 -m http.server -d _site 8000   # preview at http://localhost:8000
"""
import html
import json
import os
import re
import shutil
from pathlib import Path
from urllib.parse import quote, urlparse

import config as C
from content import EN, ZH, SERVICES_IMG

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
LANGS = {"en": EN, "zh": ZH}
# Set by CI when served from a subfolder (e.g. username.github.io/aurum-site); empty on the real domain.
BASE = os.environ.get("BASE_PATH", "").rstrip("/")
PAGES = ["home", "founder", "contact", "privacy"]
SLUG = {"home": "", "founder": "founder/", "contact": "contact/", "privacy": "privacy/"}


def e(s):
    return html.escape(s.replace("{B}", C.BRAND), quote=True)


def path(lang, page):
    return ("/" if lang == "en" else "/zh/") + SLUG[page]


def url(lang, page):
    return C.SITE_URL + path(lang, page)


def wa_link(text):
    return f"https://wa.me/{C.WHATSAPP}?text={quote(text)}"


def img(name, alt, cls="", eager=False, sizes=None, w=None, h=None):
    loading = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    dims = f' width="{w}" height="{h}"' if w else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img src="/assets/img/{name}.webp" alt="{e(alt)}"{dims}{c} {loading}>'


# ---------- shared chrome ----------

def head(t, lang, page, ld=None):
    p = t[page]
    alts = "".join(
        f'<link rel="alternate" hreflang="{LANGS[l]["html_lang"]}" href="{url(l, page)}">' for l in LANGS
    ) + f'<link rel="alternate" hreflang="x-default" href="{url("en", page)}">'
    zh_font = "&family=Noto+Serif+TC:wght@500;600" if lang == "zh" else ""
    ld_json = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ""
    return f"""<!doctype html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(p['title'])}</title>
<meta name="description" content="{e(p['desc'])}">
<link rel="canonical" href="{url(lang, page)}">
{alts}
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(C.BRAND_TITLE)}">
<meta property="og:url" content="{url(lang, page)}">
<meta property="og:title" content="{e(p['title'])}">
<meta property="og:description" content="{e(p['desc'])}">
<meta property="og:locale" content="{t['og_locale']}">
<meta property="og:image" content="{C.SITE_URL}/assets/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#556855">
<link rel="icon" href="/assets/favicon.png" type="image/png">
<link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Almarai:wght@400;700&family=Libre+Baskerville:wght@400;700{zh_font}&display=swap">
<link rel="stylesheet" href="/assets/site.css">
{ld_json}
</head>
<body class="lang-{lang} page-{page}">
<a class="skip" href="#main">{'Skip to content' if lang == 'en' else '跳至內容'}</a>"""


def header(t, lang, page):
    n = t["nav"]
    other = "zh" if lang == "en" else "en"
    links = "".join(
        f'<a href="{path(lang, pg)}"{" aria-current=page" if pg == page else ""}>{n[pg]}</a>'
        for pg in ("home", "founder", "contact")
    )
    return f"""
<header class="site-header{' over-hero' if page == 'home' else ''}">
  <div class="wrap bar">
    <a class="logo" href="{path(lang, 'home')}"><img src="/assets/img/logo-gold.png" alt="{e(C.BRAND)}" width="186" height="33"></a>
    <button class="menu-btn" aria-expanded="false" aria-controls="nav">{n['menu']}</button>
    <nav id="nav">{links}<a class="lang-switch" href="{path(other, page)}" hreflang="{LANGS[other]['html_lang']}" lang="{LANGS[other]['html_lang']}">{n['switch']}</a></nav>
  </div>
</header>
<main id="main">"""


def footer(t, lang):
    f = t["footer"]
    licence = ""
    if C.IA_LICENCE_NO:
        licence = f'<p class="licence">{f["licence"]} {e(C.IA_LICENCE_NO)}'
        if C.IA_BROKER_COMPANY:
            licence += f' · {f["broker"]} {e(C.IA_BROKER_COMPANY)}'
        licence += "</p>"
    return f"""
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div>
      <p class="name">{e(C.BRAND_FULL)}</p>
      <p>{e(f['tagline'])}</p>
      {licence}
    </div>
    <div class="footer-contact">
      <p><a href="tel:{C.PHONE_E164}">{C.PHONE_DISPLAY}</a><br>
      <a href="https://wa.me/{C.WHATSAPP}">WhatsApp</a><br>
      <a href="mailto:{C.EMAIL}">{C.EMAIL}</a></p>
    </div>
  </div>
  <div class="wrap legal">
    <p>© {C.YEAR} {e(C.BRAND_FULL)}. {f['rights']} · <a href="{path(lang, 'privacy')}">{f['privacy']}</a></p>
  </div>
</footer>
<script src="/assets/site.js" defer></script>
</body>
</html>
"""


def cta_buttons(t, wa_text, light=False):
    c = t["cta"]
    cls = "btn btn-light" if light else "btn"
    return f"""<div class="cta-row">
  <a class="{cls}" href="{wa_link(wa_text)}" data-track="whatsapp">{c['whatsapp']}</a>
  <a class="btn-ghost{' on-dark' if light else ''}" href="tel:{C.PHONE_E164}">{c['call']} {C.PHONE_DISPLAY}</a>
</div>"""


def form(t, lang, kind, submit, wa_text):
    f = t["form"]
    subject = ""
    if kind == "contact":
        subject = f'<label>{f["subject"]}<input name="subject" required></label>'
        msg = f'<label>{f["message"]}<textarea name="message" rows="5" required></textarea></label>'
    else:
        msg = f'<label>{f["message_opt"]}<textarea name="message" rows="3"></textarea></label>'
    return f"""<form class="lead-form" data-key="{C.FORM_ACCESS_KEY}" data-wa="{C.WHATSAPP}" data-wa-text="{e(wa_text)}" data-sending="{e(f['sending'])}" data-ok="{e(f['ok'])}" data-err="{e(f['err'])}" data-source="{kind}-{lang}">
  <label>{f['name']}<input name="name" autocomplete="name" required></label>
  <label>{f['email']}<input name="email" type="email" autocomplete="email" required></label>
  <label>{f['phone']}<input name="phone" type="tel" autocomplete="tel"></label>
  {subject}{msg}
  <input type="checkbox" name="botcheck" class="hp" tabindex="-1" autocomplete="off">
  <p class="consent">{f['consent']} <a href="{path(lang, 'privacy')}">{f['consent_link']}</a>{'.' if lang == 'en' else '。'}</p>
  <button class="btn btn-light" type="submit">{submit}</button>
  <p class="form-status" role="status" aria-live="polite"></p>
</form>"""


# ---------- structured data ----------

def org_ld(lang):
    return {
        "@context": "https://schema.org",
        "@type": "InsuranceAgency",
        "@id": C.SITE_URL + "/#org",
        "name": C.BRAND_FULL,
        "alternateName": C.BRAND_TITLE,
        "url": url(lang, "home"),
        "logo": C.SITE_URL + "/assets/img/logo-gold.png",
        "image": C.SITE_URL + "/assets/og-image.jpg",
        "telephone": C.PHONE_E164,
        "email": C.EMAIL,
        "address": {"@type": "PostalAddress", "addressLocality": "Hong Kong", "addressCountry": "HK"},
        "areaServed": {"@type": "Place", "name": "Hong Kong"},
        "knowsLanguage": ["en", "zh-HK"],
        "founder": {"@id": C.SITE_URL + "/#carl"},
    }


def person_ld(lang):
    return {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": C.SITE_URL + "/#carl",
        "name": C.FOUNDER,
        "jobTitle": "Founder",
        "worksFor": {"@id": C.SITE_URL + "/#org"},
        "alumniOf": {"@type": "CollegeOrUniversity", "name": "University of Oxford"},
        "image": C.SITE_URL + "/assets/img/carl-portrait.webp",
        "url": url(lang, "founder"),
    }


# ---------- pages ----------

def page_home(t, lang):
    h = t["home"]
    principles = "".join(
        f'<details><summary><img src="/assets/img/{icon}.png" alt="" width="28" height="26">{e(name)}</summary><p>{e(txt)}</p></details>'
        for icon, name, txt in h["principles"]
    )
    slides = ""
    for (title, paras), (im, alt) in zip(h["services"], SERVICES_IMG):
        body = "".join(f"<p>{e(p)}</p>" for p in paras)
        slides += f"""<li class="slide">{img(im, alt, w=720, h=900)}<h3>{e(title)}</h3>{body}</li>"""
    returns = "".join(f'<div class="card"><h3>{e(a)}</h3><p>{e(b)}</p></div>' for a, b in h["returns"])
    founder_body = "".join(f"<p>{e(p)}</p>" for p in h["founder_body"])
    prev, nxt = ("Previous", "Next") if lang == "en" else ("上一項", "下一項")
    return f"""
<section class="hero">
  <picture>
    <source media="(max-width: 800px)" srcset="/assets/img/hero-family-800.webp">
    <img src="/assets/img/hero-family.webp" alt="{e('A father lifting his laughing young son, who holds a wooden toy plane, in a field at sunset' if lang == 'en' else '父親在夕陽下的草地上舉起手持木製玩具飛機、開懷大笑的兒子')}" width="1376" height="768" fetchpriority="high">
  </picture>
  <div class="wrap hero-txt">
    <p class="eyebrow">{e(h['eyebrow'])}</p>
    <h1>{e(h['h1'])}</h1>
    <p class="sub">{e(h['sub'])}</p>
    {cta_buttons(t, h['wa_text'], light=True)}
  </div>
</section>

<section class="band sage-light">
  <div class="wrap two-col">
    <div>
      <h2 class="small-h">{e(h['principles_h'])}</h2>
      <div class="accordion">{principles}</div>
    </div>
    <div class="belief">
      <p>{e(h['belief_lead'])}</p>
      <p class="strong">{e(h['belief'])}</p>
      <p>{e(h['belief_body'])}</p>
      <p>{e(h['belief_close'])}</p>
    </div>
  </div>
</section>

<section class="band sage">
  <div class="wrap">
    <h2 class="center small-h">{e(h['services_h'])}</h2>
    <div class="carousel">
      <button class="nav-btn prev" type="button" aria-label="{prev}">←</button>
      <ul class="track" tabindex="0">{slides}</ul>
      <button class="nav-btn next" type="button" aria-label="{nxt}">→</button>
    </div>
  </div>
</section>

<section class="band sage-light">
  <div class="wrap center">
    <p class="kicker">{e(h['returns_kicker'])}</p>
    <h2>{e(h['returns_h'])}</h2>
    <p class="wide">{e(h['returns_body'])}</p>
    <p>{e(h['returns_lead'])}</p>
    <div class="cards">{returns}</div>
  </div>
</section>

<section class="band navy founder-teaser">
  <div class="wrap split">
    <div>{img('carl-portrait', C.FOUNDER, cls='portrait', w=720, h=900)}</div>
    <div>
      <h2>{e(h['founder_h'])}</h2>
      <p class="lead">{e(h['founder_lead'])}</p>
      <blockquote>{e(h['founder_quote'])}</blockquote>
      {founder_body}
      <p><a class="link-arrow" href="{path(lang, 'founder')}">{e(h['founder_more'])} →</a></p>
    </div>
  </div>
</section>

<section class="band sage" id="consultation">
  <div class="wrap split">
    <div>
      <p class="kicker">{e(h['guide_kicker'])}</p>
      <h2>{e(h['guide_h'])}</h2>
      <p>{e(h['guide_body'])}</p>
    </div>
    <div class="form-card">
      <h3>{e(h['guide_form_h'])}</h3>
      {form(t, lang, 'consultation', h['guide_submit'], h['wa_text'])}
    </div>
  </div>
</section>

<section class="band cream">
  <div class="wrap narrow center">
    <p class="kicker">{e(h['final_kicker'])}</p>
    <h2>{e(h['final_h'])}</h2>
    <p>{e(h['final_body'])}</p>
    {cta_buttons(t, h['wa_text'])}
  </div>
</section>"""


def page_founder(t, lang):
    f = t["founder"]
    story = ""
    for i, (im, alt, paras) in enumerate(f["story"]):
        body = "".join(f"<p>{e(p)}</p>" for p in paras)
        story += f"""<div class="story{' flip' if i % 2 else ''}">
  <div class="story-img">{img(im, alt, eager=(i == 0))}</div>
  <div class="story-txt">{body}</div>
</div>"""
    gallery = "".join(
        f"<figure>{img(im, cap)}<figcaption>{e(cap)}</figcaption></figure>" for im, cap in f["gallery"]
    )
    return f"""
<section class="band cream page-top">
  <div class="wrap">
    <p class="kicker">{e(C.FOUNDER)}</p>
    <h1>{e(f['h1'])}</h1>
    {story}
  </div>
</section>
<section class="band sage-light">
  <div class="wrap">
    <h2 class="center section-h">{e(f['gallery_h'])}</h2>
    <div class="gallery">{gallery}</div>
  </div>
</section>
<section class="band sage">
  <div class="wrap narrow center">
    <h2>{e(t['home']['final_h'])}</h2>
    {cta_buttons(t, t['home']['wa_text'], light=True)}
  </div>
</section>"""


def page_contact(t, lang):
    c = t["contact"]
    cta = t["cta"]
    return f"""
<section class="band cream page-top">
  <div class="wrap split">
    <div>
      <h1>{e(c['h1'])}</h1>
      <p class="sub">{e(c['sub'])}</p>
      <ul class="contact-list">
        <li><span>WhatsApp</span><a href="{wa_link(t['home']['wa_text'])}">{C.PHONE_DISPLAY}</a></li>
        <li><span>{cta['call']}</span><a href="tel:{C.PHONE_E164}">{C.PHONE_DISPLAY}</a></li>
        <li><span>{cta['email']}</span><a href="mailto:{C.EMAIL}">{C.EMAIL}</a></li>
      </ul>
    </div>
    <div class="form-card">
      <h2>{e(c['form_h'])}</h2>
      {form(t, lang, 'contact', c['submit'], t['home']['wa_text'])}
    </div>
  </div>
</section>"""


def page_privacy(t, lang):
    p = t["privacy"]
    body = "".join(f"<h2>{e(a)}</h2><p>{e(b)}</p>" for a, b in p["body"])
    return f"""
<section class="band cream page-top">
  <div class="wrap narrow prose">
    <h1>{e(p['h1'])}</h1>
    {body}
    <p>{e(C.BRAND_FULL)} · <a href="mailto:{C.EMAIL}">{C.EMAIL}</a> · <a href="tel:{C.PHONE_E164}">{C.PHONE_DISPLAY}</a></p>
  </div>
</section>"""


RENDER = {"home": page_home, "founder": page_founder, "contact": page_contact, "privacy": page_privacy}
LD = {"home": org_ld, "founder": person_ld}


def sitemap():
    rows = []
    for page in PAGES:
        alts = "".join(
            f'<xhtml:link rel="alternate" hreflang="{LANGS[l]["html_lang"]}" href="{url(l, page)}"/>' for l in LANGS
        )
        for l in LANGS:
            rows.append(f"<url><loc>{url(l, page)}</loc>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def rebase(doc):
    """Prefix root-relative links with BASE so the preview works from a subfolder."""
    if not BASE:
        return doc
    doc = doc.replace("<head>", '<head>\n<meta name="robots" content="noindex">', 1)  # preview only
    return re.sub(r'((?:href|src|srcset)=")/(?!/)', rf"\1{BASE}/", doc)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    for lang, t in LANGS.items():
        for page in PAGES:
            ld = LD.get(page)
            doc = head(t, lang, page, ld(lang) if ld else None) + header(t, lang, page) + RENDER[page](t, lang) + footer(t, lang)
            dest = OUT / path(lang, page).lstrip("/") / "index.html"
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(rebase(doc), encoding="utf-8")
    nf = head(EN, "en", "home").replace(e(EN["home"]["title"]), "Page not found | " + C.BRAND_TITLE) + header(EN, "en", "home").replace(' aria-current=page', '') + \
        f'<section class="band cream page-top"><div class="wrap narrow center"><h1>Page not found · 找不到頁面</h1><p><a class="btn" href="/">Home</a> <a class="btn-ghost" href="/zh/">主頁</a></p></div></section>' + footer(EN, "en")
    (OUT / "404.html").write_text(rebase(nf).replace('<link rel="canonical"', '<meta name="robots" content="noindex"><link rel="x-canonical"'), encoding="utf-8")
    (OUT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {C.SITE_URL}/sitemap.xml\n", encoding="utf-8")
    (OUT / "CNAME").write_text(urlparse(C.SITE_URL).hostname + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built {len(LANGS) * len(PAGES)} pages into {OUT}")


if __name__ == "__main__":
    build()
