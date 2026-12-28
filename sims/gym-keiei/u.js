// 小さな道具：数の書き方・LEDの数字・顔・グラフ（ランニングマシンの操作パネルと、記録カード）
import * as D from './data.js'; import * as G from './engine.js';
/* 行の折り目で割れないように、間に見えない印（U+2060）を入れる：「7万円」「10か月」「40キロ」。絵の中の字には入れない */
const UN = /\d+分の\d+|\d+万\d+千円|\d(?:[千万億]?(?:円|人|か月|か所|年|軒|位|番目|番|坪|キロ|週間|件|％|%|点|台|歳|社|つ|個|倍|日|分|回|週|月|字|本|枚|足|時))+/g;
const GL = /ましょう|でしょう|ふつう|はがき|ていこう|どっさり|たっぷり|もどる|もどり|もどっ|もどら|そろそろ|いちばん|しくみ|きれい|コンサルタント 長澤|となり|いそがし|はじめて|はじめの|とどか|まるごと|のこす|のこり|のこっ|つづく|つづけ|つづき|きんにく|ダンベル|バーベル|ロッカー|マシン|ひとり|みんな|からだ|ゆっくり|幽霊会員|うち[がはのもを]|やめたい|やめる人|おはよう|ありがとう|おたがい|お母さんたち|お客さん|(?:人|店|ジム|街)さがし|くるまで|くれる人|部屋|さがして|ふえる|へらす|のび[るてた]|のぼ[るりれっ]|くつひも|つなぎ|かかる|かかり/g;
export const wj = h => String(h).replace(/>([^<]{2,})</g, (t, x, i, a) => { const d = /[\d・]/.test(x), g = x.replace(GL, m => [...m].join('\u2060')); if ((!d && g === x) || /<(text|tspan)[^>]*$/.test(a.slice(Math.max(0, i - 220), i))) return t; return `>${d ? g.replace(UN, m => [...m].join('\u2060')).replace(/・(?!\u200b)/g, '・\u200b') : g}<`; });
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
/* 店の名前：言葉のとちゅうで折れないように、つなぐ（折れてよいのは、空きと、言葉の切れ目だけ） */
const NCUT = /(?=(?:フィットネス|スポーツクラブ|パーソナル|ピラティス|キックボクシング|トレーニング|体操教室|体操クラブ|ジム|スタジオ|クラブ)$)|(?<=24時間)/u;
export const jn = n => String(n).split(' ').map(w => w.split(NCUT).map(x => [...x].join('\u2060')).join('\u200b')).join(' '), rn = n => esc(jn(n)), sn = n => String(n);
/* 文の中に出てくる、まわりの店の名前をつなぐ */
export const jnS = (S, t) => S.rv.reduce((a, r) => a.includes(r.n) ? a.split(r.n).join(jn(r.n)) : a, String(t));
export const n0 = n => Math.round(n).toLocaleString('ja-JP'), yen = n => (n < 0 ? '−' : '') + n0(Math.abs(n)) + '円', sgn = n => (n < 0 ? '−' : '+') + n0(Math.abs(n));
export const man = n => { const a = Math.abs(n), s = a >= 1e8 ? (Math.round(a / 1e6) / 100) + '億円' : a >= 1e6 ? n0(a / 1e4) + '万円' : a >= 1e4 ? (Math.round(a / 1e3) / 10) + '万円' : n0(a) + '円'; return (n < 0 ? '−' : '') + s; };
export const pct = x => Math.round(x * 100) + '%', last = S => S.hist[S.hist.length - 1], cl = G.clamp;
export const dateOf = m => `${G.year(m)}年${G.month(m)}月`, ymN = m => m <= 0 ? '今月から' : m >= 12 ? `${Math.floor(m / 12)}年${m % 12 ? m % 12 + 'か月' : ''}` : `${m}か月`;
export const short = n => n.replace(/^(.+?)市(.+区)$/, '$1$2'), sei = n => String(n).split(' ')[0];
/* 会員番号：0107 */
export const noOf = n => String(n).padStart(4, '0');
/* LEDの数字（7本線）。ついていない線も、うすく見える。s＝字（0〜9 , . − 空き）、c＝色の名前（g ライム／r 赤／b 幽霊の水色／w 白） */
const SEG7 = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg', '−': 'g', ' ': '' };
const PTH = { a: 'M5 2h14l-3 4H8z', b: 'M20 3v14l-2 2-2-3V7z', c: 'M20 21v14l-4-4v-9l2-3z', d: 'M5 36h14l-3-4H8z', e: 'M4 21l2-2 2 3v9l-4 4z', f: 'M4 3l4 4v9l-2 3-2-2z', g: 'M7 17h10l2 2-2 2H7l-2-2z' };
const digit = (ch, x) => `<g transform="translate(${x} 0)">${Object.entries(PTH).map(([k, d]) => `<path d="${d}" class="${(SEG7[ch] ?? '').includes(k) ? 'on' : 'of'}"/>`).join('')}</g>`;
export const led = (s, c = 'g', w = 0) => { const t = String(s).replace(/-/g, '−').padStart(w, ' '); let x = 0, h = ''; for (const ch of t) { if (ch === '.' || ch === ',') { h += ch === '.' ? `<circle cx="${x - .5}" cy="35" r="2.2" class="on"/>` : `<path d="M${x - 2} 33h4l-3 6z" class="on"/>`; x += 3; } else { h += digit(ch, x); x += 25; } } return `<svg class="led l_${c}" viewBox="-1 0 ${x + 1} 40" style="--n:${(x / 25).toFixed(2)}" aria-hidden="true">${h}</svg>`; };
/* 金額をLEDで：単位は、小さな字でうしろに。読み上げは、ふつうの字で */
export const ledYen = (n, c) => { const a = Math.abs(n), big = a >= 1e8, t = big ? (Math.round(a / 1e6) / 100).toFixed(2) : a >= 1e4 ? n0(Math.round(a / 1e4)) : n0(a), u = big ? '億円' : a >= 1e4 ? '万円' : '円'; return `<span class="ln" role="img" aria-label="${yen(n)}">${led((n < 0 ? '−' : '') + t, c || (n < 0 ? 'r' : 'g'))}<small>${u}</small></span>`; };
export const ledN = (n, u = '人', c = 'g') => `<span class="ln" role="img" aria-label="${n0(n)}${u}">${led(n0(n), c)}<small>${u}</small></span>`;
/* 部品：えらぶ所・節・小さなタブ・メーター */
export const seg = (items, cur, a, c = '') => `<div class="seg ${c}">${items.map(([k, t, s, dis]) => `<button data-a="${a}|${k}" aria-pressed="${String(k) === String(cur)}"${dis ? ' disabled' : ''}>${t}${s ? `<small>${s}</small>` : ''}</button>`).join('')}</div>`;
export const h2 = (t, s = '') => `<h2><span>${t}</span>${s ? `<small>${s}</small>` : ''}</h2>`;
export const h3 = (t, s = '') => `<h3><span>${t}</span>${s ? `<small>${s}</small>` : ''}</h3>`;
/* 記録カードの1節：上に太い見出し（黒い帯の札）、右に小さな字 */
export const sec = (t, body, c = '', id = '', s = '') => `<section class="sc ${c}"${id ? ` id="${id}"` : ''}><h2><span>${t}</span>${s ? `<small>${s}</small>` : ''}</h2><div class="in">${body}</div></section>`;
export const opt = (L, c = '') => `<div class="opt ${c}">${L.map(o => `<button data-a="${o.a}" aria-pressed="${!!o.on}"${o.dis ? ' disabled' : ''}>${o.im ? PT(o.im) : ''}${o.m ? `<span class="m${o.mc ? ' ' + o.mc : ''}">${o.m}</span>` : ''}<b>${o.t}</b>${o.d ? `<small>${o.d}</small>` : ''}${o.x || ''}</button>`).join('')}</div>`;
export const subs = (a, cur, L) => `<div class="subs" role="tablist">${L.map(([k, t, n]) => `<button role="tab" data-a="${a}|${k}" aria-selected="${k === cur}">${t}${n ? `<em>${n}</em>` : ''}</button>`).join('')}</div>`;
export const bar = (l, v, c = '') => `<span class="mt ${c}">${l}<b>${Math.round(v)}</b><i style="--w:${cl(v, 0, 100)}%"></i></span>`;
export const src = (k, t = '実データ') => `<button class="src" data-a="src|${k}" aria-label="出どころを見る">${t}</button>`;
export const stp = (v, a, d) => `<span class="stp"><button data-a="${a}|${-d}" aria-label="へらす">−</button><b>${v}</b><button data-a="${a}|${d}" aria-label="ふやす">＋</button></span>`;
export const prefOf = (C, row) => C.pref[+row[0].slice(0, 2) - 1];
/* 会員の4つの姿の、小さなしるし（丸の中の形も変えて、色だけに頼らない） */
export const STN = { reg: '通っている人', far: '足が遠のいた人', ghost: '来ていない人', pz: 'お休み中の人' };
export const stM = (k, t = '') => `<span class="stm s_${k}"><i aria-hidden="true"></i>${t || STN[k]}</span>`;
/* 顔 */
const ic = p => `<svg viewBox="0 0 96 96" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">${p}</g></svg>`;
export const ICON = {
  tel: ic('<path d="M22 40c0-14 52-14 52 0l-4 9H58l-3-9H41l-3 9H26z"/><path d="M34 50h28l12 26H22z"/><circle cx="48" cy="62" r="7"/>'),
  mail: ic('<path d="M12 26h72v46H12z"/><path d="m12 28 36 26 36-26M12 70l25-23M84 70 59 47"/>'),
  paper: ic('<path d="M22 12h38l16 16v56H22z"/><path d="M60 12v16h16M32 42h32M32 54h32M32 66h20"/>'),
  star: ic('<path d="m48 14 10 22 24 3-18 16 5 24-21-12-21 12 5-24-18-16 24-3z"/>'),
  card: ic('<path d="M12 26h72v46H12z"/><path d="M12 40h72M22 58h20"/>'),
  bell: ic('<path d="M36 40a14 14 0 0 1 24 0"/><path d="M34 40h28l6 36H28z"/>'),
};
export const PT = (k, c = '') => k.startsWith('ic_') ? `<span class="pt ic ${c}">${ICON[k.slice(3)] || ICON.bell}</span>` : `<span class="pt ${c}${k.endsWith('~') ? ' mr' : ''}" style="background-image:url(img/${k.replace('~', '')}.webp)"></span>`;
/* あなた：0おだやか 1大きく笑う 2つかれ 3通帳を見て青ざめる 4倒れそう 5泣きそうなほど、うれしい */
export const OW = { ten: 'oa', sen: 'ob', kai: 'oc' };
export const ownerFace = (S, i) => { const l = last(S), k = i ?? (S.cash < 0 ? 3 : S.own.hp < 14 ? 4 : S.own.hp < 42 ? 2 : l && l.net > 300000 ? 1 : 0); return `${OW[S.cfg.who]}_${k}`; };
export const owFace = (who, i = 0) => `${OW[who]}_${i}`;
/* 働く人：先生 st_0〜7／受付 su_0〜7。まわりの店 ri_0〜7 */
export const staffFace = s => G.faceRef(s);
const RI = { h24: 0, conv: 1, big: 2, pers: 3, pila: 4, onna: 5, kids: 6, kick: 7 };
export const rivalFace = (r, S) => { if (r.k === 'ex') { const d = S?.deshi?.find(d => d.id === r.ex); return d ? G.faceRef({ role: 'sen', face: d.face }) : 'pb_3'; } return r.k === 'city' ? 'pb_1' : 'ri_' + (RI[r.k] ?? 3); };
/* 出来事の、相手の名前と顔 */
const EV = {
  gonda: ['権田さん', 'jo_0'], sannin: ['朝の3人組', 'jo_1'], fuji: ['フジさん', 'jo_2'], hayakawa: ['早川さん', 'jo_3'], okawara: ['大河原さん', 'jo_4'], noguchi: ['野口さん', 'jo_5'], manabe: ['真鍋さん', 'jo_6'], chain: ['前の会社の人', 'jo_7'], hon: ['前の会社の 黒川さん', 'jo_7'],
  michi: ['みちさん', 'mi_2'], haru1: ['みちさんと、はるちゃん', 'mi_0'], haru2: ['はるちゃん', 'mi_1'], haru3: ['みちさんと、はるちゃん', 'mi_5'],
  oya: ['大家さん', 'pa_0'], bank: ['銀行の人', 'pa_1'], kaicho: ['商店街の会長さん', 'pa_2'], shacho: ['町工場の社長さん', 'pa_3'], shobo: ['消防の人', 'pa_4'], shita: ['下の階の人', 'pa_5'], lease: ['リース会社の人', 'pa_6'],
  sales: ['営業の人', 'pb_0'], city: ['市役所の人', 'pb_1'], oyako: ['親子の会員さん', 'pb_2'], deshi: ['独立する先生', 'pb_3'], modori: ['もどってきた人', 'pb_4'], amb: ['救急の人', 'pb_7'],
  tel: ['電話', 'ma_0'], mail: ['手紙', 'ma_1'], paper: ['お知らせ', 'ma_2'], star: ['口コミ', 'ma_3'], card: ['お知らせ', 'ma_4'], tv: ['テレビ', 'ma_5'], post: ['はがき', 'ma_6'], box: ['受付のうら', 'ma_7'], camera: ['撮影の日', 'ma_8'], home: ['家', 'ma_9'], snow: ['雪の日', 'ma_10'], sun: ['暑い日', 'ma_11'],
  typhoon: ['台風', 'mb_0'], quake: ['地震', 'mb_1'], imo: ['受付', 'mb_2'], tsubame: ['入口', 'mb_3'], mikoshi: ['お祭り', 'mb_4'], kagi: ['入口のカギ', 'mb_5'], machine: ['マシン', 'mb_6'], bench: ['ジムの床', 'mb_7'], shower: ['シャワー', 'mb_8'], aircon: ['エアコン', 'mb_9'], aed: ['壁の箱', 'mb_10'], music: ['音楽', 'mb_11'],
  protein: ['受付のたな', 'mc_0'], hako: ['忘れ物の箱', 'mc_1'], tanabata: ['七夕', 'mc_2'], kane: ['受付の鐘', 'mc_3'], phone: ['スマホの画面', 'mc_4'], retsu: ['店の前', 'mc_5'], uke: ['受付', 'mc_6'], yurei: ['来ていない会員', 'mc_11'],
};
for (let i = 0; i < 6; i++) EV['nz' + i] = ['コンサルタント 長澤', 'nz_' + i];
export const whoOf = (S, e, E) => typeof E.who === 'function' ? E.who(S, e) : E.who;
export const evFace = (S, e, E) => {
  const w = whoOf(S, e, E); if (w === 'me') return ownerFace(S);
  if (w === 'st') { const s = S.staff.find(s => s.id === e.s) || (e.role ? { role: e.role, face: e.face } : null) || S.staff[0]; return s ? staffFace(s) : ownerFace(S, 2); }
  if (w === 'deshi') { const d = S.deshi.find(d => d.id === e.d); if (d) return staffFace({ role: 'sen', face: d.face }); }
  return EV[w]?.[1] || 'ic_bell';
};
export const evName = (S, e, E) => { const w = whoOf(S, e, E); if (w === 'me') return 'あなた'; const n = e.nm || S.staff.find(s => s.id === e.s)?.name; return n && /^(st|deshi)$/.test(w) ? sei(n) + 'さん' : e.shop && w === 'sales' ? e.shop : EV[w]?.[0] || (w === 'st' ? '働く人' : ''); };
/* 見つけてもらう道（入会のきっかけ）の色。図の検査（dataviz の道具）を通した6色＋灰にまとめる */
export const CHG = { map: 'net', seo: 'net', ai: 'ai', sns: 'sns', ads: 'ads', port: 'ads', word: 'word', kan: 'kan', chira: 'kan', hojin: 'hojin', back: 'back' };
export const CHN2 = { word: '紹介', net: '地図と検索', ai: 'AI', sns: 'SNS', ads: 'ネット広告', kan: '看板とチラシ', hojin: '会社と市', back: 'もどってきた' };
export const debtOf = S => [S.loan, ...S.loans].reduce((a, l) => a + Math.max(0, l?.b || 0), 0) - Math.min(0, S.cash);
export const moodOf = v => { const i = D.MOOD.findIndex(x => v >= x[0]); return [i, D.MOOD[i][1]]; };
export const NAVY = '#2b4f86', RED = '#d7263d', PAPER = '#f4f5f1', INK = '#17191c', LIME = '#c6f135', GHOST = '#bfeee6', GRID = '#d3d6d2';

const nice = v => { const p = 10 ** Math.floor(Math.log10(v)), f = v / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; };
/* 通帳の残りのグラフ。0円を割ったら赤。このペースの先は点線（先の見こみは、直近3か月の「net＋ct−vatP」の平均） */
export function cashChart(S, o = {}) {
  const W = o.w || (globalThis.innerWidth < 900 ? 340 : 470), H = o.h || 184, L = 56, R = 76, T = 16, B = 25, K = NAVY, RD = RED, all = [{ m: 0, c: S.cash0 }, ...S.hist.map(h => ({ m: h.m + 1, c: h.cash }))], P = o.all ? all : all.slice(-25), e = P[P.length - 1]; if (!S.over && all.length > 1) e.c = S.cash;
  let pj = null; if (!o.all && S.hist.length > 1) { const h = S.hist.slice(-3), n = h.reduce((a, b) => a + b.net + (b.ct || 0) - (b.vatP || 0), 0) / h.length, k = n < 0 && S.cash > 0 ? Math.min(16, -S.cash / n) : 6; pj = { m: e.m + k, c: e.c + n * k, z: n < 0 && S.cash > 0 && -S.cash / n <= 16 }; }
  const x0 = P[0].m, x1 = Math.max(x0 + 6, pj ? pj.m : e.m), lo = Math.min(0, ...P.map(p => p.c), pj ? pj.c : 0), hi = Math.max(1e6, ...P.map(p => p.c), pj ? pj.c : 0), st = nice((hi - lo) / 3), y0 = Math.floor(lo / st) * st, y1 = Math.ceil(hi / st) * st;
  const X = m => L + (m - x0) / (x1 - x0) * (W - L - R), Y = c => T + (y1 - c) / (y1 - y0) * (H - T - B), z = Y(0), d = P.map((p, i) => (i ? 'L' : 'M') + X(p.m).toFixed(1) + ' ' + Y(p.c).toFixed(1)).join(''), ar = d + `L${X(e.m)} ${z}L${X(x0)} ${z}Z`, id = 'c' + (o.all ? 'a' : 'n');
  let g = '';
  for (let v = y0; v <= y1 + 1; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${Math.abs(v) < 1 ? INK : GRID}" stroke-width="1"/><text x="${L - 7}" y="${Y(v) + 4}" text-anchor="end">${Math.abs(v) < 1 ? '0円' : Math.abs(v) >= 1e8 ? +(v / 1e8).toFixed(1) + '億' : n0(v / 1e4) + '万'}</text>`;
  const step = x1 - x0 > 60 ? (W < 400 ? 48 : 24) : x1 - x0 > 26 ? 12 : x1 - x0 > 16 ? 6 : 3; let py = 0; for (let m = Math.ceil(x0 / step) * step; m <= x1; m += step) if (X(m) < W - R + 2) { const q = Math.max(0, m - 1), ny = G.year(q) !== py; py = G.year(q); g += `<text x="${X(m)}" y="${H - 6}" text-anchor="middle">${step >= 24 ? G.year(m) + '年' : ny ? `${String(G.year(q)).slice(2)}年${G.month(q)}月` : G.month(q) + '月'}</text>`; }
  const hv = P.map(p => { const w = (W - L - R) / Math.max(6, x1 - x0); return `<g class="hv" data-tip="${p.m ? dateOf(p.m - 1) + 'の終わり' : '引きついだ日'}|${yen(p.c)}"><rect x="${X(p.m) - Math.max(w, 6) / 2}" y="${T}" width="${Math.max(w, 6)}" height="${H - T - B}" fill="transparent"/><line x1="${X(p.m)}" x2="${X(p.m)}" y1="${T}" y2="${H - B}" stroke="#8d9196"/><circle cx="${X(p.m)}" cy="${Y(p.c)}" r="4.5" fill="${p.c < 0 ? RD : K}" stroke="${PAPER}" stroke-width="2"/></g>`; }).join('');
  const ex = X(e.m) + (pj ? 0 : 8), up = Y(e.c) - 9 < T + 6 ? 18 : -9;
  return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="通帳の残りの動き。いま${yen(S.cash)}"><defs><clipPath id="${id}u"><rect x="0" y="0" width="${W}" height="${z}"/></clipPath><clipPath id="${id}d"><rect x="0" y="${z}" width="${W}" height="${H - z}"/></clipPath></defs>${g}
<path d="${ar}" fill="${K}" opacity=".12" clip-path="url(#${id}u)"/><path d="${ar}" fill="${RD}" opacity=".18" clip-path="url(#${id}d)"/><path d="${d}" fill="none" stroke="${K}" stroke-width="2.2" stroke-linejoin="round" clip-path="url(#${id}u)"/><path d="${d}" fill="none" stroke="${RD}" stroke-width="2.4" stroke-linejoin="round" clip-path="url(#${id}d)"/>
${pj ? `<line x1="${X(e.m)}" y1="${Y(e.c)}" x2="${X(pj.m)}" y2="${Y(pj.c)}" stroke="#6c7176" stroke-width="1.5" stroke-dasharray="6 4"/>${pj.z ? `<circle cx="${X(pj.m)}" cy="${z}" r="5" fill="${RD}" stroke="${PAPER}" stroke-width="2"/><text class="k" x="${X(pj.m) + 9}" y="${z - 5}">${dateOf(e.m + Math.floor(-S.cash / ((pj.c - e.c) / (pj.m - e.m))))}</text><text x="${X(pj.m) + 9}" y="${z + 9}">に0円</text>` : ''}` : ''}
<circle cx="${X(e.m)}" cy="${Y(e.c)}" r="4.5" fill="${e.c < 0 ? RD : K}" stroke="${PAPER}" stroke-width="2"/><text class="k" x="${ex}" y="${Y(e.c) + up}" text-anchor="${pj ? 'middle' : 'start'}">${man(e.c)}</text>${hv}</svg></div>`;
}
/* 棒グラフ（12か月など）。b＝棒、l＝線（同じ単位のものだけ） */
export function yearBars(rows, o = {}) {
  const W = o.w || (globalThis.innerWidth < 900 ? 360 : 470), H = o.h || 150, L = o.L ?? 44, R = 8, T = 18, B = 24, hi = Math.max(1e-6, ...rows.flatMap(r => [r.b, r.l || 0])) * 1.06, st = nice(hi / 3), y1 = Math.ceil(hi / st) * st, w = (W - L - R) / rows.length, Y = v => T + (1 - v / y1) * (H - T - B), f = o.f || (v => n0(v)); let g = '';
  for (let v = 0; v <= y1 + 1e-9; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v ? GRID : INK}"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end">${f(v)}</text>`;
  const bw = Math.min(24, w - 6); return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.t || '')}">${g}${rows.map((r, i) => { const x = L + w * i + w / 2, h = Math.max(0, Y(0) - Y(r.b)); return `<g data-tip="${esc(r.tip || r.n)}|${esc(r.v ?? f(r.b))}"><rect x="${L + w * i}" y="${T}" width="${w}" height="${H - T - B}" fill="transparent"/><path d="M${x - bw / 2} ${Y(0)}v${-Math.max(0, h - 4)}q0-4 4-4h${bw - 8}q4 0 4 4v${Math.max(0, h - 4)}z" fill="${r.c || NAVY}" opacity="${r.dim ? .45 : 1}"/><text x="${x}" y="${H - 7}" text-anchor="middle" class="${r.on ? 'k' : ''}">${r.n}</text></g>`; }).join('')}${rows.some(r => r.l != null) ? `<path d="${rows.map((r, i) => (i ? 'L' : 'M') + (L + w * i + w / 2).toFixed(1) + ' ' + Y(r.l).toFixed(1)).join('')}" fill="none" stroke="${RED}" stroke-width="2" stroke-linejoin="round"/>${rows.map((r, i) => `<circle cx="${L + w * i + w / 2}" cy="${Y(r.l)}" r="3.6" fill="${RED}" stroke="${PAPER}" stroke-width="1.6"/>`).join('')}` : ''}</svg></div>`;
}
/* 小さな折れ線 */
export const spark = (v, o = {}) => { const W = 92, H = 26, a = v.slice(-24), lo = Math.min(...a), hi = Math.max(...a, lo + 1e-6), X = i => 3 + i / Math.max(1, a.length - 1) * (W - 6), Y = x => H - 4 - (x - lo) / (hi - lo) * (H - 8); return a.length < 2 ? '' : `<svg class="spk" viewBox="0 0 ${W} ${H}" aria-hidden="true"><path d="${a.map((x, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(x).toFixed(1)).join('')}" fill="none" stroke="${o.c || NAVY}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${X(a.length - 1)}" cy="${Y(a[a.length - 1])}" r="3" fill="${o.c || NAVY}"/></svg>`; };
