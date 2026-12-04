# sro.rs — web RS s.r.o.

Firemní web **RS s.r.o.** – „Company automation & app development“: AI automatizace, AI agenti
nad kódem, integrace a MCP servery, vývoj na míru a vlastní datové produkty (Grid, Data nabíječek,
Navi). K tomu technické stránky her (zásady ochrany soukromí, `app-ads.txt`, App Links).
Herní studio má vlastní web jinde (sneg.cz).

Od 4. 12. 2026 je web postavený hlavně na AI automatizaci (texty podle podkladů od Robina:
„AI in Software Platform Operations and Development“, 25. 11. 2026) a na SEO, aby se ukazoval
na dotazy jako „AI automatizace“, „AI agenti“, „integrace“, „MCP server“.

## Nasazení

- Hosting: **Vercel**, projekt `srorswebovky`, napojený na tento GitHub repozitář.
- **Push / merge do `main` = okamžité nasazení do produkce** na https://www.sro.rs (holá doména `sro.rs` přesměrovává na `www`, proto kanonické adresy vedou na `www`).
- Každá jiná větev (a PR) dostane náhled na adrese `srorswebovky-git-<větev>-…vercel.app` (odkaz najdeš u commitu/PR ve stavu „Vercel“).
- Build se nedělá: Vercel servíruje soubory tak, jak jsou v repu (čisté HTML/CSS/JS).
- Postup: větev → PR → zkontrolovat náhled (desktop i telefon) → merge. Merge jen se souhlasem majitele.

## Co je v repu

| Cesta | Co to je | Generuje se? |
|---|---|---|
| `index.html` | úvodní stránka (česky) | ano, `tools/build_site.py` |
| `ai-automatizace/`, `ai-agenti/`, `integrace/` | služby: AI automatizace, agentní platforma nad kódem a autonomní tým, MCP integrace | ano |
| `grid/`, `nabijecky/`, `navi/index.html` | stránky tří produktů | ano |
| `spoluprace/`, `vyvoj/`, `kontakt/` | spolupráce, vývoj na míru, kontakt | ano |
| `en/…` | anglické verze všech stránek výše | ano |
| `sitemap.xml`, `robots.txt` | pro vyhledávače (obě jazykové verze s hreflang) | ano |
| `img/logo.png`, `img/og-cs.png`, `img/og-en.png` | logo pro strukturovaná data, náhledy pro sdílení | ne, vykreslené písmem Outfit |
| `assets/site.css` | celý vzhled (barvy, rozložení, responzivita, zvětšování snímků) | ne, ruční |
| `assets/site.js` | menu, přepínač jazyka (zapamatuje volbu v cookie `lang`), zvětšování snímků | ne, ruční |
| `middleware.js` | Vercel middleware: výchozí jazyk podle země návštěvníka (přesměrování na `/en/`) | ne, ruční |
| `img/cs/`, `img/en/` | snímky aplikací, česká a anglická sada (WebP, `-sm` = poloviční) | ne, viz níže |
| `tools/build_site.py` | generátor HTML stránek (všechny texty CZ i EN jsou tady) | — |
| `tools/snimky/` | pomůcky na pořizování snímků | — |
| `hormuz/privacy/`, `mochomurka/privacy/`, `prsi/privacy/`, `faraon/privacy/`, `stablegenius/privacy/`, `navi/privacy/` | zásady ochrany soukromí her a Navi (odkazují na ně obchody s aplikacemi) | **ne, neměnit bez důvodu** |
| `prsi/r/` | stránka sdíleného rozdání z hry Prší | ne |
| `.well-known/assetlinks.json` | Android App Links pro `com.sneg.prsi` | **ne, neměnit** |
| `.well-known/apple-app-site-association` | iOS Universal Links pro Prší (`/prsi/r/*`, zdroj `prsi/distribution/web/`); `vercel.json` mu dává `Content-Type: application/json` | **ne, neměnit** |
| `app-ads.txt` | AdMob, musí ležet v kořeni domény | **ne, neměnit** |
| `googleb9198760f025ac60.html` | ověření Google Search Console | **ne, neměnit** |

## Jak upravit text nebo přidat stránku

1. Uprav texty v `tools/build_site.py`. Každý text je ve dvojici `t("česky", "English")`.
2. Spusť `python3 tools/build_site.py` (z kořene repa). Přepíše všechny generované `index.html`.
3. Nikdy needituj vygenerované HTML ručně, při dalším spuštění by se změny ztratily.
4. Nová stránka = funkce s obsahem + řádek v `PAGES` (cesta, klíč, titulek a popis v obou jazycích)
   + odkaz do `SERVICES`, `PRODUCTS` nebo `NAV`. Novou cestu přidej i do `PAGES` v `middleware.js`.
5. Titulek (`<title>`) a popis (`meta description`) jsou hlavní signál pro Google: v titulku má být
   hledaná fráze na začátku, popis do ~155 znaků.

## Jak funguje dvojjazyčnost

- **Každý jazyk má vlastní adresu**: čeština `/<cesta>/`, angličtina `/en/<cesta>/`. Dřív byly oba
  jazyky v jedné stránce a jeden se skrýval; Google pak indexoval jen jednu verzi (podle toho, odkud
  robot přišel), takže se web nemohl ukazovat na české i anglické dotazy zároveň.
- Každá stránka má `canonical`, `hreflang` (cs, en, x-default = cs), `og:locale`, strukturovaná data
  JSON-LD (Organization, u služeb Service a FAQPage) a je v `sitemap.xml`.
- Výchozí jazyk podle **polohy návštěvníka** řeší `middleware.js`: kdo nemá uloženou volbu a není
  z Česka ani Slovenska, je přesměrován na `/en/…`. Uložená volba z přepínače (cookie `lang`) má
  přednost. **Roboti vyhledávačů se nepřesměrovávají**, aby indexovali obě verze.
- Snímky jsou dvakrát: `img/cs/...` a `img/en/...`; stránka bere sadu podle svého jazyka.

## Vyhledávače (SEO)

- Cílové dotazy: AI automatizace, AI agenti, agentní AI, integrace systémů, MCP server, AI analýza
  tiketů, vývoj aplikací na míru (a anglické ekvivalenty). Každá služba má vlastní stránku s frází
  v titulku, nadpisu a URL.
- `sitemap.xml` je potřeba jednou odeslat v Google Search Console (vlastnictví ověřuje
  `googleb9198760f025ac60.html`); po změnách se Google vrací sám.
- Pozici „první na Googlu“ nejde zaručit: rozhoduje i stáří domény, odkazy z jiných webů
  (katalogy firem, LinkedIn, články, partneři) a čas. Tohle je technický a obsahový základ.

## Snímky aplikací

Aplikace Grid, Data nabíječek a Navi běží na neveřejných testovacích adresách s přístupovým
tokenem. **Tokeny ani tyto odkazy do repa nepatří.** Web proto na aplikace neodkazuje a nabízí
„ukázku na vyžádání“.

Aplikace neumí přepnout jazyk (Grid je anglicky, Data nabíječek a Navi česky). Druhá jazyková
sada snímků proto vznikla tak, že se texty v aplikaci **přeložily jen v prohlížeči, těsně před
vyfocením** (skripty v `tools/snimky/preklad-*.js`, vkládají se do konzole / přes nástroj prohlížeče).
Aplikace samotné se nemění.

Postup, který jsme použili (1. 11. 2026):

1. Otevřít aplikaci v Chromu, okno ~1280 × 610 px.
2. Pro druhý jazyk spustit v konzoli příslušný `preklad-*.js` (hlídá i později dokreslené texty).
3. Vyfotit levou a pravou polovinu okna zvlášť ve 1,5× rozlišení (výřez 0–640 a 640–1280).
   Myš odsunout k okraji, aby nebyla na snímku.
4. `python3 tools/snimky/slep_polovicky.py leva.png prava.png grid-kapacita.png`
5. `python3 tools/snimky/na_webp.py <složka-s-png> cs` (nebo `en`) → `img/cs/*.webp` + `-sm.webp`.

Co nejde přeložit: popisky přímo v mapě (názvy měst, zkratky u shluků jako „37 tis.“),
protože je kreslí mapová knihovna do plátna, ne do HTML.

Názvy souborů, které stránky používají:
`grid-kapacita`, `grid-sit`, `grid-odstavky`, `grid-detail`,
`nabijecky-prehled`, `nabijecky-mapa`, `nabijecky-grafy`,
`navi-3d`, `navi-trasa`, `navi-plan`, `navi-graf`, `navi-auto`.

## Proč je to udělané takhle

- **Bez frameworku a bez buildu na Vercelu:** web je malý, má být rychlý a kdokoli (i Claude)
  ho upraví bez instalace závislostí. Generátor je jeden Python soubor bez knihoven.
- **Víc stránek místo jedné dlouhé:** působí profesionálněji a každý produkt má vlastní adresu,
  kterou jde poslat partnerovi.
- **Vzhled:** tmavé pozadí, zelená `#34d399`, písmo Outfit a logo `RS.` se zelenou tečkou jsou
  převzaté z původního webu (logo je oficiální, neměnit).
- **Produkty jsou označené jako prototypy:** fungují na skutečných datech a dají se ukázat,
  ale nejsou hotové pro veřejný provoz. Texty nesmí slibovat víc.
- **Kontakt přes e-mail, ne formulář:** původní formulář nic neodesílal.
- **Responzivita:** pod 980 px jde obsah pod sebe, pod 820 px mobilní menu a v úvodu jen jeden snímek
  (koláž by se na úzkém displeji překrývala). Snímky jdou rozkliknout přes celou obrazovku
  (klik = celá obrazovka, další klik = plná velikost v místě klepnutí, Esc / × = zavřít).

## Pravidla

- Žádné skutečné jméno reálné osoby v obsahu, názvech souborů ani commitech.
- Žádné tajné klíče, tokeny ani neveřejné odkazy do repa.
- Nevratné věci (mazání, merge do `main` = produkce) jen na výslovný pokyn majitele.
- Údaje o firmě (IČO, sídlo, spisová značka) jsou v `tools/build_site.py`, při změně opravit tam.

## Co se nenasazuje

`.vercelignore` vyřazuje z nasazení `README.md`, `CLAUDE.md` a `tools/`, aby interní poznámky
a skripty nebyly veřejně na sro.rs.
