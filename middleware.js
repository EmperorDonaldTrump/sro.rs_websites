// Vercel Routing Middleware: předá stránce zemi návštěvníka (z IP adresy) v cookie "geo".
// Stránka podle ní zvolí výchozí jazyk: CZ/SK → čeština, jinak angličtina.
// Ruční volba v přepínači CZ/EN (localStorage) má vždy přednost.
export const config = {
  matcher: ['/', '/grid/:path*', '/nabijecky/:path*', '/navi/:path*', '/spoluprace/:path*', '/vyvoj/:path*', '/kontakt/:path*'],
};

export default function middleware(request) {
  const country = (request.headers.get('x-vercel-ip-country') || '').toUpperCase().replace(/[^A-Z]/g, '').slice(0, 2);
  const headers = { 'x-middleware-next': '1' };
  if (country) headers['set-cookie'] = `geo=${country}; Path=/; Max-Age=86400; SameSite=Lax; Secure`;
  return new Response(null, { headers });
}
