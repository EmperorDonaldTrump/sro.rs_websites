# Pokyny pro Clauda — repo sro.rs_websites

Nejdřív si přečti `README.md` (co je kde, jak se nasazuje, proč je to takhle). Tady jen to podstatné.

- **Merge / push do `main` = produkce na https://sro.rs (Vercel).** Pracuj ve větvi, otevři PR,
  zkontroluj náhled Vercelu na desktopu i na telefonu (šířka 390 px) a **mergeuj sám, bez čekání na schválení**
  (Zdeněk 10. 12. 2026: „nasazování našich vlastních webů se má dít automaticky bez mého svolení“). Podmínka:
  náhled prošel (nic nepřetéká, obrázky, konzole bez chyb) a po merge ověřit ostrou adresu. Zdeňkovi se to
  oznamuje až po nasazení. Výjimka, kde se dál ptá: smazání stránky, změna domény/DNS a odkazy, na které
  míří obchody (`app-ads.txt`, `.well-known/assetlinks.json`, `googleb*.html`).
- **Stránky se generují:** texty a struktura jsou v `tools/build_site.py`, po změně spusť
  `python3 tools/build_site.py`. Vygenerované `index.html` ručně needituj.
- Vzhled: `assets/site.css`, chování (jazyk, menu, zvětšování snímků): `assets/site.js`.
- Každý text má českou i anglickou verzi (`t("cs", "en")`); generátor z nich udělá dvě stránky
  (`/cesta/` a `/en/cesta/`) s hreflang a záznamem v `sitemap.xml`. Snímky jsou v `img/cs/` a `img/en/`.
  Když přidáš snímek, přidej obě jazykové verze. Novou stránku přidej i do `PAGES` v `middleware.js`.
- Kanonická doména je `https://www.sro.rs` (holá doména přesměrovává na www).
- Web je postavený hlavně na AI automatizaci, AI agentech a integracích (Robinovy podklady 11/2026).
  Stavy (V provozu / Pilot / Prototyp) odpovídají podkladům; nepovyšuj je bez potvrzení.
- **Neměnit bez důvodu:** zásady ochrany soukromí her (`*/privacy/`), `prsi/r/`, `app-ads.txt`,
  `.well-known/assetlinks.json`, `googleb*.html`. Odkazují na ně obchody s aplikacemi a AdMob.
- Logo `RS.` (zelená tečka) a zelená barva jsou oficiální, neměnit.
- Produkty Grid, Data nabíječek a Navi jsou **prototypy** — texty nesmí tvrdit, že jsou hotové.
- Do repa nikdy: tokeny, neveřejné odkazy na testovací aplikace, hesla, skutečná jména osob.
- Ověření před PR: vyrenderuj stránky (Playwright / prohlížeč) na 1280 px a 390 px, zkontroluj,
  že nic nepřetéká do strany, obrázky se načtou a konzole nehlásí chyby.
