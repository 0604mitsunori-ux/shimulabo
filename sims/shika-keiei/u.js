// 小さな道具：数の書き方・顔・グラフ・実データの札
import * as D from './data.js'; import * as G from './engine.js';
/* 行の折り目で割れないように、間に見えない印（U+2060）を入れる：「7万円」「10か月」。絵の中の字には入れない */
const UN = /\d(?:[万億]?(?:円|人|か月|か所|年|軒|位|番目|コマ|件|％|%|点|台|歳|社|校|つ|個|倍|日|分|回|週|月|杯|席|坪))+/g;
export const wj = h => String(h).replace(/>([^<]*\d[^<]*)</g, (t, x, i, a) => /<(text|tspan)[^>]*$/.test(a.slice(Math.max(0, i - 220), i)) ? t : t.replace(UN, m => [...m].join('\u2060')));
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export const n0 = n => Math.round(n).toLocaleString('ja-JP'), yen = n => (n < 0 ? '−' : '') + n0(Math.abs(n)) + '円', sgn = n => (n < 0 ? '−' : '+') + n0(Math.abs(n));
export const man = n => { const a = Math.abs(n), s = a >= 1e8 ? (Math.round(a / 1e6) / 100) + '億円' : a >= 1e6 ? n0(a / 1e4) + '万円' : a >= 1e4 ? (Math.round(a / 1e3) / 10) + '万円' : n0(a) + '円'; return (n < 0 ? '−' : '') + s; };
export const pct = x => Math.round(x * 100) + '%', last = S => S.hist[S.hist.length - 1], cl = G.clamp;
export const dateOf = m => `${G.year(m)}年${G.month(m)}月`, ymN = m => m <= 0 ? '今月から' : m >= 12 ? `${Math.floor(m / 12)}年${m % 12 ? m % 12 + 'か月' : ''}` : `${m}か月`;
export const short = n => n.replace(/^(.+?)市(.+区)$/, '$1$2');
export const seg = (items, cur, a, c = '') => `<div class="seg ${c}">${items.map(([k, t, s, dis]) => `<button data-a="${a}|${k}" aria-pressed="${String(k) === String(cur)}"${dis ? ' disabled' : ''}>${t}${s ? `<small>${s}</small>` : ''}</button>`).join('')}</div>`;
export const h2 = (t, s = '') => `<h2>${t}${s ? `<small>${s}</small>` : ''}</h2>`;
export const bar = (l, v, c = '') => `<span class="mt ${c}">${l}<b>${Math.round(v)}</b><i style="--w:${cl(v, 0, 100)}%"></i></span>`;
export const src = (k, t = '実データ') => `<button class="src" data-a="src|${k}" aria-label="出どころを見る">${t}</button>`;
/* 顔 */
export const PT = (k, c = '') => k.startsWith('ic_') ? `<span class="pt ic ${c}">${ICON[k.slice(3)]}</span>` : `<span class="pt ${c}" style="background-image:url(img/${k}.webp)"></span>`;
const ic = p => `<svg viewBox="0 0 96 96" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">${p}</g></svg>`;
export const ICON = {
  phone: ic('<path d="M22 40c0-14 52-14 52 0l-4 9H58l-3-9H41l-3 9H26z"/><path d="M34 50h28l12 26H22z"/><circle cx="48" cy="62" r="7"/><path d="M12 28c4-8 10-13 18-16M84 28c-4-8-10-13-18-16"/>'),
  mail: ic('<path d="M12 26h72v46H12z"/><path d="m12 28 36 26 36-26M12 70l25-23M84 70 59 47"/>'),
  news: ic('<path d="M14 18h56v58a8 8 0 0 1-8 8H22a8 8 0 0 1-8-8z"/><path d="M70 36h12v40a8 8 0 0 1-8 8H62"/><path d="M24 30h36M24 42h15v14H24zM48 42h12M48 50h12M24 66h36M24 74h24"/>'),
  clinic: ic('<path d="M30 14c10-4 26-4 36 0 12 5 14 20 9 34-4 12-3 34-13 34-9 0-6-22-14-22S43 82 34 82c-10 0-9-22-13-34-5-14-3-29 9-34z"/>'),
};
const OW = { kinmu: 'oa', daigaku: 'ob', bunin: 'oc' };
export const ownerFace = (S, i) => { const l = last(S), k = i ?? (S.cash < 0 ? 3 : S.own.hp < 14 ? 4 : S.own.hp < 42 ? 2 : l && l.oper - l.prin - l.live > 300000 ? 1 : 0); return `${OW[S.cfg.who]}_${k}`; };
const MALE = ['ゆうと', 'れん', 'そうた', 'たくみ', 'けんじ', 'だいち'];
export const staffFace = s => { const m = MALE.includes(s.name.split(' ')[1]), a = s.age, b = a < 24 ? 0 : a < 28 ? 1 : a < 33 ? 2 : a < 41 ? 3 : a < 47 ? 4 : a < 54 ? 5 : 6; return s.role === 'dr' ? 'me_' + (m ? (a < 34 ? 1 : 3) : a < 34 ? 0 : 2) : (s.role === 'dh' ? 'dh_' : 'da_') + (m ? 7 : b); };
export const rivalFace = r => 'ri_' + ({ old: r.face % 3 ? 0 : 1, std: r.face % 2 ? 2 : 3, new: 4, chain: 5, kids: 6, spec: 7, mall: r.face % 2 ? 4 : 5 }[r.k] ?? 2);
export const WHOIS = { sales: '営業の人', sales2: '営業の人', phone: '電話', mail: '手紙', rival: 'まわりの歯医者', old: '近くの先生', patient: '患者さん', student: '高校生', influ: '患者さん', gov: '役所の人', senpai: '先生の集まり', bank: '銀行の人', machine: '機械屋さん', ooya: '大家さん', news: 'お知らせ', gakkai: '学会', care: '介護施設の人', tv: 'テレビ局', owner: 'あなた', family: '家族', staff: 'スタッフ' };
for (let i = 0; i < 6; i++) WHOIS['nz' + i] = 'コンサルタント 長澤';
const WF = { sales: 'vi_0', sales2: 'vi_1', bank: 'vi_2', gov: 'vi_3', ooya: 'vi_5', machine: 'vi_6', tv: 'vi_7', phone: 'ic_phone', mail: 'ic_mail', news: 'ic_news', student: 'pa_3', influ: 'pa_5', family: 'pa_6', senpai: 'me_4', gakkai: 'me_5', care: 'me_7', old: 'ri_0', nz0: 'nz_0', nz1: 'nz_1', nz2: 'nz_2', nz3: 'nz_3', nz4: 'nz_4', nz5: 'nz_5' };
const EF = { shido: 'vi_4', saishido: 'vi_4', hokenjo: 'vi_4', kidcry: 'pa_1', gakkoi: 'pa_2', gikou: 'me_6', rude: 'pa_7', refund: 'pa_4', trouble: 'pa_4', thanks: 'pa_0', denture: 'pa_0', nomikomi: 'pa_7', fukushoku: 'dh_4', kigyo: 'pa_4', undokai: 'pa_2' };
export const evFace = (S, e, E) => EF[e.id] || (E.who === 'owner' ? ownerFace(S, e.id === 'back' ? 2 : 3) : E.who === 'staff' ? (S.staff.length ? staffFace(S.staff.find(s => s.id === e.s) || S.staff[0]) : 'da_1') : E.who === 'rival' || E.who === 'old' ? (r => r ? rivalFace(r) : 'ri_2')(S.rv.find(r => r.id === (e.r?.id || e.r || e.rid))) : E.who === 'patient' ? 'pa_' + [0, 4, 7][Math.floor(G.rnd(S.seed, e.id) * 3)] : WF[E.who] || 'ic_clinic');
/* 患者さんの道すじ */
export const CH = { near: '前を通って', ref: '知り合いの紹介', map: 'スマホの地図', seo: '検索', ai: 'AIのおすすめ', portal: '予約サイト', search: 'リスティング広告', meta: 'Instagram広告', lineads: 'LINE広告', gptads: 'ChatGPT広告', flyer: 'チラシ', sns: 'Instagram・TikTok', buzz: 'SNSで広まった', yt: '動画', open: '開院のお知らせ・内覧会', event: '学校・施設・出来事', list: '学会・歯科医師会のページ', lead: '自費の治療の相談' };
export const MCH = { meo: ['map'], review: ['map'], seo: ['seo'], llmo: ['ai'], sns: ['sns', 'buzz'], yt: ['yt'], portal: ['portal'], search: ['search'], meta: ['meta'], lineads: ['lineads'], gptads: ['gptads'], flyer: ['flyer'] };
export const cash0 = S => D.WHO[S.cfg.who].own + S.cfg.loan - S.open.sum;
export const debtOf = S => [S.loan, ...S.loans].reduce((a, l) => a + Math.max(0, l.b), 0) - Math.min(0, S.cash);

const nice = v => { const p = 10 ** Math.floor(Math.log10(v)), f = v / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; };
/* 通帳の残りのグラフ。0円を割ったら赤。このペースの先は点線 */
export function cashChart(S, o = {}) {
  const W = o.w || 470, H = o.h || 178, L = 56, R = 74, T = 14, B = 24, K = '#1f6f63', RD = '#cf2f2a', all = [{ m: 0, c: cash0(S) }, ...S.hist.map(h => ({ m: h.m + 1, c: h.cash }))], P = o.all ? all : all.slice(-25), e = P[P.length - 1];
  let pj = null; if (!o.all && S.hist.length > 1) { const h = S.hist.slice(-3), n = h.reduce((a, b) => a + b.oper - b.prin - b.live, 0) / h.length, k = n < 0 && S.cash > 0 ? Math.min(16, -S.cash / n) : 6; pj = { m: e.m + k, c: e.c + n * k, z: n < 0 && S.cash > 0 && -S.cash / n <= 16 }; }
  const x0 = P[0].m, x1 = Math.max(x0 + 6, pj ? pj.m : e.m), lo = Math.min(0, ...P.map(p => p.c), pj ? pj.c : 0), hi = Math.max(1e6, ...P.map(p => p.c), pj ? pj.c : 0), st = nice((hi - lo) / 3), y0 = Math.floor(lo / st) * st, y1 = Math.ceil(hi / st) * st;
  const X = m => L + (m - x0) / (x1 - x0) * (W - L - R), Y = c => T + (y1 - c) / (y1 - y0) * (H - T - B), z = Y(0), d = P.map((p, i) => (i ? 'L' : 'M') + X(p.m).toFixed(1) + ' ' + Y(p.c).toFixed(1)).join(''), ar = d + `L${X(e.m)} ${z}L${X(x0)} ${z}Z`, id = 'c' + (o.all ? 'a' : 'n');
  let g = ''; for (let v = y0; v <= y1 + 1; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${Math.abs(v) < 1 ? '#14262b' : '#cfe0d8'}" stroke-width="1"/><text x="${L - 7}" y="${Y(v) + 4}" text-anchor="end">${Math.abs(v) < 1 ? '0円' : n0(v / 1e4) + '万'}</text>`;
  const step = x1 - x0 > 60 ? 24 : x1 - x0 > 26 ? 12 : x1 - x0 > 16 ? 6 : 3; let py = 0; for (let m = Math.ceil(x0 / step) * step; m <= x1; m += step) if (X(m) < W - R + 2) { const q = Math.max(0, m - 1), ny = G.year(q) !== py; py = G.year(q); g += `<text x="${X(m)}" y="${H - 6}" text-anchor="middle">${step >= 24 ? G.year(m) + '年' : ny ? `${String(G.year(q)).slice(2)}年${G.month(q)}月` : G.month(q) + '月'}</text>`; }
  const hv = P.map(p => { const w = (W - L - R) / Math.max(6, x1 - x0); return `<g class="hv" data-tip="${p.m ? dateOf(p.m - 1) + 'の終わり' : '開院の日'}|${yen(p.c)}"><rect x="${X(p.m) - Math.max(w, 6) / 2}" y="${T}" width="${Math.max(w, 6)}" height="${H - T - B}" fill="transparent"/><line x1="${X(p.m)}" x2="${X(p.m)}" y1="${T}" y2="${H - B}" stroke="#5d7672"/><circle cx="${X(p.m)}" cy="${Y(p.c)}" r="4.5" fill="${p.c < 0 ? RD : K}" stroke="#f1f6f3" stroke-width="2"/></g>`; }).join('');
  const ex = X(e.m) + (pj ? 0 : 8), up = Y(e.c) - 9 < T + 6 ? 18 : -9;
  return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="通帳の残りの動き。いま${yen(S.cash)}"><defs><clipPath id="${id}u"><rect x="0" y="0" width="${W}" height="${z}"/></clipPath><clipPath id="${id}d"><rect x="0" y="${z}" width="${W}" height="${H - z}"/></clipPath></defs>${g}
<path d="${ar}" fill="${K}" opacity=".13" clip-path="url(#${id}u)"/><path d="${ar}" fill="${RD}" opacity=".2" clip-path="url(#${id}d)"/><path d="${d}" fill="none" stroke="${K}" stroke-width="2.2" stroke-linejoin="round" clip-path="url(#${id}u)"/><path d="${d}" fill="none" stroke="${RD}" stroke-width="2.4" stroke-linejoin="round" clip-path="url(#${id}d)"/>
${pj ? `<line x1="${X(e.m)}" y1="${Y(e.c)}" x2="${X(pj.m)}" y2="${Y(pj.c)}" stroke="#5d7672" stroke-width="1.5" stroke-dasharray="6 4"/>${pj.z ? `<circle cx="${X(pj.m)}" cy="${z}" r="5" fill="${RD}" stroke="#f1f6f3" stroke-width="2"/><text class="k" x="${X(pj.m) + 9}" y="${z - 5}">${dateOf(e.m + Math.floor(-S.cash / ((pj.c - e.c) / (pj.m - e.m))))}</text><text x="${X(pj.m) + 9}" y="${z + 9}">に0円</text>` : ''}` : ''}
<circle cx="${X(e.m)}" cy="${Y(e.c)}" r="4.5" fill="${e.c < 0 ? RD : K}" stroke="#f1f6f3" stroke-width="2"/><text class="k" x="${ex}" y="${Y(e.c) + up}" text-anchor="${pj ? 'middle' : 'start'}">${man(e.c)}</text>${hv}</svg></div>`;
}
/* 小さな折れ線（満足度・順位などに） */
export const spark = (v, o = {}) => { const W = 92, H = 26, a = v.slice(-24), lo = Math.min(...a), hi = Math.max(...a, lo + 1e-6), X = i => 3 + i / Math.max(1, a.length - 1) * (W - 6), Y = x => H - 4 - (x - lo) / (hi - lo) * (H - 8); return a.length < 2 ? '' : `<svg class="spk" viewBox="0 0 ${W} ${H}" aria-hidden="true"><path d="${a.map((x, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(x).toFixed(1)).join('')}" fill="none" stroke="${o.c || '#1f6f63'}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${X(a.length - 1)}" cy="${Y(a[a.length - 1])}" r="3" fill="${o.c || '#1f6f63'}"/></svg>`; };
