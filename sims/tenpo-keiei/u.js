// 小さな道具：数の書き方・似顔絵の割り当て・グラフ
import * as D from './data.js'; import * as G from './engine.js';
/* 行の折り目で割れないように、間に見えない印（U+2060）を入れる：「7万円」「10か月」。絵の中の字には入れない */
const UN = /\d(?:[万億]?(?:円|人|か月|か所|年|軒|位|番目|コマ|件|％|%|点|台|歳|社|校|つ|個|倍|日|分|回|週|月|杯|席|坪))+/g;
export const wj = h => String(h).replace(/>([^<]*\d[^<]*)</g, (t, x, i, a) => /<(text|tspan)[^>]*$/.test(a.slice(Math.max(0, i - 220), i)) ? t : t.replace(UN, m => [...m].join('\u2060')));
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export const n0 = n => Math.round(n).toLocaleString('ja-JP'), yen = n => (n < 0 ? '−' : '') + n0(Math.abs(n)) + '円', sgn = n => (n < 0 ? '−' : '+') + n0(Math.abs(n));
export const man = n => { const a = Math.abs(n), s = a >= 1e8 ? (Math.round(a / 1e6) / 100) + '億円' : a >= 1e6 ? n0(a / 1e4) + '万円' : a >= 1e4 ? (Math.round(a / 1e3) / 10) + '万円' : n0(a) + '円'; return (n < 0 ? '−' : '') + s; };
export const pct = x => Math.round(x * 100) + '%', last = S => S.hist[S.hist.length - 1], cl = G.clamp;
export const dateOf = m => `${G.year(m)}年${G.month(m)}月`;
export const PT = (k, c = '') => `<span class="pt ${c}" style="background-image:url(img/${k}.webp)"></span>`;
export const FACE = { sales: 'v1_0', sales2: 'v1_1', phone: 'v1_2', news: 'v1_3', hokenjo: 'v1_4', kouko: 'v1_5', customer: 'v2_0', student: 'v2_1', senpai: 'v2_2', ooya: 'v2_3', influ: 'v2_4', tv: 'v2_5', family: 'ow_5', nz0: 'nz_0', nz1: 'nz_1', nz2: 'nz_2', nz3: 'nz_3', nz4: 'nz_4', nz5: 'nz_5' };
export const ownerFace = S => { const l = last(S); return S.cash < 0 ? 'ow_3' : S.own.hp < 14 ? 'ow_4' : S.own.hp < 42 ? 'ow_2' : l && l.net > 150000 ? 'ow_1' : 'ow_0'; };
const F = 'さくら,みゆ,ゆい,ななみ,ことね,えみ,よしこ,ともこ'.split(','), N = 'れん,ひなた,あおい,まお,かずみ'.split(',');
export const staffFace = s => { const g = s.name.split(' ')[1], f = F.includes(g), n = N.includes(g), a = s.age; return 'st_' + (f ? (a < 34 ? 0 : a < 53 ? 5 : 7) : n ? (a < 30 ? 2 : a < 53 ? 4 : 6) : a < 23 ? 1 : a < 31 ? 3 : a < 46 ? 4 : 6); };
export const CH = { walk: '通りがかり', map: 'スマホの地図', seo: '検索', ai: 'AIのおすすめ', sns: 'SNS', buzz: 'SNSで広まった', ref: '知り合いの紹介', portal: 'グルメサイト', search: 'リスティング広告', meta: 'Instagram広告', lineads: 'LINE広告', gptads: 'ChatGPT広告', flyer: 'チラシ', event: '祭り・紹介・クーポン' };
export const MCH = { meo: ['map'], seo: ['seo'], llmo: ['ai'], sns: ['sns', 'buzz'], portal: ['portal'], search: ['search'], meta: ['meta'], lineads: ['lineads'], gptads: ['gptads'], flyer: ['flyer'] };
export const cash0 = S => D.WHO[S.cfg.who].own + S.cfg.loan - S.open.sum;

const nice = v => { const p = 10 ** Math.floor(Math.log10(v)), f = v / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; };
// 通帳の残りのグラフ：黒字の間は墨、0円を割ったら朱。このペースの先を点線で
export function cashChart(S, o = {}) {
  const W = o.w || 470, H = o.h || 178, L = 54, R = 74, T = 14, B = 24, all = [{ m: 0, c: cash0(S) }, ...S.hist.map(h => ({ m: h.m + 1, c: h.cash }))], P = o.all ? all : all.slice(-25), e = P[P.length - 1];
  let pj = null; if (!o.all && S.hist.length > 1) { const h = S.hist.slice(-3), n = h.reduce((a, b) => a + b.net + b.tax * .9, 0) / h.length, k = n < 0 && S.cash > 0 ? Math.min(14, -S.cash / n) : 6; pj = { m: e.m + k, c: e.c + n * k, z: n < 0 && S.cash > 0 && -S.cash / n <= 14 }; }
  const x0 = P[0].m, x1 = Math.max(x0 + 6, pj ? pj.m : e.m), lo = Math.min(0, ...P.map(p => p.c), pj ? pj.c : 0), hi = Math.max(1e6, ...P.map(p => p.c), pj ? pj.c : 0), st = nice((hi - lo) / 3), y0 = Math.floor(lo / st) * st, y1 = Math.ceil(hi / st) * st;
  const X = m => L + (m - x0) / (x1 - x0) * (W - L - R), Y = c => T + (y1 - c) / (y1 - y0) * (H - T - B), z = Y(0), d = P.map((p, i) => (i ? 'L' : 'M') + X(p.m).toFixed(1) + ' ' + Y(p.c).toFixed(1)).join(''), ar = d + `L${X(e.m)} ${z}L${X(x0)} ${z}Z`, id = 'c' + (o.all ? 'a' : 'n');
  let g = ''; for (let v = y0; v <= y1 + 1; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${Math.abs(v) < 1 ? '#1d1915' : '#dccdac'}" stroke-width="1"/><text x="${L - 7}" y="${Y(v) + 4}" text-anchor="end">${Math.abs(v) < 1 ? '0円' : n0(v / 1e4) + '万'}</text>`;
  const step = x1 - x0 > 60 ? 24 : x1 - x0 > 26 ? 12 : x1 - x0 > 16 ? 6 : 3; for (let m = Math.ceil(x0 / step) * step; m <= x1; m += step) if (X(m) < W - R + 2) { const q = Math.max(0, m - 1); g += `<text x="${X(m)}" y="${H - 6}" text-anchor="middle">${step >= 24 ? G.year(m) + '年' : G.month(q) === 1 || m === Math.ceil(x0 / step) * step ? `${String(G.year(q)).slice(2)}年${G.month(q)}月` : G.month(q) + '月'}</text>`; }
  const hv = P.map((p, i) => { const w = (W - L - R) / Math.max(6, x1 - x0); return `<g class="hv" data-tip="${p.m ? dateOf(p.m - 1) + 'の終わり' : '開店の日'}|${yen(p.c)}"><rect x="${X(p.m) - Math.max(w, 6) / 2}" y="${T}" width="${Math.max(w, 6)}" height="${H - T - B}" fill="transparent"/><line x1="${X(p.m)}" x2="${X(p.m)}" y1="${T}" y2="${H - B}" stroke="#6f6453"/><circle cx="${X(p.m)}" cy="${Y(p.c)}" r="4.5" fill="${p.c < 0 ? '#c5301d' : '#1d1915'}" stroke="#f3e8d3" stroke-width="2"/></g>`; }).join('');
  const ex = X(e.m) + (pj ? 0 : 8), eAbove = Y(e.c) - 9 < T + 6 ? 18 : -9;
  return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="通帳の残りの動き。いま${yen(S.cash)}"><defs><clipPath id="${id}u"><rect x="0" y="0" width="${W}" height="${z}"/></clipPath><clipPath id="${id}d"><rect x="0" y="${z}" width="${W}" height="${H - z}"/></clipPath></defs>${g}
<path d="${ar}" fill="#1d1915" opacity=".1" clip-path="url(#${id}u)"/><path d="${ar}" fill="#c5301d" opacity=".2" clip-path="url(#${id}d)"/><path d="${d}" fill="none" stroke="#1d1915" stroke-width="2" stroke-linejoin="round" clip-path="url(#${id}u)"/><path d="${d}" fill="none" stroke="#c5301d" stroke-width="2.4" stroke-linejoin="round" clip-path="url(#${id}d)"/>
${pj ? `<line x1="${X(e.m)}" y1="${Y(e.c)}" x2="${X(pj.m)}" y2="${Y(pj.c)}" stroke="#6f6453" stroke-width="1.5" stroke-dasharray="6 4"/>${pj.z ? `<circle cx="${X(pj.m)}" cy="${z}" r="5" fill="#c5301d" stroke="#f3e8d3" stroke-width="2"/><text class="k" x="${X(pj.m) + 9}" y="${z - 5}">${dateOf(e.m + Math.floor(-S.cash / ((pj.c - e.c) / (pj.m - e.m))))}</text><text x="${X(pj.m) + 9}" y="${z + 9}">に0円</text>` : ''}` : ''}
<circle cx="${X(e.m)}" cy="${Y(e.c)}" r="4.5" fill="${e.c < 0 ? '#c5301d' : '#1d1915'}" stroke="#f3e8d3" stroke-width="2"/><text class="k" x="${ex}" y="${Y(e.c) + eAbove}" text-anchor="${pj ? 'middle' : 'start'}">${man(e.c)}</text>${hv}</svg></div>`;
}
