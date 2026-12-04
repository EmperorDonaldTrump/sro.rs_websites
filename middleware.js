// Vercel Routing Middleware: výchozí jazyk podle země návštěvníka.
// Čeština je na /<cesta>/, angličtina na /en/<cesta>/ (každý jazyk má vlastní adresu kvůli Googlu).
// - Uložená volba z přepínače (cookie "lang") má vždy přednost.
// - Bez volby: návštěvník mimo Česko a Slovensko dostane anglickou verzi.
// - Roboti vyhledávačů se nepřesměrovávají: vidí obě verze propojené přes hreflang.
// Middleware se týká jen generovaných stránek, ne zásad ochrany soukromí ani jiných souborů.
const PAGES = new Set(['', 'ai-automatizace', 'ai-agenti', 'integrace', 'grid', 'nabijecky', 'navi', 'spoluprace', 'vyvoj', 'kontakt']);
const BOT = /bot|crawl|spider|slurp|google|bing|yandex|baidu|duckduck|facebookexternalhit|embedly|preview|lighthouse|headless|validator/i;

export const config = {
  matcher: ['/', '/en', '/en/', '/en/:page', '/en/:page/', '/:page', '/:page/'],
};

function redirect(url, lang) {
  return new Response(null, {
    status: 307,
    headers: {
      Location: url.toString(),
      'Set-Cookie': `lang=${lang}; Path=/; Max-Age=31536000; SameSite=Lax; Secure`,
      'Cache-Control': 'private, no-store',
    },
  });
}

export default function middleware(request) {
  const url = new URL(request.url);
  const parts = url.pathname.split('/').filter(Boolean);
  const isEn = parts[0] === 'en';
  const key = (isEn ? parts.slice(1) : parts).join('/');
  if (!PAGES.has(key)) return new Response(null, { headers: { 'x-middleware-next': '1' } });

  const ua = request.headers.get('user-agent') || '';
  if (BOT.test(ua)) return new Response(null, { headers: { 'x-middleware-next': '1' } });

  const cookie = request.headers.get('cookie') || '';
  const pref = (cookie.match(/(?:^|;\s*)lang=(cs|en)/) || [])[1];
  const country = (request.headers.get('x-vercel-ip-country') || '').toUpperCase();
  const want = pref || (country && country !== 'CZ' && country !== 'SK' ? 'en' : null);

  if (want === 'en' && !isEn) {
    url.pathname = '/en/' + (key ? key + '/' : '');
    return redirect(url, 'en');
  }
  if (want === 'cs' && isEn) {
    url.pathname = '/' + (key ? key + '/' : '');
    return redirect(url, 'cs');
  }
  return new Response(null, { headers: { 'x-middleware-next': '1' } });
}
