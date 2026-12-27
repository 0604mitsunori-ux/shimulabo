// すごろく：サイコロの運を、場合をぜんぶ数えて計算する（マスごとの確率・ゴールまでの回数・何回あとにどこにいるか）
export const N = 30, NAME = { 0: 'ふりだし', 30: '山のてっぺん' };
// go＝動く先、rest＝1回休み
export const EV = { std: { 5: { go: 8, t: '追い風で3つすすむ' }, 11: { rest: 1, t: '温泉で1回休み' }, 14: { go: 10, t: '橋がこわれて4つもどる' }, 18: { go: 22, t: 'ロープウェーで4つすすむ' }, 23: { rest: 1, t: '山小屋で1回休み' }, 26: { go: 21, t: '雪ですべって5つもどる' } } }; EV.hard = { ...EV.std, 28: { go: 0, t: 'ふりだしにもどる' } }; EV.none = {};
export const pr = d => { const p = Array(13).fill(0); if (d === 1) for (let i = 1; i <= 6; i++) p[i] = 1 / 6; else for (let a = 1; a <= 6; a++) for (let b = 1; b <= 6; b++) p[a + b] += 1 / 36; return p; };
// i から r すすんだ所と、休みの数（over＝こえてもゴール、exact＝ぴったりだけ。あまった分もどる）
export const move = (i, r, O) => { let j = i + r, b = 0; if (j >= N) { if (O.rule === 'over' || j === N) return { via: N, to: N, rest: 0 }; j = 2 * N - j; b = 1; } const e = EV[O.ev][j]; return { via: j, to: e?.go ?? j, rest: e?.rest || 0, ev: e, back: b }; };
const T = O => { const p = pr(O.dice), M = []; for (let i = 0; i < N; i++) { const L = []; for (let r = 1; r <= 12; r++) if (p[r]) L.push([p[r], move(i, r, O)]); M.push(L); } return M; };
// 何回あとに、どこにいるか（休み中もふくむ）
export function after(from, k, O, rest = 0) { const M = T(O); let a = new Float64Array(N + 1), b = new Float64Array(N + 1); (rest ? b : a)[from] = 1; for (let s = 0; s < k; s++) { const x = new Float64Array(N + 1), y = new Float64Array(N + 1); x[N] = a[N]; for (let i = 0; i < N; i++) { x[i] += b[i]; if (a[i]) for (const [p, m] of M[i]) (m.rest ? y : x)[m.to] += a[i] * p; } a = x; b = y; } return a.map((v, i) => v + b[i]); }
// ゴールまでの回数の分け方と平均
export function finish(from, O, max = 400, rest = 0) { const M = T(O), P = [0]; let a = new Float64Array(N + 1), b = new Float64Array(N + 1), m = 0, left = 1; (rest ? b : a)[from] = 1; for (let s = 1; s <= max && left > 1e-9; s++) { const x = new Float64Array(N + 1), y = new Float64Array(N + 1); for (let i = 0; i < N; i++) { x[i] += b[i]; if (a[i]) for (const [p, q] of M[i]) (q.rest ? y : x)[q.to] += a[i] * p; } P.push(x[N]); m += s * x[N]; left -= x[N]; x[N] = 0; a = x; b = y; } return { P, mean: m, left }; }
// ゲームの中で、そのマスに1度でも止まる割合
export function stops(O) { const M = T(O), R = Array(N + 1).fill(0); R[0] = R[N] = 1; for (let k = 1; k < N; k++) { let a = new Float64Array(N + 1), h = 0, left = 1; a[0] = 1; for (let s = 0; s < 400 && left > 1e-7; s++) { const x = new Float64Array(N + 1); for (let i = 0; i < N; i++) if (a[i]) for (const [p, m] of M[i]) { const q = a[i] * p; if (m.via === k || m.to === k) { h += q; left -= q; } else if (m.to === N) left -= q; else x[m.to] += q; } a = x; } R[k] = h; } return R; }
// 人数 n のとき、1番目にふる人から順に、勝つ割合
export function order(n, O) { const { P } = finish(0, O), S = []; let c = 0; for (const p of P) { c += p; S.push(Math.max(0, 1 - c)); } return Array.from({ length: n }, (_, i) => P.reduce((s, p, t) => s + p * Math.pow(S[t], i) * Math.pow(t ? S[t - 1] : 1, n - 1 - i), 0)); }
export function game(O, rnd = Math.random) { let i = 0, t = 0; while (i < N && t < 2000) { t++; let r = 1 + (rnd() * 6 | 0); if (O.dice === 2) r += 1 + (rnd() * 6 | 0); const m = move(i, r, O); i = m.to; if (m.rest) t++; } return t; }
// 1ゲームぶんの記録（かかった回数と、止まったマス）
export function trace(O, rnd = Math.random) { let i = 0, t = 0; const v = new Set(); while (i < N && t < 2000) { t++; let r = 1 + (rnd() * 6 | 0); if (O.dice === 2) r += 1 + (rnd() * 6 | 0); const m = move(i, r, O); v.add(m.via); v.add(m.to); i = m.to; if (m.rest) t++; } return [t, v]; }
