#!/usr/bin/env python3
"""Build the website into _site/ from data/*.json, templates/ and assets/.

Run:  python3 build.py            (GitHub Actions runs this on every push)
Edit: change data/content.json, data/photos.json, data/films.json, data/shorts.json
      — by hand, or from the site's edit mode (add #edit to any page address).
"""
import datetime, html, json, os, shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "_site")
IMG = "https://res.cloudinary.com/ddw247yht/image/upload/"
VID = "https://res.cloudinary.com/ddw247yht/video/upload/"
SITE_URL = "https://theabhinavsingh.com"


def load(name):
    with open(os.path.join(ROOT, "data", name), encoding="utf-8") as f:
        return json.load(f)


C = load("content.json")
PHOTOS = load("photos.json")
FILMS = load("films.json")
SHORTS = load("shorts.json")
BADGE = open(os.path.join(ROOT, "templates", "badge.svg"), encoding="utf-8").read().strip()
MBADGE = BADGE.replace('id="b-', 'id="m-').replace("#b-", "#m-")


def esc(s):
    return html.escape(str(s), quote=True)


def get(key):
    v = C
    for part in key.split("."):
        v = v[int(part)] if isinstance(v, list) else v[part]
    return v


def t(key):
    """Escaped text for a content key."""
    return esc(get(key))


def ed(key, tag="span", cls="", extra=""):
    """An element whose text is editable in edit mode."""
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-edit="{key}"{extra}>{t(key)}</{tag}>'


def img(src, tr):
    return f"{IMG}{tr}/{src}"


def lab(cat):
    return "Events" if cat == "Event" else cat


EMAIL, PHONE = get("contact.email"), get("contact.phone")

# "Worked with" strip on the homepage; the names are edited in edit mode (Site settings)
CLIENTS = C["clients"] if "clients" in C else ["The Kabadiwala", "Mediaroots, Burlingame, California", "Pincode by PhonePe", "PLOT&PIN"]


def worked_with():
    if not CLIENTS:
        return ""
    names = "".join(f"<span>{esc(x)}</span>" for x in CLIENTS * 3)  # repeated so a short list still fills wide screens
    return f'''
<section class="hsec ww-sec">
  <div class="shead"><span class="caps">Worked with</span><span class="caps muted">Clients &amp; collaborators</span></div>
  <div class="ww" aria-label="Worked with: {esc(", ".join(CLIENTS))}"><div class="ww-track"><div class="ww-set">{names}</div><div class="ww-set" aria-hidden="true">{names}</div></div></div>
</section>
'''

# pictures chosen in edit mode (Page photos tab): your portrait and the before / after pair
PIC = C.get("pictures") or {}
BEFORE = PIC.get("before") or "v1742964206/Before_wd7ubm.jpg"
AFTER = PIC.get("after") or "v1742964213/After_jahjvd.jpg"


def portrait_url(size, fmt="f_auto"):
    """Your portrait, 4:5. A newly uploaded photo is cropped around the face automatically."""
    src = PIC.get("portrait") or "v1770736883/IMG20260109101207.jpg_qc0ach.webp"
    crop = PIC.get("portrait_crop", "") if PIC.get("portrait") else "c_crop,w_2304,h_2880,x_0,y_380"
    return img(src, (crop + "/" if crop else "") + size + ",c_fill,g_auto," + fmt + ",q_auto")
TEL = "".join(ch for ch in PHONE if ch.isdigit() or ch == "+")
# WhatsApp: same number as the phone, opened with a ready-written first message
from urllib.parse import quote as _q
WA = "https://wa.me/" + "".join(ch for ch in PHONE if ch.isdigit()) + "?text=" + _q(get("contact.whatsapp_message") or "")
WA_ICON = ('<svg class="wa-ic" viewBox="0 0 24 24" aria-hidden="true"><path d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z"/></svg>')
ARROW_L = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><path d="M14 8H2M7 3L2 8l5 5"/></svg>'
ARROW_R = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.2" aria-hidden="true"><path d="M2 8h12M9 3l5 5-5 5"/></svg>'
PLAY = '<svg viewBox="0 0 10 10" fill="currentColor" aria-hidden="true"><path d="M1 0v10l9-5z"/></svg>'
NAV = [("portfolio.html", "Portfolio"), ("videography.html", "Videography"), ("about.html", "About"), ("contact.html", "Contact")]


def head(page, extra_class="", extra_fonts="", base=""):
    title, desc = get(f"seo.{page}_title"), get(f"seo.{page}_description")
    path = "" if page == "home" else f"{page}.html"
    cls = f' class="{extra_class}"' if extra_class else ""
    return f'''<!doctype html>
<html lang="en"{cls}><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="google-site-verification" content="1Zy_to1BNh0-U6yz4crdvYc9_T0sBua7ogd95A7vw4o">
<meta name="theme-color" content="#ffffff">
<link rel="canonical" href="{SITE_URL}/{path}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{t('site.name')} — {t('site.tagline')}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE_URL}/{path}"><meta property="og:image" content="{SITE_URL}/og-image.jpg">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{esc(t('site.name'))} — photographer, filmmaker and video editor">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{esc(title)}"><meta name="twitter:description" content="{esc(desc)}">{structured_data() if page == "home" else ""}
<link rel="preconnect" href="https://res.cloudinary.com" crossorigin>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Jost:wght@300;400;500{extra_fonts}&display=swap">
<link rel="icon" href="{base}assets/brand/favicon.svg" type="image/svg+xml">
<link rel="icon" href="{base}assets/brand/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="{base}assets/brand/apple-touch-icon.png">
<link rel="stylesheet" href="{base}assets/css/site.css">
<script>try{{if(sessionStorage.getItem("rt")==="1"){{sessionStorage.removeItem("rt");if(!matchMedia("(prefers-reduced-motion: reduce)").matches){{var d=document.documentElement;d.classList.add("rt-arrive");d.style.setProperty("--rt-name",JSON.stringify(sessionStorage.getItem("rtName")||""))}}}}}}catch(e){{}}</script>
</head><body>'''


def bar(active, base=""):
    cur = ' aria-current="page"'
    nav = "".join(f'<a class="caps" href="{base}{h}"{cur if l == active else ""}>{l}</a>' for h, l in NAV)
    items = [(base or "./", "Home")] + [(base + h, l) for h, l in NAV]
    mlinks = "".join(f'<a style="--k:{i}" href="{h}"{cur if l == active else ""}>{l}</a>' for i, (h, l) in enumerate(items))
    menu = (f'<div class="mnav" id="mnav" hidden><svg class="mlines" aria-hidden="true"></svg>'
            f'<div class="mbadge" aria-hidden="true">{MBADGE}</div><nav class="mlinks" aria-label="Menu">{mlinks}</nav>'
            f'<div class="mfoot"><a class="caps" href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a>'
            f'<span><a href="{t("contact.instagram")}" target="_blank" rel="noopener">Instagram</a> &nbsp;·&nbsp; <a href="{esc(WA)}" target="_blank" rel="noopener">WhatsApp</a> &nbsp;·&nbsp; <a href="tel:{esc(TEL)}">{esc(PHONE)}</a></span>'
            f'<span>{t("site.location")}</span></div></div>')
    return (f'<header class="bar"><a class="name" href="{base or "./"}">{t("site.name")}</a>'
            f'<nav class="nav" aria-label="Main">{nav}</nav><button class="menu caps" type="button">Menu</button></header>' + menu)


def foot(active="", base=""):
    pages = [(base or "./", "Home")] + [(base + h, l) for h, l in NAV]
    wave = '<svg class="wave" viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M0 4 C 8 0, 17 0, 25 4 S 42 8, 50 4 S 67 0, 75 4 S 92 8, 100 4"/></svg>'
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if l == active else ""}><span>{l}</span>{wave}</a>' for h, l in pages)
    soc = (f'<a href="{t("contact.instagram")}" target="_blank" rel="noopener">Instagram</a>'
           f'<a href="{t("contact.pinterest")}" target="_blank" rel="noopener">Pinterest</a>'
           f'<a href="{t("contact.facebook")}" target="_blank" rel="noopener">Facebook</a>')
    return (f'<footer class="sitefoot"><svg class="ft-ridge" viewBox="0 0 1200 330" preserveAspectRatio="xMidYMax meet" aria-hidden="true">'
            f'<defs><linearGradient id="ftg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eceae6"/><stop offset=".6" stop-color="#f8f7f5" stop-opacity=".6"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><linearGradient id="fte" x1="0" y1="0" x2="0" y2="330" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#c9c6c0"/><stop offset=".45" stop-color="#d9d7d2"/><stop offset=".72" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
            f'<path class="fill" d="M0 59.8 L18 68.7 L45 77.2 L51 74.2 L67 47.9 L74 42.2 L95 32.3 L98 32.0 L103 36.0 L110 34.2 L147 89.1 L213 127.3 L224 129.0 L237 127.2 L250 139.8 L260 138.6 L266 144.8 L275 138.0 L288 118.3 L296 118.3 L308 122.9 L313 119.0 L323 117.1 L433 43.2 L467 40.0 L487 49.9 L507 44.8 L541 12.8 L553 6.2 L560 6.6 L568 9.0 L587 27.6 L612 34.4 L619 33.0 L626 35.0 L634 34.2 L641 39.0 L648 40.8 L654 47.8 L662 52.8 L679 58.8 L687 65.5 L700 67.6 L706 73.3 L719 79.7 L734 111.3 L744 111.1 L759 115.8 L769 115.9 L787 129.5 L795 131.8 L809 140.6 L847 174.0 L875 174.6 L910 222.9 L919 221.0 L932 222.6 L940 218.0 L952 221.0 L962 219.0 L968 224.2 L974 225.0 L997 223.0 L1011 219.2 L1043 234.9 L1051 236.1 L1063 255.9 L1069 259.9 L1080 277.1 L1088 279.4 L1094 286.1 L1107 293.0 L1120 286.0 L1123 286.2 L1128 294.0 L1148 292.2 L1162 317.5 L1165 320.0 L1179 313.2 L1199 312.0 L1200 330 L0 330 Z"/><path class="edge" d="M0 59.8 L18 68.7 L45 77.2 L51 74.2 L67 47.9 L74 42.2 L95 32.3 L98 32.0 L103 36.0 L110 34.2 L147 89.1 L213 127.3 L224 129.0 L237 127.2 L250 139.8 L260 138.6 L266 144.8 L275 138.0 L288 118.3 L296 118.3 L308 122.9 L313 119.0 L323 117.1 L433 43.2 L467 40.0 L487 49.9 L507 44.8 L541 12.8 L553 6.2 L560 6.6 L568 9.0 L587 27.6 L612 34.4 L619 33.0 L626 35.0 L634 34.2 L641 39.0 L648 40.8 L654 47.8 L662 52.8 L679 58.8 L687 65.5 L700 67.6 L706 73.3 L719 79.7 L734 111.3 L744 111.1 L759 115.8 L769 115.9 L787 129.5 L795 131.8 L809 140.6 L847 174.0 L875 174.6 L910 222.9 L919 221.0 L932 222.6 L940 218.0 L952 221.0 L962 219.0 L968 224.2 L974 225.0 L997 223.0 L1011 219.2 L1043 234.9 L1051 236.1 L1063 255.9 L1069 259.9 L1080 277.1 L1088 279.4 L1094 286.1 L1107 293.0 L1120 286.0 L1123 286.2 L1128 294.0 L1148 292.2 L1162 317.5 L1165 320.0 L1179 313.2 L1199 312.0"/></svg>'
            f'<div class="ft-head"><span class="caps muted">Explore</span><a class="caps muted ft-top" href="#top">Back to top ↑</a></div>'
            f'<nav class="ft-pages" aria-label="Footer">{links}</nav>'
            f'<div class="ft-base">{ed("site.footer")}<nav class="ft-soc">{soc}</nav>'
            f'<a class="ft-mail" href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></div></footer>'
            f'<a class="wa-fab" href="{esc(WA)}" target="_blank" rel="noopener" aria-label="Message on WhatsApp">{WA_ICON}<span>WhatsApp</span></a>')


def scripts(names, base=""):
    names = ["data"] + names + ["menu", "fx"]
    return "\n".join(f'<script src="{base}assets/js/{n}.js"></script>' for n in names) + "\n</body></html>\n"


def by(flag):
    return sorted([p for p in PHOTOS if p.get(flag) and p.get("src")], key=lambda p: p[flag])


def genre_cards():
    """Five tall cover cards, one per genre, each showing that genre's best photo."""
    def cover(cat):
        pool = [p for p in PHOTOS if p["cat"] == cat and p.get("src")]
        chosen = [p for p in pool if p.get("cover")]
        if chosen:
            return chosen[0]
        for f in ("home", "featured", "selected"):
            hit = sorted([p for p in pool if p.get(f)], key=lambda p: p[f])
            if hit:
                return hit[0]
        return pool[0] if pool else None
    out = ""
    for cat, key in (("Fashion", "fashion"), ("Landscape", "landscape"), ("Street", "street"), ("Architecture", "architecture"), ("Event", "event")):
        p = cover(cat)
        pic = f'<img src="{img(p["src"], "c_fill,w_900,h_1300,g_auto,f_auto,q_auto")}" alt="" loading="lazy">' if p else ""
        out += (f'<a href="portfolio.html?cat={key}"><div class="gv3-c">{pic}</div>'
                f'<span class="gv3-n">{lab(cat)}</span><span class="gv3-v caps muted">View →</span></a>')
    return out


# ---------------------------------------------------------------- HOME
def page_home():
    strip = ""
    for p in by("home"):
        strip += (f'<figure><div class="img" style="aspect-ratio:{p["ratio"]}"><img src="{img(p["src"], "f_auto,q_auto,w_1600")}" '
                  f'alt="{esc(p["title"])}" style="aspect-ratio:{p["ratio"]}"></div><figcaption>{esc(p["title"])}<span>{lab(p["cat"])}</span></figcaption></figure>')
    strip += (f'<figure><a class="end" href="portfolio.html"><div><b data-edit="home.strip_end_title">{t("home.strip_end_title")}</b>'
              f'{ed("home.strip_end_sub", cls="caps muted")}</div></a></figure>')
    feat = by("featured")
    # Featured: one large framed photo and two smaller ones. On phones a portrait photo leads.
    def fa_block(main, rest, cls):
        if not main:
            return ""
        h = (f'<div class="fa-set {cls}"><figure class="fa-frame" style="--r:{main["ratio"]}"><div class="fa-img"><img src="{img(main["src"], "f_auto,q_auto,w_2000")}" alt="{esc(main["title"])}" loading="lazy"></div>'
             f'<figcaption><span class="caps">No. 01 — {lab(main["cat"])}</span><h3>{esc(main["title"])}</h3></figcaption></figure>')
        if rest:
            h += '<div class="fa-pair">' + "".join(
                f'<figure data-speed="{sp}"><img src="{img(p["src"], "f_auto,q_auto,w_1200,c_fill,ar_4:5,g_auto")}" alt="{esc(p["title"])}" loading="lazy"><figcaption>No. 0{i + 2} — {esc(p["title"])}<span>{lab(p["cat"])}</span></figcaption></figure>'
                for i, (p, sp) in enumerate(zip(rest[:2], ("0.12", "-0.08")))) + "</div>"
        return h + "</div>"
    fa = ""
    if feat:
        mob = next((p for p in feat if p["ratio"] < 1), feat[0])
        if mob is feat[0]:
            fa = fa_block(feat[0], feat[1:3], "")
        else:
            fa = fa_block(feat[0], feat[1:3], "fa-d") + fa_block(mob, [p for p in feat if p is not mob][:2], "fa-m")
    films = "".join(
        f'<a href="videography.html#films"><div class="fr"><img src="{VID}{f["poster"]}/w_1400,f_auto,q_auto/{f["src"]}.jpg" alt="" loading="lazy">'
        f'<span class="play">Play</span></div><p><span>{esc(f["title"])}</span><span>{esc(f.get("caption") or f.get("kind", ""))}</span></p></a>'
        for f in FILMS[:2])
    before, after = BEFORE, AFTER
    cine = img("v1770736883/ABS02050_w8pfaw.webp", "f_auto,q_auto,w_2400")
    portrait = portrait_url("w_1100,h_1375")
    # small photos set into the introduction sentence: you, a fashion frame, an event frame
    _f = next((p for p in PHOTOS if p["cat"] == "Fashion" and p.get("src")), None)
    _e = next((p for p in by("featured") if p["cat"] == "Event"), None) or next((p for p in PHOTOS if p["cat"] == "Event" and p.get("src")), None)
    _pill = "c_fill,w_360,h_200,g_auto,f_auto,q_auto"
    pills = esc(json.dumps([img("v1744039751/ABS09606-foto_itaa9d.png", "c_crop,w_0.7,h_0.7,g_center/c_fill,w_360,h_200,g_face,f_auto,q_auto")]
                           + [img(p["src"], _pill) for p in (_f, _e) if p]))
    return head("home", "has-intro", "&family=Work+Sans:wght@600") + f'''
<div class="intro" id="intro" aria-hidden="true">
  <svg class="lines"></svg>
  <div class="mark"><div class="badge-wrap">{BADGE}</div>{ed("intro.coords", "div", "co")}</div>
  <div class="skip"><span class="c">Click to enter</span><span class="t">Tap to enter</span></div>
</div>
<div class="home">
{bar("")}
<main class="strip" id="strip">{strip}</main>
<footer class="foot">{ed("home.strip_label", cls="caps muted")}<div class="ctl"><div class="arrows"><button id="prev" type="button" aria-label="Previous photo">{ARROW_L}</button><button id="next" type="button" aria-label="Next photo">{ARROW_R}</button></div></div></footer>
</div>

<section class="hsec iv iv1 iv-m">
  <span class="caps muted iv1-k">Introduction</span>
  <p class="iv1-q" data-edit="home.intro_body">{t("home.intro_body")}</p>
  <span class="iv1-rule" aria-hidden="true"></span>
  <span class="iv1-name">{t("site.name")}</span>
  <span class="iv1-role" data-edit="home.intro_lead">{t("home.intro_lead")}</span>
  <div class="iv1-links"><a class="link" href="about.html" data-edit="home.intro_link_about">{t("home.intro_link_about")}</a><a class="link" href="contact.html" data-edit="home.intro_link_book">{t("home.intro_link_book")}</a></div>
</section>

<section class="iv iv3 iv-d">
  <img class="iv3-bg" src="{cine}" alt="" loading="lazy">
  <div class="iv3-tx">
    <span class="caps">Introduction · {t("site.location")}</span>
    <p class="iv3-lead" data-edit="home.intro_lead">{t("home.intro_lead")}</p>
    <p class="iv3-body" data-edit="home.intro_body">{t("home.intro_body")}</p>
    <div class="iv3-links"><a href="about.html" data-edit="home.intro_link_about">{t("home.intro_link_about")}</a><a href="contact.html" data-edit="home.intro_link_book">{t("home.intro_link_book")}</a></div>
  </div>
</section>

<section class="hsec gv">
  <div class="shead">{ed("home.genres_label", cls="caps")}<a class="caps muted" href="portfolio.html" data-edit="home.genres_link">{t("home.genres_link")}</a></div>
  <div class="gv3">{genre_cards()}</div>
</section>

<section class="hsec feature feat-a" id="feat-a">
  <div class="shead">{ed("home.featured_label", cls="caps")}{ed("home.featured_sub", cls="caps muted")}</div>
  {fa}
</section>

<section class="hsec">
  <div class="shead">{ed("home.films_label", cls="caps")}<a class="caps muted" href="videography.html" data-edit="home.films_link">{t("home.films_link")}</a></div>
  <div class="hfilms">{films}</div>
</section>

{worked_with()}<section class="hsec">
  <div class="shead">{ed("home.edit_label", cls="caps")}{ed("home.edit_sub", cls="caps muted")}</div>
  <div class="hedit">
    <div>{ed("home.edit_title", "h2")}{ed("home.edit_body", "p")}</div>
    <div class="compare" data-pic="compare"><img src="{img(before, "f_auto,q_auto,w_1400")}" alt="Before editing" loading="lazy"><img class="after" src="{img(after, "f_auto,q_auto,w_1400")}" alt="After editing" loading="lazy"><span class="tag l">Before</span><span class="tag r">After</span><div class="bar2"></div><input type="range" min="0" max="100" value="50" aria-label="Compare before and after"></div>
  </div>
</section>

<section class="hcta">
  {ed("home.cta_label", cls="caps muted")}
  {ed("home.cta_title", "h2")}
  <div class="row"><a class="btn caps" href="contact.html" data-edit="home.cta_button">{t("home.cta_button")}</a><a class="btn caps btn-line wa-btn" href="{esc(WA)}" target="_blank" rel="noopener">{WA_ICON}WhatsApp</a><a class="link" href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></div>
</section>
{foot("Home")}
''' + scripts(["gindex", "home", "featured", "intro"])


# ---------------------------------------------------------------- PORTFOLIO
def page_portfolio():
    return head("portfolio") + bar("Portfolio") + f'''
<main class="page">
  <div class="page-head">{ed("portfolio.title", "h1")}<div class="filters" id="filters" data-selected-label="{t("portfolio.selected_label")}"></div></div>
  <div class="jgrid" id="grid"></div>
  <section class="more" id="more" hidden><div class="shead more-head">{ed("portfolio.more_label", cls="caps")}</div><div class="gv3">{genre_cards()}</div></section>
</main>
{foot("Portfolio")}
<div class="lb" id="lb" hidden role="dialog" aria-modal="true" aria-label="Photo viewer">
  <div class="top"><span class="muted" id="lbn"></span><button class="caps" id="lbx" type="button">Close</button></div>
  <div class="stage" id="lbs" tabindex="-1"></div>
  <div class="bot"><span id="lbt"></span><div class="nav2 caps"><button id="lbp" type="button">Previous</button><button id="lbnx" type="button">Next</button></div></div>
</div>
''' + scripts(["gindex", "portfolio"])


# ---------------------------------------------------------------- VIDEOGRAPHY
def page_videography():
    films = ""
    for i, f in enumerate(FILMS):
        films += f'''
    <article class="film-item" data-id="{esc(f["id"])}">
      <div class="player" data-src="{VID}q_auto,w_1920,vc_auto/{f["src"]}.mp4">
        <img src="{VID}{f["poster"]}/w_1920,f_auto,q_auto/{f["src"]}.jpg" alt="{esc(f["title"])}" loading="lazy">
        <button class="play-btn caps" type="button" aria-label="Play {esc(f["title"])}">{PLAY}{t("videography.play")}</button>
      </div>
      <div class="film-meta"><span class="n muted">{i + 1:02d}</span><div><h2>{esc(f["title"])}</h2><p class="muted">{esc(f["kind"])}</p></div><dl><dt class="caps muted">Role</dt><dd>{esc(f["role"])}</dd></dl></div>
    </article>'''
    if SHORTS:
        shorts = "".join(
            f'<figure class="short"><div class="vframe" data-src="{VID}q_auto,w_1080,vc_auto/{s["src"]}.mp4" data-preview="{VID}q_auto,w_480,vc_auto,ac_none/{s["src"]}.mp4">'
            f'<img src="{VID}so_1,w_540,f_auto,q_auto/{s["src"]}.jpg" alt="{esc(s["title"])}" loading="lazy"><i class="vplay" aria-hidden="true">{PLAY}</i></div>'
            f'<figcaption>{esc(s["title"])}<span>{esc(s.get("kind", "Reel"))}</span></figcaption></figure>'
            for s in SHORTS)
    # the short-form section (and its tab) only appears once there are short-form videos;
    # add them in edit mode or in data/shorts.json and it shows up automatically
    tabs = ""
    short_sec = ""
    if SHORTS:
        tabs = (f'<nav class="vtabs caps"><a href="#films" data-edit="videography.films_label">{t("videography.films_label")}</a>'
                f'<a href="#short" data-edit="videography.shorts_label">{t("videography.shorts_label")}</a></nav>')
        short_sec = f'''
  <section id="short" class="vsec">
    <div class="shead"><span class="caps">{t("videography.shorts_label")}</span>{ed("videography.shorts_sub", cls="caps muted")}</div>
    <div class="shorts">{shorts}</div>
  </section>'''
    return head("videography") + bar("Videography") + f'''
<main class="page">
  <div class="page-head">{ed("videography.title", "h1")}{tabs}</div>
  <section id="films" class="vsec">
    <div class="shead"><span class="caps">{t("videography.films_label")}</span>{ed("videography.films_sub", cls="caps muted")}</div>
    <div class="films-list">{films}
    </div>
  </section>{short_sec}
</main>
{foot("Videography")}
<div class="vlb" id="vlb" hidden role="dialog" aria-modal="true" aria-label="Short-form videos"><div class="vfeed" id="vfeed"></div><span class="vlb-n caps" id="vlbn"></span><button class="caps vlb-x" type="button">Close</button><div class="vlb-nav"><button type="button" id="vprev" aria-label="Previous video"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 15l6-6 6 6"/></svg></button><button type="button" id="vnext" aria-label="Next video"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 9l6 6 6-6"/></svg></button></div><span class="vlb-hint caps" id="vhint">Swipe up for the next one</span></div>
''' + scripts(["videography"])


# ---------------------------------------------------------------- ABOUT
def page_about():
    portrait = portrait_url("w_1000,h_1250")
    services = "".join(
        f'<li><span class="n">{i + 1:02d}</span><b data-edit="about.services.{i}.name">{esc(s["name"])}</b><span class="d muted" data-edit="about.services.{i}.text">{esc(s["text"])}</span></li>'
        for i, s in enumerate(C["about"]["services"]))
    before, after = BEFORE, AFTER
    return head("about") + bar("About") + f'''
<main class="page">
  <div class="about">
    <div class="portrait" data-pic="portrait"><img src="{portrait}" alt="Portrait of {t("site.name")}"></div>
    <div>
      <div class="bio">
        {ed("about.lead", "p")}
        {ed("about.body", "p", "muted")}
        <p class="muted"><span data-edit="about.available">{t("about.available")}</span> <a class="link" style="color:var(--text)" href="contact.html" data-edit="about.available_link">{t("about.available_link")}</a>.</p>
      </div>
      <section class="block">{ed("about.services_label", cls="caps")}<ul class="services">{services}</ul></section>
      <section class="block">{ed("about.video_label", cls="caps")}
        <p class="muted blocktext"><span data-edit="about.video_text">{t("about.video_text")}</span> <a class="link" style="color:var(--text)" href="videography.html" data-edit="about.video_link">{t("about.video_link")}</a>.</p>
      </section>
      <section class="block">{ed("about.edit_label", cls="caps")}
        {ed("about.edit_text", "p", "muted blocktext")}
        <div class="compare" data-pic="compare"><img src="{img(before, "f_auto,q_auto,w_1200")}" alt="Before editing" loading="lazy"><img class="after" src="{img(after, "f_auto,q_auto,w_1200")}" alt="After editing" loading="lazy"><span class="tag l">Before</span><span class="tag r">After</span><div class="bar2"></div><input type="range" min="0" max="100" value="50" aria-label="Compare before and after"></div>
      </section>
    </div>
  </div>
</main>
{foot("About")}
''' + scripts([])


# ---------------------------------------------------------------- CONTACT
def page_contact():
    opts = "".join(f"<option>{esc(o)}</option>" for o in C["contact_page"]["work_types"])
    return head("contact") + bar("Contact") + f'''
<main class="page">
  <div class="contact">
    <div>
      {ed("contact_page.title", "h1")}
      {ed("contact_page.lead", "p", "lead")}
      <div class="wa-cta"><a class="btn caps wa-btn" href="{esc(WA)}" target="_blank" rel="noopener">{WA_ICON}<span data-edit="contact_page.whatsapp_label">{t("contact_page.whatsapp_label")}</span></a>{ed("contact_page.whatsapp_note", "span", "muted")}</div>
      <ul class="dl">
        <li><span class="caps">Email</span><a href="mailto:{esc(EMAIL)}" data-edit="contact.email" data-kind="email">{esc(EMAIL)}</a></li>
        <li><span class="caps">Phone</span><a href="tel:{esc(TEL)}" data-edit="contact.phone" data-kind="phone">{esc(PHONE)}</a></li>
        <li><span class="caps">WhatsApp</span><a href="{esc(WA)}" target="_blank" rel="noopener">{esc(PHONE)}</a></li>
        <li><span class="caps">Social</span><span><a class="link" href="{t("contact.instagram")}" target="_blank" rel="noopener">Instagram</a> &nbsp; <a class="link" href="{t("contact.pinterest")}" target="_blank" rel="noopener">Pinterest</a> &nbsp; <a class="link" href="{t("contact.facebook")}" target="_blank" rel="noopener">Facebook</a></span></li>
      </ul>
    </div>
    <form class="form" id="contact-form" data-email="{esc(EMAIL)}" novalidate>
      <div class="field"><label class="caps" for="f-name">Name</label><input id="f-name" name="name" autocomplete="name" required></div>
      <div class="field"><label class="caps" for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email" required></div>
      <div class="field full"><label class="caps" for="f-type">Type of work</label><select id="f-type" name="type">{opts}</select></div>
      <div class="field full"><label class="caps" for="f-msg">Message</label><textarea id="f-msg" name="message" required></textarea></div>
      <div class="send"><button class="btn caps" type="submit" data-edit="contact_page.form_button">{t("contact_page.form_button")}</button><span class="muted" id="form-note" aria-live="polite" data-edit="contact_page.form_note">{t("contact_page.form_note")}</span></div>
    </form>
  </div>
</main>
{foot("Contact")}
''' + scripts(["contact"])


# ---------------------------------------------------------------- 404 (served at any depth, so absolute paths)
def page_404():
    pic = img("v1742843706/IMG_6744_1_nzldhi.jpg", "f_auto,q_auto,w_1000,c_fill,ar_4:5,g_auto")
    h = head("home", base="/").replace(f"<title>{esc(get('seo.home_title'))}</title>", f"<title>Page not found — {t('site.name')}</title>")
    h = h.replace(structured_data(), "").replace('<meta name="theme-color"', '<meta name="robots" content="noindex"><meta name="theme-color"', 1)
    return h + bar("", base="/") + f'''
<main class="quiet">
  <div><span class="caps muted">404</span>{ed("notfound.title", "h1")}{ed("notfound.text", "p")}<a class="link" href="/">Back to home</a> &nbsp;&nbsp; <a class="link" href="/portfolio.html">Portfolio</a></div>
  <div class="img"><img src="{pic}" alt=""></div>
</main>
''' + scripts([], base="/")


def data_js():
    photos = [{"id": p["id"], "src": p["src"], "title": p["title"], "cat": p["cat"], "r": p["ratio"], "ph": not p["src"],
               "selected": bool(p.get("selected"))} for p in PHOTOS]
    return ("/* Generated by build.py from data/*.json — edit those files, not this one. */\n"
            f"window.PHOTOS = {json.dumps(photos, ensure_ascii=False)};\n"
            f"window.FILMS = {json.dumps(FILMS, ensure_ascii=False)};\n"
            f"window.SHORTS = {json.dumps(SHORTS, ensure_ascii=False)};\n"
            "window.cld = function (path, w) { return \"https://res.cloudinary.com/ddw247yht/image/upload/f_auto,q_auto,w_\" + w + \",c_limit/\" + path; };\n")


def structured_data():
    """schema.org Person + WebSite, so Google connects the site, the name and the social profiles."""
    socials = [get(k) for k in ("contact.instagram", "contact.pinterest", "contact.facebook") if get(k)]
    data = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/", "name": get("site.name"),
         "inLanguage": "en", "publisher": {"@id": SITE_URL + "/#person"}},
        {"@type": "Person", "@id": SITE_URL + "/#person", "name": get("site.name"), "url": SITE_URL + "/",
         "jobTitle": "Photographer, filmmaker and video editor",
         "image": portrait_url("w_800,h_1000", "f_jpg"),
         "email": "mailto:" + EMAIL, "sameAs": socials,
         "knowsAbout": ["Fashion photography", "Event photography", "Street photography", "Architecture photography",
                        "Landscape photography", "Videography", "Video editing"]}]}
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f'\n<script type="application/ld+json">{js}</script>'


def seo_files():
    """sitemap.xml lists the pages for search engines; robots.txt points them to it."""
    today = datetime.date.today().isoformat()
    pages = [("", "1.0"), ("portfolio.html", "0.9"), ("videography.html", "0.8"), ("about.html", "0.7"), ("contact.html", "0.6")]
    urls = "".join(f"  <url><loc>{SITE_URL}/{p}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>\n" for p, pr in pages)
    sitemap = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    robots = f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n"
    return {"sitemap.xml": sitemap, "robots.txt": robots}


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"))
    shutil.copytree(os.path.join(ROOT, "data"), os.path.join(OUT, "data"))
    for f in ("og-image.jpg",):
        if os.path.exists(os.path.join(ROOT, f)):
            shutil.copy(os.path.join(ROOT, f), OUT)
    pages = {"index": page_home(), "portfolio": page_portfolio(), "videography": page_videography(),
             "about": page_about(), "contact": page_contact(), "404": page_404()}
    for name, src in pages.items():
        with open(os.path.join(OUT, name + ".html"), "w", encoding="utf-8") as f:
            f.write(src)
    with open(os.path.join(OUT, "assets", "js", "data.js"), "w", encoding="utf-8") as f:
        f.write(data_js())
    for name, text in seo_files().items():
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write(text)
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print("Built", len(pages), "pages into _site/:", ", ".join(n + ".html" for n in pages))


if __name__ == "__main__":
    main()
