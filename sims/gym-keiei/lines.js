// バーベルの重り：ひと月に出ていったお金を、9種類の重りにまとめる
import { man } from './u.js';
export const PLATE = [['yachin', '家賃'], ['jinken', '働く人の給料'], ['machine', 'マシンのリース'], ['konetsu', '電気と水'], ['koukoku', '集客のお金'], ['hensai', '借金の返済と利子'], ['zei', '税金'], ['tesuryo', '会費を集める手数料'], ['shuzen', '修理'], ['sonota', '保険・仕入れ・家に入れるお金']];
/* 色は、バーベルの3Dの重りと同じ。大きい重り5つ・小さい重り5つ（小さいほうは、うすい色） */
export const PC = { yachin: '#d7263d', jinken: '#1f5fbf', machine: '#f2b705', konetsu: '#2e9e4f', koukoku: '#c3c8cc', hensai: '#8f1226', zei: '#12397a', tesuryo: '#a87c00', shuzen: '#1c6b34', sonota: '#7d8489' };
const TO = { gyo: 'jinken' };
export function plates(L) {
  const o = {}, add = (k, n) => { if (n) o[k] = (o[k] || 0) + n; }; let sales = 0; for (const R of L) { sales += R.sales; for (const [k, , n] of R.line) add(TO[k] || k, n); add('hensai', R.prin); add('sonota', R.live); add('zei', R.tax); }
  const sum = Object.values(o).reduce((a, b) => a + b, 0); return { sales, sum, left: sales - sum, L: PLATE.map(([k, n]) => ({ k, n, v: Math.round(o[k] || 0), p: sales ? (o[k] || 0) / sales : 0 })) };
}
/* 会費100円の、ゆくえ */
export const yen100 = d => { const L = d.L.filter(x => x.v > 0).sort((a, b) => b.v - a.v), hi = Math.max(100, L.reduce((a, x) => a + x.p * 100, 0)); return `<div class="y100"><div class="bar">${L.map(x => `<i data-tip="${x.n}|${man(x.v)}（売上100円のうち ${(x.p * 100).toFixed(1)}円）" style="--w:${x.p * 100 / hi * 100}%;--c:${PC[x.k]}"></i>`).join('')}${d.left > 0 ? `<i class="lf" data-tip="残ったお金|${man(d.left)}" style="--w:${d.left / d.sales * 100}%"></i>` : ''}</div><ul>${L.map(x => `<li><i style="background:${PC[x.k]}"></i><span>${x.n}</span><b>${(x.p * 100).toFixed(1)}円</b><small>${man(x.v)}</small></li>`).join('')}<li class="lf${d.left < 0 ? ' ng' : ''}"><i></i><span>${d.left < 0 ? 'たりない' : '残った'}</span><b class="${d.left < 0 ? 'r' : ''}">${(Math.abs(d.left) / Math.max(1, d.sales) * 100).toFixed(1)}円</b><small>${man(d.left)}</small></li></ul></div>`; };
