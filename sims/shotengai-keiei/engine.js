// 商店街の計算。画面には触らない（Nodeでも動く）。運は「種＋月＋店の番号」から作るので、判断を変えても運の並びはずれない。
// いちばんの芯：①人は入口から歩き、閉まった店が続く所で引き返す ②シャッターは1枚ずつ、わけがちがう ③店はもうかっていても、つぐ人がいなければ閉まる ④理事長は命令できない。信頼だけが、力になる
import * as D from './data.js';
import { EVENTS } from './events.js';
import { nameK } from './namae.js';
/* 強さの合わせ（bal.mjs で、くらべて決めた） */
export const BAL = { funba: 9, soft: .75, hzt: .0035, sotsu: .007, mdh: .85, cnd: .6, trv: 2.6, cms: .5, sat: 1, ...(globalThis.BAL || {}) };
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const sig = x => 1 / (1 + Math.exp(-x));
export function rnd(seed, ...k) {
  let h = 2166136261 ^ seed; const s = k.join('|');
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); h ^= h >>> 15; h = Math.imul(h, 0x27d4eb2d); h ^= h >>> 15;
  return (h >>> 0) / 4294967296;
}
export const pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];
export const wpick = (L, r) => { let t = 0; for (const x of L) t += x[1]; r *= t; for (const x of L) if ((r -= x[1]) <= 0) return x[0]; return L[L.length - 1]?.[0]; };
export const R1000 = n => Math.round(n / 1000) * 1000, R1E4 = n => Math.round(n / 1e4) * 1e4, R100 = n => Math.round(n / 100) * 100, R10 = n => Math.round(n / 10) * 10;
export const month = m => ((m + D.START.mo - 1) % 12 + 12) % 12 + 1, year = m => D.START.y + Math.floor((m + D.START.mo - 1) / 12);
export const infl = (m, r) => Math.pow(1 + r, m / 12);
export const shortOf = n => n.replace(/^(.+?)市(.+区)$/, '$2').replace(/(.{2,})(市|区|町|村)$/, '$1');
const CATS = Object.keys(D.CAT), WS = D.WS;

/* ── 街 ── c＝{name,pref,pop,old,kid,young,day,lc,inc,wage,tour,rain,yuki,sho,…}（cities.json の1行を、名前つきにした物） */
export function market(c, loc) {
  const L = D.LOC[loc], pop = c.pop || 60000, big = clamp(Math.log10(pop / 60000), -1.2, 1.4), day = c.day || 1, lc = c.lc || 80000;
  const sz = Math.pow(10, big * .13), M0 = {}; for (const s of WS) M0[s] = L.men[s] * sz * (s === 'kin' ? Math.pow(clamp((c.old || .29) / .3, .6, 1.6), .5) : s === 'kazo' ? Math.pow(clamp((c.kid || .115) / .115, .5, 1.6), .6) : s === 'hatara' ? Math.pow(clamp(day, .75, 5), .22) : s === 'gaku' ? Math.pow(clamp((c.young || .045) / .045, .5, 1.8), .4) : s === 'kanko' ? Math.pow(clamp(c.tour ?? 1, .4, 3), .4) : 1);
  const kc = clamp(Math.pow(lc / 90000, .16), .74, 1.7), kw = (c.wage || 1120) / 1120;
  return { code: c.code, name: c.name, short: shortOf(c.name), pref: c.pref, pop, old: c.old || .29, big, M0, kc, kw, rent: R1000(56000 * kc * L.ch), shr: c.shr ?? .008, rain: c.rain ?? .3, yuki: c.yuki || 0, sho: c.sho ?? null, loc, buy: L.buy * Math.pow(clamp((c.inc || 330) / 330, .75, 1.6), .25) };
}

/* ── 人と店を作る ── */
const band = a => a >= 63 ? 'o' : a >= 40 ? 'm' : 'y';
export function person(S, key, o = {}) {
  const r = k => rnd(S.seed, 'p', key, k), g = o.g || (r('g') < (o.f ?? .42) ? 'f' : 'm'), a = o.a ?? 50, b = band(a), used = S.used ||= {};
  let sei = o.sei; if (!sei) { let i = Math.floor(r('s') * D.SEI.length), n = 0; while (used['s' + i] && n++ < D.SEI.length) i = (i + 7) % D.SEI.length; used['s' + i] = 1; sei = D.SEI[i]; }
  const pool = D.MEI[b === 'o' ? (g === 'f' ? 'fo' : 'mo') : b === 'm' ? (g === 'f' ? 'fm' : 'mm') : g === 'f' ? 'fy' : 'my'], n = o.mei || pick(pool, r('n')), key2 = g + b, F = D.FACES[key2], u = used['f' + key2] ||= [], rot = L => { const s = Math.floor(r('f') * L.length); return [...L.slice(s), ...L.slice(0, s)]; }, want = (D.FK[o.k] || '').split(' ').filter(x => x.slice(0, 2) === key2).map(x => +x[2]), ord = [...rot(want), ...rot([...Array(F).keys()].filter(i => !want.includes(i) && !D.NOF.includes(key2 + i)))];
  let f = o.fi ?? ord.find(i => !u.includes(i)); if (f == null) { u.length = 0; used['r' + key2] = (used['r' + key2] || 0) + 1; f = ord[0]; } if (o.fi == null) u.push(f); /* 同じ顔の2人目は、左右を逆に */
  return { n: sei + ' ' + n, g, a, f: key2 + f + (o.fi == null && (used['r' + key2] || 0) % 2 ? '~' : ''), ch: o.ch || wpick([['pri', 14], ['men', 14], ['old', 16], ['new', 10], ['shy', 15], ['loud', 11], ['kind', 12], ['num', 8]], r('c')) };
}
export const sei = p => p.n.split(' ')[0];
const oldName = (S, k, p, r) => { const t = D.TAIL[k] || '商店', s = sei(p); return k === 'sento' ? pick(['松の湯', '鶴の湯', '朝日湯'], r) : k === 'ramen' ? s + '軒' : k === 'ginko' || k === 'super' ? t : s + t; };
export const newName = (S, k, key) => { const L = D.NEWN[k]; if (!L) return null; const u = S.used ||= {}, i0 = Math.floor(rnd(S.seed, 'nn', key) * L.length); for (let j = 0; j < L.length; j++) { const i = (i0 + j) % L.length; if (!u['n' + k + i]) { u['n' + k + i] = 1; return L[i]; } } return null; };
export const hasLive = k => !['ginko', 'super', 'sento', 'kaijo'].includes(k);
const REP = { inai: .5, mada: .3, amamori: .3, nimotsu: .2 };
export function whyFor(S, id, live, used = [], salt = '', fresh = 0) { const W = Object.entries(D.WHYW[live ? 'live' : 'away']).map(([k, w]) => [k, w * Math.pow(REP[k] || .05, used.filter(u => u === k).length) * (fresh ? { komaranai: .25, mada: 2.2, uchi: .1, tooi: .1, amamori: .5, omoide: .6 }[k] ?? 1 : 1)]); return wpick(W, rnd(S.seed, 'why', id, salt)); }
export const trust0 = (S, ch, id) => clamp(27 + .8 * D.WHO[S.cfg.who].tr + D.CHAR[ch].tr + 24 * (rnd(S.seed, 'tr0', id) - .45), 5, 72);

function genLots(S) {
  const rows = D.START_LOTS[S.cfg.loc], out = [], whys = []; let open = 0;
  for (let id = 0; id < 40; id++) {
    const x = id % 20, s = id < 20 ? 0 : 1, [k, o] = rows[s].split(' ')[x].split('.'), K = D.KIND[k], r = n => rnd(S.seed, 'lot', id, n), isO = o === 'o', me = isO && k === 'niku' && S.cfg.who === 'na', home = k === 'geta' && !isO && S.cfg.who === 'ka', hon = k === 'ginko' || k === 'super';
    const ten = isO && K.nw && r('t') < .62 || (isO && r('t') < .16 && !me), a = me ? 36 : home ? 62 : k === 'tokei' ? 79 : hon ? Math.round(27 + 22 * r('a')) : isO ? Math.round(clamp(K.age + 16 * (r('a') - .5), 24, 86)) : Math.round(clamp(76 + 16 * (r('a') - .45), 58, 89)), live = isO ? (!ten && r('v') < .66) : hasLive(k) && r('v') < .66;
    const p = me ? { n: S.me.n, g: 'f', a, f: 'me', ch: 'kind' } : home ? { n: S.me.n, g: 'm', a, f: 'me', ch: 'num' } : person(S, id, { k: hon ? 'honbu' : k, a, ch: hon ? 'num' : undefined, f: hon ? .38 : ['uo', 'niku', 'sake', 'kome', 'riyo', 'tofu', 'kanamono', 'denki', 'jitensha', 'ramen', 'tokei'].includes(k) ? .16 : ['kesho', 'yofuku', 'hana', 'biyo', 'kissa', 'dagashi', 'gofuku'].includes(k) ? .82 : .42, g: k === 'tokei' ? 'm' : undefined });
    const L = { id, x, s, k, st: isO ? 'open' : 'shut', nm: oldName(S, k, p, r('nm')), old: isO ? .25 + .35 * r('o') : .5 + .45 * r('o'), own: ten ? 0 : 1, live: live || me ? 1 : 0, art: 0, w: K.w || r('w') < .35 ? 1 : 0, p, tr: 0, md: 0, nak: 0, q: 0, sv: 0, heir: 0, mem: 1, gm: 0, m0: 0, vm: -9, vn: 0 };
    L.tr = me || home ? 100 : trust0(S, p.ch, id); L.own = ten ? 0 : 1; L.gm = r('gm') < .22 ? .5 : 0;
    if (isO) { open++; L.md = clamp(46 + 22 * (r('md') - .5), 20, 80); L.q = clamp(50 + 26 * (r('q') - .4), 32, 82); L.nak = K.kk * (.66 + .68 * r('nk')); L.sv = Math.round((ten ? 60 : 150) * (.5 + r('sv'))); L.heir = me ? 1 : r('h') > K.nh ? 1 : r('h2') < .33 ? 2 : 0; L.mem = K.nw && r('mb') < .45 || K.nh === 1 ? 0 : r('mb') < .06 ? 0 : 1; L.m0 = -Math.round((ten ? 30 : 380) * (.4 + r('ms'))); if (me) { L.me = 1; L.md = 72; L.nak = K.kk * 1.05; L.q = 62; L.mem = 1; } if (ten) { L.rent = R1000(S.mk.rent * (.8 + .5 * r('rt'))); L.o = person(S, 'o' + id, { k: 'ooya', a: Math.round(60 + 24 * r('oa')) }); L.o.tr = trust0(S, L.o.ch, 'o' + id); } }
    else { L.m0 = -Math.round(14 + 190 * r('ms')); L.know = 0; L.mem = r('mb') < .34 && live ? 1 : 0; L.why = k === 'tokei' ? 'tokei' : hon ? 'honbu' : home ? 'nimotsu' : whyFor(S, id, live, whys); whys.push(L.why); if (L.why === 'honbu') { L.live = 0; L.mem = 0; L.tr = 30; } if (home) { L.home = 1; L.know = 1; L.live = 0; } if (k === 'uo') { L.m0 = -22; L.live = 1; L.why = 'ue'; } if (k === 'tokei') { L.live = 1; L.mem = 1; L.tr = 30; } L.rent = R1000(S.mk.rent * (L.why === 'yachin' ? 1.9 : .85 + .5 * r('rt'))); L.md = 40; }
    out.push(L);
  }
  return out;
}

/* ── はじまり ── */
export function newGame(o, city) {
  const w = D.WHO[o.who], S = { v: 1, seed: o.seed, m: 0, tick: 0, cfg: { ...o }, used: {}, me: { n: o.me || { na: '石田 奈緒', ma: '真鍋 亮', ka: '桂 清志' }[o.who], g: w.g, a: w.a } };
  S.mk = market(city, o.loc); S.len = 20; S.lots = genLots(S);
  Object.assign(S, {
    cash: 640000, loans: [], recv: [], pol: { kaihi: 0, akari: 1, soji: 1, yoru: 0, todoke: 0, card: 0, pt: 0, hoso: 0, jimu: 0, boshu: 0, banso: 0, kata: '', ms: {} }, own: { id: 'me', hp: w.hp, web: w.web, doc: w.doc, idea: w.idea }, ft: 0,
    roof: { st: 'old', wear: 63, ten: -20 }, th: { bench: 0, toilet: 0, flag: 0, cam: 0, tile: 0, hiroba: 0, mon: 0, led: 0, chari: .5 }, air: 33, clean: 44, kt: 0, lv: { meo: 6, review: 0, hp: 0, seo: 0, llmo: 0, sns: 0, chira: 0, kanban: 0 },
    proj: [], plan: null, evm: {}, cands: [], csn: 0, vt: {}, mods: [], ev: [], done: {}, evN: {}, once: [], hist: [], red: 0, over: null, log: [], flags: {}, news: [], last: null, rv: genRivals(o.loc, o.seed, S.mk), cnt: { open: 0, tsugu: 0, close: 0, okuru: 0 },
  });
  S.V0 = varietyOf(S); S.X0 = rivalX(S, 0); S.W0 = null; S.W0 = flow(S).tot; S.ft = feetOf(S); S.cash = R1E4(800000 * (.96 + .08 * rnd(o.seed, 'cs'))); S.cash0 = S.cash; S.open0 = openN(S); S.start = S.lots.map(l => [l.k, l.st, l.nm]);
  S.ev = genEvents(S); return S;
}

/* したくの画面で出す、はじまりの「1日に歩く人」 */
const W0C = {}; export const walk0 = (city, loc) => W0C[city.code + loc + city.pop] ||= Math.round(flow(newGame({ seed: 7, loc, who: 'ma', name: '' }, city)).tot);

/* ── ならび・数 ── */
export const isOpen = l => l.st === 'open', opens = S => S.lots.filter(isOpen), openN = S => { let n = 0; for (const l of S.lots) if (l.st === 'open') n++; return n; };
export const inS = (S, l) => l.x >= (S.from || 0) && l.x < (S.from || 0) + S.len;                 // 短くした時、屋根の下に入っているか
export const isDead = l => l.st === 'shut' || l.st === 'ok' || l.st === 'work';
export const shuts = S => S.lots.filter(l => l.st === 'shut' || l.st === 'ok');
export const members = S => S.lots.filter(l => l.mem), allies = S => S.lots.filter(l => l.tr >= 60 && l.p && !l.me && !l.home), payers = S => S.lots.filter(l => l.mem && l.st === 'open' && !(l.nop > S.m));
export const lotOf = (S, id) => S.lots[id];
export const hrOf = (S, l) => { const h = D.KIND[l.k].hr, y = S.pol.yoru; return l.yr && y && h < 21 ? h + (y === 2 ? 1.4 : .35) : h; };
export const mod = (S, k, v, mon, why) => S.mods.push({ k, v, to: S.m + mon, why }), mget = (S, k) => { let a = 1; for (const x of S.mods) if (x.k === k && S.m < x.to) a *= x.v; return a; }, msum = (S, k) => S.mods.reduce((a, b) => b.k === k && S.m < b.to ? a + b.v : a, 0);
export const pay = (S, n, label) => { n = Math.round(n); S.cash -= n; S.once.push([label, -n]); }, gain = (S, n, label) => { n = Math.round(n); S.cash += n; S.once.push([label, n]); };
export const hpAdd = (S, n) => { S.own.hp = clamp(S.own.hp + n, 0, 100); }, airAdd = (S, n) => { S.air = clamp(S.air + n, 0, 100); }, trAdd = (l, n) => { if (!l || l.me || l.home) return; l.tr = clamp(l.tr + (n > 0 ? n * clamp(1.25 - l.tr / 110, .18, 1.1) : n), 0, 100); }, trAll = (S, n, f) => { for (const l of S.lots) if (!f || f(l)) trAdd(l, n); };

/* ── ならびの力（そろい）── */
export const SORO = [
  { k: 'sansen', n: '毎日の3品', s: '野菜・魚・肉が、ぜんぶ買える', t: L => ['yao', 'uo', 'niku'].filter(k => L.some(l => l.k === k)).length, need: 3, ws: { kin: 1.14, kazo: 1.12, hatara: 1.03 } },
  { k: 'oyatsu', n: 'おやつの道', s: 'パン・菓子・だがしが、3軒', t: L => L.filter(l => ['pan', 'keki', 'wagashi', 'dagashi', 'gacha', 'cha'].includes(l.k)).length, need: 3, ws: { gaku: 1.1, kazo: 1.08, kanko: 1.08 } },
  { k: 'hiru', n: 'お昼にこまらない', s: '昼に食べられる店が、4軒', t: L => L.filter(l => D.KIND[l.k].c === 'meshi').length, need: 4, ws: { hatara: 1.12, gaku: 1.05, kanko: 1.06 } },
  { k: 'yoko', n: '夜の灯り', s: '夜の店が、4軒', t: L => L.filter(l => D.KIND[l.k].c === 'yoru').length, need: 4, ws: { yoru: 1.24, hatara: 1.05 } },
  { k: 'waka', n: 'はじめる人たち', s: '40歳より若い店主が、5人', t: L => L.filter(l => l.p.a < 41).length, need: 5, ws: { gaku: 1.1, kazo: 1.07, kanko: 1.08 } },
  { k: 'asobi', n: 'より道の道', s: '本・おもちゃ・だがし・子どもの場所が、3軒', t: L => L.filter(l => ['hon', 'omocha', 'dagashi', 'kodomo', 'gacha', 'tana', 'bungu'].includes(l.k)).length, need: 3, ws: { gaku: 1.13, kazo: 1.12 } },
  { k: 'karada', n: '元気の道', s: '薬局・整骨院・デイサービス・体の店が、3軒', t: L => L.filter(l => ['kusuri', 'seikotsu', 'day', 'sento', 'drug'].includes(l.k)).length, need: 3, ws: { kin: 1.13 } },
  { k: 'miyage', n: 'おみやげの道', s: '菓子・お茶・せともの・雑貨が、4軒', t: L => L.filter(l => ['wagashi', 'cha', 'toki', 'zakka', 'kanbutsu', 'gofuku'].includes(l.k)).length, need: 4, ws: { kanko: 1.17 } },
];
export const soroi = S => { const L = opens(S).filter(l => inS(S, l)); return SORO.map(q => ({ ...q, now: q.t(L), on: q.t(L) >= q.need })); };

/* ── 店の元気・品ぞろえ ── */
export const enOf = l => clamp(.52 + .48 * l.md / 58, .5, 1.18) * Math.pow(clamp(l.q, 20, 95) / 58, .42) * (l.yure ? .86 : 1) * (l.wk3 ? .72 : 1);
function varietyOf(S, L = opens(S)) { const G = {}; for (const c of CATS) G[c] = 0; for (const l of L) if (inS(S, l)) { const K = D.KIND[l.k]; G[K.c] += K.g * enOf(l); } const V = {}; for (const s of WS) { let v = 0; for (const c of CATS) v += D.WALK[s].w[c] * (1 - Math.exp(-G[c] / 1.7)); V[s] = v; } return V; }
/* ほかの店（モール・スーパー・ドラッグ・コンビニ・道ぞい・ネット）の強さ */
const RW = { mall: { kin: .16, kazo: .5, hatara: .2, gaku: .5, kanko: .04, yoru: .08 }, sup: { kin: .5, kazo: .42, hatara: .2, gaku: .03, kanko: 0, yoru: 0 }, drug: { kin: .3, kazo: .22, hatara: .12, gaku: .06, kanko: 0, yoru: 0 }, conbi: { kin: .06, kazo: .08, hatara: .3, gaku: .22, kanko: .08, yoru: .08 }, road: { kin: .08, kazo: .22, hatara: .18, gaku: .12, kanko: .06, yoru: .16 }, tonari: { kin: .14, kazo: .12, hatara: .08, gaku: .1, kanko: .2, yoru: .14 }, net: { kin: .1, kazo: .34, hatara: .26, gaku: .28, kanko: .03, yoru: .02 } };
export function genRivals(loc, seed, mk) {
  const r = (...k) => rnd(seed, 'rv', ...k), P = [['mall', 'モール', loc === 'mati' ? 1.25 : 1], ['sup', 'スーパー', 1], ['sup', 'スーパー', .7], ['drug', 'ドラッグストア', .8], ['drug', 'ドラッグストア', .6], ['conbi', 'コンビニ', .8], ['conbi', 'コンビニ', .7], ['road', '道ぞいの店', .8], ['tonari', 'となりの商店街', .7]], N = { mall: ['ひろびろモール', 'グランド大通り', 'みらいモール'], sup: ['スーパーまるだい', 'フレッシュ北', 'マルシンプ', 'まいにち館'], drug: ['ドラッグにこ', 'くすりの大きな店', 'ドラッグみどり'], conbi: ['コンビニ あさひ前', 'コンビニ 橋のそば', 'コンビニ 駅の横'], road: ['道ぞいの食堂街', 'バイパスの大型店'], tonari: ['となり本町', '川向こう銀座'] }, u = {};
  return P.map(([kind, , w], i) => { const L = N[kind], j = (Math.floor(r(kind) * L.length) + (u[kind] = (u[kind] ?? -1) + 1)) % L.length; return { id: 'r' + i, kind, n: L[j], pow: w * (.8 + .4 * r('p', i)), ang: 6.28 * ((i * .37 + r('a')) % 1), d: kind === 'mall' ? .92 : .35 + .5 * r('d', i), st: 'open', op: -60 }; });
}
export const rivalX = (S, m = S.m) => { const X = {}; for (const s of WS) { let v = RW.net[s] * (1 + .055 * m / 12); for (const r of S.rv) if (r.st !== 'gone') v += RW[r.kind][s] * r.pow; X[s] = v; } return X; };

/* ── 歩く人の流れ：入口から歩き、店の前を通り、閉まった店が続く所で引き返す ── */
const THR = { eki: { hatara: .46, gaku: .42, yoru: .2 }, juta: { hatara: .22, gaku: .26, kazo: .08 }, mon: { hatara: .16, gaku: .2, kanko: .2 }, mati: { hatara: .2, gaku: .22 }, umi: { hatara: .16, gaku: .2 } };
const tfDay = h => [h <= 15 ? .8 : .9, 1, clamp((h - 14.5) / 4.5), clamp((h - 19) / 4)], tfNight = h => [0, 0, .5, clamp((h - 18.6) / 4)];
export const tfOf = (S, l) => { const h = hrOf(S, l); return D.KIND[l.k].c === 'yoru' ? tfNight(h) : tfDay(h); };
export const visOf = S => { const V = {}; for (const s of WS) V[s] = 0; for (const k in D.MS) { const lv = S.lv[k] / 100, w = D.MS[k].ws; if (lv > 0) for (const s in w) V[s] += w[s] * lv * (effMs(S, k) ? BAL.trv : 1) * mget(S, 'ms_' + k); } return V; };
export const lampK = S => clamp(.25 + S.cash / 500000, .1, 1) * [.72, 1, .6][S.pol.akari];
export function pullOf(S) {
  const V = varietyOf(S), X = rivalX(S), N = visOf(S), L = opens(S), so = soroi(S).filter(q => q.on), K = S.pol.kata ? D.KATA[S.pol.kata] : null, rain = S.mk.rain, th = S.th, out = {}, ln = lampK(S), covered = S.roof.st === 'none' ? 0 : S.roof.st === 'half' ? .85 : clamp(1.35 - S.roof.wear / 150, .6, 1), cl = (S.clean - 50) / 50;
  for (const s of WS) {
    let p = Math.pow(V[s] / Math.max(.02, S.V0[s]), .8) * (1 + S.X0[s]) / (1 + X[s]);
    p *= 1 - rain * .34 * (1 - covered); if (S.roof.st === 'none') p *= 1 + (s === 'kanko' || s === 'kazo' ? .05 : .025);
    p *= s === 'yoru' ? .55 + .45 * ln : s === 'hatara' || s === 'gaku' ? .84 + .16 * ln : .95 + .05 * ln;
    p *= 1 + .07 * cl + (s === 'kin' ? .014 * th.bench + .045 * th.toilet : s === 'kazo' ? .05 * th.toilet + .09 * th.hiroba : 0) + .03 * th.tile + (s === 'kin' ? .04 * th.tile : 0) + .02 * th.mon - .05 * th.chari * (s === 'kin' || s === 'kazo' ? 1 : .3);
    p *= 1 + N[s]; for (const q of so) p *= q.ws[s] || 1; if (K) p *= 1 + ((K.ws[s] || 1) - 1) * S.kt / 100;
    p *= 1 + .1 * (S.air - 40) / 60; if (S.pol.todoke && s === 'kin') p *= 1 - .02 * S.pol.todoke; p *= mget(S, 'dem') * mget(S, 'dem_' + s) * infl(S.m, -S.mk.shr * (s === 'kazo' || s === 'gaku' ? 1.5 : s === 'kin' ? .5 : 1));
    out[s] = clamp(p > 1 ? Math.pow(p, BAL.soft) : p, .08, 5);
  }
  return { p: out, V, X, N, so };
}
/* x の場所の「さみしさ」0〜1（両側とも閉まっている＝1） */
export function deadAt(S) { const a = [], f = S.from || 0; for (let x = 0; x < 20; x++) { let d = 0; for (const i of [x, x + 20]) { const l = S.lots[i]; d += l.st === 'open' ? 0 : l.st === 'work' ? .55 : l.st === 'hiro' ? .12 : l.st === 'ie' ? .5 : l.st === 'gone' ? .85 : l.mado ? .55 : l.art ? .84 : 1; } a.push(x < f || x >= f + S.len ? 1 : d / 2); } return a; }
export const BRING = { juku: { gaku: 10 }, guest: { kanko: 9, yoru: 3 }, day: { kin: 6 }, kodomo: { kazo: 9, gaku: 5 }, cowork: { hatara: 7 }, tana: { kazo: 3, gaku: 2 }, sento: { kin: 5, yoru: 5 } };
export function flow(S, pl = pullOf(S)) {
  const f = S.from || 0, n = S.len, last = f + n - 1, Lc = D.LOC[S.cfg.loc], th = THR[S.cfg.loc], dead = deadAt(S), A = {}, turn = new Array(20).fill(0), come = {}, L = opens(S); let tot = 0;
  const D3 = [], D3r = []; for (let x = 0; x < 20; x++) { D3.push(x >= last ? 1 : (2 * dead[Math.min(last, x + 1)] + dead[Math.min(last, x + 2)] + .6 * dead[Math.min(last, x + 3)]) / 3.6); D3r.push(x <= f ? 1 : (2 * dead[Math.max(f, x - 1)] + dead[Math.max(f, x - 2)] + .6 * dead[Math.max(f, x - 3)]) / 3.6); }
  const DK = .36 - .012 * S.th.bench - .02 * S.th.tile;
  for (const s of WS) {
    const a = A[s] = new Array(20).fill(0), far = D.WALK[s].far; let c = S.mk.M0[s] * pl.p[s]; for (const l of L) if (BRING[l.k]?.[s]) c += BRING[l.k][s] * enOf(l); come[s] = c; tot += c; const lf = f ? .5 : Lc.l, t = (th[s] || 0) * (1 - .35 * dead.slice(f, last + 1).reduce((x, y) => x + y, 0) / n);
    for (const [N0, dir] of [[c * lf, 1], [c * (1 - lf), -1]]) { const go = N0 * t; let w = N0 - go; for (let i = 0; i < n; i++) { const x = dir > 0 ? f + i : last - i; a[x] += go + w; const q = clamp(far * (1 - DK * (dir > 0 ? D3[x] : D3r[x]))), z = w * (1 - q); if (i < n - 1) turn[x] += dir > 0 ? z : -z; w -= z; } }
  }
  // なじみの人：その店を目あてに来て、ついでに少し先まで歩く
  const own = {}; for (const l of L) {
    if (!l.nak || !inS(S, l)) continue; const K = D.KIND[l.k], v = l.nak * K.kf * visK(S, l) / 26 / 1.36, tw = {}; let ts = 0; for (const s of WS) ts += tw[s] = S.mk.M0[s] * D.WALK[s].w[K.c]; if (!ts) continue; own[l.id] = v; tot += v;
    const lf = clamp((f ? .5 : Lc.l) + (.5 - (l.x - f) / Math.max(1, n - 1)) * .7, .06, .94);
    for (const s of WS) { const c = v * tw[s] / ts, a = A[s], far = D.WALK[s].far; if (c < .01) continue; for (const [N0, dir] of [[c * lf, 1], [c * (1 - lf), -1]]) { let x = dir > 0 ? f : last; for (; dir > 0 ? x <= l.x : x >= l.x; x += dir) a[x] += N0; let w = N0 * .42; for (; x >= f && x <= last; x += dir) { w *= clamp(far * (1 - DK * (dir > 0 ? D3[x - 1] ?? 1 : D3r[x + 1] ?? 1))); a[x] += w; } } }
  }
  const sum = new Array(20).fill(0), mix = {}; let ms = 0; for (const s of WS) { mix[s] = 0; for (let x = 0; x < 20; x++) { sum[x] += A[s][x]; mix[s] += A[s][x]; } ms += mix[s]; } for (const s of WS) mix[s] /= ms || 1;
  return { A, sum, tot, come, turn, mix, dead, own, pl };
}
export const visK = (S, l) => (1 + .055 * (S.pol.card && l.cd ? 1 : 0)) * (1 + .05 * (S.pol.pt && l.pt ? [0, 1, 1.25][S.pol.pt] : 0)) * (l.wk3 ? .62 : 1) * (l.me && S.flags.mise ? .9 : 1);
/* 店がふえても、歩く人の足とさいふは、ふえない（22軒より多い分だけ、1軒の「ついで」がへる） */
const satOf = S => 1 / (1 + BAL.sat * Math.max(0, openN(S) - 22) / 22);
/* ついで買い（1日に何人） */
export function impOf(S, W, l) {
  const K = D.KIND[l.k]; if (!K.t || !inS(S, l)) return 0; const tf = tfOf(S, l), same = opens(S).filter(o => o.k === l.k).length; let a = 0;
  for (const s of WS) { const w = D.WALK[s], h = w.t[0] * tf[0] + w.t[1] * tf[1] + w.t[2] * tf[2] + w.t[3] * tf[3]; a += W.A[s][l.x] * w.w[K.c] * h * (w.b / 1.35); }
  return a * satOf(S) * K.im * enOf(l) * Math.pow(same || 1, -.45) * (1 + .3 * (l.gm - .3)) * (S.pol.card && l.cd ? 1.05 : 1);
}
const SEAS = { nama: [1, 1, 1, .98, .96, 1, 1, 1.02, 1.32, .92, .92, 1], soza: [1, 1, 1.03, 1.05, 1.04, 1, 1, 1, 1.26, .94, .94, 1], kashi: [1.02, 1.04, .94, .96, 1, .98, 1, 1, 1.16, .96, 1.08, 1.1], fuku: [1.1, 1, .98, .96, .86, .96, 1.06, 1.06, 1.12, .92, .86, 1.12], meshi: [1.02, 1, .98, 1.02, 1.02, .99, 1, 1.02, 1.1, .92, .92, 1], yoru: [1.04, 1, 1, 1.04, 1.02, .96, .98, 1.02, 1.36, .84, .88, 1.06] };
export const season = (c, mo) => (SEAS[c] || [])[((mo - 4) + 12) % 12] ?? 1;
/* 1軒の1か月 */
export function shopOf(S, W, l) {
  const K = D.KIND[l.k], m = S.m, mo = month(m), up = infl(m, .018), imp = impOf(S, W, l), z = season(K.c, mo), reg = l.nak * K.kf * visK(S, l) * z, fill = K.t ? 1 : clamp(.42 + (m - l.m0) / 22, .42, 1) * (.75 + .35 * l.q / 70), t = K.t * S.mk.buy * up;
  const ex = K.ex * up * (K.t ? 1 : fill * Math.pow(S.mk.kc, .3)), sales = ((reg + imp * 26 * z) * t + ex) * (l.bt > m ? l.bs : 1), fam = l.me ? 2.2 : l.own && l.p.a > 45 ? 1.75 : 1.3, sc = K.t ? 1 : .5 + .5 * fill, lab = Math.max(0, K.h * sc * (l.wk3 ? .65 : 1) - fam) * 176000 * S.mk.kw * infl(m, .025);
  const fx = K.fc * 1e4 * up * sc * (l.wk3 ? .8 : 1) + sales * .035 + (l.mem ? D.POL.kaihi.lv[S.pol.kaihi][1] : 0) + (l.fee || 0), rent = l.own ? 0 : (l.rent || S.mk.rent), loan = l.loan > 0 ? l.ln || 0 : 0;
  const prof = sales * K.gm - fx - lab - rent - loan; return { imp, reg, cus: (reg / 26 + imp * z), sales, prof, rent, loan };
}
/* くらしに要るお金（その店の人が、続けていけると思う額・月） */
export const needOf = (S, l) => (l.own ? (l.p.a >= 66 ? 25000 : 85000) : 70000) * S.mk.kw * infl(S.m, .02);

/* ── 総会の票 ── */
export const isMeet = m => m === 2 || (m >= 13 && (m - 13) % 12 === 0), nextMeet = m => { while (!isMeet(m)) m++; return m; };
export const voters = S => S.lots.filter(l => l.mem && !l.me && !(l.home) && l.p);
/* 解散に賛成する気持ち（＋なら解散、−なら つづける）。mt＝'kaisan' か、屋根の案 */
const CHV = { pri: .12, men: .04, old: -.06, new: -.22, shy: 0, loud: .1, kind: -.18, num: 0 };
export let KS = .16; export const setKS = v => { KS = v; };
export function voteU(S, l, mt = 'kaisan') {
  const n = .5 * (rnd(S.seed, 'vt', l.id, mt, Math.floor(S.m / 12)) - .5), ask = S.vt[l.id] || 0;
  if (mt === 'kaisan') { const tr1 = S.hist.length > 5 ? clamp((openN(S) - (S.hist[S.hist.length - 6]?.open ?? openN(S))) / 4, -1, 1) : 0; return KS + .62 * (41 - l.tr) / 30 + .34 * (50 - l.md) / 40 + .42 * (45 - S.air) / 40 + CHV[l.p.ch] + (l.p.a >= 76 ? .08 : 0) + (l.st !== 'open' ? .08 : 0) + (l.p.ch === 'num' ? (S.cash < 3e5 ? .22 : -.12) : 0) - .22 * tr1 + (S.cash < 0 ? .35 : 0) - ask + n * .7; }
  const w = mt.split(':')[1], lose = w === 'half' && l.x >= 10, y = (l.tr - 50) / 30 + (S.air - 46) / 42 + (l.md - 48) / 90 + ask + .07 * Math.min(4, S.flags.yaneS || 0) - ({ fix: .42, none: .1, half: .06 }[w] ?? 0) - (lose ? .75 : 0) + (w === 'none' && ['yofuku', 'hon', 'gofuku', 'kagu'].includes(l.k) ? -.2 : 0) + n; return -y;
}
export function tally(S, mt = 'kaisan') { const y = [], n = [], m = []; for (const l of voters(S)) { const u = voteU(S, l, mt), v = u > .16 ? 1 : u < -.16 ? -1 : 0; (v > 0 ? y : v < 0 ? n : m).push(l.id); } return { yes: y, no: n, may: m, all: y.length + n.length + m.length }; }
export function voteNow(S, mt = 'kaisan') { const yes = [], no = [], late = []; for (const l of voters(S)) { const u = voteU(S, l, mt); (u > 0 ? yes : no).push(l.id); if (Math.abs(u) < .16) late.push(l.id); } const all = yes.length + no.length, need = Math.ceil(all * 2 / 3); const go = mt === 'kaisan' ? yes : no, ag = mt === 'kaisan' ? no : yes; return { mt, m: S.m, yes: go, no: ag, late, all, need, pass: go.length >= need }; }

/* ── 足（歩ける回数）── */
export function upkeep(S) { let n = 0; const p = S.pol; for (const k of ['soji', 'todoke', 'banso', 'jimu']) n += D.POL[k].ft?.[p[k]] || 0; for (const id in p.ms) if (p.ms[id].mode === 1) n += D.MS[id].ft; return n; }
export const feetOf = S => { const w = D.WHO[S.cfg.who]; return Math.max(3, Math.round(w.feet - upkeep(S) - (S.own.hp < 28 ? 2 : 0) + msum(S, 'feet'))); };

/* ── その店に、いま出来ること ── */
export const isTalk = l => l.st === 'open' || ((l.st === 'shut' || l.st === 'ok') && l.why !== 'tokei');
export const coOf = (S, k, l) => Math.round((D.KIND[k].co * (1 + .3 * (l.old - .4)) + (D.KIND[k].w && !l.w ? 160 : 0)) * S.mk.kw * (l.cheap ? .82 : 1) * infl(S.m, .02));   // 開くお金（万円）
export function doable(S, id) {
  const l = S.lots[id], out = [], ft = S.ft, add = (k, l0, s, f, o = {}) => out.push({ k, l: l0, s, ft: f, ok: ft >= f && !o.no && (o.y || 0) * 1e4 <= Math.max(0, S.cash), ...o }), vis = l.vm === S.m;
  if (l.me) { add('mei', '看板の一品を、考える', '自分の店の力を上げる', 3, { no: S.m - (l.mei ?? -99) < 18 ? '前に作ったばかり' : '' }); return out; }
  if (l.why === 'tokei' || !l.p) return out; const due = nextMeet(S.m) - S.m <= 2;
  if (!l.home && (l.st === 'open' || l.st === 'shut' || l.st === 'ok')) add('talk', l.st === 'open' ? '話を聞く' : l.why === 'tooi' || l.why === 'honbu' ? 'となりの人に、聞いてみる' : '話しに行く', vis ? '今月は、もう行った' : l.st === 'open' ? '信頼が上がる。こまりごとが分かる' : l.know ? '信頼が上がる' : '信頼が上がる。わけを話してくれるかもしれない', 1, { no: vis ? '今月は、もう行った' : '' });
  if (l.mem && due && !l.home) add('vote', '総会の話をする', '「もう1年、やらせてください」', 1, { no: S.vm?.[id] === nextMeet(S.m) ? 'もう話した' : l.tr < 22 ? 'まだ、話を聞いてもらえない' : '' });
  if (l.st === 'open') {
    if (!l.mem) add('join', '組合に入ってもらう', '会費と、行事の手がふえる', 1, { p: joinP(S, l), no: vis2(S, l, 'jm') ? '今月は、もう聞いた' : '' });
    if (l.yure) { add('heru', '休みをふやして、続けてもらう', '週3日の店に。売上はへるが、体は楽になる', 2, { p: clamp(.34 + l.tr / 170), no: l.wk3 ? 'もう、休みをふやしている' : '' }); add('tetsu', '手つだいの人をさがす', '学生や、近所の人が、週に何日か', 2, { p: clamp(.2 + l.tr / 200 + S.own.idea * .2), y: 4 }); add('okuru', 'さいごの日を、いっしょに開く', '閉まる日は変わらない。でも、次の人にわたせる', 2, { no: l.okuru ? 'もう決めた' : '' }); }
    if (kuruOf(S, l)) add('kyu', '売り方を、いっしょに直す', '値段・品ぞろえ・はり紙。もう数か月、もちこたえられる', 2, { no: l.kyu ? 'もう、いっしょに直した' : '' });
    add('mei', '看板の一品を、いっしょに考える', '店の力が上がる', 3, { tr: 45, p: clamp(.5 + S.own.idea * .5), no: l.tr < 45 ? '信頼45から' : S.m - (l.mei ?? -99) < 24 ? '前に作ったばかり' : '' });
  } else if (l.st === 'shut' && l.know === 1 && !l.pj) for (const q of D.WHY[l.why].st) add('fix:' + q.k, q.l, q.s, l.home ? 1 : q.ft, { y: q.y, tr: q.tr, p: fixP(S, l, q), mo: q.mo, no: l.tr < q.tr ? `信頼${q.tr}から` : '' });
  return out;
}
/* お金がつきかけて、貯金と借金で、ふんばっている店 */
export const kuruOf = (S, l) => l.st === 'open' && !l.own && !l.me && !l.yure && !l.res && l.kuru > 0 && (l.pf ?? 0) < needOf(S, l);
const vis2 = (S, l, k) => l[k + 'M'] === S.m;
export const joinP = (S, l) => clamp((l.tr - 30) / 60 + (S.air - 40) / 120 + (l.ch0 ? -.25 : 0), .05, .92), fixP = (S, l, q) => l.home ? 1 : clamp(q.p + (l.tr - q.tr) * .004 + (['kaki', 'yane', 'shiyakusho', 'soudan', 'shi', 'iriguchi', 'shorui', 'meibo'].includes(q.k) ? (S.own.doc - .4) * .22 : 0) + (S.air - 45) * .002, .1, .98);

/* ── 借りたい人 ── */
const CW = { coffee: 9, pan: 6, zakka: 8, furugi: 6, kara: 4, ramen: 4, sekai: 6, beer: 3, tana: 3, kitchen: 3, guest: 3, cowork: 3, kodomo: 3, day: 3, juku: 4, seikotsu: 5, biyo: 6, hana: 4, gacha: 3, mujin: 3, smaho: 2.5, kaitori: 3, drug: 1.6, keki: 4, sozai: 4, izaka: 4, yaki: 3, hon: 2.2, yao: 2.4, uo: 1.6, wagashi: 1.8, tofu: .9, shokudo: 3, soba: 1.8 };
const LW = { eki: { izaka: 1.7, ramen: 1.8, smaho: 1.8, yaki: 1.6, gacha: 1.4, juku: 1.5, coffee: 1.2 }, mon: { wagashi: 2.4, coffee: 1.5, zakka: 1.7, soba: 2, guest: 1.8, kitchen: 1.2 }, juta: { pan: 1.5, sozai: 1.5, kodomo: 1.4, seikotsu: 1.3, day: 1.4 }, mati: { furugi: 1.5, beer: 1.4, guest: 1.4, cowork: 1.4 }, umi: { uo: 2.4, shokudo: 1.7, guest: 1.7, coffee: 1.2 } };
export const CHAIN = ['drug', 'gacha', 'mujin', 'kaitori'];
export function candL(S) { let n = .075 + .0023 * Math.max(0, S.air - 20); for (const k in D.MS) n += D.MS[k].cand * S.lv[k] / 100 * (effMs(S, k) ? 2.4 : BAL.cms); if (S.pol.kata === 'waka') n += .22 * S.kt / 100; if (S.pol.boshu) n += .04; n *= BAL.cnd * Math.pow(10, clamp(S.mk.big, -1, 1) * .12) * mget(S, 'cand'); return n; }
export function genCand(S, i = 0, o = {}) {
  const r = k => rnd(S.seed, 'cd', S.csn, k), KT = S.pol.kata ? D.KATA[S.pol.kata].cats : [], B = S.pol.boshu, W = Object.entries(CW).map(([k, w]) => { const c = D.KIND[k].c; let x = w * (LW[S.cfg.loc]?.[k] || 1); if (B === 1) x *= ['nama', 'soza', 'kashi', 'meshi', 'yoru'].includes(c) ? 1.7 : .35; if (B === 2) x *= ['nama', 'soza', 'kusu', 'serv', 'kura'].includes(c) ? 2.4 : .4; if (B === 3) x *= ['coffee', 'zakka', 'furugi', 'tana', 'beer', 'cowork', 'guest', 'pan', 'hon', 'sekai', 'kitchen'].includes(k) ? 1.8 : .4; if (B === 4) x *= ['iba', 'serv', 'kusu'].includes(c) ? 2.4 : .4; if (KT.includes(c)) x *= 1 + .6 * S.kt / 100; if (S.cands.some(q => q.k === k)) x *= .3; if (opens(S).filter(l => l.k === k).length >= 2) x *= .4; return [k, x]; });
  const k = o.k || wpick(W, r('k')), K = D.KIND[k], ch = CHAIN.includes(k) || (k === 'day' && r('ch') < .5), a = Math.round(clamp(K.age + 18 * (r('a') - .5), 22, 64)), p = person(S, 'c' + S.csn, { k, a, ch: pick(['new', 'kind', 'num', 'shy', 'new', 'men'], r('c')) }), sk = Math.round(clamp(38 + 46 * Math.pow(r('sk'), .85) + (o.sk || 0), 30, 92));
  const c = { id: 'c' + S.csn++, k, p, chain: ch ? 1 : 0, fund: Math.round(ch ? K.co * 1.6 : clamp(K.co * (.35 + 1.05 * r('f')), 80, 2600)), sk: ch ? Math.max(sk, 60) : sk, web: clamp((ch ? .7 : .2 + .7 * r('w')) - (a > 50 ? .2 : 0), .05, .95), rm: R1000(S.mk.rent * (ch ? 1.6 : .62 + .7 * r('rm'))), m: S.m, to: S.m + 3 + Math.floor(3 * r('to')), why: Math.floor(r('wy') * 6), ...o.x }; S.cands.push(c); return c;
}
/* 借りたい人が、その場所で店を開いたら：1年後のようす（いまの人の流れは、同じ手番のあいだ、とっておく） */
let FC = { S: null, t: -1, W: null }; const flow0 = S => FC.S === S && FC.t === S.tick ? FC.W : (FC = { S, t: S.tick, W: flow(S) }).W;
export function fit(S, id, c) {
  const l = S.lots[id], K = D.KIND[c.k], co = coOf(S, c.k, l), take = l.st === 'open', cost = take ? Math.round(co * .25) : co, hj = S.flags.akiya > S.m ? Math.min(100, Math.round(cost * .4)) : 0, rest = c.fund + hj - cost, rent = askRent(S, l, c), ln = rest < 30 ? Math.round((30 - rest) * 1e4 / 60 * 1.05) : 0;
  const n = { ...l, k: c.k, st: 'open', p: c.p, own: 0, md: 70, q: c.sk, nak: take ? l.nak * .78 : K.kk * .25, m0: S.m, sv: Math.max(30, rest), rent, ln, loan: ln ? 60 : 0, yure: 0, wk3: 0, mem: c.chain ? 0 : 1, gm: c.web > .5 ? 1 : .3, me: 0, yr: 0, fee: 0, neo: 1 };
  const X = { ...S, lots: S.lots.map((q, i) => i === id ? n : q), mods: S.mods, hist: [] }, W0 = flow0(S), W = flow(X); let nak = n.nak; const r0 = shopOf(X, W, n); let sv = n.sv * 1e4, low = 0; for (let i = 0; i < 24; i++) { nak = nakStep(S, { ...n, nak }, r0.imp, 0); const q = shopOf(X, W, { ...n, nak }); sv += q.prof - needOf(S, n); if (sv < 0 && !low) low = i + 1; }
  const e = { ...n, nak }, z = shopOf(X, W, e), keep = z.prof - needOf(S, e), dup = opens(S).filter(o => o.k === c.k && o.id !== id).length, away = S.lots[id].p, no = c.chain && l.p?.ch === 'old' && l.tr < 70 ? '「知らない会社には、ちょっとねえ」' : rent > c.rm * 1.35 ? '家賃が、合わない' : l.lim && ['izaka', 'yaki', 'beer', 'guest', 'day', 'drug', 'super'].includes(c.k) ? '昼だけ・週4日の約束なので、向かない' : '';
  return { cost, hj, rest, rent, ln, walk: W.tot - W0.tot, sum: W.sum, sum0: W0.sum, sales: z.sales, prof: z.prof, keep, low, /* 3年つづく見こみ：同じ計算で何百軒も開かせて、結果に合わせた式 */ sv: clamp(sig(1.7 * Math.tanh(keep / 90000) + 3.2 * Math.sqrt((low || 30) / 24) + 1.35 * (S.pol.banso || 0) - (c.chain ? 1.4 : 0) - 2.25), .05, .97), dup, no, foot: W.sum[l.x], need: needOf(S, n), away };
}
export const askRent = (S, l, c) => { if (l.home) return R1000(Math.min(l.rent || S.mk.rent, Math.max(2e4, c.rm))); /* 実家の家賃は、自分で決められる */ const base = (l.rent || S.mk.rent) * (l.cheap || 1) * (l.st === 'open' ? .9 : 1); return R1000(base * (l.why === 'yachin' && !l.yok ? 1 : Math.min(1, 1.05 * S.mk.rent * 1.15 / Math.max(1, base) + .25))); };
const CONV = .0128;
export function nakStep(S, l, imp, bonus = 0) { const K = D.KIND[l.k]; if (!K.kk) return 0; const cap = K.kk * 2.3, q = l.q / 62, soft = Math.max(0, 1 - l.nak / cap); return Math.max(0, l.nak + K.kk * CONV * Math.min(4, imp / K.i0) * q * soft * 1.77 * (S.m - l.m0 < 18 && l.neo ? 2 : 1) + bonus - l.nak * (.0115 + .012 * Math.max(0, 1.05 - q) + S.mk.shr / 12 + ({ fuku: .0028, kura: .0022, bunka: .0022 }[K.c] || 0) + (l.wk3 ? .004 : 0))); }

/* ── 操作 ── */
export function act(S, a, silent) {
  const [t, x, y, z] = a; let ok = true; if (S.over) return false; S.tick++; S.said = null;
  if (t === 'do') ok = doLot(S, x, y, z);
  else if (t === 'put') ok = put(S, x, y);
  else if (t === 'no') { const c = S.cands.find(c => c.id === x); if (c) S.cands = S.cands.filter(q => q !== c); else ok = false; }
  else if (t === 'plan') ok = plan(S, x);
  else if (t === 'work') ok = work(S, x, y);
  else if (t === 'pol') ok = policy(S, x, y);
  else if (t === 'ms') ok = setMs(S, x, y || { mode: 0 });
  else if (t === 'loan') ok = borrow(S, x, y);
  else if (t === 'kane') ok = kane(S, x);
  else if (t === 'roof') ok = roofGo(S, x);
  else if (t === 'kata') { if (!D.KATA[x] || S.ft < 1) ok = false; else { if (S.pol.kata && S.pol.kata !== x) S.kt = Math.round(S.kt * .35); S.pol.kata = x; S.ft -= 1; S.flags.kataM = S.m; } }
  else if (t === 'rest') { if (S.ft < 3 || S.flags.rest === S.m) ok = false; else { S.ft -= 3; S.flags.rest = S.m; hpAdd(S, 20); } }
  else if (t === 'name') { const n = String(x || '').trim().slice(0, 12); if (!n) ok = false; else S.cfg.name = n; }
  else if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); if (e) { const c = EVENTS[x].c(S, e); e.sel = 1; e.pick = y; const q = c[Math.min(y, c.length - 1)]; e.res = q.f ? q.f(S, e, (...k) => rnd(S.seed, S.m, 'e' + x, ...k)) || '' : ''; } else ok = false; }
  else if (t === 'ask') { const e = S.ev.find(e => e.id === x && !e.sel); if (e) e.asked = 1; else ok = false; }
  else ok = false;
  S.tick++; if (ok && !silent) S.log.push([S.m, a]); return ok;
}
const say = (S, o) => { S.said = o; return true; };
/* 1軒に、何かをする */
function doLot(S, id, k) {
  const l = S.lots[id], q = doable(S, id).find(q => q.k === k); if (!l || !q || !q.ok) return false; const r = n => rnd(S.seed, S.m, 'do', id, k, n); S.ft -= q.ft; if (q.y) pay(S, q.y * 1e4, q.l); l.vn++; const t0 = Math.round(l.tr);
  if (k === 'talk') {
    l.vm = S.m; const g = 6.4 * (l.vn <= 1 ? 1.45 : 1) * (S.cfg.who === 'na' ? 1.08 : 1) * ({ shy: .8, men: 1.15, kind: 1.15, pri: .85 }[l.p.ch] || 1); trAdd(l, g); if (l.st === 'open') { l.md = clamp(l.md + 3, 0, 100); l.kn = 1; } else if (!l.know && l.tr >= D.WHY[l.why].tr) { l.know = 1; return say(S, { k: 'why', id, t0, t1: Math.round(l.tr) }); }
    return say(S, { k: 'talk', id, t0, t1: Math.round(l.tr), kn: l.know });
  }
  if (k === 'vote') { (S.vm ||= {})[id] = nextMeet(S.m); const u0 = voteU(S, l); S.vt[id] = (S.vt[id] || 0) + .34 + .2 * clamp((l.tr - 30) / 40) + (r('v') - .5) * .16; trAdd(l, 1.5); return say(S, { k: 'vote', id, u0, u1: voteU(S, l) }); }
  if (k === 'join') { l.jmM = S.m; const o = r('j') < q.p; if (o) { l.mem = 1; trAdd(l, 3); } return say(S, { k: 'join', id, ok: o }); }
  if (k === 'mei') { const o = l.me || r('m') < q.p, n = o ? 7 + 8 * r('n') : 2; l.mei = S.m; l.q = clamp(l.q + n * clamp(1.2 - l.q / 100, .2, 1), 0, 95); l.nak *= o ? 1.07 : 1; l.md = clamp(l.md + (o ? 9 : 1), 0, 100); if (o) { l.ip = Math.floor(r('i') * 3); l.hot = S.m + 5; airAdd(S, 1); } return say(S, { k: 'mei', id, ok: o }); }
  if (k === 'heru') { const o = r('h') < q.p; if (o) { l.yure = 0; l.wk3 = 1; l.md = clamp(l.md + 16, 0, 100); trAdd(l, 6); S.cnt.tomeru = (S.cnt.tomeru || 0) + 1; } else trAdd(l, 2); return say(S, { k, id, ok: o }); }
  if (k === 'tetsu') { const o = r('h') < q.p; if (o) { l.yure = 0; l.te = S.m; l.fee = (l.fee || 0) + 26000; l.md = clamp(l.md + 20, 0, 100); trAdd(l, 6); S.cnt.tomeru = (S.cnt.tomeru || 0) + 1; } else trAdd(l, 2); return say(S, { k, id, ok: o }); }
  if (k === 'kyu') { l.kyu = 1; l.kuru = 0; l.sv = 30; l.q = clamp(l.q + 7, 0, 88); l.md = clamp(l.md + 8, 0, 100); trAdd(l, 6); return say(S, { k, id, ok: true }); }
  if (k === 'okuru') { l.okuru = 1; trAdd(l, 9); return say(S, { k, id, ok: true }); }
  if (k.startsWith('fix:')) { const f = k.slice(4); l.pj = f; S.proj.push({ k: 'why', id, f, m: S.m, end: S.m + q.mo, p: q.p }); trAdd(l, 2); return say(S, { k: 'fix', id, f, mo: q.mo }); }
  return true;
}
/* 借りたい人と、場所をつなぐ（閉まった店／やめる前の店） */
export const canPut = (S, id, c) => { const l = S.lots[id]; return l.st === 'ok' && !l.res || l.st === 'open' && l.yure > 0 && !l.me && D.KIND[l.k].c === D.KIND[c.k].c && l.tr >= 45; };
function put(S, cid, id) {
  const c = S.cands.find(c => c.id === cid), l = S.lots[id]; if (!c || !l || S.ft < 2 || !canPut(S, id, c)) return false; const f = fit(S, id, c); if (f.no) return false; S.ft -= 2; S.cands = S.cands.filter(q => q !== c); const take = l.st === 'open'; l.res = 1;
  S.proj.push({ k: 'open', id, c, take, m: S.m, end: S.m + (take ? 1 : D.KIND[c.k].co >= 900 ? 3 : D.KIND[c.k].co >= 450 ? 2 : 1), sv: Math.max(30, f.rest), rent: f.rent, ln: f.ln }); if (!take) l.st = 'work'; else l.yure = Math.max(l.yure, 2); return say(S, { k: 'put', id, cid, take, c });
}
export function openShop(S, id, c, o = {}) {
  const l = S.lots[id], take = !!o.take, old = { p: l.p, tr: l.tr, own: l.own, o: l.o }, own = l.own ? { ...l.p, tr: l.tr } : l.o; const nk = take ? l.nak * .78 : D.KIND[c.k].kk * .25;
  Object.assign(l, { k: c.k, st: 'open', nm: take ? l.nm : newName(S, c.k, id + '.' + S.m) || oldName(S, c.k, c.p, 0), p: { ...c.p, dn: S.m }, o: own, own: 0, tr: clamp(54 + 8 * S.pol.banso, 0, 90), md: 74, q: take ? Math.round((c.sk + l.q) / 2) : c.sk, nak: nk, sv: o.sv ?? 60, rent: o.rent ?? S.mk.rent, ln: o.ln || 0, loan: o.ln ? 60 : 0, heir: 0, mem: c.chain ? 0 : 1, gm: c.web > .5 ? 1 : .3, m0: S.m, know: 0, why: null, pj: null, res: 0, yure: 0, wk3: 0, okuru: 0, fee: 0, te: null, mei: null, ip: null, web: c.web, chain: c.chain, neo: 1, cid: c.id, art: 0, yr: 0, cd: c.web > .4 ? 1 : 0, pt: 0, old: clamp(l.old - .35, .08, 1), w: l.w || D.KIND[c.k].w, kn: 1, vn: 0 });
  if (l.home) { l.home = 0; l.hm = 1; } /* 実家を貸した：借りた人の店になる */ if (take) { S.cnt.tsugu++; if (own && old.own) l.live = 1; } else S.cnt.open++; airAdd(S, take ? 2.6 : 3.6); trAll(S, .4); for (const i of [id - 1, id + 1, (id + 20) % 40]) if (S.lots[i]?.st === 'open' && Math.abs(S.lots[i].x - l.x) <= 1) S.lots[i].md = clamp(S.lots[i].md + 4, 0, 100); return l;
}
/* 店が閉まる */
export function closeShop(S, id, why) {
  const l = S.lots[id], had = l.own, m00 = l.m0 ?? S.m, so = why === 'sotsu'; if (so) { S.cnt.sotsu = (S.cnt.sotsu || 0) + 1; mod(S, 'cand', 1.5, 5, 'うつった店の、評判'); } else S.cnt.close++; if (l.okuru) S.cnt.okuru++; const wasNeo = l.neo, P = l.p, k = l.k; let own = had ? P : l.o; if (!own) own = person(S, 'oo' + id + S.m, { k: 'ooya', a: 70 });
  const t = had ? l.tr : own.tr ?? 40, hb = l.hm && !had; Object.assign(l, { st: 'shut', m0: S.m, yure: 0, wk3: 0, mem: had && l.live && rnd(S.seed, S.m, 'mm', id) < .55 ? 1 : 0, p: own, own: 1, tr: t, fee: 0, neo: 0, art: 0, mado: 0, know: 0, pj: null, res: 0, cheap: null, lim: 0 });
  if (had) { if (l.okuru) { l.st = 'ok'; l.why = null; l.know = 3; l.rent = R1000(S.mk.rent * .9); trAdd(l, 8); } else { l.why = whyFor(S, id, l.live, S.lots.filter(q => q.st === 'shut' && q !== l).map(q => q.why), S.m, 1); } }
  else { if (hb) { l.home = 1; l.hm = 0; l.mem = 1; } if (why === 'kane' && !hb && rnd(S.seed, S.m, 'mk', id) < .3) { l.why = 'mukashi'; l.tr = clamp(l.tr - 12, 0, 100); } else { l.st = 'ok'; l.why = null; l.know = 3; } l.live = l.live && rnd(S.seed, 'lv', id) < .8 ? 1 : 0; }
  l.rent ||= R1000(S.mk.rent * .9); l.okuru = 0; airAdd(S, so ? .8 : l.st === 'ok' && had ? -1.5 : -3.2); if (!so) for (const i of [id - 1, id + 1]) if (S.lots[i]?.st === 'open' && Math.abs(S.lots[i].x - l.x) <= 1) S.lots[i].md = clamp(S.lots[i].md - 4, 0, 100); return { id, nm: l.nm, k, p: P, why, neo: wasNeo, ok: l.st === 'ok', mo: S.m - m00 };
}
/* 行事 */
export const evOK = (S, k) => { const E = D.SHI[k], mo = month(S.m); return E.mo && !E.mo.includes(mo) ? `${E.mo.join('・')}月だけ` : S.m - (S.evm[k]?.m ?? -99) < E.cool ? '間をあける' : S.ft < E.ft ? '足が足りない' : S.cash < E.y * infl(S.m, .02) ? 'お金が足りない' : ''; };
export function joiners(S, k) { const E = D.SHI[k], out = []; if (k === 'kengaku' || k === 'art') return opens(S).filter(l => l.tr > 48).map(l => l.id); for (const l of opens(S)) { if (!inS(S, l)) continue; const K = D.KIND[l.k]; if (E.cat && !E.cat.includes(K.c)) continue; if (l.chain) continue; const u = (l.tr - 40) / 26 + (l.md - 46) / 46 - E.tk * .07 - Math.max(0, l.p.a - 70) * .012 + ({ kind: .3, loud: .22, shy: -.28, new: .22, pri: -.12, old: k === 'uridashi' || k === 'tanabata' ? .25 : -.05 }[l.p.ch] || 0) + (l.mem ? .1 : -.4) + (k === 'semi' && ['serv', 'kusu', 'bunka', 'kashi', 'fuku', 'kura'].includes(K.c) ? .2 : 0) + .4 * (rnd(S.seed, Math.floor(S.m / 6), 'jn', l.id, k) - .5) - (l.wk3 ? .3 : 0); if (l.me || u > .05) out.push(l.id); } return out; }
function plan(S, k) { if (k === null || k === '') { if (S.plan) { S.ft += S.plan.ft; S.plan = null; return true; } return false; } if (!D.SHI[k] || S.plan || evOK(S, k)) return false; S.ft -= D.SHI[k].ft; S.plan = { k, ft: D.SHI[k].ft }; return true; }
function runPlan(S, W, news) {
  const p = S.plan; if (!p) return null; S.plan = null; const E = D.SHI[p.k], J = joiners(S, p.k), n = J.length, e = S.evm[p.k] ||= { n: 0, m: -99, m1: S.m }, times = e.n; e.n++; e.m = S.m; const wetR = rnd(S.seed, S.m, 'rain', p.k) < S.mk.rain * .8, wet = wetR && (S.roof.st === 'none' || p.k === 'yoichi' && S.roof.st !== 'old' && S.roof.st !== 'fix'), full = E.need ? clamp(n / E.need, 0, 1.6) : 1, nov = Math.max(.62, Math.pow(.95, times)), crowd = Math.round(W.tot * (1 + (E.day - 1) * (.35 + .65 * Math.min(1.25, full)) * nov * (wet ? .4 : 1) * (1 + S.lv.sns / 400 + S.lv.chira / 400) * mget(S, 'evk'))), flop = E.need && n < E.need * .7;
  pay(S, E.y * infl(S.m, .02), E.n); let gainN = 0; for (const id of J) { const l = S.lots[id], K = D.KIND[l.k], g = E.nk * Math.pow((K.kk || 30) / 90, .6) * (flop ? .35 : 1) * nov * (.7 + .6 * l.q / 70) * Math.max(.15, 1 - l.nak / (K.kk * 2.3 || 1)) * (wet ? .6 : 1); if (K.kk) { l.nak += g; gainN += g; } l.md = clamp(l.md - E.tk * (1 + .03 * Math.max(0, l.p.a - 62)) + (flop ? -2 : 2.6), 0, 100); l.sv += crowd * E.buy * 620 / Math.max(6, n) / 1e4 * K.gm; trAdd(l, .7 * E.tr * (flop ? .4 : 1)); }
  airAdd(S, flop ? -1.5 : (.5 + .42 * Math.min(4, E.day)) * nov * (wet ? .5 : 1)); if (!flop) trAll(S, .15);
  if (p.k === 'bar' && !flop) gain(S, n * 9000, 'はしご酒の券の、手数料'); if (p.k === 'uridashi') gain(S, n * 11000, '売り出しの、参加費'); if (p.k === 'asaichi') gain(S, 18000 + 1500 * n, '朝市の、出店料'); if (p.k === 'yoichi') gain(S, 40000 + n * 3000, '夜市の、出店料');
  if (p.k === 'kengaku') { mod(S, 'cand', 2.4, 3, '見学会'); for (const l of S.lots) if (l.st === 'shut' && l.why !== 'tokei') trAdd(l, 3); } if (p.k === 'art') { let c = 0; for (const l of S.lots) if (l.st === 'shut' && !l.art && l.tr > 26 && l.why !== 'tokei' && c < 5) { l.art = 1; c++; } } if (p.k === 'shashin') { for (const l of S.lots) if (l.p && l.p.a >= 65) trAdd(l, 4); } if (p.k === 'koko') S.flags.koko = (S.flags.koko || 0) + 1; if (p.k === 'shohin') mod(S, 'buy', 1.05, 2, '商品券');
  S.clean = clamp(S.clean - 4, 0, 100); hpAdd(S, -E.ft * 1.1); return { k: p.k, J, n, crowd, base: Math.round(W.tot), wet, flop, nak: Math.round(gainN), y: E.y };
}
/* 工事。補助金を待つ（足＋2・2か月。通るかは分からない）か、すぐやるか */
export const workY = (S, k, sub) => Math.round(D.WORK[k].y * (sub ? 1 - D.WORK[k].sub : 1) * infl(S.m, .025)), subP = S => clamp(.42 + .5 * S.own.doc + (S.air - 45) * .003, .2, .95);
export const workNo = (S, k) => S.proj.some(p => p.w === k) ? '進んでいる' : ({ led: S.th.led, bench: S.th.bench >= 4, toilet: S.th.toilet, hiroba: S.th.hiroba, chari: S.th.chari < .2, cam: S.th.cam, mon: S.th.mon, yuka: S.th.tile, ten: S.m - S.roof.ten < 10, ama: S.roof.st !== 'old' || S.roof.wear < 40 }[k] ? (k === 'ten' ? '点検したばかり' : 'できている') : S.roof.st === 'none' && (k === 'ten' || k === 'ama') ? '屋根がない' : k === 'hiroba' && !S.lots.some(l => l.st === 'gone' || l.st === 'ok') ? '場所がない' : '');
function work(S, k, sub) { const E = D.WORK[k]; if (!E || workNo(S, k)) return false; const ft = E.ft + (sub ? 2 : 0), y = workY(S, k, 0) * 1e4; if (S.ft < ft) return false; if (!sub && S.cash < y) return false; S.ft -= ft; if (sub) S.proj.push({ k: 'sub', w: k, m: S.m, end: S.m + 2, p: subP(S) }); else { pay(S, y, E.n); S.proj.push({ k: 'work', w: k, m: S.m, end: S.m + E.mo }); } return true; }
function workDone(S, k) { const t = S.th; if (k === 'led') t.led = 1; if (k === 'bench') t.bench = 4; if (k === 'toilet') t.toilet = 1; if (k === 'chari') t.chari = .1; if (k === 'cam') t.cam = 1; if (k === 'mon') t.mon = 1; if (k === 'yuka') t.tile = 1; if (k === 'ten') { S.roof.ten = S.m; S.roof.wear = Math.max(0, S.roof.wear - 2); } if (k === 'ama') S.roof.wear = Math.max(30, S.roof.wear - 17); if (k === 'hiroba') { const l = S.lots.filter(l => (l.st === 'gone' || l.st === 'ok') && inS(S, l)).sort((a, b) => Math.abs(a.x - 11) - Math.abs(b.x - 11))[0]; if (l) { l.st = 'hiro'; l.mem = 0; t.hiroba = 1; } } airAdd(S, 2.5); }
/* 決まりごと。やるかどうかは、店が決める */
export const willOf = (S, l, k) => { const K = D.KIND[l.k], v = S.pol[k]; if (l.chain) return k === 'card' ? 1 : -1; const c = { yoru: { new: .2, kind: .05, old: -.15, pri: .1 }, card: { new: .35, num: .15, old: -.35, shy: -.1 }, pt: { new: .1, old: .12, num: .05 }, todoke: { kind: .25, new: .05, shy: -.05 } }[k]?.[l.p.ch] || 0, ben = k === 'yoru' ? ({ soza: .35, meshi: .3, nama: .15, kashi: .1, kusu: .1, yoru: 9 }[K.c] ?? -.25) - (v === 2 ? .35 : 0) - Math.max(0, l.p.a - 58) * .02 : k === 'card' ? .2 - Math.max(0, l.p.a - 60) * .018 : k === 'pt' ? (['nama', 'soza', 'kashi', 'kusu', 'kura'].includes(K.c) ? .15 : -.1) : ['nama', 'soza', 'kusu', 'kura'].includes(K.c) ? .2 : -.6; return (l.tr - 46) / 34 + (l.md - 50) / 80 + c + ben + (l.me ? 9 : 0); };
export const joinN = (S, k) => { const f = { yoru: 'yr', card: 'cd', pt: 'pt', todoke: 'td' }[k]; return opens(S).filter(l => l[f]).length; };
function policy(S, k, v) { const P = D.POL[k]; if (!P || v < 0 || v >= P.lv.length || v === S.pol[k]) return false; const o = S.pol[k], c = (P.ft?.[v] || 0) - (P.ft?.[o] || 0); if (c > 0 && S.ft < c) return false; S.pol[k] = v; S.ft = Math.max(0, S.ft - c); if (k === 'kaihi') { const d = v - o; if (d > 0) for (const l of members(S)) { trAdd(l, -5.5 * d * (l.p.ch === 'pri' ? 1.6 : 1) * (S.air > 55 ? .6 : 1)); if (l.st === 'open' && l.tr < 24 && rnd(S.seed, S.m, 'lv', l.id) < .5) l.mem = 0; } } setWill(S); return true; }
function setWill(S) { const F = { yoru: 'yr', card: 'cd', pt: 'pt', todoke: 'td' }; for (const l of opens(S)) for (const k in F) { const f = F[k]; if (!S.pol[k]) { if (k !== 'card') l[f] = 0; continue; } const w = willOf(S, l, k); l[f] = l[f] ? (w > -.22 ? 1 : 0) : w > .08 ? 1 : 0; } }
/* 見つけてもらう道。mode 1自分／2 通りの若い店の人／3 ほかの会社／4 トリニアス（PR） */
export const netMan = S => opens(S).filter(l => !l.me && !l.chain && (l.web || 0) >= .5 && l.tr >= 55).sort((a, b) => b.web - a.web)[0];
export const vendorOf = (S, id) => { const r = k => rnd(S.seed, 'vd', id, Math.floor(S.m / 5), k), q = .2 + .62 * r('q'); return { q, n: pick(D.VNAME, r('n')), fee: R1000(D.MS[id].pro * (.75 + .6 * r('f'))), lock: r('l') < .4 ? 6 : 1, sg: r('s') }; };
export const msFee = (S, id, p = S.pol.ms[id]) => !p?.mode ? 0 : Math.round((D.MS[id].y + (p.mode === 3 ? p.v.fee : p.mode === 4 ? D.TR.ms[id].fee : 0)) * infl(S.m, .015));
export const effMs = (S, id) => { const p = S.pol.ms[id]; if (p?.mode === 4) return D.TR.k; const T = S.pol.ms.llmo; if (T?.mode === 4 && D.TR.ms.llmo.inc[id]) return D.TR.k * D.TR.ms.llmo.inc[id]; return 0; };
function setMs(S, id, o) { const M = D.MS[id]; if (!M) return false; const p = S.pol.ms[id]; if (!o.mode) { if (!p?.mode) return false; if (p.lock > S.m) { pay(S, (p.lock - S.m) * p.v.fee, '契約の、のこりの月の分'); } p.mode = 0; return true; } if (p?.mode === o.mode) return false; if (o.mode === 1 && M.ft && S.ft < M.ft) return false; if (o.mode === 2 && !netMan(S)) return false; if (o.mode === 4 && !D.TR.ms[id]) return false; if (o.mode === 4 && D.TR.ms[id].set && S.lv.hp < 1 && !p?.set) { const n = D.TR.ms[id].set * (S.flags.digi > S.m ? .5 : 1); if (S.cash < n) return false; pay(S, n, 'ホームページを作るお金'); } if (o.mode === 1) S.ft -= M.ft; const v = o.mode === 3 ? o.v || vendorOf(S, id) : null; S.pol.ms[id] = { mode: o.mode, v, m: S.m, lock: v?.lock > 1 ? S.m + v.lock : 0, set: p?.set || o.mode === 4, who: o.mode === 2 ? netMan(S)?.id : null }; return true; }
/* お金をかりる（組合）。万円 */
export const loanMax = S => { const inc = S.last ? S.last.inc : 80000, b = S.loans.reduce((a, l) => a + l.b, 0) / 1e4; return Math.max(0, Math.round((inc * 22 / 1e4 * (.6 + S.air / 130) - b) / 10) * 10); };
function borrow(S, y, label) { y = Math.round(y); if (!(y > 0) || y > loanMax(S) || S.ft < 1) return false; S.ft -= 1; S.loans.push({ b: y * 1e4, p: y * 1e4, r: .019, n: 84, name: label || '信用金庫' }); gain(S, y * 1e4, '信用金庫から借りた'); return true; }
/* お金を用意する：市の補助・旗の広告・寄付 */
export const KANE = { akiya: { n: '空き店の補助を、申しこむ', s: '新しい店が開く時、市が一部を出してくれる（1年）', ft: 3, cool: 12 }, digi: { n: '「見つけてもらう」の補助', s: 'ホームページ作りなどが、半分に（1年）', ft: 3, cool: 14 }, hata: { n: '旗の広告を、集める', s: '近くの会社や病院の名前を、街灯の旗に', ft: 2, cool: 12 }, kifu: { n: 'みんなの寄付（ネット）', s: 'お礼は、コロッケと、名前入りのタイル', ft: 4, cool: 20 }, itaku: { n: '市の仕事を、うける', s: '見守りと、お祭りの準備', ft: 3, cool: 12 } };
export const kaneNo = (S, k) => { const w = KANE[k].cool - (S.m - (S.flags['kn_' + k] ?? -99)); return w > 0 ? `つぎは、あと${w}か月してから` : S.ft < KANE[k].ft ? '足が足りない' : ''; };
function kane(S, k) { const E = KANE[k]; if (!E || kaneNo(S, k)) return false; S.ft -= E.ft; S.flags['kn_' + k] = S.m; const r = rnd(S.seed, S.m, 'kn', k), p = subP(S); let ok = true, n = 0; if (k === 'akiya') { ok = r < p + .12; if (ok) S.flags.akiya = S.m + 13; } else if (k === 'digi') { ok = r < p; if (ok) S.flags.digi = S.m + 13; } else if (k === 'hata') { n = Math.round((5 + 11 * r) * (.6 + S.air / 90)); S.th.flag = 1; gain(S, n * 14000, `旗の広告 ${n}枚`); } else if (k === 'kifu') { n = R1E4((220000 + 900000 * r) * Math.pow(S.air / 48, 1.7) * (1 + S.lv.sns / 130) * Math.pow(10, clamp(S.mk.big, -1, 1) * .1)); gain(S, n, 'みんなの寄付'); } else if (k === 'itaku') { ok = r < p; if (ok) { n = 300000; gain(S, n, '市の仕事'); } } say(S, { k: 'kane', x: k, ok, n }); return true; }
/* 屋根の決断（票は、出来事の側でとる） */
export const roofPlan = (S, k) => { const R = D.ROOF[k], y = Math.round(R.y * infl(S.m, .03) * (S.len < 20 ? .5 : 1) / 10) * 10, own = Math.round(y * (1 - R.sub) / 10) * 10, mon = Math.round(own * 1e4 / (R.yr * 12)); return { k, y, own, mon, yr: R.yr, mo: R.mo, per: Math.round(mon / Math.max(8, payers(S).length)) }; };
export function roofGo(S, k) { if (!D.ROOF[k] || S.proj.some(p => p.k === 'roof') || S.roof.st !== 'old') return false; const q = roofPlan(S, k); S.loans.push({ b: q.own * 1e4, p: q.own * 1e4, r: 0, n: q.yr * 12, name: '屋根の工事', roof: 1 }); S.proj.push({ k: 'roof', w: k, m: S.m, end: S.m + q.mo }); S.flags.roof = k; S.flags.roofM = S.m; return true; }
function roofDone(S, k) { if (k === 'fix') { S.roof = { st: 'fix', wear: 6, ten: S.m }; airAdd(S, 8); } else if (k === 'none') { S.roof = { st: 'none', wear: 0, ten: S.m }; airAdd(S, 6); } else { S.roof = { st: 'half', wear: 8, ten: S.m }; S.len = 10; S.from = 0; airAdd(S, 5); for (const l of S.lots) if (l.x >= 10) { if (l.st === 'shut' || l.st === 'ok') { l.st = !l.home && rnd(S.seed, 'hf', l.id) < .3 ? 'hiro' : 'ie'; l.mem = 0; } else if (l.st === 'open') { const v = S.lots.find(q => q.x < 10 && q.st === 'ok' && !q.res); if (v && l.tr > 40) { move(S, l, v); } } } } }
function move(S, a, b) { const keep = { id: b.id, x: b.x, s: b.s }, o = b.p, rent = b.rent, bt = b.tr; Object.assign(b, { ...a, ...keep, own: 0, o: { ...o, tr: bt }, rent: R1000((rent || S.mk.rent) * .8), res: 0, why: null, home: 0, hm: b.home ? 1 : 0 }); Object.assign(a, { st: 'ie', k: a.k, mem: 0, yure: 0, neo: 0, me: 0, hm: 0 }); }

/* ── 出来事 ── */
export function genEvents(S) {
  const out = [], ease = S.m < 24 ? 1 : S.m < 48 ? .85 : .7; if (S.over) return out;
  for (const id in EVENTS) { const e = EVENTS[id]; if (e.x || (e.once && S.done[id] != null)) continue; if (S.done[id] != null && S.m - S.done[id] < (e.cool || 8)) continue;
    let p = e.p(S); if (!e.pri && p < 1) p *= ease; if (p > 0 && rnd(S.seed, S.m, 'ev', id) < p) out.push({ id, w: rnd(S.seed, S.m, 'evw', id) - (e.pri || 0) }); }
  out.sort((a, b) => a.w - b.w); const r = out.slice(0, 2); for (const id in EVENTS) { const e = EVENTS[id]; if (e.x && (S.done[id] == null || !e.once && S.m - S.done[id] >= (e.cool || 6)) && !r.some(q => EVENTS[q.id].x) && e.p(S)) r.unshift({ id }); }
  return r.filter((e, i) => { const E1 = EVENTS[e.id]; if (i && !(E1.p(S) > 0)) return false; const d0 = S.done[e.id]; S.done[e.id] = S.m; e.kai = (S.evN?.[e.id] || 0) + 1;
    try { if (E1.init) E1.init(S, e, (...k) => rnd(S.seed, S.m, 'i' + e.id, ...k)); E1.t(S, e); if (!E1.c(S, e).length) throw new Error('選ぶものがない ' + e.id); (S.evN ||= {})[e.id] = e.kai; return true; } catch (x) { if (typeof globalThis.STRICT === 'function') globalThis.STRICT(e.id, x); else if (globalThis.STRICT) throw x; if (d0 == null) delete S.done[e.id]; else S.done[e.id] = d0; return false; } });   // 1つの出来事がこわれても、ゲームは止めない
}

/* ── 組合のお金（1か月）── */
export function moneyOf(S, mo = month(S.m)) {
  const p = S.pol, up = infl(S.m, .018), inn = [], out = [], I = (k, l, n) => { n = Math.round(n); if (n > 0) inn.push([k, l, n]); }, O = (k, l, n) => { n = Math.round(n); if (n > 0) out.push([k, l, n]); }, P = payers(S), kh = D.POL.kaihi.lv[p.kaihi][1];
  const kr = clamp(.82 + (S.air - 33) / 200, .74, .97); I('kaihi', `会費（${P.length}軒の、${Math.round(kr * 100)}%が入った）`, kh * P.length * kr); I('park', '駐車場', D.UN.park * (.3 + .8 * clamp((S.last?.walk || S.W0 || 600) / (S.W0 || 600), .4, 2.6)));
  const roofL = S.loans.filter(l => l.roof && l.b > 0), fuka = roofL.reduce((a, l) => a + l.p / l.n, 0); if (fuka) I('fuka', '屋根のための、積み立て', Math.min(fuka, P.length * 9000 * (.8 + S.air / 250)));
  const sub = S.lots.filter(l => l.sub), sbO = sub.filter(l => l.st === 'open'), sbX = sub.filter(l => l.st === 'ok' && !l.res); if (sbO.length) I('mata', `また貸しの、手数料（${sbO.length}軒）`, sbO.length * 6000);
  const msAll = Object.keys(p.ms).reduce((a, id) => a + (p.ms[id].mode >= 3 ? msFee(S, id) : 0), 0), wn = P.filter(l => l.tr >= 44).length; if (msAll) I('wari', `「見つけてもらう」を、店でも分ける（${wn}軒）`, Math.min(msAll * .7, wn * 2500));
  const n = 20 * (S.len < 20 ? .5 : 1), el = n * (S.th.led ? D.UN.led : D.UN.lamp) * [.8, 1.25, .7][p.akari]; O('akari', '街灯の電気代', el * infl(S.m, .02)); if (p.hoso !== 2) O('unei', '通りの放送', D.POL.hoso.y[p.hoso]); O('unei', '会計をたのむ人・上の団体の会費', D.UN.kaikei * up); O('unei', '電話・印刷・集まり', (D.UN.tel + D.UN.kaigi) * up); O('unei', 'そうじの道具・電球・ごみ', D.UN.oyakudo * up);
  if (sbX.length) O('mata', '空いている、また貸しの家賃', sbX.reduce((a, l) => a + (l.rent || S.mk.rent) * .5, 0)); for (const k of ['todoke', 'pt', 'card', 'jimu']) O(k === 'jimu' ? 'jimu' : 'kimari', { todoke: '買い物のお届け', pt: 'スタンプの道具', card: 'カードばらいの機械', jimu: '事務の人' }[k], (D.POL[k].y[p[k]] || 0) * up * (k === 'jimu' ? S.mk.kw : 1));
  for (const id in p.ms) O('ms', D.MS[id].n, msFee(S, id)); if (mo === 6) O('hoken', '1年分の保険', D.UN.hoken * up * (S.roof.st === 'none' ? .45 : S.len < 20 ? .7 : 1)); if (mo === 10 && S.roof.st !== 'none') O('yane', '屋根の、年1回の点検', D.UN.tenken * up * (S.len < 20 ? .6 : 1)); if (S.th.toilet) O('unei', 'トイレのそうじ', 16000 * up); if (S.flags.kyuryo) O('jimu', 'マネージャーの給料', S.flags.kyuryo);
  let intr = 0, prin = 0; for (const l of S.loans) if (l.b > 0) { intr += l.b * l.r / 12; prin += Math.min(l.b, l.p / l.n); } O('hensai', '借りたお金を返す', intr + prin); return { inn, out, inc: inn.reduce((a, x) => a + x[2], 0), exp: out.reduce((a, x) => a + x[2], 0) };
}
/* 通帳が、あと何か月もつか（いまのままなら） */
export function runway(S) { const X = { ...S, loans: S.loans.map(l => ({ ...l })) }; let c = S.cash; if (c < 0) return 0; for (let i = 0; i < 60; i++) { X.m = S.m + i; const q = moneyOf(X, month(X.m)); c += q.inc - q.exp; for (const r of S.recv) if (r.m === X.m) c += r.n; for (const l of X.loans) l.b = Math.max(0, l.b - l.p / l.n); if (c < 0) return i + 1; } return 60; }

/* ── 1か月すすめる ── */
const CLOSEW = { karada: '体がしんどくなって', tsugi: 'つぐ人がいなくて', tsukare: '売れない日がつづいて', kane: 'お金がつづかなくて', chain: '本社の決定で' };
export function step(S) {
  if (S.over) return null;
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], d = typeof E.auto === 'function' ? E.auto(S, e) : E.auto ?? E.c(S, e).length - 1; act(S, ['ev', e.id, d], true); }
  const m = S.m, mo = month(m), r = (...k) => rnd(S.seed, m, ...k), news = S.news.splice(0), last = S.last, own = S.own, w = D.WHO[S.cfg.who]; S.tick++; const before = { open: openN(S), al: allies(S).length };
  for (const x of S.recv) if (x.m === m) gain(S, x.n, x.label); S.recv = S.recv.filter(x => x.m > m);
  // 残った足は、あいさつ回り
  const left = Math.max(0, S.ft); if (left) trAll(S, .2 * Math.sqrt(left) * (S.cfg.who === 'na' ? 1.2 : 1)); const sari = [];
  for (const l of S.lots) if (l.tr > 40 && l.vm < m - 4 && !l.me && !l.home && l.why !== 'tokei') { const t0 = l.tr; l.tr -= .22 + (l.tr - 40) * .02; /* ハンコをくれた人は、1年は味方のまま。1年、話さずにいると、はなれる */ if (t0 >= 60 && l.tr < 60 && l.p) { if (m - Math.max(l.vm, l.am ?? m) < 12) l.tr = 60; else sari.push(l); } }
  if (sari.length) news.push(['sari', sari[0].id, `${sari.slice(0, 2).map(l => sei(l.p) + 'さん').join('と、')}${sari.length > 2 ? 'たち' : ''}と、1年、話していません。味方が、${sari.length}人、はなれました。`]);
  // 見つけてもらう力
  for (const id in D.MS) { const M = D.MS[id], p = S.pol.ms[id], e = effMs(S, id), lv = S.lv[id], nk = nameK(S, id); let g = 0, cap = 100; if (e) g = M.grow * e; else if (p?.mode === 1) { cap = 34 + 78 * own.web; g = M.grow * (.4 + own.web); own.web = Math.min(.74, own.web + .0035); } else if (p?.mode === 2) { const l = netMan(S), q = l ? l.web : 0; if (!q) { p.mode = 0; } else { cap = 26 + 70 * q; g = M.grow * (.25 + .8 * q); } } else if (p?.mode === 3) { cap = 18 + 84 * p.v.q; g = M.grow * (.1 + 1.15 * p.v.q); } g *= nk; S.lv[id] = g ? (lv > cap ? Math.max(cap, lv - M.dec) : Math.min(cap, 100, lv + g * Math.max(.16, 1 - lv / (cap + 8)))) : Math.max(0, lv - M.dec); }
  if (S.lv.meo > 8 || effMs(S, 'meo')) { let k = S.pol.ms.meo?.mode || effMs(S, 'meo') ? (effMs(S, 'meo') ? 4 : S.pol.ms.meo.mode === 3 ? 2 : 1) : 0; for (const l of opens(S)) if (k > 0 && l.gm < 1 && (l.tr > 34 || l.neo)) { l.gm = 1; k--; } }
  if (S.pol.kata) S.kt = clamp(S.kt + (1.1 + .55 * opens(S).filter(l => D.KATA[S.pol.kata].cats.includes(D.KIND[l.k].c)).length / 4 + .012 * (S.lv.sns + S.lv.llmo + S.lv.seo)) * Math.max(.2, 1 - S.kt / 112), 0, 100);
  setWill(S);
  // 工事・約束・開店
  const opened = [], solved = []; for (const p of [...S.proj]) if (m + 1 >= p.end) {
    S.proj.splice(S.proj.indexOf(p), 1);
    if (p.k === 'why') { const l = S.lots[p.id]; l.pj = null; if (l.st !== 'shut') continue; const q = D.WHY[l.why].st.find(q => q.k === p.f), ok = rnd(S.seed, p.m, 'fx', p.id, p.f) < p.p; if (ok && q.cand) mod(S, 'cand', q.cand, 4, 'お試しの店'); if (ok && q.mado) { l.know = 3; l.mado = 1; l.art = 1; trAdd(l, 6); airAdd(S, 1.6); S.cnt.wake = (S.cnt.wake || 0) + 1; news.push(['mado', p.id, `${sei(l.p)}さんの家の前が、花と灯りのまどになりました。`]); } else if (ok) { l.st = 'ok'; l.know = 3; l.yok = 1; l.cheap = q.cheap || null; l.lim = q.lim || 0; l.sub = q.sub ? 1 : 0; l.old = clamp(l.old - (['yane', 'iriguchi', 'tesuri', 'diy'].includes(p.f) ? .25 : .06), .1, 1); trAdd(l, 5); airAdd(S, 1.4); solved.push(p.id); S.cnt.wake = (S.cnt.wake || 0) + 1; news.push(['ok', p.id, `${l.home ? 'あなたの実家' : `${sei(l.p)}さん`}のシャッターが、「貸してもいい」になりました。`]); } else { trAdd(l, -3); news.push(['ng', p.id, `${sei(l.p)}さんの話は、まとまりませんでした。「${q.l}」は、うまくいかなかった。`]); } }
    else if (p.k === 'open') { const l = openShop(S, p.id, p.c, p); opened.push(p.id); news.push([p.take ? 'tsugu' : 'open', p.id, p.take ? `「${l.nm}」を、${l.p.n}さんが、つぎました。` : `「${l.nm}」（${D.KIND[l.k].n}）が、開店しました。`]); }
    else if (p.k === 'sub') { if (rnd(S.seed, p.m, 'sb', p.w) < p.p) { const y = workY(S, p.w, 1) * 1e4; if (S.cash >= y) { pay(S, y, D.WORK[p.w].n); S.proj.push({ k: 'work', w: p.w, m, end: m + D.WORK[p.w].mo }); news.push(['sub', '', `「${D.WORK[p.w].n}」の補助金が、とおりました。工事が始まります。`]); } else news.push(['subx', '', `「${D.WORK[p.w].n}」の補助金はとおりました。でも、組合がはらう分が足りず、流れました。`]); } else news.push(['subx', '', `「${D.WORK[p.w].n}」の補助金は、とおりませんでした。`]); }
    else if (p.k === 'work') { workDone(S, p.w); news.push(['work', '', D.DONE[p.w]]); } else if (p.k === 'roof') { roofDone(S, p.w); news.push(['roof', '', D.DONE[p.w]]); }
  }
  // 通りの1か月
  const W = flow(S), EV = runPlan(S, W, news), sh = {}, sales = [], mv = mget(S, 'buy'), closed = [], yure = []; let sumS = 0, cus = 0;
  for (const l of opens(S)) {
    const q = shopOf(S, W, l), K = D.KIND[l.k]; q.sales *= mv; sh[l.id] = [Math.round(q.sales), Math.round(q.prof), Math.round(q.cus * 10) / 10]; sumS += q.sales; cus += q.cus; l.nak = nakStep(S, l, q.imp); const need = needOf(S, l), trd = l.pw ? clamp((q.sales - l.pw) / l.pw, -.4, .4) : 0; l.pw = l.pw ? l.pw * .8 + q.sales * .2 : q.sales; l.sl = Math.round(q.sales); l.pf = Math.round(q.prof); l.cu = Math.round(q.cus); if (l.loan > 0) l.loan--;
    l.sv += (q.prof - need) / 1e4; if (l.own) l.sv = Math.min(l.sv, 900);
    if (S.pol.banso && l.neo && m - l.m0 < 30) l.q = clamp(l.q + [0, .22, .62][S.pol.banso], 0, 88); l.q = clamp(l.q + (l.neo ? .12 : -.045) + (l.p.a > 74 ? -.05 : 0), 15, 96);
    const want = 47 + 20 * clamp((q.prof - need) / Math.max(50000, need), -1.1, 1.1) + 60 * trd + .34 * (S.air - 45) + .14 * (l.tr - 42) - (l.p.a > 69 ? .75 * (l.p.a - 69) : 0) - (l.yr ? [0, 1.5, 5][S.pol.yoru] : 0) - (S.pol.soji ? [0, .6, 1.8][S.pol.soji] * (l.mem ? 1 : 0) : 0) + (l.heir ? 6 : 0) + (l.te != null ? 5 : 0) + (l.wk3 ? 7 : 0); l.md = clamp(l.md + (want - l.md) * .13 + 4 * (r('md', l.id) - .5), 0, 100);
    if (mo === 4) l.p.a++; if (l.me) continue;
    if (l.chain) { if (r('ch', l.id) < (q.prof < 20000 ? .028 : .004)) closed.push([l.id, 'chain']); continue; }
    if (l.yure) { l.yure--; if (l.yure <= 0 && !l.res) closed.push([l.id, l.yw]); else if (l.yure <= 0) l.yure = 1; continue; }
    /* 手もとのお金が、つきた。新しい店は、開いて1年くらいは、貯金と借金でふんばる。もう黒字なら、つづける */
    if (l.own || l.sv >= 0) l.kuru = 0; else l.kuru = (l.kuru || 0) + 1;
    if (l.kuru && (q.prof >= need || l.kuru < 4 || l.neo && m - l.m0 < BAL.funba + Math.floor(rnd(S.seed, 'fb', l.id, l.m0) * 6))) { l.md = clamp(l.md - 1.5, 0, 100); if (l.kuru === 1 && q.prof < need) news.push(['kuru', l.id, `「${l.nm}」のお金が、つきかけています。貯金をくずして、続けています。`]); }
    else if (l.kuru) { if (S.pol.banso === 2 && !l.kyu && l.tr > 50) { l.kyu = 1; l.kuru = 0; l.sv = 24; l.q = clamp(l.q + 5, 0, 88); news.push(['kyu', l.id, `「${l.nm}」のお金が、つきかけていました。売り方をいっしょに直して、もう一度がんばります。`]); } else closed.push([l.id, 'kane']); continue; }
    if (!l.own && l.neo && m - l.m0 >= 30 && q.prof > need * 1.5 && r('so', l.id) < BAL.sotsu) { closed.push([l.id, 'sotsu']); continue; }
    const a = l.p.a, hz = (a < 60 ? (l.own ? .0009 : BAL.hzt) : .00125 * Math.exp((a - 62) / 7.6)) * (l.heir === 1 ? .12 : l.heir === 2 ? .55 : 1) * (l.md < 24 ? 3.4 : l.md < 38 ? 1.9 : l.md > 64 ? BAL.mdh : 1) * (q.prof < 0 ? 1.8 : 1) * (l.wk3 ? .55 : 1) * (l.te != null ? .6 : 1);
    if (l.heir === 1 && a >= 71 && r('dg', l.id) < .02 + (a - 71) * .012) { const p0 = l.p; l.p = { ...person(S, 'h' + l.id + m, { k: l.k, a: a - 29, sei: sei(p0) }), dn: m }; l.heir = 0; l.md = 72; l.q = clamp(l.q + 5, 0, 92); l.gm = Math.max(l.gm, .6); S.cnt.kodo = (S.cnt.kodo || 0) + 1; airAdd(S, 1.5); news.push(['kodo', l.id, `「${l.nm}」が、代がわりしました。新しいあるじは、${l.p.n}さん（${l.p.a}歳）。`]); continue; }
    if (r('yu', l.id) < hz) { l.yw = !l.own ? 'tsukare' : a > 74 && r('yw', l.id) < .5 ? 'karada' : l.md < 32 ? 'tsukare' : 'tsugi'; l.yure = 3 + (r('yn', l.id) < .4 ? 1 : 0); yure.push(l.id); news.push(['yure', l.id, `「${l.nm}」の${sei(l.p)}さんが、店をやめようと考えています。`]); }
  }
  const shut = closed.map(([id, y]) => { const c = closeShop(S, id, y); news.push(['close', id, y === 'sotsu' ? `「${c.nm}」は、手ぜまになって、駅のむこうの広い店へ、うつりました。` : `「${c.nm}」は、${CLOSEW[y] || 'わけがあって'}、店を閉めました。`]); return c; });
  // 閉まっている店
  for (const l of S.lots) if (l.st === 'shut' || l.st === 'ok') { l.old = clamp(l.old + .0032, 0, 1); if (mo === 4 && l.p) l.p.a++; if (l.why === 'honbu' && l.st === 'shut' && m && m % 24 === 0) { l.p = person(S, 'hb' + l.id + m, { k: 'honbu', a: Math.round(27 + 22 * r('hb', l.id)), f: .38, ch: 'num' }); l.tr = Math.min(l.tr, 30); news.push(['tanto', l.id, `「${l.nm}」の、本社の担当が代わりました。こんどは、${sei(l.p)}さんです。`]); } if (l.home || l.why === 'tokei' || l.why === 'honbu') continue; trAdd(l, l.vm < m - 5 ? -.35 : 0); if (l.st === 'shut' && l.live && l.p.a >= 82 && r('mv', l.id) < .0042 * (l.p.a - 80)) { const p0 = l.p; l.live = 0; l.mem = 0; l.p = person(S, 'ch' + l.id + m, { a: clamp(p0.a - 30, 40, 66), sei: sei(p0) }); l.tr = clamp(l.tr * .45, 8, 60); l.why = r('mw', l.id) < .5 ? 'souzoku' : 'tooi'; l.know = 0; l.pj = null; S.proj = S.proj.filter(p => !(p.k === 'why' && p.id === l.id)); news.push(['hikkoshi', l.id, `${sei(p0)}さんが、子どもの家へ引っこしました。2階の灯りが、1つ消えました。`]); } }
  // 組合のお金
  const M = moneyOf(S, mo), once = S.once; S.once = []; S.cash += M.inc - M.exp; for (const l of S.loans) if (l.b > 0) l.b = Math.max(0, l.b - l.p / l.n); S.loans = S.loans.filter(l => l.b > 0);
  // 通りの空気・きれいさ・屋根
  const op = openN(S), good = op - before.open; S.clean = clamp(S.clean + ([34, 53, 72][S.pol.soji] - S.clean) * .22, 0, 100); if (S.roof.st !== 'none') S.roof.wear = Math.min(100, S.roof.wear + (S.roof.st === 'old' ? .34 : .13)); S.air = clamp(S.air + (36 + (op - 20) * .95 + (S.pol.hoso === 1 ? 1.5 : 0) + (S.kt > 40 ? 3 : 0) + (S.cash < 0 ? -10 : 0) + (S.clean - 50) * .06 - S.air) * .1 + msum(S, 'air'), 0, 100);
  // 体力
  const used = Math.max(0, w.feet - left); hpAdd(S, 6.2 - .74 * used + (r('hp') - .5) * 3 + (S.pol.jimu ? .8 : 0)); let sick = 0; if (own.hp <= 0) { sick = 1; own.hp = 42; (S.sick ||= []).push(m); mod(S, 'feet', -4, 2, '体をこわした'); }
  // ほかの店
  stepRivals(S, news);
  // 借りたい人
  S.cands = S.cands.filter(c => { if (c.to > m) return true; news.push(['cx', '', `${D.KIND[c.k].n}をやりたかった${sei(c.p)}さんは、ほかの街で店を開くことにしました。`]); return false; }); { const L = candL(S); let k = 0; for (let i = 0; i < 3; i++) if (r('cn', i) < L / (i ? 3 : 1.25)) k++; for (let i = 0; i < k && S.cands.length < 5; i++) { const c = genCand(S, i); news.push(['cand', c.id, `${D.KIND[c.k].n}をやりたい人が、たずねて来ました。`]); } }
  // 総会
  let vote = null; if (isMeet(m)) { vote = voteNow(S); if (vote.pass) S.over = { why: 'kaisan', m, yes: vote.yes.length, all: vote.all }; else { S.cnt.meet = (S.cnt.meet || 0) + 1; airAdd(S, m === 2 ? 6 : 1.5); if (m === 2) trAll(S, 2); } S.vt = {}; }
  // 記録
  for (const l of S.lots) l.am = l.tr >= 60 ? l.am ?? m : null;
  const R = { m, y: year(m), mo, open: op, shut: shuts(S).length, walk: Math.round(W.tot), sum: W.sum.map(Math.round), turn: W.turn.map(x => Math.round(x * 10) / 10), mix: W.mix, dead: W.dead, sh, sales: Math.round(sumS), cus: Math.round(cus), inn: M.inn, out: M.out, inc: M.inc, exp: M.exp, once, net: M.inc - M.exp + once.reduce((a, x) => a + x[1], 0), cash: Math.round(S.cash), al: allies(S).length, mem: members(S).length, pay: payers(S).length, air: S.air, clean: S.clean, hp: own.hp, left, ev: EV, opened, solved, closed: shut, yure, vote, news, lv: { ...S.lv }, kt: S.kt, wear: S.roof.wear, so: W.pl.so.map(q => q.k), sick, hist0: before.open };
  S.last = R; S.hist.push({ m, open: op, walk: R.walk, cash: R.cash, sales: R.sales, al: R.al, inc: R.inc, exp: R.exp, air: Math.round(S.air), hp: Math.round(own.hp) }); S.news = [];
  if (S.cash < 0) { S.red++; if (S.red >= 3 && !S.over) S.over = { why: 'cash', m }; } else S.red = 0; if (!S.over && sick && S.sick.length >= 3) S.over = { why: 'body', m }; if (!S.over && op < (S.len < 20 ? 7 : 10)) S.over = { why: 'few', m };
  S.mods = S.mods.filter(x => x.to > m + 1); S.m++; if (S.m % 12 === 0) { S.cya = S.cyb || {}; S.cyb = { ...S.cnt }; } if (!S.over && S.m >= D.MONTHS) S.over = { why: 'end', m }; S.ft = feetOf(S); S.tick++; S.ev = genEvents(S); return R;
}
function stepRivals(S, news) {
  for (const v of S.rv) { const r = k => rnd(S.seed, S.m, 'rs', v.id, k); if (v.st === 'new' && S.m - v.op > 5) v.st = 'open'; if (v.st !== 'open') continue; const h = { mall: S.m > 54 ? .0065 : 0, sup: S.m > 12 ? .0022 : 0, drug: .0006, conbi: .0025, road: .003, tonari: .0028 }[v.kind]; if (r('x') < h) { v.st = 'gone'; v.cl = S.m; news.push(['rgone', v.id, `「${v.n}」が、閉店しました。`]); } }
  const k = S.rv.length; if (k < 16 && rnd(S.seed, S.m, 'rn') < .024) { const kind = wpick([['drug', 5], ['conbi', 2], ['sup', 2.2], ['road', 3], ['mall', S.rv.some(v => v.kind === 'mall' && v.st !== 'gone') ? 0 : .6]], rnd(S.seed, S.m, 'rk')), n = pick({ drug: ['ドラッグ大通り', 'くすりのとなり', 'ドラッグ24', 'ドラッグこもれび'], conbi: ['コンビニ 坂の上', 'コンビニ 病院前'], sup: ['スーパーいちば', 'スーパー大川'], road: ['バイパスの新しい店', '道ぞいの回転ずし'], mall: ['スカイモール'] }[kind], rnd(S.seed, S.m, 'rm')); if (!S.rv.some(v => v.n === n && v.st !== 'gone')) { S.rv.push({ id: 'r' + k, kind, n, pow: .6 + .5 * rnd(S.seed, S.m, 'rp'), ang: 6.28 * rnd(S.seed, S.m, 'ra'), d: .4 + .5 * rnd(S.seed, S.m, 'rd'), st: 'new', op: S.m }); news.push(['rnew', 'r' + k, `「${n}」が、街にできました。`]); } }
}
