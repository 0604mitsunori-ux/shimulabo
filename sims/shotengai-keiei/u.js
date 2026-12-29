// 小さな道具：数の書き方・マッチ箱のラベル・顔・ハンコ・グラフ
import * as D from './data.js'; import * as G from './engine.js';
/* 行の折り目で割れないように、間に見えない印（U+2060）を入れる：「7万円」「10か月」「40軒」。絵の中の字には入れない */
const UN = /\d+分の\d+|\d+万\d+千円|\d+ページ|\d(?:[千万億]?(?:円|人|か月|か所|年|軒|位|番目|番|枚|本|坪|メートル|センチ|週間|件|％|%|点|台|歳|社|つ|個|倍|日|分|回|週|月|字|足|時|票|割|丁目|番地))+/g;
const GL = /ましょう|その月のうちに|その月|その日|その店|その人|この月|この通り|みどり|でしょう|ふつう|もどる|もどり|もどっ|もどら|そろそろ|いちばん|きれい|コンサルタント 長澤|となり|はじめて|はじめの|まるごと|のこす|のこり|のこっ|つづく|つづけ|つづき|ひとり|みんな|からだ|ゆっくり|おはよう|ありがとう|おたがい|お客さん|くれる人|さがして|ふえる|へらす|かかる|かかり|シャッター|アーケード|商店街|理事長|組合|総会|見つけてもらう|貸してもいい|やめたい|やめる人|しごと|おまかせ|にぎやか|さみしい|あいさつ|のこさ|のこし|もどし|もどす|なぜか|におい|にこにこ|とどい|とどか|とどき|とどけ|とどく|いそが|いそい|はしご|はさま|はさみ|はさん|かごに|かごの|のびた|のびて|のびな|とおり|ねこの|ねこが|ねこは|はしっこ|はしから|はしまで|はしの|うつっ|うつり|はなれ|はなさ|のき先|のぞき|のぞく|のぞい|はずれ|はずかし|ぶあつい|はちまき|はきもの|はき出|はき残|のぼっ|のぼり|むこう|はたいて|あふれ|はこぶ|はこん|たこ焼き|はかっ|はかり|なやみ|なやん|にげる|にげた|たたん|くつひも|とび上|とびら|もちつき|よそっ|よその|こおっ|はたらく|たぶん|のどあめ|にぎっ|にぎわ|にじん|はみ出|はちうえ|かわかし|くやし|うなず|くつみがき|とこ屋|はげまし|ひとまず|たのみ|たのむ|たのん|みがい|みがく|うちが|うちの|うちは|おにぎり|さいご|おばあちゃん|おじいちゃん|さがさ|さがす|さがし|ながい|まちがい|まちがっ|かたづけ|くらして|ならん|ならぶ|すわっ|すわる|たしかめ|じゃあ|部長|おどろ|めがね|いびき|あなた|もめた|もめて|ぞうきん|のせて|のせた|もちが|北がわ|南がわ|内がわ|外がわ|両がわ|なおし|なおす|買い物かご|絵はがき|もう1ぱい|うその|明るい|笑い声|せともの|だがし|親たち|スーパー|国会図書館|中小企業|実態|調査|報告書|フォーラム|担当者|関する|議案書|事業承継|パネル調査|経営指標|廃業|立地環境|社会科学|和歌山|東京都|大子町|講演会|たくわえ|半分ずつ|あそこ|がくん|すみの|たこが|たこの|たこだ/g;
export const wj = h => String(h).replace(/>([^<]{2,})</g, (t, x, i, a) => { const d = /[\d・]/.test(x), g = x.replace(GL, m => [...m].join('\u2060')); if ((!d && g === x) || /<(text|tspan)[^>]*$/.test(a.slice(Math.max(0, i - 220), i))) return t; return `>${d ? g.replace(UN, m => [...m].join('\u2060')).replace(/・(?!\u200b)/g, '・\u200b') : g}<`; });
export const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
export const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export const n0 = n => Math.round(n).toLocaleString('ja-JP'), yen = n => (n < 0 ? '−' : '') + n0(Math.abs(n)) + '円', sgn = n => (n < 0 ? '−' : '＋') + n0(Math.abs(n));
export const man = n => { const a = Math.abs(n), s = a >= 1e8 ? (Math.round(a / 1e6) / 100) + '億円' : a >= 1e6 ? n0(a / 1e4) + '万円' : a >= 1e4 ? (Math.round(a / 1e3) / 10) + '万円' : n0(a) + '円'; return (n < 0 ? '−' : '') + s; };
/* 万円の数（1200 → 1,200万円／12000 → 1.2億円） */
export const manY = y => y >= 1e4 ? (Math.round(y / 100) / 100) + '億円' : n0(y) + '万円';
export const pct = x => Math.round(x * 100) + '%', cl = G.clamp, last = S => S.last || null, sei = p => String(p?.n ?? p).split(' ')[0];
export const dateOf = m => `${G.year(m)}年${G.month(m)}月`, ymN = m => m >= 12 ? `${Math.floor(m / 12)}年${m % 12 ? m % 12 + 'か月' : ''}` : `${Math.max(0, m)}か月`;
export const short = n => n;   /* 街の名前は、国の表のまま（新潟市西区） */
/* 「」の中の「」を、『』に */
export const kq = t => /^「[^「」]*」$/.test(t) ? t : `「${t.replace(/「/g, '『').replace(/」/g, '』')}」`;
/* 番地：1丁目 北3番 */
export const adr = id => { const x = id % 20; return `${x < 10 ? 1 : 2}丁目 ${id < 20 ? '北' : '南'}${x % 10 + 1}番`; };
export const kn = k => D.KIND[k]?.n || '店';

/* ── マッチ箱のラベル ── img/labels.webp は、小さいラベルを12列にならべた1枚。大きいのは img/l_鍵.webp */
export const LK = 'yao uo niku sozai tofu kome sake kanbutsu wagashi pan keki cha dagashi kusuri kesho drug yofuku gakufuku gofuku kutsu geta kaban futon kagu kanamono toki denki jitensha hana zakka hon bungu omocha tokei megane shashin furugi gacha riyo biyo kuri seikotsu inkan kaitori smaho sento shokudo soba ramen kissa coffee kara sekai izaka yaki beer juku guest tana kitchen day kodomo cowork mujin ginko super kaijo shut hiro ie work ok'.split(' ');
const LI = Object.fromEntries(LK.map((k, i) => [k, i]));
export const lbPos = k => { const i = LI[k] ?? LI.shut; return `--x:${i % 12};--y:${Math.floor(i / 12)}`; };
export const LB = (k, c = '') => `<span class="lb ${c}" style="${lbPos(k)}"></span>`;
export const LBB = (k, c = '') => `<span class="lbb ${c}" style="background-image:url(img/l_${k}.webp)"></span>`;
/* 顔。鍵は mo3・ky0・na_2 など。'me' は、あなた */
export const PT = (k, c = '') => `<span class="pt ${c}${String(k).endsWith('~') ? ' mr' : ''}" style="background-image:url(img/${String(k).replace('~', '')}.webp)"></span>`;
export const OW = { na: 'na', ma: 'ma', ka: 'ka' };
/* あなた：0おだやか 1大きく笑う 2つかれ 3通帳を見て青ざめる 4倒れそう 5うれし泣き */
export const ownerFace = (S, i) => `${OW[S.cfg.who]}_${i ?? (S.cash < 0 ? 3 : S.own.hp < 14 ? 4 : S.own.hp < 38 ? 2 : S.last && S.last.open > S.last.hist0 ? 1 : 0)}`;
export const faceOf = (S, p) => p?.f === 'me' ? ownerFace(S) : p?.f || 'ky_0';
export const lotFace = (S, l) => l.me || l.home ? ownerFace(S) : l.why === 'tokei' ? 'ky_1' : faceOf(S, l.p);
/* ハンコ：味方になった人の名字が、赤い丸で押される */
export const HAN = (t, c = '') => { const s = [...String(t)].slice(0, 3); return `<span class="han n${s.length} ${c}" aria-label="${esc(t)}"><i>${s.map(esc).join('</i><i>')}</i></span>`; };
/* 部品 */
export const seg = (items, cur, a, c = '') => `<div class="seg ${c}">${items.map(([k, t, s, dis]) => `<button data-a="${a}|${k}" aria-pressed="${String(k) === String(cur)}"${dis ? ' disabled' : ''}><span>${t}</span>${s ? `<small>${s}</small>` : ''}</button>`).join('')}</div>`;
export const h3 = (t, s = '') => `<h3><span>${t}</span>${s ? `<small>${s}</small>` : ''}</h3>`;
export const sec = (t, body, c = '', id = '', s = '') => `<section class="sc ${c}"${id ? ` id="${id}"` : ''}><h2><span>${t}</span>${s ? `<small>${s}</small>` : ''}</h2><div class="in">${body}</div></section>`;
export const subs = (a, cur, L) => `<div class="subs" role="tablist">${L.map(([k, t, n]) => `<button role="tab" data-a="${a}|${k}" aria-selected="${k === cur}">${t}${n ? `<em>${n}</em>` : ''}</button>`).join('')}</div>`;
export const src = (k, t = '実データ') => `<button class="src" data-a="src|${k}" aria-label="出どころを見る">${t}</button>`;
/* 信頼のめもり（0〜100）。60の線＝味方 */
export const TRB = (v, o = {}) => `<span class="trb${v >= 60 ? ' al' : ''}" style="--w:${cl(v, 0, 100)}%${o.w0 != null ? `;--w0:${cl(o.w0, 0, 100)}%` : ''}" role="img" aria-label="信頼 ${Math.round(v)}。60で味方"><i></i>${o.need ? `<u style="left:${o.need}%"></u>` : ''}<b></b></span>`;
/* 足あと（歩ける回数） */
export const FT = (n, mx = 0) => `<span class="fts" role="img" aria-label="足 ${n}">${Array.from({ length: Math.max(mx, n) }, (_, i) => `<i class="${i < n ? '' : 'x'}${i % 2 ? ' r' : ''}"></i>`).join('')}</span>`;
export const ftc = n => `<span class="ftc"><i></i>${n}</span>`;
export const prefOf = (C, row) => C.prefs?.[+String(row.code).slice(0, 2) - 1];

export const SKY = '#2a78a8', RED = '#d8432b', PAPER = '#f7efdc', INK = '#1f2328', GRID = '#dccfb2', SUB = '#5d5a50';
/* 歩く人6種の色（図の検査ずみ。いつもこの順・この色。名前の字も、いっしょに出す） */
export const WC = { kin: '#2a78a8', kazo: '#d8432b', hatara: '#2e8b57', gaku: '#c98f00', kanko: '#6b4bb0', yoru: '#c7567e' };
/* 街灯の数＝通帳の残り */
export const lampsOf = c => c <= 0 ? 0 : Math.max(1, Math.min(20, Math.round(20 * (1 - Math.exp(-c / 700000)))));

const nice = v => { const p = 10 ** Math.floor(Math.log10(v)), f = v / p; return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * p; };
const nar = () => (globalThis.innerWidth || 1200) < 900;
/* 組合の通帳のグラフ。0円より下は赤。先は、いまのままの見こみ（点線） */
export function cashChart(S, o = {}) {
  const W = o.w || (nar() ? 340 : 470), H = o.h || 178, L = 52, R = 70, T = 16, B = 25, all = [{ m: 0, c: S.cash0 }, ...S.hist.map(h => ({ m: h.m + 1, c: h.cash }))], P = o.all ? all : all.slice(-25), e = P[P.length - 1]; if (!S.over && all.length > 1) e.c = S.cash; else if (all.length === 1) e.c = S.cash;
  let pj = null; if (!o.all && !S.over) { const r = G.runway(S), k = Math.min(12, r); const q = proj(S, k); pj = { m: e.m + k, c: q[q.length - 1], L: q, z: r <= 12 }; }
  const x0 = P[0].m, x1 = Math.max(x0 + 6, pj ? pj.m : e.m), lo = Math.min(0, ...P.map(p => p.c), ...(pj ? pj.L : [])), hi = Math.max(3e5, ...P.map(p => p.c), ...(pj ? pj.L : [])), st = nice((hi - lo) / 3), y0 = Math.floor(lo / st) * st, y1 = Math.ceil(hi / st) * st;
  const X = m => L + (m - x0) / (x1 - x0) * (W - L - R), Y = c => T + (y1 - c) / (y1 - y0) * (H - T - B), z = Y(0), d = P.map((p, i) => (i ? 'L' : 'M') + X(p.m).toFixed(1) + ' ' + Y(p.c).toFixed(1)).join(''), ar = d + `L${X(e.m)} ${z}L${X(x0)} ${z}Z`, id = 'c' + (o.all ? 'a' : 'n');
  let g = ''; for (let v = y0; v <= y1 + 1; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${Math.abs(v) < 1 ? INK : GRID}"/><text x="${L - 7}" y="${Y(v) + 4}" text-anchor="end">${Math.abs(v) < 1 ? '0円' : Math.abs(v) >= 1e8 ? +(v / 1e8).toFixed(1) + '億' : n0(v / 1e4) + '万'}</text>`;
  const step = x1 - x0 > 60 ? (W < 400 ? 48 : 24) : x1 - x0 > 26 ? 12 : x1 - x0 > 16 ? 6 : 3; let py = 0; for (let m = Math.ceil(x0 / step) * step; m <= x1; m += step) if (X(m) < W - R + 2) { const ny = G.year(m) !== py; py = G.year(m); g += `<text x="${X(m)}" y="${H - 6}" text-anchor="middle">${step >= 24 ? G.year(m) + '年' : ny ? `${String(G.year(m)).slice(2)}年${G.month(m)}月` : G.month(m) + '月'}</text>`; }
  const hv = P.map(p => { const w = (W - L - R) / Math.max(6, x1 - x0); return `<g class="hv" data-tip="${p.m ? dateOf(p.m - 1) + 'の終わり' : 'はじめの日'}|${yen(p.c)}"><rect x="${X(p.m) - Math.max(w, 6) / 2}" y="${T}" width="${Math.max(w, 6)}" height="${H - T - B}" fill="transparent"/><circle cx="${X(p.m)}" cy="${Y(p.c)}" r="4.5" fill="${p.c < 0 ? RED : SKY}" stroke="${PAPER}" stroke-width="2"/></g>`; }).join('');
  return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="組合の通帳の動き。いま${yen(S.cash)}"><defs><clipPath id="${id}u"><rect x="0" y="0" width="${W}" height="${z}"/></clipPath><clipPath id="${id}d"><rect x="0" y="${z}" width="${W}" height="${H - z}"/></clipPath></defs>${g}<path d="${ar}" fill="${SKY}" opacity=".16" clip-path="url(#${id}u)"/><path d="${ar}" fill="${RED}" opacity=".2" clip-path="url(#${id}d)"/><path d="${d}" fill="none" stroke="${SKY}" stroke-width="2.2" stroke-linejoin="round" clip-path="url(#${id}u)"/><path d="${d}" fill="none" stroke="${RED}" stroke-width="2.4" stroke-linejoin="round" clip-path="url(#${id}d)"/>${pj ? `<path d="${pj.L.map((c, i) => (i ? 'L' : 'M') + X(e.m + i).toFixed(1) + ' ' + Y(c).toFixed(1)).join('')}" fill="none" stroke="${SUB}" stroke-width="1.6" stroke-dasharray="6 4"/>${pj.z ? `<circle cx="${X(pj.m)}" cy="${Y(pj.c)}" r="5" fill="${RED}" stroke="${PAPER}" stroke-width="2"/><text class="k" x="${X(pj.m) + 9}" y="${z - 5}">${dateOf(e.m + G.runway(S) - 1)}</text><text x="${X(pj.m) + 9}" y="${z + 9}">に0円</text>` : ''}` : ''}<circle cx="${X(e.m)}" cy="${Y(e.c)}" r="4.5" fill="${e.c < 0 ? RED : SKY}" stroke="${PAPER}" stroke-width="2"/><text class="k" x="${X(e.m) + (pj && X(e.m) > L + 46 ? 0 : 8)}" y="${Y(e.c) + (Y(e.c) - 9 < T + 6 ? 18 : -9)}" text-anchor="${pj && X(e.m) > L + 46 ? 'middle' : 'start'}">${man(e.c)}</text>${hv}</svg></div>`;
}
/* このまま何もしない時の、通帳の先 */
export function proj(S, k) { const X = { ...S, loans: S.loans.map(l => ({ ...l })) }, L = [S.cash]; let c = S.cash; for (let i = 0; i < k; i++) { X.m = S.m + i; const q = G.moneyOf(X, G.month(X.m)); c += q.inc - q.exp; for (const r of S.recv) if (r.m === X.m) c += r.n; for (const l of X.loans) l.b = Math.max(0, l.b - l.p / l.n); L.push(c); } return L; }
/* 折れ線（開いている店・歩いた人など）。1本だけ */
export function lineChart(P, o = {}) {
  const W = o.w || (nar() ? 340 : 470), H = o.h || 130, L = 44, R = 56, T = 14, B = 24, lo = o.lo ?? 0, hi0 = Math.max(o.hi || 0, ...P.map(p => p.v), 1), st = nice((hi0 - lo) / 3), y1 = Math.ceil(hi0 / st) * st, x0 = P[0].m, x1 = Math.max(x0 + 6, P[P.length - 1].m), X = m => L + (m - x0) / (x1 - x0) * (W - L - R), Y = v => T + (y1 - v) / (y1 - lo) * (H - T - B), f = o.f || n0, e = P[P.length - 1], c = o.c || SKY; let g = '';
  for (let v = lo; v <= y1 + 1e-9; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v === lo ? INK : GRID}"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end">${f(v)}</text>`;
  const step = x1 - x0 > 60 ? (W < 400 ? 48 : 24) : x1 - x0 > 20 ? 12 : 3; for (let m = Math.ceil(x0 / step) * step; m <= x1; m += step) g += `<text x="${X(m)}" y="${H - 6}" text-anchor="middle">${step >= 12 ? G.year(m) + '年' : G.month(m) + '月'}</text>`;
  const w = (W - L - R) / Math.max(6, x1 - x0); return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(o.t || '')}">${g}<path d="${P.map((p, i) => (i ? 'L' : 'M') + X(p.m).toFixed(1) + ' ' + Y(p.v).toFixed(1)).join('')}" fill="none" stroke="${c}" stroke-width="2.2" stroke-linejoin="round"/>${P.map(p => `<g class="hv" data-tip="${dateOf(p.m)}|${f(p.v)}${o.u || ''}"><rect x="${X(p.m) - w / 2}" y="${T}" width="${Math.max(w, 5)}" height="${H - T - B}" fill="transparent"/><circle cx="${X(p.m)}" cy="${Y(p.v)}" r="4.5" fill="${c}" stroke="${PAPER}" stroke-width="2"/></g>`).join('')}<circle cx="${X(e.m)}" cy="${Y(e.v)}" r="4.5" fill="${c}" stroke="${PAPER}" stroke-width="2"/><text class="k" x="${X(e.m) + 8}" y="${Y(e.v) + 4}">${f(e.v)}${o.u || ''}</text></svg></div>`;
}
/* 20か所の、前を通る人の数。a＝いま、b＝こうなる（見こみ） */
export function walkChart(a, b, o = {}) {
  const W = nar() ? 340 : 470, H = 128, L = 40, R = 8, T = 16, B = 24, hi = Math.max(60, ...a, ...(b || [])) * 1.06, st = nice(hi / 3), y1 = Math.ceil(hi / st) * st, w = (W - L - R) / 20.8, X = x => L + x * w + (x > 9 ? .8 * w : 0), Y = v => T + (1 - v / y1) * (H - T - B); let g = '';
  for (let v = 0; v <= y1 + 1e-9; v += st) g += `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" stroke="${v ? GRID : INK}"/><text x="${L - 6}" y="${Y(v) + 4}" text-anchor="end">${n0(v)}</text>`;
  return `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="場所ごとの、前を通る人の数">${g}${a.map((v, x) => { const h = Y(0) - Y(v), n = b ? b[x] : v, up = b && n > v + .5, dn = b && n < v - .5, on = o.at === x; return `<g data-tip="${x < 10 ? 1 : 2}丁目 ${x % 10 + 1}番の前|${n0(n)}人／日"><rect x="${X(x)}" y="${T}" width="${w}" height="${H - T - B}" fill="${on ? '#f2b63233' : 'transparent'}"/><rect x="${X(x) + 1.5}" y="${Y(Math.min(v, n))}" width="${w - 3}" height="${Y(0) - Y(Math.min(v, n))}" fill="${SKY}"/>${up ? `<rect x="${X(x) + 1.5}" y="${Y(n)}" width="${w - 3}" height="${Math.max(0, Y(v) - Y(n) - 1.5)}" fill="${RED}"/>` : dn ? `<rect x="${X(x) + 2}" y="${Y(v)}" width="${w - 4}" height="${Math.max(0, Y(n) - Y(v))}" fill="none" stroke="${SUB}" stroke-dasharray="3 2"/>` : ''}</g>`; }).join('')}<text x="${X(0)}" y="${H - 7}">駅がわ</text><text x="${X(9) + w * 1.4}" y="${H - 7}" text-anchor="middle">広場</text><text x="${W - R}" y="${H - 7}" text-anchor="end">住宅がわ</text></svg></div>`;
}
/* 小さな折れ線 */
export const spark = (v, o = {}) => { const W = 92, H = 26, a = v.slice(-24), lo = Math.min(...a), hi = Math.max(...a, lo + 1e-6), X = i => 3 + i / Math.max(1, a.length - 1) * (W - 6), Y = x => H - 4 - (x - lo) / (hi - lo) * (H - 8); return a.length < 2 ? '' : `<svg class="spk" viewBox="0 0 ${W} ${H}" aria-hidden="true"><path d="${a.map((x, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(x).toFixed(1)).join('')}" fill="none" stroke="${o.c || SKY}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/><circle cx="${X(a.length - 1)}" cy="${Y(a[a.length - 1])}" r="3" fill="${o.c || SKY}"/></svg>`; };
/* 歩く人の内わけの帯。字と順番でも分かるように */
export const mixBar = m => `<div class="mix" role="img" aria-label="${D.WS.map(s => D.WALK[s].s + pct(m[s])).join('、')}">${D.WS.filter(s => m[s] > .012).map(s => `<i style="flex:${m[s]};background:${WC[s]}" data-tip="${D.WALK[s].n}|${pct(m[s])}"></i>`).join('')}</div><ul class="lg">${D.WS.map(s => `<li><i style="background:${WC[s]}"></i>${D.WALK[s].s} <b>${pct(m[s])}</b></li>`).join('')}</ul>`;
