# sro.rs — web RS s.r.o.

Firemní web **RS s.r.o.** (B2B: data a software pro energetiku a elektromobilitu) a k tomu
technické stránky her (zásady ochrany soukromí, `app-ads.txt`, App Links).
Herní studio má vlastní web jinde (sneg.cz). Tady jsou vážné aplikace pro partnery, investory
a dotační projekty.

## Nasazení

- Hosting: **Vercel**, projekt `srorswebovky`, napojený na tento GitHub repozitář.
- **Push / merge do `main` = okamžité nasazení do produkce** na https://sro.rs.
- Každá jiná větev (a PR) dostane náhled na adrese `srorswebovky-git-<větev>-…vercel.app` (odkaz najdeš u commitu/PR ve stavu „Vercel“).
- Build se nedělá: Vercel servíruje soubory tak, jak jsou v repu (čisté HTML/CSS/JS).
- Postup: větev → PR → zkontrolovat náhled (desktop i telefon) → merge. Merge jen se souhlasem majitele.

## Co je v repu

| Cesta | Co to je | Generuje se? |
|---|---|---|
| `index.html` | úvodní stránka | ano, `tools/build_site.py` |
| `grid/`, `nabijecky/`, `navi/` | stránky tří produktů | ano |
| `spoluprace/`, `vyvoj/`, `kontakt/` | spolupráce, vývoj na míru, kontakt | ano |
| `assets/site.css` | celý vzhled (barvy, rozložení, responzivita, zvětšování snímků) | ne, ruční |
| `assets/site.js` | přepínač CZ/EN, menu, zvětšování snímků (lightbox) | ne, ruční |
| `middleware.js` | Vercel middleware: země návštěvníka do cookie `geo` (výchozí jazyk) | ne, ruční |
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
4. Nová stránka = nové volání `page("cesta/index.html", ...)` na konci skriptu a odkaz do `NAV` nebo `PRODUCTS`.

## Jak funguje dvojjazyčnost

- Každá stránka obsahuje oba jazyky. Elementy mají `data-l="cs"` nebo `data-l="en"`
  a CSS skryje ten neaktivní (`html[data-lang]`).
- Výchozí jazyk podle **polohy návštěvníka**: Česko a Slovensko → čeština, jinak angličtina.
  Zemi z IP adresy zná Vercel (`x-vercel-ip-country`), `middleware.js` ji uloží do cookie `geo`
  a malý skript v `<head>` podle ní nastaví jazyk ještě před vykreslením (stránka neproblikne).
- Pořadí: ruční volba v přepínači (`localStorage`) > poloha (cookie `geo`) > jazyk prohlížeče
  (záloha, např. při lokálním testování bez Vercelu).
- Snímky jsou taky dvakrát: `img/cs/...` a `img/en/...`, přepínají se stejně.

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
