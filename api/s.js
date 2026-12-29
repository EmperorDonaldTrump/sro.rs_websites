// The share link of the exam apps (repo testy, card studio-web-odkaz-sdileni; Zdeněk 28. 12. 2026: what a player
// shares leads through one link on our domain that sends each device where it can install the app).
// /<page>/s?z=<source> answers a person's browser with a 302: Android → Google Play with a referrer (the store's
// acquisition report shows shares), iPhone/iPad → App Store once the app is there, anything else → the app's page here.
// Nothing is counted or stored: the apps promise no measuring.
const APLIKACE = {
  'zkousky-finance': {
    id: 'finance',
    jazyk: 'cs',
    balicek: 'com.sneg.testy.finance',
    web: 'https://www.sro.rs/zkousky-finance/',
    obrazek: 'https://www.sro.rs/img/cs/zkousky-domu.webp',
    // Store title and short description (distribution/finance/listing/cs-CZ in testy, read by a second reader).
    nazev: 'Zkoušky nanečisto: finance',
    popis: 'Zkoušky ČNB napoprvé: pojištění, investice, úvěry. Procvič a zkus nanečisto.',
    hrat: 'Otevřít',
  },
  'zkousky-autoskola': {
    id: 'autoskola',
    jazyk: 'cs',
    balicek: 'com.sneg.testy.autoskola',
    web: 'https://www.sro.rs/zkousky-autoskola/',
    obrazek: 'https://www.sro.rs/img/cs/autoskola-otazka.webp',
    nazev: 'Autoškola testy nanečisto 2027',
    popis: 'Testy na řidičák A, B, C i D nanečisto. Nové znění otázek pro 2027, bez reklam.',
    hrat: 'Otevřít',
  },
  'skusky-financie': {
    id: 'financesk',
    jazyk: 'sk',
    balicek: 'com.sneg.testy.financesk',
    // No page of its own yet: Google Play's web page shows the app on any device.
    web: 'https://play.google.com/store/apps/details?id=com.sneg.testy.financesk',
    obrazek: 'https://www.sro.rs/img/og-cs.png',
    nazev: 'Skúšky nanečisto: financie',
    popis: 'Otázky NBS na odborné skúšky: precvič si ich a skús skúšku nanečisto.',
    hrat: 'Otvoriť',
  },
};
// Each app's App Store id once it is there (one line each, nothing else changes).
const APP_STORE = { finance: '', autoskola: '', financesk: '' };
const ZDROJE = ['sdileni', 'doporuceni'];

const ROBOT = /bot|crawler|spider|preview|facebookexternalhit|whatsapp|telegram|slack|discord|viber|mastodon/i;

function html(text) {
  return String(text).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function platforma(ua) {
  const u = String(ua || '');
  if (/android/i.test(u)) return 'android';
  // iPadOS 13+ says "Macintosh"; the user agent alone cannot tell it from a Mac, so it gets the web.
  if (/iphone|ipad|ipod/i.test(u)) return 'ios';
  return 'jine';
}

function cil(a, ua, z) {
  const zdroj = ZDROJE.includes(z) ? z : 'sdileni';
  const p = platforma(ua);
  if (p === 'android') {
    // https, not market://: the in-app browsers of chat apps open the Play Store app only from an https link.
    // Same utm words as the app's own store links (odkazSMerenim in testy lib/jadro/aplikace.dart).
    const referrer = encodeURIComponent(`utm_source=${zdroj}&utm_medium=aplikace&utm_campaign=${a.id}`);
    return `https://play.google.com/store/apps/details?id=${a.balicek}&referrer=${referrer}`;
  }
  if (p === 'ios' && APP_STORE[a.id]) return `https://apps.apple.com/app/id${APP_STORE[a.id]}`;
  return a.web;
}

// The page with the picture. A chat's robot reads it to draw the card; in end-to-end encrypted chats the sender's
// own phone builds the card with an ordinary phone user agent (Přihořívá, Messenger 29. 12. 2026), so whatever does
// not say it opens the link as a browser gets this page too, and the script takes a person further.
function nahled(stranka, a, dal) {
  const adresa = `https://www.sro.rs/${stranka}/s`;
  const meta = [
    ['og:type', 'website'], ['og:site_name', a.nazev], ['og:title', a.nazev], ['og:description', a.popis],
    ['og:url', adresa], ['og:image', a.obrazek],
  ].map(([k, x]) => `<meta property="${k}" content="${html(x)}">`).join('\n');
  const dalsi = dal
    ? `<p><a href="${html(dal)}">${html(a.hrat)}</a></p>
<script>location.replace(${JSON.stringify(dal).replace(/</g, '\\u003c')});</script>
<noscript><meta http-equiv="refresh" content="1;url=${html(dal)}"></noscript>`
    : '';
  return `<!doctype html>
<html lang="${a.jazyk}">
<head>
<meta charset="utf-8">
<title>${html(a.nazev)}</title>
<meta name="description" content="${html(a.popis)}">
${meta}
<meta name="twitter:card" content="summary_large_image">
</head>
<body><p>${html(a.popis)}</p>${dalsi}</body>
</html>
`;
}

module.exports = (req, res) => {
  const q = req.query || {};
  const stranka = String(q.a || '');
  const a = Object.prototype.hasOwnProperty.call(APLIKACE, stranka) ? APLIKACE[stranka] : null;
  if (!a) {
    res.setHeader('location', 'https://www.sro.rs/');
    return res.status(302).end();
  }
  const ua = String((req.headers && req.headers['user-agent']) || '');
  res.setHeader('content-type', 'text/html; charset=utf-8');
  if (ROBOT.test(ua)) {
    res.setHeader('cache-control', 'public, max-age=3600');
    // The same address answers a person with a redirect: no shared cache may hand them the robot's page.
    res.setHeader('vary', 'user-agent');
    return res.status(200).end(nahled(stranka, a, ''));
  }
  const kam = cil(a, ua, q.z);
  res.setHeader('cache-control', 'no-store');
  res.setHeader('vary', 'user-agent, sec-fetch-mode');
  if (String((req.headers && req.headers['sec-fetch-mode']) || '').toLowerCase() !== 'navigate') {
    return res.status(200).end(nahled(stranka, a, kam));
  }
  res.setHeader('location', kam);
  return res.status(302).end();
};

module.exports.cil = cil;
module.exports.platforma = platforma;
module.exports.nahled = nahled;
module.exports.APLIKACE = APLIKACE;
