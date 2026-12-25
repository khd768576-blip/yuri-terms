// The bare address (withyuri.app/): link previews made by KakaoTalk are Korean, by Zalo Vietnamese. Those apps read the page without telling the
// reader's language, so the page itself cannot choose. Everyone else gets the normal homepage (the page picks the visitor's language).
// _redirects is not applied where a function runs, so "/" is served from /home here.
export async function onRequest({ request, env }) {
  const url = new URL(request.url), ua = request.headers.get("user-agent") || "";
  const path = /kakaotalk-scrap|kakaostory-og-reader/i.test(ua) ? "/ko/" : /zalo/i.test(ua) ? "/vi/" : "/home";
  try {
    const r = await env.ASSETS.fetch(new Request(new URL(path, url), { method: request.method, headers: request.headers }));
    if (r.status === 200 || r.status === 304) { const h = new Headers(r.headers); h.set("vary", "User-Agent"); return new Response(r.body, { status: r.status, headers: h }); }
  } catch (e) {}
  return Response.redirect(new URL("/home", url), 302);
}
