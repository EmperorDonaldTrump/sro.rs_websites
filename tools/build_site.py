#!/usr/bin/env python3
"""Generátor statických stránek sro.rs.

Spuštění z kořene repa:  python3 tools/build_site.py
Vygeneruje index.html a podstránky (grid/, nabijecky/, navi/, spoluprace/, vyvoj/, kontakt/).
Obsah je v obou jazycích; přepíná ho assets/site.js (atribut data-l="cs|en").
Zásady ochrany soukromí her, app-ads.txt, .well-known a ověřovací soubory se negenerují.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAIL = "hello@sro.rs"


def t(cs, en):
    """Krátký text v obou jazycích (inline)."""
    return f'<span data-l="cs">{cs}</span><span data-l="en">{en}</span>'


def shot(name, alt_cs, alt_en, small=False, bar=None, eager=False):
    """Snímek aplikace v rámečku, česká i anglická varianta."""
    suffix = "-sm" if small else ""
    load = 'loading="eager"' if eager else 'loading="lazy"'
    imgs = (
        f'<img data-l="cs" src="/img/cs/{name}{suffix}.webp" alt="{alt_cs}" {load} decoding="async">'
        f'<img data-l="en" src="/img/en/{name}{suffix}.webp" alt="{alt_en}" {load} decoding="async">'
    )
    head = ""
    if bar:
        head = f'<div class="frame-bar"><i></i><i></i><i></i><span>{bar}</span></div>'
    return f'<div class="frame">{head}{imgs}</div>'


def fig(name, cap_cs, cap_en, cls="", small=False, bar=None):
    c = f' class="fig {cls}"' if cls else ' class="fig"'
    return f'<figure{c}>{shot(name, cap_cs, cap_en, small=small, bar=bar)}<figcaption>{t(cap_cs, cap_en)}</figcaption></figure>'


NAV = [
    ("spoluprace", "/spoluprace/", "Spolupráce", "Partnerships"),
    ("vyvoj", "/vyvoj/", "Vývoj na míru", "Custom software"),
    ("kontakt", "/kontakt/", "Kontakt", "Contact"),
]
PRODUCTS = [
    ("grid", "/grid/", "Grid Intelligence", "Grid Intelligence", "Kapacity a vedení elektrické sítě", "Grid capacity and power lines"),
    ("nabijecky", "/nabijecky/", "Data nabíječek EU", "EU Charger Data", "Obsazenost veřejných nabíječek", "Public charger occupancy"),
    ("navi", "/navi/", "Navi", "Navi", "3D navigace pro elektromobily", "3D navigation for EVs"),
]


def header(active):
    prod_current = active in {p[0] for p in PRODUCTS}
    items = []
    for key, href, cs, en, scs, sen in PRODUCTS:
        cur = ' aria-current="page"' if key == active else ""
        items.append(f'<li><a href="{href}"{cur}><strong>{t(cs, en)}</strong><span>{t(scs, sen)}</span></a></li>')
    drop = (
        '<li class="has-drop">'
        f'<button class="drop-btn{" is-current" if prod_current else ""}" aria-expanded="false" aria-haspopup="true">{t("Produkty", "Products")}'
        '<svg width="12" height="12" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'
        f'<ul class="dropdown">{"".join(items)}</ul></li>'
    )
    cur_attr = ' aria-current="page"'
    links = "".join(
        f'<li><a class="lnk" href="{href}"{cur_attr if key == active else ""}>{t(cs, en)}</a></li>'
        for key, href, cs, en in NAV
    )
    return f'''<a class="skip" href="#obsah">{t("Přeskočit na obsah", "Skip to content")}</a>
<header class="site-head">
  <div class="wrap nav">
    <a href="/" class="nav-logo" aria-label="RS s.r.o.">RS<span>.</span></a>
    <button class="menu-btn" aria-label="Menu" aria-expanded="false" aria-controls="menu">
      <svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6h18M3 12h18M3 18h18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
    </button>
    <ul class="menu" id="menu">
      {drop}{links}
      <li><button class="lang" id="langBtn" onclick="toggleLang()">EN</button></li>
    </ul>
  </div>
</header>'''


FOOTER = f'''<footer class="site-foot">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a href="/" class="nav-logo" aria-label="RS s.r.o.">RS<span>.</span></a>
        <p style="margin-top:10px">{t("Data a software pro energetiku a elektromobilitu.", "Data and software for energy and e-mobility.")}</p>
      </div>
      <div>
        <h3>{t("Produkty", "Products")}</h3>
        <ul>
          <li><a href="/grid/">Grid Intelligence</a></li>
          <li><a href="/nabijecky/">{t("Data nabíječek EU", "EU Charger Data")}</a></li>
          <li><a href="/navi/">Navi</a></li>
        </ul>
      </div>
      <div>
        <h3>{t("Firma", "Company")}</h3>
        <ul>
          <li><a href="/spoluprace/">{t("Spolupráce", "Partnerships")}</a></li>
          <li><a href="/vyvoj/">{t("Vývoj na míru", "Custom software")}</a></li>
          <li><a href="/kontakt/">{t("Kontakt", "Contact")}</a></li>
        </ul>
      </div>
      <div>
        <h3>{t("Kontakt", "Contact")}</h3>
        <ul>
          <li><a href="mailto:{MAIL}">{MAIL}</a></li>
          <li>Korunní 1208/74<br>101 00 Praha</li>
        </ul>
      </div>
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


def page(path, active, title_cs, title_en, desc_cs, desc_en, body, og_image="/img/cs/grid-kapacita-sm.webp"):
    html = f'''<!DOCTYPE html>
<html lang="cs" data-title-cs="{title_cs}" data-title-en="{title_en}">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title_cs}</title>
  <meta name="description" content="{desc_cs}">
  <meta property="og:title" content="{title_cs}">
  <meta property="og:description" content="{desc_cs}">
  <meta property="og:image" content="https://sro.rs{og_image}">
  <meta property="og:type" content="website">
  <meta name="theme-color" content="#101010">
  <link rel="icon" href="{FAVICON}">
  <script>(function(){{var l;try{{l=localStorage.getItem('lang')}}catch(e){{}}if(l!=='cs'&&l!=='en'){{var g=document.cookie.match(/(?:^|; )geo=([A-Z]{{2}})/);if(g){{l=(g[1]==='CZ'||g[1]==='SK')?'cs':'en'}}else{{var n=(navigator.language||'').toLowerCase();l=(n.indexOf('cs')===0||n.indexOf('sk')===0)?'cs':'en'}}}}document.documentElement.setAttribute('data-lang',l);document.documentElement.lang=l}})();</script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/assets/site.css">
</head>
<body>
{header(active)}
<main id="obsah">
{body}
</main>
{FOOTER}
<script src="/assets/site.js"></script>
</body>
</html>
'''
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print("napsáno", path)


def cta_band(cs_h, en_h, cs_p, en_p):
    return f'''<section><div class="wrap"><div class="cta-band">
  <div><h2>{t(cs_h, en_h)}</h2><p>{t(cs_p, en_p)}</p></div>
  <div class="actions">
    <a class="btn btn-primary" href="mailto:{MAIL}?subject=Uk%C3%A1zka%20produkt%C5%AF">{t("Domluvit ukázku", "Book a demo")}</a>
    <a class="btn btn-outline" href="/kontakt/">{t("Kontakt", "Contact")}</a>
  </div>
</div></div></section>'''


def features(items):
    out = []
    for cs_h, en_h, cs_p, en_p, *tag in items:
        tg = f'<span class="tag">{t("ve vývoji", "in development")}</span>' if tag else ""
        out.append(f'<div class="feature"><h3>{t(cs_h, en_h)}{tg}</h3><p>{t(cs_p, en_p)}</p></div>')
    return f'<div class="features">{"".join(out)}</div>'


def for_list(items):
    return '<ul class="for-list">' + "".join(f'<li>{t(a, b)}<span>{t(c, d)}</span></li>' for a, b, c, d in items) + "</ul>"


def next_links(current):
    out = []
    for key, href, cs, en, scs, sen in PRODUCTS:
        if key == current:
            continue
        out.append(f'<a href="{href}"><small>{t(scs, sen)}</small><strong>{t(cs, en)}</strong></a>')
    return f'<section><div class="wrap"><div class="sec-head"><h2>{t("Další produkty", "Other products")}</h2></div><div class="next">{"".join(out)}</div></div></section>'


def product_hero(status_cs, status_en, name_cs, name_en, sub_cs, sub_en, lede_cs, lede_en, img, alt_cs, alt_en, cap_cs, cap_en):
    return f'''<section class="page-hero">
  <div class="wrap ph-grid">
    <div class="ph-text">
      <div class="crumb"><a href="/">{t("Úvod", "Home")}</a> / {t("Produkty", "Products")}</div>
      <span class="status">{t(status_cs, status_en)}</span>
      <h1>{t(name_cs, name_en)}</h1>
      <p class="sub">{t(sub_cs, sub_en)}</p>
      <p class="lede">{t(lede_cs, lede_en)}</p>
      <div class="actions">
        <a class="btn btn-primary" href="mailto:{MAIL}?subject={name_cs.replace(' ', '%20')}%20%E2%80%93%20uk%C3%A1zka">{t("Domluvit ukázku", "Book a demo")}</a>
        <a class="btn btn-outline" href="/spoluprace/">{t("Možnosti spolupráce", "Ways to work together")}</a>
      </div>
    </div>
    <figure class="fig hero-shot">{shot(img, alt_cs, alt_en, eager=True)}<figcaption>{t(cap_cs, cap_en)}</figcaption></figure>
  </div>
</section>'''


# ---------------------------------------------------------------- Úvod
home = f'''<section class="hero">
  <div class="wrap hero-grid">
    <div>
      <h1>{t("Data a software pro energetiku a elektromobilitu", "Data and software for energy and e-mobility")}</h1>
      <p class="lede">{t("Kde má elektrická síť volnou kapacitu, kdy jsou veřejné nabíječky obsazené a jak se s elektromobilem dostat z místa na místo. Stavíme na to vlastní produkty a pro firmy a úřady vyvíjíme software na míru.",
                         "Where the power grid has spare capacity, when public chargers are busy, and how to get from A to B in an electric car. We build our own products around these questions and develop custom software for companies and the public sector.")}</p>
      <div class="actions">
        <a class="btn btn-primary" href="mailto:{MAIL}?subject=Uk%C3%A1zka%20produkt%C5%AF">{t("Domluvit ukázku", "Book a demo")}</a>
        <a class="btn btn-outline" href="#produkty">{t("Naše produkty", "Our products")}</a>
      </div>
    </div>
    <div class="collage" aria-hidden="false">
      <div class="c1">{shot("grid-kapacita-sm", "Grid Intelligence: kapacita pro připojení výroby", "Grid Intelligence: connection capacity for generation", eager=True)}</div>
      <div class="c3">{shot("navi-plan", "Navi: plán nabíjení elektromobilu", "Navi: EV charging plan", eager=True)}</div>
      <div class="c2">{shot("navi-3d-sm", "Navi: 3D navigace městem", "Navi: 3D city navigation", eager=True)}</div>
    </div>
  </div>
</section>

<section id="produkty">
  <div class="wrap">
    <div class="sec-head">
      <h2>{t("Naše produkty", "Our products")}</h2>
      <p>{t("Tři nástroje pro energetiku a elektromobilitu, které už běží na skutečných datech. Teď je ladíme s prvními partnery a rádi je přizpůsobíme i vám.",
            "Three tools for energy and e-mobility, already running on real data. We are fine-tuning them with our first partners and would be glad to tailor them to you.")}</p>
    </div>
    <div class="products">
      <a class="p-card" href="/grid/">
        <div class="shot">{shot("grid-detail-sm", "Detail místa v Grid Intelligence", "Location detail in Grid Intelligence").replace('class="frame"', 'class="frame" style="border:0;border-radius:0;box-shadow:none"')}</div>
        <div class="body"><span class="status">{t("Pilotní provoz", "Pilot")}</span><h3>Grid Intelligence</h3>
          <p>{t("Mapa volné kapacity a vedení elektrické sítě v Česku, Rakousku a na Slovensku, z dat provozovatelů.", "Map of spare capacity and power lines in Czechia, Austria and Slovakia, from operators’ data.")}</p>
          <span class="more">{t("Více o Grid Intelligence", "More about Grid Intelligence")}</span></div>
      </a>
      <a class="p-card" href="/nabijecky/">
        <div class="shot">{shot("nabijecky-prehled-sm", "Přehled obsazenosti nabíječek", "Charger occupancy overview").replace('class="frame"', 'class="frame" style="border:0;border-radius:0;box-shadow:none"')}</div>
        <div class="body"><span class="status">{t("Pilotní provoz", "Pilot")}</span><h3>{t("Data nabíječek EU", "EU Charger Data")}</h3>
          <p>{t("Živý stav a historie obsazenosti přes půl milionu veřejných nabíjecích bodů v Evropě.", "Live status and occupancy history of over half a million public charging points in Europe.")}</p>
          <span class="more">{t("Více o datech nabíječek", "More about charger data")}</span></div>
      </a>
      <a class="p-card" href="/navi/">
        <div class="shot">{shot("navi-3d-sm", "3D navigace Navi", "Navi 3D navigation").replace('class="frame"', 'class="frame" style="border:0;border-radius:0;box-shadow:none"')}</div>
        <div class="body"><span class="status">{t("Pilotní provoz", "Pilot")}</span><h3>Navi</h3>
          <p>{t("3D navigace pro Česko s plánem nabíjení pro elektromobily a radary, bez placených mapových služeb.", "3D navigation for Czechia with EV charging plans and speed cameras, without paid map services.")}</p>
          <span class="more">{t("Více o Navi", "More about Navi")}</span></div>
      </a>
    </div>
  </div>
</section>

<section>
  <div class="wrap split">
    <div>
      <div class="sec-head" style="margin-bottom:24px">
        <h2>{t("Jak spolu produkty souvisí", "How the products fit together")}</h2>
        <p>{t("Data i mapové podklady jsou vlastní. Každý produkt funguje samostatně, dohromady dávají víc.", "The data and map base are our own. Each product works on its own; together they do more.")}</p>
      </div>
      <ul class="points">
        <li><strong>{t("Navi plánuje nabíjení podle reálné obsazenosti", "Navi plans charging from real occupancy")}</strong><span>{t("Z historie nabíječek ví, kde bývá plno, a počítá se zálohou.", "Charger history tells it where stations tend to be full, so it plans with a backup.")}</span></li>
        <li><strong>{t("Grid ukazuje, kde stavět", "Grid shows where to build")}</strong><span>{t("Kapacita sítě a vytížení nabíječek dohromady ukážou, kde má smysl nový nabíjecí bod.", "Grid capacity combined with charger load shows where a new charging point makes sense.")}</span></li>
        <li><strong>{t("Data přes API", "Data via API")}</strong><span>{t("Kapacity i obsazenost se dají napojit do vašich systémů, se zdroji a licencemi.", "Capacity and occupancy can feed your systems, with sources and licences stated.")}</span></li>
      </ul>
    </div>
    <figure class="fig">{shot("navi-graf", "Navi: stav baterie podél trasy s nabíjecí zastávkou", "Navi: battery level along the route with a charging stop")}<figcaption>{t("Navi: stav baterie podél trasy Praha – Brno s jednou nabíjecí zastávkou.", "Navi: battery level along the Prague – Brno route with one charging stop.")}</figcaption></figure>
  </div>
</section>

<section>
  <div class="wrap">
    <div class="sec-head">
      <h2>{t("Jak můžeme spolupracovat", "How we can work together")}</h2>
      <p>{t("Hledáme partnery pro pilotní nasazení a společné projekty. Stejný tým dodává i software na míru.", "We are looking for partners for pilots and joint projects. The same team also builds custom software.")}</p>
    </div>
    <div class="next">
      <a href="/spoluprace/"><small>{t("Piloty, dotace, API", "Pilots, grants, API")}</small><strong>{t("Spolupráce na produktech", "Partnering on our products")}</strong></a>
      <a href="/vyvoj/"><small>{t("Aplikace, mapy, integrace", "Apps, maps, integration")}</small><strong>{t("Vývoj na míru", "Custom software")}</strong></a>
    </div>
  </div>
</section>
{cta_band("Ukážeme vám to naživo", "We’ll show you live", "Krátké online představení na datech z vašeho území nebo segmentu.", "A short online walkthrough on data from your area or segment.")}'''

page("index.html", "home",
     "RS s.r.o. — data a software pro energetiku a elektromobilitu",
     "RS s.r.o. — data and software for energy and e-mobility",
     "RS s.r.o. vyvíjí mapu kapacit elektrické sítě, sběr dat o obsazenosti nabíječek v EU a 3D navigaci pro elektromobily. Hledáme partnery a pilotní projekty.",
     "", home)

# ---------------------------------------------------------------- Grid
grid = product_hero(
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
''' + next_links("grid") + cta_band("Chcete vidět vaše území?", "Want to see your area?", "Ukážeme kapacitu a síť přímo pro lokality, které řešíte.", "We’ll show capacity and the grid for the sites you’re working on.")

page("grid/index.html", "grid", "Grid Intelligence — RS s.r.o.", "Grid Intelligence — RS s.r.o.",
     "Grid Intelligence: mapa volné kapacity a vedení elektrické sítě v Česku, Rakousku a na Slovensku z dat provozovatelů.", "", grid,
     og_image="/img/cs/grid-kapacita-sm.webp")

# ---------------------------------------------------------------- Nabíječky
ev = product_hero(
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
''' + next_links("nabijecky") + cta_band("Potřebujete data o nabíječkách?", "Need charger data?", "Domluvíme ukázku nebo napojení přes API.", "We’ll arrange a demo or an API connection.")

page("nabijecky/index.html", "nabijecky", "Data nabíječek EU — RS s.r.o.", "EU Charger Data — RS s.r.o.",
     "Data nabíječek EU: živý stav a historie obsazenosti přes půl milionu veřejných nabíjecích bodů v Evropě.", "", ev,
     og_image="/img/cs/nabijecky-prehled-sm.webp")

# ---------------------------------------------------------------- Navi
navi = product_hero(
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
    <div class="sec-head"><h2>{t("Navi v telefonu", "Navi on the phone")}</h2></div>
    <figure class="fig" style="max-width:360px;margin:0 auto">
      <video src="/navi/video/navi-telefon.mp4" controls muted playsinline preload="metadata" style="width:100%;border-radius:16px;display:block"></video>
      <figcaption>{t("Testovací verze pro Android: hlasové pokyny běží dál i se zamčeným telefonem, v oznámení je další odbočka a tlačítko Ukončit.", "Android test version: voice guidance keeps running with the phone locked; the notification shows the next turn and a Stop button.")}</figcaption>
    </figure>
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
''' + next_links("navi") + cta_band("Chcete Navi vyzkoušet?", "Want to try Navi?", "Pošleme odkaz na testovací verzi a projdeme ji s vámi.", "We’ll send a link to the test version and walk you through it.")

page("navi/index.html", "navi", "Navi — 3D navigace | RS s.r.o.", "Navi — 3D navigation | RS s.r.o.",
     "Navi: 3D navigace pro Česko s plánem nabíjení pro elektromobily, radary a vlastním mapovým podkladem.", "", navi,
     og_image="/img/cs/navi-3d-sm.webp")

# ---------------------------------------------------------------- Spolupráce
coop = f'''<section class="page-hero">
  <div class="wrap">
    <div class="crumb"><a href="/">{t("Úvod", "Home")}</a></div>
    <h1>{t("Spolupráce", "Partnerships")}</h1>
    <p class="lede">{t("Produkty dotahujeme do ostrého provozu a chceme je ladit na skutečných potřebách. Hledáme partnery pro pilotní nasazení, společné projekty a dotační výzvy.",
                       "We are taking our products to production and want to shape them around real needs. We are looking for partners for pilots, joint projects and grant calls.")}</p>
  </div>
</section>
<section>
  <div class="wrap">
    {features([
        ("Ukázka a konzultace", "Demo and consultation", "Projdeme s vámi prototyp na datech z vašeho území nebo segmentu a probereme, co by vám pomohlo.", "We walk you through a prototype on data from your area or segment and discuss what would help you."),
        ("Pilotní nasazení", "Pilot deployment", "Omezený provoz pro jednu firmu, obec nebo flotilu, s úpravami podle vašich procesů a jasně dohodnutými cíli.", "Limited operation for one company, municipality or fleet, adapted to your processes, with clearly agreed goals."),
        ("Dotační a výzkumné projekty", "Grant and research projects", "Do společné žádosti dodáme technické řešení, popis architektury a funkční prototyp jako doklad proveditelnosti.", "For a joint application we supply the technical solution, architecture description and a working prototype as proof of feasibility."),
        ("Data přes API", "Data via API", "Kapacity sítě nebo obsazenost nabíječek napojíme do vašich systémů, s jasně uvedenými zdroji a licencemi.", "We connect grid capacity or charger occupancy to your systems, with sources and licences clearly stated."),
      ]).replace('class="features"', 'class="offer"')}
  </div>
</section>
<section>
  <div class="wrap split">
    <div class="sec-head" style="margin:0">
      <h2>{t("Proč s námi", "Why us")}</h2>
      <p>{t("Prototypy nejsou slajdy: běží na skutečných datech a dají se vyzkoušet. Data i mapové podklady máme vlastní, takže umíme rychle upravit, co potřebujete, bez závislosti na placených službách.",
            "Our prototypes are not slides: they run on real data and you can try them. We own the data and the map base, so we can adapt quickly to what you need without relying on paid services.")}</p>
    </div>
    <ul class="points">
      <li><strong>{t("Funkční prototypy", "Working prototypes")}</strong><span>{t("Ukážeme vám je naživo na skutečných datech.", "We show them live on real data.")}</span></li>
      <li><strong>{t("Analýza i vývoj v jednom týmu", "Analysis and development in one team")}</strong><span>{t("Od požadavků po provoz, bez předávání mezi dodavateli.", "From requirements to operation, without hand-offs between vendors.")}</span></li>
      <li><strong>{t("Otevřená data a jasné licence", "Open data, clear licences")}</strong><span>{t("U každého zdroje víme, za jakých podmínek ho lze použít.", "For every source we know the terms of use.")}</span></li>
    </ul>
  </div>
</section>
''' + cta_band("Máte nápad na společný projekt?", "Have an idea for a joint project?", "Napište pár vět o tom, čemu se věnujete, a ozveme se.", "Write a few lines about what you do and we’ll get back to you.")

page("spoluprace/index.html", "spoluprace", "Spolupráce — RS s.r.o.", "Partnerships — RS s.r.o.",
     "Pilotní nasazení, dotační a výzkumné projekty a data přes API: jak spolupracovat s RS s.r.o.", "", coop)

# ---------------------------------------------------------------- Vývoj na míru
dev = f'''<section class="page-hero">
  <div class="wrap">
    <div class="crumb"><a href="/">{t("Úvod", "Home")}</a></div>
    <h1>{t("Vývoj na míru", "Custom software")}</h1>
    <p class="lede">{t("Stejný tým a stejné postupy, na kterých stavíme vlastní produkty, nabízíme i pro vaše projekty. Od analýzy po provoz, pro firmy i veřejný sektor.",
                       "The same team and methods behind our own products are available for your projects. From analysis to operation, for companies and the public sector.")}</p>
  </div>
</section>
<section>
  <div class="wrap">
    <div class="sec-head"><h2>{t("Co děláme", "What we do")}</h2></div>
    {features([
        ("Aplikace na míru", "Custom applications", "Webové a mobilní aplikace pro Android i iOS.", "Web and mobile apps for Android and iOS."),
        ("Mapy a geodata", "Maps and geodata", "Vlastní mapové podklady, plánování tras a práce s otevřenými daty.", "Own map layers, route planning and work with open data."),
        ("Integrace a sběr dat", "Integration and data collection", "Propojení systémů, pravidelné stahování a čištění dat, API.", "Connecting systems, regular data harvesting and cleaning, APIs."),
        ("Digitalizace procesů", "Process digitalisation", "Z papíru a tabulek do systému, který lidé opravdu používají.", "From paper and spreadsheets to a system people actually use."),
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
      <li><h3>{t("Vývoj", "Development")}</h3><p>{t("Dotahujeme po krocích, s pravidelnými ukázkami.", "We finish it step by step, with regular demos.")}</p></li>
      <li><h3>{t("Provoz", "Operation")}</h3><p>{t("Nasazení, zaškolení a dlouhodobá podpora.", "Launch, training and long-term support.")}</p></li>
    </ol>
  </div>
</section>
''' + cta_band("Řešíte podobný projekt?", "Working on something similar?", "Popište nám ho, první konzultace je nezávazná.", "Tell us about it; the first consultation is free of obligation.")

page("vyvoj/index.html", "vyvoj", "Vývoj na míru — RS s.r.o.", "Custom software — RS s.r.o.",
     "Vývoj aplikací na míru, mapy a geodata, integrace, digitalizace procesů a veřejné zakázky.", "", dev)

# ---------------------------------------------------------------- Kontakt
contact = f'''<section class="page-hero">
  <div class="wrap">
    <div class="crumb"><a href="/">{t("Úvod", "Home")}</a></div>
    <h1>{t("Kontakt", "Contact")}</h1>
    <p class="lede">{t("Rádi vám produkty ukážeme naživo. Stačí krátce popsat, čemu se věnujete.", "We are happy to show you the products live. Just tell us briefly what you work on.")}</p>
  </div>
</section>
<section style="border-top:0;padding-top:0">
  <div class="wrap contact">
    <div>
      <a class="mail" href="mailto:{MAIL}">{MAIL}</a>
      <div class="actions">
        <a class="btn btn-primary" href="mailto:{MAIL}?subject=Uk%C3%A1zka%20produkt%C5%AF">{t("Domluvit ukázku", "Book a demo")}</a>
        <a class="btn btn-outline" href="mailto:{MAIL}?subject=Spolupr%C3%A1ce%20na%20projektu">{t("Navrhnout spolupráci", "Propose a project")}</a>
      </div>
    </div>
    <div class="facts">
      <p><strong>RS s.r.o.</strong><br>Korunní 1208/74<br>101 00 Praha – Vinohrady</p>
      <p>{t("IČO", "Company ID")}: 08873585<br>{t("Zapsaná v obchodním rejstříku vedeném Městským soudem v Praze, oddíl C, vložka 326800.", "Registered in the Commercial Register of the Municipal Court in Prague, section C, file 326800.")}</p>
    </div>
  </div>
</section>'''

page("kontakt/index.html", "kontakt", "Kontakt — RS s.r.o.", "Contact — RS s.r.o.",
     "Kontakt na RS s.r.o.: hello@sro.rs, Korunní 1208/74, Praha.", "", contact)
