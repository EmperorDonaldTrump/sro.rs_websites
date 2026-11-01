(() => {
const M = {
 "Data nabíječek":"Charger Data","Přehled":"Overview","Mapa":"Map","Grafy":"Charts","Zdroje":"Sources",
 "Veřejné nabíječky v 12 zemích, živý stav z otevřených zdrojů. Počítáme jednotlivé nabíjecí body (EVSE) bez duplicit mezi zdroji.":"Public chargers in 12 countries, live status from open sources. We count individual charging points (EVSE), deduplicated across sources.",
 "Nabíjecích bodů celkem":"Charging points total","Volné":"Available","Obsazené":"Occupied","Mimo provoz":"Out of service","Neznámý stav":"Unknown status",
 "Podle zemí":"By country","volné":"available","obsazené":"occupied","mimo provoz":"out of service","neznámé":"unknown",
 "Nizozemsko":"Netherlands","Německo":"Germany","Francie":"France","Finsko":"Finland","Belgie":"Belgium","Dánsko":"Denmark","Řecko":"Greece",
 "Litva":"Lithuania","Lucembursko":"Luxembourg","Spojené království":"United Kingdom","Rakousko":"Austria","Austrálie":"Australia","Vše":"All",
 "Podíl obsazených bodů ze všech funkčních (volné + obsazené). Snímek každých pět minut, hodinové průměry v čase Praha. Zatím je 22 hodin dat z 1 dne – průměry podle hodiny a dne jsou zatím jen orientační.":"Share of occupied points among all working ones (available + occupied). Snapshot every five minutes, hourly averages in Prague time. So far 22 hours of data from 1 day, so hourly and daily averages are indicative only.",
 "Obsazenost v čase":"Occupancy over time","Nejvytíženější hodiny podle zemí":"Busiest hours by country",
 "Filtry":"Filters","Země":"Country","Provozovatel":"Operator","Výkon":"Power","Stav lokality":"Site status",
 "volná":"available","vše obsazeno":"all occupied","neznámý":"unknown","Všechny":"All","Libovolný":"Any"
};
const R = [
 [/^data před (\d+) (s|min)$/, "data $1 $2 ago"],
 [/^([\d\s]+) lokalit$/, "$1 sites"],
 [/^([\d\s]+) lokalit \(shluky\)$/, "$1 sites (clustered)"],
 [/ volných/g, " available"], [/ obsazených/g, " occupied"], [/ mimo provoz/g, " out of service"], [/ neznámých/g, " unknown"],
 [/^(\d+)\. (\d+)\. (\d\d:\d\d)$/, "$2/$1 $3"]
];
const PH = {"např. Tesla, Ionity, PRE…":"e.g. Tesla, Ionity, PRE…"};
const tr = () => {
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const raw = n.nodeValue, t = raw.trim(); if (!t) continue;
    let out = M[t];
    if (out === undefined) { out = t; for (const [re, rep] of R) out = out.replace(re, rep); }
    if (out !== t) n.nodeValue = raw.replace(t, out);
  }
  document.querySelectorAll('input[placeholder]').forEach(i => { if (PH[i.placeholder]) i.placeholder = PH[i.placeholder]; });
  document.querySelectorAll('option').forEach(o => { if (M[o.text]) o.text = M[o.text]; });
  document.documentElement.lang = 'en';
};
tr();
if (!window.__trObs) { window.__trObs = new MutationObserver(() => { window.__trObs.disconnect(); tr(); window.__trObs.observe(document.body, {subtree:true, childList:true, characterData:true}); }); window.__trObs.observe(document.body, {subtree:true, childList:true, characterData:true}); }
return 'ok';
})()
