// 心臓の1拍の時間割と、二人の心拍（めやす）。時間は秒
const M = Math, cl = (x, a = 0, b = 1) => M.max(a, M.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); }; export { cl, sm };
export const SV = 70; // 1回に送りだす血 mL（安静時のめやす）
export function cyc(hr) { const T = 60 / hr, k = M.min(1, M.sqrt(T / .857)), pr = .16 * k, et = M.max(.15, .413 - .0017 * hr); let q = [0, .02 * k, .13 * k, pr, pr + .035 * k, pr + .085 * k, pr + .085 * k + et, pr + .085 * k + et + .05 * k, pr + .085 * k + et + .16 * k]; const f = M.min(1, T * .95 / q[8]); q = q.map(v => v * f); return { T, hr, a0: q[1], a1: q[2], qrs: q[3], v0: q[4], ej: q[5], es: q[6], fo: q[7], re: q[8], et: q[6] - q[5], rest: T - (q[7] - q[4]), k: k * f, qt: .39 * M.sqrt(T) }; }
// 1拍の中の時こく t での、心臓の動き
export function wave(t, c) {
  const a = sm((t - c.a0) / (c.a1 - c.a0) * 1.7) * (1 - sm((t - c.a1 + .02) / .1)), v = sm((t - c.v0) / (c.es - c.v0) * 1.15) * (1 - sm((t - c.es) / (c.re - c.es + .05)));
  const avo = 1 - sm((t - c.v0) / .035) + sm((t - c.fo + .015) / .06), slo = sm((t - c.ej + .01) / .04) * (1 - sm((t - c.es + .015) / .035)), jet = slo * M.sin(M.PI * cl((t - c.ej) / (c.es - c.ej)) ** .7), fil = t > c.fo || t < c.v0 ? (M.exp(-(((t - c.fo - .07) / .07) ** 2)) + .28 + .9 * a) * cl(avo) : 0; return { a, v, avo: cl(avo), slo, jet, fil };
}
const g = (t, m, s, h) => h * M.exp(-(((t - m) / s) ** 2)); export function ecg(t, c) { const k = c.k, q = c.qrs, tp = M.min(c.T * .82, q + c.qt * .72); let v = 0; for (const o of [-c.T, 0, c.T]) { const x = t + o; v += g(x, .055 * k, .026 * k, .14) + g(x, q + .012, .010, -.11) + g(x, q + .034, .012, 1.05) + g(x, q + .058, .011, -.24) + g(x, tp, .045 * k + .01, .27); } return v; }
// 1分に送りだす血（L）、1日に打つ回数
export const out = hr => hr * SV / 1000, day = hr => hr * 60 * 24;
export const FEEL = { rest: ['おちついている', 66], eye: ['目が合った', 92], hand: ['手がふれそう', 112], tell: ['「好きです」と言う', 134] };
// 二人の心拍：恋人どうしは、少しずつ相手に引きよせられる
export function pair(seed = 5) { let s = seed; const r = () => { s = (s * 16807) % 2147483647; return s / 2147483647 - .5; }, P = { a: 0, b: 0, wa: 0, wb: 0, H: [] }; P.step = (dt, cpl) => { const n = 5.2 * M.sqrt(dt); P.wa += (-P.wa * .45) * dt + r() * n * 3.0; P.wb += (-P.wb * .45) * dt + r() * n * 3.0; const k = cpl * 1.25; P.a += ((P.wa - P.a) * .9 + (P.b - P.a) * k * .7) * dt; P.b += ((P.wb - P.b) * .9 + (P.a - P.b) * k * 1.6) * dt; if (cpl > .5) { const m = (P.wa + P.wb) / 2; P.wa += (m - P.wa) * dt * 1.4; P.wb += (m - P.wb) * dt * 1.9; } }; P.corr = () => { const h = P.H.slice(-60); if (h.length < 12) return 0; const n = h.length, ma = h.reduce((q, v) => q + v[0], 0) / n, mb = h.reduce((q, v) => q + v[1], 0) / n; let ab = 0, aa = 1e-6, bb = 1e-6; for (const [x, y] of h) { ab += (x - ma) * (y - mb); aa += (x - ma) ** 2; bb += (y - mb) ** 2; } return ab / M.sqrt(aa * bb); }; return P; }
