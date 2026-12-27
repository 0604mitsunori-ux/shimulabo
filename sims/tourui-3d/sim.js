// 盗塁の計算（めやす）。長さは m、時間は秒（投手が動きだした時を0とする）
export const B = 27.43, MOUND = 18.44, H2 = B * Math.SQRT2, BAG = .457, TAU = .62, TAG = .12; // TAU=加速のゆっくりさ、TAG=タッチにかかる時間
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); }; export { cl, sm };
export const SLIDE = { feet: { n: '足から', L: 3.0, k: .80, r: .95 }, head: { n: '頭から', L: 3.2, k: .85, r: 1.05 } }; // L=すべりはじめる所、k=すべる間の速さの割合、r=体の先からこしまで
// 走者：リード lead から、react 秒後にスタート。速さは最高速 v へだんだん近づく
export function runner({ lead, v, react, slide }) {
  const s = SLIDE[slide], goal = B - BAG / 2 - .02, z1 = goal - s.L, x = t => v * (t - TAU * (1 - Math.exp(-t / TAU))), sp = t => v * (1 - Math.exp(-t / TAU)); let a = 0, b = 20; for (let i = 0; i < 50; i++) { const m = (a + b) / 2; lead + x(m) + s.r < z1 + s.r ? a = m : b = m; } const t1 = a, v1 = sp(t1) * s.k, d = goal - s.r - z1, t2 = d / v1; // こしが z1 に来たらすべりはじめ、先が塁にふれるまで
  return { t1: react + t1, T: react + t1 + t2, z1, goal, zEnd: goal - s.r, at(t) { const u = t - react; if (u <= 0) return { z: lead, v: 0, ph: 'lead', u }; if (u < t1) return { z: lead + x(u), v: sp(u), ph: 'run', u }; const w = u - t1; if (w < t2) return { z: z1 + v1 * w, v: v1, ph: 'slide', u, w, k: w / t2 }; return { z: goal - s.r + .16 * (1 - Math.exp(-(w - t2) / .12)), v: 0, ph: 'safe', u, w, k: 1 }; } };
}
// 守り：投手（動きだし→捕手のミット）＋捕手（ミット→二塁）＋タッチ
export function defense({ pitch, pop }) { const rel = pitch - .42, thr = pitch + pop * .36; return { rel, cat: pitch, thr, arr: pitch + pop, tag: pitch + pop + TAG }; }
export function plan(o) { const r = runner(o), d = defense(o), m = d.tag - r.T; return { r, d, T: r.T, tag: d.tag, m, safe: m > 0 }; }
// 何を良くすると、どれだけ早く着くか（秒）
export const gain = o => { const T = runner(o).T; return [['最高速を 秒速0.5m 上げる', T - runner({ ...o, v: o.v + .5 }).T], ['スタートを 0.1秒 早くする', .1], ['リードを 50cm 長くする', T - runner({ ...o, lead: o.lead + .5 }).T]]; };
