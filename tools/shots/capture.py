"""Promo screenshot capture. usage: python3 capture.py <scale 1|3> [group ...]
groups: home write quiz word kanji grammar talk jlpt me saved reward lang"""
import asyncio, sys, time
from lib import Cap

SCALE = int(sys.argv[1]) if len(sys.argv) > 1 else 1
ONLY = set(sys.argv[2:])

async def g_home(c):
  await c.page('en')
  await c.js("()=>{home(); window.scrollTo(0,0)}", wait=1600)
  await c.shot('home')

WRITE_SETUP = r"""(ch)=>new Promise(res=>{ loadStrokes(()=>{
  const ti = 0, t = TOPICS[ti]; S.learned[ti] = (S.learned[ti]||[]).filter(x=>x!==ch);
  const item = t.items.find(x=>x.jp===ch);
  const others = t.items.filter(x=>x!==item).slice(0,7).map(x=>topicQ(ti, x, 'read'));
  const q = topicQ(ti, item, 'write');
  view='lesson'; drawNav(null);
  L = newL({ti, meta:{title:ttl(t), tone:t.tone, kana:true}}, [q, ...others]); L.correct = 2;
  renderQ(); res(!!WR);
});})"""

async def draw_strokes(c):
  """trace every guide stroke with the mouse (stroke order as in the guide)"""
  pg = c.pg
  n = await pg.evaluate("()=>WR.paths.length")
  for i in range(n):
    pts = await pg.evaluate("""(i)=>{ const gp = WR.paths[i], r = document.getElementById('wcv').getBoundingClientRect(), L = gp.getTotalLength(), out = [];
      for (let k = 0; k <= 24; k++){ const p = gp.getPointAtLength(L*k/24); out.push([r.left + p.x/109*r.width, r.top + p.y/109*r.height]); } return out; }""", i)
    await pg.mouse.move(*pts[0]); await pg.mouse.down()
    for x, y in pts[1:]:
      await pg.mouse.move(x, y, steps=2)
    await pg.mouse.up(); await pg.wait_for_timeout(350)

async def g_write(c):
  await c.page('en')
  await c.js("()=>{document.querySelectorAll('.coach,.tscrim').forEach(x=>x.remove())}", wait=0)
  ok = await c.js(WRITE_SETUP, 'あ', wait=0)
  print('write ready', ok)
  t0 = time.time()
  for k in range(6):
    target = 0.5 + k * 0.2
    dt = target - (time.time() - t0)
    if dt > 0: await c.pg.wait_for_timeout(int(dt * 1000))
    await c.shot(f'write_{k}')
    print('  frame', k, round(time.time() - t0, 2))
  # wait for demo end -> trace mode
  for _ in range(40):
    if await c.pg.evaluate("()=>WR && WR.mode") == 'trace': break
    await c.pg.wait_for_timeout(200)
  await draw_strokes(c)
  await c.pg.wait_for_timeout(700)
  print('write state', await c.pg.evaluate("()=>[WR.mode, document.getElementById('foot').className]"))
  await c.shot('write_done')

async def g_quiz(c):
  await c.page('en')
  ti = 13  # Animals
  await c.js(r"""(ti)=>{ const t = TOPICS[ti]; const item = t.items.find(x=>x.jp==='ねこ') || t.items[1];
    const q = topicQ(ti, item, 'mean');
    const rest = t.items.filter(x=>x!==item).slice(0,7).map(x=>topicQ(ti, x, 'word'));
    view='lesson'; drawNav(null); S.lastTopic = ti;
    L = newL({ti, meta:{title:ttl(t), tone:t.tone, kana:false}}, [q, ...rest]); L.correct = 3; L.firstTry = 3; L.combo = 0;
    renderQ(); window.__ans = q.item.jp; }""", ti, wait=900)
  await c.shot('quiz_q')
  await c.pg.click(f".card[data-v='{await c.pg.evaluate('()=>__ans')}']")
  await c.pg.wait_for_timeout(900)
  await c.shot('quiz_ok')

async def g_word(c):
  await c.page('en')
  await c.js(r"""()=>{ const list = JD.vocab.N5; W.rows = list.map(x=>['vocab','N5',x]); openDetail(list.findIndex(x=>x[0]==='雨')); }""", wait=900)
  await c.shot('word')

async def g_kanji(c):
  await c.page('en')
  await c.js(r"""()=>{ const a = JD.kanji.N5; W.rows = a.map(x=>['kanji','N5',x]); openDetail(a.findIndex(x=>x[0]==='金')); }""", wait=900)
  await c.shot('kanji')
  await c.js("()=>{closeDetail(); home();}", wait=500)
  # kanji stroke writing (JLPT kanji lesson, write question)
  await c.js(r"""()=>new Promise(res=>loadStrokes(()=>{ const lv='N5', a = JD.kanji[lv], it = a.find(x=>x[0]==='金');
    delete jl()[jKey('kanji',lv,it)];
    const blk = themeBlocks('kanji', lv), si = Math.max(0, blk.findIndex(b=>a.slice(b.from,b.to).includes(it)));
    const [from,to] = setRange('kanji', lv, si); const items = a.slice(from,to);
    let qs = makeJQs('kanji', lv, items, a); const wq = makeJQs('kanji', lv, [it], a)[0];
    qs = [wq, ...qs.filter(q=>q.item.jp!=='金')].slice(0,8);
    view='lesson'; drawNav(null); S.lastJ={sec:'kanji',lv,set:si};
    L = newL({jl:{sec:'kanji',lv,set:si}, meta:{title:`${lvName(lv)} · ${themeName(blockOf('kanji',lv,si).t,'kanji')}`, tone:lvTone(lv), kana:false}}, qs); L.correct = 1;
    renderQ(); res(wq.type); }))""", wait=0)
  # 金 has 8 strokes; catch it mid animation
  await c.pg.wait_for_timeout(2600)
  await c.shot('kanji_write')
  # kanji quiz via home -> Kanji quiz -> How to read
  await c.js("()=>{L=null; home(); window.scrollTo(0,0);}", wait=700)
  await c.pg.click('[data-act="kqhome"]'); await c.pg.wait_for_timeout(900)
  await c.shot('kq_home_dbg')
  try:
    await c.pg.get_by_text('How to read', exact=False).first.click(timeout=3000)
  except Exception as e:
    print('kq click fail', e); await c.js("()=>kqStart('N4','yomi')")
  await c.pg.wait_for_timeout(1000)
  w = await c.js(r"""()=>{ const bad = /[死亡病痛殺悪苦泣葬血怖貧]/; for (let n = 0; n < 40; n++){ const w = L.qs[0]._w[0]; if (!bad.test(w) && /[一-鿿]/.test(w) && w.length <= 3) return w; L = null; kqStart('N4','yomi'); } return L.qs[0]._w[0]; }""", wait=700)
  print('kq word', w)
  await c.shot('kq_q')
  await c.js("()=>mkAnswer(L.qs[L.idx].ans)", wait=1200)
  await c.shot('kq_ok')

async def g_grammar(c):
  await c.page('en')
  pat = await c.js(r"""()=>{ const a = JD.grammar.N4; let i = a.findIndex(g=>gX(g,'f') && gX(g,'n') && /てしまう|たことがある|ようにする|そうだ/.test(g[0])); if (i<0) i = a.findIndex(g=>gX(g,'f') && gX(g,'n'));
    W.rows = a.map(x=>['grammar','N4',x]); openDetail(i); return a[i][0]; }""", wait=900)
  print('grammar', pat)
  await c.shot('grammar')

SAY = ["すいません この飲み物を下さい", "いいえ 持っていません", "じゃあお弁当も一つ下さい", "いいえ大丈夫です", "はいお箸を一膳下さい"]
async def g_talk(c):
  await c.page('en', {'voice': 'yuri'})
  await c.js("()=>openTalk()", wait=900)
  await c.shot('talk_list')
  await c.js("()=>{ delete S.mdone.konbini; save(); talkBrief(TALKS.findIndex(x=>x.id==='konbini')); }", wait=700)
  await c.shot('talk_brief_dbg')
  await c.js("()=>{ callGo(); }", wait=900)
  n_turns = await c.pg.evaluate("()=>TK.s.turns.length")
  print('turns', n_turns)
  for i in range(3):
    await c.js("()=>{ const tn = TK.s.turns[TK.step]; if (tn && tn[3]) talkAnswer(plain(tn[3])); }", wait=1300)
  await c.js("()=>{ document.querySelectorAll('.coach,.tscrim').forEach(x=>x.remove()); const ch = document.getElementById('tkchat'); if (ch) ch.scrollTop = ch.scrollHeight; }", wait=500)
  await c.shot('talk_call')
  for i in range(10):
    done = await c.pg.evaluate("()=>{ const tn = TK.s.turns[TK.step]; if (tn && tn[3]) { talkAnswer(plain(tn[3])); return false; } return true; }")
    await c.pg.wait_for_timeout(900)
    if done: break
  await c.js("()=>{ const ch = document.getElementById('tkchat'); if (ch) ch.scrollTop = ch.scrollHeight; }", wait=300)
  await c.shot('talk_last_dbg')
  await c.js("()=>talkEnd()", wait=1500)
  await c.shot('talk_done')

async def g_jlpt(c):
  await c.page('en')
  await c.js("()=>new Promise(r=>loadMock(r))", wait=200)
  await c.js("()=>mkStart('N4','moji')", wait=900)
  await c.shot('jlpt_q')
  await c.js("()=>mkAnswer(L.qs[L.idx].ans)", wait=1200)
  await c.shot('jlpt_ex_top_dbg')
  # scroll so the explanation and the word chips are in view
  await c.js("""()=>{ const b = document.getElementById('mkbody'), ex = document.querySelector('.mk-ex'); if (b && ex) b.scrollTop = Math.max(0, ex.offsetTop - b.offsetTop - 230); }""", wait=500)
  await c.shot('jlpt_ex')
  await c.js("()=>{ L=null; mkStart('N4','dokkai'); }", wait=1200)
  await c.shot('reading')

async def g_me(c):
  await c.page('en')
  await c.js("()=>{ openMe(); window.scrollTo(0,0); }", wait=1200)
  await c.shot('me')
  await c.js("()=>{ const t = [...document.querySelectorAll('.mecard')].find(x=>x.querySelector('.trophs')); if (t) window.scrollTo(0, t.getBoundingClientRect().top + scrollY - 70); }", wait=600)
  await c.shot('trophies')
  for tab, name in [('lg', 'league'), ('cc', 'countries'), ('lv', 'level'), ('tro', 'tro_rank')]:
    await c.js("(t)=>{ S.rkTab = t; openLeague(); window.scrollTo(0,0); }", tab, wait=1500)
    await c.shot(name if tab in ('lg', 'cc') else name + '_dbg')

async def g_saved(c):
  await c.page('en')
  await c.js("()=>{ openPhr(); window.scrollTo(0,0); }", wait=1000)
  await c.shot('saved')

async def g_reward(c):
  await c.page('en')
  await c.js(r"""()=>{ const ti = 13, t = TOPICS[ti]; const qs = t.items.slice(0,8).map(x=>topicQ(ti, x, 'word'));
    view='lesson'; drawNav(null); L = newL({ti, meta:{title:ttl(t), tone:t.tone, kana:false}}, qs);
    L.correct = 8; L.firstTry = 8; L.idx = 7; window.confetti0 = confetti; finish(); }""", wait=0)
  t0 = time.time()
  for k, at in enumerate([0.25, 0.6, 1.25]):
    dt = at - (time.time() - t0)
    if dt > 0: await c.pg.wait_for_timeout(int(dt * 1000))
    await c.shot(f'reward_{k}', clean=False)
    print('  reward', k, round(time.time() - t0, 2))

async def g_lang(c):
  for lg in ['vi', 'id', 'th', 'tl', 'zt', 'ko', 'en']:
    await c.page(lg)
    await c.js("()=>{home(); window.scrollTo(0,0)}", wait=1600)
    await c.shot('lang_' + lg)
    await c.pg.context.close()

GROUPS = [('home', g_home), ('write', g_write), ('quiz', g_quiz), ('word', g_word), ('kanji', g_kanji), ('grammar', g_grammar),
          ('talk', g_talk), ('jlpt', g_jlpt), ('me', g_me), ('saved', g_saved), ('reward', g_reward), ('lang', g_lang)]

async def main():
  async with Cap(scale=SCALE) as c:
    for name, f in GROUPS:
      if ONLY and name not in ONLY: continue
      print('==', name)
      try: await f(c)
      except Exception as e: print('GROUP FAIL', name, repr(e)[:300])
      try: await c.pg.context.close()
      except Exception: pass

if __name__ == "__main__": asyncio.run(main())
