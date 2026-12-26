// 自動プレイ：つりあいを確かめる  node play.mjs [回数]
import * as C from '../../sims/maltipoo-kurasu/core.js';
const N = +(process.argv[2] || 400), pct = (a, p) => [...a].sort((x, y) => x - y)[Math.floor((a.length - 1) * p)];
const bots = {
  random: { plan: r => ({ food: r() * 2 | 0, trim: r() * 3 | 0, ins: r() * 2 | 0 }), act: (s, r) => ['walk', 'play', 'care', 'train', 'trip', 'chk', 'treat', 'rest'][r() * 8 | 0], ch: (e, s, r) => r() * e.ch.length | 0, w: 3 },
  good: { plan: () => ({ food: 1, trim: 1, ins: 1 }), act: (s, r, k) => s.teeth < 70 && !k ? 'care' : s.chk < 20 && !k && C.age(s) >= 1 ? 'chk' : k ? (r() < .5 ? 'walk' : r() < .5 ? 'rest' : 'trip') : r() < .6 ? 'walk' : 'play', ch: () => 0, w: 3 },
  cheap: { plan: () => ({ food: 0, trim: 0, ins: 0 }), act: (s, r) => ['walk', 'play', 'rest', 'care'][r() * 4 | 0], ch: (e, s) => { let b = 0, m = 1e9; e.ch.forEach((c, i) => { const q = C.chLabel(c, s), v = q.cost + q.med; if (v < m) { m = v; b = i; } }); return b; }, w: 3 },
  lazy: { plan: () => ({ food: 0, trim: 1, ins: 0 }), act: () => 'treat', ch: (e) => e.ch.length - 1, w: 1 } };
for (const b in bots) {
  const B = bots[b], P = [], T = [], L = [], D = [], H = [], R = {}, M = [], bate = [0, 0], ev = {};
  for (let n = 0; n < N; n++) { const s = C.fresh({ name: 'x', coat: ['cream', 'white', 'apricot', 'red', 'silver'][n % 5], sex: n % 2 ? 'm' : 'f', per: n % 4, end: 1, seed: n * 7919 + 13 }), r = () => C.rnd(s); s.plan = B.plan(r); C.INIT(s.coat, s).forEach(x => C.pay(s, 'init', x[1]));
    for (let g = 0; g < 30; g++) { C.begin(s); for (let k = 0; k < 2; k++) { const a = B.act(s, r, k); if (a === 'walk') { const t = C.turnOf(s.i).s === 'summer' && b === 'random' ? ['morn', 'noon', 'eve'][r() * 3 | 0] : 'morn', w = C.walkStart(s, t); let x = false; for (let q = 0; q < B.w && !x; q++) { x = C.walkStep(s, w); if (!x && w.en < w.max * .35 && b !== 'random') break; } bate[0]++; if (x) bate[1]++; C.walkEnd(s, w, x); } else C.act(s, a, { t: ['run', 'cafe', 'sea'][r() * 3 | 0] }); } const e = C.pick(s); if (e) { ev[e.id] = (ev[e.id] || 0) + 1; C.choose(s, e, Math.min(e.ch.length - 1, B.ch(e, s, r))); } C.finish(s); if (C.over(s)) break; s.i++; }
    const q = C.result(s); P.push(q.pt); T.push(q.total); L.push(q.age); D.push(q.D); H.push(q.H); M.push(q.month); R[q.rank] = (R[q.rank] || 0) + 1; }
  console.log(b.padEnd(7), '点', pct(P, .1), pct(P, .5), pct(P, .9), '犬', pct(D, .5), '人', pct(H, .5), '寿命', pct(L, .1), pct(L, .5), pct(L, .9), '総額(万)', ...[.1, .5, .9].map(p => Math.round(pct(T, p) / 1e4)), '月', Math.round(pct(M, .5)), 'バテ', (bate[1] / (bate[0] || 1)).toFixed(2), JSON.stringify(R)); if (process.argv[3]) console.log(Object.entries(ev).sort((a, b) => b[1] - a[1]).map(x => x[0] + ':' + (x[1] / N).toFixed(2)).join(' '));
}
