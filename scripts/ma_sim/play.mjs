// コンピューターに遊ばせて、難しさを確かめる。 node scripts/ma_sim/play.mjs 回数 [json]
import * as C from '../../sims/ma-simulation/core.js'; import { EV } from '../../sims/ma-simulation/events.js'; import { ISSUE, BROKER, EXEC, PLAN } from '../../sims/ma-simulation/data.js';
import fs from 'node:fs';
export const STR = {
  tei: { n: '対話してから統合', br: ['tax', 'bank', 'toto'], plan: 'taiwa', sp: 'mamoru', dd: ['fin', 'labor', 'legal', 'biz'], ov: .0, ex: ['himuro', 'kumagai', 'shirase', 'ayase', 'kuroda'], hq: 1, lev: .75, pr: 1.02, good: .85 },
  roll: { n: '同じ業種を、まとめ買い', br: ['toto', 'bank', 'net'], plan: 'hyojun', sp: 'mamoru', dd: ['fin', 'labor', 'biz'], ov: .1, ex: ['kumagai', 'himuro', 'ayase', 'shirase', 'kuroda'], hq: 1, lev: .8, pr: 1.03, roll: 1, good: .7 },
  bak: { n: 'とにかく早く、たくさん買う', br: ['tokkyu', 'net', 'toto'], plan: 'kyuso', sp: 'yume', dd: ['fin'], ov: 1.0, ex: ['ayase', 'himuro'], hq: .35, lev: 1, pr: 1.08, good: .5 },
  yasu: { n: '安さで選ぶ（調べない・放置）', br: ['net', 'center', 'tokkyu'], plan: 'sono', sp: 'mail', dd: [], ov: .5, ex: [], hq: .3, lev: .5, pr: .88, good: .4 },
  shin: { n: '調べつくして、少しだけ買う', br: ['tax', 'bank', 'kujo'], plan: 'taiwa', sp: 'zen', dd: Object.keys({ fin: 1, legal: 1, labor: 1, biz: 1, it: 1, env: 1 }), ov: -.35, ex: ['himuro', 'kuroda'], hq: .8, lev: .35, pr: 1, good: .85, max: 2 },
  jin: { n: '社長が決めきれない（ランダム）', br: ['toto', 'net', 'bank'], plan: 'hyojun', sp: 'yume', dd: ['fin', 'legal'], ov: .3, ex: ['himuro'], hq: .6, lev: .7, pr: 1, rand: 1, good: .65 }
};
export function play(seed, P, spy) {
  const S = C.create(seed, 'テスト'), rnd = (() => { let x = seed * 7919 + 11; return () => (x = (x * 16807) % 2147483647) / 2147483647; })();
  let dl = 0; while (!S.over) {
    if (S.q.length) { S.dl = ++dl; const o = S.q[0]; let a = {};
      if (o.t === 'meet') { const x = S.deals.find(z => z.id === o.id); const ask = []; for (let i = 0; i < 2; i++) { const ks = Object.keys(C.ARCH_R(x)); const k = rnd() < P.good ? ks.sort((p, q) => C.ARCH_R(x)[q][0] - C.ARCH_R(x)[p][0]).filter(z => !ask.includes(z))[0] : ks[Math.floor(rnd() * ks.length)]; ask.push(k); }
        const m = x.ask / x.ebs, f = C.fair(x.ebs), done = () => a.ask = ask; if (m > f * 1.45 && P.good > .6) a = { no: 1 }; else a = { ev: Math.min(x.ask * P.pr, x.ebs * f * 1.5), koyo: P.plan !== 'kyuso', hosho: 1, shamei: x.ar === 'gakusha', stay: P.sp === 'mail' ? 0 : 365, earn: 0 }; done(); }
      else if (o.t === 'counter') { const x = S.deals.find(z => z.id === o.id); a = x.cev > x.ebs * C.fair(x.ebs) * 1.5 ? { no: 1 } : {}; }
      else if (o.t === 'ddsel') a = { scope: P.dd };
      else if (o.t === 'ddrep') { const x = S.deals.find(z => z.id === o.id), h = x.hid.filter(q => q.f && !ISSUE[q.id].good).reduce((s, q) => s + q.c, 0) + (x.pf ? x.puff * 3 : 0); a = h > 1.6 && P.good > .6 ? { k: 'walk' } : h > .3 ? { k: h > .9 ? 'cut' : 'warr', r: Math.min(.3, h * x.e / x.ev * .9), debt: P.lev } : { k: 'ok', debt: P.lev }; }
      else if (o.t === 'day1') { const c = S.comps.find(z => z.id === o.id); a = { speech: P.sp === 'zen' && !c.fst ? 'mamoru' : P.sp, plan: P.plan, ret: P.good > .6 && c.dep > .2 && S.cash > C.retCost(c) }; }
      else if (o.t === 'walkout') { const c = S.comps.find(z => z.id === o.id); a = { k: c.fst && S.d - c.day < 700 ? 'founder' : P.good > .6 ? 'dogeza' : 'accept' }; }
      else if (o.t === 'fund') a = { k: S.listed && S.T > 40 ? 'ms' : S.comps.length > 3 ? 'sell' : 'tekko' };
      else if (o.t === 'event') { const e = EV[o.ev], n = e.o.length; a = { i: rnd() < P.good ? 0 : Math.floor(rnd() * n) }; }
      if (spy) spy(S); C.ans(S, a); continue; }
    if (S.d % 7 === 0) {
      const st = C.stage(S); let br = P.br.slice(); if (st >= 2 && P.good > .6) br = ['gaishi', 'kujo', 'toto']; else if (st >= 1 && P.good > .6 && !br.includes('kujo')) br[0] = 'kujo';
      for (const b in S.br) if (!br.includes(b)) C.act(S, 'broker', b); for (const b of br) if (S.br[b] === undefined && (BROKER[b].cost < S.gross * .15)) C.act(S, 'broker', b);
      for (const e of P.ex) if (!S.ex.includes(e) && EXEC[e].from <= st && S.ex.length < 2 + st && EXEC[e].sal * C.exScale(S) + S.hqc < S.gross * .34) C.act(S, 'hire', e);
      if (S.listed && P.good > .6 && !S.ex.includes('todo')) C.act(S, 'hire', 'todo');
      if (!S.listed && !S.ipo && S.cap >= 2000 && S.eb > 90) C.act(S, 'ipo');
      if (S.listed && S.T > 42 && S.d >= (S.cool.raise || 0) && P.lev > .4) C.act(S, 'raise');
      if (S.load / S.capa > .82 + P.ov * .5 && S.eb > S.gross * .3 && S.cash > C.hqPrice(S) * (3.2 - P.hq) && rnd() < P.hq) C.act(S, 'hq');
      if (P.good > .6) { const lo = S.comps.filter(c => !c.own).sort((p, q) => p.m - q.m)[0]; if (lo && lo.m < 60 && S.d >= (S.cool.visit || 0)) C.act(S, 'visit', lo.id); if (lo && lo.m < 36 && S.cash > lo.eb * .3) C.act(S, 'bonus', lo.id); }
      if (S.load / S.capa <= 1 + P.ov && C.active(S).length < Math.min(C.maxDeals(S), P.max || 9)) {
        const bud = S.cash * (P.good > .6 ? .78 : .92) + C.borrowCap(S) * P.lev; let ts = S.deals.filter(x => x.st === 'teaser' && x.ask * 1.04 + C.fee(x.b, x.ask) < bud && S.capa > 0);
        if (P.roll) { const f = {}; S.comps.forEach(c => { if (!c.own) f[c.ind] = (f[c.ind] || 0) + 1; }); ts.sort((p, q) => (f[q.ind] || 0) * .4 + q.ebs / S.gross - (f[p.ind] || 0) * .4 - p.ebs / S.gross); } else if (P.good > .6) ts.sort((p, q) => (q.ebs / Math.max(q.ask / C.fair(q.ebs), 1)) - (p.ebs / Math.max(p.ask / C.fair(p.ebs), 1))); else ts.sort((p, q) => P.pr < .9 ? p.ask / p.ebs - q.ask / q.ebs : q.ebs - p.ebs);
        if (P.rand) ts.sort(() => rnd() - .5); if (ts[0]) C.act(S, 'pursue', ts[0].id);
      }
    }
    C.tick(S);
  } return S;
}
if (process.argv[1].endsWith('play.mjs')) {
  const N = +process.argv[2] || 60, out = {};
  for (const k in STR) { if (process.argv[4] && k !== process.argv[4]) continue; const r = []; for (let i = 1; i <= N; i++) r.push(play(i * 31, STR[k])); const g = r.filter(s => s.over === 'goal'), d = g.map(s => s.d).sort((a, b) => a - b), q = f => r.reduce((a, s) => a + f(s), 0) / N, md = a => a.length ? a[a.length >> 1] : 0, ov = {}; r.forEach(s => ov[s.over] = (ov[s.over] || 0) + 1);
    out[k] = { n: STR[k].n, goal: Math.round(g.length / N * 100), med: md(d), best: d[0] || 0, days: d, capv: md(r.map(s => Math.round(s.cap)).sort((a, b) => a - b)), over: ov, won: +q(s => s.st.won).toFixed(1), quit: Math.round(q(s => s.st.quit)), walk: +q(s => s.st.walk).toFixed(2), wo: +q(s => s.st.wo || 0).toFixed(1), key: +q(s => s.st.keyl).toFixed(1), iss: +q(s => s.st.issN).toFixed(1), neg: +q(s => s.neg).toFixed(2), ov: Math.round(q(s => s.st.over / (s.d / 7)) * 100), mor: Math.round(q(s => s.mor)), ipo: md(r.map(s => (s.log.find(l => l.k === 'ipo') || { d: 0 }).d).filter(Boolean).sort((a, b) => a - b)), cap: C.yen(md(r.map(s => s.cap).sort((a, b) => a - b))), dlg: Math.round(q(s => s.dl)), T: Math.round(q(s => s.T)) }; }
  console.table(out); if (process.argv[3]) fs.writeFileSync(process.argv[3], JSON.stringify(out));
}
