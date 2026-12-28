// 帳場の見こみ：選び方ごとに、この先を計算してくらべる（運は、ゲームの本番とは別の並びを使う。だから当たるとはかぎらない）
import * as D from './data.js'; import * as G from './engine.js'; import { esc, man, n0 } from './u.js';
const slim = S => JSON.stringify({ ...S, hist: S.hist.slice(-12).map(h => ({ sales: h.sales, oper: h.oper, prin: h.prin, live: h.live })), log: [], last: S.last && { ...S.last, nt: null } });
const C = new Map();
/* key＝決める物、V＝[値, 名前]の並び。4か月すすめて、3か月ぶんの平均を出す */
export async function yosou(S, key, V, o = {}) {
  const id = [S.seed, S.m, S.log.length, key].join(); if (C.has(id)) return C.get(id); if (C.size > 30) C.clear(); const J = slim(S), n = o.n || 3, out = [];
  for (const [v, t] of V) {
    const r = { v, t, sales: 0, fees: 0, left: 0, occ: 0, dir: 0, k: 0, ng: 0 };
    for (let i = 0; i < n; i++) { const X = JSON.parse(J); X.seed = X.seed + 104729 * (i + 1) | 0; X.ev = []; if (v !== S.pol[key] && !G.act(X, ['pol', key, v], true)) { r.ng = 1; break; } for (let j = 0; j < 4 && !X.over; j++) { const R = G.step(X); if (j) { r.sales += R.sales; r.fees += R.fees; r.left += R.oper - R.prin - R.live; r.occ += R.occ; r.dir += R.dir; r.k++; } } await new Promise(f => setTimeout(f)); }
    for (const k of ['sales', 'fees', 'left', 'occ', 'dir']) r[k] /= Math.max(1, r.k); out.push(r);
  }
  C.set(id, out); return out;
}
/* くらべる表：売上・手数料・宿に残るお金を、同じ長さのものさしで */
export function yosouHtml(L, cur) {
  const ok = L.filter(r => !r.ng), hi = Math.max(...ok.map(r => r.sales), 1), best = ok.reduce((a, b) => b.left > a.left ? b : a, ok[0]);
  return `<div class="ysu"><p class="nt">この先3か月の平均の見こみ（ひと月ぶん）。運しだいで、はずれることもあります。</p>${L.map(r => r.ng ? `<div class="yr1 ng"><b>${esc(r.t)}</b><small>いまは選べません</small></div>` : `<div class="yr1${r.v === cur ? ' cur' : ''}${r === best ? ' bst' : ''}"><b>${esc(r.t)}${r.v === cur ? '<i>いま</i>' : ''}</b><div class="yb"><i class="s" style="--w:${r.sales / hi * 100}%"></i><i class="f" style="--w:${r.fees / hi * 100}%"></i></div><dl><div><dt>売上</dt><dd>${man(r.sales)}</dd></div><div><dt>手数料</dt><dd class="r">${man(r.fees)}</dd></div><div><dt>うまる部屋</dt><dd>${n0(r.occ * 100)}%</dd></div></dl><p class="lf">返済のあと残る <b class="${r.left < 0 ? 'r' : ''}">${man(r.left)}</b></p></div>`).join('')}</div>`;
}
/* 決める物ごとの、選び方の一覧 */
export const LIST = {
  ota: () => D.OTA.map((x, i) => [i, x.n]), boost: () => D.BOOST.map((x, i) => [i, x.n]), kai: () => D.KAI.map((x, i) => [i, x.n]), dai: () => D.DAI.map((x, i) => [i, x.n]), stock: () => D.STOCK.map((x, i) => [i, x.n]), best: () => D.BEST.map((x, i) => [i, x.n]), week: () => D.WEEK.map((x, i) => [i, x.n]),
  close: () => D.CLOSE.map((x, i) => [i, x.n]), food: () => D.FOOD.map((x, i) => [i, x.n]), meal: S => Object.entries(D.MEAL).map(([k, x]) => [k, x.n]), shift: () => D.SHIFT.map((x, i) => [i, x.n]), higa: () => D.HIGA.map((x, i) => [i, x.n]), mae: () => D.MAE.map((x, i) => [i, x.n]), din: () => D.DIN.map((x, i) => [i, x.n]),
  fee: S => [-10, -5, 0, 5, 10, 20].map(k => [G.R100(S.pol.fee * (1 + k / 100)), k ? `${k > 0 ? '＋' : '−'}${Math.abs(k)}%（${n0(G.R100(S.pol.fee * (1 + k / 100)))}円）` : `いまのまま（${n0(S.pol.fee)}円）`]),
};
