// Friend invites from the app: https://withyuri.app/i/<lang>/<CODE>
// Messengers get a link card in the sender's language; a person on Android goes straight to Google Play with the friend code
// (Install Referrer, read by the app on its first launch); everyone else goes to the homepage. Nothing is stored.
const APP = "com.japanesewithyuri.android", V = "1226b";
const T = {
  en: ["Let's learn Japanese together!", "Install it and we'll be friends automatically · JLPT N5–N1, JFT-Basic"],
  ko: ["같이 일본어 공부해요!", "설치하면 자동으로 친구가 돼요 · JLPT N5–N1, JFT-Basic"],
  vi: ["Cùng học tiếng Nhật nhé!", "Cài app là tự động kết bạn · JLPT N5–N1, JFT-Basic"],
  id: ["Mari belajar bahasa Jepang bersama!", "Pasang aplikasinya, kita langsung berteman · JLPT N5–N1, JFT-Basic"],
  th: ["มาเรียนภาษาญี่ปุ่นด้วยกัน!", "ติดตั้งแล้วจะเป็นเพื่อนกันอัตโนมัติ · JLPT N5–N1, JFT-Basic"],
  tl: ["Mag-aral tayo ng Japanese!", "I-install at awtomatiko tayong magiging magkaibigan · JLPT N5–N1, JFT-Basic"],
  zt: ["一起學日文吧！", "安裝後就會自動成為好友 · JLPT N5–N1, JFT-Basic"],
  my: ["ဂျပန်စာ အတူတူ လေ့လာကြရအောင်!", "ထည့်သွင်းလိုက်ရင် အလိုအလျောက် သူငယ်ချင်း ဖြစ်သွားပါမယ် · JLPT N5–N1, JFT-Basic"],
  ne: ["सँगै जापानी भाषा सिकौं!", "इन्स्टल गर्नुहोस्, हामी आफैं साथी बन्नेछौं · JLPT N5–N1, JFT-Basic"]
};
const HTML = { tl: "fil", zt: "zh-Hant-TW" }, OG = { en: "en_US", ko: "ko_KR", vi: "vi_VN", id: "id_ID", th: "th_TH", tl: "tl_PH", zt: "zh_TW", my: "my_MM", ne: "ne_NP" };
const BOT = /bot\b|bot\/|crawl|spider|scrap|preview|facebookexternalhit|facebookcatalog|og-reader|whatsapp|viber|line-poker|telegram|slack|discord|embed/i;

export function onRequest({ request }) {
  const url = new URL(request.url), ua = request.headers.get("user-agent") || "", p = url.pathname.split("/").filter(Boolean).slice(1);
  const lang = Object.hasOwn(T, p[0] || "") ? p[0] : "en";
  const raw = (p[Object.hasOwn(T, p[0] || "") ? 1 : 0] || "").replace(/-/g, "").toUpperCase(), code = /^[A-Z0-9]{8}$/.test(raw) ? raw : "";
  const play = "https://play.google.com/store/apps/details?id=" + APP + (code ? "&referrer=" + code : ""), home = "https://withyuri.app/" + (lang === "en" ? "" : lang + "/");
  if (/^Mozilla\//.test(ua) && /Android/i.test(ua) && !BOT.test(ua))
    return new Response(null, { status: 302, headers: { location: play, "cache-control": "no-store", vary: "User-Agent" } });
  const [t, d] = T[lang], img = `https://withyuri.app/og/${lang}.jpg?v=${V}`, me = `https://withyuri.app/i/${lang}/${code}`;
  const html = `<!doctype html><html lang="${HTML[lang] || lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>${t} · Japanese with Yuri</title><meta name="description" content="${d}">
<meta property="og:type" content="website"><meta property="og:site_name" content="Japanese with Yuri"><meta property="og:locale" content="${OG[lang]}">
<meta property="og:title" content="${t} · Japanese with Yuri"><meta property="og:description" content="${d}"><meta property="og:url" content="${me}">
<meta property="og:image" content="${img}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<style>body{margin:0;min-height:100vh;display:flex;align-items:center;justify-content:center;background:#f5f0e6;color:#1c2621;font:16px/1.6 system-ui,sans-serif;text-align:center}main{padding:24px;max-width:480px}img{width:100%;height:auto;border-radius:16px}a{display:inline-block;margin-top:16px;padding:14px 28px;border-radius:14px;background:#1c2621;color:#fff;text-decoration:none;font-weight:600}</style></head>
<body><main><img src="${img}" alt="Japanese with Yuri"><h1 style="font-size:24px">${t}</h1><p>${d}</p><a href="${play}">Google Play</a></main>
<script>location.replace(/Android/i.test(navigator.userAgent)?${JSON.stringify(play)}:${JSON.stringify(home)})</script></body></html>`;
  return new Response(html, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store", vary: "User-Agent" } });
}
