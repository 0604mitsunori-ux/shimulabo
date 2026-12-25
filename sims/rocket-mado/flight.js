// ロケットの窓：飛び方の計算（数字だけ。3Dがなくても動く）
// もとの点＝JAXA「H-IIBロケット3号機 解説資料」の飛行計画の表（打ち上げからの秒・距離km・高さkm・慣性速度km/s）。点と点の間はなめらかな線でつないだ（めやす）
export const R = 6371;
export const PLAN = [[0, 0, 0, .4], [114, 51, 53, 1.9], [124, 64, 61, 1.9], [127, 68, 63, 1.9], [220, 245, 120, 2.9], [347, 707, 184, 5.6], [354, 746, 189, 5.6], [361, 781, 194, 5.6], [860, 3725, 289, 7.7], [911, 4080, 289, 7.7]];
export const EV = { boost: 125, cover: 220, meco: 347, sep: 354, seig: 361, seco: 860 };
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
// 単調な3次の線（行きすぎない）
function line(X, Y, m0, m1) { const n = X.length, h = [], d = [], m = Array(n).fill(0); for (let i = 0; i < n - 1; i++) { h[i] = X[i + 1] - X[i]; d[i] = (Y[i + 1] - Y[i]) / h[i]; } for (let i = 1; i < n - 1; i++) if (d[i - 1] * d[i] > 0) { const a = 2 * h[i] + h[i - 1], b = h[i] + 2 * h[i - 1]; m[i] = (a + b) / (a / d[i - 1] + b / d[i]); } m[0] = m0 ?? d[0]; m[n - 1] = m1 ?? d[n - 2]; return x => { if (x <= X[0]) return Y[0]; if (x >= X[n - 1]) return Y[n - 1]; let i = 0; while (x > X[i + 1]) i++; const t = (x - X[i]) / h[i], u = t * t, w = u * t; return Y[i] * (2 * w - 3 * u + 1) + h[i] * m[i] * (w - 2 * u + t) + Y[i + 1] * (3 * u - 2 * w) + h[i] * m[i + 1] * (w - u); }; }
const T = PLAN.map(p => p[0]), T1 = T.slice(1), hi = line(T1, PLAN.slice(1).map(p => p[2]), 1.02, 0), di = line(T1, PLAN.slice(1).map(p => p[1]), 1.15, 6.9), vi = line([0, 40, 80, 114, 127, 220, 347, 361, 860, 911], [.4, .56, 1.12, 1.9, 1.94, 2.9, 5.6, 5.6, 7.7, 7.7], .003, 0);
export const alt = t => t <= 0 ? 0 : t < 114 ? 53 * Math.pow(t / 114, 2.19) : hi(t);
export const dist = t => t <= 0 ? 0 : t < 114 ? 51 * Math.pow(t / 114, 2.57) : di(t);
export const speed = t => vi(Math.max(0, t));
export const horizon = h => Math.sqrt(h * (2 * R + h));                   // 地平線までの直線の距離 km
export const dipDeg = h => Math.acos(R / (R + h)) * 180 / Math.PI;          // 地平線が、真横より何度下に見えるか
export function tOf(h) { if (h <= 0) return 0; let a = 0, b = 860; for (let i = 0; i < 40; i++) { const m = (a + b) / 2; alt(m) < h ? a = m : b = m; } return b; }
// 体に感じる力（めやすの設定）。1＝ふだんの重さ
export function gForce(t) { if (t < 0) return 1; if (t < 125) return 1 + .55 * sm(0, 3, t) + 1.05 * sm(3, 95, t) - 1.35 * sm(108, 124, t); if (t < EV.meco) return 1.25 + 1.75 * Math.pow((t - 125) / 222, 1.7); if (t < EV.seig) return 0; if (t < EV.seco) return .38 * sm(EV.seig, EV.seig + 3, t) + .34 * Math.pow((t - EV.seig) / 499, 1.6); return 0; }
// ゆれの大きさ 0〜1
export function rumble(t) { if (t < -2.5) return 0; if (t < 0) return .55 * sm(-2.5, 0, t); if (t < 125) return .62 * (1 - .45 * sm(4, 30, t)) + .55 * Math.exp(-Math.pow((t - 66) / 17, 2)) - .12 * sm(80, 120, t); if (t < EV.meco) return .16 + .06 * sm(250, 345, t); if (t < EV.seig) return 0; if (t < EV.seco) return .06; return 0; }
// 早送り： [はじめの秒, おわりの秒, 見せる秒数]
export const SEGS = [[-4, 0, 4], [0, 14, 6], [14, 60, 10], [60, 118, 7], [118, 138, 7.5], [138, 214, 7], [214, 236, 4], [236, 341, 6], [341, 350, 4], [350, 362, 5], [362, 372, 2.5], [372, 838, 9], [838, 872, 6], [872, 1010, 9]];
export const TOTAL = SEGS.reduce((a, s) => a + s[2], 0);
export function clock(tau) { let a = 0; for (const [p, q, d] of SEGS) { if (tau <= a + d) return { t: p + (q - p) * (tau - a) / d, x: (q - p) / d }; a += d; } return { t: SEGS[SEGS.length - 1][1], x: 1, end: true }; }
export function tauOf(t) { let a = 0; for (const [p, q, d] of SEGS) { if (t <= q) return a + d * clamp((t - p) / (q - p)); a += d; } return a; }
// 出発の時刻。noon0＝打ち上げのとき、太陽が真上にある経度と発射場の経度の差（度）
export const TIMES = { asa: { n: '朝', clock: '午前6時45分ごろ', off: 84 }, hiru: { n: '昼', clock: '正午ごろ', off: 6 }, yuu: { n: '夕方', clock: '午後6時30分ごろ', off: -91.5 }, yoru: { n: '夜', clock: '午前2時50分ごろ', off: 143 } };
// 空の色の名前：真横から30度上を見た空の明るさの計算（大気の計算）を、言葉に分けたもの。el＝太陽の高さ（度）
export function skyName(h, el) { const dp = dipDeg(h); if (el < -dp - 6 || (h < 60 && el < -7)) return ['黒（夜空）', '#070a16']; if (h < 60 && el < 7 && el > -7) { if (h < 5) return el > 1 ? ['うすい青とオレンジ', '#a9b6c4'] : ['夕焼け・朝焼けのむらさき', '#6d6a8c']; } const k = h < 2 ? 0 : h < 7 ? 1 : h < 13 ? 2 : h < 22 ? 3 : h < 38 ? 4 : h < 62 ? 5 : 6; return [['水色', '#7fb2e0'], ['青', '#5a93d2'], ['こい青', '#356fb8'], ['紺（こん）色', '#1d4488'], ['黒に近い紺色', '#0f2553'], ['ほとんど黒', '#070f26'], ['黒', '#030407']][k]; }
export const MARKS = [[.044, '発射台の窓の高さ'], [2.5, '雲の高さ'], [3.776, '富士山の頂上'], [10, '飛行機の高さ'], [50, '成層圏のいちばん上'], [100, 'ここから宇宙'], [289, 'エンジンが止まる高さ'], [400, '国際宇宙ステーション']];
export const fmtT = t => t < 0 ? `発射まで ${Math.ceil(-t)}秒` : `発射から ${Math.floor(t / 60) ? Math.floor(t / 60) + '分' : ''}${Math.floor(t % 60)}秒`;
