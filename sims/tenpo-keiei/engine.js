// 店舗経営ゲームの計算。画面には触らない（Nodeでも動く）。運は「種＋月＋名前」から作るので、判断を変えても運の並びはずれない。
import * as D from './data.js';
import { EVENTS } from './events.js';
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
export const startPrice = mk => Math.round(mk.p0 / 100) * 100;   // 何も決めなかったときの1杯の値段（準備の画面の初期値と同じ）
const R1000 = n => Math.round(n / 1000) * 1000;
export const month = m => (m + D.START.mo - 1) % 12 + 1, year = m => D.START.y + Math.floor((m + D.START.mo - 1) / 12);
const SEAS = [1.05, 1.03, 1.02, .99, .96, .93, .92, .93, .95, 1.01, 1.07, 1.1];
export const aiShare = m => .07 + .045 * m / 12;                       // 店を探すときにAIに聞く人の割合（設定）
const infl = (m, r) => Math.pow(1 + r, m / 12);

// 街のデータ（公的な数字）→ 立地ごとの商圏・人通り・ライバル・家賃
export function market(c, pref, locId) {
  const L = D.LOCS[locId], [code, name, kana, pop, pop0, day, young, old, , inc, rest, , area, lc, lh, est, own] = c;
  const d = day / Math.max(30, area), u = clamp((Math.log10(d + .02) + .5) / 3.1), road = locId === 'road';
  const T = road ? Math.min(day * .55, 2600 * Math.pow(d, .55)) : Math.min(day * .5, 1300 * Math.pow(d, .52) + 3600 * (1 - u) ** 1.2) * L.T;
  const flow = road ? Math.min(day * .4, 1800 * Math.pow(d, .35) + 2500) : Math.min(day * .06, 760 * Math.pow(d, .54) + 1500 * (1 - u)) * L.walk;
  const love = (own || pref[2]) / 8752;
  const comp = T / 1000 * (rest / Math.max(300, day) * 1000) * .045 * L.conc * Math.pow(love, .5);
  const vis = locId === 'ekimae' || locId === 'roji' ? 1 + 2.2 * u ** 3 : locId === 'shotengai' ? 1 + .7 * u ** 3 : 1;
  const base = L.rent[0] === 'c' ? lc : lh, tsubo = Math.max(3000, 89 * Math.pow(base, .42) * L.rent[1]);
  return { code, name, kana, loc: locId, pref: pref[0], d, u, T, flow, comp, vis, love: Math.pow(love, .3), P: T * .33 * vis, Tm: T * (road ? 1.4 : 2.2 * (1 + u ** 3)),
    tsubo: Math.round(tsubo / 10) * 10, p0: 930 * Math.pow(inc / 350, .16), mw: pref[1], wage: pref[1] * (1.02 + .07 * u), g: Math.pow(pop / Math.max(1, pop0), .2) - 1, est, pop, day, old, young, inc, rest };
}
// 開業にかかるお金
export function opening(mk, o) {
  const z = D.SIZES[o.size], l = D.LEVELS[o.level], rent = R1000(mk.tsubo * z.tsubo);
  const it = [['保証金（家賃の8か月分）', rent * 8], ['不動産屋さんへのお礼・前家賃', rent * 2], ['内装の工事', R1000(l.per * z.tsubo)], ['厨房の道具', R1000(l.eq * (.75 + z.seats / 56))], ['看板・のれん・食器', 260000 + z.seats * 9000], ['はじめの仕入れ・届け出', 350000]];
  if (o.loc === 'road') it.push(['駐車場の整備', 900000]);
  return { rent, items: it, sum: it.reduce((a, b) => a + b[1], 0), dep: it[2][1] + it[3][1] };
}
export function newGame(o, city, pref) {
  const mk = market(city, pref, o.loc), w = D.WHO[o.who], op = opening(mk, o), z = D.SIZES[o.size], r = (...k) => rnd(o.seed, ...k);
  const S = { v: 1, seed: o.seed, m: 0, cfg: { ...o }, mk, open: op,
    cash: w.own + o.loan - op.sum, loan: { b: o.loan, p: o.loan, r: .029, n: 96, g: 6, name: '開業のときの借入' }, loans: [],
    shop: { seats: z.seats, tsubo: z.tsubo, level: o.level, atm: D.LEVELS[o.level].atm, sign: o.level > 1 ? 1 : o.level, nobori: 0, dirt: o.level ? 3 : 18, eq: o.level ? 0 : 60, ticket: 0, washer: 0, aircon: o.level > 1 ? 1 : 0, noodle: 0, rent: op.rent, menu: o.menu },
    pol: { price: o.price || startPrice(mk), hours: 'both', week: 6, od: 6, grade: 'std', acct: 0, offer: Math.round(mk.wage / 10) * 10, hire: null, ms: {}, words: ['near', 'city', 'type'] },
    own: { hp: 100, taste: w.taste, svc: w.svc, web: w.web, mng: w.mng, cap: w.taste + 17 + r('cap') * 14, sk: {} },
    staff: [], cand: [], lv: { meo: 6, review: 0, hp: 0, seo: 0, llmo: 0, sns: 0, line: 0, stamp: 0 }, wait: {}, fol: 0, rev: { n: 0, avg: 3.6 }, fans: 0, fame: 0, seen: 0,
    mods: [], ev: [], done: {}, once: [], hist: [], red: 0, over: null, log: [], food: 1, tax: { cons: 0, prof: 0 }, best: {}, ms1: {}, sid: 1, flags: {} };
  S.ev = genEvents(S);
  return S;
}
// ── 部品 ──
export const wageNow = S => S.mk.wage * Math.pow(1.04, Math.floor((S.m + 6) / 12)), minNow = S => Math.round(S.mk.mw * Math.pow(1.04, Math.floor((S.m + 6) / 12)));
export const pay = (S, n, label) => { S.cash -= n; S.once.push([label, -n]); }, gain = (S, n, label) => { S.cash += n; S.once.push([label, n]); };
export const mod = (S, k, v, mon, why) => S.mods.push({ k, v, to: S.m + mon, why });
const mget = (S, k) => S.mods.reduce((a, b) => b.k === k && S.m < b.to ? a * b.v : a, 1);
export const hpAdd = (S, n) => { S.own.hp = clamp(S.own.hp + n, 0, 100); };
/* トリニアス（実在の会社・PR）。どの店でも、いつでもたのめる。効きめはこのゲームの設定 */
export const trin = id => { const T = D.TR.ms[id]; return T ? { id, slot: 't', epoch: 0, tr: 1, name: `トリニアス（${T.p}）`, person: D.TR.who, fee: T.fee, mon: T.mon || T.fee, lock: 1, q: 1.25, sg: [] } : null; };
/* いま効いている力の出どころ。LLMO prime には、地図の対策と記事づくりも入っている */
export const eff = (S, id) => { const p = S.pol.ms[id]; if (p?.mode === 3 && p.v.tr) return { p, k: 1 }; const L = S.pol.ms.llmo, i = L?.mode === 3 && L.v.tr && S.lv.hp ? D.TR.ms.llmo.inc[id] : 0; return i ? { p: L, k: i, by: 'llmo' } : { p, k: 0 }; };
export const isTr = (S, id) => eff(S, id).k > 0;
export function vendor(S, id, slot, epoch = Math.floor(S.m / 4)) {
  if (slot === 't') return trin(id);
  const M = D.MEAS[id], r = (...k) => rnd(S.seed, 'v', id, slot, epoch, ...k), t = r('t'), q = t < .28 ? .12 + r('q') * .25 : t < .72 ? .42 + r('q') * .28 : .74 + r('q') * .26;
  const [lo, hi] = M.ad ? [30000, 60000] : M.pro, fee = R1000(lo + (hi - lo) * clamp(.25 * q + .75 * r('fee'))), sg = [], used = {};
  for (let i = 0; i < 3; i++) { const x = r('s', i), a = x < .3 ? 'neutral' : (x - .3) / .7 < q ? 'good' : 'bad'; let j = Math.floor(r('sj', i) * D.SIGNS[a].length); while (used[a + j]) j = (j + 1) % D.SIGNS[a].length; used[a + j] = 1; sg.push(D.SIGNS[a][j]); }
  const lk = r('lock'), lock = M.once || id === 'dev' || id === 'flyer' ? 0 : q < .4 ? (lk < .5 ? 12 : lk < .7 ? 24 : 6) : lk < .5 ? 1 : lk < .8 ? 6 : 12;
  return { id, slot, epoch, name: pick(D.VNAME, r('n')), person: pick(D.PNAME, r('p')), face: Math.floor(r('f') * 6), fee, mon: M.mon ? R1000(M.mon[0] + (M.mon[1] - M.mon[0]) * r('mon')) : fee, lock: sg.includes('契約は1か月ごとでよいと言った') ? 1 : lock, q, sg };
}
export const ctr = r => r < 1.5 ? .17 : r < 2.5 ? .12 : r < 3.5 ? .09 : .23 * Math.pow(r, -.95) * (r > 20 ? .55 : 1);
export const skillOf = (S, id) => clamp(S.own.web + (S.own.sk[id] || 0), 0, .72);
/* 店の名前の力。cfg.nv がある店（名前の仕組みができてから始めた店）だけに効く */
const NM0 = { pt: {}, seo: 0, ai: 0, ref: 1, sns: 1, churn: 1, walk: 1, stf: 0, z: 0 };
export const nm = S => S.nm ?? S.cfg.name;
export const nameFx = S => { if (!S.cfg.nv) return NM0; let N = nameOf(nm(S), S.mk, S.shop.menu); if (S.flags.nfix === nm(S) && N.ad) N = nameOf(N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join(' '), S.mk, S.shop.menu); return S.flags.furi === nm(S) && N.M.hard.length ? { ...N, ref: Math.max(N.ref, .96), churn: Math.min(N.churn, 1.006), walk: N.walk / .97, ai: Math.max(N.ai, -1) } : N; };
/* 名前だけを変えて、地図の順位をくらべる（口コミ40件・★3.8・地図の対策が半分すすんだ店で） */
export function nameRank(mk, name, menu) {
  const N = nameOf(name, mk, menu), s0 = .47 * 50 + 9 * Math.log10(41) + 14 * .3 + 4, at = (k, p) => { const n = Math.max(2, mk.comp * D.WORDS[k].c * 4 + 1); return Math.max(1, 1 + n * Math.pow(clamp((68 - s0 - p) / 50), 1.15)); };
  return { N, r: ['city', 'near', 'type'].map(k => { const fa = at(k, 0), fb = at(k, N.pt[k]); return { k, n: Math.round(Math.max(2, mk.comp * D.WORDS[k].c * 4 + 1)) + 1, a: Math.round(fa), b: Math.round(fb), fa, fb }; }) };
}
function qual(S, id) { const p = S.pol.ms[id]; if (!p || !p.mode) return 0; if (p.mode === 1) return skillOf(S, id); if (p.mode === 2) { const b = S.staff.filter(s => s.start <= S.m).sort((a, b) => b.web - a.web)[0]; return b ? b.web : 0; } return p.v.q; }
export const words = S => Object.keys(D.WORDS).filter(k => { const n = D.WORDS[k].need; return !n || (n === 'late' ? S.pol.hours === 'late' : n === 'road' ? S.cfg.loc === 'road' : n === 'family' ? S.shop.seats >= 24 : S.shop.seats <= 14); });
export const wordName = (S, k) => D.WORDS[k].n.replace('{街}', townWord(S.mk.name)).replace('{味}', D.MENUS[S.shop.menu].w);
export function rateF(S) { return clamp(.35 + .52 * (S.rev.avg - 2.8), .2, 1.25) * (S.rev.n < 5 ? .7 : 1); }
// ねらう言葉ごとの、地図の順位・検索の順位・AIで名前が出る割合・月の検索の数
export function wordTable(S) {
  const { mk, lv, rev, pol } = S, ai = aiShare(S.m), pop = Math.pow(1 + mk.g, S.m / 12), hpq = lv.hp, sg = [], N = nameFx(S), tm = isTr(S, 'meo'), ts = isTr(S, 'seo'), ta = isTr(S, 'llmo'), stop = S.flags.stop > S.m ? 90 : 0;
  for (const k of words(S)) {
    const w = D.WORDS[k], f = pol.words.includes(k), n = Math.max(2, mk.comp * w.c * 4 + 1);
    const base = 9 * Math.log10(1 + rev.n) + 14 * (rev.avg - 3.5) * Math.min(1, rev.n / 12);
    const s = .47 * lv.meo * (f || tm ? 1 : .68) + base + (f ? 4 : 0) + (N.pt[k] || 0) - (S.flags.pen > S.m ? 25 : 0) - stop, mp = s => Math.max(1, 1 + n * Math.pow(clamp((68 - s) / 50), 1.15)), map = mp(s);
    const s2 = lv.hp ? .52 * lv.seo * (f || ts ? 1 : .5) + .22 * hpq + 3 * Math.log10(1 + rev.n) + N.seo : 0, seo = lv.hp ? 1 + 6 * clamp((90 - s2) / 34) + mk.comp * w.c * 2 * clamp((52 - s2) / 45) : 0;
    const X = .42 * lv.llmo * (f || ta ? 1 : .5) + .12 * hpq + 9 * (rev.avg - 3.5) + 7 * Math.log10(1 + rev.n) + (pol.ms.portal?.mode ? 5 : 0) + .12 * lv.meo + S.fame * 10 + N.ai, need = 37 + 6 * Math.log(1 + mk.comp * w.c), p = Math.min(.92, sig((X - need) / 7));
    const V = mk.Tm * w.v * pop;
    sg.push({ k, f, name: wordName(S, k), n: Math.round(n), map: Math.round(map), seo: Math.round(seo), ai: p, vm: V * (1 - ai * .45), vs: V * .4 * (1 - ai * .6), va: V * ai * .55 * (w.ai || 1), vis: w.vis, ...(N.pt[k] ? { m0: Math.round(mp(s - N.pt[k])) } : 0) });
  }
  return sg;
}
// 今の店のかたちで、どこまで人をさばけるか
export function capacity(S) {
  const { shop, pol, own } = S, H = D.HOURS[pol.hours], week = openWeek(S), days = week * 4.33, st = S.staff.filter(s => s.start <= S.m), od = Math.min(pol.od, week);
  const oh = od * 4.33 * (H.h + 1) * 1.12, sh = st.reduce((a, s) => a + s.hrs * (.5 + .0083 * s.skill) * (.85 + .15 * s.mood / 70), 0), per = .17 * (shop.ticket ? .84 : 1) * (shop.washer ? .92 : 1) * (S.pol.hours === 'lunch' ? .86 : 1);
  const seat = shop.seats * H.turn * (shop.ticket ? 1.07 : 1) * days, labor = (oh + sh) * (own.hp < 40 && od ? 1 - (40 - own.hp) / 40 * .2 : 1) / per;
  return { days, seat, labor, cap: Math.min(seat, labor), by: labor < seat ? 'labor' : 'seat', oh, sh, week };
}
export const keyHolder = S => S.staff.some(s => s.start <= S.m && (s.type === 's' || s.skill >= 58));
export const openWeek = S => keyHolder(S) ? S.pol.week : Math.min(S.pol.week, S.pol.od);
export function hpPlan(S) {
  const { pol, own } = S, H = D.HOURS[pol.hours], mo = month(S.m), od = Math.min(pol.od, 7), it = [];
  const hot = mo >= 7 && mo <= 9 && !S.shop.aircon ? 1.16 : 1, last = S.hist[S.hist.length - 1], load = last ? last.load : .5;
  if (od) it.push(['店に立つ（週' + od + '日）', -Math.round(od * 4.33 * (H.h + 2) / 286 * 43 * hot * (1 + .4 * Math.max(0, load - .85)) * 10) / 10]);
  it.push([pol.acct ? '税理士とのやりとり' : 'お金の計算・仕入れ', pol.acct ? -1.5 : -5]);
  if (S.staff.length) it.push(['スタッフのシフトと相談', -Math.round(S.staff.length * 1.1 * (1.3 - own.mng) * 10) / 10]);
  for (const id in pol.ms) { const p = pol.ms[id]; if (p.mode === 1 && D.MEAS[id].self) it.push([D.MEAS[id].s, -D.MEAS[id].self]); else if (p.mode === 3 && !p.once) it.push([D.MEAS[id].s + '（業者と打ち合わせ）', -1]); }
  if (pol.hire) it.push(['求人と面接', -2]); if (pol.mk) it.push(['マケスクで勉強する', -2]);
  it.push(['休んで回復', od >= 7 ? 45 : 52]);
  const sum = it.reduce((a, b) => a + b[1], 0); return { it, sum, end: clamp(own.hp + sum, 0, 100) };
}
// ── 操作（記録して、あとで同じ運のまま計算し直せる） ──
export function act(S, a, silent) {
  const [t, x, y] = a; let ok = true;
  if (t === 'pol') { S.pol[x] = y; if (x === 'offer') S.pol.offer = Math.max(minNow(S), y); }
  else if (t === 'words') S.pol.words = x.slice(0, 3);
  else if (t === 'ms') ok = setMeas(S, x, y || { mode: 0 });
  else if (t === 'eq') ok = buy(S, x);
  else if (t === 'take') { const c = S.cand.find(c => c.id === x); if (c) { S.cand = S.cand.filter(z => z !== c); const s = { ...c, start: S.m, since: S.m, mood: 68 }; if (c.type === 's' && c.fee) pay(S, c.fee, '人材紹介の手数料'); S.staff.push(s); } else ok = false; }
  else if (t === 'fire') { const s = S.staff.find(c => c.id === x); if (s) { S.staff = S.staff.filter(z => z !== s); pay(S, Math.round(s.type === 's' ? s.wage : s.wage * s.hrs), 'やめてもらうスタッフへの手当'); S.staff.forEach(z => z.mood -= 8); } else ok = false; }
  else if (t === 'raise') { const s = S.staff.find(c => c.id === x); if (s) { s.wage += y; s.mood = clamp(s.mood + 12, 0, 100); } else ok = false; }
  else if (t === 'loan') ok = borrow(S, x, y); else if (t === 'name') ok = rename(S, x);
  else if (t === 'talk') { hpAdd(S, -1); S.flags['tk' + x] = 1; }
  else if (t === 'ask') { const e = S.ev.find(e => e.id === x && !e.sel); if (e && !e.asked) { e.asked = 1; EVENTS[x].ask?.f(S, e); } else ok = false; }
  else if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); if (e) { const c = EVENTS[x].c(S, e); e.sel = 1; e.pick = y; const z = c[Math.min(y, c.length - 1)]; e.res = z.f ? z.f(S, e, (...k) => rnd(S.seed, S.m, 'e' + x, ...k)) || '' : ''; } else ok = false; }
  if (ok && !silent) S.log.push([S.m, a]);
  return ok;
}
function setMeas(S, id, p) {
  const M = D.MEAS[id], cur = S.pol.ms[id];
  if (cur && cur.mode === 3 && cur.v.lock > 1 && !M.once) { const left = cur.since + cur.v.lock - S.m; if (left > 0 && (p.mode !== 3 || p.v.name !== cur.v.name)) pay(S, Math.round(left * cur.v.fee * .5), `${M.n}の契約を途中でやめたお金`); }
  if (!p.mode) { delete S.pol.ms[id]; return true; }
  const q = { mode: p.mode, since: cur && cur.mode === p.mode && (p.mode !== 3 || (p.v && cur.v && p.v.name === cur.v.name)) ? cur.since : S.m, budget: p.budget || M.min || 0, plan: p.plan ?? 1 };
  if (p.mode === 3) q.v = p.v.q != null ? p.v : vendor(S, id, p.v.slot, p.v.epoch);
  if (M.once) {
    if (S.lv.hp && !p.redo) return false;
    if (p.mode === 1) { pay(S, M.selfCost, 'ホームページ作成サービスの代金'); hpAdd(S, -M.self); S.flags.hpNew = { m: S.m + 1, q: 20 + 34 * skillOf(S, id), mon: 1500 }; }
    else { pay(S, q.v.fee, `ホームページ制作（${q.v.name}）`); S.flags.hpNew = q.v.tr ? { m: S.m + 1, q: 100, mon: q.v.mon, tr: 1 } : { m: S.m + 2, q: 34 + 60 * q.v.q, mon: q.v.mon }; }
    return true;
  }
  if (id === 'dev' && p.mode === 3) { pay(S, q.v.fee, `味の相談料（${q.v.name}）`); S.own.taste += Math.max(0, 96 - S.own.taste) * .16 * q.v.q; S.own.cap = Math.max(S.own.cap, S.own.taste + 4); S.flags.devPro = S.m; return true; }
  if (id === 'llmo' && q.v?.tr) for (const k in D.TR.ms.llmo.inc) if (S.pol.ms[k]?.v?.tr) delete S.pol.ms[k];   // 中に入っているものは、二重に払わない
  S.pol.ms[id] = q; return true;
}
export const price4 = (S, id) => id === 'renew' ? R1000(D.LEVELS[Math.min(3, S.shop.level + 1)].per * S.shop.tsubo * .62) : id === 'ticket' || id === 'washer' || id === 'aircon' || id === 'noodle' ? D.EQUIP[id].cost : D.EQUIP[id].cost;
function buy(S, id) {
  const s = S.shop, c = price4(S, id), E = D.EQUIP[id]; if (S.cash < c) return false;
  if (id === 'sign1') { if (s.sign >= 1) return false; s.sign = 1; } else if (id === 'sign2') { if (s.sign >= 2) return false; s.sign = 2; }
  else if (id === 'clean') { s.dirt = Math.max(0, s.dirt - 26); s.eq = Math.max(0, s.eq - 8); }
  else if (id === 'renew') { if (s.level >= 3) return false; s.level++; s.atm = D.LEVELS[s.level].atm; s.dirt = 0; s.eq = Math.max(0, s.eq - 30); if (!s.sign) s.sign = 1; mod(S, 'open', .55, 1, '内装工事で2週間お休み'); mod(S, 'walk', 1.18, 4, '新しくなった店'); }
  else { if (s[id]) return false; s[id] = 1; }
  if (E.hp) hpAdd(S, -E.hp); pay(S, c, E.n); return true;
}
/* 店の名前を変える：看板・のれんを作り直すお金がかかり、しばらくは人にも地図にも忘れられる */
export const NMAX = 14, nameCost = S => R1000((210000 + S.shop.seats * 5000) * [1, 1.35, 2][S.shop.sign]);
export function rename(S, n, free) { n = String(n || '').trim().slice(0, NMAX); const c = free ?? nameCost(S); if (!n || n === nm(S) || S.cash < c || (free == null && S.flags.ren > S.m - 6)) return false; pay(S, c, '看板・のれんのかけかえ'); S.nm = n; S.flags.ren = S.m; mod(S, 'ref', .8, 4, '店の名前が変わって、まだ覚えられていない'); mod(S, 'map', .88, 2, '地図の登録を、新しい名前に直している'); return true; }
export const loanMax = (S, k) => { const h = S.hist.slice(-6), net = h.reduce((a, b) => a + b.oper, 0) / Math.max(1, h.length); if (k === 'family') return S.flags.family ? 0 : 1000000; if (k === 'biz') { const v = Math.floor((2000000 - S.loans.filter(l => l.k === 'biz').reduce((a, l) => a + l.b, 0)) / 1e5) * 1e5; return v >= 2e5 ? v : 0; } return S.m < 6 || S.flags.kouko > S.m - 6 ? 0 : clamp(R1000(net * 22 / 100) * 100, 0, 12000000 - S.loan.b * .3) | 0; };
function borrow(S, k, n) {
  n = Math.min(n, loanMax(S, k)); if (n <= 0) return false;
  if (k === 'family') { S.flags.family = 1; S.loans.push({ k, b: n, p: n, r: 0, n: 60, g: 12, name: '家族から借りたお金' }); }
  else if (k === 'biz') S.loans.push({ k, b: n, p: n, r: .15, n: 36, g: 0, name: 'ビジネスローン（年15%）' });
  else { S.flags.kouko = S.m; S.loans.push({ k, b: n, p: n, r: .029, n: 84, g: 3, name: '追加の借入（公庫）' }); }
  gain(S, n, '借りたお金'); return true;
}
// ── 出来事 ──
function genEvents(S) {
  const out = [], ease = S.m < 18 ? 1 : S.m < 36 ? .7 : .5; if (S.over) return out;   // 店に慣れてくると、小さな出来事は減る（後半はまとめて進めやすい）
  for (const id in EVENTS) { const e = EVENTS[id]; if (e.once && S.done[id] != null || e.x) continue; if (S.done[id] != null && S.m - S.done[id] < (e.cool || 6)) continue;
    let p = e.p(S); if (!e.pri && p < 1) p *= ease; if (p > 0 && rnd(S.seed, S.m, 'ev', id) < p) out.push({ id, w: rnd(S.seed, S.m, 'evw', id) - (e.pri || 0) }); }
  out.sort((a, b) => a.w - b.w); const r = out.slice(0, 2); if (S.cfg.nv) for (const id in EVENTS) { const e = EVENTS[id]; if (e.x && (S.done[id] == null || !e.once && S.m - S.done[id] >= (e.cool || 6)) && !r.some(q => EVENTS[q.id].x) && e.p(S)) r.unshift({ id }); }
  r.forEach(e => { S.done[e.id] = S.m; if (EVENTS[e.id].init) EVENTS[e.id].init(S, e, (...k) => rnd(S.seed, S.m, 'i' + e.id, ...k)); });
  return r;
}
// ── 1か月すすめる ──
export function step(S) {
  if (S.over) return null;
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], d = E.auto ? E.auto(S, e) : E.c(S, e).length - 1; act(S, ['ev', e.id, d], true); }
  const { mk, shop, pol, own, lv, rev } = S, m = S.m, mo = month(m), r = (...k) => rnd(S.seed, m, ...k), t = m / 12, last = S.hist[S.hist.length - 1], Loc = D.LOCS[S.cfg.loc], Menu = D.MENUS[shop.menu], H = D.HOURS[pol.hours];
  const pop = Math.pow(1 + mk.g, t), prefLove = Menu.love[mk.pref] || 1, spend = {}, ch = {};
  // 施策の力がたまる／へる
  if (S.flags.hpNew && S.flags.hpNew.m <= m) { lv.hp = Math.max(lv.hp, S.flags.hpNew.q); S.flags.hpMon = S.flags.hpNew.mon; S.flags.hpTr = S.flags.hpNew.tr || 0; S.flags.hpNew = null; }
  lv.hp = Math.max(0, lv.hp - .35 * (lv.hp > 0 && !S.flags.hpTr ? 1 : 0));
  for (const id of ['meo', 'review', 'seo', 'llmo', 'sns', 'line', 'stamp']) {
    const M = D.MEAS[id], E = eff(S, id), p = E.p;
    if (E.k) lv[id] = Math.min(100, lv[id] + M.grow * 3.2 * E.k * Math.max(.2, 1 - lv[id] / 118));
    else if (p && p.mode && !(M.need && !lv.hp)) {
      const q = qual(S, id), cap = 100 * (.22 + .78 * q), age = m - p.since, k = age < (M.wait || 0) ? .3 : 1;
      lv[id] = lv[id] > cap ? Math.max(cap, lv[id] - M.decay * .5) : Math.min(cap, lv[id] + M.grow * (.35 + .9 * q) * k * Math.max(.12, 1 - lv[id] / cap));
      if (p.mode === 1) own.sk[id] = Math.min(.36, (own.sk[id] || 0) + .011);
    } else lv[id] = Math.max(id === 'meo' ? 6 : 0, lv[id] - M.decay);
  }
  if (pol.mk) own.web = Math.max(own.web, Math.min(.62, own.web + .014));   // 集客の勉強をつづけると、自分でやるときの腕が上がる
  if (pol.ms.dev?.mode === 1) own.taste += Math.max(0, own.cap - own.taste) * .042; else own.taste = Math.max(38, own.taste - .1);   // まわりの店の味も上がっていく
  // 満足度に関わるもの
  const cp = capacity(S), st = S.staff.filter(s => s.start <= m), hpF = own.hp < 40 && pol.od ? 1 - (40 - own.hp) / 40 * .22 : 1, od = Math.min(pol.od, cp.week), ownShare = cp.week ? od / cp.week : 0;
  const sSk = st.length ? st.reduce((a, s) => a + s.skill, 0) / st.length : 40, G = D.GRADES[pol.grade];
  const tasteK = own.taste + G.t + (shop.noodle ? 5 : 0), taste = tasteK * (ownShare * hpF + (1 - ownShare) * (.86 + sSk / 1000)), svcN = own.svc * (ownShare * .6 + (st.length ? 0 : .4)) + (st.length ? sSk * (1 - ownShare * .6) : 0), svc = svcN * hpF;
  // 値段の感じ方
  const p0 = mk.p0 * infl(m, .021) * (Menu.cost / 300) ** .35, fair = p0 * (.73 + .0043 * taste), pr = pol.price / fair, priceF = clamp(Math.pow(1 / pr, .9), .55, 1.25);
  // 新しいお客さん
  const N = nameFx(S), boom = m === 0 ? 1.8 : m === 1 ? 1.4 : m === 2 ? 1.12 : 1, lateF = pol.hours === 'late' ? Loc.late * (.94 + .12 * mk.u) : H.f, openF = cp.days / 26 * mget(S, 'open'), cF = 1 / (1 + .045 * mk.comp), snow = [1, 2].includes(mo) && ['北海道', '青森', '岩手', '秋田', '山形', '新潟', '富山', '石川', '福井', '長野', '福島'].includes(mk.pref) ? .87 : 1;
  const tr = S.cfg.loc === 'road' ? .0041 : .0047, look = (.8 + .1 * shop.level) * [.7, 1, 1.35][shop.sign] * (shop.nobori ? 1.05 : 1), rf = rateF(S), hpB = 1 + lv.hp / 700, all = openF * lateF * prefLove * priceF;
  ch.walk = mk.flow * 26 * tr * look * cF * SEAS[mo - 1] * snow * boom * (.86 + .14 * clamp((rev.avg - 3) / 1)) * all * mget(S, 'walk') * pop * (1 - .64 * S.seen) * N.walk;
  S.seen = clamp(S.seen + (1 - S.seen) * ch.walk / (mk.flow * .9 + 1) - S.seen * (.006 + .022 * mk.u ** 3), 0, 1);
  const W = wordTable(S); ch.map = ch.seo = ch.ai = 0; if (S.flags.stop > m) W.forEach(w => w.vm = 0);   // 登録が止まっている月は、地図に出ない
  const xm = isTr(S, 'meo') ? 1.3 : 1, xs = isTr(S, 'seo') ? 2 : 1, xa = isTr(S, 'llmo') ? 2.4 : 1;   // 写真や説明がそろっていると、同じ順位でも選ばれやすい
  for (const w of W) { w.gm = w.vm * ctr(w.map) * .36 * w.vis * rf * hpB * xm; w.gs = w.seo ? w.vs * ctr(w.seo) * .1 * w.vis * rf * xs : 0; w.ga = w.va * w.ai * .1 * w.vis * rf * xa; ch.map += w.gm; ch.seo += w.gs; ch.ai += w.ga; }
  for (const k of ['map', 'seo', 'ai']) ch[k] *= all * mget(S, k);
  const ad = (id, cost, lim, x = 1) => { const p = pol.ms[id]; if (!p?.mode || (D.MEAS[id].need && !lv.hp)) return 0; const q = qual(S, id), n = p.budget / (cost * infl(m, .03)) * (.5 + .75 * q) * x * hpB, L = mk.Tm * lim; return L * (1 - Math.exp(-n / L)) * clamp(rf, .4, 1.2) * all; };
  ch.search = ad('search', 2300, .004); ch.meta = ad('meta', 1050, .006, m < 3 ? 1.5 : 1); ch.lineads = ad('lineads', 1250, .005, .75 + .4 * Loc.fam); ch.gptads = ad('gptads', 4000 * Math.exp(-.2 * t), .0012 + aiShare(m) * .009);
  if (pol.ms.portal?.mode) ch.portal = mk.Tm * .0016 * [.55, 1, 1.32][pol.ms.portal.plan] * rf * all;
  if (pol.ms.flyer?.mode) { const p = pol.ms.flyer, run = m - p.since, n = Math.min(mk.T * 1.6, p.mode === 1 ? 2600 : p.mode === 2 ? 3200 : 10000); ch.flyer = n * .0027 * Loc.flyer * Math.pow(.88, Math.min(6, run)) * (m < 3 ? 1.6 : 1) * (p.mode === 3 ? .6 + .7 * p.v.q : 1) * all; }
  if (lv.sns > 0 || S.fol > 0) {
    S.fol = S.fol * .988 + (6 + lv.sns * 1.15) * (.7 + .9 * mk.u) * (lv.sns > 0 ? 1 : 0) * (isTr(S, 'sns') ? 2 : 1); ch.sns = S.fol * .024 * clamp(lv.sns / 45, .15, 1.15) * all * N.sns;
    if (lv.sns > 12 && r('buzz') < .012 + .045 * lv.sns / 100) { const b = 120 + 900 * r('buzz2') ** 2.2 * (.5 + lv.sns / 100); ch.buzz = b * all; S.fol += b * 2.2; S.buzzed = m; }
  }
  ch.ref = (S.fans * .03 * sig(((last?.sat || 55) - 62) / 7) + (last?.served || 0) * .006) * all * N.ref * mget(S, 'ref');
  if (S.guest) { ch.event = S.guest; S.guest = 0; }
  const room = clamp(1 - S.fans / (mk.P / (1 + .22 * mk.comp * mget(S, 'rival')) * pop * mk.love), .06, 1), noise = .95 + .1 * r('n');
  let nw = 0; for (const k in ch) { ch[k] *= (k === 'event' ? 1 : (.35 + .65 * room)) * noise; nw += ch[k]; }
  // また来る人
  const freq = 1.28 * Loc.freq * (Menu.freq || 1) * clamp(Math.pow(1 / pr, .55), .7, 1.15) * (1 + .17 * lv.line / 100 + .07 * lv.stamp / 100 * (.7 + .6 * (Loc.conv - .8))) * SEAS[mo - 1] * openF * Math.min(1.08, lateF);
  const back = S.fans * freq * noise, want = nw + back, load = want / Math.max(1, cp.cap), served = want / Math.pow(1 + Math.pow(load, 5), .2), lost = want - served, kr = served / Math.max(1, want);
  // 満足度
  const wait = 9 * Math.max(0, load - .92) + (lost / Math.max(1, want)) * 14, sat = clamp(63 + .52 * (taste - 63) + .17 * (svc - 52) + .07 * (shop.atm - 50) - .13 * shop.dirt - 58 * Math.max(-.12, pr - 1) - wait, 5, 98);
  const conv = (.1 + .52 * sig((sat - 62) / 8.5)) * Loc.conv * (Menu.conv || 1) * (1 + .22 * lv.line / 100), churn = (.055 + .2 * (1 - sig((sat - 55) / 8.5))) * (1 - .17 * lv.line / 100 - .07 * lv.stamp / 100) * mget(S, 'churn') * N.churn;
  S.fans = Math.max(0, S.fans * (1 - churn) + (nw * kr) * conv * room);
  const rn = served * (.005 + .024 * lv.review / 100) * (.8 + .4 * r('rv')), rv = clamp(1 + 4 * sig((sat - 50) / 15) + .1 * lv.review / 100 + (r('rq') - .5) * .3, 1, 5); if (rn > 0) { rev.avg = (rev.avg * (rev.n + 4) + rv * rn) / (rev.n + 4 + rn); rev.n += rn; }
  // お金
  S.food *= 1 + .026 / 12; const extra = 105 + 90 * clamp(svc / 100), sales = Math.round(served * (pol.price + extra)), cust = served;
  const line = [], add = (k, l, n) => { n = Math.round(n); if (n) line.push([k, l, n]); };
  add('food', '材料', served * ((Menu.cost * G.c * (shop.noodle ? .88 : 1)) * S.food + 34)); const cost0 = line[0]?.[2] || 0;
  let lab = 0; for (const s of st) lab += s.type === 's' ? s.wage * 1.155 : s.wage * s.hrs; add('labor', '人件費', lab); add('rent', '家賃', shop.rent); add('util', '電気・ガス・水道', (38000 + shop.seats * 1900 + served * 26) * infl(m, .025)); add('other', 'こまかい経費', 26000 + served * 13 + sales * .013);
  let ms = 0; const sp = (id, n) => { if (n) { spend[id] = Math.round(n); ms += n; } };
  for (const id in pol.ms) { const p = pol.ms[id], M = D.MEAS[id]; let n = M.base || 0; if (M.plans) n = M.plans[p.plan]; else if (M.ad) n = p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0); else if (p.mode === 3) n += p.v.fee; else if (p.mode === 1 && M.selfCost) n += M.selfCost; else if (p.mode === 2 && id === 'flyer') n += 26000; sp(id, n * (M.ad || p.v?.tr ? 1 : infl(m, .015))); }
  if (S.flags.hpMon && lv.hp) sp('hp', S.flags.hpMon); if (S.flags.lease > 0) { sp('lease', 38000); S.flags.lease--; } add('promo', '集客', ms);
  if (pol.acct) add('acct', '税理士', 22000 * infl(m, .02));
  let hireCost = 0; if (pol.hire === 'site') hireCost = 45000; add('hire', '求人広告', hireCost);
  let intr = 0, prin = 0; for (const l of [S.loan, ...S.loans]) { if (l.b <= 0) continue; intr += l.b * l.r / 12; const g = l.t0 ?? (l.t0 = m), k = m - g >= l.g ? Math.min(l.b, l.p / l.n) : 0; l.b -= k; prin += k; } add('intr', '利子', intr);
  const costs = line.reduce((a, b) => a + b[2], 0), oper = sales - costs, live = 200000 * infl(m, .02);
  S.tax.prof += oper; S.tax.sales = (S.tax.sales || 0) + sales; let tax = 0;
  if (mo === 3) { const pf = Math.max(0, S.tax.prof - 1130000 - (m < 96 ? S.open.dep / 8 : 0)); tax += pf * (pf > 9e6 ? .4 : pf > 5e6 ? .33 : pf > 2.5e6 ? .27 : .2); if (m >= 35 && S.tax.sales > 1e7) tax += S.tax.sales * .0364; S.flags.taxLast = tax; S.tax.prof = 0; S.tax.sales = 0; }
  const net = oper - prin - live - tax; S.cash += net;
  // 体力・よごれ・道具
  S.wearLoad = load; const hpp = hpPlan(S); own.hp = clamp(own.hp + hpp.sum + (r('hp') - .5) * 3, 0, 100); shop.dirt = clamp(shop.dirt + .7 + served / 2600 - (load < .8 && st.length ? .7 : 0), 0, 100); shop.eq += 1; if (own.sk) own.svc = Math.min(82, own.svc + .1); S.fame = Math.max(0, S.fame - .03);
  let sick = 0; if (own.hp <= 0 && pol.od) { sick = 1; own.hp = 46; pay(S, 120000, '病院代'); mod(S, 'open', keyHolder(S) ? .85 : .5, 2, '店主が倒れて休み'); S.flags.sick = (S.flags.sick || 0) + 1; S.fans *= .94; }
  // スタッフ
  const mk2 = wageNow(S);
  for (const s of st) { const wr = s.type === 's' ? s.wage / (mk2 * 178) : s.wage / mk2; s.skill = Math.min(s.tal, s.skill + 1.5 * (.7 + .6 * own.mng)); s.mood = clamp(s.mood + (wr - 1) * 55 + (own.mng - .42) * 9 - 13 * Math.max(0, load - .95) - (own.hp < 25 ? 3 : 0) + (64 - s.mood) * .12, 0, 100); }
  const gone = []; for (const s of st) { const pq = (s.mood < 32 ? .22 : s.mood < 48 ? .085 : s.mood < 62 ? .03 : .014) * (s.type === 's' ? .7 : 1) * (mo === 3 && s.type === 'a' ? 2.2 : 1); if (rnd(S.seed, m, 'quit', s.name) < pq) gone.push(s); } S.staff = S.staff.filter(s => !gone.includes(s));
  S.cand = []; if (pol.hire) { const ag = pol.hire === 'agent', wr = (ag ? 1 : pol.offer / mk2), base = pol.hire === 'paper' ? .28 : ag ? .55 : .8, P = base * clamp(1 + (wr - 1) * 7, .08, 1.7) * Math.pow(.965, t) * (.75 + .5 * clamp((rev.avg - 3) / 1.4)); for (let i = 0; i < (pol.hire === 'site' ? 3 : 1); i++) if (r('cd', i) < P * (i ? .5 : 1)) S.cand.push(cand(S, i, ag ? 's' : 'a')); if (S.cand.length) { } }
  // 記録
  const R = { m, y: year(m), mo, ch, nw, back, want, served, lost, sales, line, costs, oper, live, prin, tax, net, cash: S.cash, hp: own.hp, sat, taste, svc, conv, churn, fans: S.fans, rev: { ...rev }, cap: cp, load, W, spend, once: S.once, gone, sick, price: pol.price, fair, staff: S.staff.length, fol: S.fol, lv: { ...lv }, hpp };
  R.oneoff = S.once.reduce((a, b) => a + b[1], 0); S.once = []; S.hist.push(R);
  if (S.cash < 0) { S.red++; if (S.red >= 4) S.over = { why: 'cash', m }; } else S.red = 0;
  S.mods = S.mods.filter(x => x.to > m + 1); S.m++;
  const mn = minNow(S), low = S.staff.filter(s => s.type === 'a' && s.wage < mn); S.cand.forEach(c => { if (c.type === 'a' && c.wage < mn) c.wage = Math.ceil(mn / 10) * 10; }); if (low.length) { low.forEach(s => s.wage = mn); R.mw = [mn, low.length]; } pol.offer = Math.max(pol.offer, Math.ceil(mn / 10) * 10);   // 最低賃金は毎年10月に上がる
  if (!S.over && S.m >= D.MONTHS) S.over = { why: 'end', m };
  S.ev = genEvents(S); return R;
}
function cand(S, i, type) {
  const r = (...k) => rnd(S.seed, S.m, 'cand', type, i, ...k), age = type === 's' ? 24 + Math.floor(r('a') * 26) : r('a') < .55 ? 17 + Math.floor(r('b') * 8) : 26 + Math.floor(r('b') * 38), g = r('g'), sk = type === 's' ? 42 + r('s') * 34 : 16 + r('s') * 42;
  const mw = wageNow(S), wage = type === 's' ? R1000(mw * 178 * (.94 + .2 * r('w') + sk / 700)) : S.pol.offer;
  return { id: 'c' + S.m + '_' + i, name: pick(D.PNAME, r('n1')) + ' ' + pick(D.GNAME, r('n2')), age, face: Math.floor(g * 8), type, wage, hrs: type === 's' ? 195 : [55, 80, 105][Math.floor(r('h') * 3)], skill: sk, tal: Math.min(96, sk + 18 + r('t') * 34), web: clamp((age < 30 ? .32 : .16) + r('w2') * .42), fee: type === 's' ? R1000(wage * 12 * .3) : 0, say: Math.floor(r('say') * 8) };
}
// お客さんが1人も来なくても、毎月出ていくお金
export const fixedCost = (S) => { const st = S.staff.reduce((a, s) => a + (s.type === 's' ? s.wage * 1.155 : s.wage * s.hrs), 0); return S.shop.rent + 38000 + S.shop.seats * 1900 + 26000 + st + 200000 + [S.loan, ...S.loans].reduce((a, l) => a + l.b * l.r / 12 + (l.b > 0 && S.m - (l.t0 ?? S.m) >= l.g ? l.p / l.n : 0), 0); };
// あと何か月もつか（この店、あとNか月でつぶれます）
export function runway(S) { if (S.over) return 0; if (S.cash < 0) return Math.max(0, 4 - S.red); const h = S.hist.slice(-3); if (!h.length) return null; const n = h.reduce((a, b) => a + b.net + b.tax * .9, 0) / h.length; return n >= 0 ? Infinity : Math.floor(S.cash / -n) + 4; }
export function replay(cfg, city, pref, log, upto = D.MONTHS) { const S = newGame(cfg, city, pref); let i = 0; while (!S.over && S.m < upto) { while (i < log.length && log[i][0] <= S.m) { act(S, log[i][1]); i++; } step(S); } return S; }
export const yearSales = S => { const h = S.hist.slice(-12); return h.reduce((a, b) => a + b.sales, 0) * (h.length ? 12 / h.length : 0); };

// 来年3月に来る税金の見こみ（いまのペースのまま行った場合）
export function taxForecast(S) {
  const mo = month(S.m), left = (15 - mo) % 12 + 1, h = S.hist.slice(-3), av = k => h.length ? h.reduce((a, b) => a + b[k], 0) / h.length : 0, endM = S.m + left - 1;
  const pf = Math.max(0, S.tax.prof + av('oper') * left - 1130000 - (endM < 96 ? S.open.dep / 8 : 0)), sl = (S.tax.sales || 0) + av('sales') * left;
  return { left: left - 1, inc: pf * (pf > 9e6 ? .4 : pf > 5e6 ? .33 : pf > 2.5e6 ? .27 : .2), cons: endM >= 35 && sl > 1e7 ? sl * .0364 : 0 };
}
// いま気をつけること（大事な順）
export function advise(S) {
  const l = S.hist[S.hist.length - 1], o = [], P = S.pol, t = taxForecast(S), man = n => Math.round(n / 1e4).toLocaleString('ja-JP') + '万円';
  if (S.cash < 0) o.push(['bad', `残高がマイナス。あと${Math.max(1, 4 - S.red)}か月のうちに0円より上へもどさないと、倒産です。`, 'money']);
  if (S.own.hp < 30 && P.od) o.push(['bad', `体力が残り${Math.round(S.own.hp)}。0になると倒れて、店を2週間休みます。`, 'staff']);
  if (l) {
    if (l.lost > l.want * .05) o.push(['warn', `先月、${Math.round(l.lost)}人が入れずに帰りました。足りないのは${l.cap.by === 'labor' ? '人手' : '席'}です。`, l.cap.by === 'labor' ? 'staff' : 'shop']);
    if (S.cand.length) o.push(['good', `バイトの応募が${S.cand.length}人来ています。`, 'staff']);
    if (t.inc + t.cons > 2e5 && t.left <= 5) o.push([S.cash < (t.inc + t.cons) * 1.4 ? 'bad' : 'warn', `${t.left ? t.left + 'か月後' : '今月末'}に、税金が約${man(t.inc + t.cons)}かかる見こみです。`, 'money']);
    if (l.nw < 260) o.push(['warn', `新しいお客さんは先月${Math.round(l.nw)}人だけ。店があることを、まだ知られていません。`, 'promo']);
    if (l.sat < 60) { const f = [['値段が、味のわりに高い', (l.price / l.fair - 1) * 58], ['味がまだ弱い', (66 - l.taste) * .52], ['接客が追いついていない', (55 - l.svc) * .17], ['店がよごれている', S.shop.dirt * .13], ['待ち時間が長い', Math.max(0, l.load - .92) * 9 + l.lost / l.want * 14]].sort((a, b) => b[1] - a[1])[0]; o.push(['warn', `もう一度来る人が少なめ。いちばんの理由は「${f[0]}」。`, 'shop']); }
    const s = S.staff.find(s => s.mood < 45); if (s) o.push(['warn', `${s.name}さんの元気がありません。やめてしまうかもしれません。`, 'staff']);
    if (S.staff.length && l.load < .42) o.push(['warn', 'お客さんの数に対して、人手が多すぎます。', 'staff']);
  } else o.push(['good', '開店の月です。まず、店を知ってもらうことから。', 'promo']);
  if (S.shop.dirt > 34) o.push(['warn', '油よごれが目立ってきました。', 'shop']);
  if (!Object.keys(P.ms).length && S.m > 0) o.push(['warn', '集客を、まだ何もしていません。', 'promo']);
  return o.slice(0, 4);
}
// 場所の見立て：ふつうに頑張った店が、2年目に毎月いくら残せそうか
export function outlook(cfg, city, pref) {
  const S = newGame({ ...cfg, seed: 77 }, city, pref); S.cash = 1e9; for (const k of ['review', 'meo', 'line', 'dev']) act(S, ['ms', k, { mode: 1 }], true);
  for (let i = 0; i < 2; i++) S.staff.push({ id: 'q' + i, name: 'q', type: 'a', wage: S.pol.offer, hrs: 60, skill: 50, tal: 55, web: .3, mood: 90, start: 0 });
  let n = 0, c = 0, sv = 0; while (S.m < 24) { S.own.hp = 80; S.staff.forEach(z => z.mood = 90); S.ev = []; const l = S.hist[S.hist.length - 1]; if (l && S.m % 6 === 0) S.pol.price = Math.round(l.fair / 10) * 10; const R = step(S); if (R.m > 9) { n += R.net + R.tax; sv += R.served; c++; } }
  n /= c; const v = n - S.open.rent * .5 - S.open.sum * .01; return { net: n, served: sv / c / 26, star: v > 450000 ? 1 : v > 200000 ? 2 : v > -80000 ? 3 : v > -280000 ? 4 : 5 };
}
