// オークション 3D：計算だけ（値段の単位は 万円）
export const LO = 20, HI = 100, STEP = 3, START = 10, WORTH = 60, COIN = 500; const M = Math, cl = (x, a, b) => M.max(a, M.min(b, x));
export const TYPE = { up: ['せり上げ', '値段がだんだん上がる。最後まで残った人が買う'], down: ['せり下げ', '高い値段から下がっていく。最初に声を出した人が買う'], seal: ['封筒（1番の値段）', '1回だけ紙に書く。いちばん高い人が、その値段で買う'], second: ['封筒（2番目の値段）', 'いちばん高い人が勝つ。払うのは、2番目の人の値段'] };
export const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = M.imul(s ^ s >>> 15, 1 | s); t = t + M.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
// 参加者の「心の中の値段」。0番＝あなた。びんのときは、本当の値打ちのまわりにばらつく予想
export function deal(n, seed, item, cap) { const r = rng(seed * 7919 + 13); if (item === 'jar') { const N = 700 + M.floor(r() * 601), T = N * COIN / 1e4, v = Array.from({ length: n }, () => M.round(cl(T * (1 + (r() * 2 - 1) * .4), LO, HI))); return { v, N, T }; } const v = Array.from({ length: n }, () => M.round(LO + r() * (HI - LO))); v[0] = cap; return { v, N: 0, T: WORTH }; }
// 1番の値段を払うやり方では、自分の上限より少し下げて書くのが得（上限が LO〜HI に均等に散らばるとき）
export const shade = (v, n) => LO + (v - LO) * (n - 1) / n; export const bidOf = (type, v, n) => type === 'down' || type === 'seal' ? shade(v, n) : v;
export function run(type, v, seed = 1, you = null) {
  const n = v.length, r = rng(seed * 131 + 7), b = v.map((x, i) => i === 0 && you ? x : bidOf(type, x, n)), ord = b.map((x, i) => i).sort((p, q) => b[q] - b[p] || p - q); if (type !== 'up') { const w = ord[0], p = type === 'second' ? b[ord[1]] : b[w]; return { type, b, w, p: M.round(p * 10) / 10, second: b[ord[1]], beats: [] }; }
  let p = START, w = M.floor(r() * n), beats = [[p, w]]; for (; ;) { let q = p + STEP; const can = () => v.map((x, i) => i).filter(i => i !== w && v[i] >= q); let c = can(); if (!c.length) { q = p + 1; c = can(); } if (!c.length) break; // 3万円ずつ。上げられる人がいなくなったら1万円ずつ
     w = c[M.floor(r() * c.length)]; p = q; beats.push([p, w]); } return { type, b, w, p, second: v[ord[1]], beats };
}
// 平均の落札の値段（どのやり方でも同じになる）
export const mean = n => LO + (HI - LO) * (n - 1) / (n + 1), meanJar = (n, T) => T * (1 + .4 * (n - 3) / (n + 1));
// あなたの上限を cap にしたときの、平均の得（勝てなければ 0）
export function gain(type, cap, n, worth = WORTH) { if (type === 'down' || type === 'seal') { const m = LO + (cap - LO) * n / (n - 1), P = cl((m - LO) / (HI - LO), 0, 1) ** (n - 1); return (worth - cap) * P; } let s = 0; const K = 200; for (let i = 0; i < K; i++) { const m = LO + (i + .5) / K * (cap - LO), u = (m - LO) / (HI - LO); s += (worth - m) * (n - 1) * u ** (n - 2) / (HI - LO); } return s * (cap - LO) / K; }
export function many(type, n, item, cap, seed, K = 100) { let p = 0, lose = 0, win = 0, get = 0; for (let k = 0; k < K; k++) { const d = deal(n, seed + k * 17 + 1, item, cap), R = run(type, d.v, seed + k, item !== 'jar'); p += R.p; if (item === 'jar') { if (R.p > d.T) lose++; } else if (R.w === 0) { win++; get += WORTH - R.p; } } return { K, p: p / K, lose, win, get: get / K }; }
