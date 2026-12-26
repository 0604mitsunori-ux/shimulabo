// 歯科クリニック経営ゲームの計算。画面には触らない（Nodeでも動く）。運は「種＋月＋名前」から作るので、判断を変えても運の並びはずれない。
import * as D from './data.js';
import { EVENTS } from './events.js';
import * as V from './rivals.js';
import { nameOf } from './namae.js';
import { townWord } from './namae-core.js';
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const sig = x => 1 / (1 + Math.exp(-x));
export function rnd(seed, ...k) {
  let h = 2166136261 ^ seed; const s = k.join('|');
  for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619);
  h ^= h >>> 13; h = Math.imul(h, 0x5bd1e995); h ^= h >>> 15; h = Math.imul(h, 0x27d4eb2d); h ^= h >>> 15;
  return (h >>> 0) / 4294967296;
}
const pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];
export const R1000 = n => Math.round(n / 1000) * 1000, R1E4 = n => Math.round(n / 1e4) * 1e4;
export const month = m => (m + D.START.mo - 1) % 12 + 1, year = m => D.START.y + Math.floor((m + D.START.mo - 1) / 12);
const SEAS = [.95, .97, 1.07, .98, .96, 1.05, 1.07, .99, .97, 1, 1, 1.05];       // 6〜7月は学校の検診の紙を持った子ども、3月と12月は「今のうちに」
export const aiShare = m => .05 + .034 * m / 12;                                   // 歯医者を探すときにAIに聞く人の割合（設定）
const infl = (m, r) => Math.pow(1 + r, m / 12);
export const shortOf = n => n.replace(/^(.+?)市(.+区)$/, '$2').replace(/(.{2,})(市|区|町|村)$/, '$1');
const P0 = 8900, PH = 7900, KP = .74;                                              // 1回の治療・定期検診でいただく保険のお金、子どもの治療の割合
export const WIN = .285;                                                            // 窓口で先に入る割合（のこりは2か月後）

const REG = [[1, 1, 20.4], [2, 7, 26.9], [8, 15, 25.3], [16, 18, 21.7], [19, 20, 25.3], [21, 24, 25.8], [25, 30, 21.7], [31, 39, 18.5], [40, 47, 20.7]];
export const kyujin = code => REG.find(r => +String(code).padStart(5, '0').slice(0, 2) <= r[1])[2];   // 新卒の衛生士1人に来る求人の数（地区ごと）
/* 街のデータ（国の統計）→ 場所ごとの、通える範囲の人・ライバルの数・家賃 */
export function market(c, pref, locId) {
  const L = D.LOCS[locId], [code, name, kana, pop, pop0, day, young, old, , inc, dc, , birth, area, lc, lh, est] = c;
  const d = day / Math.max(30, area), u = clamp((Math.log10(d + .02) + .5) / 3.1), N = .6 * pop + .4 * day, per = dc / Math.max(200, N) * 1000, perS = .54 * Math.pow(Math.max(.02, per) / .54, .8);
  let T = Math.min(N * .92, 1950 * Math.sqrt(d) + 4400 * Math.pow(1 - u, 1.2)) * L.T * (L.park ? 1 + .3 * (1 - u) : 1), nR = T / 1000 * perS * L.conc, full = 0;
  if (nR > 14) { T *= 14 / nR; nR = 14; full = 1; } nR = Math.round(nR); if (dc > 0 && T > 5000) nR = Math.max(1, nR);
  const base = L.rent[0] === 'c' ? lc : lh, tsubo = Math.max(3200, 89 * Math.pow(base, .42) * L.rent[1]), rich = inc / 350, Q0 = T * .0185 * (1 + .1 * u);
  return { code, name, kana, loc: locId, short: shortOf(name), pref: pref[0], d, u, T, Q0, nR, full, per, ppc: N / Math.max(1, dc), tsubo: Math.round(tsubo / 10) * 10, mw: pref[1], wage: pref[1] / 1180, rich, pk: clamp(Math.pow(T / Math.max(1, nR + 1) / 1900, .7), .55, 1.7),
    kid: young * L.kid, old: clamp(old * L.old, .04, .6), g: Math.pow(pop / Math.max(1, pop0), .2) - 1, est, pop, day, young, elder: old, inc, dc, birth, kj: kyujin(code), sup: 22.5 / kyujin(code) * L.hire };
}
/* 開院にかかるお金 */
export const xray = 4800000;
export function opening(mk, o) {
  const z = D.SIZES[o.size], l = D.LEVELS[o.level], L = D.LOCS[o.loc], old = o.loc === 'old', rent = R1000(mk.tsubo * z.tsubo * (L.open7 ? 1.15 : 1)), k = old ? .45 : 1;
  const it = [[old ? 'ゆずり受けるお金（患者さんのカルテ・設備）' : '保証金（家賃の8か月分）', old ? L.buy : rent * 8], ['内装の工事', R1E4(l.per * z.tsubo * L.tf * (old ? .8 : 1))], [`診療台${z.chairs}台`, R1E4(z.chairs * 3700000 * l.eq * (old ? .35 : 1))], ['レントゲン・滅菌器・コンプレッサー', R1E4((xray + 3400000) * l.eq * k)], ['受付のパソコン・予約とカルテの仕組み', 2600000], ['家具・看板・制服', R1E4(1100000 + z.tsubo * 26000)], ['はじめの材料・届け出・採用', 2800000]];
  if (o.loc === 'road') it.push(['駐車場の整備', 3800000]);
  if (o.naikan) it.push(['内覧会（開院前の見学会）', NAI[o.naikan].cost]);
  return { rent, items: it, sum: it.reduce((a, b) => a + b[1], 0), dep: it[1][1] + it[2][1] + it[3][1] + it[4][1] + (old ? L.buy : 0) };
}
export const NAI = { self: { n: '自分たちでやる', cost: 250000, g: 26, hp: 8 }, pro: { n: '専門の会社にたのむ', cost: 1300000, g: 78, hp: 3 } };
export function newGame(o, city, pref) {
  const mk = market(city, pref, o.loc), w = D.WHO[o.who], op = opening(mk, o), z = D.SIZES[o.size], old = o.loc === 'old', r = (...k) => rnd(o.seed, ...k);
  const S = { v: 1, seed: o.seed, m: 0, cfg: { ...o }, mk, open: op,
    cash: w.own + o.loan - op.sum, loan: { b: o.loan, p: o.loan, r: .028, n: 168, g: 12, name: '開院のときの借入（15年）' }, loans: [], leases: [], ar: [],
    shop: { chairs: z.chairs, max: z.max, tsubo: z.tsubo, level: o.level, atm: D.LEVELS[o.level].atm - (old ? 8 : 0), sign: o.level > 1 ? 1 : o.level ? 1 : 0, dirt: o.level ? 2 : 14, wear: o.level === 0 || old ? 46 : 0, rent: op.rent, gear: {}, room: 0 },
    pol: { week: D.LOCS[o.loc].open7 ? 7 : 5, od: 5, sun: 0, hours: 'std', pace: 'std', jihi: 'show', price: 1, chart: 1, acct: 1, soc: 0, ot: 0, meet: 0, school: 0, hire: { dh: 'off', da: 'off', rc: 'off', dr: 'off' }, w: {}, ms: {}, st: {}, menu: { cera: 1, white: 1, dent: 1 }, words: ['near', 'city', 'pain'] },
    own: { hp: 100, skill: w.skill, talk: w.talk, web: w.web, mng: w.mng, sk: {}, u: {} }, auth: {}, cert: {}, fame: w.soc ? .08 : 0, proj: [], tdk: {}, wr: 50,
    staff: [], cand: [], lv: { meo: 5, review: 0, hp: 0, seo: 0, llmo: 0, sns: 0, yt: 0, yoyaku: 0, line: 0, hagaki: 0, kenko: 0 }, fol: 0, rev: { n: 0, avg: 3.7 }, fans: 0, tx: 0, kan: 0, orph: 0,
    mods: [], ev: [], done: {}, once: [], hist: [], red: 0, over: null, log: [], food: 1, kin: 1, rvs: 1, tax: { prof: 0, jihi: 0 }, sid: 1, flags: {}, news: [], aiS: aiShare(0) };
  if (w.soc) { S.auth[w.soc] = { mon: 62, on: 1 }; S.cert[w.soc] = 1; S.pol.st[w.soc] = { since: -62 }; if (o.nv) { S.li = { [w.soc]: { nm: '*' } }; S.cup = { [w.soc]: 26 }; } }   // 名簿の医院の名前は、前の勤め先のまま
  for (const k in D.ROLES) S.pol.w[k] = R1000(wageNow(S, k));
  S.rv = V.genRivals(S);
  // はじめのスタッフ（開院前に決まっていた人）。衛生士が見つかっているかは運
  hireStart(S, 'da', r('sda')); hireStart(S, 'rc', r('src')); if (r('sdh') < .3 + .25 * mk.u) hireStart(S, 'dh', r('sdh2'));
  if (old) { S.fans = Math.round(560 + 420 * r('of')); S.tx = 150; S.rev = { n: 6, avg: 3.6 }; const s = hireStart(S, 'da', .9); s.age = 58; s.skill = 74; s.tal = 78; s.name = pick(D.PNAME, r('on')) + ' よしこ'; }
  if (o.naikan) { S.nai = NAI[o.naikan].g * (.75 + .5 * r('nk')) * (.8 + .4 * clamp(mk.T / 16000)); S.own.hp -= NAI[o.naikan].hp; }
  S.ev = genEvents(S); return S;
}
function hireStart(S, role, x) { const s = cand(S, role, 0, 'start', { skill: 34 + 30 * x }); s.start = 0; s.mood = 72; s.cond = null; S.staff.push(s); return s; }
/* ── 部品 ── */
export const wageNow = (S, k) => D.ROLES[k].wage * (k === 'dr' ? 1 + .3 * (S.mk.wage - 1) : 1 + .85 * (S.mk.wage - 1)) * Math.pow(k === 'dh' ? 1.028 : k === 'dr' ? 1.02 : 1.03, S.m / 12) * (S.wup || 1);
export const pay = (S, n, label) => { S.cash -= n; S.once.push([label, -n]); }, gain = (S, n, label) => { S.cash += n; S.once.push([label, n]); };
export const mod = (S, k, v, mon, why) => S.mods.push({ k, v, to: S.m + mon, why });
export const mget = (S, k) => S.mods.reduce((a, b) => b.k === k && S.m < b.to ? a * b.v : a, 1);
export const hpAdd = (S, n) => { S.own.hp = clamp(S.own.hp + n, 0, 100); };
export const crew = (S, k) => S.staff.filter(s => s.start <= S.m && (!k || s.role === k));
export const fte = (S, k) => crew(S, k).reduce((a, s) => a + s.fte, 0);
/* トリニアス（実在の会社・PR）。どの医院でも、いつでもたのめる。効きめはこのゲームの設定 */
export const trin = id => { const T = D.TR.ms[id]; return T ? { id, slot: 't', epoch: 0, tr: 1, name: `トリニアス（${T.p}）`, person: D.TR.who, fee: T.fee, mon: T.mon || T.fee, lock: 1, q: 1.25, sg: [] } : null; };
/* いま効いている力の出どころ。LLMO prime には、地図の対策と記事づくりも入っている */
export const eff = (S, id) => { const p = S.pol.ms[id]; if (p?.mode === 3 && p.v.tr) return { p, k: 1 }; const L = S.pol.ms.llmo, i = L?.mode === 3 && L.v.tr && S.lv.hp ? D.TR.ms.llmo.inc[id] : 0; return i ? { p: L, k: i, by: 'llmo' } : { p, k: 0 }; };
export const isTr = (S, id) => eff(S, id).k > 0;
export function vendor(S, id, slot, epoch = Math.floor(S.m / 4)) {
  const at = (s, k, n) => Math.floor(rnd(S.seed, 'v', id, s, epoch, k) * n), uniq = (k, n) => { if (typeof slot !== 'number') return at(slot, k, n); const L = []; for (let s = 0; s <= slot; s++) { let j = at(s, k, n); while (L.includes(j)) j = (j + 1) % n; L.push(j); } return L[slot]; };
  if (slot === 't') return trin(id);
  const M = D.MEAS[id], r = (...k) => rnd(S.seed, 'v', id, slot, epoch, ...k), t = r('t'), q = t < .28 ? .12 + r('q') * .25 : t < .72 ? .42 + r('q') * .28 : .74 + r('q') * .26;
  const [lo, hi] = M.ad ? [30000, 80000] : M.pro || [M.plans?.[0] || 30000, M.plans?.[2] || 80000], fee = (M.once ? R1E4 : R1000)(lo + (hi - lo) * clamp(.25 * q + .75 * r('fee'))), sg = [], used = {};
  for (let i = 0; i < 3; i++) { const x = r('s', i), a = x < .3 ? 'neutral' : (x - .3) / .7 < q ? 'good' : 'bad'; let j = Math.floor(r('sj', i) * D.SIGNS[a].length); while (used[a + j]) j = (j + 1) % D.SIGNS[a].length; used[a + j] = 1; sg.push(D.SIGNS[a][j]); }
  const lk = r('lock'), lock = M.once || id === 'flyer' ? 0 : q < .4 ? (lk < .5 ? 12 : lk < .7 ? 24 : 6) : lk < .5 ? 1 : lk < .8 ? 6 : 12;
  return { id, slot, epoch, name: D.VNAME[uniq('n', D.VNAME.length)], person: D.PNAME[uniq('p', D.PNAME.length)], face: uniq('f', 6), fee, mon: M.mon ? R1000(M.mon[0] + (M.mon[1] - M.mon[0]) * r('mon')) : fee, lock: sg.includes('契約は1か月ごとでよいと言った') ? 1 : lock, q, sg };
}
export const skillOf = (S, id) => clamp(S.own.web + (S.own.sk[id] || 0) + (id === 'yt' || id === 'kenko' ? (S.own.talk - 50) / 130 : 0), 0, .74);
export function qual(S, id) { const p = S.pol.ms[id]; if (!p?.mode) return 0; if (p.mode === 1) return skillOf(S, id); if (p.mode === 2) { const b = crew(S).sort((a, b) => b.web - a.web)[0]; return b ? b.web : 0; } return p.v.q; }
export const isLate = S => S.pol.hours === 'eve' || S.pol.sun || S.pol.week === 7;
export const can = (S, k) => k === 'imp' ? !!(S.own.u.imp && S.shop.gear.ct) : k === 'ortho' ? !!S.own.u.ortho : k === 'endo' ? !!(S.own.u.endo && S.shop.gear.micro) : k === 'visit' ? !!(S.own.u.visit && S.shop.gear.visit) : k === 'white' ? fte(S, 'dh') > 0 : true;
export const words = S => Object.keys(D.WORDS).filter(k => { const n = D.WORDS[k].need; return !n || (n === 'late' ? isLate(S) : can(S, n)); });
export const wordName = (S, k) => D.WORDS[k].n.replace('{街}', townWord(S.mk.name));
/* 医院の名前の力。cfg.nv がある医院（名前の仕組みができてから始めた医院）だけに効く */
const NM0 = { pt: {}, seo: 0, ai: 0, ref: 1, churn: 1, walk: 1, kid: 1, g: 0, z: 0, stf: 0, ad: 0 };
export const nm = S => S.nm ?? S.cfg.name, NMAX = 16, nameCost = S => R1000((420000 + S.shop.chairs * 25000) * [1, 1.35, 2][S.shop.sign]);
export const nameFx = S => { if (!S.cfg.nv) return NM0; let N = nameOf(nm(S), S.mk); if (S.flags.nfix === nm(S) && N.ad) N = nameOf(N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join(' '), S.mk); return S.flags.furi === nm(S) && N.M.hard.length ? { ...N, ref: Math.max(N.ref, .96), churn: Math.min(N.churn, 1.006), walk: N.walk / .97, ai: Math.max(N.ai, -1) } : N; };
/* 名前だけを変えて、地図の順位をくらべる（口コミ20件・★4.0・地図の対策が3分の1すすんだ医院で。まわりは、その街の数の医院） */
export function nameRank(mk, name) {
  const N = nameOf(name, mk), n = Math.max(3, Math.min(20, mk.nR + 1)), base = V.mapPt(35, 20, 4, 5, 1), sp = i => 58 - 30 * Math.pow(i / Math.max(1, n - 1), .72) * (1 + .02 * n), at = p => { let r = 1; for (let i = 0; i < n - 1; i++) if (sp(i) + 6 > base + p) r++; return r; };
  return { N, r: ['city', 'near', 'rec', 'kids'].map(k => ({ k, n, a: at(0), b: at(N.pt[k]) })) };
}
export function rename(S, n, free) { n = String(n || '').trim().slice(0, NMAX); const c = free ?? nameCost(S); if (!n || n === nm(S) || nameOf(n, S.mk).ng.length || S.cash < c || (free == null && S.flags.ren > S.m - 6)) return false; pay(S, c, '看板のかけかえと、名前を変える届け出'); if (S.li?.isikai) S.li.isikai = { nm: liName(S, 'isikai'), nm2: n, at2: S.m + 2 }; S.nm = n; S.flags.ren = S.m; mod(S, 'ref', .84, 4, '医院の名前が変わって、まだ覚えられていない'); return true; }
/* 学会の名簿（だれでも見られるページ）。資格を取った人が、自分で申しこむと、医院の名前がのる。S.li[k] = { nm: いまのっている名前（'*'＝前の勤め先）, nm2, at2: 申しこんだ名前と、のる月 }。S.cup[k] は資格の更新の月 */
export const LW = { perio: 'clean', imp: 'imp', ortho: 'ortho', kids: 'kids' };
export const certOn = (S, k) => S.cert[k] || 0;
export const liName = (S, k) => { const l = S.li?.[k]; return !l ? '' : l.at2 != null && l.at2 <= S.m ? l.nm2 : l.nm || ''; };
export const liOn = (S, k) => { const n = liName(S, k); return !n || n === '*' || (k !== 'isikai' && !certOn(S, k)) ? 0 : n === nm(S) ? 1 : .35; };   // 名前が前のままだと、AIも人も、この医院だと気づきにくい
/* AIは、医院のページの外（学会・役所・新聞など）にも同じことが書いてあるかを手がかりにする。w＝ねらう言葉 */
export function liAi(S, w) { let a = 0; for (const k in S.li || {}) { const on = liOn(S, k); if (!on) continue; const c = certOn(S, k) > 1; a += on * (k === 'isikai' ? 1.5 : LW[k] === w ? (c ? 13 : 8) : w === 'rec' || w === 'city' ? (c ? 4.5 : 3) : (c ? 2 : 1.2)); } return Math.min(a, 17); }
/* AIは、本人のホームページだけでは、いつも名前を出してはくれない。学会の名簿のような「ほかの人が書いたページ」があるほど、名前を出す割合の上限が上がる */
export const aiTop = (S, li, ta) => Math.min(.95, .58 + .022 * li + (S.pol.ms.portal?.mode ? .03 : 0) + .05 * clamp(S.fame) + (ta ? .1 : 0));
export const liTop = S => Object.keys(LW).reduce((a, k) => Math.max(a, liOn(S, k) * (certOn(S, k) > 1 ? 1 : .55)), 0);   // 名簿にのっている資格の重さ 0〜1
export function apply(S, k, free) { const n = liName(S, k); if (!S.cfg.nv || k === 'isikai' || !LW[k] || !certOn(S, k) || !S.auth[k]?.on || n === nm(S) || (S.li?.[k]?.at2 > S.m && S.li[k].nm2 === nm(S))) return false; const tr = isTr(S, 'llmo'); if (!free && !tr) hpAdd(S, -1); (S.li ||= {})[k] = { nm: n, nm2: nm(S), at2: S.m + (tr ? 1 : 2) }; return true; }
/* ねらう言葉ごとの順位。上にいるライバルの名前も持つ */
export function wordTable(S) {
  const { mk, lv, rev, pol } = S, ai = aiShare(S.m), pen = S.flags.pen > S.m ? 24 : 0, sg = [], N = nameFx(S), nv = S.cfg.nv, tm = isTr(S, 'meo'), ts = isTr(S, 'seo'), ta = isTr(S, 'llmo'), stop = S.flags.stop > S.m;
  for (const k of words(S)) {
    const w = D.WORDS[k], f = pol.words.includes(k), ce = S.cert[k === 'kids' ? 'kids' : k === 'imp' ? 'imp' : k === 'ortho' ? 'ortho' : k === 'clean' ? 'perio' : '_'] || 0, au = S.fame * 9 + ce * 6, li = nv ? liAi(S, k) : 0, auA = nv ? S.fame * 9 + ce * 2.5 + li : au;
    const me = { map: V.mapPt(lv.meo * (f || tm ? 1 : .74), rev.n, rev.avg, 5, f, pen) + (N.pt[k] || 0) + (tm ? lv.meo * .05 : 0) - (stop ? 90 : 0), seo: lv.hp ? V.seoPt(lv.seo * (f || ts ? 1 : .52), rev.n, lv.hp, f, au) + N.seo : null, xm: stop ? 0 : tm ? 1.3 : 1, xs: ts ? 1.6 : 1, xa: ta ? 1.5 : 1, ai: N.ai + V.aiPt(lv.llmo * (f || ta ? 1 : .52), rev.n, rev.avg, lv.hp, f, auA, (pol.ms.portal?.mode ? 4 : 0) + lv.yt * .05 + lv.kenko * .03) };
    const L = V.rankings(S, k, me), kf = k === 'kids' ? clamp(mk.kid / .11, .3, 1.8) : 1, n = w.v * mk.T / 1000 * .32 * Math.pow(1 + mk.g, S.m / 12) * kf, gen = !['white', 'cera', 'imp', 'ortho', 'visit'].includes(k);
    const rk = A => A.findIndex(x => x.me) + 1, ga = L.A.find(x => x.me), tp = nv ? aiTop(S, li, ta) / .95 : 1, ms = k === 'near' ? 1 : k === 'pain' ? .45 : k === 'city' ? .3 : .22;
    sg.push({ k, f, gen, name: wordName(S, k), n: L.M.length, map: rk(L.M), seo: me.seo == null ? 0 : rk(L.G), ai: ga.p * tp, aiR: rk(L.A), L, vm: n * ms * (1 - ai * .4), vs: n * (1 - ms) * (1 - ai * .7), va: n * ai * (nv ? .78 : .5) * (w.ai || 1), ...(nv ? { m0: N.pt[k] ? L.M.filter(x => !x.me && x.s >= me.map - N.pt[k]).length + 1 : 0, li, ai0: li ? V.aiP(L.A, me.ai - li) * aiTop(S, 0, ta) / .95 : 0 } : 0) });
  }
  return sg;
}
/* どこまで診られるか（先生・衛生士・診療台） */
export const openWeek = S => fte(S, 'dr') > 0 ? S.pol.week : Math.min(S.pol.week, S.pol.od);
export function capacity(S) {
  const { shop, pol, own } = S, H = D.HOURS[pol.hours], P = D.PACE[pol.pace], week = openWeek(S), od = Math.min(pol.od, week), soc = Object.keys(pol.st).reduce((a, k) => a + (D.STUDY[k].off || 0) / 12, 0), days = Math.max(1, week * 4.33 - .7 - (month(S.m) === 8 || month(S.m) === 1 ? 2 : month(S.m) === 5 ? 1.5 : 0)) * mget(S, 'open'), hk = H.h / 8;
  const ownD = Math.max(0, od / Math.max(.1, week) * days - soc), drs = crew(S, 'dr'), dr = drs.reduce((a, s) => a + s.fte, 0), da = fte(S, 'da'), rc = fte(S, 'rc'), nDoc = (ownD / Math.max(1, days)) + dr, a = nDoc ? Math.max(0, da - Math.max(0, .6 - rc)) / nDoc : 0;
  const per = (9.5 + 8.5 * clamp(a) + 3 * clamp(a - 1)) * P.c * hk * (.93 + .07 * Math.min(1, rc)), hpF = own.hp < 40 ? 1 - (40 - own.hp) / 40 * .22 : 1, brk = shop.brk ? 1 - shop.brk / shop.chairs * .9 : 1;
  let doc = per * (ownD * hpF * (.86 + own.skill / 460) + drs.reduce((x, s) => x + s.fte * Math.min(days, 21.5) * (.78 + s.skill / 420), 0)) * (pol.ot ? 1.06 : 1);
  const dh = crew(S, 'dh').reduce((x, s) => x + s.fte * (.78 + s.skill / 330), 0) * 7.3 * hk * Math.min(days, 21.5) * (pol.ot ? 1.05 : 1);
  const slot = shop.chairs * H.h * 2 * .88 * days * brk, use = doc * .92 / P.c * 1 + dh * 1.7, k = use > slot ? slot / use : 1; let dh2 = dh * k; doc *= k;
  const by = k < .97 ? 'chair' : dh < 1 ? 'dh' : 'staff'; return { days, doc, dh: dh2, tot: doc + dh2, slot, use, k, by, week, ownD, a, nDoc, per, emp: Math.max(0, 1 - use / slot) };
}
/* 体力の見こみ */
export function hpPlan(S) {
  const { pol, own } = S, H = D.HOURS[pol.hours], cp = capacity(S), it = [], load = S.last ? S.last.load : .5, n = S.staff.length, r1 = x => Math.round(x * 10) / 10;
  it.push([`診療（週${Math.min(pol.od, cp.week)}日）`, -r1(cp.ownD * (H.h + 1.2) / 200 * 38.5 * (1 + .35 * clamp(load - .85, 0, .55)) * (pol.pace === 'quick' ? 1.1 : 1))]);
  it.push([fte(S, 'rc') >= 1 ? 'レセプトの確認（月はじめ）' : 'レセプト作り（月はじめ）', fte(S, 'rc') >= 1 ? -2 : -5]); if (pol.chart) it.push(['カルテをていねいに書く', -2.5]);
  it.push([pol.acct ? '税理士とのやりとり' : 'お金の計算', pol.acct ? -1 : -5]); if (n) it.push(['スタッフとの相談', -r1(n * .85 * (1.35 - own.mng))]); if (pol.meet) it.push(['1人ずつと話す時間', -3]);
  for (const id in pol.ms) { const p = pol.ms[id]; if (p.mode === 1 && D.MEAS[id].self) it.push([D.MEAS[id].s, -D.MEAS[id].self]); else if (p.mode === 3 && !p.once) it.push([D.MEAS[id].s + '（業者と打ち合わせ）', -1]); }
  for (const id in pol.st) it.push([D.STUDY[id].n, -D.STUDY[id].hp]); for (const p of S.proj) it.push([D.COURSE[p.k].n, -r1(D.COURSE[p.k].hp / D.COURSE[p.k].mon)]);
  const h = Object.values(pol.hire).filter(x => x !== 'off').length; if (h) it.push(['求人と面接', -1.5 * h]); if (pol.school) it.push(['学校まわり・実習生', -1.5]); if (S.visitOn) it.push(['訪問診療', -4]);
  it.push(['休んで回復', pol.od >= 7 ? 41 : pol.od >= 6 ? 48 : pol.od <= 4 ? 56 : 54]); const sum = r1(it.reduce((a, b) => a + b[1], 0)); return { it, sum, end: clamp(own.hp + sum, 0, 100) };
}
/* ── 操作（記録して、あとで同じ運のまま計算し直せる） ── */
export function act(S, a, silent) {
  const [t, x, y] = a; let ok = true;
  if (t === 'pol') { if (x === 'soc' && S.pol.soc) return false; S.pol[x] = y; } else if (t === 'hire') S.pol.hire[x] = y; else if (t === 'offer') S.pol.w[x] = Math.max(R1000(S.mk.mw * 160), y); else if (t === 'words') S.pol.words = x.slice(0, 3);
  else if (t === 'ms') ok = setMeas(S, x, y || { mode: 0 }); else if (t === 'st') ok = study(S, x, y); else if (t === 'crs') ok = course(S, x); else if (t === 'tdk') ok = todoke(S, x);
  else if (t === 'eq') ok = buy(S, x, y); else if (t === 'take') ok = take(S, x, y); else if (t === 'no') S.cand = S.cand.filter(c => c.id !== x);
  else if (t === 'fire') { const s = S.staff.find(c => c.id === x); if (s) { S.staff = S.staff.filter(z => z !== s); pay(S, s.wage, 'やめてもらうスタッフへの手当'); S.wr -= 7; S.staff.forEach(z => z.mood -= 9); } else ok = false; }
  else if (t === 'raise') { const s = S.staff.find(c => c.id === x); if (s) { s.wage += y; s.mood = clamp(s.mood + 13, 0, 100); } else ok = false; }
  else if (t === 'rest') { if (S.m - (S.flags.rest ?? -9) < 6) ok = false; else { S.flags.rest = S.m; hpAdd(S, 24); mod(S, 'open', fte(S, 'dr') > 0 ? .93 : .78, 1, '院長の夏休み・冬休み'); S.staff.forEach(s => { s.mood = clamp(s.mood + 5, 0, 100); }); } }
  else if (t === 'loan') ok = borrow(S, x, y); else if (t === 'name') ok = rename(S, x); else if (t === 'li') ok = apply(S, x); else if (t === 'talk') { hpAdd(S, -1); S.flags['tk' + x] = 1; }
  else if (t === 'ask') { const e = S.ev.find(e => e.id === x && !e.sel); if (e && !e.asked) { e.asked = 1; EVENTS[x].ask?.f(S, e); } else ok = false; }
  else if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); if (e) { const c = EVENTS[x].c(S, e); e.sel = 1; e.pick = y; const z = c[Math.min(y, c.length - 1)]; e.res = z.f ? z.f(S, e, (...k) => rnd(S.seed, S.m, 'e' + x, ...k)) || '' : ''; } else ok = false; }
  if (ok && !silent) S.log.push([S.m, a]); return ok;
}
function setMeas(S, id, p) {
  const M = D.MEAS[id], cur = S.pol.ms[id]; if (!M) return false;
  if (p.mode && ((M.need && !S.lv[M.need]) || (p.mode === 1 && M.noself && !M.plans) || (p.mode === 2 && (!M.staff || !S.staff.length)) || (p.mode === 3 && ((!M.pro && !M.ad) || !p.v)) || p.mode > 3)) return false; // 画面で選べないものは、うけつけない
  if (cur && cur.mode === 3 && cur.v.lock > 1 && !M.once) { const left = cur.since + cur.v.lock - S.m; if (left > 0 && (p.mode !== 3 || p.v.name !== cur.v.name)) pay(S, Math.round(left * cur.v.fee * .5), `${M.n}の契約を途中でやめたお金`); }
  if (!p.mode) { delete S.pol.ms[id]; return true; }
  const q = { mode: p.mode, since: cur && cur.mode === p.mode && (p.mode !== 3 || (p.v && cur.v && p.v.name === cur.v.name)) ? cur.since : S.m, budget: M.ad ? clamp(p.budget || M.min, M.min, M.max) : 0, plan: p.plan ?? 1 };
  if (p.mode === 3) q.v = p.v.q != null ? p.v : vendor(S, id, p.v.slot, p.v.epoch);
  if (M.once) {
    if (S.lv.hp && !p.redo) return false;
    if (p.mode === 1) { pay(S, M.selfCost, 'ホームページ作成サービスの代金'); hpAdd(S, -M.self); S.flags.hpNew = { m: S.m + 1, q: 16 + 32 * skillOf(S, id), mon: 1500, by: 0 }; }
    else { pay(S, q.v.fee, `ホームページ制作（${q.v.name}）`); S.flags.hpNew = q.v.tr ? { m: S.m + 1, q: 100, mon: q.v.mon, by: 1, tr: 1 } : { m: S.m + 2, q: 34 + 60 * q.v.q, mon: q.v.mon, by: q.v.q }; }
    return true;
  }
  if (id === 'llmo' && q.v?.tr) for (const k in D.TR.ms.llmo.inc) if (S.pol.ms[k]?.v?.tr) delete S.pol.ms[k];   // 中に入っているものは、二重に払わない
  S.pol.ms[id] = q; return true;
}
/* 学会や会に入る・やめる。学会をやめると、資格も名簿も消える */
function study(S, id, on) { const A = D.STUDY[id]; if (!on) { delete S.pol.st[id]; if (S.auth[id]) S.auth[id].on = 0; if (S.cfg.nv) { if (S.li) delete S.li[id]; if (S.cert[id]) { S.cert[id] = 0; S.fame = clamp(S.fame - .05); } } return true; } if (S.pol.st[id] || S.cash < A.once || (A.need === 'hp' && !S.lv.hp)) return false; if (A.once && !S.flags['in_' + id]) pay(S, A.once, `${A.n}：はじめのお金`); S.flags['in_' + id] = 1; S.pol.st[id] = { since: S.m, q: A.luck ? rnd(S.seed, 'juku', S.m) : 0 }; if (A.g === 'soc') (S.auth[id] ||= { mon: 0 }).on = 1; if (S.cfg.nv && id === 'isikai') (S.li ||= {}).isikai = { nm: '', nm2: nm(S), at2: S.m + 2 }; return true; }
function course(S, k) { const C = D.COURSE[k]; if (S.own.u[k] && k !== 'talk' || S.proj.some(p => p.k === k) || S.proj.length >= 2 || S.cash < C.cost) return false; pay(S, C.cost, C.n); S.proj.push({ k, end: S.m + C.mon }); return true; }
export const tdkNeed = (S, k) => { const T = D.TODOKE[k], o = []; for (const g of T.need || []) if (!S.shop.gear[g]) o.push(D.EQUIP[g].n); if (k === 'kokan' && !S.tdk.kansen) o.push(D.TODOKE.kansen.n); if (T.role && fte(S, T.role) < 1) o.push('衛生士1人'); if (T.rec && S.fans < T.rec) o.push(`定期検診の人${T.rec}人`); return o; };
function todoke(S, k) { if (S.tdk[k] || tdkNeed(S, k).length) return false; hpAdd(S, -D.TODOKE[k].hp); S.tdk[k] = S.m + 1; if (k === 'base') S.staff.forEach(s => s.mood = clamp(s.mood + 5, 0, 100)); return true; }
export const price4 = (S, id) => id === 'renew' ? R1E4(D.LEVELS[Math.min(3, S.shop.level + 1)].per * S.shop.tsubo * .55) : id === 'chair' ? D.EQUIP.chair.cost : id === 'over' ? D.EQUIP.over.cost * Math.max(1, S.shop.chairs / 3) : id === 'room' ? D.EQUIP.room.cost * S.shop.chairs / 3 : D.EQUIP[id].cost;
export const leaseFee = c => R1000(c * .0142);                                       // 7年リースの月額
function buy(S, id, how) {
  const s = S.shop, c = Math.round(price4(S, id)), E = D.EQUIP[id], ls = how === 'lease' && E.lease; if (!ls && S.cash < c) return false;
  if (id === 'chair') { if (s.chairs >= s.max) return false; s.chairs++; } else if (id === 'sign1') { if (s.sign >= 1) return false; s.sign = 1; } else if (id === 'sign2') { if (s.sign >= 2) return false; s.sign = 2; }
  else if (id === 'clean') { s.dirt = Math.max(0, s.dirt - 28); s.wear = Math.max(0, s.wear - 4); } else if (id === 'over') s.wear = Math.max(0, s.wear - 60); else if (id === 'room') { if (s.room) return false; s.room = 1; s.atm = Math.min(96, s.atm + 8); }
  else if (id === 'renew') { if (s.level >= 3) return false; s.level++; s.atm = Math.max(s.atm, D.LEVELS[s.level].atm); s.dirt = 0; s.wear = Math.max(0, s.wear - 20); if (!s.sign) s.sign = 1; mod(S, 'open', .55, 1, '内装工事で2週間お休み'); mod(S, 'near', 1.2, 5, '新しくなった医院'); }
  else { if (s.gear[id]) return false; s.gear[id] = S.m + 1; }
  if (E.hp) hpAdd(S, -E.hp); if (ls) S.leases.push({ k: id, n: E.n, fee: leaseFee(c), to: S.m + 84 }); else pay(S, c, E.n); return true;
}
/* 社会保険：個人の医院は、常勤が4人までなら入らなくてもよい。5人めから必ず。いちど入ると、4人にもどっても続く */
export const SOC = 1.157, NOSOC = 1.012;                                               // 医院が足して払う割合（2026年度の率。協会けんぽ全国平均＋年金＋雇用・労災／雇用・労災だけ）
export const fullN = S => S.staff.filter(s => s.start <= S.m && s.fte >= .75).length;
export const socOn = S => !!(S.pol.soc || S.flags.corp || fullN(S) >= 5);
export const labK = S => socOn(S) ? SOC : NOSOC;
export const socCost = S => S.staff.reduce((a, s) => a + s.wage, 0) * (SOC - NOSOC);    // 入ると、毎月ふえるお金
/* 来てくれる見こみ。よその医院も声をかけている */
export function yes(S, c, add = 0) { if (c.src === 'friend') return .95; const w = (c.wage + add) / c.fte / wageNow(S, c.role), b = { dh: .5, da: .8, rc: .84, dr: .5 }[c.role] - .07 * (c.riv || 0); return clamp(b + (w - 1) * 2.6 + (S.wr - 50) * .007 + (S.pol.meet ? .04 : 0) + (openWeek(S) <= 5 && S.pol.hours !== 'eve' ? .06 : -.05) + (c.src === 'school' ? .1 : 0) - (socOn(S) ? 0 : .05), .05, .97); }
function take(S, id, add = 0) {
  const c = S.cand.find(c => c.id === id); if (!c) return false; S.cand = S.cand.filter(z => z !== c); add = add | 0;
  if (rnd(S.seed, S.m, 'yes', id) > yes(S, c, add)) { S.said = { ok: 0, name: c.name, role: c.role, id }; S.flags.no = (S.flags.no || 0) + 1; return true; }
  const wage = c.wage + add, s = { ...c, wage, start: S.m + (c.role === 'dh' || c.role === 'dr' ? 1 : 0), since: S.m, mood: 70 }; if (c.fee) pay(S, c.fee, '人材紹介の手数料');
  S.staff.filter(z => z.role === c.role && z.wage / z.fte < wage / c.fte - 9000).forEach(z => { z.mood = clamp(z.mood - 7, 0, 100); S.gyaku = 1; }); S.staff.push(s); S.pol.hire[c.role] = 'off'; S.said = { ok: 1, name: c.name, role: c.role, id }; return true;
}
export const loanMax = (S, k) => { const h = S.hist.slice(-6), net = h.reduce((a, b) => a + b.oper, 0) / Math.max(1, h.length); if (k === 'family') return S.flags.family ? 0 : 3000000; if (k === 'biz') { const v = Math.floor((5000000 - S.loans.filter(l => l.k === 'biz').reduce((a, l) => a + l.b, 0)) / 1e5) * 1e5; return v >= 2e5 ? v : 0; } return S.m < 6 || S.flags.kouko > S.m - 6 ? 0 : clamp(R1E4(net * 26 / 100) * 100, 0, Math.max(0, 45000000 - S.loan.b * .35 - S.loans.reduce((a, l) => a + l.b, 0) * .6)) | 0; };
function borrow(S, k, n) {
  n = Math.min(n, loanMax(S, k)); if (n <= 0) return false;
  if (k === 'family') { S.flags.family = 1; S.loans.push({ k, b: n, p: n, r: 0, n: 60, g: 12, name: '親から借りたお金' }); } else if (k === 'biz') S.loans.push({ k, b: n, p: n, r: .148, n: 36, g: 0, name: 'ビジネスローン（年14.8%）' });
  else { S.flags.kouko = S.m; S.loans.push({ k, b: n, p: n, r: .032, n: 120, g: 3, name: '追加の借入（銀行）' }); }
  gain(S, n, '借りたお金'); return true;
}
/* ── 出来事 ── */
function genEvents(S) {
  const out = [], ease = S.m < 24 ? 1 : S.m < 48 ? .75 : .55; if (S.over) return out;
  for (const id in EVENTS) { const e = EVENTS[id]; if (e.x || e.nv && !S.cfg.nv || e.once && S.done[id] != null) continue; if (S.done[id] != null && S.m - S.done[id] < (e.cool || 8)) continue;
    let p = e.p(S); if (!e.pri && p < 1) p *= ease; if (p > 0 && rnd(S.seed, S.m, 'ev', id) < p) out.push({ id, w: rnd(S.seed, S.m, 'evw', id) - (e.pri || 0) }); }
  out.sort((a, b) => a.w - b.w); const r = out.slice(0, 2); if (S.cfg.nv) for (const id in EVENTS) { const e = EVENTS[id]; if (e.x && (S.done[id] == null || !e.once && S.m - S.done[id] >= (e.cool || 6)) && !r.some(q => EVENTS[q.id].x) && e.p(S)) r.unshift({ id }); }
  r.forEach(e => { S.done[e.id] = S.m; if (EVENTS[e.id].init) EVENTS[e.id].init(S, e, (...k) => rnd(S.seed, S.m, 'i' + e.id, ...k)); }); return r;
}
/* 税金（所得税・住民税をまとめた、おおよその計算） */
export function taxOf(p, corp) { if (corp) return Math.max(0, p) * (p > 8e6 ? .3 : .24); p = Math.max(0, p - 1600000); let t = 0, a = 0; for (const [b, r] of [[1.95e6, .15], [3.3e6, .2], [6.95e6, .3], [9e6, .33], [18e6, .43], [40e6, .5], [1e12, .55]]) { if (p > a) t += (Math.min(p, b) - a) * r; a = b; } return t; }
/* ── 1か月すすめる ── */
const LEAD = { ortho: .4, imp: .34, white: .5, cera: .26, endo: .05, dent: .12 };       // 通える範囲の人1,000人あたり、月に相談先を探す人（設定）
export function step(S) {
  if (S.over) return null;
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], d = E.auto ? E.auto(S, e) : E.c(S, e).length - 1; act(S, ['ev', e.id, d], true); }
  const { mk, shop, pol, own, lv, rev } = S, m = S.m, mo = month(m), r = (...k) => rnd(S.seed, m, ...k), t = m / 12, last = S.last, Loc = D.LOCS[S.cfg.loc], P = D.PACE[pol.pace], J = D.JIHI[pol.jihi], pop = Math.pow(1 + mk.g, t), spend = {}, news = S.news.splice(0);
  S.aiS = aiShare(m);
  // 施策の力がたまる／へる
  if (S.flags.hpNew && S.flags.hpNew.m <= m) { lv.hp = Math.max(lv.hp * .6, S.flags.hpNew.q); S.flags.hpMon = S.flags.hpNew.mon; S.flags.hpBy = S.flags.hpNew.by; S.flags.hpTr = S.flags.hpNew.tr || 0; S.flags.hpNew = null; }
  lv.hp = Math.max(0, lv.hp - (S.flags.hpTr ? 0 : .38));
  for (const id of ['meo', 'review', 'seo', 'llmo', 'sns', 'yt', 'yoyaku', 'line', 'hagaki', 'kenko']) {
    const M = D.MEAS[id], E = eff(S, id), p = E.p;
    if (E.k) lv[id] = Math.min(100, lv[id] + M.grow * 3.2 * E.k * Math.max(.2, 1 - lv[id] / 118));
    else if (p && p.mode && !(M.need && !lv.hp)) {
      const q = id === 'yoyaku' ? .8 : id === 'hagaki' ? .55 + .3 * own.mng : qual(S, id), cap = 100 * (.22 + .78 * q), age = m - p.since, k = age < (M.wait || 0) ? .3 : 1, tr = pol.st.column && (id === 'seo' || id === 'llmo') ? 1.35 : 1;
      lv[id] = lv[id] > cap ? Math.max(cap, lv[id] - M.decay * .5) : Math.min(cap, lv[id] + M.grow * (.35 + .9 * q) * k * tr * Math.max(.12, 1 - lv[id] / cap));
      if (p.mode === 1) own.sk[id] = Math.min(.36, (own.sk[id] || 0) + .011);
    } else lv[id] = Math.max(id === 'meo' ? 5 : 0, lv[id] - M.decay);
  }
  if (pol.st.column && lv.hp && !pol.ms.seo?.mode) lv.seo = Math.min(34, lv.seo + 1.9 + D.MEAS.seo.decay); if (pol.st.column && lv.hp && !pol.ms.llmo?.mode) lv.llmo = Math.min(30, lv.llmo + 1.5 + D.MEAS.llmo.decay);
  if (pol.mk) own.web = Math.max(own.web, Math.min(.62, own.web + .014));   // 集客の勉強をつづけると、自分でやるときの腕が上がる
  const kp = pol.ms.kanban; S.kan += ((kp?.mode ? [.35, .7, 1.05][kp.plan] : 0) - S.kan) * (kp?.mode ? .22 : .1);
  // 学び
  for (const k in S.auth) if (S.auth[k].on) S.auth[k].mon++;
  for (const p of [...S.proj]) if (m + 1 >= p.end) { S.proj.splice(S.proj.indexOf(p), 1); own.u[p.k] = 1; if (p.k === 'endo') own.skill += 6; if (p.k === 'imp') own.skill += 3; if (p.k === 'ortho') own.skill += 2; if (p.k === 'talk') { own.talk = Math.min(94, own.talk + 9); } if (p.k === 'book') S.fame += .16; if (p.k === 'prev') S.staff.forEach(s => { s.skill = Math.min(s.tal, s.skill + 7); s.mood = Math.min(100, s.mood + 6); }); news.push(['study', '', p.k === 'book' ? '本が、本屋さんにならびました。' : `「${D.COURSE[p.k].n}」が終わりました。`]); }
  own.skill = Math.min(94, own.skill + .05 + (pol.st.group ? .16 : 0) + Object.values(S.auth).filter(a => a.on).length * .07); own.talk = Math.min(92, own.talk + .04); S.fame = clamp(S.fame - .0035 + (pol.st.column ? .003 : 0) + Object.values(S.cert).reduce((a, b) => a + b * .0016, 0) + lv.yt * .00006, 0, 1);
  if (pol.st.juku) { const q = pol.st.juku.q; own.mng = Math.min(.86, own.mng + (q > .45 ? .006 : .001)); }
  // どこまで診られるか・仕上がり
  const cp = capacity(S), st = crew(S), nd = fte(S, 'dh'), hpF = own.hp < 40 ? 1 - (40 - own.hp) / 40 * .2 : 1, ownShare = cp.nDoc ? (cp.ownD / cp.days) / cp.nDoc : 1, drs = crew(S, 'dr'), drSk = drs.length ? drs.reduce((a, s) => a + s.skill, 0) / drs.length : 50, g = shop.gear;
  const skill = Math.min(97, own.skill * hpF * ownShare + drSk * (1 - ownShare) + (g.ct ? 2.5 : 0) + (g.micro ? 2.5 : 0) + (g.scanner ? 1.5 : 0) + (own.u.prev ? 1 : 0)), team = st.length ? st.reduce((a, s) => a + s.skill, 0) / st.length : 42, mood = st.length ? st.reduce((a, s) => a + s.mood, 0) / st.length : 60, svc = own.talk * .52 * (.7 + .3 * hpF) + team * .4 + (mood - 60) * .16 + (g.kids ? 1.5 : 0) + (fte(S, 'rc') ? 3 : -3);
  // 新しい患者さん
  const N = nameFx(S), LT = S.cfg.nv ? liTop(S) : 0, ks = clamp(N.kid * mk.kid * 1.25 * (g.kids ? 1.18 : 1) * (pol.words.includes('kids') ? 1.12 : 1) * (S.cert.kids ? 1.15 : 1), .02, .42), late = (isLate(S) ? 1 + .1 * (Loc.eve - .4) : 1) * (pol.week >= 6 ? 1.04 : pol.week <= 4 ? .92 : 1), phone = .84 + .1 * Math.min(1, fte(S, 'rc')) + .08 * lv.yoyaku / 100, rf = phone * (.76 + .24 * clamp(lv.hp / 55)) * late, seen = V.starW(rev.avg) * (rev.n < 5 ? .85 : 1);
  const orph = S.orph * .2; S.orph *= .8; const Q = (mk.Q0 * pop * SEAS[mo - 1] + orph) * mget(S, 'town') * (mo === 6 || mo === 7 ? 1 + mk.kid * .35 : 1), sat0 = last?.sat || 56;
  const W = wordTable(S), me = { near: Loc.vis * [.62, 1, 1.34][shop.sign] * (.86 + .09 * shop.level) * (1 + .8 * Math.exp(-m / 9)) * (1 + .42 * S.kan) * N.walk * mget(S, 'near'), ref: N.ref * (S.fans * .45 + (last?.nw || 0) * 13 + 40) * clamp((sat0 - 42) / 22, .1, 2) * (1 + .5 * lv.kenko / 100 + (pol.st.isikai ? .14 : 0) + (pol.st.group ? .08 : 0) + .4 * S.fame + (S.cert.kids ? .08 : 0) + .09 * LT) * mget(S, 'ref'), portal: pol.ms.portal?.mode ? [.7, 1.2, 1.9][pol.ms.portal.plan] * seen : .1, rf: rf * .98 };
  const F = V.flows(S, Q, me, W), ch = F.ch; ch.near *= late * (.8 + .2 * seen); ch.portal *= late;
  const hpB = .55 + .6 * clamp(lv.hp / 60), adx = 1 + V.open(S).reduce((a, x) => a + x.ad, 0) / 420, spW = pol.words.filter(k => ['imp', 'ortho', 'white', 'cera'].includes(k) && can(S, k) && (k !== 'imp' || pol.menu.imp !== 0)), spS = spW.length / Math.max(1, pol.words.length), adL = {};
  const ad = (id, cpa, lim, x = 1, lc = 1) => { const p = pol.ms[id]; if (!p?.mode || (D.MEAS[id].need && !lv.hp)) return 0; const q = qual(S, id), e = (.45 + .85 * q) * x * (D.MEAS[id].need ? hpB : .8 + .2 * hpB) * clamp(seen, .4, 1.15) * rf / (infl(m, .03) * (id === 'search' ? adx : 1)), gB = p.budget * (1 - spS), Lm = mk.T * lim, n = gB / cpa * e; for (const k of spW) { const B = p.budget * spS / spW.length, c = { imp: 21000, ortho: 15000, white: 6500, cera: 11000 }[k] * lc, y = mk.T / 1000 * LEAD[k] * .3; adL[k] = (adL[k] || 0) + y * (1 - Math.exp(-B / c * e / y)); } return Lm * (1 - Math.exp(-n / Lm)); };
  ch.search = ad('search', 8800, .0008, 1); ch.meta = ad('meta', 10500, .0009, m < 3 ? 1.45 : 1, .85); ch.lineads = ad('lineads', 11500, .0008, .8 + .35 * mk.kid / .12, 1.1); ch.gptads = ad('gptads', 26000 * Math.exp(-.17 * t), .00015 + S.aiS * .0022);
  if (pol.ms.flyer?.mode) { const p = pol.ms.flyer, run = m - p.since, n = Math.min(mk.T * .6, p.mode === 1 ? 2800 : p.mode === 2 ? 3600 : 11000); ch.flyer = n * .00115 * (S.cfg.loc === 'jutaku' || S.cfg.loc === 'old' ? 1.25 : 1) * Math.pow(.86, Math.min(7, run)) * (m < 3 ? 1.9 : 1) * (p.mode === 3 ? .6 + .7 * p.v.q : 1); }
  if (lv.sns > 0 || S.fol > 0) { S.fol = S.fol * .989 + (5 + lv.sns * .9) * (.7 + .9 * mk.u) * (lv.sns > 0 ? 1 : 0) * (isTr(S, 'sns') ? 2 : 1); ch.sns = S.fol * .0042 * clamp(lv.sns / 45, .15, 1.15); if (lv.sns > 14 && r('buzz') < .01 + .035 * lv.sns / 100) { S.fol += 400 + 2600 * r('bz2') ** 2; ch.buzz = 6 + 26 * r('bz2') ** 2; S.buzzed = m; S.wr = Math.min(96, S.wr + 5); } }
  if (lv.yt > 4) ch.yt = mk.T / 1000 * .11 * lv.yt / 100 * 2.2; if (m < 3 && S.nai) ch.open = S.nai * [.78, .16, .06][m]; if (m < 6) ch.open = (ch.open || 0) + [9, 5, 3, 2, 1, 1][m] * Loc.vis; if (S.guest) { ch.event = S.guest; S.guest = 0; }
  if (S.cfg.nv) { let n = 0; for (const k in S.li || {}) n += liOn(S, k) * { isikai: .05, perio: .05, imp: .03, ortho: .045, kids: .075 }[k] * (certOn(S, k) > 1 ? 1.8 : 1); if (n) ch.list = n * mk.T / 1000 * (.7 + .5 * mk.u) * rf * clamp(seen, .6, 1.2); }   // 学会や歯科医師会のページで見つけて、来る人
  let nw0 = 0; const nz = .95 + .1 * r('n'); for (const k in ch) { ch[k] *= nz; nw0 += ch[k]; }
  // 予約の待ち・取り合い
  const Vn = (1 - ks) * 5 * (pol.pace === 'quick' ? 1.14 : pol.pace === 'care' ? .86 : 1) + ks * 3.3, fr = .262 * (1 + .2 * lv.hagaki / 100 + .1 * lv.line / 100) * SEAS[mo - 1] * (own.u.prev ? 1.05 : 1), cx = clamp(.132 - .058 * lv.line / 100 - .016 * Math.min(1, fte(S, 'rc')) - (own.talk - 50) / 50 * .012 + (pol.ms.portal?.mode ? .012 : 0), .03, .24) * mget(S, 'cancel');
  const nwA = pol.lim ? Math.min(nw0, Math.max(nw0 * .12, (.92 * cp.tot - S.tx * .52 - S.fans * fr) / (Vn * .5))) : nw0;   // 新しい患者さんの枠をしぼると、診られるぶんだけ受ける
  const pre = (S.tx * .52 + nwA * Vn * .5 + S.fans * fr) / Math.max(1, cp.tot), wait = Math.round((2 + 15 * Math.max(0, pre - .74) + 46 * Math.max(0, pre - 1)) * 10) / 10, lostN = nw0 - nwA + nwA * clamp((wait - 6) / 34, 0, .62), nw = nw0 - lostN;
  S.tx += nw * Vn;
  // 自費の相談
  const fin0 = S.tx * .5 / Vn, tr = clamp(.62 + (sat0 - 52) / 48 + .32 * S.fame + .05 * LT + (S.flags.hpTr && lv.hp ? .12 : 0), .35, 1.6), pr = Math.pow(1 / pol.price, 1.35), rich = Math.min(2.1, Math.pow(mk.rich, 1.1)), jh = {}, lead = {}, sp = {}; let jv = 0, jhS = 0, jLab = 0, jdh = 0;
  const share = k => { const w = W.find(x => x.k === k); if (!w) return 0; const f = A => { const s = A.reduce((a, x) => a + (x.por ? x.c * .3 : x.c), 0), x = A.find(x => x.me); return s && x ? x.c / s : 0; }; return (.36 * f(w.L.M) + .42 * (1 - S.aiS) * f(w.L.G) + (.12 + S.aiS) * f(w.L.A)) * rf; };
  for (const k in D.MENU) {
    if (!can(S, k === 'endo' ? 'endo' : k) || pol.menu[k] === 0) continue; const M = D.MENU[k], ct = S.cert[k === 'imp' ? 'imp' : k === 'ortho' ? 'ortho' : k === 'cera' ? '' : 'perio'] || 0;
    const web = mk.T / 1000 * LEAD[k] * rich * pop * (k === 'imp' || k === 'dent' ? .55 + mk.old * 1.7 : k === 'white' ? .6 + .8 * mk.u : k === 'ortho' ? .7 + .6 * mk.u : 1) * (share(k) || (k === 'endo' || k === 'dent' ? .05 : 0)) + (adL[k] || 0) + S.fol * ({ ortho: .0007, white: .0011 }[k] || 0) + (ch.yt || 0) * ({ imp: .22, ortho: .2, cera: .1, endo: .1 }[k] || 0);
    const own1 = { cera: fin0 * (1 - ks) * .125, imp: S.fans * .00105 * (.5 + mk.old * 2) + fin0 * .014, ortho: S.fans * .00095 + fin0 * ks * .05, white: S.fans * .0021 * (.6 + .8 * mk.u), endo: fin0 * .032, dent: S.fans * .0011 * (mk.old / .28) }[k] * rich * mget(S, 'jihi');
    const lk = k === 'imp' ? 'imp' : k === 'ortho' ? 'ortho' : k === 'cera' ? '' : 'perio', cv = { cera: .55, imp: .36, ortho: .33, white: .62, endo: .5, dent: .4 }[k] * tr * Math.pow(J.p, .75) * P.j ** .6 * pr * (1 + .16 * ct + (S.cfg.nv && lk ? .08 * ct * liOn(S, lk) : 0)) * (pol.st.juku?.q > .45 ? 1.1 : 1), room = clamp(1.25 - wait / 40, .3, 1), n = (web + own1) * Math.min(.82, cv) * room * (.86 + .28 * r('jh', k)), yen = M.price * pol.price * infl(m, .012);
    lead[k] = web + own1; sp[k] = n; let v = n * yen; if (k === 'ortho') { (S.oq ||= []).push([v * .62 / 20, m + 20]); v *= .38; } jh[k] = v; jLab += n * yen * M.lab * (g.scanner && k !== 'dent' ? .88 : 1); jv += n * ({ cera: 1.4, imp: 5, ortho: 2, endo: 2.6, dent: 3 }[k] || 0); if (k === 'white') jdh += n * 1.3; nwLead(ch, k, web * Math.min(.82, cv) * .4);
  }
  if (S.oq) { S.oq = S.oq.filter(q => q[1] > m); const v = S.oq.reduce((a, q) => a + q[0], 0); if (v) { jh.ortho = (jh.ortho || 0) + v; jv += v / 26000; } } for (const k in jh) jhS += jh[k];
  // 訪問診療
  S.visitOn = can(S, 'visit') && S.vp > 0; let vv = 0; if (can(S, 'visit')) { S.vp = (S.vp || 0) + (clamp(2 + mk.old * 14 + share('visit') * 6, 2, 9) * (pol.st.isikai ? 1.2 : 1) - (S.vp || 0) * .045) * clamp(1.2 - (last?.load || .5), .1, 1); vv = S.vp * 2.1; }
  // 診る（衛生士は検診と歯石とり、先生は治療。足りなければ先生が検診もする）
  const dTx = S.tx * .52, dRe = S.fans * fr, reD = Math.min(dRe, Math.max(0, cp.dh - jdh)), txD = Math.min(dTx * .2, Math.max(0, cp.dh - jdh - reD)), docN = Math.max(0, cp.doc - jv - vv * .9), txO = Math.min(dTx - txD, docN), reO = Math.min(dRe - reD, Math.max(0, docN - txO) * .8), load = (dTx + dRe + jv + jdh + vv) / Math.max(1, cp.tot);
  const doneT = (txD + txO) * (1 - cx), doneR = (reD + reO) * (1 - cx), reLost = dRe - reD - reO, served = doneT + doneR + jv + jdh + vv, fin = doneT / Vn; S.tx = Math.max(0, S.tx - doneT - (dTx - txD - txO) * .22 - dTx * cx * .25);
  // 満足度
  const clean = shop.dirt, sat = clamp(61 + .4 * (skill - 62) + .34 * (svc - 56) + .085 * (shop.atm - 54) - .15 * clean + P.s + J.s - 34 * Math.max(-.08, (pol.price - 1) * .3) - .42 * Math.max(0, wait - 6) - 7 * Math.max(0, load - .98) + (g.vacuum ? .8 : 0) + (g.steri ? .8 : 0) + (shop.room ? 2 : 0) + (pol.chart ? 1 : 0) - (shop.brk ? 4 : 0), 5, 98);
  const drop = clamp(.2 + .18 * (1 - sig((sat - 56) / 7)) - .05 * lv.line / 100 + Math.max(0, wait - 8) * .006, .06, .6), conv = (.16 + .56 * sig((sat - 60) / 8.5)) * (nd ? 1.08 : .82) * (own.u.prev && nd ? 1.18 : 1) * (1 + .12 * lv.hagaki / 100), churn = clamp((.011 + .055 * (1 - sig((sat - 54) / 7.5))) * (1 - .3 * lv.hagaki / 100 - .12 * lv.line / 100) + reLost / Math.max(1, S.fans) * .2, .004, .3) * N.churn * mget(S, 'churn');
  S.fans = Math.max(0, S.fans * (1 - churn) + fin * (1 - drop) * conv);
  const uniq = nw + served * .45, rn = uniq * (.0035 + .032 * lv.review / 100) * (.8 + .4 * r('rv')), rv = clamp(1 + 4 * sig((sat - 47) / 13) + .1 * lv.review / 100 + (r('rq') - .5) * .35, 1, 5); if (rn > 0) { rev.avg = (rev.avg * (rev.n + 4) + rv * rn) / (rev.n + 4 + rn); rev.n += rn; }
  // 保険のお金（窓口で約3割、のこりは2か月後）
  const td = 1 + (S.tdk.kansen ? D.TODOKE.kansen.up : 0) + (S.tdk.kokan ? D.TODOKE.kokan.up : 0) + (S.tdk.base ? D.TODOKE.base.up : 0), kF = 1 - ks * (1 - KP), pt = P0 * P.pt * kF * td * S.rvs * (g.ct ? 1.018 : 1) * (own.u.endo && g.micro ? 1.02 : 1), ph = PH * td * S.rvs * (S.tdk.kokan ? 1.05 : 1), ins = Math.round(doneT * pt + doneR * ph + vv * 9800 * S.rvs), win = Math.round(ins * WIN), claim = Math.round((ins - win) * (.985 + .012 * pol.chart)); S.ar.push(claim); const got = m >= 2 ? S.ar[m - 2] : 0, sales = Math.round(ins + jhS);
  // 出ていくお金
  S.food *= 1 + .022 / 12; if (mo % 3 === 0) S.kin = clamp(S.kin * (1 + (r('kin') - .47) * .3), .7, 2); const line = [], add = (k, l, n) => { n = Math.round(n); if (n) line.push([k, l, n]); };
  let lab = 0, bon = 0; for (const s of st) { lab += s.wage * labK(S); if (mo === 7 || mo === 12) bon += s.wage * D.ROLES[s.role].bonus / 2 * Math.min(1, (m - s.start + 1) / 6) * (pol.nobonus ? .4 : 1); } if (S.tdk.base) lab += ins * D.TODOKE.base.up;
  add('labor', '給料', lab); add('bonus', '賞与', bon); add('mat', '材料・薬', (ins * .068 + jhS * .03) * S.food + ins * .022 * S.kin); add('lab', '技工所へ（かぶせ物・入れ歯）', (ins * .072 * (g.scanner ? .92 : 1) + jLab) * infl(m, .015) * (S.labx || 1)); add('rent', '家賃', shop.rent + (Loc.open7 ? sales * .03 : 0)); add('util', '電気・水道・ごみ', (52000 + shop.chairs * 11000 + served * 32) * infl(m, .025));
  let keep = shop.chairs * 5500 + 42000; for (const k in g) keep += D.EQUIP[k]?.keep || 0; add('sys', 'カルテの仕組み・機械の手入れ', keep); S.leases = S.leases.filter(l => l.to > m); add('lease', 'リース', S.leases.reduce((a, l) => a + l.fee, 0)); add('other', 'こまかい経費・保険', 58000 + served * 55 + sales * .012);
  let ms = 0; const spx = (id, n) => { if (n) { spend[id] = Math.round(n); ms += n; } };
  for (const id in pol.ms) { const p = pol.ms[id], M = D.MEAS[id]; let n = M.base || 0; if (M.plans) n = M.plans[p.plan]; else if (M.ad) n = p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0); else if (p.mode === 3) n += p.v.fee; else if (p.mode === 1 && M.selfCost) n += M.selfCost; else if (p.mode === 2 && id === 'flyer') n += 32000; spx(id, n * (M.ad ? 1 : infl(m, .015))); }
  if (S.flags.hpMon && lv.hp) spx('hp', S.flags.hpMon); if (S.flags.lease > 0) { spx('lease', 46000); S.flags.lease--; } add('promo', '集客', ms);
  let stu = 0; for (const id in pol.st) { stu += D.STUDY[id].mon; if (D.STUDY[id].off && (mo === 5 || mo === 10)) stu += 78000; } add('study', '学会・勉強', stu); if (pol.acct) add('acct', '税理士', 36000 * infl(m, .02)); add('hire', '求人', Object.values(pol.hire).filter(x => x === 'site').length * HIRE0() + (pol.school ? 15000 : 0));
  if (S.flags.branch) { const b = S.flags.branch, k = m - b.at; if (k < 6) add('branch', '2つ目の医院（開院の準備と赤字）', 900000); else if (b.ok) add('branch', '2つ目の医院のもうけ', -Math.min(1300000, 150000 * (k - 5))); else if (k < 20) add('branch', '2つ目の医院の赤字', 1250000); else { S.flags.branch = null; pay(S, 5200000, '2つ目の医院を閉めるお金'); news.push(['branch', '', '2つ目の医院を、閉めることになりました。']); } }
  let intr = 0, prin = 0; for (const l of [S.loan, ...S.loans]) { if (l.b <= 0) continue; intr += l.b * l.r / 12; const g0 = l.t0 ?? (l.t0 = m), k = m - g0 >= l.g ? Math.min(l.b, l.p / l.n) : 0; l.b -= k; prin += k; } add('intr', '利子', intr);
  const costs = line.reduce((a, b) => a + b[2], 0), oper = sales - costs, live = Math.round(LIVE * infl(m, .02)); S.tax.prof += oper; S.tax.jihi += jhS; let tax = 0;
  if (mo === 3) { tax = taxOf(S.tax.prof - (m < 84 ? S.open.dep / 8 : 0), S.flags.corp) + (m >= 23 && S.tax.jihi > 1e7 ? S.tax.jihi * .045 : 0); tax = Math.round(tax); S.tax.prof = 0; S.tax.jihi = 0; }
  const net = win + Math.round(jhS) + got - costs - prin - live - tax; S.cash += net;
  // 体力・よごれ・機械
  if (S.flags.gakko && mo === 6 && S.done.gakkoi < m) hpAdd(S, -3);
  const hpp = hpPlan(S); own.hp = clamp(own.hp + hpp.sum + (r('hp') - .5) * 3, 0, 100); shop.dirt = clamp(shop.dirt + .8 + served / 1500 - (st.length >= 2 ? .75 : .2), 0, 100); shop.wear = clamp(shop.wear + .62, 0, 100); if (shop.brk && --shop.bt <= 0) shop.brk = 0;
  let sick = 0; if (own.hp <= 0) { sick = 1; own.hp = 48; pay(S, 180000, '病院代'); mod(S, 'open', drs.length ? .85 : .5, 2, '院長が倒れて休み'); (S.sick ||= []).push(m); S.fans *= .95; }
  // スタッフ
  const gone = [], flake = [];
  for (const s of S.staff) {
    if (s.start > m) continue; if (s.start === m && s.flake && !s.old) { flake.push(s); continue; }
    const wr = s.wage / wageNow(S, s.role); s.skill = Math.min(s.tal, s.skill + 1.1 * (.6 + .7 * own.mng) + (own.u.prev ? .2 : 0)); const ovt = pol.ot ? 5 : 0, wk = (cp.week > 5 && S.staff.length < 5 ? 2.5 : 0) + (pol.hours === 'eve' ? 2 : 0);
    s.mood = clamp(s.mood + (wr - 1) * 48 + (own.mng - .42) * 9 - 13 * Math.max(0, load - .92) - ovt - wk + (pol.meet ? 3.2 : 0) - (own.hp < 25 ? 3 : 0) + (S.wr - 50) * .03 + (63 - s.mood) * .12, 0, 100);
    const age = s.age < 32 ? 1.25 : s.age > 48 ? .7 : 1, b = { dh: .0125, da: .016, rc: .014, dr: .013 }[s.role] * age * (s.mood < 30 ? 9 : s.mood < 43 ? 4.2 : s.mood < 56 ? 1.8 : s.mood > 74 ? .55 : 1) * (mo === 3 ? 1.9 : 1) * (m - s.start < 4 ? 1.7 : 1); if (rnd(S.seed, m, 'quit', s.name) < b) gone.push(s);
  }
  S.staff = S.staff.filter(s => !gone.includes(s) && !flake.includes(s)); S.vac = nd ? 0 : (S.vac || 0) + 1; gone.forEach(s => { s.why = s.mood < 56 ? pick(own.mng < .5 ? ['院長とうまくいかなくて', '院長とうまくいかなくて', '給料と休みが見合わなくて', 'はたらく時間が長くて', 'もっと腕をみがきたくて'] : ['給料と休みが見合わなくて', 'はたらく時間が長くて', 'もっと腕をみがきたくて', 'となりの医院にさそわれて'], r('qw', s.name)) : pick(['子どもが生まれるため', '結婚を機に', '家の都合で', '引っこしのため', '別の仕事をしてみたくて'], r('qw', s.name)); S.wr = clamp(S.wr - (s.mood < 43 ? 5 : 1), 0, 100); }); flake.forEach(s => { if (s.fee) gain(S, R1E4(s.fee * .5), '人材紹介の手数料が半分もどる'); });
  if (!pol.soc && socOn(S)) { pol.soc = 1; if (!S.flags.corp) { S.flags.wall = m; news.push(['soc', '', `常勤が5人になり、社会保険に必ず入ることになりました。医院の負担が、毎月およそ${Math.round(socCost(S) / 1e4)}万円ふえます。`]); } }
  const avM = S.staff.length ? S.staff.reduce((a, s) => a + s.mood, 0) / S.staff.length : 55; S.wr = clamp(S.wr + (avM - 58) * .05 + (50 - S.wr) * .012 + (lv.sns > 25 ? .25 : 0), 0, 100); S.m = m; S.cand = says(candidates(S));
  // 記録
  const nwR = F.nw, WW = W.map(w => ({ k: w.k, f: w.f, name: w.name, n: w.n, map: w.map, seo: w.seo, ai: w.ai, aiR: w.aiR, vm: w.vm, vs: w.vs, va: w.va, gm: w.gm, gs: w.gs, ga: w.ga, ...(S.cfg.nv ? { m0: w.m0, li: w.li, ai0: w.ai0 } : 0) }));
  const R = { m, y: year(m), mo, ch, nw, lostN, wait, served, fin, sales, ins, jhS, jh, sp, lead, win, claim, got, line, costs, oper, live, prin, tax, net, cash: S.cash, hp: own.hp, sat, skill, svc, conv, churn, drop, cx, fans: S.fans, ks, vv, rev: { ...rev }, cap: { days: cp.days, doc: cp.doc, dh: cp.dh, tot: cp.tot, slot: cp.slot, use: cp.use, by: cp.by, k: cp.k }, load, reLost, W: WW, spend, gone: gone.map(s => ({ name: s.name, role: s.role, why: s.why, age: s.age })), flake: flake.map(s => ({ name: s.name, role: s.role })), sick, staff: S.staff.length, dhN: nd, fol: S.fol, lv: { ...lv }, kin: S.kin, ...(pol.lim ? { lim: nw0 - nwA } : 0) };
  S.last = R; V.stepRivals(S, nwR, news); R.news = news; R.rv = V.open(S).length; R.oneoff = S.once.reduce((a, b) => a + b[1], 0); R.once = S.once; S.once = []; S.hist.push(R); S.news = [];
  if (S.cash < 0) { S.red++; if (S.red >= 4) S.over = { why: 'cash', m }; } else S.red = 0; if (sick && S.sick.filter(x => x > m - 30).length >= 3) S.over = { why: 'body', m };
  S.mods = S.mods.filter(x => x.to > m + 1); S.m++; if (!S.over && S.m >= D.MONTHS) S.over = { why: 'end', m }; S.ev = genEvents(S); return R;
}
const nwLead = (ch, k, n) => { if (n > .02) ch.lead = (ch.lead || 0) + n; }, HIRE0 = () => D.HIRE.site.cost;
export const LIVE = 480000;                                                         // 院長の家の暮らし（国保・年金こみ）
/* 応募。職種・求人の出し方・給料・休み・働きやすさの評判で決まる */
export function pull(S, k) {
  const { pol } = S, w = pol.w[k] / wageNow(S, k), t = S.m / 12, day = (openWeek(S) >= 7 ? .82 : openWeek(S) >= 6 ? .82 : openWeek(S) <= 4 ? 1.25 : 1.06) * (pol.hours === 'eve' ? (k === 'dh' ? .72 : .84) : 1) * (pol.ot ? .9 : 1), wg = V.open(S).filter(r => r.wage > S.m).length;
  return { pay: clamp(1 + (w - 1) * 6.5, .1, 2.3), day, rep: .55 + .9 * S.wr / 100, place: Math.pow(S.mk.sup, k === 'dh' ? .8 : .4), look: (.9 + .07 * S.shop.level) * (1 + .0035 * S.lv.sns + .0014 * S.lv.hp) * (S.shop.gear.steri ? 1.04 : 1) * (isTr(S, 'sns') ? 1.3 : 1) * (S.flags.hpTr && S.lv.hp ? 1.2 : 1), grow: 1 + (S.own.u.prev ? .12 : 0) + (k === 'dh' && S.pol.st.perio ? .1 : 0) + .2 * S.fame + (S.cfg.nv && (k === 'dh' || k === 'dr') ? .1 * liTop(S) : 0), soc: socOn(S) ? 1 : k === 'dh' ? .8 : k === 'dr' ? .9 : .88, rival: k === 'dh' ? Math.pow(.88, wg) : 1, year: k === 'dh' ? Math.pow(.972, t) : Math.pow(.985, t) };
}
/* 応募のひとこと：年や役に合わない言葉と、同じ月に2人が同じ言葉になるのをよける */
const okSay = c => (c.say !== 3 || c.age > 23) && (c.say !== 5 || c.role === 'dh' || c.role === 'da') && (c.say !== 2 || c.role !== 'rc');
const says = L => { L.forEach((c, i) => { for (let n = 0; n < 8 && (!okSay(c) || L.some((d, j) => j < i && d.say === c.say)); n++) c.say = (c.say + 1) % 8; }); return L; };
function candidates(S) {
  const L = [], m = S.m, r = (...k) => rnd(S.seed, m, 'cd', ...k); S.fun = {};
  for (const k in S.pol.hire) {
    const h = S.pol.hire[k]; if (h === 'off') continue; const H = D.HIRE[h], P = pull(S, k), A = Object.values(P).reduce((a, b) => a * b, 1), part = S.pol.part && k !== 'dr', p = H.p[k] * (h === 'agent' ? Math.pow(A, .5) : A) * (part ? 1.45 : 1) * (h === 'hello' && k === 'dh' ? 1.6 - S.mk.u : 1);
    const seen = Math.max(0, Math.round(H.see[k] * (.6 + .5 * S.mk.u) * P.look * (.75 + .5 * r('see', k)))); let n = 0;
    for (let i = 0; i < (k === 'da' || k === 'rc' ? 2 : 1); i++) if (r(k, i) < clamp(p * (i ? .5 : 1), 0, .9)) { L.push(cand(S, k, i, h, part && r('pt', k, i) < .6 ? { part: 1 } : {})); n++; }
    S.fun[k] = { h, seen, open: Math.round(seen * clamp(.1 * Math.pow(P.pay, .8) * P.day, .02, .4)), n, mon: (S.fun0?.[k] || 0) + 1 };
  }
  S.fun0 = {}; for (const k in S.fun) S.fun0[k] = S.fun[k].mon;
  if (S.pol.school) { S.flags.sch = (S.flags.sch || 0) + 1; if (month(m) === 3 && S.flags.sch >= 5 && r('sch') < clamp(7 / S.mk.kj * Math.pow(Object.values(pull(S, 'dh')).reduce((a, b) => a * b, 1), .6) + S.flags.sch * .006, 0, .8)) L.push(cand(S, 'dh', 0, 'school')); }
  const dh = crew(S, 'dh').filter(s => s.mood > 68).length + .3 * crew(S).filter(s => s.role !== 'dh' && s.mood > 72).length; if (dh && S.pol.hire.dh !== 'off' && r('fr') < .035 * dh) L.push(cand(S, 'dh', 1, 'friend')); return L;
}
const COND = { half: '週3日、10時から15時までで', sat: '土曜は休みたい', short: '子どものお迎えがあるので16時半まで', high: '月給をあと2万円', learn: '勉強会に行かせてほしい', solo: '担当の患者さんを持ちたい' };
export const condText = c => COND[c];
export function cand(S, role, i, src, o = {}) {
  const r = (...k) => rnd(S.seed, S.m, 'cand', role, i, src, ...k), nw = src === 'school', age = nw ? 21 + Math.floor(r('a') * 2) : role === 'dr' ? 27 + Math.floor(r('a') * 12) : 22 + Math.floor(r('a') ** 1.2 * 30), sk = o.skill ?? (nw ? 24 + r('s') * 14 : 26 + r('s') * 44 + (role === 'dr' ? 12 : 0)), x = r('c'), cond = role === 'dr' || nw ? null : o.part ? 'half' : x < .2 ? 'sat' : x < .4 ? 'short' : x < .56 ? 'high' : x < .68 ? 'learn' : x < .78 && role === 'dh' ? 'solo' : null, fte1 = cond === 'half' ? .5 : cond === 'short' ? .78 : cond === 'sat' ? .9 : 1;
  const base = S.pol.w?.[role] ?? wageNow(S, role), wage = R1000(Math.max(base, src === 'agent' ? wageNow(S, role) * (.98 + .12 * r('w')) : 0) * (nw ? .94 : 1) * (cond === 'short' ? .8 : cond === 'half' ? .52 : cond === 'sat' ? .93 : 1) + (cond === 'high' ? 20000 : 0));
  return { id: 's' + S.m + role + i + (nw ? 'g' : src === 'friend' ? 'f' : ''), name: pick(D.PNAME, r('n1')) + ' ' + pick(D.GNAME, r('n2') * (role === 'dr' ? 1 : .8) + (role === 'dr' ? 0 : 0)), age, face: Math.floor(r('g') * 8), role, wage, fte: fte1, skill: sk, tal: Math.min(97, sk + 18 + r('t') * 36), web: clamp((age < 30 ? .32 : .16) + r('w2') * .42), cond, src, fee: src === 'agent' ? R1E4(wage * (12 + D.ROLES[role].bonus) * D.HIRE.agent.fee) : 0, riv: role === 'dh' ? 1 + Math.floor(r('rv') * 4) : role === 'dr' ? 1 + Math.floor(r('rv') * 2) : Math.floor(r('rv') * 2), flake: r('fl') < (src === 'school' || src === 'friend' ? .02 : .05) ? 1 : 0, say: Math.floor(r('say') * 8) };
}
/* 患者さんが1人も来なくても、毎月出ていくお金 */
export const fixedCost = S => S.shop.rent + 52000 + S.shop.chairs * 16500 + 100000 + (S.pol.acct ? 36000 : 0) + S.staff.reduce((a, s) => a + s.wage * labK(S), 0) + LIVE + S.leases.reduce((a, l) => a + l.fee, 0) + [S.loan, ...S.loans].reduce((a, l) => a + l.b * l.r / 12 + (l.b > 0 && S.m - (l.t0 ?? S.m) >= l.g ? l.p / l.n : 0), 0);
export const pending = S => S.ar.slice(-2).reduce((a, b) => a + b, 0) * (S.m ? 1 : 0);   // これから入ってくる保険のお金
/* あと何か月もつか（いまのもうけ方が続いた場合） */
export function runway(S) { if (S.over) return 0; if (S.cash < 0) return Math.max(0, 4 - S.red); const h = S.hist.slice(-3); if (!h.length) return null; const n = h.reduce((a, b) => a + b.oper - b.prin - b.live, 0) / h.length; return n >= 0 ? Infinity : Math.floor((S.cash + pending(S)) / -n) + 4; }
export function replay(cfg, city, pref, log, upto = D.MONTHS) { const S = newGame(cfg, city, pref); let i = 0; while (!S.over && S.m < upto) { while (i < log.length && log[i][0] <= S.m) { act(S, log[i][1]); i++; } step(S); } return S; }
export const yearSales = S => { const h = S.hist.slice(-12); return h.reduce((a, b) => a + b.sales, 0) * (h.length ? 12 / h.length : 0); };
/* 来年3月の税金の見こみ */
export function taxForecast(S) { const mo = month(S.m), left = (15 - mo) % 12 + 1, h = S.hist.slice(-3), av = k => h.length ? h.reduce((a, b) => a + b[k], 0) / h.length : 0, endM = S.m + left - 1, j = S.tax.jihi + av('jhS') * left; return { left: left - 1, inc: taxOf(S.tax.prof + av('oper') * left - (endM < 84 ? S.open.dep / 8 : 0), S.flags.corp), cons: endM >= 23 && j > 1e7 ? j * .045 : 0 }; }
