(()=>{
  const NAMES = [["하루","🇰🇷",5110],["Minh","🇻🇳",4960],["Ayu","🇮🇩",4870],["Sakura","🇯🇵",4310],["민서","🇰🇷",3950],["Budi","🇮🇩",3620],["Lena","🇹🇭",3180],["Kai","🇺🇸",2890],["Pim","🇹🇭",2460],["Joy","🇵🇭",2110],["Rizky","🇮🇩",1870],["Mai","🇻🇳",1520],["Tom","🇬🇧",1240],["Nam","🇻🇳",980]];
  const fsv = v => typeof v === 'number' ? {integerValue:String(v)} : typeof v === 'boolean' ? {booleanValue:v} : typeof v === 'string' ? {stringValue:v} : {mapValue:{fields:Object.fromEntries(Object.entries(v).map(([k,x])=>[k,fsv(x)]))}};
  const doc = (name, o) => ({name, fields:Object.fromEntries(Object.entries(o).map(([k,x])=>[k,fsv(x)]))});
  window.AndroidCloud = {
    user: () => JSON.stringify({uid:'me1', name:'지우', email:'x'}),
    req: (id, m, path, body) => setTimeout(() => {
      let out = {}; const b = body ? JSON.parse(body) : null;
      try {
        if (m === 'GET' && path.startsWith('/leagues/')){
          const mem = {}; NAMES.forEach(([n,a,x],i)=> mem['u'+i] = {n, a, x, t:i});
          mem.me1 = {n:'지우', a:(window.S && S.ava) || '🇰🇷', x:(window.wk ? wk().xp : 5240), t:99};
          out = doc('p/leagues/x', {members:mem});
        } else if (path === ':runQuery'){
          const q = b.structuredQuery, col = q.from[0].collectionId;
          if (col === 'ccw'){ const C = [['KR',214,1082],['VN',388,996],['JP',156,941],['ID',241,874],['TH',122,812],['PH',97,760],['TW',83,705],['US',64,640]];
            out = C.map(([cc,n,avg])=>({document:doc('p/ccw/w_'+cc, {W:'w', cc, n, sum:n*avg})})); }
          else if (col === 'users'){ out = NAMES.slice(0,12).map(([n,a,x],i)=>({document:doc('p/users/u'+i, {name:n, ava:a, wk:{d:'x', xp:x+900}, jlv:'N4'})})); }
          else out = [];
        } else if (path === ':runAggregationQuery'){
          const f = b.structuredAggregationQuery.structuredQuery.where.compositeFilter.filters; out = [{result:{aggregateFields:{n:{integerValue: f.length === 3 ? '37' : '1284'}}}}];
        } else if (m === 'GET' && /\/friends(\?|$)/.test(path)) { out = {}; /* empty collection = 200, like real Firestore */
        } else if (m === 'GET') { window.cloudRes(id, 404, '{}'); return; }
      } catch(e) { console.log('mock err', e); }
      window.cloudRes(id, 200, JSON.stringify(out));
    }, 60),
    signIn: () => {}, signOut: () => {}
  };
})();
