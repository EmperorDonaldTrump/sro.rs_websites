(() => {
const M = {
 "Zdroje dat":"Data sources","Nejrychlejší trasa je zároveň bezpečná.":"The fastest route is also the safe one.",
 "Bezpečné silnice":"Safe roads","Nejrychlejší":"Fastest","Plán nabíjení · Enyaq":"Charging plan · Enyaq","Start":"Start","Zpět":"Back",
 "Plán nabíjení":"Charging plan","Rychleji":"Faster","méně zastávek":"fewer stops","Jistěji":"Safer","se zálohou":"with backup",
 "2 °C: nabíjení bude pomalejší":"2 °C: charging will be slower",
 "Baterie se pod 10 °C nabíjí zhruba o čtvrtinu pomaleji a auto víc spotřebuje.":"Below 10 °C the battery charges about a quarter slower and the car uses more energy.",
 "NABITÍ PODÉL TRASY":"CHARGE ALONG THE ROUTE","Nabití podél trasy":"Charge along the route","ZASTÁVKY":"STOPS","Zastávky":"Stops",
 "Jet s tímto plánem":"Drive with this plan","odhad":"estimate","baterie v cíli":"battery at arrival",
 "jisté nabití":"guaranteed charge","rozsah odhadu":"estimate range","rezerva 10 %":"10 % reserve",
 "Elektromobil":"Electric car","Zobrazovat plán nabíjení":"Show charging plan","Jinak navigace nabíjení nenavrhuje.":"Otherwise the navigation won't suggest charging.",
 "AUTO":"CAR","Auto":"Car","kWh baterie":"kWh battery","kW max. DC":"kW max. DC","km WLTP":"km WLTP","0 %":"0 %","100 % nabití":"100 % charge",
 "Křivka je obecný odhad.":"The curve is a general estimate.",
 "Skutečné nabíjení se může lišit o desítky procent. Plán proto ukazuje časy jako „≈“ a nabíjí s rezervou.":"Real charging can differ by tens of percent, so the plan shows times as “≈” and charges with a reserve.",
 "Hotovo":"Done","PLÁNOVÁNÍ":"PLANNING","Konec":"End","Radar":"Speed camera","Možný radar":"Possible speed camera",
 "Moje poloha":"My location","Navigovat":"Navigate","Simulace":"Simulation"
};
const R = [
 [/^příjezd /, "arrival "],
 [/^(\d+) zastávka$/, "$1 stop"], [/^(\d+) zastávky$/, "$1 stops"],
 [/^, stojíte (\d+) min \(nabíjení ≈(\d+) min\)$/, ", stopped $1 min (charging ≈$2 min)"],
 [/^Příjezd$/, "Arrival"], [/^\(odjezd (.+)\)$/, "(departure $1)"],
 [/^(\d+) °C předpověď$/, "$1 °C forecast"],
 [/^až (\d+) kW$/, "up to $1 kW"],
 [/^m n\. m\. · /, "m a.s.l. · "],
 [/^pak /, "then "]
];
const tr = () => {
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const raw = n.nodeValue, t = raw.trim(); if (!t) continue;
    let out = M[t];
    if (out === undefined) { out = t; for (const [re, rep] of R) out = out.replace(re, rep); }
    if (out !== t) n.nodeValue = raw.replace(t, out);
  }
  document.documentElement.lang = 'en';
};
tr();
if (!window.__trObs) { window.__trObs = new MutationObserver(() => { window.__trObs.disconnect(); tr(); window.__trObs.observe(document.body, {subtree:true, childList:true, characterData:true}); }); window.__trObs.observe(document.body, {subtree:true, childList:true, characterData:true}); }
return 'ok';
})()

// Druhý průchod: texty s pevnými mezerami (NBSP) a skládané věty, které první mapa nezachytí.
(() => {
const norm = s => s.replace(/[   ]/g, ' ').replace(/\s+/g, ' ').trim();
const tr2 = () => {
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = w.nextNode())) {
    const t = norm(n.nodeValue); if (!t) continue; let m, out;
    if ((m = t.match(/^, stojíte (\d+) min \(nabíjení ≈ ?(\d+) min\)$/))) out = `, ${m[1]} min stop (charging ≈${m[2]} min)`;
    else if ((m = t.match(/^(-?\d+) °C předpověď$/))) out = `${m[1]} °C forecast`;
    else if ((m = t.match(/^(-?\d+) °C: nabíjení bude pomalejší$/))) out = `${m[1]} °C: charging will be slower`;
    else if (/^Baterie se pod 10/.test(t)) out = 'Below 10 °C the battery charges about a quarter slower and the car uses more energy.';
    else if ((m = t.match(/^m n\. m\. · (.*)$/))) out = `m a.s.l. · ${m[1]}`;
    else if (t === 'jisté nabití') out = 'guaranteed charge';
    else if (t === 'rozsah odhadu') out = 'estimate range';
    else if (t === 'rezerva 10 %') out = '10 % reserve';
    if (out) n.nodeValue = out;
  }
};
tr2();
if (!window.__trObs2) { window.__trObs2 = new MutationObserver(() => { window.__trObs2.disconnect(); tr2(); window.__trObs2.observe(document.body, {subtree:true, childList:true, characterData:true}); }); window.__trObs2.observe(document.body, {subtree:true, childList:true, characterData:true}); }
return 'ok';
})()
