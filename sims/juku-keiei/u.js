// 小さな道具：数の書き方・顔・グラフ
import * as D from './data.js'; import * as G from './engine.js';
/* 行の折り目で割れないように、間に見えない印（U+2060）を入れる：「7万円」「10か月」「中3」。絵の中の字には入れない */
const UN = /\d(?:[万億]?(?:円|人|か月|か所|年|軒|位|番目|コマ|件|％|%|点|台|歳|社|校|つ|個|倍|日|分|回|週|月))+/g;
export const wj = h => String(h).replace(/>([^<]*\d[^<]*)</g, (t, x, i, a) => /<(text|tspan)[^>]*$/.test(a.slice(Math.max(0, i - 220), i)) ? t : t.replace(UN, m => [...m].join('\u2060')).replace(/([中高小])(?=[1-6](?!\d))/g, '$1\u2060'));
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export const n0 = n => Math.round(n).toLocaleString('ja-JP'), yen = n => (n < 0 ? '−' : '') + n0(Math.abs(n)) + '円', sgn = n => (n < 0 ? '−' : '+') + n0(Math.abs(n));
export const man = n => { const a = Math.abs(n), s = a >= 1e8 ? (Math.round(a / 1e6) / 100) + '億円' : a >= 1e6 ? n0(a / 1e4) + '万円' : a >= 1e4 ? (Math.round(a / 1e3) / 10) + '万円' : n0(a) + '円'; return (n < 0 ? '−' : '') + s; };
export const pct = x => Math.round(x * 100) + '%', last = S => S.hist[S.hist.length - 1], cl = G.clamp;
export const dateOf = m => `${G.year(m)}年${G.month(m)}月`, ymN = m => m <= 0 ? '今月から' : m >= 12 ? `${Math.floor(m / 12)}年${m % 12 ? m % 12 + 'か月' : ''}` : `${m}か月`;
export const short = n => n.replace(/^(.+?)市(.+区)$/, '$1$2'), sei = n => String(n).split(' ')[0];
export const seg = (items, cur, a, c = '') => `<div class="seg ${c}">${items.map(([k, t, s, dis]) => `<button data-a="${a}|${k}" aria-pressed="${String(k) === String(cur)}"${dis ? ' disabled' : ''}>${t}${s ? `<small>${s}</small>` : ''}</button>`).join('')}</div>`;
export const h2 = (t, s = '') => `<h2><span>${t}</span>${s ? `<small>${s}</small>` : ''}</h2>`;
export const bar = (l, v, c = '') => `<span class="mt ${c}">${l}<b>${Math.round(v)}</b><i style="--w:${cl(v, 0, 100)}%"></i></span>`;
export const src = (k, t = '実データ') => `<button class="src" data-a="src|${k}" aria-label="出どころを見る">${t}</button>`;
export const stp = (v, a, d) => `<span class="stp"><button data-a="${a}|${-d}" aria-label="へらす">−</button><b>${v}</b><button data-a="${a}|${d}" aria-label="ふやす">＋</button></span>`;
/* 顔 */
const ic = p => `<svg viewBox="0 0 96 96" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">${p}</g></svg>`;
export const ICON = {
  phone: ic('<path d="M22 40c0-14 52-14 52 0l-4 9H58l-3-9H41l-3 9H26z"/><path d="M34 50h28l12 26H22z"/><circle cx="48" cy="62" r="7"/><path d="M12 28c4-8 10-13 18-16M84 28c-4-8-10-13-18-16"/>'),
  mail: ic('<path d="M12 26h72v46H12z"/><path d="m12 28 36 26 36-26M12 70l25-23M84 70 59 47"/>'),
  news: ic('<path d="M14 18h56v58a8 8 0 0 1-8 8H22a8 8 0 0 1-8-8z"/><path d="M70 36h12v40a8 8 0 0 1-8 8H62"/><path d="M24 30h36M24 42h15v14H24zM48 42h12M48 50h12M24 66h36M24 74h24"/>'),
  star: ic('<path d="m48 14 10 22 24 3-18 16 5 24-21-12-21 12 5-24-18-16 24-3z"/>'),
  sky: ic('<path d="M26 58a14 14 0 0 1 2-28 20 20 0 0 1 38-2 15 15 0 0 1 2 30z"/><path d="m34 68-6 14M50 68l-6 14M66 68l-6 14"/>'),
  lamp: ic('<path d="M48 8v14"/><path d="M40 22h16v9H40z"/><path d="M40 31c-12 6-18 15-18 25a26 26 0 0 0 52 0c0-10-6-19-18-25"/><path d="M40 56c3-8 5-8 8 0s5 8 8 0"/>'),
};
export const PT = (k, c = '') => k.startsWith('ic_') ? `<span class="pt ic ${c}">${ICON[k.slice(3)]}</span>` : `<span class="pt ${c}${k.endsWith('~') ? ' mr' : ''}" style="background-image:url(img/${k.replace('~', '')}.webp)"></span>`;
/* 塾長：0ふつう 1うれしい 2つかれ 3まずい 4たおれそう 5泣きそうなほど、うれしい */
const OW = { ote: 'oa', gakko: 'ob', kaisha: 'oc' };
export const ownerFace = (S, i) => { const l = last(S), k = i ?? (S.cash < 0 ? 3 : S.own.hp < 14 ? 4 : S.own.hp < 42 ? 2 : l && l.oper - l.prin - l.live > 150000 ? 1 : 0); return `${OW[S.cfg.who]}_${k}`; };
export const owFace = (who, i = 0) => `${OW[who]}_${i}`;
/* 先生：大学生は8人ずつ、もと先生と社員は tv（0〜3 もと先生、4〜7 社員） */
export const staffFace = s => s.akari ? 'ak_4' : s.role === 'uni' || !s.role ? (s.g === 'm' ? 'tm_' : 'tf_') + (s.face || 0) % 8 : 'tv_' + ((s.role === 'sei' ? 4 : 0) + (s.g === 'm' ? 2 : 0) + (s.face || 0) % 2);
/* 生徒：同じ子が、小学生・中学生・高校生へ育つ。顔は 6人×3つの年ごろ */
export const kidFace = (s, gr = s.gr) => { const a = gr < 3 ? 0 : gr < 6 ? 1 : 2; return s.sp === 'akari' ? 'ak_' + (gr >= 6 ? 1 : gr === 5 ? 2 : 0) : (s.g === 'm' ? 'km_' : 'kf_') + (a * 6 + (s.face || 0) % 6) + ((s.face || 0) > 5 ? '~' : ''); };
export const rivalFace = (r, S) => { if (r.k === 'ex') { const d = S?.deshi.find(d => d.id === r.ex); if (d) return staffFace(d); } return 'ri_' + ({ old: 0, one: 1, kobe: 2, big: 3, eizo: 4, chu: 5, jishu: 6, ex: 7 }[r.k] ?? 2); };
export const WHOIS = { me: 'あなた', law: '弁護士', gov: '役所の人', mom: 'お母さん', dad: 'お父さん', kid: '生徒', grad: '卒業した子', akari: 'あかりさん', deshi: 'もと先生', staff: '先生', rival: 'まわりの塾', review: '口コミ', family: '家族', news: 'お知らせ', weather: '天気', ooya: '大家さん', zei: '税理士', bank: '銀行の人', hq: '本部の人', sales: '営業の人', sales2: '営業の人', mail: '手紙', phone: '電話' };
for (let i = 0; i < 6; i++) WHOIS['nz' + i] = 'コンサルタント 長澤';
const WF = { mom: 'pa_0', dad: 'pa_2', law: 'pa_7', gov: 'pb_0', ooya: 'pb_1', zei: 'pb_2', bank: 'pb_3', hq: 'pb_4', sales: 'pb_5', sales2: 'pb_6', family: 'pb_7', review: 'ic_star', news: 'ic_news', weather: 'ic_sky', phone: 'ic_phone', mail: 'ic_mail' };
for (let i = 0; i < 6; i++) WF['nz' + i] = 'nz_' + i;
const BF = { ote: 'pa_4', gakko: 'pa_5', kaisha: 'pa_6' };
export const bossFace = who => BF[who];
const OE = { welcome: 0, tomoshibi: 2, kaidan: 2, asa: 2, natsu: 0, kasa: 1, rakugaki: 1, saigo: 3, buzz: 1 };
/* あかりの顔：0中1 1中1の笑顔 2中3 3合格の日 4大学生 5卒業の日 */
const AF = { akari1: 0, akari3: 0, akari4: 2, akari5: 3, akari6: 4, akari7: 4, akari7b: 4, akari8: 4, akari9: 5 };
export const evFace = (S, e, E) => {
  const w = E.who;
  if (w === 'me') return ownerFace(S, OE[e.id] ?? 2); if (w === 'akari') return 'ak_' + (e.res && e.id === 'akari1' ? 1 : e.id === 'akari5' && (S.grad.find(g => g.sp === 'akari')?.ps ?? 1) === 0 ? 2 : AF[e.id] ?? 0); if (w === 'boss') return BF[S.cfg.who];
  if (w === 'staff') { const s = S.staff.find(s => s.id === e.s) || (e.g ? { role: e.role, g: e.g, face: e.face } : null) || S.staff[0]; return s ? staffFace(s) : ownerFace(S, 2); }
  if (w === 'deshi') { const d = S.deshi.find(d => d.id === (e.d?.id || e.d)) || S.deshi[0]; return d ? staffFace(d) : 'ic_phone'; }
  if (w === 'grad') return staffFace({ g: e.g, face: e.face, role: 'uni' });
  if (w === 'kid') return kidFace({ g: e.g, face: e.face, gr: e.gr ?? 4, sp: e.sp });
  if (w === 'mom') return 'pa_' + (S.m % 2); if (w === 'dad') return 'pa_' + (2 + S.m % 2);
  if (w === 'rival') { const r = S.rv.find(r => r.id === (e.r?.id || e.r || e.rid) || r.n === e.r || r.n === e.shop); return r ? rivalFace(r, S) : 'ri_2'; }
  return WF[w] || 'ic_lamp';
};
export const evName = (S, e, E) => {
  const w = E.who; if (w === 'boss') return `前の職場の${D.WHO[S.cfg.who].from}`; if (w === 'mom' || w === 'dad') return e.nm ? `${e.nm}さんの${w === 'mom' ? 'お母さん' : 'お父さん'}` : WHOIS[w];
  const n = e.nm || S.staff.find(s => s.id === e.s)?.name || (w === 'deshi' && S.deshi.find(d => d.id === (e.d?.id || e.d))?.name); return n && /staff|deshi|kid|grad/.test(w) ? (w === 'staff' || w === 'deshi' ? sei(n) + '先生' : sei(n) + 'さん') : WHOIS[w] || '';
};
/* 塾を知った道すじ */
export const CH = { near: '前を通って', ref: '友だち・家族の話', map: 'スマホの地図', seo: '検索', ai: 'AIのおすすめ', por: 'くらべるサイト', search: 'リスティング広告', meta: 'Instagram広告', lineads: 'LINE広告', gptads: 'ChatGPT広告', flyer: 'チラシ', sns: 'Instagram・TikTok', buzz: '動画が広まった', open: '開校のお知らせ', event: '街での出来事', setsu: '親むけの説明会', wait: '順番を待って' };
export const MCH = { meo: ['map'], review: ['map'], seo: ['seo'], llmo: ['ai'], sns: ['sns', 'buzz'], search: ['search'], meta: ['meta'], lineads: ['lineads'], gptads: ['gptads'], flyer: ['flyer'], shokai: ['ref'], kanban: ['near'], setsu: ['setsu'] };
export const cash0 = S => D.WHO[S.cfg.who].own + S.cfg.loan - S.open.sum;
export const debtOf = S => [S.loan, ...S.loans].reduce((a, l) => a + Math.max(0, l.b), 0) - Math.min(0, S.cash);
export const moodOf = v => { const i = D.MOOD.findIndex(x => v >= x[0]); return [i, D.MOOD[i][1]]; };
export const NAVY = '#24427c', RED = '#d9362b', PAPER = '#f7f5ee', INK = '#1b2338';

const nice = v => { const p = 10 ** Math.floor(Math.log10(v)), f = v / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; };
/* 通帳の残りのグラフ。0円を割ったら赤。このペースの先は点線。3月には、しるしをつける（中3がいなくなる月） */
export function cashChart(S, o = {}) {
  const W = o.w || 470, H = o.h || 184, L = 56, R = 76, T = 16, B = 25, K = NAVY, RD = RED, all = [{ m: 0, c: cash0(S) }, ...S.hist.map(h => ({ m: h.m + 1, c: h.cash }))], P = o.all ? all : all.slice(-25), e = P[P.length - 1];
  let pj = null; if (!o.all && S.hist.length > 1) { const h = S.hist.slice(-3), n = h.reduce((a, b) => a + b.oper - b.prin - b.live, 0) / h.length, k = n < 0 && S.cash > 0 ? Math.min(16, -S.cash / n) : 6; pj = { m: e.m + k, c: e.c + n * k, z: n < 0 && S.cash > 0 && -S.cash / n <= 16 }; }
  const x0 = P[0].m, x1 = Math.max(x0 + 6, pj ? pj.m : e.m), lo = Math.min(0, ...P.map(p => p.c), pj ? pj.c : 0), hi = Math.max(1e6, ...P.map(p => p.c), pj ? pj.c : 0), st = nice((hi - lo) / 3), y0 = Math.floor(lo / st) * st, y1 = Math.ceil(hi / st) * st;
  const X = m => L + (m - x0) / (x1 - x0) * (W - L - R), Y = c => T + (y1 - c) / (y1 - y0) * (H - T - B), z = Y(0), d = P.map((p, i) => (i ? 'L' : 'M') + X(p.m).toFixed(1) + ' ' + Y(p.c).toFixed(1)).join(''), ar = d + `L${X(e.m)} ${z}L${X(x0)} ${z}Z`, id = 'c' + (o.all ? 'a' : 'n');
  let g = ''; for (let m = Math.ceil(x0 / 12) * 12; m <= x1; m += 12) if (m > 0 && X(m) < W - R + 2) g += `<line x1="${X(m)}" x2="${X(m)}" y1="${T - 4}" y2="${H - B}" stroke="#e9b8c4" stroke-width="1.5" stroke-dasharray="2 4"/>${x1 - x0 < 40 ? `<text class="sk" x="${X(m)}" y="${T - 5}" text-anchor="middle">卒業</text>` : ''}`;
  for (let v = y0; v <= y1 + 1; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${Math.abs(v) < 1 ? INK : '#cbd3dc'}" stroke-width="1"/><text x="${L - 7}" y="${Y(v) + 4}" text-anchor="end">${Math.abs(v) < 1 ? '0円' : n0(v / 1e4) + '万'}</text>`;
  const step = x1 - x0 > 60 ? 24 : x1 - x0 > 26 ? 12 : x1 - x0 > 16 ? 6 : 3; let py = 0; for (let m = Math.ceil(x0 / step) * step; m <= x1; m += step) if (X(m) < W - R + 2) { const q = Math.max(0, m - 1), ny = G.year(q) !== py; py = G.year(q); g += `<text x="${X(m)}" y="${H - 6}" text-anchor="middle">${step >= 24 ? G.year(m) + '年' : ny ? `${String(G.year(q)).slice(2)}年${G.month(q)}月` : G.month(q) + '月'}</text>`; }
  const hv = P.map(p => { const w = (W - L - R) / Math.max(6, x1 - x0); return `<g class="hv" data-tip="${p.m ? dateOf(p.m - 1) + 'の終わり' : '開校の日'}|${yen(p.c)}"><rect x="${X(p.m) - Math.max(w, 6) / 2}" y="${T}" width="${Math.max(w, 6)}" height="${H - T - B}" fill="transparent"/><line x1="${X(p.m)}" x2="${X(p.m)}" y1="${T}" y2="${H - B}" stroke="#7a8496"/><circle cx="${X(p.m)}" cy="${Y(p.c)}" r="4.5" fill="${p.c < 0 ? RD : K}" stroke="${PAPER}" stroke-width="2"/></g>`; }).join('');
  const ex = X(e.m) + (pj ? 0 : 8), up = Y(e.c) - 9 < T + 6 ? 18 : -9;
  return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="通帳の残りの動き。いま${yen(S.cash)}"><defs><clipPath id="${id}u"><rect x="0" y="0" width="${W}" height="${z}"/></clipPath><clipPath id="${id}d"><rect x="0" y="${z}" width="${W}" height="${H - z}"/></clipPath></defs>${g}
<path d="${ar}" fill="${K}" opacity=".12" clip-path="url(#${id}u)"/><path d="${ar}" fill="${RD}" opacity=".18" clip-path="url(#${id}d)"/><path d="${d}" fill="none" stroke="${K}" stroke-width="2.2" stroke-linejoin="round" clip-path="url(#${id}u)"/><path d="${d}" fill="none" stroke="${RD}" stroke-width="2.4" stroke-linejoin="round" clip-path="url(#${id}d)"/>
${pj ? `<line x1="${X(e.m)}" y1="${Y(e.c)}" x2="${X(pj.m)}" y2="${Y(pj.c)}" stroke="#7a8496" stroke-width="1.5" stroke-dasharray="6 4"/>${pj.z ? `<circle cx="${X(pj.m)}" cy="${z}" r="5" fill="${RD}" stroke="${PAPER}" stroke-width="2"/><text class="k" x="${X(pj.m) + 9}" y="${z - 5}">${dateOf(e.m + Math.floor(-S.cash / ((pj.c - e.c) / (pj.m - e.m))))}</text><text x="${X(pj.m) + 9}" y="${z + 9}">に0円</text>` : ''}` : ''}
<circle cx="${X(e.m)}" cy="${Y(e.c)}" r="4.5" fill="${e.c < 0 ? RD : K}" stroke="${PAPER}" stroke-width="2"/><text class="k" x="${ex}" y="${Y(e.c) + up}" text-anchor="${pj ? 'middle' : 'start'}">${man(e.c)}</text>${hv}</svg></div>`;
}
/* 12か月の棒グラフ（売上の波・塾をさがす子の波・先生の足りぐあい）。b＝棒、l＝線（同じ単位のものだけ） */
export function yearBars(rows, o = {}) {
  const W = 470, H = o.h || 150, L = o.L ?? 44, R = 8, T = 18, B = 24, hi = Math.max(1e-6, ...rows.flatMap(r => [r.b, r.l || 0])) * 1.06, st = nice(hi / 3), y1 = Math.ceil(hi / st) * st, w = (W - L - R) / rows.length, Y = v => T + (1 - v / y1) * (H - T - B), f = o.f || (v => n0(v)); let g = '';
  for (let v = 0; v <= y1 + 1e-9; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v ? '#cbd3dc' : INK}"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end">${f(v)}</text>`;
  const bw = Math.min(24, w - 6); return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.t || '')}">${g}${rows.map((r, i) => { const x = L + w * i + w / 2, h = Math.max(0, Y(0) - Y(r.b)); return `<g data-tip="${esc(r.tip || r.n)}|${esc(r.v ?? f(r.b))}"><rect x="${L + w * i}" y="${T}" width="${w}" height="${H - T - B}" fill="transparent"/><path d="M${x - bw / 2} ${Y(0)}v${-Math.max(0, h - 4)}q0-4 4-4h${bw - 8}q4 0 4 4v${Math.max(0, h - 4)}z" fill="${r.c || NAVY}" opacity="${r.dim ? .45 : 1}"/><text x="${x}" y="${H - 7}" text-anchor="middle" class="${r.on ? 'k' : ''}">${r.n}</text></g>`; }).join('')}${rows.some(r => r.l != null) ? `<path d="${rows.map((r, i) => (i ? 'L' : 'M') + (L + w * i + w / 2).toFixed(1) + ' ' + Y(r.l).toFixed(1)).join('')}" fill="none" stroke="${RED}" stroke-width="2" stroke-linejoin="round"/>${rows.map((r, i) => `<circle cx="${L + w * i + w / 2}" cy="${Y(r.l)}" r="3.6" fill="${RED}" stroke="${PAPER}" stroke-width="1.6"/>`).join('')}` : ''}</svg></div>`;
}
/* 小さな折れ線 */
export const spark = (v, o = {}) => { const W = 92, H = 26, a = v.slice(-24), lo = Math.min(...a), hi = Math.max(...a, lo + 1e-6), X = i => 3 + i / Math.max(1, a.length - 1) * (W - 6), Y = x => H - 4 - (x - lo) / (hi - lo) * (H - 8); return a.length < 2 ? '' : `<svg class="spk" viewBox="0 0 ${W} ${H}" aria-hidden="true"><path d="${a.map((x, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(x).toFixed(1)).join('')}" fill="none" stroke="${o.c || NAVY}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${X(a.length - 1)}" cy="${Y(a[a.length - 1])}" r="3" fill="${o.c || NAVY}"/></svg>`; };
