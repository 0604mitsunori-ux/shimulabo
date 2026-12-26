// 美容室経営ゲームの計算。画面には触らない（Nodeでも動く）。運は「種＋月＋名前」から作るので、判断を変えても運の並びはずれない。
// いちばんの芯：お客さんは、店ではなく人につく。指名のお客さん（fans）は、あなたと美容師ひとりずつが持つ。店につくお客さんは S.free。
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
export const pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];
export const R1000 = n => Math.round(n / 1000) * 1000, R1E4 = n => Math.round(n / 1e4) * 1e4, R100 = n => Math.round(n / 100) * 100;
export const month = m => (m + D.START.mo - 1) % 12 + 1, year = m => D.START.y + Math.floor((m + D.START.mo - 1) / 12);
/* 理美容に使うお金の月の波（総務省 家計調査 2022〜2025年を加工。12月117・3月107・1月84） */
export const SEAS = [.84, .92, 1.07, 1.01, .99, .97, 1.01, 1.02, .96, .98, 1.02, 1.17];
export const infl = (m, r) => Math.pow(1 + r, m / 12);
export const aiShare = m => .03 + .021 * m / 12;                                     // 美容室を探すときにAIに聞く人の割合（設定）
export const shortOf = n => n.replace(/^(.+?)市(.+区)$/, '$2').replace(/(.{2,})(市|区|町|村)$/, '$1');
export const VISIT = .36, STAY = 88, CUT0 = 4432, LIVE = 200000;                       // 指名の1人が月に来る回数（年4.18回と5.05回から）、1人の時間（分）、カットの全国の平均、家の暮らし（設定）
export const PUP = .018;                                                             // まわりの値段の上がり方（年）

/* 街のデータ（国の統計）→ 場所ごとの、通える範囲の人・まわりの美容室・家賃・カットの値段 */
export function market(c, pref, locId) {
  const L = D.LOCS[locId], [code, name, kana, pop, pop0, day, young, old, , inc, dc, , birth, area, lc, lh, est, , cut] = c;
  const d = day / Math.max(30, area), u = clamp((Math.log10(d + .02) + .5) / 3.1), N = .6 * pop + .4 * day, per = dc / Math.max(200, N) * 1000, perS = 1.4 * Math.pow(Math.max(.1, per) / 1.32, .85);   // 全国は人口1,000人に1.32軒（2021年の調査。1人の店も入る）
  const T = Math.min(N * .92, 1500 * Math.sqrt(d) + 3600 * Math.pow(1 - u, 1.2)) * L.T * (L.park ? 1 + .28 * (1 - u) : 1), nT = Math.max(T > 2500 ? 1 : 0, T / 1000 * perS * L.conc), nR = Math.min(13, Math.round(nT <= 5 ? nT : 5 + (nT - 5) * .42)), oth = Math.max(0, Math.round(nT - nR)), P = clamp(Math.pow(Math.max(.1, per) / 1.32, .55), .88, 1.75);   // 美容室が集まる街には、遠くからも人が来る（設定）
  const base = L.rent[0] === 'c' ? lc : lh, tsubo = L.rent[1] ? Math.max(3000, 84 * Math.pow(base, .42) * L.rent[1]) : 0, kc = clamp((cut || CUT0) / CUT0, .7, 1.45);
  return { code, name, kana, loc: locId, short: shortOf(name), pref: pref[0], d, u, T, P, ub: 1 + .2 * clamp((u - .72) / .28), Q0: T * .0255 * (1 + .12 * u) * P, nR, oth, nT, per, tsubo: Math.round(tsubo / 10) * 10, mw: pref[1], wage: pref[1] / 1180, rich: inc / 350, cut: Math.round((cut || CUT0) * (.94 + .12 * u) / 10) * 10, kc,
    wm: clamp(.68 - .06 * (L.eve - 1), .5, .8), y: clamp((1 - young - old - .46) * 1.1, .04, .32) * L.y, old: clamp(old * L.o, .05, .65), g: Math.pow(pop / Math.max(1, pop0), .2) - 1, est, pop, day, young, elder: old, inc, dc, birth, sup: L.hire * (.72 + .56 * u) * Math.pow(5.06 / clamp(pref[5] || 5.06, 1.5, 12), .3), bai: pref[5] };
}
/* 開店にかかるお金 */
export function opening(mk, o) {
  const z = D.SIZES[o.size], l = D.LEVELS[o.level], L = D.LOCS[o.loc], rent = R1000(mk.tsubo * z.tsubo), old = o.loc === 'old', home = o.loc === 'home', e = L.eq ?? 1;
  const it = []; if (!home) it.push(['保証金（家賃の6か月分）', rent * 6]); if (old) it.push(['椅子と鏡をゆずってもらうお金', L.buy]);
  it.push(['内装の工事（水道・お湯こみ）', R1E4(l.per * (home ? 9 : z.tsubo) * L.tf)], [`セット椅子と鏡 ${z.chairs}つ`, R1E4(z.chairs * 180000 * l.eq * e)], [`シャンプー台 ${z.basin}台`, R1E4(z.basin * 380000 * l.eq * e)], ['家具・ドライヤー・タオル・レジ', R1E4(480000 + z.tsubo * 26000)], ['はじめの薬と材料', R1E4(180000 + z.chairs * 40000)], ['看板・届け出・開店の案内', 260000]);
  if (o.loc === 'road') it.push(['駐車場の線と入口', 700000]);
  return { rent, items: it, sum: it.reduce((a, b) => a + b[1], 0), dep: it.filter(x => /内装|椅子|シャンプー|家具/.test(x[0])).reduce((a, b) => a + b[1], 0) };
}
export const MATE = { none: { n: 'ひとりで始める', d: '電話も、そうじも、全部自分。給料の心配がない。' }, as: { n: 'アシスタントを1人つれて', d: '前の店の後輩が、ついて来てくれる。' }, st: { n: '同期の美容師と2人で', d: '指名のお客さんを40人ほど持っている。月給がかかる。' } };
export function newGame(o, city, pref) {
  const mk = market(city, pref, o.loc), w = D.WHO[o.who], op = opening(mk, o), z = D.SIZES[o.size], L = D.LOCS[o.loc], B = D.BYE[o.bye], r = (...k) => rnd(o.seed, ...k), f0 = Math.round(w.f0 * B.k * (.85 + .3 * r('f0')));
  const S = { v: 1, seed: o.seed, m: 0, cfg: { ...o }, mk, open: op, f0,
    cash: w.own + o.loan - op.sum, loan: { b: o.loan, p: o.loan, r: .026, n: 84, g: 6, name: '開店のときの借入（7年）' }, loans: [], leases: [],
    shop: { chairs: z.chairs, basin: z.basin, max: L.solo ? 1 : z.max, tsubo: z.tsubo, level: o.level, atm: D.LEVELS[o.level].atm - (o.loc === 'old' ? 4 : 0), sign: o.level ? 1 : 0, dirt: o.level ? 3 : 12, wear: o.loc === 'old' ? 52 : o.level ? 0 : 34, rent: op.rent, gear: {} },
    pol: { week: L.open7 ? 7 : 6, od: 6, hours: 'std', style: 'std', cut: Math.round(mk.cut / 100) * 100, yoy: 0, cp: 0, assign: 'even', duo: 0, karte: 0, next: 0, prac: 'none', rate: .1, noren: 0, off: 1, meet: 0, soc: 0, acct: 1, school: 0, cancel: 0, hire: { st: 'off', as: 'off', rc: 'off' }, w: {}, ms: {}, st: {}, menu: { treat: 1, spa: 1, kami: 1, shuku: 1, high: 1, digi: 1, mens: 1, lash: 1, kituke: 1 }, words: ['near', 'city', 'rec'] },
    own: { id: 'me', me: 1, hp: 100, skill: w.skill, talk: w.talk, web: w.web, mng: w.mng, fans: f0, sk: {}, u: w.kanri ? { kanri: 1 } : {}, sales: 0 }, fame: w.fame || 0, proj: [], wr: 50, boss: { rel: B.rel },
    staff: [], cand: [], free: 0, deshi: [], lv: { meo: 5, review: 0, hp: 0, seo: 0, llmo: 0, sns: 0, line: 0, hagaki: 0, shokai: 0, kaigo: 0 }, fol: 0, rev: { n: 0, avg: 4.2 }, kan: 0, cpz: 0, orph: 0, trend: {},
    mods: [], ev: [], done: {}, once: [], hist: [], red: 0, over: null, log: [], food: 1, tax: { prof: 0, sales: 0, ys: [] }, sid: 1, flags: {}, news: [], aiS: aiShare(0) };
  for (const k in D.MENU) S.trend[k] = 1;
  for (const k in D.ROLES) S.pol.w[k] = wageNow(S, k);
  S.rv = V.genRivals(S);
  if (o.mate === 'as' && !L.solo) { const s = hireStart(S, 'as', { yrs: 1, tr: 34, age: 22 }); s.mood = 82; } if (o.mate === 'st' && !L.solo) { const s = hireStart(S, 'st', { yrs: 8, age: 31, skill: 58 + 10 * r('ms'), fans: Math.round(34 + 14 * r('mf')), tal: 84 }); s.mood = 80; s.ind = 14; s.wage = Math.max(s.wage, R1000(wageNow(S, 'st', 8))); }
  S.ev = genEvents(S); return S;
}
function hireStart(S, role, o) { const s = cand(S, role, 0, 'start', o); s.start = 0; s.cond = null; S.staff.push(s); return s; }

/* ── 部品 ── */
/* 年数ごとの月給（賃金構造基本統計調査：1年目21.4万・1〜4年23.8万・5〜9年33.9万・10〜14年40.1万円。小さな店むけに下げた設定） */
export const payOf = y => y < 1 ? 207000 : y < 3 ? 214000 + 6000 * (y - 1) : y < 5 ? 232000 + 12000 * (y - 3) : y < 10 ? 262000 + 9000 * (y - 5) : Math.min(352000, 307000 + 7000 * (y - 10));
export const wageNow = (S, k, y) => R1000((k === 'rc' ? 204000 : payOf(y ?? (k === 'as' ? 1 : 6))) * (1 + .8 * (S.mk.wage - 1)) * Math.pow(1.028, S.m / 12) * (S.wup || 1));
export const pay = (S, n, label) => { S.cash -= n; S.once.push([label, -n]); }, gain = (S, n, label) => { S.cash += n; S.once.push([label, n]); };
export const mod = (S, k, v, mon, why) => S.mods.push({ k, v, to: S.m + mon, why });
export const mget = (S, k) => S.mods.reduce((a, b) => b.k === k && S.m < b.to ? a * b.v : a, 1);
export const hpAdd = (S, n) => { S.own.hp = clamp(S.own.hp + n, 0, 100); };
export const crew = (S, k) => S.staff.filter(s => s.start <= S.m && (!k || s.role === k));
export const cutters = S => [S.own, ...crew(S, 'st')];
export const byId = (S, id) => id === 'me' ? S.own : S.staff.find(s => s.id === id);
export const fansAll = S => S.own.fans + S.free + S.staff.reduce((a, s) => a + (s.fans || 0), 0);
export const topOf = S => crew(S, 'st').filter(s => s.ty !== 'gyo').sort((a, b) => b.fans - a.fans)[0];
/* まわりとくらべた値段（1＝まわりと同じ） */
export const cutAvg = S => S.mk.cut * infl(S.m, PUP);
export const priceR = S => S.pol.cut / cutAvg(S);
/* トリニアス（実在の会社・PR）。どの店でも、いつでもたのめる。効きめはこのゲームの設定 */
export const trin = id => { const T = D.TR.ms[id]; return T ? { id, slot: 't', epoch: 0, tr: 1, name: `トリニアス（${T.p}）`, person: D.TR.who, fee: T.fee, mon: T.mon || T.fee, lock: 1, q: 1.25, sg: [] } : null; };
export const eff = (S, id) => { const p = S.pol.ms[id]; if (p?.mode === 3 && p.v.tr) return { p, k: 1 }; const L = S.pol.ms.llmo, i = L?.mode === 3 && L.v.tr && S.lv.hp ? D.TR.ms.llmo.inc[id] : 0; return i ? { p: L, k: i, by: 'llmo' } : { p, k: 0 }; };
export const isTr = (S, id) => eff(S, id).k > 0;
export function vendor(S, id, slot, epoch = Math.floor(S.m / 4)) {
  const at = (s, k, n) => Math.floor(rnd(S.seed, 'v', id, s, epoch, k) * n), uniq = (k, n) => { if (typeof slot !== 'number') return at(slot, k, n); const L = []; for (let s = 0; s <= slot; s++) { let j = at(s, k, n); while (L.includes(j)) j = (j + 1) % n; L.push(j); } return L[slot]; };
  if (slot === 't') return trin(id);
  const M = D.MEAS[id], r = (...k) => rnd(S.seed, 'v', id, slot, epoch, ...k), t = r('t'), q = t < .28 ? .12 + r('q') * .25 : t < .72 ? .42 + r('q') * .28 : .74 + r('q') * .26;
  const [lo, hi] = M.ad ? [20000, 60000] : M.pro || [M.plans?.[0] || 20000, M.plans?.[2] || 60000], fee = (M.once ? R1E4 : R1000)(lo + (hi - lo) * clamp(.25 * q + .75 * r('fee'))), sg = [], used = {};
  for (let i = 0; i < 3; i++) { const x = r('s', i), a = x < .3 ? 'neutral' : (x - .3) / .7 < q ? 'good' : 'bad'; let j = Math.floor(r('sj', i) * D.SIGNS[a].length); while (used[a + j]) j = (j + 1) % D.SIGNS[a].length; used[a + j] = 1; sg.push(D.SIGNS[a][j]); }
  const lk = r('lock'), lock = M.once || id === 'flyer' ? 0 : q < .4 ? (lk < .5 ? 12 : lk < .7 ? 24 : 6) : lk < .5 ? 1 : lk < .8 ? 6 : 12;
  return { id, slot, epoch, name: D.VNAME[uniq('n', D.VNAME.length)], person: D.PNAME[uniq('p', D.PNAME.length)], face: uniq('f', 6), fee, mon: M.mon ? R1000(M.mon[0] + (M.mon[1] - M.mon[0]) * r('mon')) : fee, lock: sg.includes('契約は1か月ごとでよいと言った') ? 1 : lock, q, sg };
}
export const skillOf = (S, id) => clamp(S.own.web + (S.own.sk[id] || 0) + (id === 'kaigo' || id === 'shokai' || id === 'hagaki' ? (S.own.talk - 50) / 90 : 0) + (S.pol.st.photo && id === 'sns' ? .1 : 0), 0, .76);
export const webBest = S => crew(S).sort((a, b) => b.web - a.web)[0];
export function qual(S, id) { const p = S.pol.ms[id]; if (!p?.mode) return 0; if (p.mode === 1) return skillOf(S, id); if (p.mode === 2) { const b = webBest(S); return b ? b.web : 0; } return p.v.q; }
/* 予約サイトの一覧での強さ（プラン・割引・口コミ・写真・値段） */
export const yoyMe = S => { const { pol, rev, shop, lv } = S, cc = D.COUPON[pol.cp].c; return D.YOYAKU[pol.yoy].w * (1 + 1.5 * cc) * (V.starW(rev.avg) * (rev.n < 5 ? .85 : 1)) * (.8 + .06 * shop.level + (pol.st.photo ? .22 : 0) + .1 * clamp(lv.hp / 60)) * Math.pow(clamp(priceR(S) * (1 - .5 * (pol.yoy ? cc : 0)), .25, 3), -1.3) * mget(S, 'yoy'); };
export const isLate = S => S.pol.hours === 'eve';
export const can = (S, k) => { const M = D.MENU[k]; return M ? !!((!M.need || S.own.u[M.need]) && (!M.gear || S.shop.gear[M.gear])) : k === 'late' ? isLate(S) : true; };
export const words = S => Object.keys(D.WORDS).filter(k => { const n = D.WORDS[k].need; return !n || can(S, n); });
export const wordName = (S, k) => D.WORDS[k].n.replace('{街}', townWord(S.mk.name));
/* 店の名前の力 */
const NM0 = { pt: {}, seo: 0, ai: 0, ref: 1, churn: 1, walk: 1, kid: 1, g: 0, z: 0, stf: 0, ad: 0 };
export const nm = S => S.nm ?? S.cfg.name, NMAX = 16, nameCost = S => R1000(180000 * [1, 1.3, 1.9][S.shop.sign]);
export const nameFx = S => { if (!S.cfg.nv) return NM0; let N = nameOf(nm(S), S.mk); if (S.flags.nfix === nm(S) && N.ad) N = nameOf(N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join(' '), S.mk); return S.flags.furi === nm(S) && N.M.hard.length ? { ...N, ref: Math.max(N.ref, .96), churn: Math.min(N.churn, 1.006), walk: N.walk / .97, ai: Math.max(N.ai, -1) } : N; };
export function nameRank(mk, name) {
  const N = nameOf(name, mk), n = Math.max(3, Math.min(20, mk.nR + 1)), base = V.mapPt(35, 20, 4.3, 5, 1), sp = i => 60 - 30 * Math.pow(i / Math.max(1, n - 1), .72) * (1 + .02 * n), at = p => { let r = 1; for (let i = 0; i < n - 1; i++) if (sp(i) + 6 > base + p) r++; return r; };
  return { N, r: ['city', 'near', 'rec', 'mens'].map(k => ({ k, n, a: at(0), b: at(N.pt[k] || 0) })) };
}
export function rename(S, n, free) { n = String(n || '').trim().slice(0, NMAX); const c = free ?? nameCost(S); if (!n || n === nm(S) || nameOf(n, S.mk).ng.length || S.cash < c || (free == null && S.flags.ren > S.m - 6)) return false; pay(S, c, '看板のかけかえと、名前を変える届け出'); S.nm = n; S.flags.ren = S.m; mod(S, 'ref', .84, 4, '店の名前が変わって、まだ覚えられていない'); return true; }

/* AIは、店の外に書かれたことを手がかりにする。美容室では、大手の予約サイトのページがいちばん見られている */
export const aiTop = (S, ta) => Math.min(.94, .4 + [0, .06, .14, .2, .24, .26][S.pol.yoy] + .1 * clamp(S.lv.hp / 60) + .06 * clamp(S.fame) + .04 * clamp(S.rev.n / 80) + (ta ? .12 : 0));
/* ねらう言葉ごとの順位 */
export function wordTable(S) {
  const { mk, lv, rev, pol } = S, ai = aiShare(S.m), pen = S.flags.pen > S.m ? 24 : 0, sg = [], N = nameFx(S), tm = isTr(S, 'meo'), ts = isTr(S, 'seo'), ta = isTr(S, 'llmo'), stop = S.flags.stop > S.m, ph = pol.st.photo ? 3 : 0;
  for (const k of words(S)) {
    const w = D.WORDS[k], f = pol.words.includes(k), au = S.fame * 10, low = k === 'cheap' ? clamp((1 - priceR(S)) * 60, -14, 12) : 0;
    const me = { map: V.mapPt(lv.meo * (f || tm ? 1 : .74), rev.n, rev.avg, 5, f, pen) + (N.pt[k] || 0) + (tm ? lv.meo * .05 : 0) + ph + low - (stop ? 90 : 0), seo: lv.hp ? V.seoPt(lv.seo * (f || ts ? 1 : .52), rev.n, lv.hp, f, au) + N.seo : null, xm: stop ? 0 : tm ? 1.3 : 1, xs: ts ? 1.6 : 1, xa: ta ? 1.5 : 1, ai: N.ai + V.aiPt(lv.llmo * (f || ta ? 1 : .52), rev.n, rev.avg, lv.hp, f, au, [0, 2, 5, 8, 10, 11][pol.yoy]) };
    const L = V.rankings(S, k, me), kf = k === 'mens' ? 1 : k === 'gray' ? clamp(mk.old / .3, .5, 1.6) : k === 'lash' || k === 'spa' ? .7 + .6 * mk.u : 1, n = w.v * mk.T / 1000 * .3 * Math.pow(1 + mk.g, S.m / 12) * kf * (w.ty && S.trend[w.ty] || 1), gen = !w.ty || w.ty === 'cheap';
    const rk = A => A.findIndex(x => x.me) + 1, ga = L.A.find(x => x.me), tp = aiTop(S, ta) / .95, ms = k === 'near' ? 1 : k === 'city' ? .32 : .22;
    sg.push({ k, f, gen, name: wordName(S, k), n: L.M.length + mk.oth, map: rk(L.M), seo: me.seo == null ? 0 : rk(L.G), ai: ga.p * tp, aiR: rk(L.A), L, vm: n * ms * (1 - ai * .4), vs: n * (1 - ms) * (1 - ai * .7), va: n * ai * .78 * (w.ai || 1), m0: N.pt[k] ? L.M.filter(x => !x.me && x.s >= me.map - N.pt[k]).length + 1 : 0 });
  }
  return sg;
}

/* だれが何人こなせるか */
export const openDays = S => Math.max(1, (S.pol.week * 4.33 - .6 - (month(S.m) === 1 ? 2 : month(S.m) === 8 ? 1.5 : 0)) * mget(S, 'open'));
export function capacity(S) {
  const { shop, pol, own } = S, H = D.HOURS[pol.hours].h, Y = D.STYLE[pol.style], days = openDays(S), od = Math.min(pol.od, pol.week), g = shop.gear, P = cutters(S), prac = D.PRAC[pol.prac].c;
  const ownD = Math.max(0, od / pol.week * days), sd = Math.min(days, pol.off ? 20.5 : 22.5) * mget(S, 'crewd'), as = crew(S, 'as'), A = as.reduce((a, s) => a + (.42 + .58 * s.tr / 100) * sd / days, 0) * (as.length ? prac : 1) + (g.wash ? .45 : 0), rc = crew(S, 'rc').length, D1 = p => p.me ? ownD : sd, here = P.reduce((a, p) => a + D1(p) / days, 0), a = A / Math.max(.4, here);
  const help = .35 * Math.min(1, a) * Y.as + .05 * Math.min(1, rc / Math.max(1, here)) + (g.tab ? .01 : 0), hands = STAY * (S.staff.length ? 1 : 1.07) * (1 - help) / Y.c * (pol.duo ? 1.05 : 1) * (pol.next ? 1.01 : 1), hpF = own.hp < 40 ? 1 - (40 - own.hp) / 40 * .25 : 1;
  let tot = 0; const per = P.map(p => { const c = D1(p) * H * 60 * .88 / hands * (.84 + p.skill / 400) * (p.me ? hpF : .9 + .1 * Math.min(1, p.mood / 60)) * (p.me || prac === 1 ? 1 : .98); tot += c; return { id: p.id, c, d: D1(p) }; });
  const chairs = Math.max(0, shop.chairs - (shop.brk || 0)), wet = clamp(shop.basin * 3.2 / Math.max(1, chairs), .72, 1), slot = chairs * days * H * 60 * .8 / (STAY / Math.sqrt(Y.c)) * wet, k = tot > slot ? slot / tot : 1; if (k < 1) per.forEach(x => { x.c *= k; });
  return { days, per, tot: tot * k, staffTot: tot, slot, k, by: k < .985 ? (wet < .95 ? 'basin' : 'chair') : 'staff', a, help, hands, H, ownD, sd, here, emp: Math.max(0, 1 - tot / slot) };
}
/* 体力の見こみ */
export function hpPlan(S) {
  const { pol, own } = S, H = D.HOURS[pol.hours].h, cp = capacity(S), it = [], load = S.last ? S.last.ownLoad ?? S.last.load : .5, n = S.staff.length, r1 = x => Math.round(x * 10) / 10;
  it.push([`お客さんを切る（週${Math.min(pol.od, pol.week)}日）`, -r1(cp.ownD * H / 200 * (15 + 24 * clamp(load, 0, 1.15)) * (pol.style === 'multi' ? 1.08 : 1))]);
  it.push([n ? 'そうじ・レジ・片づけ' : 'そうじ・電話・レジ・片づけ', n ? -r1(Math.max(2, 7 - 2 * crew(S, 'as').length - 1.5 * crew(S, 'rc').length)) : -8]); it.push([pol.acct ? '税理士とのやりとり' : 'お金の計算', pol.acct ? -1 : -4]);
  if (n) it.push(['スタッフとの相談', -r1(n * .8 * (1.35 - own.mng))]); if (pol.meet) it.push(['1人ずつと話す時間', -2.5]); if (pol.karte) it.push(['カルテをみんなで見る', -1]); const na = crew(S, 'as').length; if (na && pol.prac !== 'none') it.push([pol.prac === 'night' ? '閉店後の練習につき合う' : '昼に教える', -r1((pol.prac === 'night' ? 4 : 2.5) + na * .5)]);
  for (const id in pol.ms) { const p = pol.ms[id]; if (p.mode === 1 && D.MEAS[id].self) it.push([D.MEAS[id].s, -D.MEAS[id].self]); else if (p.mode === 3 && !p.once) it.push([D.MEAS[id].s + '（業者と打ち合わせ）', -1]); }
  if (pol.yoy) it.push(['予約サイトの写真とクーポン', pol.st.photo ? -1 : -2]);
  for (const id in pol.st) if (D.STUDY[id].hp) it.push([D.STUDY[id].n, -D.STUDY[id].hp]); if (pol.mk) it.push(['マケスクで勉強', -2]); for (const p of S.proj) it.push([D.COURSE[p.k].n, -r1(D.COURSE[p.k].hp / D.COURSE[p.k].mon)]);
  const h = Object.values(pol.hire).filter(x => x !== 'off').length; if (h) it.push(['求人と面接', -1.5 * h]); if (pol.school) it.push(['美容学校まわり', -1.5]);
  const od = Math.min(pol.od, pol.week); it.push(['休んで回復', od >= 7 ? 38 : od >= 6 ? 45 : od >= 5 ? 50 : 54]); const sum = r1(it.reduce((a, b) => a + b[1], 0)); return { it, sum, end: clamp(own.hp + sum, 0, 100) };
}

/* ── 操作（記録して、あとで同じ運のまま計算し直せる） ── */
export function act(S, a, silent) {
  const [t, x, y] = a; let ok = true;
  if (t === 'pol') ok = policy(S, x, y); else if (t === 'hire') S.pol.hire[x] = y; else if (t === 'offer') S.pol.w[x] = Math.max(R1000(S.mk.mw * 160), y); else if (t === 'words') S.pol.words = x.slice(0, 3);
  else if (t === 'ms') ok = setMeas(S, x, y || { mode: 0 }); else if (t === 'st') ok = study(S, x, y); else if (t === 'crs') ok = course(S, x);
  else if (t === 'eq') ok = buy(S, x, y); else if (t === 'take') ok = take(S, x, y); else if (t === 'no') S.cand = S.cand.filter(c => c.id !== x);
  else if (t === 'fire') { const s = S.staff.find(c => c.id === x); if (s) { if (s.role === 'st') leave(S, s, { w: 'quit', rel: -1 }); S.staff = S.staff.filter(z => z !== s); if (s.ty !== 'gyo') pay(S, s.wage, 'やめてもらうスタッフへの手当'); S.wr -= 7; S.staff.forEach(z => { z.mood = clamp(z.mood - 9, 0, 100); }); } else ok = false; }
  else if (t === 'raise') { const s = S.staff.find(c => c.id === x); if (s && s.ty !== 'gyo') { s.wage += y; s.mood = clamp(s.mood + 13, 0, 100); s.ind = Math.max(0, s.ind - 5); } else ok = false; }
  else if (t === 'boss') { const s = S.staff.find(c => c.id === x && c.role === 'st' && c.ty !== 'gyo'); if (s && !S.staff.some(z => z.boss)) { s.boss = 1; s.wage = R1000(s.wage + 30000); s.mood = clamp(s.mood + 16, 0, 100); s.ind = Math.max(0, s.ind - 26); S.staff.filter(z => z !== s && z.role === 'st' && z.yrs > s.yrs).forEach(z => { z.mood -= 9; }); } else ok = false; }
  else if (t === 'rest') { if (S.m - (S.flags.rest ?? -9) < 6) ok = false; else { S.flags.rest = S.m; hpAdd(S, 24); mod(S, 'open', S.staff.length ? .84 : .8, 1, '1週間の休み'); S.staff.forEach(s => { s.mood = clamp(s.mood + 7, 0, 100); }); } }
  else if (t === 'loan') ok = borrow(S, x, y); else if (t === 'name') ok = rename(S, x); else if (t === 'talk') { hpAdd(S, -1); S.flags['tk' + x] = 1; }
  else if (t === 'ask') { const e = S.ev.find(e => e.id === x && !e.sel); if (e && !e.asked) { e.asked = 1; EVENTS[x].ask?.f(S, e); } else ok = false; }
  else if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); if (e) { const c = EVENTS[x].c(S, e); e.sel = 1; e.pick = y; const z = c[Math.min(y, c.length - 1)]; e.res = z.f ? z.f(S, e, (...k) => rnd(S.seed, S.m, 'e' + x, ...k)) || '' : ''; } else ok = false; }
  if (ok && !silent) S.log.push([S.m, a]); return ok;
}
function policy(S, k, v) {
  const P = S.pol; if (k === 'soc' && P.soc) return false; if (k === 'week' && D.LOCS[S.cfg.loc].open7) return false;
  if (k === 'cut') { v = clamp(R100(v), 800, 20000); const up = v / P.cut - 1; if (Math.abs(up) < .001) return false; if (up > 0) mod(S, 'churn', 1 + Math.min(6, 11 * up) * (S.flags.tell > S.m - 4 ? .45 : 1), 3, '値上げで、はなれるお客さん'); else mod(S, 'near', 1 + Math.min(.4, -up), 3, '値下げ'); if (up > 0) S.flags.up = S.m; }
  if (k === 'yoy' && v < P.yoy) S.flags.yoff = S.m; if (k === 'cp' && v < P.cp) mod(S, 'cpchurn', 1 + 2.2 * (D.COUPON[P.cp].c - D.COUPON[v].c) * 2, 4, 'クーポンがなくなって、来なくなる人');
  if (k === 'rate' && v !== P.rate) S.staff.filter(s => s.role === 'st' && s.ty !== 'gyo').forEach(s => { s.mood = clamp(s.mood + (v - P.rate) * 70, 0, 100); });
  if (k === 'noren' && v) S.staff.forEach(s => { s.mood = clamp(s.mood + 5, 0, 100); }); P[k] = v; return true;
}
function setMeas(S, id, p) {
  const M = D.MEAS[id], cur = S.pol.ms[id]; if (!M) return false;
  if (p.mode && ((M.need && !S.lv[M.need]) || (p.mode === 1 && M.noself && !M.plans) || (p.mode === 2 && (!M.staff || !crew(S).length)) || (p.mode === 3 && ((!M.pro && !M.ad) || !p.v)) || p.mode > 3)) return false;
  if (cur && cur.mode === 3 && cur.v.lock > 1 && !M.once) { const left = cur.since + cur.v.lock - S.m; if (left > 0 && (p.mode !== 3 || p.v.name !== cur.v.name)) pay(S, Math.round(left * cur.v.fee * .5), `${M.n}の契約を途中でやめたお金`); }
  if (!p.mode) { delete S.pol.ms[id]; return true; }
  const q = { mode: p.mode, since: cur && cur.mode === p.mode && (p.mode !== 3 || (p.v && cur.v && p.v.name === cur.v.name)) ? cur.since : S.m, budget: M.ad ? clamp(p.budget || M.min, M.min, M.max) : 0, plan: p.plan ?? 1 };
  if (p.mode === 3) q.v = p.v.q != null ? p.v : vendor(S, id, p.v.slot, p.v.epoch);
  if (M.once) {
    if (S.lv.hp && !p.redo) return false;
    if (p.mode === 1) { pay(S, M.selfCost, 'ホームページ作成サービスの代金'); hpAdd(S, -M.self); S.flags.hpNew = { m: S.m + 1, q: 16 + 34 * skillOf(S, id), mon: 1500, by: 0 }; }
    else { pay(S, q.v.fee, `ホームページ制作（${q.v.name}）`); S.flags.hpNew = q.v.tr ? { m: S.m + 1, q: 100, mon: q.v.mon, by: 1, tr: 1 } : { m: S.m + 2, q: 34 + 60 * q.v.q, mon: q.v.mon, by: q.v.q }; }
    return true;
  }
  if (id === 'llmo' && q.v?.tr) for (const k in D.TR.ms.llmo.inc) if (S.pol.ms[k]?.v?.tr) delete S.pol.ms[k];
  S.pol.ms[id] = q; return true;
}
function study(S, id, on) { const A = D.STUDY[id]; if (!A) return false; if (!on) { if (!S.pol.st[id]) return false; delete S.pol.st[id]; return true; } if (S.pol.st[id] || S.cash < A.once || (A.need === 'fame' && S.fame < .1)) return false; if (A.once && !S.flags['in_' + id]) pay(S, A.once, `${A.n}：はじめのお金`); S.flags['in_' + id] = 1; S.pol.st[id] = { since: S.m, q: A.luck ? rnd(S.seed, 'juku', S.m) : 0 }; return true; }
function course(S, k) { const C = D.COURSE[k]; if (!C || (S.own.u[k] && !C.rep) || S.proj.some(p => p.k === k) || S.proj.length >= 2 || S.cash < C.cost) return false; pay(S, C.cost, C.n); S.proj.push({ k, end: S.m + C.mon }); return true; }
export const price4 = (S, id) => id === 'renew' ? R1E4(D.LEVELS[Math.min(3, S.shop.level + 1)].per * S.shop.tsubo * .5) : id === 'clean' ? R1E4(D.EQUIP.clean.cost * (.6 + S.shop.chairs * .15)) : D.EQUIP[id].cost;
export const leaseFee = c => R1000(c * .0195);                                       // 5年リースの月額
function buy(S, id, how) {
  const s = S.shop, E = D.EQUIP[id]; if (!E) return false; const c = Math.round(price4(S, id)), ls = how === 'lease' && E.lease; if (!ls && S.cash < c) return false;
  if (id === 'chair') { if (s.chairs >= s.max) return false; s.chairs++; } else if (id === 'basin') { if (s.basin >= Math.ceil(s.max / 2) + 1 || D.LOCS[S.cfg.loc].solo) return false; s.basin++; } else if (id === 'sign1') { if (s.sign >= 1) return false; s.sign = 1; } else if (id === 'sign2') { if (s.sign >= 2) return false; s.sign = 2; }
  else if (id === 'clean') { s.dirt = Math.max(0, s.dirt - 30); s.wear = Math.max(0, s.wear - 6); } else if (id === 'yu') { S.flags.yu = S.m; s.wear = Math.max(0, s.wear - 25); }
  else if (id === 'renew') { if (s.level >= 3) return false; s.level++; s.atm = Math.max(s.atm, D.LEVELS[s.level].atm); s.dirt = 0; s.wear = Math.max(0, s.wear - 30); if (!s.sign) s.sign = 1; mod(S, 'open', .55, 1, '内装工事で2週間お休み'); mod(S, 'near', 1.2, 5, '新しくなった店'); }
  else { if (s.gear[id] || (id === 'spa' && S.cfg.loc === 'home')) return false; s.gear[id] = S.m + 1; }
  if (E.hp) hpAdd(S, -E.hp); if (ls) S.leases.push({ k: id, n: E.n, fee: leaseFee(c), to: S.m + 60 }); else pay(S, c, E.n); return true;
}
/* 社会保険：個人の美容室は、何人雇っても入る義務がない（2029年10月から新しい店はかわる）。会社にすると必ず入る */
export const SOC = 1.157, NOSOC = 1.012;
export const socOn = S => !!(S.pol.soc || S.flags.corp);
export const labK = S => socOn(S) ? SOC : NOSOC;
export const socCost = S => S.staff.filter(s => s.ty !== 'gyo').reduce((a, s) => a + s.wage, 0) * (SOC - NOSOC);
/* 美容師がいつも2人以上いる店には、管理美容師が1人いる */
export const kanriOk = S => !!S.own.u.kanri || S.staff.some(s => s.kanri);

/* ── 人がやめる・独立する ── 残る人・ついて行く人・どちらの店にも来なくなる人
   近く（約650m）へ移った美容師の指名客135人の97％、近くで働かなかった3人でも平均71％が来なくなった（東京地裁2025年の判決から）。引きつぎをしていた店では約7割が残った（労働政策研究・研修機構の取材） */
export function split(S, s, o = {}) {
  const near = o.w === 'near', far = o.w === 'far' || o.w === 'quit', base = near ? .03 : o.w === 'city' ? .16 : .29, no = o.notice ? (near ? .2 : .15) : 0, k = clamp(base + no + (S.pol.duo ? (near ? .32 : .28) : 0) + (S.pol.karte ? .08 : 0) + (S.pol.line || S.lv.line > 30 ? .03 : 0), .02, .8);
  const go = (o.w === 'quit' ? 0 : near ? .31 : o.w === 'city' ? .16 : .04) * (o.rel > 0 ? .85 : o.rel < 0 ? 1.18 : 1) * (1 - k * .75), n = Math.round(s.fans), a = Math.round(n * k), b = Math.min(n - a, Math.round(n * go)); return { n, keep: a, go: b, lost: n - a - b };
}
export function leave(S, s, o = {}) {
  const x = split(S, s, o); s.fans = 0; S.staff = S.staff.filter(z => z !== s);
  const rest = crew(S, 'st').filter(z => z !== s && z.ty !== 'gyo'); let k = x.keep; if (S.pol.duo && rest.length) { const w = rest.reduce((a, z) => a + z.skill, 0); rest.forEach(z => { const v = Math.round(x.keep * .6 * z.skill / w); z.fans += v; k -= v; }); } S.own.fans += Math.round(k * .35); S.free += k - Math.round(k * .35); S.orph += x.lost * .3; return x;
}
/* 独立した人（弟子）。近くなら、街のライバルとしても出てくる */
export function indep(S, s, o = {}) {
  const x = leave(S, s, o), r = (...k) => rnd(S.seed, 'ind', s.id, ...k), id = 'x' + (S.deshi.length + 1), d = { id, sid: s.id, name: s.name, g: s.g, face: s.face, age: s.age, yrs: s.yrs, raised: !!s.raised, m: S.m, w: o.w, rel: o.rel ?? 0, noren: !!o.noren, fans: Math.max(6, x.go + Math.round(8 + 14 * r('f'))), took: x.go, n: x.n, skill: s.skill, st: 'open', q: .4 + .6 * r('q'), shop: '' };
  if (o.w === 'near' || o.noren) { const R = V.make(S, id, 'ex', {}, 1); R.st = 'new'; R.op = S.m + (o.wait ?? 2); R.d = o.noren ? 900 + Math.round(60 * r('nd')) * 10 : 420 + Math.round(46 * r('d')) * 10; R.q = clamp(s.skill + 4, 40, 92); R.fans = 0; R.fans0 = d.fans; R.ex = id; R.hp = 74; S.rv.push(R); d.shop = R.n; } else d.shop = V.exName(S, id);
  S.deshi.push(d); S.flags.ind = (S.flags.ind || 0) + 1; return { ...x, d };
}
function stepDeshi(S, news) {
  for (const d of S.deshi) { if (d.st !== 'open') continue; const a = S.m - d.m, r = (...k) => rnd(S.seed, S.m, 'ds', d.id, ...k), R = S.rv.find(v => v.ex === d.id);
    if (R) { if (R.st === 'closed') { d.st = 'closed'; d.cl = S.m; continue; } if (R.st === 'open') d.fans = Math.round(R.fans); }
    else { d.fans = Math.max(0, d.fans + (7 * d.q + d.skill / 24) * (1 - d.fans / 260) - d.fans * .016); if (a > 5 && r('c') < (a < 30 ? .0062 : .0032) * (d.fans < 45 ? 2.2 : d.fans > 130 ? .4 : 1)) { d.st = 'closed'; d.cl = S.m; news.push(['deshi', d.id, `${d.name}さんの店「${d.shop}」が、閉店しました。独立から${Math.max(1, Math.round(a / 12))}年でした。`]); } }
    if (d.noren && d.st === 'open' && a > 3) d.roy = Math.round(clamp(d.fans * VISIT * 6200 * .05, 0, 70000)); }
}

/* 来てくれる見こみ */
export function yes(S, c, add = 0) { if (c.src === 'friend') return .95; if (c.ty === 'gyo') return clamp(.62 + (S.wr - 50) * .006 + (S.shop.atm - 54) * .004, .2, .9); const w = (c.wage + add) / wageNow(S, c.role, c.yrs), b = { st: .5, as: .62, rc: .84 }[c.role] - .06 * (c.riv || 0); return clamp(b + (w - 1) * 2.4 + (S.wr - 50) * .007 + (S.pol.meet ? .04 : 0) + (S.pol.off ? .06 : -.06) + (S.pol.hours === 'eve' ? -.05 : 0) + (S.pol.prac === 'night' && c.role === 'as' ? -.08 : 0) + (c.role === 'st' ? (S.pol.rate - .1) * .7 : 0) + (c.src === 'school' ? .1 : 0) + (socOn(S) ? .07 : -.03), .05, .97); }
function take(S, id, add = 0) {
  const c = S.cand.find(c => c.id === id); if (!c) return false; if (c.role === 'st' && !kanriOk(S)) return false; S.cand = S.cand.filter(z => z !== c); add = add | 0;
  if (rnd(S.seed, S.m, 'yes', id) > yes(S, c, add)) { S.said = { ok: 0, name: c.name, role: c.role, id }; S.flags.no = (S.flags.no || 0) + 1; return true; }
  const wage = c.ty === 'gyo' ? 0 : c.wage + add, s = { ...c, wage, start: S.m + (c.role === 'st' ? 1 : 0), since: S.m, mood: 70, ind: c.role === 'st' ? Math.round(6 + 14 * rnd(S.seed, 'i0', id)) : 0 }; if (c.fee) pay(S, c.fee, '人材紹介の手数料');
  S.staff.filter(z => z.role === c.role && z.ty !== 'gyo' && z.yrs >= c.yrs && z.wage < wage - 9000).forEach(z => { z.mood = clamp(z.mood - 7, 0, 100); S.gyaku = 1; }); S.staff.push(s); S.pol.hire[c.role] = 'off'; S.said = { ok: 1, name: c.name, role: c.role, id }; return true;
}
export const loanMax = (S, k) => { const h = S.hist.slice(-6), net = h.reduce((a, b) => a + b.oper, 0) / Math.max(1, h.length); if (k === 'family') return S.flags.family ? 0 : 1000000; if (k === 'biz') { const v = Math.floor((3000000 - S.loans.filter(l => l.k === 'biz').reduce((a, l) => a + l.b, 0)) / 1e5) * 1e5; return v >= 2e5 ? v : 0; } return S.m < 6 || S.flags.kouko > S.m - 6 ? 0 : clamp(R1E4(net * 20 / 100) * 100, 0, Math.max(0, 15000000 - S.loan.b * .4 - S.loans.reduce((a, l) => a + l.b, 0) * .6)) | 0; };
function borrow(S, k, n) {
  n = Math.min(n, loanMax(S, k)); if (n <= 0) return false;
  if (k === 'family') { S.flags.family = 1; S.loans.push({ k, b: n, p: n, r: 0, n: 60, g: 12, name: '親から借りたお金' }); } else if (k === 'biz') S.loans.push({ k, b: n, p: n, r: .148, n: 36, g: 0, name: 'ビジネスローン（年14.8%）' });
  else { S.flags.kouko = S.m; S.loans.push({ k, b: n, p: n, r: .029, n: 84, g: 3, name: '追加の借入（公庫・信用金庫）' }); }
  gain(S, n, '借りたお金'); return true;
}
/* ── 出来事 ── */
function genEvents(S) {
  const out = [], ease = S.m < 24 ? 1 : S.m < 48 ? .8 : .62; if (S.over) return out;
  for (const id in EVENTS) { const e = EVENTS[id]; if (e.x || (e.once && S.done[id] != null)) continue; if (S.done[id] != null && S.m - S.done[id] < (e.cool || 8)) continue;
    let p = e.p(S); if (!e.pri && p < 1) p *= ease; if (p > 0 && rnd(S.seed, S.m, 'ev', id) < p) out.push({ id, w: rnd(S.seed, S.m, 'evw', id) - (e.pri || 0) }); }
  out.sort((a, b) => a.w - b.w); const r = out.slice(0, 2); for (const id in EVENTS) { const e = EVENTS[id]; if (e.x && (S.done[id] == null || !e.once && S.m - S.done[id] >= (e.cool || 6)) && !r.some(q => EVENTS[q.id].x) && e.p(S)) r.unshift({ id }); }
  return r.filter((e, i) => { const E1 = EVENTS[e.id]; if (i && !(E1.p(S) > 0)) return false; S.done[e.id] = S.m; if (E1.init) E1.init(S, e, (...k) => rnd(S.seed, S.m, 'i' + e.id, ...k)); return true; });
}
/* 税金（所得税・住民税・事業税をまとめた、おおよその計算） */
export function taxOf(p, corp) { if (corp) return Math.max(0, p) * (p > 8e6 ? .3 : .24); p = Math.max(0, p - 1350000); let t = 0, a = 0; for (const [b, r] of [[1.95e6, .15], [3.3e6, .2], [6.95e6, .3], [9e6, .33], [18e6, .43], [40e6, .5], [1e12, .55]]) { if (p > a) t += (Math.min(p, b) - a) * r; a = b; } return t; }

/* ── 1か月すすめる ── */
const LEAD = { spa: 1.5, shuku: .9, kami: .4, high: .5, mens: .8, lash: .9, kituke: .35, digi: .25, treat: 0 };   // 通える範囲の人1,000人あたり、月にそのメニューの店を探す人（設定）
export const SRC = { ref: 1.55, near: 1.12, map: 1.12, seo: 1.05, ai: 1.15, yoy: .86, sns: 1.02, search: .92, meta: .8, lineads: .86, gptads: .95, flyer: .84, open: .9, buzz: .55, event: .95, lead: .95, kaigo: 1.3, bring: 2.2 };   // 来た道すじごとの、残りやすさ
export function step(S) {
  if (S.over) return null;
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], d = E.auto ? E.auto(S, e) : E.c(S, e).length - 1; act(S, ['ev', e.id, d], true); }
  const { mk, shop, pol, own, lv, rev } = S, m = S.m, mo = month(m), r = (...k) => rnd(S.seed, m, ...k), t = m / 12, last = S.last, Loc = D.LOCS[S.cfg.loc], Y = D.STYLE[pol.style], pop = Math.pow(1 + mk.g, t), spend = {}, news = S.news.splice(0), g = shop.gear;
  S.aiS = aiShare(m);
  // 流行（毎年4月に変わる）
  if (mo === 4 && m > 0) V.trends(S, news);
  // 施策の力
  if (S.flags.hpNew && S.flags.hpNew.m <= m) { lv.hp = Math.max(lv.hp * .6, S.flags.hpNew.q); S.flags.hpMon = S.flags.hpNew.mon; S.flags.hpTr = S.flags.hpNew.tr || 0; S.flags.hpNew = null; } lv.hp = Math.max(0, lv.hp - (S.flags.hpTr ? 0 : .38));
  for (const id of ['meo', 'review', 'seo', 'llmo', 'sns', 'line', 'hagaki', 'shokai', 'kaigo']) {
    const M = D.MEAS[id], E = eff(S, id), p = E.p;
    if (E.k) lv[id] = Math.min(100, lv[id] + M.grow * 3.2 * E.k * Math.max(.2, 1 - lv[id] / 118));
    else if (p && p.mode && !(M.need && !lv.hp)) { const q = id === 'hagaki' ? .55 + .3 * own.mng : qual(S, id), cap = 100 * (.22 + .78 * q), age = m - p.since, k = age < (M.wait || 0) ? .3 : 1; lv[id] = lv[id] > cap ? Math.max(cap, lv[id] - M.decay * .5) : Math.min(cap, lv[id] + M.grow * (.35 + .9 * q) * k * (id === 'sns' && pol.st.photo ? 1.35 : 1) * Math.max(.12, 1 - lv[id] / cap)); if (p.mode === 1) own.sk[id] = Math.min(.36, (own.sk[id] || 0) + .011); }
    else lv[id] = Math.max(id === 'meo' ? 5 : 0, lv[id] - M.decay);
  }
  const kp = pol.ms.kanban; S.kan += ((kp?.mode ? [.35, .7, 1.05][kp.plan] : 0) - S.kan) * (kp?.mode ? .25 : .1);
  // 学び
  for (const p of [...S.proj]) if (m + 1 >= p.end) { S.proj.splice(S.proj.indexOf(p), 1); if (p.k !== 'taikai') own.u[p.k] = 1; if (p.k === 'coach') own.mng = Math.min(.9, own.mng + .1); if (p.k === 'chem') own.skill += 2; if (p.k === 'iro' || p.k === 'kyo' || p.k === 'fade') own.skill += 2; if (p.k === 'taikai') { const w = r('tk') < clamp(.1 + (own.skill - 60) * .012 + (S.flags.tk || 0) * .06, .05, .72); S.flags.tk = (S.flags.tk || 0) + 1; if (w) { S.fame = clamp(S.fame + .14); S.flags.prize = (S.flags.prize || 0) + 1; own.skill += 1.5; mod(S, 'near', 1.12, 6, 'コンテスト入賞ののぼり'); news.push(['prize', '', '県のコンテストで、入賞しました。店の前に、のぼりを立てます。']); } else { own.skill += .8; news.push(['study', '', 'コンテストは、入賞できませんでした。でも、手が少し速くなりました。']); } } else news.push(['study', '', `「${D.COURSE[p.k].n}」が終わりました。`]); }
  own.skill = Math.min(95, own.skill + .04 + (pol.st.cut ? .3 : 0) + (pol.st.kumiai ? .03 : 0) + (pol.st.photo ? .04 : 0)); own.talk = Math.min(93, own.talk + .05); own.web = Math.min(.7, own.web + (pol.st.photo ? .002 : 0)); if (pol.mk) own.web = Math.max(own.web, Math.min(.62, own.web + .014)); S.fame = clamp(S.fame - .003 + (pol.st.gakko ? .0032 : 0) + (pol.st.photo ? .0008 : 0)); if (pol.st.juku) own.mng = Math.min(.86, own.mng + (pol.st.juku.q > .45 ? .007 : .001));
  // だれが、どこまで
  const cp = capacity(S), P = cutters(S), st = crew(S), as = crew(S, 'as'), rc = crew(S, 'rc').length, pr = priceR(S), hpF = own.hp < 40 ? 1 - (40 - own.hp) / 40 * .2 : 1, nIt = P.map((p, i) => ({ p, c: cp.per[i].c, fans: p.fans }));
  const wait0 = last?.wait || 0, cold = pol.style === 'multi' && cp.a < .5 ? 5 : 0, satOf = p => { const sk = p.me ? p.skill * hpF : p.skill * (.9 + .1 * Math.min(1, p.mood / 60)), v = 1 + .0062 * (sk - 60) + .0036 * (shop.atm - 54), ov = pr - v; return clamp(60 + .42 * (sk - 60) + .3 * (p.talk - 58) + .075 * (shop.atm - 54) - .16 * shop.dirt + Y.s - cold - 42 * Math.max(-.1, ov) + (g.tab ? 1 : 0) + (g.steam ? 1 : 0) + (pol.karte ? 1.5 : 0) - .5 * Math.max(0, wait0 - 8) + (p.me ? 0 : (p.mood - 60) * .06) - (shop.brk ? 4 : 0) - (S.flags.cold === m ? 6 : 0), 5, 98); };
  nIt.forEach(x => { x.sat = satOf(x.p); }); const totF = Math.max(1, fansAll(S)), sat = (nIt.reduce((a, x) => a + x.sat * (x.fans + 12), 0)) / nIt.reduce((a, x) => a + x.fans + 12, 0), skill = nIt.reduce((a, x) => a + x.p.skill * (x.fans + 12), 0) / nIt.reduce((a, x) => a + x.fans + 12, 0);
  // 新しいお客さん
  const N = nameFx(S), seen = V.starW(rev.avg) * (rev.n < 5 ? .85 : 1), late = isLate(S) ? 1 + .12 * (Loc.eve - .5) : 1, phone = .86 + .08 * Math.min(1, rc) + (pol.yoy ? .06 : 0), rf = phone * late * (pol.week >= 7 ? 1.04 : pol.week <= 5 ? .94 : 1), cc = D.COUPON[pol.cp].c, pf = Math.pow(clamp(pr * (1 - .5 * (pol.yoy ? cc : 0)), .25, 3), -1.3);
  const orph = S.orph * .2; S.orph *= .8; const Q = (mk.Q0 * pop * (.6 + .4 * SEAS[mo - 1]) + orph) * mget(S, 'town') * (mo === 3 || mo === 4 ? 1.12 : 1), W = wordTable(S), PL = D.YOYAKU[pol.yoy], sat0 = last?.sat || 58;
  const me = { near: Loc.vis * [.62, 1, 1.38][shop.sign] * (.86 + .08 * shop.level) * (1 + .75 * Math.exp(-m / 8)) * (1 + .45 * S.kan) * N.walk * pf * mget(S, 'near'), ref: N.ref * (S.free * .3 + (totF - S.free) * 1 + 14) * clamp((sat0 - 44) / 18, .12, 1.9) * (1 + .7 * lv.shokai / 100 + .1 * lv.hagaki / 100 + .3 * S.fame + (pol.st.kumiai ? .03 : 0)) * mget(S, 'ref'), yoy: yoyMe(S), rf };
  const F = V.flows(S, Q, me, W), ch = F.ch; for (const k of ['near', 'ref', 'yoy']) ch[k] *= late * phone;
  // メニューごとの問い合わせ
  const share = k => { const w = W.find(x => D.WORDS[x.k].ty === k); if (!w) return 0; const f = A => { const s = A.reduce((a, x) => a + (x.por ? x.c * .3 : x.c), 0) + mk.oth * .006, x = A.find(x => x.me); return s && x ? x.c / s : 0; }; return (.3 * f(w.L.M) + .25 * (1 - S.aiS) * f(w.L.G) + (.08 + S.aiS * .6) * f(w.L.A)) * rf * (w.f ? 1.25 : 1); };
  const lead = {}, on = k => can(S, k) && pol.menu[k] !== 0; let ldN = 0; for (const k in D.MENU) if (on(k)) { const x = mk.T * mk.P / 1000 * LEAD[k] * S.trend[k] * pop * (share(k) + (pol.yoy ? .012 * PL.w : 0)) * (k === 'high' ? .5 + mk.old * 1.8 : k === 'mens' || k === 'lash' ? .7 + .6 * mk.u : 1) * (k === 'kituke' ? D.KIMONO[mo - 1] : 1); lead[k] = x; ldN += x; } if (ldN > .05) ch.lead = ldN;
  const hpB = .55 + .6 * clamp(lv.hp / 60), ad = (id, cpa, lim, x = 1) => { const p = pol.ms[id]; if (!p?.mode || (D.MEAS[id].need && !lv.hp)) return 0; const q = qual(S, id), e = (.45 + .85 * q) * x * (D.MEAS[id].need ? hpB : .8 + .2 * hpB) * clamp(seen, .4, 1.15) * rf * Math.min(1.25, pf) / infl(m, .03), Lm = mk.T * lim, n = p.budget / cpa * e; return Lm * (1 - Math.exp(-n / Lm)); };
  ch.search = ad('search', 6400, .0011); ch.meta = ad('meta', 7200, .0014, (m < 3 ? 1.4 : 1) * (pol.st.photo ? 1.2 : 1) * (.8 + 1.4 * mk.y)); ch.lineads = ad('lineads', 8200, .0011, .85 + .5 * mk.old); ch.gptads = ad('gptads', 19000 * Math.exp(-.17 * t), .0002 + S.aiS * .003);
  if (pol.ms.flyer?.mode) { const p = pol.ms.flyer, run = m - p.since, n = Math.min(mk.T * .6, p.mode === 1 ? 2600 : p.mode === 2 ? 3400 : 10000); ch.flyer = n * .0016 * (Loc.o > 1.1 ? 1.25 : 1) * Math.pow(.86, Math.min(7, run)) * (m < 3 ? 1.8 : 1) * (p.mode === 3 ? .6 + .7 * p.v.q : 1) * pf; }
  if (lv.sns > 0 || S.fol > 0) { S.fol = S.fol * .989 + (7 + lv.sns * 1.1) * (.7 + .9 * mk.u) * (lv.sns > 0 ? 1 : 0) * (isTr(S, 'sns') ? 2 : 1); ch.sns = S.fol * .0046 * clamp(lv.sns / 45, .15, 1.15) * (.7 + 1.6 * mk.y) * Math.min(1.2, pf); if (lv.sns > 14 && r('buzz') < .008 + .04 * lv.sns / 100) { S.fol += 600 + 4200 * r('bz2') ** 2; ch.buzz = 8 + 34 * r('bz2') ** 2; S.buzzed = m; S.wr = Math.min(96, S.wr + 5); } }
  if (lv.kaigo > 0 && pol.ms.kaigo?.mode) S.kg = (S.kg || 0) + ((4 + mk.old * 42) * lv.kaigo / 100 - (S.kg || 0)) * .2; else S.kg = (S.kg || 0) * .5;
  if (m < 6) ch.open = [11, 6, 4, 2, 1, 1][m] * (.6 + .4 * Loc.vis); if (S.guest) { ch.event = S.guest; S.guest = 0; } let bring = 0; for (const s of st) if (s.br && s.start === m) { bring += s.br; s.fans += s.br; s.br = 0; }
  let nw0 = 0; const nz = .94 + .12 * r('n'); for (const k in ch) { ch[k] *= nz; nw0 += ch[k]; }
  // 予約：指名のお客さん → 店のお客さん → 新しいお客さん の順にうまっていく
  const fr = VISIT * SEAS[mo - 1] * (1 + .07 * lv.line / 100 + .03 * pol.next) * mget(S, 'visit'), cx = clamp((.032 - .014 * lv.line / 100 - (pol.cancel ? .01 : 0) + (pol.yoy ? .004 : .012) - .004 * Math.min(1, rc)) * mget(S, 'cancel'), .008, .16);
  const mk1 = {}; let mMin = 0, aMin = 0, mSale = 0, mMat = 0; const expct = Math.min(cp.tot, totF * fr + nw0);   // 特別なメニュー：時間も売上もふえる
  for (const k in D.MENU) { if (!on(k)) continue; const M = D.MENU[k], fit = k === 'high' ? mk.old / .29 : k === 'lash' ? mk.wm / .68 : k === 'mens' ? (1 - mk.wm) / .32 : 1, sk = .55 + .45 * clamp((own.skill - 45) / 30, 0, 1.4), n = (expct * M.sh * fit * S.trend[k] * sk * (k === 'treat' && g.steam ? 1.25 : 1) * (k === 'kituke' ? D.KIMONO[mo - 1] : 1) + (lead[k] || 0) * .7) * Math.pow(clamp(pr, .5, 2), -.4), yen = M.price * mk.ub * Math.pow(mk.kc, .6) * Math.pow(pr, .8) * infl(m, PUP) * (g.steam && k === 'treat' ? 1.12 : 1); mk1[k] = { n, yen }; if (M.as) aMin += n * M.t; else mMin += n * M.t; }
  const asT = as.length * cp.sd * cp.H * 60 * .42, toSt = Math.max(0, aMin - asT), tk = clamp(1 - (mMin + toSt) / Math.max(1, cp.staffTot * cp.hands) * .92, .55, 1); nIt.forEach(x => { x.c *= tk; }); const cap = nIt.reduce((a, x) => a + x.c, 0);
  let over = 0, spare = 0; for (const x of nIt) { x.d = x.fans * fr; x.v = Math.min(x.d, x.c); x.o = x.d - x.v; over += x.o; x.s = x.c - x.v; spare += x.s; }
  const mv = Math.min(spare * .8, over * (.38 + (pol.karte ? .14 : 0) + (pol.duo ? .22 : 0))), kOver = over ? mv / over : 0; spare -= mv; const fD = S.free * fr, fV = Math.min(fD, spare); const sp2 = spare - fV, load = (nIt.reduce((a, x) => a + x.d, 0) + fD + nw0) / Math.max(1, cap), wait = Math.round((1 + 9 * Math.max(0, load - .8) + 34 * Math.max(0, load - 1)) * 10) / 10, nw = Math.min(sp2, nw0 * (1 - clamp((wait - 5) / 26, 0, .5))), lostN = nw0 - nw;
  const wOf = x => x.s <= 0 ? 0 : pol.assign === 'top' ? x.s * (x.fans + 26) * x.p.skill / 60 : pol.assign === 'young' ? x.s / (x.fans + 24) : x.s, wS = nIt.reduce((a, x) => a + wOf(x), 0) || 1, src = nw0 ? Object.keys(ch).reduce((a, k) => a + ch[k] * (k === 'yoy' ? SRC.yoy * (1 - 1.15 * cc) : SRC[k] || 1), 0) / nw0 : 1;
  const keepM = 1 + .16 * lv.line / 100 + .2 * lv.hagaki / 100 + (pol.next ? .14 : 0), cpS = pol.yoy ? cc : 0, chM = (1 - .24 * lv.line / 100 - .16 * lv.hagaki / 100 - (pol.next ? .08 : 0)) * N.churn * mget(S, 'churn') * (1 + S.cpz * (mget(S, 'cpchurn') - 1)); let served = 0, newF = 0, gone0 = 0, kN = 0;
  for (const x of nIt) { const p = x.p, share1 = wOf(x) / wS, vF = (mv + fV) * (spare + mv ? x.s / Math.max(1e-6, nIt.reduce((a, y) => a + y.s, 0)) : 0), nwI = nw * share1, cv = clamp(.27 * (.45 + 1.1 * sig((x.sat - 60) / 8)) * src * keepM, .04, .78), chn = clamp((.0145 + .05 * (1 - sig((x.sat - 49) / 7.5))) * chM, .003, .4), lostV = x.o * (1 - kOver);
    x.nw = nwI; x.cv = cv; x.ch = chn; x.vis = x.v + vF + nwI; const add = nwI * cv, own1 = pol.duo ? .64 : .77, d0 = p.fans; p.fans = Math.max(0, p.fans * (1 - chn) - lostV * .32 + add * own1); S.free += add * (1 - own1); newF += add; gone0 += d0 * chn + lostV * .32; served += x.vis; kN += nwI * cv; }
  { const w = nIt.reduce((a, x) => a + x.vis, 0) || 1, mv2 = S.free * .035; S.free = Math.max(0, S.free * (1 - clamp((.024 + .05 * (1 - sig((sat - 49) / 7.5))) * chM, .005, .4)) - (fD - fV) * .3 - mv2); nIt.forEach(x => { x.p.fans += mv2 * x.vis / w; }); }
  served *= 1 - cx; const kaiN = S.kg || 0;
  S.cpz += ((pol.yoy && cc ? clamp(.12 + cc * 1.1 * clamp((ch.yoy || 0) / Math.max(1, nw0) + .25), 0, .62) : 0) - S.cpz) * .09;
  // 売上：カットとカラーなどの基本の1回分 ＋ 特別なメニュー ＋ 売る品
  const base = (mk.wm * 6550 + (1 - mk.wm) * 4550) * mk.ub * Math.pow(mk.kc, .8) * infl(m, PUP) * pr * Y.p, dis = 1 - (nw / Math.max(1, served) * ((ch.yoy || 0) / Math.max(.01, nw0)) * cc + (1 - nw / Math.max(1, served)) * S.cpz * cc * .8), bs = served * base * dis; const menuS = {}; for (const k in mk1) { const v = mk1[k].n * mk1[k].yen * (1 - cx) * tk ** .3; menuS[k] = v; mSale += v; mMat += v * D.MENU[k].mat; }
  const shopS = served * .055 * 3100 * infl(m, PUP) * (1 + (own.talk - 60) / 120), kaiS = kaiN * 3300 * infl(m, PUP), sales = Math.round(bs + mSale + shopS + kaiS); { const w = nIt.reduce((a, x) => a + x.vis, 0) || 1; nIt.forEach(x => { x.p.sales = x.sales = Math.round((bs + mSale) * x.vis / w); }); }
  { const rn = (nw * .9 + served * .12) * (.012 + .062 * lv.review / 100) * (.8 + .4 * r('rv')) + (pol.yoy ? nw * .02 : 0), rv = clamp(1.6 + 3.5 * sig((sat - 46) / 12) + .1 * lv.review / 100 + (r('rq') - .5) * .3, 1, 5); if (rn > 0) { rev.avg = (rev.avg * (rev.n + 4) + rv * rn) / (rev.n + 4 + rn); rev.n += rn; } }
  // 出ていくお金
  S.food *= 1 + .026 / 12; const line = [], add = (k, l, n) => { n = Math.round(n); if (n) line.push([k, l, n]); }; let lab = 0, bon = 0, gy = 0;
  for (const s of st) { if (s.ty === 'gyo') { gy += (s.sales || 0) * .5; continue; } let w = s.wage; if (s.role === 'st' && pol.rate) w += Math.max(0, (s.sales || 0) - s.wage * 2.1) * pol.rate; s.got = Math.round(w); lab += w * labK(S); if (mo === 7 || mo === 12) bon += s.wage * D.ROLES[s.role].bonus / 2 * Math.min(1, (m - s.start + 1) / 6) * (pol.nobonus ? 0 : 1); }
  add('labor', '給料', lab); add('gyo', '業務委託の美容師へ', gy); add('bonus', '賞与', bon); add('mat', '薬と材料', ((bs + kaiS) * .085 + mMat) * S.food + shopS * .6); add('rent', '家賃', shop.rent + (Loc.open7 ? sales * .035 : 0)); add('util', '電気・ガス・水道', (13000 + shop.chairs * 3300 + served * 68) * infl(m, .034) * mget(S, 'util'));
  let kpC = 0; for (const k in g) kpC += D.EQUIP[k]?.keep || 0; add('keep', '機械の手入れ', kpC + shop.chairs * 700); S.leases = S.leases.filter(l => l.to > m); add('lease', 'リース', S.leases.reduce((a, l) => a + l.fee, 0)); add('other', 'タオル・カードの手数料・保険など', 24000 + sales * .036 + shop.chairs * 2200);
  add('yoy', '予約サイト', PL.fee * infl(m, .02) + (PL.cut ? (nw * (ch.yoy || 0) / Math.max(.01, nw0) + served * (pol.yoy > 1 ? .55 : .1)) * base * dis * PL.cut : 0)); if (pol.yoy) spend.yoy = line[line.length - 1][2];
  let ms = 0; const spx = (id, n) => { if (n) { spend[id] = Math.round(n); ms += n; } }; for (const id in pol.ms) { const p = pol.ms[id], M = D.MEAS[id]; let n = M.base || 0; if (M.plans) n = M.plans[p.plan]; else if (M.ad) n = p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0); else if (p.mode === 3) n += p.v.fee; else if (p.mode === 1 && M.selfCost) n += M.selfCost; else if (p.mode === 2 && id === 'flyer') n += 22000; spx(id, n * (M.ad ? 1 : infl(m, .015))); } if (S.flags.hpMon && lv.hp) spx('hp', S.flags.hpMon); if (S.flags.lease > 0) { spx('lease', 33000); S.flags.lease--; } add('promo', '集客', ms);
  let stu = 0; for (const id in pol.st) stu += D.STUDY[id].mon; add('study', '勉強', stu); if (pol.acct) add('acct', '税理士', 22000 * infl(m, .02)); add('hire', '求人', Object.values(pol.hire).reduce((a, x) => a + (D.HIRE[x]?.cost || 0), 0) + (pol.school ? 8000 : 0)); const roy = S.deshi.reduce((a, d) => a + (d.st === 'open' && d.roy || 0), 0); if (roy) add('roy', 'のれん分けの店から', -roy);
  if (S.flags.branch) { const b = S.flags.branch, k = m - b.at; if (k < 5) add('branch', '2つ目の店（準備と赤字）', 330000); else if (b.ok) add('branch', '2つ目の店のもうけ', -Math.min(260000, 40000 * (k - 4))); else if (k < 16) add('branch', '2つ目の店の赤字', 290000); else { S.flags.branch = null; pay(S, 1400000, '2つ目の店を閉めるお金'); news.push(['branch', '', '2つ目の店を、閉めることになりました。']); } }
  let intr = 0, prin = 0; for (const l of [S.loan, ...S.loans]) { if (l.b <= 0) continue; intr += l.b * l.r / 12; const g0 = l.t0 ?? (l.t0 = m), k = m - g0 >= l.g ? Math.min(l.b, l.p / l.n) : 0; l.b -= k; prin += k; } add('intr', '利子', intr);
  const costs = line.reduce((a, b) => a + b[2], 0), oper = sales - costs, live = Math.round(LIVE * infl(m, .02)); S.tax.prof += oper; S.tax.sales += sales; let tax = 0, ct = 0;
  if (mo === 3) { tax = Math.round(taxOf(S.tax.prof - (m < 84 ? S.open.dep / 8 : 0), S.flags.corp)); S.tax.ys.push(S.tax.sales); const y2 = S.tax.ys[S.tax.ys.length - 3]; if (y2 > 1e7) ct = Math.round(S.tax.sales * .0455); S.tax.prof = 0; S.tax.sales = 0; }   // 消費税：2年前の売上が1,000万円をこえていると払う（簡易課税・みなし仕入れ率50％で計算）
  const net = sales - costs - prin - live - tax - ct; S.cash += net;
  // 体力・よごれ・こわれる
  const mine = nIt[0], ownLoad = mine.c ? mine.vis / mine.c : 0; S.lastOwn = ownLoad; const hpp = hpPlan(S); own.hp = clamp(own.hp + hpp.sum + (r('hp') - .5) * 3, 0, 100); shop.dirt = clamp(shop.dirt + .9 + served / 420 - as.length * .75 - (rc ? .3 : 0), 0, 100); shop.wear = clamp(shop.wear + .7, 0, 100); if (shop.brk && --shop.bt <= 0) shop.brk = 0;
  let sick = 0; if (own.hp <= 0) { sick = 1; own.hp = 46; pay(S, 90000, '病院代'); mod(S, 'open', st.length ? .85 : .42, 2, 'あなたが倒れて休み'); (S.sick ||= []).push(m); own.fans *= .8; }   // 準備なしで休んだ人気の美容師には、2割しか戻らなかった例もある
  // スタッフ
  const gone = [], loads = Object.fromEntries(nIt.map(x => [x.p.id, x.c ? x.d / x.c : 0])), PR = D.PRAC[pol.prac];
  for (const s of [...S.staff]) {
    if (s.start > m) continue; s.yrs += 1 / 12; if (mo === 4) s.age++; const wr = s.ty === 'gyo' ? 1 : (s.got || s.wage) / wageNow(S, s.role, s.yrs), ld = loads[s.id] ?? load;
    if (s.role === 'as') { s.tr = Math.min(100, s.tr + PR.g * (.72 + .62 * own.mng + (own.u.coach ? .2 : 0)) * (.8 + s.tal / 300)); s.skill = Math.max(s.skill, 20 + s.tr * .3); } else if (s.role === 'st') { s.skill = Math.min(s.tal, s.skill + .5 * (.6 + .6 * own.mng) * (pol.st.photo ? 1.2 : 1) + (s.yrs < 5 ? .4 : 0)); s.talk = Math.min(92, s.talk + .12); }
    s.mood = clamp(s.mood + clamp(wr - 1, -.4, .2) * (wr < 1 ? 26 : 12) + (own.mng - .42) * 7 - 14 * Math.max(0, ld - .95) - (pol.off ? 0 : 2.2) - (pol.hours === 'eve' ? 1.6 : 0) + (s.role === 'as' ? PR.m : pol.prac === 'night' ? -.8 : 0) + (pol.meet ? 1.9 : 0) - (own.hp < 25 ? 3 : 0) + (S.wr - 50) * .02 + (s.role === 'as' && !g.glove && !g.wash ? -.9 : 0) + (60 - s.mood) * .19, 0, 100);
    if (s.role === 'st' && s.ty !== 'gyo') { const a = s.age >= 28 && s.age <= 37 ? .5 : s.age > 44 ? -.6 : 0; s.ind = clamp(s.ind + Math.max(s.yrs > 6.5 && s.fans > 80 ? 1 : -.5, .78 + .0115 * Math.min(180, Math.max(0, s.fans - 45)) + a + (s.yrs > 8 ? .35 : 0) + (62 - s.mood) * .03 - pol.rate * 1.9 - (s.boss ? .55 : 0) - (own.mng - .4) * 1.1 - (pol.noren ? .15 : 0)) * 1.9, 0, 100); }
    const young = s.role === 'as' ? (m - s.start < 12 ? 1.5 : 1) : 1, b = (s.ty === 'gyo' ? .028 : { st: .0085, as: .017, rc: .014 }[s.role]) * young * (s.mood < 30 ? 7 : s.mood < 43 ? 3.6 : s.mood < 56 ? 1.7 : s.mood > 74 ? .5 : 1) * (mo === 3 ? 1.8 : 1) * (m - s.start < 4 ? 1.4 : 1); if (S.leaving?.id !== s.id && rnd(S.seed, m, 'quit', s.id) < b) gone.push(s);
  }
  gone.forEach(s => { s.why = s.mood < 56 ? pick(own.mng < .5 ? ['オーナーとうまくいかなくて', '給料と休みが見合わなくて', 'はたらく時間が長くて', '体がもたなくて'] : ['給料と休みが見合わなくて', 'はたらく時間が長くて', '体がもたなくて', 'となりの店にさそわれて'], r('qw', s.id)) : pick(s.role === 'as' ? ['手がひどく荒れてしまって', '別の仕事をしてみたくて', '家の都合で', '思っていた仕事とちがって'] : ['子どもが生まれるため', '結婚を機に', '家の都合で', '引っこしのため', '別の仕事をしてみたくて'], r('qw', s.id)); s.x = s.role === 'st' ? leave(S, s, { w: 'quit', rel: 0 }) : null; S.wr = clamp(S.wr - (s.mood < 43 ? 5 : 1), 0, 100); }); S.staff = S.staff.filter(s => !gone.includes(s)); if (S.leaving && !S.staff.some(s => s.id === S.leaving.id)) S.leaving = null;
  stepDeshi(S, news); const avM = S.staff.length ? S.staff.reduce((a, s) => a + s.mood, 0) / S.staff.length : 55; S.wr = clamp(S.wr + (avM - 58) * .05 + (50 - S.wr) * .012 + (lv.sns > 25 ? .3 : 0) + S.fame * .1, 0, 100); S.cand = says(candidates(S), S);
  // 記録
  const WW = W.map(w => ({ k: w.k, f: w.f, name: w.name, n: w.n, map: w.map, seo: w.seo, ai: w.ai, aiR: w.aiR, vm: w.vm, vs: w.vs, va: w.va, gm: w.gm, gs: w.gs, ga: w.ga, m0: w.m0 })), fans = fansAll(S);
  const R = { m, y: year(m), mo, ch, nw, lostN, wait, served, sales, base: bs, menu: menuS, mN: Object.fromEntries(Object.entries(mk1).map(([k, v]) => [k, v.n])), shopS, kaiS, lead, line, costs, oper, live, prin, tax, ct, net, cash: S.cash, hp: own.hp, ownLoad, sat, skill, conv: nw ? kN / nw : .3, churn: gone0 / totF, newF, lostF: gone0, cx, fans, free: S.free, tick: served ? sales / served : 0, pr, cpz: S.cpz, dis, rev: { ...rev }, cap: { days: cp.days, tot: cap, slot: cp.slot, by: cp.by, k: cp.k, a: cp.a }, load, ppl: nIt.map(x => ({ id: x.p.id, f: x.p.fans, v: x.vis, s: x.sales, nw: x.nw, sat: x.sat, l: x.c ? x.d / x.c : 0 })), W: WW, spend, gone: gone.map(s => ({ name: s.name, role: s.role, why: s.why, age: s.age, face: s.face, g: s.g, x: s.x })), sick, staff: S.staff.length, asN: as.length, stN: crew(S, 'st').length, fol: S.fol, lv: { ...lv }, kg: kaiN, bring };
  S.last = R; S.m = m; V.stepRivals(S, F.nw, news); R.news = news; R.rv = V.open(S).length + mk.oth; R.oneoff = S.once.reduce((a, b) => a + b[1], 0); R.once = S.once; S.once = []; S.hist.push(R); S.news = [];
  if (S.cash < 0) { S.red++; if (S.red >= 4) S.over = { why: 'cash', m }; } else S.red = 0; if (sick && S.sick.filter(x => x > m - 30).length >= 3) S.over = { why: 'body', m };
  S.mods = S.mods.filter(x => x.to > m + 1); S.m++; if (!S.over && S.m >= D.MONTHS) S.over = { why: 'end', m }; S.ev = genEvents(S); return R;
}
/* ── 採用 ── 美容師1人を、約5つの店がさがしている */
export function pull(S, k) {
  const { pol } = S, w = pol.w[k] / wageNow(S, k), day = (pol.off ? 1.08 : .8) * (pol.hours === 'eve' ? .86 : 1), wg = V.open(S).filter(r => r.wage > S.m).length;
  return { pay: clamp(1 + (w - 1) * 6, .1, 2.3), day, rep: .55 + .9 * S.wr / 100, place: Math.pow(S.mk.sup, k === 'rc' ? .4 : .8), look: (.88 + .08 * S.shop.level) * (1 + .006 * S.lv.sns + .0012 * S.lv.hp) * (isTr(S, 'sns') ? 1.3 : 1) * (S.flags.hpTr && S.lv.hp ? 1.2 : 1) * (pol.st.photo ? 1.08 : 1), grow: 1 + (S.own.u.coach && k === 'as' ? .16 : 0) + .3 * S.fame + (k === 'st' ? (pol.rate - .1) * 1.4 : 0) + (k === 'as' ? { none: -.12, day: .16, night: -.1 }[pol.prac] : 0), soc: socOn(S) ? 1.15 : .88, rival: k === 'rc' ? 1 : Math.pow(.9, wg), year: Math.pow(.98, S.m / 12) };
}
/* いちばん使われていない番号。同じなら、出た目 n から順に */
const least = (L, n, use) => { let b = n % L, c = 1e9; for (let i = 0; i < L && c > 0; i++) { const k = (n + i) % L, u = use(k); if (u < c) { c = u; b = k; } } return b; };
const other = (c, P) => { const [a, b] = c.name.split(' '), i = D.PNAME.indexOf(a), K = c.g === 'm' ? 6 : 8; if (i >= 0) c.name = D.PNAME[least(D.PNAME.length, i, k => P.reduce((n, p) => n + (p.name.startsWith(D.PNAME[k] + ' ') ? 1 : 0), 0))] + ' ' + b; c.face = least(K, c.face % K, k => P.reduce((n, p) => n + (p.g === c.g && p.face % K === k ? 1 : 0), 0)); };
/* 応募のひとこと：年や役に合わない言葉と、同じ月に2人が同じ言葉になるのをよける */
const okSay = c => (c.say !== 3 || c.age > 23) && (c.role === 'rc' ? ![2, 4, 5].includes(c.say) : c.say !== 4 || c.age < 28);
const says = (L, S) => { L.forEach((c, i) => { other(c, [...S.staff, ...S.deshi, ...L.slice(0, i)]); for (let n = 0; n < 8 && (!okSay(c) || L.some((d, j) => j < i && d.say === c.say)); n++) c.say = (c.say + 1) % 8; }); return L; };
function candidates(S) {
  const L = [], m = S.m, r = (...k) => rnd(S.seed, m, 'cd', ...k); S.fun = {}; if (D.LOCS[S.cfg.loc].solo) return L;
  for (const k in S.pol.hire) {
    const h = S.pol.hire[k]; if (h === 'off') continue; const H = D.HIRE[h], P = pull(S, k), A = Object.values(P).reduce((a, b) => a * b, 1), p = H.p[k] * (h === 'agent' || h === 'gyo' ? Math.pow(A, .5) : A) * (h === 'gyo' ? .5 + S.mk.u : 1), seen = Math.max(0, Math.round(H.see[k] * (.6 + .5 * S.mk.u) * P.look * (.75 + .5 * r('see', k)))); let n = 0;
    for (let i = 0; i < (k === 'rc' ? 2 : 1); i++) if (r(k, i) < clamp(p * (i ? .5 : 1), 0, .9)) { L.push(cand(S, k, i, h, h === 'gyo' ? { ty: 'gyo' } : {})); n++; } S.fun[k] = { h, seen, open: Math.round(seen * clamp(.1 * Math.pow(P.pay, .8) * P.day, .02, .4)), n, mon: (S.fun0?.[k] || 0) + 1 };
  }
  S.fun0 = {}; for (const k in S.fun) S.fun0[k] = S.fun[k].mon;
  if (S.pol.school || S.pol.st.gakko) { S.flags.sch = (S.flags.sch || 0) + 1; if (month(m) === 3 && S.flags.sch >= 5) { const A = Object.values(pull(S, 'as')).reduce((a, b) => a * b, 1); for (let i = 0; i < 2; i++) if (r('sch', i) < clamp((.46 + (S.pol.st.gakko ? .22 : 0)) * Math.pow(A, .7) * (i ? .5 : 1) + S.flags.sch * .003, 0, .85)) L.push(cand(S, 'as', i + 3, 'school')); } } else S.flags.sch = 0;
  const vac = topOf(S) == null && S.wr > 55; if (S.wr > 42 + 20 * r('fw') && r('fr') < (vac ? .035 : .02) + .02 * S.fame) L.push(cand(S, r('fk') < .5 ? 'st' : 'as', 9, 'friend')); return L.slice(0, 5);
}
export function cand(S, role, i, src, o = {}) {
  const r = (...k) => rnd(S.seed, S.m, 'cand', role, i, src, ...k), nw = src === 'school', g = r('g') < (role === 'rc' ? .94 : .62) ? 'f' : 'm', yrs = o.yrs ?? (role === 'as' ? (nw ? 0 : Math.round(r('y') * 2)) : role === 'st' ? 3 + Math.round(r('y') ** 1.4 * 14) : 0), age = o.age ?? (role === 'rc' ? 20 + Math.floor(r('a') * 30) : 20 + yrs + Math.floor(r('a') * 4)), sk = o.skill ?? (role === 'as' ? 16 + r('s') * 14 : role === 'st' ? 40 + Math.min(22, yrs * 2.2) + r('s') * 16 : 40), x = r('c'), cond = src === 'start' ? null : x < .18 ? 'short' : x < .34 ? 'high' : x < .5 ? 'learn' : x < .6 && role === 'st' ? 'late' : null, ty = o.ty || 'emp';
  const base = Math.max(S.pol.w?.[role] ?? 0, 0) || wageNow(S, role), adj = role === 'st' ? wageNow(S, 'st', yrs) / wageNow(S, 'st') : 1, wage = ty === 'gyo' ? 0 : R1000(Math.max(base * adj, src === 'agent' ? wageNow(S, role, yrs) : 0) * (nw ? .97 : 1) * (cond === 'short' ? .84 : 1) + (cond === 'high' ? 20000 : 0)), tal = o.tal ?? Math.min(97, sk + 14 + r('t') * 34 + (role === 'as' ? 24 : 0));
  return { id: 's' + S.m + role + i + (nw ? 'g' : src === 'friend' ? 'f' : ''), name: pick(D.PNAME, r('n1')) + ' ' + pick(g === 'f' ? D.GF : D.GM, r('n2')), g, age, yrs, face: Math.floor(r('fc') * 8), role, ty, wage, skill: sk, talk: 42 + r('tk') * 40, tal, web: clamp((age < 30 ? .34 : .18) + r('w2') * .42), tr: o.tr ?? (role === 'as' ? Math.round(yrs * 30 + r('tr') * 8) : 0), fans: o.fans ?? 0, br: role === 'st' && src !== 'agent' && src !== 'start' ? Math.round(r('br') ** 2 * 34) : 0, ind: 0, cond, src, fee: src === 'agent' ? R1E4(Math.max(200000, wage * 12.8 * D.HIRE.agent.fee)) : 0, riv: role === 'st' ? 2 + Math.floor(r('rv') * 5) : role === 'as' ? 1 + Math.floor(r('rv') * 5) : 0, kanri: role === 'st' && yrs >= 6 && r('kr') < .4 ? 1 : 0, say: Math.floor(r('say') * 8) };
}
/* お客さんが1人も来なくても、毎月出ていくお金 */
export const fixedCost = S => S.shop.rent + 13000 + S.shop.chairs * 6200 + 24000 + D.YOYAKU[S.pol.yoy].fee + (S.pol.acct ? 22000 : 0) + S.staff.reduce((a, s) => a + s.wage * labK(S), 0) + LIVE + S.leases.reduce((a, l) => a + l.fee, 0) + [S.loan, ...S.loans].reduce((a, l) => a + l.b * l.r / 12 + (l.b > 0 && S.m - (l.t0 ?? S.m) >= l.g ? l.p / l.n : 0), 0);
/* あと何か月もつか（いまのもうけ方が続いた場合） */
export function runway(S) { if (S.over) return 0; if (S.cash < 0) return Math.max(0, 4 - S.red); const h = S.hist.slice(-3); if (!h.length) return null; const n = h.reduce((a, b) => a + b.oper - b.prin - b.live, 0) / h.length; return n >= 0 ? Infinity : Math.floor(S.cash / -n) + 4; }
export const yearSales = S => S.hist.slice(-12).reduce((a, b) => a + b.sales, 0);
export const signInd = s => s.role !== 'st' || s.ty === 'gyo' ? '' : (D.SIGNI.find(x => s.ind >= x[0]) || [0, ''])[1];
