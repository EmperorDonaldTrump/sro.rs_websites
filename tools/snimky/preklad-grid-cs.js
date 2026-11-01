(() => {
const M = {
 "Capacity":"Kapacita","Network":"Síť","Outages":"Odstávky","Data fresh":"Data aktuální","(freshness of 28 sources)":"(aktuálnost 28 zdrojů)",
 "Glossary":"Slovníček","Sources":"Zdroje","Connection capacity":"Kapacita pro připojení",
 "Where the grid has room for a new connection, from the operators' own published data.":"Kde má síť místo pro nové připojení, podle dat zveřejněných provozovateli.",
 "Highlight supply path":"Zvýraznit napájecí cestu","Show capacity":"Zobrazit kapacitu","What do you want to connect?":"Co chcete připojit?",
 "Generation":"Výroba","feed-in, PV, wind":"FVE, vítr, dodávka","Storage":"Úložiště","BESS":"baterie","Consumption":"Odběr","new load":"nový odběr",
 "Voltage level":"Napěťová hladina","LV":"NN","MV":"VN","HV":"VVN","EHV":"ZVN","Time":"Období","Now":"Nyní",
 "Show areas with capacity":"Zobrazit oblasti s kapacitou","High":"Vysoká","Medium":"Střední","Low":"Nízká","Unavailable":"Nedostupná","Unknown":"Neznámá",
 "Generation capacity · MV":"Kapacita pro výrobu · VN","dashed = estimated":"čárkovaně = odhad","110 kV line capacity":"kapacita vedení 110 kV",
 "substation with published capacity":"rozvodna se zveřejněnou kapacitou","What is here?":"Co je tady?",
 "Grid network":"Elektrická síť","Power lines, cables and substations. Brighter and wider means higher voltage.":"Vedení, kabely a rozvodny. Čím jasnější a širší čára, tím vyšší napětí.",
 "Voltage":"Napětí","< 1 kV / untagged":"< 1 kV / bez údaje","Objects":"Objekty","Overhead lines":"Venkovní vedení","Underground cables":"Podzemní kabely",
 "Substations":"Rozvodny","Transformers":"Transformátory","Power plants":"Elektrárny","Service areas":"Obsluhované oblasti",
 "Lines, cables and substations are":"Vedení, kabely a rozvodny jsou data",
 "data (ODbL), not operator schematics. MV and LV coverage is incomplete. Service areas: PREdistribuce (Prague) publishes them; EG.D's are estimated (dashed).":"(ODbL), ne schémata provozovatelů. Pokrytí VN a NN je neúplné. Obsluhované oblasti zveřejňuje PREdistribuce (Praha); u EG.D jsou odhadnuté (čárkovaně).",
 "underground cable":"podzemní kabel","substation":"rozvodna","power plant":"elektrárna",
 "Planned and current outages published by the operators.":"Plánované a probíhající odstávky zveřejněné provozovateli.",
 "Status":"Stav","Active now":"Probíhá","Scheduled":"Plánovaná","Scheduled outages starting within":"Plánované odstávky začínající do",
 "Today":"Dnes","7 days":"7 dní","30 days":"30 dní","Any time":"Kdykoli",
 "Operators":"Provozovatelé","all":"vše","Czechia":"Česko","Austria":"Rakousko","Slovakia":"Slovensko","density, zoomed out":"hustota při oddálení",
 "No EG.D outages: the feed needs access from EG.D.":"Odstávky EG.D chybí: zdroj vyžaduje přístup od EG.D.",
 "Generation at MV, now":"Výroba na VN, nyní","Published capacity at this point":"Zveřejněná kapacita v tomto místě","Level / time":"Hladina / období",
 "(PDF map)":"(mapa v PDF)","(interactive map)":"(interaktivní mapa)","(interactive map, distribution substation 829)":"(interaktivní mapa, trafostanice 829)",
 "Go to":"Přejít na","Advanced":"Pokročilé"
};
const R = [
 [/^Czech operators publish planned outages only;.*$/s, "Čeští provozovatelé zveřejňují jen plánované odstávky, někteří rakouští a slovenští i neplánované. „Probíhá“ = začala a ještě neskončila. Odstávky EG.D chybí: zdroj vyžaduje přístup od EG.D."],
 [/as of (\d{4}-\d\d-\d\d)/, "k $1"],
 [/\bnow\b/, "nyní"],
 [/^Consumption · /, "Odběr · "], [/^Generation · /, "Výroba · "],
 [/· LV$/, "· NN"], [/· MV$/, "· VN"], [/· HV$/, "· VVN"], [/· EHV$/, "· ZVN"]
];
const PH = {"Address, place or lat, lon":"Adresa, místo nebo souřadnice"};
const tr = () => {
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const raw = n.nodeValue, t = raw.trim(); if (!t) continue;
    let out = M[t];
    if (out === undefined) { out = t; for (const [re, rep] of R) out = out.replace(re, rep); }
    if (out !== t) n.nodeValue = raw.replace(t, out);
  }
  document.querySelectorAll('input[placeholder]').forEach(i => { if (PH[i.placeholder]) i.placeholder = PH[i.placeholder]; });
};
tr();
if (!window.__trObs) { window.__trObs = new MutationObserver(() => { window.__trObs.disconnect(); tr(); window.__trObs.observe(document.body, {subtree:true, childList:true, characterData:true}); }); window.__trObs.observe(document.body, {subtree:true, childList:true, characterData:true}); }
return 'ok';
})()
