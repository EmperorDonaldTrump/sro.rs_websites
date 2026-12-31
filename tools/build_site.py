#!/usr/bin/env python3
"""Generátor statických stránek sro.rs.

Spuštění z kořene repa:  python3 tools/build_site.py

Každá stránka vznikne dvakrát: česky na /<cesta>/ a anglicky na /en/<cesta>/.
Texty jsou ve dvojicích t("česky", "English"); funkce t() vrací text podle právě
generovaného jazyka (LANG). Kvůli Googlu má každý jazyk vlastní adresu,
odkazy hreflang, canonical, strukturovaná data (JSON-LD) a záznam v sitemap.xml.

Generuje: index.html, ai-automatizace/, ai-agenti/, integrace/, grid/, nabijecky/,
navi/index.html, spoluprace/, vyvoj/, kontakt/, totéž pod en/, sitemap.xml, robots.txt.
Zásady ochrany soukromí (*/privacy/), prsi/r/, app-ads.txt, .well-known a ověřovací
soubory se negenerují a generátor na ně nesahá.
"""
import datetime
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIL = "hello@sro.rs"
SITE = "https://www.sro.rs"
LANG = "cs"
GENERATED = []  # cesty stránek pro sitemap


def t(cs, en):
    """Text v právě generovaném jazyce."""
    return cs if LANG == "cs" else en


def L(path):
    """Odkaz na stránku ve stejném jazyce (path začíná /)."""
    return path if LANG == "cs" else "/en" + path


def url_of(path, lang):
    """Veřejná adresa stránky: 'grid/index.html' -> https://sro.rs/grid/ (en: /en/grid/)."""
    p = "/" + path.replace("index.html", "")
    return SITE + (p if lang == "cs" else "/en" + p)


def mailto(subject_cs, subject_en):
    from urllib.parse import quote
    return f"mailto:{MAIL}?subject={quote(t(subject_cs, subject_en))}"


# ---------------------------------------------------------------- stavební bloky

def shot(name, alt_cs, alt_en, small=False, eager=False, bare=False):
    """Snímek aplikace v rámečku ve správném jazyce."""
    suffix = "-sm" if small else ""
    load = 'loading="eager" fetchpriority="high"' if eager else 'loading="lazy"'
    style = ' style="border:0;border-radius:0;box-shadow:none"' if bare else ""
    return (f'<div class="frame"{style}><img src="/img/{LANG}/{name}{suffix}.webp" '
            f'alt="{t(alt_cs, alt_en)}" {load} decoding="async"></div>')


def fig(name, cap_cs, cap_en, cls="", small=False):
    c = f' class="fig {cls}"' if cls else ' class="fig"'
    return f'<figure{c}>{shot(name, cap_cs, cap_en, small=small)}<figcaption>{t(cap_cs, cap_en)}</figcaption></figure>'


STATUS = {
    "ok": ("V provozu", "In production"),
    "pilot": ("Pilot na reálné práci", "Pilot on real work"),
    "proto": ("Prototyp", "Prototype"),
}


def status(kind, cs=None, en=None):
    cs_, en_ = (cs, en) if cs else STATUS[kind]
    return f'<span class="status {kind}">{t(cs_, en_)}</span>'


def features(items, cls="features"):
    out = []
    for cs_h, en_h, cs_p, en_p, *tag in items:
        tg = ""
        if tag:
            tc, te = tag[0] if isinstance(tag[0], tuple) else ("ve vývoji", "in development")
            tg = f'<span class="tag">{t(tc, te)}</span>'
        out.append(f'<div class="feature"><h3>{t(cs_h, en_h)}{tg}</h3><p>{t(cs_p, en_p)}</p></div>')
    return f'<div class="{cls}">{"".join(out)}</div>'


def for_list(items):
    return '<ul class="for-list">' + "".join(f'<li>{t(a, b)}<span>{t(c, d)}</span></li>' for a, b, c, d in items) + "</ul>"


def faq(items):
    """Časté otázky: HTML + data pro FAQPage (JSON-LD)."""
    html = "".join(
        f'<details class="faq-item"><summary>{t(qc, qe)}</summary><p>{t(ac, ae)}</p></details>'
        for qc, qe, ac, ae in items)
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": t(qc, qe), "acceptedAnswer": {"@type": "Answer", "text": t(ac, ae)}}
        for qc, qe, ac, ae in items]}
    section = f'''<section id="faq">
  <div class="wrap faq-wrap">
    <div class="sec-head"><h2>{t("Časté otázky", "Frequently asked questions")}</h2></div>
    <div class="faq">{html}</div>
  </div>
</section>'''
    return section, ld


def cta_band(cs_h, en_h, cs_p, en_p, consult=True):
    if consult:
        btn = f'<a class="btn btn-primary" href="{mailto("Konzultace AI automatizace", "AI automation consultation")}">{t("Domluvit konzultaci", "Book a consultation")}</a>'
    else:
        btn = f'<a class="btn btn-primary" href="{mailto("Ukázka produktů", "Product demo")}">{t("Domluvit ukázku", "Book a demo")}</a>'
    return f'''<section><div class="wrap"><div class="cta-band">
  <div><h2>{t(cs_h, en_h)}</h2><p>{t(cs_p, en_p)}</p></div>
  <div class="actions">
    {btn}
    <a class="btn btn-outline" href="{L("/kontakt/")}">{t("Kontakt", "Contact")}</a>
  </div>
</div></div></section>'''


def agent_card():
    """Ilustrace průběhu práce autonomního vývojového týmu (není snímek skutečné položky)."""
    steps = [
        ("done", "Product owner", "Product owner", "Upřesní zadání a nastaví rozpočet položky", "Refines the request and sets the item budget"),
        ("done", "Analytik", "Analyst", "Dopadová analýza: dotčené služby a rozhraní", "Impact analysis: affected services and interfaces"),
        ("done", "Vývojář", "Developer", "Implementace ve vlastní větvi", "Implementation on its own branch"),
        ("done", "Tester", "Tester", "Testy zelené", "Tests green"),
        ("done", "Reviewer", "Reviewer", "Review prošlo", "Review passed"),
        ("wait", "Člověk", "Human", "Schválí diff, teprve pak vznikne pull request", "Approves the diff, only then a pull request opens"),
    ]
    li = "".join(f'<li class="{c}"><b>{t(a, b)}</b><span>{t(x, y)}</span></li>' for c, a, b, x, y in steps)
    return f'''<div class="agent-card">
  <div class="ac-head"><span class="ac-pulse" aria-hidden="true"></span>{t("Autonomní vývojový tým", "Autonomous dev team")}<span class="ac-tag">{t("ilustrace průběhu", "how a work item flows")}</span></div>
  <ol class="ac-steps">{li}</ol>
  <div class="ac-foot">{t("Každá funkce má rozpočet, spotřeba se účtuje na pracovní položku.", "Every feature has a budget; usage is accounted per work item.")}</div>
</div>'''


def stats():
    items = [
        ("10+", "vlastních MCP serverů v provozu", "in-house MCP servers in production"),
        ("15 min", "nové tikety analyzuje AI každých 15 minut", "new tickets analysed by AI every 15 minutes"),
        ("3", "nezávislí ověřovací agenti u každého výstupu", "independent verifier agents check every output"),
        ("EU", "modely ve vlastních nasazeních v EU", "models in our own EU deployments"),
    ]
    li = "".join(f'<li><strong>{n}</strong><span>{t(a, b)}</span></li>' for n, a, b in items)
    return f'<ul class="stats">{li}</ul>'


def principles():
    items = [
        ("Člověk schvaluje vše, co jde ven", "A human approves everything that goes out",
         "Žádný e-mail, externí komentář ani pull request bez výslovného schválení. AI nesmí mazat, mergovat ani pushovat do hlavní větve.",
         "No email, external comment or pull request without explicit approval. AI may not delete, merge or push to the main branch."),
        ("Firemní identity, žádná sdílená hesla", "Company identities, no shared passwords",
         "Spravované identity, OAuth a SSO. Žádné tokeny v kódu, tajemství v trezoru klíčů.",
         "Managed identities, OAuth and SSO; no tokens in code, secrets in a key vault."),
        ("Data zůstávají u vás", "Data stays with you",
         "Modely ve vlastních nasazeních v EU a pod firemní licencí. Citlivá data nikdy neopustí schválené prostředí.",
         "Models run in your own EU deployments and under a company licence; sensitive data never leaves the approved environment."),
        ("Měřitelné náklady", "Measurable cost",
         "Každé volání modelu se účtuje na pracovní položku a roli, agenti mají rozpočtovou brzdu.",
         "Every model call is accounted per work item and role; agents have a budget brake."),
        ("Výstupy se ověřují", "Output is verified",
         "Výstupy AI kontrolují nezávislí ověřovací agenti a testy.",
         "AI output is checked by independent verifier agents and by tests."),
    ]
    return '<ul class="points">' + "".join(f'<li><strong>{t(a, b)}</strong><span>{t(c, d)}</span></li>' for a, b, c, d in items) + "</ul>"


def flow(nodes, note=None):
    li = "".join(f'<li><b>{t(a, b)}</b><span>{t(c, d)}</span></li>' for a, b, c, d in nodes)
    n = f'<p class="flow-note">{t(*note)}</p>' if note else ""
    return f'<ol class="flow" style="--n:{len(nodes)}">{li}</ol>{n}'


def page_hero(crumb, h1, sub, lede, side="", buttons=True, consult=True):
    crumb_html = f'<a href="{L("/")}">{t("Úvod", "Home")}</a>' + (f" / {t(*crumb)}" if crumb else "")
    btns = ""
    if buttons:
        first = (f'<a class="btn btn-primary" href="{mailto("Konzultace AI automatizace", "AI automation consultation")}">{t("Domluvit konzultaci", "Book a consultation")}</a>'
                 if consult else
                 f'<a class="btn btn-primary" href="{mailto("Ukázka produktů", "Product demo")}">{t("Domluvit ukázku", "Book a demo")}</a>')
        btns = f'<div class="actions">{first}<a class="btn btn-outline" href="{L("/spoluprace/")}">{t("Jak začít", "How to start")}</a></div>'
    sub_html = f'<p class="sub">{t(*sub)}</p>' if sub else ""
    grid_cls = "wrap ph-grid" if side else "wrap"
    side_html = f'<div class="ph-side">{side}</div>' if side else ""
    return f'''<section class="page-hero">
  <div class="{grid_cls}">
    <div class="ph-text">
      <div class="crumb">{crumb_html}</div>
      <h1>{t(*h1)}</h1>
      {sub_html}
      <p class="lede">{t(*lede)}</p>
      {btns}
    </div>
    {side_html}
  </div>
</section>'''


# ---------------------------------------------------------------- navigace

SERVICES = [
    ("ai-automatizace", "/ai-automatizace/", "AI automatizace", "AI automation", "Asistent, tikety, SLA, trasovatelnost", "Assistant, tickets, SLA, traceability"),
    ("ai-agenti", "/ai-agenti/", "AI agenti nad kódem", "AI agents on your code", "Znalostní platforma a autonomní tým", "Knowledge platform and autonomous team"),
    ("integrace", "/integrace/", "Integrace a MCP", "Integrations and MCP", "AI bezpečně ve firemních systémech", "AI securely inside company systems"),
    ("vyvoj", "/vyvoj/", "Vývoj na míru", "Custom software", "Aplikace, data, provoz", "Apps, data, operations"),
]
PRODUCTS = [
    ("grid", "/grid/", "Grid Intelligence", "Grid Intelligence", "Kapacity a vedení elektrické sítě", "Grid capacity and power lines"),
    ("nabijecky", "/nabijecky/", "Data nabíječek EU", "EU Charger Data", "Obsazenost veřejných nabíječek", "Public charger occupancy"),
    ("navi", "/navi/", "Navi", "Navi", "3D navigace pro elektromobily", "3D navigation for EVs"),
]
NAV = [
    ("spoluprace", "/spoluprace/", "Spolupráce", "Partnerships"),
    ("kontakt", "/kontakt/", "Kontakt", "Contact"),
]
CUR = ' aria-current="page"'
CHEVRON = ('<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" '
           'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>')


def dropdown(label, items, active):
    current = active in {i[0] for i in items}
    li = "".join(
        f'<li><a href="{L(href)}"{CUR if key == active else ""}><strong>{t(cs, en)}</strong><span>{t(scs, sen)}</span></a></li>'
        for key, href, cs, en, scs, sen in items)
    return (f'<li class="has-drop"><button class="drop-btn{" is-current" if current else ""}" aria-expanded="false" '
            f'aria-haspopup="true">{t(*label)}{CHEVRON}</button><ul class="dropdown">{li}</ul></li>')


def header(active, other_url):
    links = "".join(
        f'<li><a class="lnk" href="{L(href)}"{CUR if key == active else ""}>{t(cs, en)}</a></li>'
        for key, href, cs, en in NAV)
    other = "en" if LANG == "cs" else "cs"
    return f'''<a class="skip" href="#obsah">{t("Přeskočit na obsah", "Skip to content")}</a>
<header class="site-head">
  <div class="wrap nav">
    <a href="{L("/")}" class="nav-logo" aria-label="RS s.r.o.">RS<span>.</span></a>
    <button class="menu-btn" aria-label="Menu" aria-expanded="false" aria-controls="menu">
      <svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    </button>
    <ul class="menu" id="menu">
      {dropdown(("Služby", "Services"), SERVICES, active)}{dropdown(("Produkty", "Products"), PRODUCTS, active)}{links}
      <li><a class="lang" href="{other_url}" hreflang="{other}" lang="{other}" data-setlang="{other}" aria-label="{t("Switch to English", "Přepnout do češtiny")}">{t("EN", "CZ")}</a></li>
    </ul>
  </div>
</header>'''


def footer():
    def col(title, items):
        return f'<div><h3>{t(*title)}</h3><ul>' + "".join(
            f'<li><a href="{L(i[1])}">{t(i[2], i[3])}</a></li>' for i in items) + "</ul></div>"
    return f'''<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a href="{L("/")}" class="nav-logo" aria-label="RS s.r.o.">RS<span>.</span></a>
        <p style="margin-top:10px">{t("AI automatizace, integrace a vývoj aplikací pro firmy.", "AI automation, integrations and app development for companies.")}</p>
        <p><a href="mailto:{MAIL}">{MAIL}</a><br>Korunní 1208/74, 101 00 Praha</p>
      </div>
      {col(("Služby", "Services"), SERVICES)}
      {col(("Produkty", "Products"), PRODUCTS)}
      {col(("Firma", "Company"), NAV)}
    </div>
    <div class="foot-legal">
      <p>© <span id="year">2026</span> RS s.r.o. · {t("IČO", "Company ID")} 08873585 · {t("zapsaná u Městského soudu v Praze, oddíl C, vložka 326800", "registered at the Municipal Court in Prague, section C, file 326800")}</p>
      <p>{t("Mapové podklady na snímcích: © přispěvatelé OpenStreetMap (ODbL), Protomaps. Údaje o síti a nabíječkách pocházejí z veřejných zdrojů provozovatelů.", "Map data in screenshots: © OpenStreetMap contributors (ODbL), Protomaps. Grid and charger data come from operators’ public sources.")}</p>
    </div>
  </div>
</footer>'''


FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
           "%3Crect width='32' height='32' rx='7' fill='%23101010'/%3E"
           "%3Ctext x='4' y='23' font-family='Arial,sans-serif' font-weight='700' font-size='17' fill='%23fff'%3ERS%3C/text%3E"
           "%3Ccircle cx='27' cy='21.5' r='2.4' fill='%2334d399'/%3E%3C/svg%3E")


def org_ld():
    return {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": SITE + "/#org",
        "name": "RS s.r.o.",
        "url": SITE + "/",
        "logo": SITE + "/img/logo.png",
        "email": MAIL,
        "slogan": "Company automation & app development",
        "description": t("AI automatizace, AI agenti nad kódem, MCP integrace a vývoj aplikací na míru pro firmy.",
                         "AI automation, AI agents on top of source code, MCP integrations and custom app development for companies."),
        "address": {"@type": "PostalAddress", "streetAddress": "Korunní 1208/74", "addressLocality": "Praha",
                    "postalCode": "101 00", "addressCountry": "CZ"},
        "identifier": {"@type": "PropertyValue", "propertyID": "IČO", "value": "08873585"},
        "areaServed": ["CZ", "SK", "AT", "DE", "EU"],
        "knowsAbout": ["AI automation", "AI agents", "agentic AI", "Model Context Protocol", "MCP servers",
                       "system integration", "LLM", "RAG", "DevOps automation", "ticket analysis", "SLA reporting",
                       "AI automatizace", "AI agenti", "integrace systémů"],
    }


def service_ld(path, name, desc):
    return {"@context": "https://schema.org", "@type": "Service", "name": name, "description": desc,
            "serviceType": name, "url": url_of(path, LANG), "provider": {"@id": SITE + "/#org"},
            "areaServed": ["CZ", "SK", "AT", "DE", "EU"], "inLanguage": LANG}


def page(path, active, title, desc, body_fn, og_image=None, ld_fn=None):
    """Vygeneruje stránku v aktuálním jazyce. title/desc = (cs, en); body_fn() vrací HTML nebo (HTML, [ld])."""
    res = body_fn()
    body, extra_ld = (res if isinstance(res, tuple) else (res, []))
    if ld_fn:
        extra_ld = extra_ld + ld_fn()
    lds = [org_ld()] + extra_ld
    cs_url, en_url = url_of(path, "cs"), url_of(path, "en")
    own, other = (cs_url, en_url) if LANG == "cs" else (en_url, cs_url)
    og = og_image or f"/img/og-{LANG}.png"
    ld_html = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in lds)
    html = f'''<!DOCTYPE html>
<html lang="{LANG}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{t(*title)}</title>
  <meta name="description" content="{t(*desc)}">
  <link rel="canonical" href="{own}">
  <link rel="alternate" hreflang="cs" href="{cs_url}">
  <link rel="alternate" hreflang="en" href="{en_url}">
  <link rel="alternate" hreflang="x-default" href="{cs_url}">
  <meta property="og:title" content="{t(*title)}">
  <meta property="og:description" content="{t(*desc)}">
  <meta property="og:url" content="{own}">
  <meta property="og:image" content="{SITE}{og}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="RS s.r.o.">
  <meta property="og:locale" content="{t("cs_CZ", "en_US")}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="theme-color" content="#101010">
  <link rel="icon" href="{FAVICON}">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/site.css">
{ld_html}
<script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
{header(active, other[len(SITE):])}
<main id="obsah">
{body}
</main>
{footer()}
<script src="/assets/site.js"></script>
</body>
</html>
'''
    out = ROOT / (path if LANG == "cs" else "en/" + path)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    if LANG == "cs":
        GENERATED.append(path)
    print("napsáno", out.relative_to(ROOT))


# ================================================================ Úvod

def home():
    def svc(href, st, h, p):
        return (f'<a class="svc" href="{L(href)}">{st}<h3>{t(*h)}</h3><p>{t(*p)}</p>'
                f'<span class="more">{t("Více", "Learn more")}</span></a>')
    cards = "".join([
        svc("/ai-agenti/", status("ok"), ("Agentní platforma nad kódem", "Agentic platform on your code"),
            ("Z kódu velkého mikroslužbového systému udělá ověřenou znalostní bázi a odpoví, co ovlivní plánovaná změna.",
             "Turns the code of a large microservice system into a verified knowledge base and tells you what a planned change will affect.")),
        svc("/ai-agenti/#tym", status("pilot"), ("Autonomní vývojový tým", "Autonomous dev team"),
            ("AI agenti dovedou tiket až k otestované větvi s kódem. Pull request vznikne až po schválení člověkem.",
             "AI agents take a ticket all the way to a tested code branch. A pull request opens only after a human approves.")),
        svc("/ai-automatizace/#asistent", status("ok"), ("AI asistent v týmu a DevOps", "Team AI assistant and DevOps"),
            ("Kolega v týmovém chatu: rozbité pipeline s příčinou, stav pull requestů a návrhy řešení tiketů.",
             "A colleague in team chat: failed pipelines with root cause, pull request status and proposed ticket fixes.")),
        svc("/ai-automatizace/#tikety", status("ok"), ("AI analýza tiketů a SLA", "AI ticket analysis and SLA"),
            ("Analytik dostane hypotézu s důkazy místo prázdného tiketu, k tomu přehled SLA podle každé smlouvy.",
             "The analyst gets a hypothesis with evidence instead of an empty ticket, plus an SLA overview per contract.")),
        svc("/integrace/", status("ok", "V provozu, 10+ serverů", "In production, 10+ servers"), ("Integrace a MCP servery", "Integrations and MCP servers"),
            ("Bezpečný přístup AI k poště, chatu, dokumentům, tiketům a znalostem, vždy pod identitou uživatele.",
             "Secure AI access to mail, chat, documents, tickets and knowledge, always under the user’s identity.")),
        svc("/ai-automatizace/#trasovatelnost", status("ok"), ("Reporty trasovatelnosti", "Traceability reporting"),
            ("Report požadavek → test → vývoj jedním klikem, rovnou na wiki. Ručně to trvá dny, nástroj to zvládne za minuty.",
             "A requirement → test → development report in one click, published straight to the wiki. By hand this takes days; the tool takes minutes.")),
    ])
    body = f'''<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <h1>{t("AI automatizace pro firmy", "AI automation for companies")}</h1>
      <p class="lede">{t("Stavíme AI agenty nad zdrojovým kódem, AI asistenta do týmového chatu a CI/CD, automatickou analýzu tiketů a MCP integrace do firemních systémů. Sami to každý den používáme a stejné řešení navrhneme, postavíme a provozujeme i u vás.",
                         "We build AI agents on top of source code, an AI assistant for team chat and CI/CD, automated ticket analysis and MCP integrations into company systems. We use all of it every day, and we will design, build and run the same for you.")}</p>
      <div class="actions">
        <a class="btn btn-primary" href="{mailto("Konzultace AI automatizace", "AI automation consultation")}">{t("Domluvit konzultaci", "Book a consultation")}</a>
        <a class="btn btn-outline" href="{L("/ai-automatizace/")}">{t("Co umíme", "What we do")}</a>
      </div>
    </div>
    {agent_card()}
  </div>
  <div class="wrap">{stats()}</div>
</section>

<section id="sluzby">
  <div class="wrap">
    <div class="sec-head">
      <h2>{t("Co vám dodáme", "What we deliver")}</h2>
      <p>{t("U každé oblasti je uvedeno, jestli ji u nás máme v provozu, nebo v pilotu. Začneme tam, kde vám AI ušetří nejvíc času, a další přidáme postupně.",
            "Each area shows whether we run it in production or as a pilot. We start where AI saves you the most time and add the rest step by step.")}</p>
    </div>
    <div class="svc-grid">{cards}</div>
  </div>
</section>

<section>
  <div class="wrap split">
    <div class="sec-head" style="margin:0">
      <h2>{t("Pravidla, podle kterých AI pracuje", "The rules AI works by")}</h2>
      <p>{t("AI nic nepošle ven bez schválení člověkem a každé volání modelu se účtuje na konkrétní pracovní položku. Stejná pravidla nastavíme i u vás.",
            "AI sends nothing out without human approval, and every model call is booked to a specific work item. We set up the same rules for you.")}</p>
    </div>
    {principles()}
  </div>
</section>

<section id="produkty">
  <div class="wrap">
    <div class="sec-head">
      <h2>{t("Vlastní produkty", "Our own products")}</h2>
      <p>{t("Kromě automatizace vyvíjíme vlastní datové produkty pro energetiku a elektromobilitu. Běží na skutečných datech a ladíme je s prvními partnery.",
            "Besides automation, we build our own data products for energy and e-mobility. They run on real data and we are fine-tuning them with our first partners.")}</p>
    </div>
    <div class="products">
      <a class="p-card" href="{L("/grid/")}">
        <div class="shot">{shot("grid-detail", "Detail místa v Grid Intelligence", "Location detail in Grid Intelligence", small=True, bare=True)}</div>
        <div class="body">{status("pilot", "Pilotní provoz", "Pilot")}<h3>Grid Intelligence</h3>
          <p>{t("Mapa volné kapacity a vedení elektrické sítě v Česku, Rakousku a na Slovensku, z dat provozovatelů.", "Map of spare capacity and power lines in Czechia, Austria and Slovakia, from operators’ data.")}</p>
          <span class="more">{t("Více o Grid Intelligence", "More about Grid Intelligence")}</span></div>
      </a>
      <a class="p-card" href="{L("/nabijecky/")}">
        <div class="shot">{shot("nabijecky-prehled", "Přehled obsazenosti nabíječek", "Charger occupancy overview", small=True, bare=True)}</div>
        <div class="body">{status("pilot", "Pilotní provoz", "Pilot")}<h3>{t("Data nabíječek EU", "EU Charger Data")}</h3>
          <p>{t("Živý stav a historie obsazenosti přes půl milionu veřejných nabíjecích bodů v Evropě.", "Live status and occupancy history of over half a million public charging points in Europe.")}</p>
          <span class="more">{t("Více o datech nabíječek", "More about charger data")}</span></div>
      </a>
      <a class="p-card" href="{L("/navi/")}">
        <div class="shot">{shot("navi-3d", "3D navigace Navi", "Navi 3D navigation", small=True, bare=True)}</div>
        <div class="body">{status("pilot", "Pilotní provoz", "Pilot")}<h3>Navi</h3>
          <p>{t("3D navigace pro Česko s plánem nabíjení pro elektromobily a radary, bez placených mapových služeb.", "3D navigation for Czechia with EV charging plans and speed cameras, without paid map services.")}</p>
          <span class="more">{t("Více o Navi", "More about Navi")}</span></div>
      </a>
    </div>
    {'<p class="note">Mobilní aplikace: <a href="/zkousky-finance/">Zkoušky nanečisto: finance</a>, příprava na odborné zkoušky ČNB z pojištění, investic a spotřebitelského úvěru. <a href="/zkousky-autoskola/">Testy na řidičák 2027</a>: deset otázek z nového znění na zkoušku.</p>' if LANG == "cs" else ""}
  </div>
</section>
{cta_band("Ukážeme vám, co AI zvládne u vás", "We’ll show you what AI can do for you",
          "Projdeme vaše procesy, tikety a systémy a navrhneme první nasazení. Úvodní konzultace je nezávazná.",
          "We go through your processes, tickets and systems and propose a first deployment. The first consultation is free of obligation.")}'''
    website = {"@context": "https://schema.org", "@type": "WebSite", "name": "RS s.r.o.", "url": SITE + "/",
               "inLanguage": LANG, "publisher": {"@id": SITE + "/#org"}}
    return body, [website]


# ================================================================ AI automatizace

def ai_automation():
    rows = [
        ("Znalostní platforma nad kódem", "Code knowledge platform", "Znalost systému psaná AI a ověřená, analýza dopadu změn", "AI-written, verified system knowledge and change impact analysis", "ok", None, "/ai-agenti/"),
        ("Autonomní vývojový tým", "Autonomous dev team", "AI agenti dovedou tiket až k otestované větvi s kódem", "AI agents taking a ticket to a tested code branch", "pilot", None, "/ai-agenti/#tym"),
        ("Týmový AI asistent", "Team AI assistant", "AI kolega v chatu: pipeline, pull requesty, tikety", "An AI colleague in chat: pipelines, pull requests, tickets", "ok", None, "#asistent"),
        ("Analýza tiketů", "Ticket analysis", "Automatická analýza incidentů a požadavků, přehled SLA", "Automated analysis of incidents and requests, SLA overview", "ok", None, "#tikety"),
        ("Reporty trasovatelnosti", "Traceability reporting", "Automatické reporty požadavek → test → vývoj", "Automated requirement → test → development reports", "ok", None, "#trasovatelnost"),
        ("Vlastní MCP servery", "In-house MCP servers", "Bezpečný přístup AI k office nástrojům, tiketům, DevOps a znalostem", "Secure AI access to office tools, ticketing, DevOps and knowledge", "ok", ("V provozu, 10+ serverů", "In production, 10+ servers"), "/integrace/"),
        ("Hlasová linka", "Voice line", "AI přijímá hlášení chyb po telefonu", "AI takes bug reports by phone", "proto", None, "#dalsi"),
    ]
    tr = "".join(
        f'<tr><th scope="row"><a href="{L(href) if href.startswith("/") else href}">{t(a, b)}</a></th><td>{t(c, d)}</td>'
        f'<td>{status(k, *(lbl or (None, None)))}</td></tr>'
        for a, b, c, d, k, lbl, href in rows)
    faq_html, faq_ld = faq([
        ("Co přesně je AI automatizace firemních procesů?", "What exactly is AI automation of business processes?",
         "Nasazení AI agentů a asistentů, kteří dělají konkrétní práci v systémech, které už používáte: analyzují tikety, hlídají pipeline, píšou dokumentaci z kódu nebo připravují reporty. Člověk schvaluje vše, co jde ven.",
         "Deploying AI agents and assistants that do specific work in the systems you already use: they analyse tickets, watch pipelines, write documentation from code or prepare reports. A human approves everything that goes out."),
        ("Jak chráníte firemní data?", "How do you protect company data?",
         "Modely běží ve vlastních nasazeních v EU pod firemní licencí, pro nejcitlivější data i jako privátní model ve vašem cloudu. AI pracuje pod identitou konkrétního uživatele a vidí jen to, k čemu má on oprávnění.",
         "Models run in your own EU deployments under a company licence, and for the most sensitive data as a private model in your own cloud. AI works under the identity of a specific user and sees only what that user is allowed to see."),
        ("Smí AI něco změnit sama?", "Can AI change anything on its own?",
         "Ne. Každý e-mail, externí komentář nebo pull request musí schválit člověk. AI nesmí mazat, mergovat ani pushovat do hlavní větve a autonomním agentům lze zapisovací nástroje vypnout úplně.",
         "No. Every email, external comment or pull request must be approved by a human. AI may not delete, merge or push to the main branch, and write tools can be switched off entirely for autonomous agents."),
        ("Kolik to stojí a jak náklady uhlídáte?", "What does it cost and how do you keep costs under control?",
         "Každé volání modelu se účtuje na pracovní položku a roli a agenti mají rozpočtovou brzdu. Router posílá jednoduché dotazy levnějšímu modelu a složitou analýzu nejsilnějšímu. Cenu nasazení stanovíme po úvodní analýze.",
         "Every model call is accounted per work item and role, and agents have a budget brake. A router sends simple questions to a cheaper model and complex analysis to the strongest one. We price a deployment after the initial analysis."),
        ("Jak začít?", "How do we start?",
         "Krátkou konzultací. Projdeme vaše procesy, tikety a systémy, vybereme oblast s největší úsporou času a první nasazení postavíme na vašich datech.",
         "With a short consultation. We go through your processes, tickets and systems, pick the area with the biggest time savings and build the first deployment on your data."),
    ])
    body = page_hero(("Služby", "Services"),
                     ("AI automatizace pro provoz a vývoj softwaru", "AI automation for software operations and development"),
                     None,
                     ("Náš provozní tým používá AI jako součást běžné práce: vlastní agentní platformu nad zdrojovým kódem, AI asistenta v týmovém chatu a CI/CD, automatickou analýzu tiketů a sadu vlastních integrací, které dávají AI řízený přístup do firemních systémů. Všechno běží ve vlastním cloudu, pod firemními identitami a se schválením člověka u každého kroku, který opouští tým. Totéž postavíme u vás.",
                      "Our operations team uses AI as part of everyday work: our own agentic platform on top of the source code, an AI assistant in team chat and CI/CD, automated ticket analysis, and a set of in-house integrations that give AI controlled access to company systems. Everything runs in our own cloud, under company identities, with human approval for every step that leaves the team. We will build the same for you.")) + f'''
<section>
  <div class="wrap">
    {stats()}
    <div class="sec-head" style="margin-top:48px"><h2>{t("Přehled", "Overview")}</h2></div>
    <div class="table-wrap"><table class="data-table">
      <thead><tr><th scope="col">{t("Oblast", "Area")}</th><th scope="col">{t("Co přináší", "What it delivers")}</th><th scope="col">{t("Stav", "Status")}</th></tr></thead>
      <tbody>{tr}</tbody>
    </table></div>
  </div>
</section>

<section id="asistent">
  <div class="wrap">
    <div class="sec-head">
      <h2>{t("AI asistent v týmovém chatu a DevOps", "AI assistant in team chat and DevOps")}</h2>
      <p>{t("Člen týmu, kterého může kdokoli zmínit v týmovém chatu nebo mu napsat přímo. Jedná pod vlastní servisní identitou, takže nepotřebuje osobní hesla ani tokeny.",
            "A team member anyone can mention in team chat or message directly. It acts under its own service identity, so it needs no personal passwords or tokens.")}</p>
    </div>
    {features([
        ("DevOps", "DevOps",
         "Rozbité pipeline s analýzou příčiny (selhané kroky, konec logu, commity od posledního úspěšného běhu) a stav pull requestů napříč desítkami projektů.",
         "Failed pipelines with root-cause analysis (failed steps, end of log, commits since the last good run) and pull request status across dozens of projects."),
        ("Tikety", "Tickets",
         "Hlídá nové interní tikety, analyzuje je a navrhne řešení jako komentář, nebo rovnou jako rozpracovaný pull request s opravou.",
         "Watches new internal tickets, analyses them and proposes a solution as a comment, or directly as a draft pull request with a fix."),
        ("Model podle obtížnosti", "Model choice by difficulty",
         "Router posílá jednoduché dotazy levnému modelu a složitou analýzu nejsilnějšímu. Typická odpověď přijde během sekund.",
         "A router sends simple questions to a cheap model and complex analysis to the strongest one; a typical answer arrives within seconds."),
        ("Dohled", "Oversight",
         "Každý zápis (komentář, pull request) jde nejdřív ke schválení odpovědné osobě.",
         "Every write (comment, PR) first goes to a responsible person for approval."),
        ("Všechno je zalogované", "Everything is logged",
         "Dashboard ukazuje, kdo asistenta používá a jak, co odpověděl a kolik to stálo.",
         "A dashboard shows who uses the assistant and how, what it answered and what it cost."),
    ])}
  </div>
</section>

<section id="tikety">
  <div class="wrap">
    <div class="sec-head">
      <h2>{t("AI analýza tiketů a přehled SLA", "AI ticket analysis and SLA overview")}</h2>
      <p>{t("AI tikety analyzuje proti kódu, datům a historii. Analytik dostane hotovou hypotézu i s důkazy.",
            "AI analyses tickets against code, data and history. The analyst receives a ready hypothesis with the evidence.")}</p>
    </div>
    {features([
        ("Analýza incidentů", "Incident analysis",
         "Podle produktu a nasazení AI vybere správný stack a repozitář, projde kód, dokumentaci a data přes přístup jen pro čtení a připraví analýzu příčiny, odhad pracnosti nebo návrh odpovědi. Takhle vznikají výkonnostní analýzy, RCA i vyšetřování ztráty dat.",
         "Based on product and deployment, AI picks the right stack and repository, goes through code, documentation and data via read-only access, and prepares a root-cause analysis, an effort estimate or a draft reply. Performance analyses, RCAs and data-loss investigations are produced this way."),
        ("Automatická triáž", "Automated triage",
         "Nové tikety se kontrolují každých 15 minut. AI připraví řešení a po schválení ho vloží do tiketu.",
         "New tickets are checked every 15 minutes; AI prepares a solution and posts it to the ticket after approval."),
        ("SLA dashboard", "SLA dashboard",
         "Přehled všech tiketů týmu a SLA času podle servisního kalendáře každé smlouvy. Páruje interní a externí dvojčata tiketů, měří první reakci a obnovuje se každých 15 minut.",
         "An overview of all team tickets and SLA time according to each contract’s service calendar. It pairs internal and external twin tickets, measures first response and refreshes every 15 minutes."),
    ])}
  </div>
</section>

<section id="trasovatelnost">
  <div class="wrap split">
    <div class="sec-head" style="margin:0">
      <h2>{t("Reporty trasovatelnosti jedním klikem", "Traceability reports in one click")}</h2>
      <p>{t("Desktopová aplikace sestaví z tiketovacího systému report trasovatelnosti a publikuje ho na wiki s živými odkazy na interní i externí tikety. Ručně to trvá dny, nástroj to zvládne za minuty. Aplikace vznikla s pomocí AI a přihlašuje se bezpečně přes OAuth (PKCE).",
            "A desktop application builds traceability reports from the ticketing system and publishes them to the wiki with live links to internal and external tickets. By hand this takes days; the tool does it in minutes. The application was built with AI assistance and signs in securely via OAuth (PKCE).")}</p>
    </div>
    {flow([
        ("Položka specifikace", "Specification item", "požadavek ze specifikace", "a requirement from the specification"),
        ("Testovací případ", "Test case", "co ho ověřuje", "what verifies it"),
        ("Vývojové úkoly", "Development tasks", "co ho implementuje", "what implements it"),
        ("Report na wiki", "Wiki report", "živé odkazy na tikety", "live links to tickets"),
    ])}
  </div>
</section>

<section id="dalsi">
  <div class="wrap">
    <div class="sec-head"><h2>{t("Další nasazení", "Other deployments")}</h2></div>
    {features([
        ("Hlasová linka", "Voice line",
         "Zákazník nahlásí chybu telefonem v několika jazycích a AI z hovoru udělá strukturovaný tiket. Postaveno na hlasovém modelu v reálném čase, hovor trvá 3–4 minuty.",
         "A customer reports a bug by phone in several languages, and AI turns the call into a structured ticket. Built on a real-time voice model; a call takes 3–4 minutes.", ("prototyp", "prototype")),
        ("Týmová znalostní báze", "Team knowledge base",
         "Služba ve stylu NotebookLM nad cloudovým vyhledáváním. Tým nahraje podklady a AI z nich odpovídá s citací zdrojů.",
         "A NotebookLM-style service on cloud search. The team uploads material, and AI answers from it with source citations."),
        ("LLM wiki", "LLM wiki",
         "Znalosti posbírané z pracovních relací s AI. Každou noc se z nich automaticky vytáhnou a zařadí nová zjištění, takže jednou vyřešený problém už nikdo neřeší znovu.",
         "Compiled knowledge from working AI sessions. New findings are extracted and filed automatically every night, so a problem solved once is never re-derived."),
        ("Sdílené dovednosti (skills)", "Shared skills",
         "Zkušenosti týmu sepsané jako verzované instrukce pro AI: kam směrovat požadavky, jak postupovat při RCA, jak se dostat do prostředí.",
         "Team know-how written down as versioned instructions for AI: where to route requests, how to run an RCA, how to reach each environment."),
        ("Stále běžící pracovní agent", "Always-on work agent",
         "Agent na firemním cloudovém VM s webovým rozhraním a SSO. Sestaví přehled týmu, připraví koncepty a pracuje s office nástroji a tikety v režimu jen pro čtení nebo se schválením.",
         "An agent on a company cloud VM with a web interface and SSO. It compiles a team overview, prepares drafts and works with office tools and ticketing in read-only or approval-gated mode."),
        ("Privátní LLM", "Private LLM",
         "Open-source model na serverless GPU ve vlastním cloudu pro data, která nesmí opustit váš tenant. Platí se jen za dobu běhu.",
         "An open-source model on serverless GPUs in your own cloud, for data that must not leave your tenant; you pay only while it runs."),
        ("Monitoring", "Monitoring",
         "Monitoring provozovaných systémů s metrikami, logy a alerty, vyvinutý s pomocí AI.",
         "Monitoring for operated systems with metrics, logs and alerts, developed with AI.", ("prototyp", "prototype")),
    ])}
  </div>
</section>

<section id="principy">
  <div class="wrap split">
    <div class="sec-head" style="margin:0">
      <h2>{t("Jak to děláme", "How we do it")}</h2>
      <p>{t("Podle těchto pravidel AI provozujeme u sebe a stejně je nastavíme u vás.", "We run AI by these rules ourselves and set up the same ones for you.")}</p>
    </div>
    {principles()}
  </div>
</section>
{faq_html}
''' + cta_band("Kde vám AI ušetří nejvíc času?", "Where would AI save you the most time?",
               "Napište, co řešíte. Na konzultaci vybereme první nasazení a ukážeme, jak u nás běží.",
               "Tell us what you are working on. In a consultation we pick a first deployment and show you how it runs with us.")
    ld = [faq_ld, service_ld("ai-automatizace/index.html", t("AI automatizace", "AI automation"),
                             t("AI asistent v týmovém chatu a CI/CD, AI analýza tiketů a SLA přehled, reporty trasovatelnosti, hlasová linka, privátní LLM.",
                               "AI assistant in team chat and CI/CD, AI ticket analysis and SLA overview, traceability reporting, voice line, private LLM."))]
    return body, ld


# ================================================================ AI agenti

def ai_agents():
    faq_html, faq_ld = faq([
        ("Nahradí AI agenti vývojáře?", "Will AI agents replace developers?",
         "Ne. Převezmou rutinu: hledání v kódu, dokumentaci, první návrh a testy. Vývojář dostane hotový podklad a o tom, co se dostane do kódu, rozhoduje on.",
         "No. They take over the routine work: searching the code, documentation, a first draft and tests. The developer gets a ready basis and decides what goes into the code."),
        ("Pro jaké technologie platforma funguje?", "Which technologies does the platform support?",
         "Dnes běží nad rozsáhlým systémem mikroslužeb v .NET, kde graf kódu staví statická analýza Roslyn. Pro jiné technologie analýzu přizpůsobíme na míru.",
         "Today it runs on a large .NET microservice system, where the code graph is built by Roslyn static analysis. For other technologies we adapt the analysis."),
        ("Jak víte, že dokumentace od AI sedí?", "How do you know the AI documentation is right?",
         "Každý výstup kontrolují tři nezávislí ověřovací agenti proti kódu: fakta, úplnost pokrytí a test, jestli by se služba dala z dokumentace znovu postavit. Když se později najde nesoulad, AI ho ověří a znalost opraví.",
         "Every output is checked by three independent verifier agents against the code: facts, completeness of coverage and a test of whether the service could be rebuilt from the documentation. If a discrepancy turns up later, AI checks it and corrects the knowledge."),
        ("Kde platforma běží?", "Where does the platform run?",
         "Na vlastní cloudové infrastruktuře s firemním SSO, modely jsou vlastní nasazení v EU. U vás ji postavíme ve vašem cloudu.",
         "On our own cloud infrastructure with company SSO; the models are our own EU deployments. For you, we build it in your cloud."),
    ])
    body = page_hero(("Služby", "Services"),
                     ("Agentní platforma nad zdrojovým kódem", "An agentic platform on top of your source code"),
                     ("Odpovědi vycházejí přímo z kódu.", "Answers come straight from the code."),
                     ("Vlastní platforma udělá z kódu velkého mikroslužbového systému ověřenou znalostní bázi a nad ní pracují AI agenti. Odpoví, jak daná věc funguje a co ovlivní plánovaná změna. Ze stejných dat vychází i autonomní vývojový tým AI agentů.",
                      "Our own platform turns the code of a large microservice system into a verified knowledge base, and AI agents work on top of it. It answers how something works and what a planned change will affect. An autonomous team of AI agents works from the same data.")) + f'''
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Jak platforma funguje", "How the platform works")}</h2></div>
    {flow([
        ("Kód a historie Gitu", "Code and Git history", "desítky služeb, stovky API endpointů", "dozens of services, hundreds of API endpoints"),
        ("Graf kódu", "Code graph", "statická analýza Roslyn: volání, závislosti, vazby změn", "Roslyn static analysis: calls, dependencies, change coupling"),
        ("Specializovaní agenti", "Specialised agents", "technický redaktor, business analytik, editor, reviewer", "technical writer, business analyst, editor, reviewer"),
        ("Tři ověřovatelé", "Three verifiers", "fakta, úplnost a rekonstrukce služby", "facts, completeness and a service rebuild"),
        ("Ověřená znalost", "Verified knowledge", "karty funkcí, business pohledy, dopad změn", "function cards, business views, change impact"),
        ("Přes MCP k lidem a AI", "Via MCP to people and AI", "nalezený nesoulad se ověří a opraví", "found discrepancies are checked and corrected"),
    ], ("Když kdokoli najde nesoulad, AI ho ověří proti kódu a znalost se opraví.",
        "When anyone finds a discrepancy, AI checks it against the code and the knowledge is corrected."))}
  </div>
</section>

<section id="platforma">
  <div class="wrap">
    <div class="sec-head"><h2>{t("Co platforma umí", "What the platform does")}</h2></div>
    {features([
        ("Graf kódu", "Code graph",
         "Statická analýza (Roslyn) projde desítky služeb včetně stovek API endpointů, konzumentů zpráv, plánovaných úloh a konfigurace a sestaví graf volání a závislostí. Přidá i vazby změn z historie Gitu.",
         "Static analysis (Roslyn) walks dozens of services (hundreds of API endpoints, message consumers, scheduled jobs, configuration) and builds a call and dependency graph, including change coupling from Git history."),
        ("Karty funkcí a business pohledy", "Function cards and business views",
         "Specializovaní agenti z grafu píšou dokumentaci pro business i vývoj: pravidla, procesní toky a rozdíly mezi variantami nasazení.",
         "Specialised agents write documentation from the graph for both business and engineering: rules, process flows and differences between deployment variants."),
        ("Nezávislé ověření", "Independent verification",
         "Každý výstup kontrolují tři ověřovací agenti: fakta proti kódu, úplnost pokrytí a test, jestli by se služba dala z dokumentace znovu postavit.",
         "Every output is checked by three verifier agents: facts against the code, completeness of coverage, and a test of whether the service could be rebuilt from the documentation."),
        ("Analýza dopadu", "Impact analysis",
         "Z popisu záměru nebo epicu určí dotčené služby, rozhraní a lidi. Při zpětných testech na skutečných epicích našla velkou většinu repozitářů, které se nakonec měnily.",
         "From a description of an intent or an epic, it identifies the affected services, interfaces and people. In backtests on real epics it found the large majority of the repositories that ended up being changed."),
        ("Samoopravná znalost", "Self-correcting knowledge",
         "AI nástroje platformu používají přes MCP. Když kdokoli najde nesoulad, AI ho ověří proti kódu a znalost opraví.",
         "AI tools use the platform over MCP; when anyone finds a discrepancy, AI checks it against the code and the knowledge corrects itself."),
        ("Vlastní infrastruktura", "Own infrastructure",
         "Platforma běží na vlastní cloudové infrastruktuře s firemním SSO, modely jsou vlastní nasazení v EU.",
         "The platform runs on our own cloud infrastructure with company SSO; the models are our own deployments in the EU."),
    ])}
  </div>
</section>

<section id="tym">
  <div class="wrap split">
    <div>
      {status("pilot")}
      <div class="sec-head" style="margin:14px 0 0">
        <h2>{t("Autonomní vývojový tým", "Autonomous dev team")}</h2>
        <p>{t("Tým AI agentů pracuje nad daty platformy: product owner, analytik, vývojář, tester a reviewer. Převezme tiket, navrhne řešení, implementuje ho, otestuje a projde review. Pull request vznikne až po zelených testech, úspěšném review a schválení diffu člověkem. Každá funkce má rozpočet a veškerá spotřeba se účtuje na pracovní položku.",
              "A team of AI agents works on top of the platform’s data: product owner, analyst, developer, tester and reviewer. It takes a ticket, designs a solution, implements it, tests it and runs it through review. A pull request is opened only after green tests, a passed review and a human approving the diff. Every feature has a budget, and all usage is accounted per work item.")}</p>
      </div>
    </div>
    {agent_card()}
  </div>
</section>
{faq_html}
''' + cta_band("Chcete platformu nad svým kódem?", "Want the platform on your code?",
               "Ukážeme, jak funguje, a navrhneme pilot na jedné části vašeho systému.",
               "We’ll show you how it works and propose a pilot on one part of your system.")
    ld = [faq_ld, service_ld("ai-agenti/index.html", t("AI agenti nad zdrojovým kódem", "AI agents on top of source code"),
                             t("Agentní znalostní platforma nad kódem, analýza dopadu změn a autonomní vývojový tým AI agentů se schválením člověkem.",
                               "Agentic knowledge platform on top of source code, change impact analysis and an autonomous AI dev team with human approval."))]
    return body, ld


# ================================================================ Integrace a MCP

def integrations():
    servers = [
        ("Týmový chat", "Team chat", "chaty, kanály, soubory, nahrávky a přepisy schůzek", "chats, channels, files, meeting recordings and transcripts"),
        ("Pošta a kalendář", "Mail and calendar", "e-maily, kalendář, kontakty", "email, calendar, contacts"),
        ("Dokumenty", "Documents", "intranetové weby, knihovny, seznamy, soubory", "intranet sites, libraries, lists, files"),
        ("Tikety a wiki", "Ticketing and wiki", "tikety, nástěnky, service desk, wiki stránky (OAuth, žádné API tokeny)", "tickets, boards, service desk, wiki pages (OAuth, no API tokens)"),
        ("Znalostní platforma", "Knowledge platform", "ověřená znalost systému, toky, pravidla, hlášení nesouladů", "verified system knowledge, flows, rules, discrepancy reports"),
        ("Týmová znalostní báze", "Team knowledge base", "sémantické vyhledávání v podkladech týmu s citacemi", "semantic search over team material with citations"),
        ("Obnova přihlášení", "Sign-in renewal", "tichá obnova přihlášení přes firemní SSO, bez hesel", "silent sign-in renewal via company SSO, no passwords"),
    ]
    tr = "".join(f'<tr><th scope="row">{t(a, b)}</th><td>{t(c, d)}</td></tr>' for a, b, c, d in servers)
    faq_html, faq_ld = faq([
        ("Co je MCP server?", "What is an MCP server?",
         "Služba, přes kterou AI pracuje s firemním systémem podle standardu Model Context Protocol. Určuje, co AI smí dělat (číst tikety, hledat v dokumentech, připravit koncept odpovědi), a provádí to pod identitou konkrétního uživatele.",
         "A service through which AI works with a company system, following the Model Context Protocol standard. It defines what AI may do (read tickets, search documents, prepare a draft reply) and does it under a specific user’s identity."),
        ("Uvidí AI data, ke kterým uživatel nemá přístup?", "Will AI see data the user has no access to?",
         "Ne. Všechny servery běží pod identitou konkrétního uživatele a respektují jeho oprávnění.",
         "No. All servers run under the identity of a specific user and respect that user’s permissions."),
        ("Proč nestačí hotové konektory?", "Why aren’t off-the-shelf connectors enough?",
         "Často nepokrývají potřebné akce nebo vyžadují přihlášení, které firemní bezpečnost nepovoluje, typicky dlouhodobé API tokeny. Naše servery používají OAuth a SSO.",
         "They often don’t cover the actions you need or require a sign-in method company security doesn’t permit, typically long-lived API tokens. Our servers use OAuth and SSO."),
        ("Děláte i integrace bez AI?", "Do you also build integrations without AI?",
         "Ano. Propojujeme systémy přes API, stavíme pravidelný sběr a čištění dat a reporty. Na tom stojí i naše vlastní datové produkty.",
         "Yes. We connect systems via APIs, build regular data collection and cleaning, and reporting. Our own data products are built on exactly that."),
    ])
    body = page_hero(("Služby", "Services"),
                     ("Integrace a MCP servery", "Integrations and MCP servers"),
                     ("Přístup AI do firemních systémů pod kontrolou IT.", "AI access to company systems, controlled by IT."),
                     ("MCP (Model Context Protocol) je standard, přes který AI bezpečně používá firemní systémy. Vlastní servery stavíme tam, kde hotové konektory nestačí nebo by vyžadovaly nepovolený způsob přihlášení. V provozu jich máme přes deset.",
                      "MCP (Model Context Protocol) is the standard through which AI uses company systems securely. We build our own servers where off-the-shelf connectors fall short or would require a non-permitted sign-in method. We run more than ten of them in production.")) + f'''
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Naše MCP servery", "Our MCP servers")}</h2>
      <p>{t("Co přes ně AI smí používat:", "What AI can access through them:")}</p></div>
    <div class="table-wrap"><table class="data-table">
      <thead><tr><th scope="col">{t("Server", "Server")}</th><th scope="col">{t("K čemu dává AI přístup", "What it gives AI access to")}</th></tr></thead>
      <tbody>{tr}</tbody>
    </table></div>
  </div>
</section>

<section>
  <div class="wrap split">
    <div class="sec-head" style="margin:0">
      <h2>{t("Bezpečnost", "Security")}</h2>
      <p>{t("Integrace stavíme tak, aby prošly bezpečnostním auditem.", "We build integrations to pass a security review.")}</p>
    </div>
    <ul class="points">
      <li><strong>{t("Identita konkrétního uživatele", "A specific user’s identity")}</strong><span>{t("Všechny servery běží pod jeho identitou a respektují jeho oprávnění.", "All servers run under that user’s identity and respect their permissions.")}</span></li>
      <li><strong>{t("Zápis jde vypnout", "Writes can be switched off")}</strong><span>{t("Autonomním agentům lze zapisovací nástroje vypnout plošně.", "Write tools can be disabled across the board for autonomous agents.")}</span></li>
      <li><strong>{t("OAuth a SSO, žádné tokeny", "OAuth and SSO, no tokens")}</strong><span>{t("Žádné API tokeny v kódu ani sdílená hesla, tajemství v trezoru klíčů.", "No API tokens in code and no shared passwords; secrets in a key vault.")}</span></li>
      <li><strong>{t("Data v EU", "Data in the EU")}</strong><span>{t("Modely ve vlastních nasazeních v EU, citlivá data neopustí schválené prostředí.", "Models in your own EU deployments; sensitive data never leaves the approved environment.")}</span></li>
    </ul>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="sec-head">
      <h2>{t("Klasické integrace a datové toky", "Classic integrations and data pipelines")}</h2>
      <p>{t("Integrace stavíme i bez AI. Například naše Data nabíječek EU každých pět minut stahují živý stav z otevřených zdrojů z více než deseti zemí a čistí duplicity.",
            "We build integrations without AI too. Our EU Charger Data, for example, collects live status from open sources in more than ten countries every five minutes and removes duplicates.")}</p>
    </div>
    {features([
        ("Propojení systémů a API", "Connecting systems and APIs", "Propojíme aplikace, které si dnes data nepředávají, a dáme jim stabilní API.", "We connect applications that don’t talk to each other today and give them a stable API."),
        ("Sběr a čištění dat", "Data collection and cleaning", "Pravidelné stahování z veřejných i firemních zdrojů, kontrola licencí, odstranění duplicit.", "Regular collection from public and company sources, licence checks, deduplication."),
        ("Reporty a dashboardy", "Reports and dashboards", "Přehledy, které se obnovují samy, například SLA podle smluvního kalendáře.", "Overviews that refresh themselves, such as SLA by contract calendar."),
    ])}
  </div>
</section>
{faq_html}
''' + cta_band("Potřebujete napojit AI na své systémy?", "Need to connect AI to your systems?",
               "Řekněte nám, se kterými systémy pracujete, a navrhneme bezpečnou integraci.",
               "Tell us which systems you work with and we’ll propose a secure integration.")
    ld = [faq_ld, service_ld("integrace/index.html", t("Integrace systémů a MCP servery", "System integrations and MCP servers"),
                             t("Vlastní MCP servery pro bezpečný přístup AI k firemní poště, chatu, dokumentům, tiketům a znalostem, integrace přes API a sběr dat.",
                               "In-house MCP servers for secure AI access to company mail, chat, documents, tickets and knowledge; API integrations and data collection."))]
    return body, ld


# ================================================================ Produkty

def product_hero(status_cs, status_en, name_cs, name_en, sub_cs, sub_en, lede_cs, lede_en, img, alt_cs, alt_en, cap_cs, cap_en):
    return f'''<section class="page-hero">
  <div class="wrap ph-grid">
    <div class="ph-text">
      <div class="crumb"><a href="{L("/")}">{t("Úvod", "Home")}</a> / {t("Produkty", "Products")}</div>
      {status("pilot", status_cs, status_en)}
      <h1>{t(name_cs, name_en)}</h1>
      <p class="sub">{t(sub_cs, sub_en)}</p>
      <p class="lede">{t(lede_cs, lede_en)}</p>
      <div class="actions">
        <a class="btn btn-primary" href="{mailto(name_cs + " – ukázka", name_en + " – demo")}">{t("Domluvit ukázku", "Book a demo")}</a>
        <a class="btn btn-outline" href="{L("/spoluprace/")}">{t("Možnosti spolupráce", "Ways to work together")}</a>
      </div>
    </div>
    <figure class="fig hero-shot">{shot(img, alt_cs, alt_en, eager=True)}<figcaption>{t(cap_cs, cap_en)}</figcaption></figure>
  </div>
</section>'''


def next_links(current):
    out = []
    for key, href, cs, en, scs, sen in PRODUCTS:
        if key == current:
            continue
        out.append(f'<a href="{L(href)}"><small>{t(scs, sen)}</small><strong>{t(cs, en)}</strong></a>')
    return f'<section><div class="wrap"><div class="sec-head"><h2>{t("Další produkty", "Other products")}</h2></div><div class="next">{"".join(out)}</div></div></section>'


def grid():
    return product_hero(
        "Prototyp, použitelný na ukázky", "Prototype, ready for demos",
        "Grid Intelligence", "Grid Intelligence",
        "Mapa kapacit a vedení elektrické sítě", "Map of power grid capacity and lines",
        "Ukazuje, kde má distribuční a přenosová soustava volnou kapacitu pro novou výrobu, úložiště nebo odběr. Data se pravidelně stahují z toho, co provozovatelé sítí sami zveřejňují, a skládají se na jednu mapu Česka, Rakouska a Slovenska.",
        "Shows where the distribution and transmission grid has room for new generation, storage or load. Data is collected regularly from what grid operators publish themselves and combined into one map of Czechia, Austria and Slovakia.",
        "grid-kapacita", "Kapacita pro připojení výroby na vysokém napětí v Česku, Rakousku a na Slovensku",
        "Medium-voltage connection capacity for generation in Czechia, Austria and Slovakia",
        "Kapacita pro připojení nové výroby na vysokém napětí, barevně od vysoké po nedostupnou.",
        "Connection capacity for new generation at medium voltage, coloured from high to unavailable.") + f'''
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Co umí", "What it does")}</h2></div>
    {features([
        ("Kapacita podle napěťové hladiny", "Capacity by voltage level", "Od nízkého po zvlášť vysoké napětí, pro výrobu, úložiště i odběr, s výhledem do let 2030–2036.", "From low to extra-high voltage, for generation, storage and load, with an outlook to 2030–2036."),
        ("Síť na jedné mapě", "The whole grid on one map", "Vedení, kabely, rozvodny, transformátory a elektrárny ze tří zemí.", "Lines, cables, substations, transformers and power plants from three countries."),
        ("Odstávky a změny", "Outages and changes", "Plánované a probíhající odstávky a změny v datech provozovatelů.", "Planned and current outages, and changes in operators’ data."),
        ("Detail místa", "Location detail", "Zveřejněná kapacita v bodě, nejbližší rozvodny, odhad napájecí cesty a spolehlivost sítě.", "Published capacity at a point, nearest substations, estimated supply path and grid reliability."),
        ("Zdroje u každého údaje", "Sources for every figure", "U dat je uvedeno, odkud pocházejí a k jakému datu platí.", "Every figure shows where it comes from and when it was valid."),
        ("API", "API", "Napojení na vlastní systémy a analýzy.", "Connect it to your own systems and analyses."),
    ])}
  </div>
</section>
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Jak to vypadá", "What it looks like")}</h2></div>
    <div class="figs">
      {fig("grid-detail", "Detail místa v Brně: zveřejněná kapacita podle napěťových hladin a nejbližší rozvodny.", "A point in Brno: published capacity by voltage level and the nearest substations.", cls="wide")}
      {fig("grid-sit", "Vedení a rozvodny; čím jasnější a širší čára, tím vyšší napětí.", "Lines and substations; brighter and wider means higher voltage.", small=True)}
      {fig("grid-odstavky", "Plánované odstávky zveřejněné provozovateli.", "Planned outages published by the operators.", small=True)}
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Pro koho", "Who it’s for")}</h2></div>
    {for_list([
        ("Developeři FVE a úložišť", "Solar and storage developers", "výběr lokality s volnou kapacitou", "picking sites with spare capacity"),
        ("Nabíjecí huby a průmysl", "Charging hubs and industry", "kde je síť připravená na nový odběr", "where the grid can take new load"),
        ("Obce a regiony", "Municipalities and regions", "územní plánování a energetické koncepce", "spatial and energy planning"),
        ("Poradci a projektanti", "Consultants and engineers", "rychlý první odhad před žádostí o připojení", "a quick first check before a connection request"),
    ])}
    <p class="note">{t("Údaje pocházejí z veřejně dostupných dat provozovatelů (ČEZ Distribuce, EG.D, PREdistribuce, ČEPS a provozovatelů v Rakousku a na Slovensku) a z OpenStreetMap. Nenahrazují oficiální vyjádření provozovatele k připojení.",
           "Figures come from operators’ publicly available data (ČEZ Distribuce, EG.D, PREdistribuce, ČEPS and operators in Austria and Slovakia) and from OpenStreetMap. They do not replace an operator’s official connection assessment.")}</p>
  </div>
</section>
''' + next_links("grid") + cta_band("Chcete vidět vaše území?", "Want to see your area?", "Ukážeme kapacitu a síť přímo pro lokality, které řešíte.", "We’ll show capacity and the grid for the sites you’re working on.", consult=False)


def chargers():
    return product_hero(
        "Prototyp, sběr dat běží", "Prototype, data collection running",
        "Data nabíječek EU", "EU Charger Data",
        "Historie obsazenosti veřejných nabíječek", "Occupancy history of public chargers",
        "Každých pět minut zjišťuje z otevřených zdrojů, které veřejné nabíječky jsou volné, obsazené nebo mimo provoz, a ukládá historii. Z ní je vidět, kdy a kde bývají nabíječky plné. Dnes přes půl milionu nabíjecích bodů z více než deseti evropských zemí.",
        "Every five minutes it checks open data sources to see which public chargers are free, occupied or out of service, and stores the history. That shows when and where chargers tend to be full. Currently over half a million charging points from more than ten European countries.",
        "nabijecky-prehled", "Přehled stavu nabíjecích bodů po zemích", "Status of charging points by country",
        "Živý stav nabíjecích bodů celkem a po zemích.", "Live status of charging points in total and by country.") + f'''
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Co umí", "What it does")}</h2></div>
    {features([
        ("Živý stav i historie", "Live status and history", "Po jednotlivých nabíjecích bodech, bez duplicit mezi zdroji.", "Per charging point, deduplicated across sources."),
        ("Mapa s filtry", "Map with filters", "Podle země, provozovatele, výkonu a stavu lokality.", "By country, operator, power and site status."),
        ("Grafy obsazenosti", "Occupancy charts", "Vývoj v čase a nejvytíženější hodiny podle zemí.", "Trends over time and busiest hours by country."),
        ("Hlídání licencí", "Licence tracking", "U každého zdroje je známo, za jakých podmínek se smí data použít.", "For every source we know the terms under which its data may be used."),
        ("Export DATEX II", "DATEX II export", "Evropský formát pro výměnu dopravních dat.", "The European format for exchanging traffic data.", True),
        ("Data českých provozovatelů", "Czech operators’ data", "Připravujeme žádosti o data podle nařízení AFIR.", "We are preparing data requests under the AFIR regulation.", True),
    ])}
  </div>
</section>
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Jak to vypadá", "What it looks like")}</h2></div>
    <div class="figs">
      {fig("nabijecky-mapa", "Nabíjecí lokality v Evropě s filtry.", "Charging locations across Europe with filters.", cls="wide")}
      {fig("nabijecky-grafy", "Podíl obsazených bodů v čase podle zemí.", "Share of occupied points over time by country.", small=True, cls="wide")}
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Pro koho", "Who it’s for")}</h2></div>
    {for_list([
        ("Provozovatelé nabíjecích sítí", "Charging network operators", "srovnání vytížení a plánování rozšíření", "benchmarking load and planning expansion"),
        ("Města a kraje", "Cities and regions", "kde nabíječky chybí a kde jsou přetížené", "where chargers are missing or overloaded"),
        ("Navigace a flotily", "Navigation apps and fleets", "plánování nabíjení podle reálné obsazenosti", "charging plans based on real occupancy"),
        ("Analytici a investoři", "Analysts and investors", "data o využití infrastruktury v čase", "infrastructure utilisation over time"),
    ])}
  </div>
</section>
''' + next_links("nabijecky") + cta_band("Potřebujete data o nabíječkách?", "Need charger data?", "Domluvíme ukázku nebo napojení přes API.", "We’ll arrange a demo or an API connection.", consult=False)


def navi():
    return product_hero(
        "Prototyp, testovací verze", "Prototype, test version",
        "Navi", "Navi",
        "3D navigace pro Českou republiku", "3D navigation for the Czech Republic",
        "Autonavigace s 3D mapou Česka, postavená na otevřených mapových datech a vlastním plánovači tras. Umí plán nabíjení pro elektromobily, hlídá radary a nepotřebuje žádnou placenou mapovou službu.",
        "Car navigation with a 3D map of Czechia, built on open map data and our own route planner. It plans charging for electric cars, warns about speed cameras and needs no paid map service.",
        "navi-3d", "Navi: 3D navigace s pokyny k odbočení a varováním před radarem", "Navi: 3D navigation with turn guidance and a speed camera warning",
        "Simulovaná jízda s pokyny k odbočení, rychlostí a varováním před radarem.", "Simulated drive with turn guidance, speed limit and a speed camera warning.") + f'''
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Co umí", "What it does")}</h2></div>
    {features([
        ("3D mapa a hlasové pokyny", "3D map and voice guidance", "Navigace s jízdními pruhy a plynulým vykreslováním i v telefonu.", "Navigation with lane hints that renders smoothly even on a phone."),
        ("Plán nabíjení pro elektromobily", "Charging plans for EVs", "Podle modelu auta, nabíjecí křivky, teploty a rychlosti, s rezervou a zálohou.", "Based on car model, charging curve, temperature and speed, with a reserve and a backup.", True),
        ("Bezpečnější trasy", "Safer routes", "Volba mezi nejrychlejší trasou a trasou po bezpečnějších silnicích.", "Choose between the fastest route and one on safer roads."),
        ("Radary a úseková měření", "Speed cameras and average speed checks", "Varování s předstihem a aktuální rychlostní limit.", "Advance warnings and the current speed limit."),
        ("Vlastní mapový podklad", "Own map base", "Žádné placené mapové služby, data z OpenStreetMap.", "No paid map services, data from OpenStreetMap."),
        ("Stovky modelů aut", "Hundreds of car models", "Kapacita baterie, nabíjecí výkon a dojezd pro elektromobily na trhu.", "Battery capacity, charging power and range for EVs on the market."),
    ])}
  </div>
</section>
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Jak to vypadá", "What it looks like")}</h2></div>
    <div class="figs">
      {fig("navi-trasa", "Trasa Praha – Brno s volbou bezpečnějších silnic a plánem nabíjení.", "Prague – Brno route with the safer-roads option and a charging plan.", cls="wide")}
    </div>
    <div class="figs figs-3" style="margin-top:32px">
      {fig("navi-plan", "Plán nabíjení: jedna zastávka, odhad stavu baterie v cíli.", "Charging plan: one stop, estimated battery at arrival.")}
      {fig("navi-graf", "Stav baterie a převýšení podél trasy.", "Battery level and elevation along the route.")}
      {fig("navi-auto", "Parametry auta a nabíjecí křivka.", "Car parameters and charging curve.")}
    </div>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Pro koho", "Who it’s for")}</h2></div>
    {for_list([
        ("Flotily s elektromobily", "EV fleets", "spolehlivé plánování služebních cest", "reliable planning of business trips"),
        ("Autopůjčovny a car sharing", "Rentals and car sharing", "navigace pro zákazníky bez zkušeností s EV", "navigation for customers new to EVs"),
        ("Výrobci a prodejci aut", "Car makers and dealers", "navigace pod vlastní značkou", "navigation under your own brand"),
        ("Provozovatelé nabíječek", "Charging operators", "nasměrování řidičů na volné stanice", "guiding drivers to free stations"),
    ])}
  </div>
</section>
''' + next_links("navi") + cta_band("Chcete Navi vyzkoušet?", "Want to try Navi?", "Pošleme odkaz na testovací verzi a projdeme ji s vámi.", "We’ll send a link to the test version and walk you through it.", consult=False)


# ================================================================ Spolupráce, vývoj, kontakt

def coop():
    return page_hero(None, ("Spolupráce", "Partnerships"), None,
                     ("Hledáme firmy, se kterými nasadíme AI automatizaci, i partnery pro naše produkty, společné projekty a dotační výzvy. Začínáme vždy malým, měřitelným krokem.",
                      "We are looking for companies to deploy AI automation with, and for partners for our products, joint projects and grant calls. We always start with a small, measurable step."),
                     buttons=False) + f'''
<section>
  <div class="wrap">
    {features([
        ("Úvodní konzultace", "Initial consultation", "Projdeme vaše procesy, tikety a systémy, ukážeme, jak AI automatizace běží u nás, a vybereme oblast s největší úsporou času.", "We go through your processes, tickets and systems, show how AI automation runs with us, and pick the area with the biggest time savings."),
        ("Pilotní nasazení", "Pilot deployment", "AI asistent, analýza tiketů, platforma nad kódem nebo některý z našich produktů v omezeném provozu, s jasně dohodnutými cíli a rozpočtem.", "An AI assistant, ticket analysis, the code platform or one of our products in limited operation, with clearly agreed goals and budget."),
        ("Dotační a výzkumné projekty", "Grant and research projects", "Do společné žádosti dodáme technické řešení, popis architektury a funkční prototyp jako doklad proveditelnosti.", "For a joint application we supply the technical solution, architecture description and a working prototype as proof of feasibility."),
        ("Provoz a rozvoj", "Operation and growth", "Nasazené řešení provozujeme, měříme jeho přínos i náklady a postupně přidáváme další oblasti.", "We run what we deploy, measure its benefit and cost, and add further areas step by step."),
    ], cls="offer")}
  </div>
</section>
<section>
  <div class="wrap split">
    <div class="sec-head" style="margin:0">
      <h2>{t("Proč s námi", "Why us")}</h2>
      <p>{t("Nabízíme řešení, která sami každý den používáme a můžeme je ukázat naživo.",
            "We offer solutions we use ourselves every day and can show you live.")}</p>
    </div>
    <ul class="points">
      <li><strong>{t("Ověřeno v provozu", "Proven in production")}</strong><span>{t("AI asistent, analýza tiketů i MCP integrace u nás běží v provozu.", "The AI assistant, ticket analysis and MCP integrations run in production with us.")}</span></li>
      <li><strong>{t("Analýza i vývoj v jednom týmu", "Analysis and development in one team")}</strong><span>{t("Od požadavků po provoz, bez předávání mezi dodavateli.", "From requirements to operation, without hand-offs between vendors.")}</span></li>
      <li><strong>{t("Bezpečnost od začátku", "Security from the start")}</strong><span>{t("Firemní identity, data v EU a schválení člověkem u všeho, co jde ven.", "Company identities, data in the EU and human approval for everything that goes out.")}</span></li>
    </ul>
  </div>
</section>
''' + cta_band("Máte nápad na společný projekt?", "Have an idea for a joint project?", "Napište pár vět o tom, čemu se věnujete, a ozveme se.", "Write a few lines about what you do and we’ll get back to you.")


def dev():
    return page_hero(("Služby", "Services"), ("Vývoj aplikací na míru", "Custom software development"), None,
                     ("Webové a mobilní aplikace, integrace a datové služby, vyvíjené s pomocí AI. Stejný tým a postupy jako u našich produktů a AI automatizace nabízíme pro vaše projekty, pro firmy i veřejný sektor.",
                      "Web and mobile apps, integrations and data services, developed with AI assistance. The same team and methods behind our own products and AI automation are available for your projects, for companies and the public sector.")) + f'''
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Co děláme", "What we do")}</h2></div>
    {features([
        ("AI automatizace a agenti", "AI automation and agents", "Asistenti, agenti a automatická analýza tiketů ve vašich systémech.", "Assistants, agents and automated ticket analysis in your systems."),
        ("Aplikace na míru", "Custom applications", "Webové, desktopové a mobilní aplikace pro Android i iOS.", "Web, desktop and mobile apps for Android and iOS."),
        ("Integrace a MCP", "Integrations and MCP", "Propojení systémů, API, sběr dat a bezpečný přístup AI přes MCP.", "Connecting systems, APIs, data collection and secure AI access via MCP."),
        ("Mapy a geodata", "Maps and geodata", "Vlastní mapové podklady, plánování tras a práce s otevřenými daty.", "Own map layers, route planning and work with open data."),
        ("Veřejné zakázky", "Public procurement", "Technická část nabídky, dokumentace a dodávka pro veřejný sektor.", "Technical part of bids, documentation and delivery for the public sector."),
        ("Provoz a správa", "Operation and maintenance", "Monitoring, aktualizace a podpora po nasazení.", "Monitoring, updates and support after launch."),
    ])}
  </div>
</section>
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Jak pracujeme", "How we work")}</h2></div>
    <ol class="steps">
      <li><h3>{t("Analýza", "Analysis")}</h3><p>{t("Zmapujeme potřeby, data a rozsah.", "We map the needs, data and scope.")}</p></li>
      <li><h3>{t("Prototyp", "Prototype")}</h3><p>{t("Rychle postavíme funkční verzi na skutečných datech.", "We quickly build a working version on real data.")}</p></li>
      <li><h3>{t("Vývoj", "Development")}</h3><p>{t("Dotahujeme po krocích, s pravidelnými ukázkami a testy.", "We finish it step by step, with regular demos and tests.")}</p></li>
      <li><h3>{t("Provoz", "Operation")}</h3><p>{t("Nasazení, zaškolení a dlouhodobá podpora.", "Launch, training and long-term support.")}</p></li>
    </ol>
  </div>
</section>
''' + cta_band("Řešíte podobný projekt?", "Working on something similar?", "Popište nám ho, první konzultace je nezávazná.", "Tell us about it; the first consultation is free of obligation.")


def contact():
    return page_hero(None, ("Kontakt", "Contact"), None,
                     ("Napište, co řešíte. Ozveme se a domluvíme krátkou konzultaci nebo ukázku naživo.",
                      "Tell us what you are working on. We’ll get back to you and arrange a short consultation or a live demo."),
                     buttons=False) + f'''
<section style="border-top:0;padding-top:0">
  <div class="wrap contact">
    <div>
      <a class="mail" href="mailto:{MAIL}">{MAIL}</a>
      <div class="actions">
        <a class="btn btn-primary" href="{mailto("Konzultace AI automatizace", "AI automation consultation")}">{t("Domluvit konzultaci", "Book a consultation")}</a>
        <a class="btn btn-outline" href="{mailto("Ukázka produktů", "Product demo")}">{t("Ukázka produktů", "Product demo")}</a>
      </div>
    </div>
    <div class="facts">
      <p><strong>RS s.r.o.</strong><br>Korunní 1208/74<br>101 00 Praha – Vinohrady</p>
      <p>{t("IČO", "Company ID")}: 08873585<br>{t("Zapsaná v obchodním rejstříku vedeném Městským soudem v Praze, oddíl C, vložka 326800.", "Registered in the Commercial Register of the Municipal Court in Prague, section C, file 326800.")}</p>
    </div>
  </div>
</section>'''


# ================================================================ Autoškola nanečisto (jen česky)
# Studio zadání weby/016 (ředitel 27. 12. 2026): lidé hledají testy na řidičák podle znění z 14. 12. 2026, na které zkušební
# místa přecházejí do 15. 1. 2027. Čísla jen z podkladů (studio/zadani/weby/podklady/zkousky-autoskola/fakta.json),
# znění otázek, odpovědí a vět zákona beze změny (zkousky-autoskola/otazky.json je jejich kopie). Ministerstvo nevydává
# zdůvodnění, proto „Co říká zákon“. Dokud aplikace není v Google Play, žádné tlačítko ani datum (AUTOSKOLA_PLAY = None).
AUTOSKOLA_PLAY = None  # po vydání: "https://play.google.com/store/apps/details?id=com.sneg.testy.autoskola&amp;referrer=utm_source%3Dweb%26utm_medium%3Dstranka"
AUTOSKOLA_UPOZORNENI = ("Aplikace není oficiálním produktem Ministerstva dopravy. Nezastupuje žádný státní ani veřejnoprávní "
                        "subjekt. Otázky, odpovědi a obrázky vydalo Ministerstvo dopravy ve Věstníku dopravy; aplikace jejich "
                        "znění nemění.")
# fakta.json → zkousky: (kód, název, otázek v bance, minut, otázek v testu, bodů, hranice)
AUTOSKOLA_ZKOUSKY = [
    ("A", "Motorka", 985, 30, 25, 50, 43),
    ("B", "Osobní auto", 1002, 30, 25, 50, 43),
    ("BE", "Osobní auto s přívěsem", 984, 30, 25, 50, 43),
    ("C", "Nákladní auto", 1031, 30, 25, 50, 43),
    ("CE", "Nákladní auto s přívěsem", 971, 30, 25, 50, 43),
    ("D", "Autobus", 996, 30, 25, 50, 43),
    ("DE", "Autobus s přívěsem", 971, 30, 25, 50, 43),
]


def zkousky_autoskola():
    def snimek(name, alt, cap):
        return (f'<figure class="fig"><div class="frame"><img src="/img/cs/{name}.webp" alt="{alt}" width="540" height="960" '
                f'loading="lazy" decoding="async"></div><figcaption>{cap}</figcaption></figure>')
    if AUTOSKOLA_PLAY:
        akce = f'<div class="actions"><a class="btn btn-primary" href="{AUTOSKOLA_PLAY}" rel="noopener">Stáhnout na Google Play</a></div>'
    else:
        akce = '<p><strong>Aplikaci připravujeme.</strong></p>'
    rows = "".join(f"<tr><th>{k} · {n}</th><td>{b}</td><td>{m} min</td><td>{o}</td><td>{h} z {body}</td></tr>"
                   for k, n, b, m, o, body, h in AUTOSKOLA_ZKOUSKY)
    return f'''<section class="page-hero">
  <div class="wrap">
    <div class="crumb"><a href="/">Úvod</a> / Aplikace</div>
    <h1>Testy na řidičák 2027: vyzkoušej si 10 otázek</h1>
    <p class="lede">Otázky jsou z nového znění, které vydalo Ministerstvo dopravy ve Věstníku dopravy 14. 12. 2026.</p>
    <p class="note">{AUTOSKOLA_UPOZORNENI}</p>
  </div>
</section>

<section id="vyzkousejte">
  <div class="wrap">
    <div class="sec-head"><h2>Zkus si 10 otázek</h2>
      <p>Zdarma přímo tady, bez instalace: deset otázek pro osobní auto (skupina B). Po odpovědi hned uvidíte správnou odpověď a větu zákona, která říká, jak to je.</p></div>
    <div class="kviz" id="kviz" aria-live="polite">
      <noscript><p>Otázky na stránce potřebují zapnutý JavaScript.</p></noscript>
    </div>
    <template id="kviz-konec">
      <p>V aplikaci:</p>
      <ul class="kviz-navic">
        <li>Sedm řidičáků v jedné aplikaci: A, B, BE, C, CE, D a DE. Test losuje jen otázky pro tvoji skupinu.</li>
        <li>Test nanečisto jako v autoškole: 25 otázek, 30 minut, k úspěchu 43 bodů z 50.</li>
        <li>Po chybě vidíš u víc než 370 otázek přesnou větu zákona, která říká, jak to je. Bez výkladů navíc.</li>
      </ul>
      {akce}
    </template>
    <p class="note">Otázky vydalo Ministerstvo dopravy ve Věstníku dopravy, znění platné od 14. 12. 2026. Znění otázek, odpovědí i zákona je beze změny.</p>
  </div>
</section>
<script src="/zkousky-autoskola/vzorek.js" defer></script>

<section id="zmeny">
  <div class="wrap">
    <div class="sec-head"><h2>Co se od ledna mění</h2>
      <p>Zkušební místa přecházejí na novou zkušební aplikaci nejpozději 15. 1. 2027.</p>
      <p>Proti znění z 8. 10. 2026 ubylo 12 otázek; žádná nepřibyla ani se nezměnila.</p>
      <p>Test má dál 25 otázek, 30 minut a k úspěchu je potřeba 43 bodů z 50.</p>
      <p>Otázky ve Věstníku dopravy: <a href="https://etesty.md.gov.cz/ro/Bulletin" rel="noopener">etesty.md.gov.cz</a>.</p></div>
  </div>
</section>

<section id="skupiny">
  <div class="wrap">
    <div class="sec-head"><h2>Test podle skupiny řidičského oprávnění</h2>
      <p>V nové bance je 1 124 otázek. Pro každou skupinu se losuje jen z těch, které k ní patří.</p></div>
    <div class="table-wrap"><table class="data-table">
      <thead><tr><th>Skupina</th><th>Otázek v bance</th><th>Délka</th><th>Otázek v testu</th><th>K úspěchu bodů</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
  </div>
</section>

<section id="sedmnact">
  <div class="wrap">
    <div class="sec-head"><h2>Řidičák v sedmnácti</h2>
      <p>Řidičák skupiny B jde získat už v 17 letech. Do 18 let se ale smí řídit jen s mentorem, který sedí na sedadle vedle řidiče. Mentor musí mít řidičák aspoň 10 let a žádný trestný bod.</p>
      <p>Do autoškoly se dá nastoupit nejdřív v 15,5 letech. Po celé výuce a po 17. narozeninách se skládá závěrečná zkouška na skupinu B. Test z pravidel je ten pro osobní auto z tabulky výš: 25 otázek, 30 minut, k úspěchu 43 bodů z 50.</p>
      <p>Od ledna 2024 do června 2026 takhle dostala řidičák skoro čtvrtina nových řidičů skupiny B. Zdroj: <a href="https://md.gov.cz/Media/Media-a-tiskove-zpravy/O-rizeni-od-17-let-je-zajem,-jiz-temer-ctvrtina-no" rel="noopener">Ministerstvo dopravy, 23. 7. 2026</a>; podmínky pro mentora: <a href="https://portal.gov.cz/sluzby-vs/zapsani-mentora-pro-sedmnactileteho-ridice-S51826" rel="noopener">portal.gov.cz</a>.</p></div>
  </div>
</section>

<section id="aplikace">
  <div class="wrap">
    <div class="sec-head"><h2><img src="/img/cs/autoskola-ikona.webp" alt="" width="40" height="40" style="display:inline-block;vertical-align:middle;border-radius:9px;margin-right:10px">Autoškola testy nanečisto 2027, aplikace pro Android</h2>
      <ul>
        <li>Sedm řidičáků v jedné aplikaci: A, B, BE, C, CE, D a DE. Test losuje jen otázky pro tvoji skupinu.</li>
        <li>Test nanečisto jako v autoškole: 25 otázek, 30 minut, k úspěchu 43 bodů z 50.</li>
        <li>Po chybě vidíš u víc než 370 otázek přesnou větu zákona, která říká, jak to je. Bez výkladů navíc.</li>
      </ul>
      {akce}</div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:20px;max-width:900px">
      {snimek("autoskola-otazka", "Otázka v aplikaci", "Otázka pro vybranou skupinu")}
      {snimek("autoskola-zkouska", "Test nanečisto", "Test nanečisto: 25 otázek, 30 minut")}
      {snimek("autoskola-zakon", "Věta zákona po chybě", "Po chybě věta zákona s paragrafem")}
    </div>
  </div>
</section>

<section id="zdroj">
  <div class="wrap">
    <div class="sec-head"><h2>Zdroj a upozornění</h2>
      <p>{AUTOSKOLA_UPOZORNENI}</p>
      <p>S Ministerstvem dopravy ani s autoškolami nejsme nijak spojeni.</p>
      <p>Zdroj otázek: <a href="https://etesty.md.gov.cz/ro/Bulletin" rel="noopener">Věstník dopravy, portál eTesty</a>.
        <a href="/zkousky-autoskola/privacy/">Zásady ochrany soukromí aplikace</a>. Kontakt: <a href="mailto:{MAIL}">{MAIL}</a>.</p></div>
  </div>
</section>'''


def write_zkousky_autoskola():
    path = "zkousky-autoskola/index.html"
    url = SITE + "/zkousky-autoskola/"
    title = "Testy na řidičák 2027 zdarma: 10 otázek z nového znění | Autoškola nanečisto"
    desc = ("Testy v autoškole podle nového znění z Věstníku dopravy ze 14. 12. 2026: vyzkoušejte si zdarma 10 otázek přímo "
            "na stránce, po odpovědi i větu zákona. Sedm skupin od motorky po autobus.")
    app = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Autoškola testy nanečisto 2027",
           "operatingSystem": "Android", "applicationCategory": "EducationalApplication", "inLanguage": "cs",
           "url": url, "publisher": {"@id": SITE + "/#org"}}
    if AUTOSKOLA_PLAY:
        app["installUrl"] = AUTOSKOLA_PLAY.replace("&amp;", "&")
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (org_ld(), app))
    html = f'''<!DOCTYPE html>
<html lang="cs">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/img/cs/autoskola-otazka.webp">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="RS s.r.o.">
  <meta property="og:locale" content="cs_CZ">
  <meta name="theme-color" content="#101010">
  <link rel="icon" href="{FAVICON}">
  <link rel="stylesheet" href="/assets/site.css">
{ld}
<script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
{header("zkousky-autoskola", "/en/")}
<main id="obsah">
{zkousky_autoskola()}
</main>
{footer()}
<script src="/assets/site.js"></script>
</body>
</html>
'''
    (ROOT / path).write_text(html, encoding="utf-8")
    print("napsáno", path)


# ================================================================ seznam stránek

# ================================================================ Zkoušky nanečisto: finance (jen česky)
# Studio zadání weby/008 (17. 12. 2026): stránka pro lidi, kteří hledají otázky ke zkouškám ČNB. Čísla zkoušek jsou
# z fakta.json (vyhlášky), počty otázek a co je zdarma doslova ze záznamu v Google Play (repo testy). Aplikace slibuje
# „bez sběru dat“, proto stránka nenačítá nic cizího (ani písmo z Google Fonts) a nemá anglickou verzi.

ZKOUSKY_PLAY = ("https://play.google.com/store/apps/details?id=com.sneg.testy.finance"
                "&amp;referrer=utm_source%3Dweb%26utm_medium%3Dstranka")
ZKOUSKY_UPOZORNENI = ("Aplikace není oficiálním produktem České národní banky. Nezastupuje žádný státní ani veřejnoprávní "
                      "subjekt. Otázky, odpovědi a zdůvodnění zveřejnila Česká národní banka; aplikace jejich znění nemění.")
ZKOUSKY_SADY = [
    ("pojisteni", "Pojištění", "zákona č. 170/2018 Sb., o distribuci pojištění a zajištění", "vyhláška č. 195/2018 Sb., § 8", [
        ("I", "Životní pojištění", 120, 52, 3),
        ("II", "Pojištění motorových vozidel", 90, 40, 2),
        ("III", "Neživotní občanské pojištění", 120, 52, 3),
        ("IV", "Neživotní pojištění podnikatelů", 135, 60, 3),
        ("V", "Pojištění velkých pojistných rizik", 150, 72, 3),
        ("VI", "Životní pojištění a motorová vozidla", 135, 60, 3),
        ("VII", "Životní a neživotní občanské pojištění", 180, 80, 4),
        ("VIII", "Životní pojištění a pojištění podnikatelů", 180, 80, 4),
        ("IX", "Životní pojištění a velká pojistná rizika", 180, 80, 4)]),
    ("investice", "Investice", "zákona č. 256/2004 Sb., o podnikání na kapitálovém trhu", "vyhláška č. 319/2017 Sb., § 8 odst. 1 a 2", [
        ("I", "Investice: zúžený rozsah nástrojů", 135, 60, 3),
        ("II", "Investice: plný rozsah nástrojů", 180, 92, 3)]),
    ("uver", "Spotřebitelský úvěr", "zákona č. 257/2016 Sb., o spotřebitelském úvěru", "vyhláška č. 384/2016 Sb., § 8 až 10", [
        ("I", "Úvěr jiný než na bydlení", 120, 60, 2),
        ("II", "Vázaný spotřebitelský úvěr", 90, 32, 2),
        ("III", "Úvěr na bydlení", 120, 60, 2),
        ("IV", "Úvěr na bydlení i jiný než na bydlení", 180, 92, 3)]),
]


def zkousky_kviz(btn):
    """'Zkus si 10 otázek' (web task 011): sample from zkousky-finance/otazky.json (tools/zkousky_vzorek.py)."""
    vzorek = json.loads((ROOT / "zkousky-finance/otazky.json").read_text(encoding="utf-8"))
    def datum(iso):
        y, m, d = iso.split("-")
        return f"{int(d)}. {int(m)}. {y}"
    sady = ", ".join(f"{x['nazev']} {datum(x['platnost'])}" for x in vzorek["sady"])
    vydal = vzorek["sady"][0]["vydal"]
    return f'''<section id="vyzkousejte">
  <div class="wrap">
    <div class="sec-head"><h2>Zkus si 10 otázek</h2>
      <p>Vyzkoušejte si zdarma přímo tady, bez instalace: deset otázek z části, která je v aplikaci zdarma. Po odpovědi hned uvidíte správnou odpověď a zdůvodnění.</p></div>
    <div class="kviz" id="kviz" aria-live="polite">
      <noscript><p>Otázky na stránce potřebují zapnutý JavaScript. Procvičovat můžete v aplikaci.</p></noscript>
    </div>
    <template id="kviz-konec">
      <p>V aplikaci:</p>
      <ul class="kviz-navic">
        <li>4 575 otázek, z toho 1 130 ve 226 případových studiích, ve třech sadách: Pojištění, Investice, Spotřebitelský úvěr</li>
        <li>Zkouška nanečisto: stejný počet otázek, čas, body a hranice úspěchu jako u skutečné zkoušky. Na konci výsledek a rozbor každé otázky</li>
        <li>Jednou platbou odemkneš všechny otázky, zkoušky nanečisto (celé i krátké) bez omezení a budoucí aktualizace sad. Žádné předplatné.</li>
      </ul>
      <div class="actions">{btn}</div>
    </template>
    <p class="note">Otázky vydala {vydal}, sady platné od: {sady}. {ZKOUSKY_UPOZORNENI}</p>
  </div>
</section>
<script src="/zkousky-finance/vzorek.js" defer></script>'''


def zkousky_finance():
    def tabulka(sada):
        sid, nazev, zakon, pramen, zk = sada
        rows = "".join(f"<tr><th>{kod}. {n}</th><td>{m} min</td><td>{o}</td><td>{st}</td></tr>" for kod, n, m, o, st in zk)
        return f'''<section id="{sid}">
  <div class="wrap">
    <div class="sec-head"><h2>{nazev}</h2><p>Odborná zkouška podle {zakon}.</p></div>
    <div class="table-wrap"><table class="data-table">
      <thead><tr><th>Zkouška</th><th>Délka</th><th>Otázek</th><th>Případových studií</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
    <p class="note">Délka zkoušky, počet otázek a případových studií: {pramen}.</p>
  </div>
</section>'''

    def snimek(name, alt, cap):
        return (f'<figure class="fig"><div class="frame"><img src="/img/cs/{name}.webp" alt="{alt}" width="540" height="960" '
                f'loading="lazy" decoding="async"></div><figcaption>{cap}</figcaption></figure>')

    btn = f'<a class="btn btn-primary" href="{ZKOUSKY_PLAY}" rel="noopener">Stáhnout na Google Play</a>'
    return f'''<section class="page-hero">
  <div class="wrap">
    <div class="crumb"><a href="/">Úvod</a> / Aplikace</div>
    <h1>Otázky ke zkouškám ČNB: pojištění, investice, spotřebitelský úvěr</h1>
    <p class="sub"><img src="/img/cs/zkousky-ikona.webp" alt="" width="40" height="40" style="display:inline-block;vertical-align:middle;border-radius:9px;margin-right:10px">Zkoušky nanečisto: finance, aplikace pro Android</p>
    <p class="lede">Procvičujete otázky, které ke zkouškám zveřejnila Česká národní banka, a zkoušku si složíte nanečisto přesně podle předpisu: stejný počet otázek, čas, body a hranice úspěchu jako u skutečné zkoušky.</p>
    <div class="actions">{btn}<a class="btn btn-outline" href="#zkousky">Přehled zkoušek</a></div>
    <p class="note">{ZKOUSKY_UPOZORNENI}</p>
  </div>
</section>

{zkousky_kviz(btn)}

<section id="zkousky">
  <div class="wrap">
    <div class="sec-head"><h2>Co v aplikaci je</h2>
      <p>4 575 otázek, z toho 1 130 ve 226 případových studiích, ve třech sadách: Pojištění, Investice, Spotřebitelský úvěr. 15 druhů zkoušek: 9 pro pojištění, 2 pro investice, 4 pro spotřebitelský úvěr.</p>
      <p>Sady platné od: Pojištění 20. 8. 2026, Investice 23. 7. 2026, Spotřebitelský úvěr 20. 2. 2025.</p></div>
    {features([
        ("Procvičování po deseti otázkách", "", "Hned vidíte správnou odpověď, zdůvodnění a zdroj tak, jak je vydala Česká národní banka.", ""),
        ("Zkouška nanečisto", "", "Stejný počet otázek, čas, body a hranice úspěchu jako u skutečné zkoušky. Na konci výsledek a rozbor každé otázky.", ""),
        ("Krátká zkouška na cestu", "", "Čtvrtina otázek a čtvrtina času celé zkoušky (23 až 45 minut), oblasti ve stejném poměru.", ""),
        ("Chyby a označené otázky", "", "Na jednom místě. Co ještě neumíte, se vám vrací.", ""),
    ])}
  </div>
</section>
{"".join(tabulka(x) for x in ZKOUSKY_SADY)}
<section id="zdarma">
  <div class="wrap">
    <div class="sec-head"><h2>Co je zdarma a co odemkne jedna platba</h2>
      <p>Zdarma je z každé sady první společná oblast (pojištění 223 otázek, investice 96, úvěr 86) a na každou sadu jedna celá a jedna krátká zkouška nanečisto včetně rozboru.</p>
      <p>Jednou platbou odemknete všechny otázky, zkoušky nanečisto (celé i krátké) bez omezení a budoucí aktualizace sad. Platí se jednorázově, cenu ukáže obchod. Žádné předplatné, bez reklam, bez účtu, bez sběru dat.</p></div>
    <div class="actions">{btn}</div>
  </div>
</section>

<section id="snimky">
  <div class="wrap">
    <div class="sec-head"><h2>Jak aplikace vypadá</h2></div>
    <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:20px;max-width:900px">
      {snimek("zkousky-domu", "Úvodní obrazovka aplikace", "Výběr zkoušky a přehled, co už umíte")}
      {snimek("zkousky-otazka", "Otázka při procvičování", "Otázka se zdůvodněním a zdrojem")}
      {snimek("zkousky-zkouska", "Zkouška nanečisto", "Zkouška nanečisto s odpočtem času")}
    </div>
  </div>
</section>

<section id="zdroj">
  <div class="wrap">
    <div class="sec-head"><h2>Zdroj a upozornění</h2>
      <p>{ZKOUSKY_UPOZORNENI}</p>
      <p>S Českou národní bankou ani s pořadateli zkoušek nejsme nijak spojeni. Zkoušku skládáte u akreditované osoby, tedy u pořadatele, kterému Česká národní banka udělila akreditaci.</p>
      <p>Zdroj otázek: <a href="https://apl.cnb.cz/spt/r/spot/spot/home" rel="noopener">systém SPOT České národní banky</a>.
        <a href="/zkousky-finance/privacy/">Zásady ochrany soukromí aplikace</a>. Kontakt: <a href="mailto:{MAIL}">{MAIL}</a>.</p></div>
  </div>
</section>'''


def write_zkousky_finance():
    path = "zkousky-finance/index.html"
    url = SITE + "/zkousky-finance/"
    title = "Otázky a testy ke zkouškám ČNB: pojištění, investice, úvěry | vyzkoušet zdarma"
    desc = ("Odborná zkouška ČNB z pojištění, investic a úvěrů: vyzkoušejte zdarma 10 otázek přímo na stránce. 15 druhů "
            "zkoušek a zkouška nanečisto v aplikaci pro Android.")
    app = {"@context": "https://schema.org", "@type": "SoftwareApplication", "name": "Zkoušky nanečisto: finance",
           "operatingSystem": "Android", "applicationCategory": "EducationalApplication", "inLanguage": "cs",
           "url": url, "installUrl": ZKOUSKY_PLAY.replace("&amp;", "&"), "publisher": {"@id": SITE + "/#org"}}
    ld = "\n".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False)}</script>' for x in (org_ld(), app))
    html = f'''<!DOCTYPE html>
<html lang="cs">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{SITE}/img/cs/zkousky-domu.webp">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="RS s.r.o.">
  <meta property="og:locale" content="cs_CZ">
  <meta name="theme-color" content="#101010">
  <link rel="icon" href="{FAVICON}">
  <link rel="stylesheet" href="/assets/site.css">
{ld}
<script defer src="/_vercel/insights/script.js"></script>
</head>
<body>
{header("zkousky-finance", "/en/")}
<main id="obsah">
{zkousky_finance()}
</main>
{footer()}
<script src="/assets/site.js"></script>
</body>
</html>
'''
    (ROOT / path).write_text(html, encoding="utf-8")
    print("napsáno", path)


PAGES = [
    ("index.html", "home",
     ("AI automatizace, AI agenti a integrace pro firmy | RS s.r.o.", "AI automation, AI agents and integrations for companies | RS s.r.o."),
     ("AI agenti nad kódem, AI asistent v týmovém chatu a CI/CD, automatická analýza tiketů a bezpečné MCP integrace. Navrhneme, postavíme a provozujeme u vás. Praha.",
      "AI agents on top of your code, an AI assistant in team chat and CI/CD, automated ticket analysis and secure MCP integrations. We design, build and run them for you."),
     home, None),
    ("ai-automatizace/index.html", "ai-automatizace",
     ("AI automatizace firemních procesů a IT provozu | RS s.r.o.", "AI automation for business processes and IT operations | RS s.r.o."),
     ("AI asistent v týmovém chatu a DevOps, AI analýza tiketů a SLA dashboard, reporty trasovatelnosti, hlasová linka a privátní LLM. Běží v provozu, nasadíme i u vás.",
      "AI assistant in team chat and DevOps, AI ticket analysis and SLA dashboard, traceability reporting, voice line and private LLM. In production with us, ready for you."),
     ai_automation, None),
    ("ai-agenti/index.html", "ai-agenti",
     ("AI agenti nad kódem a autonomní vývojový tým | RS s.r.o.", "AI agents on your code and an autonomous dev team | RS s.r.o."),
     ("Agentní platforma nad zdrojovým kódem: graf kódu, dokumentace ověřená třemi agenty, analýza dopadu změn a autonomní tým AI agentů se schválením člověkem.",
      "Agentic platform on top of source code: code graph, documentation verified by three agents, change impact analysis and an autonomous AI dev team with human approval."),
     ai_agents, None),
    ("integrace/index.html", "integrace",
     ("Integrace systémů a MCP servery pro AI | RS s.r.o.", "System integrations and MCP servers for AI | RS s.r.o."),
     ("Vlastní MCP servery pro bezpečný přístup AI k poště, chatu, dokumentům, tiketům a znalostem. Pod identitou uživatele, přes OAuth a SSO. Integrace přes API.",
      "In-house MCP servers for secure AI access to mail, chat, documents, tickets and knowledge. Under the user’s identity, via OAuth and SSO. API integrations."),
     integrations, None),
    ("grid/index.html", "grid",
     ("Grid Intelligence: mapa kapacit elektrické sítě | RS s.r.o.", "Grid Intelligence: power grid capacity map | RS s.r.o."),
     ("Grid Intelligence: mapa volné kapacity a vedení elektrické sítě v Česku, Rakousku a na Slovensku z dat provozovatelů.",
      "Grid Intelligence: map of spare capacity and power lines in Czechia, Austria and Slovakia from grid operators’ data."),
     grid, "/img/cs/grid-kapacita-sm.webp"),
    ("nabijecky/index.html", "nabijecky",
     ("Data nabíječek EU: obsazenost veřejných nabíječek | RS s.r.o.", "EU Charger Data: public charger occupancy | RS s.r.o."),
     ("Data nabíječek EU: živý stav a historie obsazenosti přes půl milionu veřejných nabíjecích bodů v Evropě.",
      "EU Charger Data: live status and occupancy history of over half a million public charging points in Europe."),
     chargers, "/img/cs/nabijecky-prehled-sm.webp"),
    ("navi/index.html", "navi",
     ("Navi — 3D navigace pro elektromobily | RS s.r.o.", "Navi — 3D navigation for EVs | RS s.r.o."),
     ("Navi: 3D navigace pro Česko s plánem nabíjení pro elektromobily, radary a vlastním mapovým podkladem.",
      "Navi: 3D navigation for Czechia with EV charging plans, speed cameras and its own map base."),
     navi, "/img/cs/navi-3d-sm.webp"),
    ("spoluprace/index.html", "spoluprace",
     ("Spolupráce a pilotní nasazení AI | RS s.r.o.", "Partnerships and AI pilot deployments | RS s.r.o."),
     ("Úvodní konzultace, pilotní nasazení AI automatizace, dotační a výzkumné projekty a dlouhodobý provoz.",
      "Initial consultation, AI automation pilot deployments, grant and research projects and long-term operation."),
     coop, None),
    ("vyvoj/index.html", "vyvoj",
     ("Vývoj aplikací na míru s pomocí AI | RS s.r.o.", "Custom software development with AI | RS s.r.o."),
     ("Vývoj webových a mobilních aplikací na míru, integrace, AI automatizace, mapy a geodata, veřejné zakázky a provoz.",
      "Custom web and mobile app development, integrations, AI automation, maps and geodata, public procurement and operation."),
     dev, None),
    ("kontakt/index.html", "kontakt",
     ("Kontakt | RS s.r.o.", "Contact | RS s.r.o."),
     ("Kontakt na RS s.r.o.: hello@sro.rs, Korunní 1208/74, Praha. Konzultace AI automatizace a ukázky produktů.",
      "Contact RS s.r.o.: hello@sro.rs, Korunní 1208/74, Prague. AI automation consultations and product demos."),
     contact, None),
]

for LANG in ("cs", "en"):
    for path, key, title, desc, fn, og in PAGES:
        page(path, key, title, desc, fn, og_image=og)
LANG = "cs"
write_zkousky_finance()
write_zkousky_autoskola()

# ---------------------------------------------------------------- sitemap a robots
today = datetime.date.today().isoformat()
urls = []
for path in GENERATED:
    cs_u, en_u = url_of(path, "cs"), url_of(path, "en")
    alts = (f'<xhtml:link rel="alternate" hreflang="cs" href="{cs_u}"/>'
            f'<xhtml:link rel="alternate" hreflang="en" href="{en_u}"/>'
            f'<xhtml:link rel="alternate" hreflang="x-default" href="{cs_u}"/>')
    prio = "1.0" if path == "index.html" else ("0.9" if path.split("/")[0] in ("ai-automatizace", "ai-agenti", "integrace") else "0.7")
    for u in (cs_u, en_u):
        urls.append(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><priority>{prio}</priority>{alts}</url>")
urls.append(f"  <url><loc>{SITE}/zkousky-finance/</loc><lastmod>{today}</lastmod><priority>0.8</priority></url>")
urls.append(f"  <url><loc>{SITE}/zkousky-autoskola/</loc><lastmod>{today}</lastmod><priority>0.8</priority></url>")
(ROOT / "sitemap.xml").write_text(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
    + "\n".join(urls) + "\n</urlset>\n", encoding="utf-8")
(ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
print("napsáno sitemap.xml, robots.txt")
