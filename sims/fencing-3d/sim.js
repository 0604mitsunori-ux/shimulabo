// フェンシングの1回の攻撃の計算（めやす）。長さは m、時間は秒。A が攻める人、B が受ける人
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
// 国際ルール（FIE 用具規則 2026年版）の数字：重さ・長さ・先をおす力(g)・ふれている時間(ms)・先にふれた後、相手の突きを受けつける時間(ms)
export const WP = { foil: { n: 'フルーレ', L: .95, g: 500, len: 110, push: 500, ms: 14, lock: .3, row: true }, epee: { n: 'エペ', L: .95, g: 770, len: 110, push: 750, ms: 2, lock: .045, row: false }, sabre: { n: 'サーブル', L: .92, g: 500, len: 105, push: 0, ms: .1, lock: .17, row: true } };
export const TA = .19, T0 = .08, TL = .31;
export const armA = t => sm(t / TA), lungeA = t => sm((t - T0) / TL);
export const hipA = t => .5 * lungeA(t), handA = t => .5 + .27 * armA(t) + hipA(t);   // こし・手の前後の場所
export const parryB = (t, r) => sm((t - r) / .1), backB = (t, r) => .62 * sm((t - r) / .42), countB = (t, r) => sm((t - r) / .18);
export const BODY = .15; // 横向きの胸の厚み（こしの中心から）
export function plan({ w = 'foil', D = 2.25, r = .28, act = 'parry' } = {}) {
  const W = WP[w]; let tA = null, tB = null, par = null, near = 9, vmax = 0, last = null; const reach = W.L + .02;
  for (let i = 0; i <= 1100; i++) { const t = i / 1000, tip = handA(t) + reach, body = D - BODY + (act === 'back' ? backB(t, r) : 0) - (act === 'counter' ? .06 * countB(t, r) : 0); if (last != null) vmax = Math.max(vmax, (tip - last) * 1000); last = tip; near = Math.min(near, body - tip); if (tA == null && par == null && act === 'parry' && t >= r + .085 && tip > D - .95) par = t; if (tA == null && par == null && tip >= body) tA = t; if (act === 'counter' && tB == null) { const k = countB(t, r), tb = .5 + .27 * k + .1 * k + reach, tg = D - (w === 'epee' ? handA(t) + .02 : hipA(t) + BODY); if (k > .35 && tb >= tg) tB = t; } }
  const first = Math.min(tA ?? 9, tB ?? 9); let LA = tA != null && tA - first <= W.lock, LB = tB != null && tB - first <= W.lock; if (first > 5) LA = LB = false; const pt = LA && LB ? (W.row ? 'A' : 'AB') : LA ? 'A' : LB ? 'B' : ''; return { w, D, r, act, tA, tB, par, near, vmax, LA, LB, pt, gap: tA != null && tB != null ? Math.abs(tA - tB) : null };
}
