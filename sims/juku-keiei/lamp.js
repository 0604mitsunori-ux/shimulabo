// 灯りを2Dで描く道具。この作品の決まり＝生徒1人が、灯り1つ。
// 学年の階段・灯りの列・赤ペンのしるし（○△×・花まる・判定）
import * as D from './data.js';
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
/* 見出しの付せんの色 */
export const TAB = { now: '#ffd76a', kids: '#f7b9c6', staff: '#a9d6f0', me: '#c5e3a5', promo: '#ffb98f', room: '#d7c5ee', town: '#9fd8cc', money: '#f2e3a0' };
/* 丸い電球（たて長の小さな絵）。文の中や、列の中で使う */
const B = (on, c = '#ffcf6b') => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 22 28">${on ? `<circle cx="11" cy="17" r="10.500" fill="${c}" opacity=".22"/>` : ''}<path d="M11 0v5" stroke="${on ? '#4b566e' : '#9aa4b5'}" stroke-width="1.4"/><path d="M8.600 4.500h4.800v4H8.600z" fill="${on ? '#5a6480' : '#9aa4b5'}"/><path d="M8.800 8.400C6 9.900 4 12.600 4 16.200a7 7 0 0 0 14 0c0-3.600-2-6.300-4.800-7.800z" fill="${on ? c : '#dfe3e8'}" stroke="${on ? '#c98a1e' : '#9aa4b5'}" stroke-width="1.100"/>${on ? '<path d="M8.200 17c.9-3 1.900-3 2.800 0s1.900 3 2.800 0" fill="none" stroke="#fff8e2" stroke-width="1.300"/><ellipse cx="7.600" cy="13" rx="1.200" ry="2.200" fill="#fff" opacity=".7"/>' : ''}</svg>`;
const uri = s => `url("data:image/svg+xml,${encodeURIComponent(s)}")`;
export const LV = { on: uri(B(1)), off: uri(B(0)), ak: uri(B(1, '#ffab3d')) };
export const lampVars = () => `:root{--lon:${LV.on};--loff:${LV.off};--lak:${LV.ak}}`;
export const LP = (c = '') => `<i class="lp ${c}"></i>`;
/* 灯りの列。n こ。小数は、最後の1つが少しだけ見える */
export const row = (n, c = '', max = 0) => `<span class="lps ${c}" style="--n:${n.toFixed(2)}"></span>${max && n < max ? `<span class="lps off" style="--n:${(max - Math.ceil(n)).toFixed(2)}"></span>` : ''}`;

/* 学年の階段。n＝学年ごとの人数、o.ak＝あかりのいる学年、o.open＝教えている学年、o.from＝前の人数（4月に、1段ずつ上がる動きを見せる） */
export function stair(n, o = {}) {
  const W = 470, H = o.h || 226, w = 50.4, x0 = 8, yT = i => H - 44 - i * 8.4, r = rng(5), N = n.reduce((a, b) => a + b, 0), one = [];
  let s = ''; for (let i = 0; i < 46; i++) { const x = r() * W, y = r() * (H * .55); s += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${(.4 + r() * .9).toFixed(2)}" fill="#fff" opacity="${(.2 + r() * .55).toFixed(2)}"/>`; }
  let t = ''; for (let i = 0; i < 26; i++) { const x = i * 18.5 - 4, h = 10 + r() * 26, y = H - 30 - h * .2; t += `<rect x="${x.toFixed(1)}" y="${(y - h).toFixed(1)}" width="${(12 + r() * 8).toFixed(1)}" height="${(h + 40).toFixed(1)}" fill="#0f1a35"/>`; for (let k = 0; k < 3; k++) if (r() < (o.town ?? .25)) t += `<rect x="${(x + 2 + r() * 8).toFixed(1)}" y="${(y - h + 4 + r() * h * .7).toFixed(1)}" width="2" height="2.600" fill="#ffd98a" opacity=".85"/>`; }
  const G = D.GR.map((g, i) => {
    const c = n[i], x = x0 + i * w, y = yT(i), op = o.open ? o.open[i] : 1, per = c > 40 ? 7 : c > 25 ? 6 : 5, p = Math.min(9.4, (w - 5) / per, (y - 16) / Math.max(1, Math.ceil(c / per))), last = i === (o.lastG ?? 5) || (i === 8 && op), L = [];
    for (let k = 0; k < c; k++) { const q = k % per, z = Math.floor(k / per), m = Math.min(per, c - z * per); L.push(`<use href="#sl${o.ak === i && k === 0 ? 'a' : ''}" x="${(x + w / 2 - 1 + (q - (m - 1) / 2) * p).toFixed(1)}" y="${(y - 6 - z * p).toFixed(1)}" style="--k:${k}"/>`); }
    const mv = o.up && i > 0 ? `class="clb" style="--dx:${-w}px;--dy:8.400px;--d:${(8 - i) * 60}ms"` : o.up ? 'class="fdin"' : '';
    one.push([g.n, c]);
    return `<g class="stp1${last && c ? ' lst' : ''}${op || c ? '' : ' shut'}" data-a="${o.a || 'gr'}|${i}" data-tip="${g.n}${last && c ? '（3月に、卒業）' : ''}|${c}人"><path d="M${x} ${y}h${w - 1.600}V${H + 2}h${-(w - 1.600)}z" fill="${op || c ? '#2b3b69' : '#1c2745'}"/><path d="M${x} ${y}h${w - 1.600}v3.600h${-(w - 1.600)}z" fill="${last && c ? '#f2b8c6' : op || c ? '#6f83bd' : '#33415f'}"/><g ${mv}>${L.join('')}</g><text x="${x + w / 2 - 1}" y="${y + 18}" text-anchor="middle" class="g">${g.n}</text><text x="${x + w / 2 - 1}" y="${y + 35}" text-anchor="middle" class="n">${op || c ? c : '–'}</text></g>`;
  }).join('');
  const gone = o.gone ? `<g class="gone">${Array.from({ length: Math.min(30, o.gone) }, (_, k) => `<use href="#sl" x="${(x0 + 5 * w + 6 + (k % 6) * 7).toFixed(1)}" y="${(yT(5) - 8 - Math.floor(k / 6) * 8).toFixed(1)}" style="--k:${k}"/>`).join('')}</g>` : '';
  return `<div class="str ${o.c || ''}"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="学年ごとの生徒の数。${one.map(x => `${x[0]} ${x[1]}人`).join('、')}"><defs><linearGradient id="skb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#101a38"/><stop offset=".7" stop-color="#243460"/><stop offset="1" stop-color="#3a4a78"/></linearGradient><radialGradient id="glw"><stop offset="0" stop-color="#ffd987" stop-opacity=".85"/><stop offset=".45" stop-color="#ffc65a" stop-opacity=".25"/><stop offset="1" stop-color="#ffc65a" stop-opacity="0"/></radialGradient><g id="sl"><circle r="9" fill="url(#glw)"/><circle r="3.100" fill="#ffe3a0"/><circle r="1.300" cx="-.6" cy="-.7" fill="#fff"/></g><g id="sla"><circle r="12" fill="url(#glw)"/><circle r="3.800" fill="#ffb347"/><circle r="1.500" cx="-.7" cy="-.8" fill="#fff"/></g></defs><rect width="${W}" height="${H}" fill="url(#skb)"/>${s}${t}${G}${gone}</svg><span class="tot"><b>${N}</b>人</span></div>`;
}

/* 赤ペンのしるし。k: 2○ 1△ 0× 3花まる */
export const mark = (k, c = '') => `<svg class="mk k${k} ${c}" viewBox="0 0 60 60" aria-hidden="true"><path pathLength="1" d="${['M12 13C24 25 37 38 49 49M48 11C36 25 24 37 11 50', 'M31 9C22 24 13 38 8 48 24 50 41 50 54 47 47 34 39 21 29 8', 'M33 8C15 6 6 20 8 34c2 14 18 21 31 16 14-5 18-22 9-33C42 9 32 6 23 9', 'M31 31c-3-4 3-8 7-4 5 6-1 14-9 13-10-2-12-14-5-20 9-8 24-3 26 9 1 14-14 23-27 18M13 47c-9 0-11-10-4-13-7-5-3-15 5-14-1-9 10-13 15-6 5-8 16-5 16 4 8-2 13 7 7 13 6 5 2 14-6 13 0 9-11 12-16 5-5 8-17 6-17-2Z'][k]}" fill="none"/></svg>`;
/* 判定の字（A〜E）。赤い丸で囲む */
export const hanC = { A: 'ga', B: 'gb', C: 'gc', D: 'gd', E: 'ge' };
export const han = (g, c = '') => `<span class="han ${hanC[g] || 'gx'} ${c}">${g}</span>`;
export { rng };
