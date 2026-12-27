// パルクールの着地の計算（めやす）。力は体重の何倍か、時間は秒（足がついた時を0とする）
export const G = 9.81;
// 高さ0.75mの研究（Puddle & Maulder 2013）：いちばん大きい力と、そこまでの時間。ほかの高さは「速さに比例」とみる
export const ST = { stiff: { n: 'ドスンと着地', F: 5.2, tp: .044, td: .032, pl: 2.1, w: .02 }, soft: { n: 'やわらかい着地', F: 3.2, tp: .077, td: .07, pl: 1.62, w: .04 }, roll: { n: 'ロール', F: 2.9, tp: .08, td: .07, pl: 1.42, w: .05 } };
export const vHit = h => Math.sqrt(2 * G * h), tFall = h => Math.sqrt(2 * h / G);
export const peak = (st, h) => Math.max(1.5, ST[st].F * Math.sqrt(h / .75));
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
// 力の形：立ち上がり → 山 → 台（速さが0になるまで）→ 体重1つ分
export function land(st, h) { const o = ST[st], F = peak(st, h), dt = .001, f = [], y = []; let v = -vHit(h), s = 0, te = 0; const pl = Math.max(o.pl, 1.25 + .28 * Math.sqrt(h)); for (let i = 0; i < 1600; i++) { const t = i * dt; let k = t < o.tp ? F * Math.pow(Math.sin(Math.PI / 2 * t / o.tp), 1.35) : pl + (F - pl) * Math.exp(-Math.pow((t - o.tp) / (o.td * 1.6), 1.5)); if (te) k = 1 + (pl - 1) * Math.exp(-(t - te) / .05); if (st === 'roll' && t > .22) { const u = t - .22; k = 1 + .45 * Math.sin(u * 13) * Math.exp(-u * 2.2) + (k - 1) * Math.exp(-u / .04); if (!te && u > .04) te = t; } if (!te) { v += (k - 1) * G * dt; s += v * dt; if (v >= 0 && t > o.tp) te = t; } f.push(k); y.push(s); } return { st, h, F, tp: o.tp, te, sink: -s, at: t => t < 0 ? 0 : f[Math.min(1599, Math.round(t * 1000))], y: t => t < 0 ? 0 : y[Math.min(1599, Math.round(t * 1000))], rate: F / o.tp }; }
export { cl, sm };
