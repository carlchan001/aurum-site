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
from articles import ARTICLES, UI as AUI

ROOT = Path(__file__).parent
OUT = ROOT / "_site"
LANGS = {"en": EN, "zh": ZH}
# Set by CI when served from a subfolder (e.g. username.github.io/aurum-site); empty on the real domain.
BASE = os.environ.get("BASE_PATH", "").rstrip("/")
PAGES = ["home", "founder", "contact", "privacy"]
SLUG = {"home": "", "founder": "founder/", "contact": "contact/", "privacy": "privacy/", "insights": "insights/"}
ARTICLE = {"insights/" + a["slug"]: a for a in ARTICLES}   # route -> article
ROUTES = PAGES + ["insights"] + list(ARTICLE)


def e(s):
    return html.escape(s.replace("{B}", C.BRAND), quote=True)


def path(lang, page):
    return ("/" if lang == "en" else "/zh/") + SLUG.get(page, page + "/")


def meta(lang, page):
    """Title/description for any route: site pages, the insights index, or an article."""
    if page in ARTICLE:
        return ARTICLE[page][lang]
    if page == "insights":
        u = AUI[lang]
        return {"title": u["index_title"], "desc": u["index_desc"]}
    return LANGS[lang][page]


def url(lang, page):
    return C.SITE_URL + path(lang, page)


def wa_link(text):
    return f"https://wa.me/{C.WHATSAPP}?text={quote(text)}"


def img(name, alt, cls="", eager=False, sizes=None, w=None, h=None):
    loading = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    dims = f' width="{w}" height="{h}"' if w else ""
    c = f' class="{cls}"' if cls else ""
    return f'<img src="/assets/img/{name}.webp" alt="{e(alt)}"{dims}{c} {loading}>'


# Inline SVG icons (WhatsApp and LinkedIn marks from Simple Icons, CC0). currentColor = themeable.
ICONS = {
    "whatsapp": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.08-.3-.15-1.26-.46-2.39-1.48-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48 0 1.46 1.07 2.88 1.21 3.07.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.41-.08-.13-.28-.2-.57-.35m-5.42 7.4h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88 2.64 0 5.12 1.03 6.99 2.9a9.83 9.83 0 0 1 2.89 7c0 5.45-4.44 9.88-9.88 9.88m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.68 1.45h.01c6.55 0 11.89-5.34 11.89-11.89a11.82 11.82 0 0 0-3.48-8.41z"/></svg>',
    "linkedin": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M20.45 20.45h-3.56v-5.57c0-1.33-.02-3.04-1.85-3.04-1.85 0-2.13 1.45-2.13 2.94v5.67H9.35V9h3.41v1.56h.05c.48-.9 1.64-1.85 3.37-1.85 3.6 0 4.27 2.37 4.27 5.46v6.28zM5.34 7.43a2.06 2.06 0 1 1 0-4.13 2.06 2.06 0 0 1 0 4.13zM7.12 20.45H3.56V9h3.56v11.45zM22.23 0H1.77C.79 0 0 .77 0 1.73v20.54C0 23.23.79 24 1.77 24h20.45c.98 0 1.78-.77 1.78-1.73V1.73C24 .77 23.2 0 22.22 0z"/></svg>',
    "email": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m3.5 6.5 8.5 6 8.5-6"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.91.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/></svg>',
}


def contact_links(t):
    """(key, href, label, visible text) for every contact channel, in display order."""
    c = t["cta"]
    return [
        ("whatsapp", wa_link(t["home"]["wa_text"]), "WhatsApp", C.PHONE_DISPLAY),
        ("phone", f"tel:{C.PHONE_E164}", c["call"], C.PHONE_DISPLAY),
        ("email", f"mailto:{C.EMAIL}", c["email"], C.EMAIL),
        ("linkedin", C.LINKEDIN, "LinkedIn", C.FOUNDER),
    ]


def ext(href):
    return ' target="_blank" rel="me noopener"' if href.startswith("http") else ""


# ---------- shared chrome ----------

def head(t, lang, page, ld=None):
    p = meta(lang, page)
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
<meta property="og:type" content="{'article' if page in ARTICLE else 'website'}">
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
<body class="lang-{lang} page-{page.split('/')[0]}">
<a class="skip" href="#main">{'Skip to content' if lang == 'en' else '跳至內容'}</a>"""


def header(t, lang, page):
    n = t["nav"]
    other = "zh" if lang == "en" else "en"
    labels = {**n, "insights": AUI[lang]["nav"]}
    links = "".join(
        f'<a href="{path(lang, pg)}"{" aria-current=page" if page == pg or page.startswith(pg + "/") else ""}>{labels[pg]}</a>'
        for pg in ("home", "founder", "insights", "contact")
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
    icon_row = "".join(
        f'<a class="icon-btn" href="{href}" aria-label="{e(label)}" title="{e(label)}"{ext(href)}>{ICONS[k]}</a>'
        for k, href, label, _ in contact_links(t)
    )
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
      <div class="icon-row">{icon_row}</div>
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
  <a class="{cls} with-icon" href="{wa_link(wa_text)}" data-track="whatsapp">{ICONS['whatsapp']}{c['whatsapp']}</a>
  <a class="btn-ghost with-icon{' on-dark' if light else ''}" href="tel:{C.PHONE_E164}">{ICONS['phone']}{c['call']} {C.PHONE_DISPLAY}</a>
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
        "sameAs": [C.LINKEDIN],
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
        "sameAs": [C.LINKEDIN],
    }


# ---------- pages ----------

def page_home(t, lang):
    h = t["home"]
    principles = "".join(
        f'<div class="principle"><img src="/assets/img/{icon}.png" alt="" width="40" height="37" loading="lazy"><h3>{e(name)}</h3><p>{e(txt)}</p></div>'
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
  <div class="wrap">
    <h2 class="small-h center">{e(h['principles_h'])}</h2>
    <div class="principles">{principles}</div>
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
      <p><a class="link-arrow" href="{path(lang, 'insights/' + ARTICLES[0]['slug'])}">{e(AUI[lang]['read'])}: {e(ARTICLES[0][lang]['title'])} →</a></p>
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
    items = "".join(
        f'\n        <li><a href="{href}"{ext(href)}><span class="icon-btn" aria-hidden="true">{ICONS[k]}</span>'
        f'<span><strong>{e(label)}</strong><br>{e(text)}</span></a></li>'
        for k, href, label, text in contact_links(t)
    )
    return f"""
<section class="band cream page-top">
  <div class="wrap split">
    <div>
      <h1>{e(c['h1'])}</h1>
      <p class="sub">{e(c['sub'])}</p>
      <ul class="contact-list">{items}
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


def blocks(body):
    out = []
    for kind, val in body:
        if kind == "ul":
            out.append("<ul>" + "".join(f"<li>{e(i)}</li>" for i in val) + "</ul>")
        elif kind == "table":
            head_row, *rows = val
            th = "".join(f"<th>{e(c)}</th>" for c in head_row)
            tr = "".join("<tr>" + "".join(f"<td>{e(c)}</td>" for c in r) + "</tr>" for r in rows)
            out.append(f'<div class="table-wrap"><table><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>')
        elif kind == "note":
            out.append(f'<p class="note">{e(val)}</p>')
        else:
            out.append(f"<{kind}>{e(val)}</{kind}>")
    return "".join(out)


def page_insights(t, lang):
    u = AUI[lang]
    cards = "".join(
        f'<a class="article-card" href="{path(lang, "insights/" + a["slug"])}"><h2>{e(a[lang]["title"])}</h2>'
        f'<p>{e(a[lang]["summary"])}</p><span class="link-arrow">{e(u["read"])} →</span></a>'
        for a in ARTICLES
    )
    return f"""
<section class="band cream page-top">
  <div class="wrap">
    <h1>{e(u['index_h1'])}</h1>
    <p class="sub">{e(u['index_sub'])}</p>
    <div class="article-list">{cards}</div>
  </div>
</section>"""


def page_article(a):
    def render(t, lang):
        u, art = AUI[lang], a[lang]
        return f"""
<article class="band cream page-top">
  <div class="wrap narrow prose">
    <p class="kicker"><a href="{path(lang, 'insights')}">{e(u['back'])}</a></p>
    <h1>{e(art['title'])}</h1>
    <p class="byline">{e(u['by'])} <a href="{path(lang, 'founder')}">{e(C.FOUNDER)}</a> · <time datetime="{a['date']}">{a['date']}</time></p>
    {blocks(art['body'])}
    <p class="disclaimer">{e(u['disclaimer'])}</p>
    {cta_buttons(t, t['home']['wa_text'])}
  </div>
</article>"""
    return render


def article_ld(a):
    def ld(lang):
        return {
            "@context": "https://schema.org",
            "@type": "Article",
            "headline": a[lang]["title"],
            "description": a[lang]["desc"],
            "datePublished": a["date"],
            "inLanguage": LANGS[lang]["html_lang"],
            "author": {"@type": "Person", "@id": C.SITE_URL + "/#carl", "name": C.FOUNDER, "url": url(lang, "founder")},
            "publisher": {"@id": C.SITE_URL + "/#org"},
            "image": C.SITE_URL + "/assets/og-image.jpg",
            "mainEntityOfPage": url(lang, "insights/" + a["slug"]),
        }
    return ld


RENDER = {"home": page_home, "founder": page_founder, "contact": page_contact, "privacy": page_privacy}
RENDER.update({"insights": page_insights, **{r: page_article(a) for r, a in ARTICLE.items()}})
LD = {"home": org_ld, "founder": person_ld, **{r: article_ld(a) for r, a in ARTICLE.items()}}


def sitemap():
    rows = []
    for page in ROUTES:
        alts = "".join(
            f'<xhtml:link rel="alternate" hreflang="{LANGS[l]["html_lang"]}" href="{url(l, page)}"/>' for l in LANGS
        )
        for l in LANGS:
            rows.append(f"<url><loc>{url(l, page)}</loc>{alts}</url>")
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
            + "\n".join(rows) + "\n</urlset>\n")


def redirect_page(target):
    """Static stand-in for a 301: GitHub Pages can't send server redirects."""
    to = BASE + target
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>Moved</title>'
            f'<link rel="canonical" href="{C.SITE_URL}{target}"><meta name="robots" content="noindex">'
            f'<meta http-equiv="refresh" content="0; url={to}"></head>'
            f'<body><a href="{to}">{C.SITE_URL}{target}</a></body></html>')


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
        for page in ROUTES:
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
    (OUT / f"{C.INDEXNOW_KEY}.txt").write_text(C.INDEXNOW_KEY, encoding="utf-8")
    for old, new in C.REDIRECTS.items():
        # /old is served from old.html, /old/ from old/index.html; write both.
        for dest in (OUT / f"{old}.html", OUT / old / "index.html"):
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(redirect_page(new), encoding="utf-8")
    print(f"Built {len(LANGS) * len(ROUTES)} pages into {OUT}")


if __name__ == "__main__":
    build()
