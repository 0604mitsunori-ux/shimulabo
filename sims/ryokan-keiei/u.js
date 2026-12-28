// 小さな道具：数の書き方・顔・グラフ（宿帳の絵）
import * as D from './data.js'; import * as G from './engine.js';
/* 行の折り目で割れないように、間に見えない印（U+2060）を入れる：「7万円」「10か月」「中3」。絵の中の字には入れない */
const UN = /\d+分の\d+|\d+万\d+千円|\d(?:[千万億]?(?:円|人|か月|か所|年|軒|位|番目|部屋|室|泊|組|夜|件|％|%|点|台|歳|社|つ|個|倍|日|分|回|週|月|字))+/g;
const GL = /ましょう|でしょう|ふつう|はがき|おみやげ|おとうと|ていこう|どっさり|たっぷり|まんじゅう|ゆうやけ|もどる|もどり|そろそろ|ひとり旅|もどっ|働く人|はなちゃん|はなさん|じゃあ|浴そう|おはよう|中小企業|いちばん|しくみ|きれい|コンサルタント 長澤|となり|いそがし|いびき|のぼら|のぼり|はやさ|かくす|にくそう|やめたそう|うち[がはのもを]|とどか|まるごと|のこす|のこり|のこっ/g;
export const wj = h => String(h).replace(/>([^<]{2,})</g, (t, x, i, a) => { const d = /[\d・屋]/.test(x), g = x.replace(GL, m => [...m].join('\u2060')); if ((!d && g === x) || /<(text|tspan)[^>]*$/.test(a.slice(Math.max(0, i - 220), i))) return t; return `>${d ? g.replace(UN, m => [...m].join('\u2060')).replace(/・(?!\u200b)/g, '・\u200b').replace(/部屋/g, '部\u2060屋') : g}<`; });
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
/* 宿の名前：言葉のとちゅうで折れないように、つなぐ（折れてよいのは、空きと、言葉の切れ目だけ） */
const NCUT = new RegExp(`(?<=値段の|の庭 |大(?=(?:${D.RB.join('|')})))|(?=ホテル$|バックパック|一軒貸し|の一軒家)`, 'u');
export const jn = n => String(n).split(' ').map(w => w.split(NCUT).map(x => [...x].join('\u2060')).join('\u200b')).join(' '), rn = n => esc(jn(n)), sn = n => String(n).replace(/^ずっとおなじ値段の/, '');
/* 文の中に出てくる、まわりの宿の名前をつなぐ */
export const jnS = (S, t) => S.rv.reduce((a, r) => a.includes(r.n) ? a.split(r.n).join(jn(r.n)) : a, String(t));
export const n0 = n => Math.round(n).toLocaleString('ja-JP'), yen = n => (n < 0 ? '−' : '') + n0(Math.abs(n)) + '円', sgn = n => (n < 0 ? '−' : '+') + n0(Math.abs(n));
export const man = n => { const a = Math.abs(n), s = a >= 1e8 ? (Math.round(a / 1e6) / 100) + '億円' : a >= 1e6 ? n0(a / 1e4) + '万円' : a >= 1e4 ? (Math.round(a / 1e3) / 10) + '万円' : n0(a) + '円'; return (n < 0 ? '−' : '') + s; };
export const pct = x => Math.round(x * 100) + '%', last = S => S.hist[S.hist.length - 1], cl = G.clamp;
export const dateOf = m => `${G.year(m)}年${G.month(m)}月`, ymN = m => m <= 0 ? '今月から' : m >= 12 ? `${Math.floor(m / 12)}年${m % 12 ? m % 12 + 'か月' : ''}` : `${m}か月`;
export const short = n => n.replace(/^(.+?)市(.+区)$/, '$1$2'), sei = n => String(n).split(' ')[0];
export const seg = (items, cur, a, c = '') => `<div class="seg ${c}">${items.map(([k, t, s, dis]) => `<button data-a="${a}|${k}" aria-pressed="${String(k) === String(cur)}"${dis ? ' disabled' : ''}>${t}${s ? `<small>${s}</small>` : ''}</button>`).join('')}</div>`;
export const h2 = (t, s = '') => `<h2><span>${t}</span>${s ? `<small>${s}</small>` : ''}</h2>`;
/* 章の小さな見出しと、宿帳の中の小さな帯（障子の札） */
export const h3 = (t, s = '') => `<h3><span>${t}</span>${s ? `<small>${s}</small>` : ''}</h3>`;
/* 宿帳の1節：左に縦書きの見出し、右に中身 */
export const sec = (t, body, c = '', id = '') => `<section class="sc ${c}"${id ? ` id="${id}"` : ''}><h2><span>${String(t).replace(/\d+/g, m => `<i class="tcy">${m}</i>`)}</span></h2><div class="in">${body}</div></section>`;
export const opt = (L, c = '') => `<div class="opt ${c}">${L.map(o => `<button data-a="${o.a}" aria-pressed="${!!o.on}"${o.dis ? ' disabled' : ''}>${o.im ? PT(o.im) : ''}${o.m ? `<span class="m${o.mc ? ' ' + o.mc : ''}">${o.m}</span>` : ''}<b>${o.t}</b>${o.d ? `<small>${o.d}</small>` : ''}${o.x || ''}</button>`).join('')}</div>`;
export const subs = (a, cur, L) => `<div class="subs" role="tablist">${L.map(([k, t, n]) => `<button role="tab" data-a="${a}|${k}" aria-selected="${k === cur}">${t}${n ? `<em>${n}</em>` : ''}</button>`).join('')}</div>`;
export const bar = (l, v, c = '') => `<span class="mt ${c}">${l}<b>${Math.round(v)}</b><i style="--w:${cl(v, 0, 100)}%"></i></span>`;
export const src = (k, t = '実データ') => `<button class="src" data-a="src|${k}" aria-label="出どころを見る">${t}</button>`;
export const stp = (v, a, d) => `<span class="stp"><button data-a="${a}|${-d}" aria-label="へらす">−</button><b>${v}</b><button data-a="${a}|${d}" aria-label="ふやす">＋</button></span>`;
export const prefOf = (C, row) => C.pref[+row[0].slice(0, 2) - 1];
/* 顔 */
const ic = p => `<svg viewBox="0 0 96 96" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">${p}</g></svg>`;
export const ICON = {
  phone: ic('<path d="M22 40c0-14 52-14 52 0l-4 9H58l-3-9H41l-3 9H26z"/><path d="M34 50h28l12 26H22z"/><circle cx="48" cy="62" r="7"/><path d="M12 28c4-8 10-13 18-16M84 28c-4-8-10-13-18-16"/>'),
  mail: ic('<path d="M12 26h72v46H12z"/><path d="m12 28 36 26 36-26M12 70l25-23M84 70 59 47"/>'),
  news: ic('<path d="M14 18h56v58a8 8 0 0 1-8 8H22a8 8 0 0 1-8-8z"/><path d="M70 36h12v40a8 8 0 0 1-8 8H62"/><path d="M24 30h36M24 42h15v14H24zM48 42h12M48 50h12M24 66h36M24 74h24"/>'),
  star: ic('<path d="m48 14 10 22 24 3-18 16 5 24-21-12-21 12 5-24-18-16 24-3z"/>'),
  sky: ic('<path d="M26 58a14 14 0 0 1 2-28 20 20 0 0 1 38-2 15 15 0 0 1 2 30z"/><path d="m34 68-6 14M50 68l-6 14M66 68l-6 14"/>'),
  dog: ic('<path d="M31 31c4-9 10-13 17-13s13 4 17 13c4 10 5 21 2 32-3 10-10 16-19 16s-16-6-19-16c-3-11-2-22 2-32z"/><path d="M32 29c-9-5-17-1-19 8-2 9-1 20 4 25 6 3 11-4 12-13M64 29c9-5 17-1 19 8 2 9 1 20-4 25-6 3-11-4-12-13"/><path d="M42 56h12l-6 7zM48 63v4M48 67c-3 5-8 5-10 2M48 67c3 5 8 5 10 2"/><circle cx="39" cy="45" r="1.8"/><circle cx="57" cy="45" r="1.8"/>'),
  lamp: ic('<path d="M30 24h36l5 48H25z"/><path d="M36 24l4-10h16l4 10M22 72h52v8H22zM36 38h24M34 54h28"/>'),
};
export const PT = (k, c = '') => k.startsWith('ic_') ? `<span class="pt ic ${c}">${ICON[k.slice(3)]}</span>` : `<span class="pt ${c}${k.endsWith('~') ? ' mr' : ''}" style="background-image:url(img/${k.replace('~', '')}.webp)"></span>`;
/* あなた：0おだやか 1大きく笑う 2つかれ 3通帳を見て青ざめる 4倒れそう 5泣きそうなほど、うれしい */
export const OW = { ko: 'oa', ban: 'ob', kau: 'oc' };
export const ownerFace = (S, i) => { const l = last(S), k = i ?? (S.cash < 0 ? 3 : S.own.hp < 14 ? 4 : S.own.hp < 42 ? 2 : l && l.oper - l.prin - l.live > 300000 ? 1 : 0); return `${OW[S.cfg.who]}_${k}`; };
export const owFace = (who, i = 0) => `${OW[who]}_${i}`;
export const staffFace = s => G.faceRef(s);
const RI = { big: 0, chain: 1, lux: 2, old: 3, min: 4, gai: 5, biz: 6, minp: 4 };
export const rivalFace = (r, S) => { if (r.k === 'ex') { const d = S?.deshi.find(d => d.id === r.ex); if (d) return G.faceRef({ role: 'ita', face: d.face }); } return r.st === 'closed' ? 'ri_7' : 'ri_' + (RI[r.k] ?? 3); };
export const WHOIS = { me: 'あなた', oya: '先代の父', okami: '大女将の母', noren: 'のれんをおろした主人', otaman: '予約サイトの担当の人', saisei: '立て直しの専門家', tonari: 'となりの宿の主人', gov: '役場の人', kumiai: '組合の人', gensen: '源泉を守る人', kisha: '記者', sales: '営業の人', sales2: '営業の人', hotel: '大きなホテルの人', fufu: 'ご夫婦のお客さん', kazoku: 'ご家族のお客さん', nen: '年配のご夫婦', hitori: 'ひとり旅の人', gai: '海外から来た人', guide: '海外から来た人', danju: '団体の幹事さん', joren: '常連さん', akachan: '赤ちゃんづれのご家族', sakana: '魚屋さん', neko: '看板ねこ', noise: 'お知らせ', news: 'お知らせ', tel: '電話', phone: 'スマホの画面', mail: '手紙', setsubi: '設備屋さん', shoubou: '消防の人', zeirishi: '税理士さん', bank: '銀行の人', ryosha: '旅行会社の人', deshi: 'もと板長', staff: '働く人', chain: 'チェーンの宿の人', lux: '高級な宿の人', shinise: '老舗のおかみ', minpaku: '一棟貸しの人', guest: 'ゲストハウスの人', bizh: 'ビジネスホテルの人' };
for (let i = 1; i < 7; i++) WHOIS['matsu' + i] = '松の間の、水野さん'; for (let i = 0; i < 6; i++) WHOIS['nz' + i] = 'コンサルタント 長澤';
const WF = { oya: 'pb_0', okami: 'pb_1', noren: 'ri_7', otaman: 'pa_2', saisei: 'pa_6', tonari: 'pa_5', gov: 'pa_7', kumiai: 'pb_7', gensen: 'pb_7', kisha: 'pb_6', sales: 'pa_2', sales2: 'pb_5', hotel: 'ri_0', fufu: 'ga_0', kazoku: 'ga_1', nen: 'ga_2', hitori: 'ga_3', gai: 'ga_4', guide: 'ga_4', danju: 'ga_5', joren: 'ga_6', akachan: 'ga_7', sakana: 'pc_0', neko: 'ma_4', noise: 'ma_5', news: 'ma_2', tel: 'ma_0', phone: 'ma_1', mail: 'ma_3', setsubi: 'pb_4', shoubou: 'pa_4', zeirishi: 'pa_1', bank: 'pa_0', ryosha: 'pa_3', chain: 'ri_1', lux: 'ri_2', shinise: 'ri_3', minpaku: 'ri_4', guest: 'ri_5', bizh: 'ri_6' };
for (let i = 1; i < 7; i++) WF['matsu' + i] = 'mt_' + (i - 1); for (let i = 0; i < 6; i++) WF['nz' + i] = 'nz_' + i;
/* 出来事ごとの、決まった顔（EF）と、そばに置く物の絵（EP） */
const EF = { otouto: ['pc_4', '弟'], sakka: ['pc_5', 'ひとり旅の人'], sakka2: ['pc_5', '小説家の先生'], shokuba: ['pc_6', '中学生'], matsuri: ['pc_7', '街の人'], influ: ['pc_2', '旅の動画の人'], donaru: ['pc_3', 'お客さん'], ginkou: ['pc_1', '銀行の、新しい担当の人'], amamori: ['ma_7'], futon: ['mb_7'], yukioroshi: ['mb_0'], taifu: ['mb_2'], teiden: ['mb_3'], kagi: ['mb_6'], inutel: ['mc_1'], hanabi: ['mc_3'], kouyou: ['mc_5'] };
const EP = { kani: 'mb_1', kome: 'mb_4', ooyuki: 'mb_0', boiler: 'ma_6', matsuri: 'mb_5', tsugi: 'mb_6', hagaki: 'ma_3', shouji: 'mb_7', yumeguri: 'mc_6', kyuuyu: 'ma_6', kakejiku: 'mc_0', robo: 'mc_2', kuma: 'mc_4', ireru: 'mc_7' };
const OE = { welcome: 0, mansitsu: 1, tsugi: 5, kaoiro: 0, ichigatsu: 0, shigatsu: 0, oomisoka: 0, noshow: 3, naishi: 3, wagayado: 0, otouto: 2 };
export const whoOf = (S, e, E) => typeof E.who === 'function' ? E.who(S, e) : E.who;
export const evFace = (S, e, E) => {
  const w = whoOf(S, e, E); if (EF[e.id]) return EF[e.id][0]; if (w === 'me') return ownerFace(S, OE[e.id] ?? 0);
  if (w === 'staff') { const s = S.staff.find(s => s.id === e.s) || (e.role ? { role: e.role, face: e.face } : null) || S.staff[0]; return s ? staffFace(s) : ownerFace(S, 2); }
  if (w === 'deshi') { const d = S.deshi.find(d => d.id === e.d) || S.deshi[0]; return staffFace({ role: 'ita', face: d ? d.face : 0 }); }
  return WF[w] || 'ic_lamp';
};
export const evPic = e => EP[e.id];
export const evName = (S, e, E) => { const w = whoOf(S, e, E); if (EF[e.id]?.[1]) return EF[e.id][1]; if (EF[e.id] && w === 'me') return ''; const n = e.nm || S.staff.find(s => s.id === e.s)?.name; return n && /staff|deshi/.test(w) ? sei(n) + 'さん' : (w === 'oya' || w === 'okami') && S.cfg.who === 'ban' ? { oya: '前の主人', okami: 'おかみさん' }[w] : e.shop && RI[e.k] != null && w === e.w ? e.shop : WHOIS[w] || ''; };
/* 予約の道の色（3Dの木札と同じ色味。夜の色の上で見分けられるように、少し明るくした）。CHO＝積み重ねる順：直接の道が下、間に人が入る道が上 */
export const CHC = { ota: '#d94f3a', kai: '#4a82dc', dai: '#e0a820', tel: '#7c9a34', hp: '#14a89a', joren: '#e9dfc8' }, CHK = ['ota', 'kai', 'dai', 'tel', 'hp', 'joren'], CHO = ['hp', 'joren', 'tel', 'kai', 'ota', 'dai'], CHS = { ota: '予約サイト', kai: '海外サイト', dai: '旅行会社', tel: '電話', hp: '自分のページ', joren: '常連さん' };
export const fuda = (k, t) => `<span class="fd f_${k}">${t ?? CHS[k]}</span>`;
export const debtOf = S => [S.loan, ...S.loans].reduce((a, l) => a + Math.max(0, l.b), 0) - Math.min(0, S.cash);
export const moodOf = v => { const i = D.MOOD.findIndex(x => v >= x[0]); return [i, D.MOOD[i][1]]; };
export const NAVY = '#2f5a52', RED = '#c4452b', PAPER = '#f8f1e2', INK = '#2a1b14';

const nice = v => { const p = 10 ** Math.floor(Math.log10(v)), f = v / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; };
/* 通帳の残りのグラフ。0円を割ったら赤。このペースの先は点線 */
export function cashChart(S, o = {}) {
  const W = o.w || 470, H = o.h || 184, L = 56, R = 76, T = 16, B = 25, K = NAVY, RD = RED, all = [{ m: 0, c: S.cash0 }, ...S.hist.map(h => ({ m: h.m + 1, c: h.cash }))], P = o.all ? all : all.slice(-25), e = P[P.length - 1];
  let pj = null; if (!o.all && S.hist.length > 1) { const h = S.hist.slice(-3), n = h.reduce((a, b) => a + b.oper - b.prin - b.live, 0) / h.length, k = n < 0 && S.cash > 0 ? Math.min(16, -S.cash / n) : 6; pj = { m: e.m + k, c: e.c + n * k, z: n < 0 && S.cash > 0 && -S.cash / n <= 16 }; }
  const x0 = P[0].m, x1 = Math.max(x0 + 6, pj ? pj.m : e.m), lo = Math.min(0, ...P.map(p => p.c), pj ? pj.c : 0), hi = Math.max(1e6, ...P.map(p => p.c), pj ? pj.c : 0), st = nice((hi - lo) / 3), y0 = Math.floor(lo / st) * st, y1 = Math.ceil(hi / st) * st;
  const X = m => L + (m - x0) / (x1 - x0) * (W - L - R), Y = c => T + (y1 - c) / (y1 - y0) * (H - T - B), z = Y(0), d = P.map((p, i) => (i ? 'L' : 'M') + X(p.m).toFixed(1) + ' ' + Y(p.c).toFixed(1)).join(''), ar = d + `L${X(e.m)} ${z}L${X(x0)} ${z}Z`, id = 'c' + (o.all ? 'a' : 'n');
  let g = '';
  for (let v = y0; v <= y1 + 1; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${Math.abs(v) < 1 ? INK : '#d9cbb2'}" stroke-width="1"/><text x="${L - 7}" y="${Y(v) + 4}" text-anchor="end">${Math.abs(v) < 1 ? '0円' : Math.abs(v) >= 1e8 ? +(v / 1e8).toFixed(1) + '億' : n0(v / 1e4) + '万'}</text>`;
  const step = x1 - x0 > 60 ? 24 : x1 - x0 > 26 ? 12 : x1 - x0 > 16 ? 6 : 3; let py = 0; for (let m = Math.ceil(x0 / step) * step; m <= x1; m += step) if (X(m) < W - R + 2) { const q = Math.max(0, m - 1), ny = G.year(q) !== py; py = G.year(q); g += `<text x="${X(m)}" y="${H - 6}" text-anchor="middle">${step >= 24 ? G.year(m) + '年' : ny ? `${String(G.year(q)).slice(2)}年${G.month(q)}月` : G.month(q) + '月'}</text>`; }
  const hv = P.map(p => { const w = (W - L - R) / Math.max(6, x1 - x0); return `<g class="hv" data-tip="${p.m ? dateOf(p.m - 1) + 'の終わり' : '引きついだ日'}|${yen(p.c)}"><rect x="${X(p.m) - Math.max(w, 6) / 2}" y="${T}" width="${Math.max(w, 6)}" height="${H - T - B}" fill="transparent"/><line x1="${X(p.m)}" x2="${X(p.m)}" y1="${T}" y2="${H - B}" stroke="#8b7a68"/><circle cx="${X(p.m)}" cy="${Y(p.c)}" r="4.5" fill="${p.c < 0 ? RD : K}" stroke="${PAPER}" stroke-width="2"/></g>`; }).join('');
  const ex = X(e.m) + (pj ? 0 : 8), up = Y(e.c) - 9 < T + 6 ? 18 : -9;
  return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="通帳の残りの動き。いま${yen(S.cash)}"><defs><clipPath id="${id}u"><rect x="0" y="0" width="${W}" height="${z}"/></clipPath><clipPath id="${id}d"><rect x="0" y="${z}" width="${W}" height="${H - z}"/></clipPath></defs>${g}
<path d="${ar}" fill="${K}" opacity=".12" clip-path="url(#${id}u)"/><path d="${ar}" fill="${RD}" opacity=".18" clip-path="url(#${id}d)"/><path d="${d}" fill="none" stroke="${K}" stroke-width="2.2" stroke-linejoin="round" clip-path="url(#${id}u)"/><path d="${d}" fill="none" stroke="${RD}" stroke-width="2.4" stroke-linejoin="round" clip-path="url(#${id}d)"/>
${pj ? `<line x1="${X(e.m)}" y1="${Y(e.c)}" x2="${X(pj.m)}" y2="${Y(pj.c)}" stroke="#8b7a68" stroke-width="1.5" stroke-dasharray="6 4"/>${pj.z ? `<circle cx="${X(pj.m)}" cy="${z}" r="5" fill="${RD}" stroke="${PAPER}" stroke-width="2"/><text class="k" x="${X(pj.m) + 9}" y="${z - 5}">${dateOf(e.m + Math.floor(-S.cash / ((pj.c - e.c) / (pj.m - e.m))))}</text><text x="${X(pj.m) + 9}" y="${z + 9}">に0円</text>` : ''}` : ''}
<circle cx="${X(e.m)}" cy="${Y(e.c)}" r="4.5" fill="${e.c < 0 ? RD : K}" stroke="${PAPER}" stroke-width="2"/><text class="k" x="${ex}" y="${Y(e.c) + up}" text-anchor="${pj ? 'middle' : 'start'}">${man(e.c)}</text>${hv}</svg></div>`;
}
/* 12か月の棒グラフ。b＝棒、l＝線（同じ単位のものだけ） */
export function yearBars(rows, o = {}) {
  const W = 470, H = o.h || 150, L = o.L ?? 44, R = 8, T = 18, B = 24, hi = Math.max(1e-6, ...rows.flatMap(r => [r.b, r.l || 0])) * 1.06, st = nice(hi / 3), y1 = Math.ceil(hi / st) * st, w = (W - L - R) / rows.length, Y = v => T + (1 - v / y1) * (H - T - B), f = o.f || (v => n0(v)); let g = '';
  for (let v = 0; v <= y1 + 1e-9; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v ? '#d9cbb2' : INK}"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end">${f(v)}</text>`;
  const bw = Math.min(24, w - 6); return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.t || '')}">${g}${rows.map((r, i) => { const x = L + w * i + w / 2, h = Math.max(0, Y(0) - Y(r.b)); return `<g data-tip="${esc(r.tip || r.n)}|${esc(r.v ?? f(r.b))}"><rect x="${L + w * i}" y="${T}" width="${w}" height="${H - T - B}" fill="transparent"/><path d="M${x - bw / 2} ${Y(0)}v${-Math.max(0, h - 4)}q0-4 4-4h${bw - 8}q4 0 4 4v${Math.max(0, h - 4)}z" fill="${r.c || NAVY}" opacity="${r.dim ? .45 : 1}"/><text x="${x}" y="${H - 7}" text-anchor="middle" class="${r.on ? 'k' : ''}">${r.n}</text></g>`; }).join('')}${rows.some(r => r.l != null) ? `<path d="${rows.map((r, i) => (i ? 'L' : 'M') + (L + w * i + w / 2).toFixed(1) + ' ' + Y(r.l).toFixed(1)).join('')}" fill="none" stroke="${RED}" stroke-width="2" stroke-linejoin="round"/>${rows.map((r, i) => `<circle cx="${L + w * i + w / 2}" cy="${Y(r.l)}" r="3.6" fill="${RED}" stroke="${PAPER}" stroke-width="1.6"/>`).join('')}` : ''}</svg></div>`;
}
/* 小さな折れ線 */
export const spark = (v, o = {}) => { const W = 92, H = 26, a = v.slice(-24), lo = Math.min(...a), hi = Math.max(...a, lo + 1e-6), X = i => 3 + i / Math.max(1, a.length - 1) * (W - 6), Y = x => H - 4 - (x - lo) / (hi - lo) * (H - 8); return a.length < 2 ? '' : `<svg class="spk" viewBox="0 0 ${W} ${H}" aria-hidden="true"><path d="${a.map((x, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(x).toFixed(1)).join('')}" fill="none" stroke="${o.c || NAVY}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${X(a.length - 1)}" cy="${Y(a[a.length - 1])}" r="3" fill="${o.c || NAVY}"/></svg>`; };
