"""Korean promo screenshots (light theme, v39 source). python3 capk.py <scale> [groups]"""
import asyncio, sys, time, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import Cap
import capture as C0   # reuse helpers (draw_strokes, WRITE_SETUP, SAY)
SCALE = int(sys.argv[1]) if len(sys.argv) > 1 else 1
ONLY = set(sys.argv[2:])
import os, lib as _lib
CAPLANG = os.environ.get('CAPLANG', 'ko')
if True:
  _lib.SHOTS = os.path.join(_lib.HERE, 'out', 'src_' + CAPLANG); os.makedirs(_lib.SHOTS, exist_ok=True)
if os.environ.get('CAPDIR'):
  _lib.SHOTS = os.environ['CAPDIR']; os.makedirs(_lib.SHOTS, exist_ok=True)
ME = {'ko': ('Jiwoo', 'KR'), 'en': ('Alex', 'US'), 'vi': ('Lan', 'VN'), 'id': ('Rina', 'ID'), 'th': ('Ploy', 'TH'), 'tl': ('Mika', 'PH'), 'zt': ('Xiaoyu', 'TW'), 'my': ('Thiri', 'MM'), 'ne': ('Sita', 'NP')}[CAPLANG]

DD = r"""()=>{
  const ds = n => { const d = new Date(); d.setDate(d.getDate()-n); return dstr(d); };
  S.dg = {on:1, lv:'N4', ex:'2026-12-6', st:ds(12), mode:'rec'}; S.dgc = 0;
  const L = {}; const pat = [[38,11,7,1500],[52,15,10,2100],[30,8,6,1200],[61,16,9,2500],[44,12,9,1800],[25,6,4,900],[19,6,5,760]];
  for (let n = 12; n >= 0; n--){ const p = pat[n % 7], f = n === 0 ? 0.62 : 1;
    const v = Math.round(p[0]*f), k = Math.round(p[1]*f), g = Math.round(p[2]*f);
    L[ds(n)] = {n:{'v|N4':v, 'k|N4':k, 'g|N4':g}, av:[v+8, v+5], ak:[k+3, k+2], ag:[g+2, g+1], ao:[6,5], s:Math.round(p[3]*f)}; }
  S.dlog = L; save(); return Object.keys(L).length; }"""

async def page(c, extra=None):
  ex = dict(extra or {}); ex.update({'nick': ME[0], 'cc': ME[1], 'ava': ''.join(chr(0x1F1E6+ord(ch)-65) for ch in ME[1])})
  pg = await c.page(CAPLANG, ex)
  await c.js(DD, wait=1200)
  await pg.reload(); await pg.wait_for_timeout(1500)
  await c.js(C0.CLEAN if hasattr(C0,'CLEAN') else "()=>0", wait=0)
  return pg

async def g_home(c):
  await page(c)
  await c.js("()=>{home(); window.scrollTo(0,0)}", wait=1600)
  await c.shot('home')

async def g_dday(c):
  await page(c)
  await c.js("()=>{ __jwy.dd.ddPlan ? __jwy.dd.ddPlan() : ddPlan(); window.scrollTo(0,0); }", wait=1200)
  await c.shot('dd_plan')
  await c.js(DD, wait=200)
  await c.js("()=>{ __jwy.dd.ddStat('w'); window.scrollTo(0,0); }", wait=1200)
  assert await c.js("()=>S.xp", wait=0) == 12480, 'state lost'
  await c.shot('dd_stat')

async def g_talk(c):
  await page(c, {'voice': 'yuri'})
  await c.js("()=>openTalk()", wait=900)
  await c.shot('talk_list')
  await c.js("()=>{ delete S.mdone.konbini; save(); talkBrief(TALKS.findIndex(x=>x.id==='konbini')); }", wait=900)
  await c.shot('talk_brief')
  await c.js("()=>{ callGo(); }", wait=1200)
  await c.js("()=>{ const ch = document.getElementById('tkchat'); if (ch) ch.scrollTop = ch.scrollHeight; }", wait=300)
  await c.shot('talk_0')
  for i in range(1, 4):
    done = await c.pg.evaluate("()=>{ const tn = TK.s.turns[TK.step]; if (tn && tn[3]) { talkAnswer(plain(tn[3])); return false; } return true; }")
    await c.pg.wait_for_timeout(1500)
    await c.js("()=>{ document.querySelectorAll('.coach,.tscrim').forEach(x=>x.remove()); const ch = document.getElementById('tkchat'); if (ch) ch.scrollTop = ch.scrollHeight; }", wait=300)
    await c.shot(f'talk_{i}'); await c.js("()=>document.querySelectorAll('[style*=visibility]').forEach(e=>e.style.visibility='')", wait=0)
    if done: break
  print('turns', await c.pg.evaluate("()=>JSON.stringify(TK.s.turns.map(t=>[t[0],t[1],t[3]||'']))"))

async def g_write(c):
  await page(c)
  await c.js("()=>{L=null; home();}", wait=400)
  await c.js(r"""()=>new Promise(res=>loadStrokes(()=>{ const lv='N4', a = JD.kanji[lv], it = a.find(x=>x[0]==='食') || a[0];
    delete jl()[jKey('kanji',lv,it)];
    const qs0 = makeJQs('kanji', lv, [it], a); const wq = qs0[0];
    const others = makeJQs('kanji', lv, a.slice(0,8).filter(x=>x!==it), a).slice(0,7);
    view='lesson'; drawNav(null);
    L = newL({jl:{sec:'kanji',lv,set:0}, meta:{title:lvName(lv), tone:lvTone(lv), kana:false}}, [wq, ...others]); L.correct = 1;
    renderQ(); res(wq.type); }))""", wait=0)
  t0 = time.time()
  for k in range(8):
    dt = 0.4 + k * 0.45 - (time.time() - t0)
    if dt > 0: await c.pg.wait_for_timeout(int(dt * 1000))
    await c.shot(f'write_{k}')

async def g_kq(c):
  await page(c)
  await c.js("()=>{ let _s=12345; Math.random=()=>{_s=(_s*1103515245+12345)%2147483648; return _s/2147483648;}; kqStart('N4','yomi'); }", wait=1000)
  await c.js(r"""()=>{ const bad = /[死亡病痛殺悪苦泣葬血怖貧]/; for (let n = 0; n < 40; n++){ const w = L.qs[0]._w[0]; if (!bad.test(w) && /[一-鿿]/.test(w) && w.length <= 3) return w; L = null; kqStart('N4','yomi'); } return L.qs[0]._w[0]; }""", wait=800)
  await c.shot('kq_q')
  await c.js("()=>mkAnswer(L.qs[L.idx].ans)", wait=1200)
  await c.js("()=>{ const b = document.getElementById('mkbody'); if (b) b.scrollTop = 0; }", wait=500)
  await c.shot('kq_ok')

async def g_jlpt(c):
  await page(c)
  await c.js("()=>new Promise(r=>loadMock(r))", wait=200)
  await c.js("()=>{ let _s=12345; Math.random=()=>{_s=(_s*1103515245+12345)%2147483648; return _s/2147483648;}; mkStart('N4','bunpo','N4-bunpo-10'); }", wait=1000)
  for _ in range(6):   # walk to the めしあがる question (order can vary)
    if await c.js("()=>/お昼/.test(L.qs[L.idx].q)", wait=0): break
    await c.js("()=>{ if(!L.done) mkAnswer(L.qs[L.idx].ans); }", wait=500); await c.js("()=>mkNext()", wait=900)
  await c.js("()=>{ document.querySelectorAll('.combop,.toast').forEach(x=>x.remove()); }", wait=0)
  await c.shot('jlpt_q')
  await c.js("()=>mkAnswer(L.qs[L.idx].ans)", wait=1200)
  await c.js("""()=>{ const b = document.getElementById('mkbody'), ex = document.querySelector('.mk-ex'); if (b && ex) b.scrollTop = Math.max(0, ex.offsetTop - b.offsetTop - 260); }""", wait=500)
  await c.shot('jlpt_ex')

async def g_ck(c):
  await page(c)
  await c.js("()=>new Promise(r=>loadMock(r))", wait=200)
  await c.js("()=>{ mkStart('N4','choukai','N4-ck-t1-m1'); }", wait=1200)
  await c.js("()=>{ ckStop(); document.querySelectorAll('.combop,.toast,.coach,.tscrim').forEach(x=>x.remove()); }", wait=300)
  await c.shot('ck_q')
  await c.js("()=>ckAnswer(L.qs[L.idx].ans)", wait=1200)
  await c.js("""()=>{ document.querySelectorAll('.combop,.toast,.coach,.tscrim').forEach(x=>x.remove()); const s = [...document.querySelectorAll('.ck-ln.key')].pop() || document.querySelector('.ck-sh'); if (s) s.scrollIntoView({block:'end'}); }""", wait=500)
  await c.shot('ck_ex')

async def g_word(c):
  await page(c)
  await c.js(r"""()=>{ const list = JD.vocab.N4; W.rows = list.map(x=>['vocab','N4',x]); openDetail(list.findIndex(x=>x[0]==='約束')); }""", wait=1000)
  await c.shot('word')

async def g_me(c):
  pg = await page(c)
  await pg.add_init_script(path=os.path.join(_lib.HERE, 'mockcloud.js'))
  await pg.reload(); await pg.wait_for_timeout(2500)
  await c.js("()=>{ document.querySelectorAll('.coach,.tscrim,.scrim').forEach(x=>x.remove()); return cloudTick(true); }", wait=2500)
  assert await c.js("()=>S.xp", wait=0) == 12480, 'state lost'
  await c.js("()=>{ openMe(); window.scrollTo(0,0); }", wait=1200)
  await c.js("()=>{ document.querySelectorAll('.nksc,.scrim,.toast').forEach(x=>x.remove()); }", wait=300)
  await c.shot('me')
  await c.js("()=>{ const t = [...document.querySelectorAll('.mecard')].find(x=>x.querySelector('.trophs')); if (t) window.scrollTo(0, t.getBoundingClientRect().top + scrollY - 70); }", wait=600)
  await c.shot('trophies')
  for tab in []:
    await c.js("(t)=>{ S.rkTab = t; openLeague(); window.scrollTo(0,0); }", tab, wait=1500)
    await c.shot('league_' + tab)

async def g_lang(c):
  for lg in ['en', 'vi', 'id', 'th', 'tl', 'zt', 'ko']:
    pg = await c.page(lg)
    await c.js("()=>{home(); window.scrollTo(0,0)}", wait=1600)
    await c.shot('lang_' + lg)
    await c.pg.context.close()

GROUPS = [('home', g_home), ('dday', g_dday), ('talk', g_talk), ('write', g_write), ('kq', g_kq), ('jlpt', g_jlpt), ('ck', g_ck), ('word', g_word), ('me', g_me), ('lang', g_lang)]
async def main():
  async with Cap(scale=SCALE) as c:
    for name, f in GROUPS:
      if ONLY and name not in ONLY: continue
      for attempt in range(4):
        print('==', name, attempt)
        ok = True
        try: await f(c)
        except Exception as e: ok = False; print('GROUP FAIL', name, repr(e)[:300])
        try: await c.pg.context.close()
        except Exception: pass
        if ok: break


async def g_lists(c):
  await page(c)
  await c.js("()=>{ openMock(); window.scrollTo(0,0); }", wait=1200)
  await c.shot('mock_home')
  await c.js("()=>{ home(); window.scrollTo(0,0); }", wait=800)
  await c.pg.click('[data-act="kqhome"]'); await c.pg.wait_for_timeout(1000)
  await c.shot('kq_home')
  await c.js("()=>{ document.querySelectorAll('.scrim,.coach,.tscrim').forEach(x=>x.remove()); openTalk(); }", wait=1000)
  await c.js("()=>window.scrollTo(0,400)", wait=400)
  await c.shot('talk_list2')
GROUPS.append(('lists', g_lists))

JE_RUN = r"""async ()=>{
  await new Promise(r => loadMock(() => r()));
  JE = jeBuild('N3', 2); view = 'jlx'; L = {jlx:1, mk:{lv:'N3'}};
  let k = 0; const weak = {bunpo_keishiki:1, point:1, hyoki:1};
  JE.parts.flatMap(p => p.qs).forEach(it => { const n = k++, bad = weak[it.type] ? (n % 2 === 0) : (n % 7 === 3);
    JE.ans[it.key] = bad ? (it.q.ans + 1) % Math.max(2, (it.q.opts || [1,2,3,4]).length) : it.q.ans; });
  S.jlxH = [{at:Date.now() - 6*864e5, lv:'N3', t:1, sc:104, ok:58, n:101, per:[['gengo',20,40,30,60],['dokkai',14,24,35,60],['chou',24,37,39,60]], pass:true, xp:0, a:{}, v:2}];
  jeFinish(); return JE.res; }"""
CLEAN2 = """()=>{ document.querySelectorAll('.coach,.tscrim,.toast,.stpop,.combop,.scrim,.exg').forEach(x=>x.remove());
  document.querySelectorAll('body *').forEach(e=>{ const s=getComputedStyle(e); if(s.position==='fixed' && !e.closest('.screen') && !e.closest('nav') && e.textContent.trim().length && e.textContent.length<90) e.remove(); }); }"""
async def g_je(c):
  await page(c)
  r = await c.js(JE_RUN, wait=6000); print('je', r)
  await c.js(CLEAN2, wait=200); await c.js("()=>window.scrollTo(0,0)", wait=300)
  await c.shot('je_res', clean=False)
  await c.js("()=>window.scrollTo(0, 560)", wait=400)
  await c.shot('je_res2', clean=False)
  url = await c.js("async ()=>{ const cv = await shDraw('exam', exCard()); return cv.toDataURL('image/jpeg', 0.92); }", wait=0)
  import base64 as _b64; open(f'{_lib.SHOTS}/card.jpg', 'wb').write(_b64.b64decode(url.split(',')[1])); print('shot card')
  await c.pg.click('[data-rzty]'); await c.pg.wait_for_timeout(5000)   # the 'words added to review' toast must be gone
  await c.js(CLEAN2, wait=200)
  await c.js("""()=>{ const x = document.querySelector('.rv-x, .mk-rx, .rv-ex, [class*=expl]'); const q = [...document.querySelectorAll('.screen .card, .screen section')].find(e=>/×|✕/.test(e.textContent)); window.scrollTo(0,0); }""", wait=300)
  await c.js("()=>{ const e=[...document.querySelectorAll('.mk-exp,.jx-ex,.je-rv *')].filter(x=>x.children.length<30&&/=|せいかく/.test(x.innerText||'')&&x.innerText.length>90).pop(); if(e){ const d=e.getBoundingClientRect().bottom-innerHeight+16; if(d>0) window.scrollBy(0,d); } }", wait=300)
  await c.shot('je_rv', clean=False)
GROUPS.append(('je', g_je))

async def g_gbook(c):   # Dec 16 2026: grammar book page (N4 〜ために)
  await page(c)
  await c.js("""async ()=>{ if (!window.GBK){ await new Promise(r=>{ const sc=document.createElement('script'); sc.src='gbook.js'; sc.onload=r; document.head.appendChild(sc); }); }
    const A = jItems('grammar','N4'), k = A.findIndex(it=>it[0]==='〜ために'); let u = 0; for (; u < setCount('grammar','N4'); u++){ const [a,b] = setRange('grammar','N4',u); if (k >= a && k < b) break; }
    const [a] = setRange('grammar','N4',u); S.gbAdT = Date.now(); window.gbToc('N4'); gbPage(u, k - a); window.scrollTo(0,0); return k; }""", wait=1500)
  await c.js("()=>{ document.querySelectorAll('.scrim,.toast,.coach,.exg').forEach(x=>x.remove()); window.scrollTo(0,0); }", wait=300)
  await c.shot('gbook')
  await c.js("()=>{ const b = document.querySelector('.gp-mb.know'); b && b.click(); }", wait=500)
  await c.js("()=>{ document.querySelectorAll('.scrim,.toast,.coach,.tro-toast').forEach(x=>x.remove()); const m = document.querySelector('.gp-mkb') || document.querySelector('.gp-mb'), nav = document.querySelector('.gp-nav'); const r = m.getBoundingClientRect(); window.scrollBy(0, r.bottom - (innerHeight - (nav ? nav.offsetHeight : 0)) + 14); }", wait=400)
  await c.js("()=>document.querySelectorAll('.scrim,.toast,.coach,.tro-toast').forEach(x=>x.remove())", wait=100)
  await c.js("()=>{ const T=66, x=[...document.querySelectorAll('.gp-ex')].find(e=>e.getBoundingClientRect().top>=T-2); if (x){ const s=document.querySelector('.screen')||document.body; s.style.paddingBottom='500px'; window.scrollBy(0, x.getBoundingClientRect().top-T-4); } }", wait=300)
  await c.shot('gbook2')
GROUPS.append(('gbook', g_gbook))

asyncio.run(main())
