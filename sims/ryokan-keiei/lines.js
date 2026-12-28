// お膳の10枚の皿：ひと月に出ていったお金を、まとめる
import { man } from './u.js';
export const DISH = [['jinken', '働く人の給料'], ['shokuzai', '料理の材料'], ['tesuryo', '予約サイトなどの手数料'], ['konetsu', '燃料・電気・水道'], ['shiki', 'ふとん・浴衣の洗濯'], ['shuzen', 'こわれた所の修理'], ['koukoku', '集客のお金'], ['sonota', '保険・庭・生活費など'], ['zei', '税金'], ['hensai', '借金の返済・利子・リース']];
const TO = { food: 'shokuzai', shi: 'shokuzai', jin: 'jinken', zan: 'jinken', part: 'jinken', hire: 'jinken', fee: 'tesuryo', util: 'konetsu', linen: 'shiki', fix: 'shuzen', promo: 'koukoku', off: 'sonota', keep: 'sonota', study: 'sonota', kotei: 'zei', ct: 'zei', lease: 'hensai', intr: 'hensai' };
export const DC = { jinken: '#8a5a44', shokuzai: '#c98a4a', tesuryo: '#d94f3a', konetsu: '#e0a820', shiki: '#7f9fb0', shuzen: '#8b8078', koukoku: '#14a89a', sonota: '#7c9a34', zei: '#6a6496', hensai: '#3d2b22' };
export function dishes(L) {
  const o = {}, add = (k, n) => { if (n) o[k] = (o[k] || 0) + n; }; let sales = 0; for (const R of L) { sales += R.sales; for (const [k, , n] of R.line) add(TO[k] || 'sonota', n); add('hensai', R.prin); add('sonota', R.live); add('zei', R.tax); }
  const sum = Object.values(o).reduce((a, b) => a + b, 0); return { sales, left: sales - sum, L: DISH.map(([k, n]) => ({ k, n, v: Math.round(o[k] || 0), p: sales ? (o[k] || 0) / sales : 0 })) };
}
/* 売上100円の、ゆくえ */
export const yen100 = d => { const L = d.L.filter(x => x.v > 0).sort((a, b) => b.v - a.v), hi = Math.max(100, L.reduce((a, x) => a + x.p * 100, 0)); return `<div class="y100"><div class="bar">${L.map(x => `<i data-tip="${x.n}|${man(x.v)}（売上100円のうち ${(x.p * 100).toFixed(1)}円）" style="--w:${x.p * 100 / hi * 100}%;--c:${DC[x.k]}"></i>`).join('')}${d.left > 0 ? `<i class="lf" data-tip="残ったお金|${man(d.left)}" style="--w:${d.left / d.sales * 100}%"></i>` : ''}</div><ul>${L.map(x => `<li${x.k === 'tesuryo' ? ' class="hi"' : ''}><i style="background:${DC[x.k]}"></i><span>${x.n}</span><b>${(x.p * 100).toFixed(1)}円</b><small>${man(x.v)}</small></li>`).join('')}<li class="lf"><i></i><span>${d.left < 0 ? 'たりない' : '残った'}</span><b class="${d.left < 0 ? 'r' : ''}">${(Math.abs(d.left) / Math.max(1, d.sales) * 100).toFixed(1)}円</b><small>${man(d.left)}</small></li></ul></div>`; };
