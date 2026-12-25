import asyncio, json, os
from playwright.async_api import async_playwright
import os as _o
HERE=_o.path.dirname(_o.path.abspath(__file__))
URL=_o.environ.get('APP_URL') or 'file://'+_o.path.join(HERE,'..','preview','index.html')   # APP_URL: capture the current app build instead of the preview copy
SHOTS=_o.path.join(HERE,'out','src')
# fake "now": Saturday 2026-11-14 16:10 JST so the Sun..Sat week chart is filled (league week closes Sun 18:00)
NOW_MS = 1794985800000  # set below by python
import datetime
NOW_MS = int(datetime.datetime(2026,11,14,16,10,tzinfo=datetime.timezone(datetime.timedelta(hours=9))).timestamp()*1000)
CLOCK = """(()=>{const OFF=%d-Date.now();const _D=Date;
function D(...a){ if(!new.target) return new _D(_D.now()+OFF).toString(); return a.length?new _D(...a):new _D(_D.now()+OFF); }
D.prototype=_D.prototype; D.now=()=>_D.now()+OFF; D.parse=_D.parse; D.UTC=_D.UTC; window.Date=D;})();""" % NOW_MS
BASE = {"onb":True,"lang":"en","tour":1,"tourTk":1,"tourTkB":1,"ccAsk":0,"cc":"US","nick":"Alex","vAsk":True,"ill":"a","wn":999}
TOURS = "tour tourBst tourDeep tourJg tourJk tourJv tourKc tourKq tourMiss tourMk tourMkP tourMkQ tourNavPhr tourPhL tourPhS tourPhr2 tourQsv tourRv tourRw tourTkB tourWl tourWr tourHp tourLg2 tourMe tourQw tourTk tourTkT tourWdK tourWd2 tourRkLv tourRkCc tourBst".split()
for k in TOURS: BASE[k]=1

POP = r"""(lang)=>{
  const d0 = new Date(); const ds = n => { const d = new Date(); d.setDate(d.getDate()-n); return dstr(d); };
  S.lang = lang; S.xp = 12480; S.streak = 27; S.last = today(); S.day = today(); S.dayXp = 640; S.lvl = 'N4';
  S.hearts = {n:HMAX, t:Date.now()}; S.noAdsUntil = Date.now() + 20*864e5; S.gift = today(); S.boost = {until:0, d:today(), n:5};
  // XP history: 60 days, this week Sun..Sat filled
  const h = {}; const wkXp = [820, 1150, 540, 960, 1240, 710, 640];  // Sun..Sat(today)
  for (let n = 60; n >= 0; n--){ const xp = n <= 6 ? wkXp[6-n] : 180 + ((n*137) % 700); h[ds(n)] = {xp, a: Math.round(xp/8), c: Math.round(xp/9)}; }
  S.hist = h; S.stats = {a:4210, c:3790};
  S.ach = {rounds:186, best:34, perfect:23, rev:128, wrote:148, calls:12};
  S.lg = {tier:3, best:3}; S.lgSeenBest = 3;
  delete S.wk; // wk() rebuilds
  // learned: all hiragana topics + a few word topics partly
  const L = {}; TOPICS.forEach((t, i) => { if (i <= 3) L[i] = t.items.map(x => x.jp); else if (i < 14) L[i] = t.items.slice(0, Math.ceil(t.items.length * (0.3 + (i%4)*0.2))).map(x => x.jp); });
  S.learned = L; S.lastTopic = 9; S.lastMode = 'topic';
  // N5 vocab and kanji partly learned
  const m = {}; ['vocab','kanji','grammar'].forEach(sec => { const a = JD[sec].N5; a.slice(0, Math.floor(a.length*0.7)).forEach(it => m[jKey(sec,'N5',it)] = 1); });
  JD.vocab.N4.slice(0, 120).forEach(it => m[jKey('vocab','N4',it)] = 1);
  S.jl = m;
  S.mdone = {konbini:1, cafe:1, ramen:1, way:1, train:1, intro:1};
  S.mk = {b:{}, sc:{}, lv:{N5:1, N4:1}, p:{N5:1}, q:142, r:6};
  // saved items
  const v = w => { for (const lv of ['N5','N4']) { const it = JD.vocab[lv].find(x => x[0] === w); if (it) return {k:'w', jp:it[0], rd:it[1], mn:it[2], lv, d:today()}; } return null; };
  const k = c => { const it = JD.kanji.N5.find(x => x[0] === c) || JD.kanji.N4.find(x => x[0] === c); return it ? {k:'k', jp:c, mn:it[1], d:today()} : null; };
  const g = (lv, i) => { const it = JD.grammar[lv][i]; return it ? {k:'g', jp:gPat(it[0]), mn:it[1], lv, d:today()} : null; };
  S.saved = [v('雨'), v('食べる'), k('金'), v('天気'), g('N4', 3), v('約束'), k('駅'), v('急ぐ'), g('N5', 10), v('お土産')].filter(Boolean);
  S.saved.forEach(x => { if (x.k === 'w' && x.mn && typeof x.mn !== 'string') x.mn = String(x.mn); });
  // trophies already seen (no toasts)
  S.tro = TROPHIES.filter(t => { try { return t[4](); } catch(e) { return false; } }).map(t => t[0]);
  S.troD = {}; S.rank = rankOf(S.xp);
  save();
  return {wk: weekXp(), tro: S.tro.length, saved: S.saved.length, learned: totalLearned()};
}"""
CLEAN = """()=>{document.querySelectorAll('.coach,.tscrim,.toast,.stpop,.combop,.wnsc').forEach(x=>x.remove()); document.documentElement.classList.remove('nosc'); document.body.classList.remove('touring'); window.speak=()=>{};}"""

class Cap:
  def __init__(s, scale=3): s.scale=scale
  async def __aenter__(s):
    s.p = await async_playwright().start(); s.b = await s.p.chromium.launch(); return s
  async def __aexit__(s,*a): await s.b.close(); await s.p.stop()
  async def page(s, lang='en', extra=None):
    ctx = await s.b.new_context(viewport={'width':390,'height':844}, device_scale_factor=s.scale, color_scheme=_o.environ.get('CAPCOLOR','dark'), timezone_id='Asia/Tokyo', locale='en-US')
    pg = await ctx.new_page()
    pg.on('pageerror', lambda e: print('PAGEERR', str(e)[:200]))
    await pg.add_init_script(CLOCK)
    if lang == 'ne':   # headless Chromium has no Nepali month names (phones do): fill them in for the screenshots
      await pg.add_init_script(r"""(()=>{const M=['January','February','March','April','May','June','July','August','September','October','November','December'],N=['जनवरी','फेब्रुअरी','मार्च','अप्रिल','मे','जुन','जुलाई','अगस्ट','सेप्टेम्बर','अक्टोबर','नोभेम्बर','डिसेम्बर'];
        const f=Date.prototype.toLocaleDateString; Date.prototype.toLocaleDateString=function(l,o){let r=f.call(this,l,o); if(String(l||'').startsWith('ne')) M.forEach((m,i)=>{r=r.split(m).join(N[i]);}); return r;};})();""")
    st = dict(BASE); st['lang']=lang
    if extra: st.update(extra)
    await pg.add_init_script("if(!localStorage.getItem('jwy-v3'))localStorage.setItem('jwy-v3',%s);window.speak=()=>{};" % json.dumps(json.dumps(st)))
    await pg.goto(URL); await pg.wait_for_timeout(1500)
    for attempt in range(4):
      r = await pg.evaluate(POP, lang); print('populated', r)
      await pg.evaluate("()=>{ try { localStorage.setItem('jwy-v3', JSON.stringify(S)); } catch(e) {} }"); await pg.wait_for_timeout(1500)
      await pg.reload(); await pg.wait_for_timeout(1500)
      chk = await pg.evaluate("()=>[!!(S.mdone&&S.mdone.konbini), S.xp, (S.saved||[]).length, S.lang]")
      if chk[0] and chk[1] == 12480 and chk[2] >= 8 and chk[3] == lang: break
      print('state check failed, retry', chk)
    await pg.evaluate(CLEAN)
    s.pg = pg; return pg
  async def js(s, code, arg=None, wait=300):
    r = await s.pg.evaluate(code, arg) if arg is not None else await s.pg.evaluate(code)
    if wait: await s.pg.wait_for_timeout(wait)
    return r
  async def shot(s, name, clean=True, full=False):
    if clean: await s.pg.evaluate(CLEAN)
    TR=open(_o.path.join(_o.path.dirname(_o.path.abspath(__file__)),'trim.js')).read(); print('trim', name, await s.pg.evaluate(TR))
    path = f'{SHOTS}/{name}.jpg' if s.scale==3 else f'{SHOTS}/{name}.jpg'
    await s.pg.screenshot(path=path, type='jpeg', quality=92, full_page=full)
    await s.pg.evaluate("()=>document.querySelectorAll('[style*=visibility]').forEach(e=>e.style.visibility='')")
    print('shot', path)
