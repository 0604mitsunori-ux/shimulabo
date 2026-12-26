// ページの表に使う数字を sim.json に書く  node sim.mjs
import * as C from '../../sims/maltipoo-kurasu/core.js'; import fs from 'fs'; import { fileURLToPath } from 'url'; import path from 'path';
const N = 400, med = (a, p = .5) => [...a].sort((x, y) => x - y)[Math.floor((a.length - 1) * p)];
const cheapCh = (e, s) => { let b = 0, m = 1e9; e.ch.forEach((c, i) => { const q = C.chLabel(c, s), v = q.cost + q.med; if (v < m) { m = v; b = i; } }); return b; };
const cyc = (L) => (s, r, k) => L[(r() * L.length) | 0];
const bots = [
  ['体調を見て、散歩・お手入れ・健康診断をえらぶ。保険にも入る', { food: 1, trim: 1, ins: 1 }, (s, r, k) => s.teeth < 70 && !k ? 'care' : s.chk < 20 && !k && C.age(s) >= 1 ? 'chk' : k ? (r() < .5 ? 'walk' : r() < .5 ? 'rest' : 'trip') : r() < .6 ? 'walk' : 'play', () => 0, 3],
  ['お金をかけず、散歩・遊び・お手入れ・お昼寝をくり返す', { food: 0, trim: 0, ins: 0 }, cyc(['walk', 'play', 'rest', 'care']), cheapCh, 3],
  ['することも答えも、でたらめにえらぶ', null, cyc(['walk', 'play', 'care', 'train', 'trip', 'chk', 'treat', 'rest']), (e, s, r) => r() * e.ch.length | 0, 3],
  ['ごちそうだけ、あげつづける。散歩はしない', { food: 0, trim: 1, ins: 0 }, () => 'treat', e => e.ch.length - 1, 1]];
const out = [], years = [], first = [];
for (const [n, plan, act, ch, w0] of bots) { const P = [], D = [], L = [], T = []; for (let q = 0; q < N; q++) { const s = C.fresh({ name: 'x', coat: ['cream', 'white', 'apricot', 'red', 'silver'][q % 5], sex: q % 2 ? 'm' : 'f', per: q % 4, end: 1, seed: q * 7919 + 13 }), r = () => C.rnd(s); s.plan = plan ? { ...plan } : { food: r() * 2 | 0, trim: r() * 3 | 0, ins: r() * 2 | 0 }; let f = 0; C.INIT(s.coat, s).forEach(x => f += C.pay(s, 'init', x[1])); first.push(f);
    for (let g = 0; g < 30; g++) { C.begin(s); for (let k = 0; k < 2; k++) { const a = act(s, r, k); if (a === 'walk') { const w = C.walkStart(s, 'morn'); let x = false; for (let i = 0; i < w0 && !x; i++) { x = C.walkStep(s, w); if (!x && plan && w.en < w.max * .35) break; } C.walkEnd(s, w, x); } else C.act(s, a, { t: ['run', 'cafe', 'sea'][r() * 3 | 0] }); } const e = C.pick(s); if (e) C.choose(s, e, Math.min(e.ch.length - 1, ch(e, s, r))); const z = C.finish(s); if (C.age(s) >= 1) years.push(z.cost); if (C.over(s)) break; s.i++; }
    const o = C.result(s); P.push(o.pt); D.push(o.D); L.push(o.age); T.push(o.total); } out.push({ n, pt: med(P), dog: med(D), life: med(L), yen: Math.round(med(T) / 1e4) }); }
const d = path.dirname(fileURLToPath(import.meta.url)); fs.writeFileSync(path.join(d, 'sim.json'), JSON.stringify(out, null, 1)); console.log(out); console.log('1年の費用(1歳〜) 10/50/90/99%:', [.1, .5, .9, .99].map(p => Math.round(med(years, p) / 1e4)), 'おむかえ', Math.min(...first), Math.max(...first));
