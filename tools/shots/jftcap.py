"""JFT-Basic result screen for the store slide, every app language. python3 jftcap.py [langs]"""
import asyncio, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from lib import Cap
LANGS = sys.argv[1:] or ['ko', 'en', 'vi', 'id', 'th', 'tl', 'zt', 'my']
ME = {'ko': ('지우', 'KR'), 'en': ('Alex', 'US'), 'vi': ('Lan', 'VN'), 'id': ('Rina', 'ID'), 'th': ('Ploy', 'TH'), 'tl': ('Mika', 'PH'), 'zt': ('小雨', 'TW'), 'my': ('Thiri', 'MM'), 'ne': ('Sita', 'NP')}
RUN = r"""async ()=>{
  await new Promise(r => loadJft(() => r()));
  S.mkEx = 'jft'; save();
  JX = jxBuild(JFT.sets[0]); L = {jft:1, mk:{lv:'N4'}};
  let k = 0; JX.secs.forEach(s => s.qs.forEach(x => { JX.ans[x.key] = [3, 9, 17, 22, 28, 31, 36, 41, 44, 47].includes(k++) ? 1 : 0; }));   /* 40 of 50 right */
  jxFinish(); document.querySelectorAll(".scrim").forEach(x => x.remove()); window.scrollTo(0, 0); return JX.res; }"""
async def main():
  async with Cap(2) as c:
    for lang in LANGS:
      lib.SHOTS = os.path.join(lib.HERE, 'out', 'src_' + lang); os.makedirs(lib.SHOTS, exist_ok=True)
      n, cc = ME[lang]
      await c.page(lang, {'nick': n, 'cc': cc, 'ava': ''.join(chr(0x1F1E6 + ord(ch) - 65) for ch in cc)})
      r = await c.js(RUN, wait=1200); print(lang, r)
      await c.shot('jft')
      url = await c.js("async ()=>{ const cv = await shDraw('exam', exCard()); return cv.toDataURL('image/jpeg', 0.92); }", wait=0)
      import base64 as _b64; open(f'{lib.SHOTS}/jft_card.jpg', 'wb').write(_b64.b64decode(url.split(',')[1])); print('shot jft_card')
asyncio.run(main())
