"""Per-language share previews (Dec 21 2026).
Makes og/<lang>.jpg (1200x630) and <lang>/index.html (home.html with that language's title, description and image),
so a withyuri.app/<lang>/ link previews in that language on KakaoTalk, LINE, WhatsApp, Facebook, X.
Texts are the Play Store titles and short descriptions (already reviewed in every language).
Run from the repo root: python3 tools/og_make.py   (needs Python Playwright + Chromium)"""
import json, os, re, html, asyncio, base64
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# the line under a link card: messengers cut anything longer than about two short lines (owner, Dec 26 2026: only the core)
CARD = {'en': '43 free mock tests · pass chance', 'ko': '무료 모의고사 43회 · 합격 예측', 'vi': '43 đề thi thử miễn phí', 'id': '43 simulasi ujian gratis', 'th': 'ข้อสอบจำลองฟรี 43 ชุด', 'tl': '43 libreng mock test', 'zt': '免費模擬考 43 回 · 合格預測', 'my': 'အခမဲ့ စမ်းသပ်စာမေးပွဲ 43 စုံ', 'ne': '43 निःशुल्क नमुना परीक्षा'}
L = {  # site code: (html lang, og:locale, title, short description, headline word)
 "en": ("en", "en_US", "Japanese with Yuri: JLPT & JFT", "Free: 25 JLPT N5–N1 mock tests + 18 JFT-Basic · pass chance & weak spots", "Mock tests"),
 "ko": ("ko", "ko_KR", "일본어 JLPT·JFT 모의고사 · Yuri", "무료 JLPT N5~N1 모의고사 25회·JFT 18회 · 합격 예측·약점 분석 · 9개 언어 해설", "모의고사"),
 "vi": ("vi", "vi_VN", "Học tiếng Nhật JFT·JLPT · Yuri", "18 đề thi thử JFT-Basic cho Kỹ năng đặc định + 25 đề JLPT N5–N1 · miễn phí", "Đề thi thử"),
 "id": ("id", "id_ID", "Belajar Bahasa Jepang JFT·JLPT", "18 simulasi JFT-Basic (SSW/Tokutei Ginou) + 25 JLPT N5–N1 · pembahasan Indonesia", "Simulasi ujian"),
 "th": ("th", "th_TH", "ภาษาญี่ปุ่น JLPT·JFT · Yuri", "ฟรี ข้อสอบจำลอง JLPT N5–N1 25 ชุด + JFT-Basic 18 ชุด · ทำนายผล วิเคราะห์จุดอ่อน", "ข้อสอบจำลอง"),
 "tl": ("fil", "fil_PH", "Japanese with Yuri: JLPT & JFT", "Libreng 25 JLPT N5–N1 mock test + 18 JFT-Basic · tsansang pumasa at kahinaan", "Mock test"),
 "zt": ("zh-Hant-TW", "zh_TW", "日文 JLPT·JFT 模擬考 · Yuri", "免費 JLPT N5–N1 模擬考 25 回 + JFT-Basic 18 回 · 合格預測與弱項分析 · 中文解說", "模擬考"),
 "my": ("my", "my_MM", "ဂျပန်စာ JLPT·JFT · Yuri", "JLPT N5–N1 စမ်းသပ်စာမေးပွဲ 25 စုံ၊ JFT-Basic 18 စုံ · အောင်နိုင်ခြေ၊ အားနည်းချက်", "စမ်းသပ်စာမေးပွဲ"),
 "ne": ("ne", "ne_NP", "Japanese with Yuri: JLPT & JFT", "निःशुल्क 25 JLPT N5–N1 नमुना परीक्षा + 18 JFT-Basic · पास सम्भावना र कमजोरी", "नमुना परीक्षा"),
}
FONT = {"ne": "'FreeSans'", "my": "'Noto Sans Myanmar'", "zt": "'Noto Sans CJK TC'", "th": "'Loma'"}
SITE = "https://withyuri.app"
V = "1226b"
FREE = {"en":"FREE","ko":"무료","vi":"Miễn phí","id":"Gratis","th":"ฟรี","tl":"Libre","zt":"免費","my":"အခမဲ့","ne":"निःशुल्क"}
T = json.JSONDecoder().raw_decode((lambda h: h[h.index("var T={") + 6:])(open(os.path.join(ROOT, "home.html"), encoding="utf-8").read()))[0]   # the strengths come from the homepage texts (k2p, k3h)

def b64(p, mime): return f"data:{mime};base64," + base64.b64encode(open(os.path.join(ROOT, p), "rb").read()).decode()

def card(lang):
    hl, loc, title, desc, word = L[lang]
    f = FONT.get(lang, "'Noto Sans CJK KR'") + ",'Inter','Noto Sans CJK KR','Noto Sans CJK JP',sans-serif"
    return f"""<html><head><meta charset=utf-8><style>
*{{box-sizing:border-box;margin:0}}
body{{width:1200px;height:630px;overflow:hidden;position:relative;background:#F4F1E8;font-family:{f};color:#1B2620}}
.bg{{position:absolute;right:-260px;top:-150px;width:680px;height:680px;border-radius:50%;background:#2F6F55}}
.bg2{{position:absolute;right:330px;bottom:-300px;width:360px;height:360px;border-radius:50%;background:#E4DCC6}}
.l{{position:absolute;left:72px;top:60px;width:640px}}
.br{{display:flex;align-items:center;gap:16px;font:700 32px 'Inter',sans-serif;letter-spacing:-.3px;white-space:nowrap}}
.br img{{width:58px;height:58px;border-radius:14px}}
.big{{margin-top:44px;font:800 128px/0.95 'Inter',sans-serif;letter-spacing:-5px;color:#2F6F55;white-space:nowrap}}
.big i{{font-style:normal;color:#C9A44C;margin:0 6px}}
.w{{margin-top:14px;font-size:62px;font-weight:800;line-height:1.15;letter-spacing:-1px}}
.fr{{display:inline-block;vertical-align:.18em;margin-left:18px;padding:.12em .5em .16em;border-radius:.4em;background:#C9A44C;color:#fff;font-size:.5em;font-weight:800;line-height:1.3;letter-spacing:0}}
.d{{margin-top:26px;width:650px;padding:0;list-style:none;font-size:30px;font-weight:650;line-height:1.35;color:#24332B;word-break:keep-all}}
.d li{{display:flex;gap:14px;align-items:flex-start;margin-top:12px}}.d li i{{flex:none;width:36px;height:36px;margin-top:2px;border-radius:50%;background:#2F6F55;color:#fff;font:800 21px/36px Inter,sans-serif;text-align:center}}
.ph{{position:absolute;right:70px;top:50px;width:290px;border:9px solid #141C17;border-radius:40px;overflow:hidden;background:#EEF2EE;box-shadow:0 40px 70px -24px rgba(10,30,20,.55)}}
.ph img{{display:block;width:100%}}
</style></head><body><div class=bg></div><div class=bg2></div>
<div class=l><div class=br><img src="{b64('s/icon.png','image/png')}">Japanese with Yuri</div>
<div class=big>JLPT<i>·</i>JFT</div><div class=w>{html.escape(word)}<b class=fr>{html.escape(FREE[lang])}</b></div><ul class=d>{"".join(f"<li><i>✓</i><span>{html.escape(x)}</span></li>" for x in ("JLPT N5–N1 × 25 · JFT-Basic × 18", T[lang]["k2p"], T[lang]["k3h"]))}</ul></div>
<div class=ph><img src="{b64(f'hp/{lang}/je_res.webp','image/webp')}"></div></body></html>"""

FIT = """()=>{const w=document.querySelector('.w'),d=document.querySelector('.d');let f=62;while((w.scrollWidth>640||w.getBoundingClientRect().height>62*1.15*1.05)&&f>34){f-=2;w.style.fontSize=f+'px'}
let g=30;while((d.getBoundingClientRect().bottom>600||[...d.querySelectorAll("span")].some(x=>x.getBoundingClientRect().height>g*1.35*2.2))&&g>20){g-=1;d.style.fontSize=g+"px"}return [f,g]}"""

def page(lang):
    s = open(os.path.join(ROOT, "home.html"), encoding="utf-8").read()
    hl, loc, title, desc, word = L[lang]
    url = f"{SITE}/" if lang == "en" else f"{SITE}/{lang}/"
    img = f"{SITE}/og/{lang}.jpg?v={V}"
    e = lambda x: html.escape(x, quote=True)
    s = re.sub(r'<html lang="[^"]*"', f'<html lang="{hl}"', s, count=1)
    s = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(title)}">', s, count=1)
    s = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(CARD[lang])}">', s, count=1)
    s = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', s, count=1)
    s = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{img}">', s, count=1)
    s = re.sub(r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{img}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', s, count=1)
    # Dec 26 2026: search results showed the English title and text for every language
    if lang != "en":
        s = re.sub(r'<title>[^<]*</title>', lambda m: f'<title>{html.escape(title)}{"" if "Yuri" in title else " · Yuri"}</title>', s, count=1)
        s = re.sub(r'<meta name="description" content="[^"]*">', lambda m: f'<meta name="description" content="{e(desc)}">', s, count=1)
    s = re.sub(r'<meta property="og:locale" content="[^"]*">', f'<meta property="og:locale" content="{loc}">', s, count=1)
    if '<meta property="og:locale"' not in s:
        s = s.replace('<meta property="og:type"', f'<meta property="og:locale" content="{loc}">\n<meta property="og:type"', 1)
    alt = "".join(f'<link rel="alternate" hreflang="{L[k][0]}" href="{SITE}/{"" if k == "en" else k + "/"}">\n' for k in L) + f'<link rel="alternate" hreflang="x-default" href="{SITE}/">\n'
    s = re.sub(r'(<link rel="alternate" hreflang="[^"]*" href="[^"]*">\n)+', '', s)
    s = s.replace('<link rel="canonical"', alt + '<link rel="canonical"', 1)
    return s

async def main():
    os.makedirs(os.path.join(ROOT, "og"), exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1200, "height": 630})
        for lang in L:
            await pg.set_content(card(lang)); await pg.wait_for_timeout(300)
            print(lang, await pg.evaluate(FIT))
            await pg.screenshot(path=os.path.join(ROOT, "og", lang + ".jpg"), type="jpeg", quality=88)
        await b.close()
    for lang in L:
        out = os.path.join(ROOT, "home.html") if lang == "en" else os.path.join(ROOT, lang, "index.html")
        os.makedirs(os.path.dirname(out), exist_ok=True)
        txt = page(lang)   # read home.html before opening the output (en writes home.html itself)
        assert len(txt) > 50000, (lang, len(txt))
        open(out, "w", encoding="utf-8").write(txt)
asyncio.run(main())
