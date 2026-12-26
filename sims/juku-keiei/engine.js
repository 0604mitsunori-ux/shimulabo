// 学習塾経営ゲームの計算。画面には触らない（Nodeでも動く）。運は「種＋月＋名前」から作るので、判断を変えても運の並びはずれない。
// いちばんの芯：生徒は1人ずつ持つ（S.st）。毎年4月に学年が1つ上がり、3月に、いちばん大事にしてきた中3が、いっせいにいなくなる。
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
export const R1000 = n => Math.round(n / 1000) * 1000, R1E4 = n => Math.round(n / 1e4) * 1e4, R100 = n => Math.round(n / 100) * 100, R10 = n => Math.round(n / 10) * 10;
export const month = m => (m + D.START.mo - 1) % 12 + 1, year = m => D.START.y + Math.floor((m + D.START.mo - 1) / 12), nendo = m => D.START.y + Math.floor(m / 12);
export const infl = (m, r) => Math.pow(1 + r, m / 12);
export const aiShare = m => .03 + .022 * m / 12;                                      // 塾を探すときにAIに聞く親の割合（設定）
export const shortOf = n => n.replace(/^(.+?)市(.+区)$/, '$2').replace(/(.{2,})(市|区|町|村)$/, '$1');
export const KOMA0 = 3200, FEE0 = 26467, WK = 4, SHO = 1500, LIVE = 200000;            // 中学生・1対2の1コマの基準（設定）、全国の中学生の月謝（47市の平均）、1か月の授業の回数、月の諸費、家の暮らし（設定）
export const FAREWELL = .0065;                                                         // だれのせいでもないお別れ（1か月に、100人のうち0.65人。設定）
export const PUP = .015;                                                              // まわりの値段の上がり方（年）

/* 街のデータ（国の統計）→ 場所ごとの、通える子ども・まわりの塾・家賃・月謝 */
export function market(c, pref, locId) {
  const L = D.LOCS[locId], [code, name, kana, pop, pop0, day, old, inc, area, lc, lh, est, juku, big, feeC, , feesrc, a0, a5, a10, a15] = c, s = c.slice(21, 27), cc = c.slice(27, 30), pub = c[30], dai = c[35], uni = c[36];
  const d = day / Math.max(30, area), u = clamp((Math.log10(d + .02) + .5) / 3.1), N = .6 * pop + .4 * day, per = juku / Math.max(200, N) * 1000;   // 全国は人口1,000人に0.43か所（2021年の調査。1人の塾も入る）
  const T = Math.min(N * .92, 3300 * Math.sqrt(d) + 9000 * Math.pow(1 - u, 1.2)) * L.T * (L.park ? 1 + .25 * (1 - u) : 1), sh = Math.min(.95, T / Math.max(300, pop));
  const nT = juku ? Math.max(T > 4000 ? 1 : 0, T / 1000 * .43 * Math.pow(Math.max(.04, per) / .43, .85) * L.conc) : 0, nR = Math.min(13, Math.round(nT <= 5 ? nT : 5 + (nT - 5) * .42)), oth = Math.max(0, Math.round(nT - nR));
  // 子どもの数：いま（2026年度）の学年の人数が、そのまま上がっていく。まだ小学生になっていない子は、0〜4歳の人数から
  const k1 = a0 / 5, hs = a15 / 5, cE = (a5 + a10) / 10 * 1.25, cJ = a10 / 5 * 1.2, C = [...[.93, .95, .97, .99, 1.01, 1.03].map(x => x * k1), (s[0] + k1) / 2, ...s.map(x => Math.min(x, cE)), ...cc.map(x => Math.min(x, cJ)), hs, hs, hs].map(x => x * sh);
  const base = L.rent[0] === 'c' ? lc : lh, tsubo = L.rent[1] ? Math.max(3000, 84 * Math.pow(base, .42) * L.rent[1]) : 0, kc = clamp(Math.pow((feeC || FEE0) / FEE0, .6), .8, 1.2), rel = dai / Math.max(300, pop) * 1000 / 23;
  const mk = { code, name, kana, loc: locId, short: shortOf(name), pref: pref[0], d, u, T, sh, C, kx: { e: clamp(pref[5] / 47, .55, 1.3), j: clamp(pref[6] / 64, .6, 1.2), h: clamp((pref[6] / 64 + 1) / 2, .7, 1.1) }, nR, oth, nT, per, juku, big: juku ? big / juku : .15, pri: cc[2] ? clamp(1 - pub / cc[2]) : 0, dai, uni, rel,
    sup: L.hire * (.34 + .66 * Math.pow(Math.min(2.4, rel), .6)) * (uni ? 1.06 : .92), tsubo: Math.round(tsubo / 10) * 10, mw: pref[1], hw: R10(pref[4] * 1.07), wage: pref[1] / 1180, nenshu: pref[3], kc, fee: Math.round(KOMA0 * kc / 50) * 50, feeC, feesrc, a0, a10, f35: c[37], est, pop, day, old, inc, area, rich: inc / 350, nchu: c[33], nsho: c[32], nko: c[34], exam: pref[10], result: pref[11], g: Math.pow(pop / Math.max(1, pop0), .2) - 1 };
  mk.Q0 = { e: 0, j: 0, h: 0 }; for (let i = 0; i < 12; i++) { const q = seekers(mk, i); for (const b of V.BAND) mk.Q0[b] += q[b] / 12; } return mk;
}
/* 通える範囲に住んでいる、その学年の子の人数（年度がかわると、学年が1つ上がる） */
export const kidsAt = (mk, m, gr) => mk.C[clamp(gr + 9 - Math.floor(m / 12), 0, 18)];
/* 1か月に塾をさがす子。1年に、その学年の何割がさがすか × 月の波（どちらも、通塾率と始める学年の調査をもとにした設定） */
const RATE = [.16, .15, .15, .21, .18, .30, .12, .13, .08];
const SEA = { e: [.7, 1.4, 1.7, 1.5, .8, .8, 1.3, .9, .9, .7, .6, .7], 3: [.5, .8, 1.2, 1.9, 1.2, 1.1, 1.4, .8, 1, .7, .7, .7], 4: [.8, 1.1, 1.2, 1.1, .8, 1, 1.4, .9, 1.1, .8, .8, 1], 5: [.1, 0, 0, 1.2, 1.1, 1.5, 2.6, 1.2, 1.9, 1, .9, .5], h: [.7, .9, 1.1, 1.6, 1.2, 1.1, 1.3, .8, 1.1, .8, .7, .7] };
export function seekers(mk, m) { const mo = month(m), o = { e: 0, j: 0, h: 0, w: [] }; for (let g = 0; g < 9; g++) { const b = D.GR[g].b, n = kidsAt(mk, m, g) * RATE[g] * mk.kx[b] * (SEA[b] || SEA[g])[mo - 1] / 12; o.w.push(n); o[b] += n; } return o; }

/* 教室を開くのにかかるお金 */
export function opening(mk, o) {
  const z = D.SIZES[o.size], l = D.LEVELS[o.level], L = D.LOCS[o.loc], K = D.KANBAN[o.kan || 'own'], rent = R1000(mk.tsubo * z.tsubo), old = o.loc === 'old', home = o.loc === 'home', e = L.eq ?? 1;
  const it = []; if (K.fee) it.push(['看板を借りるお金（加盟金）', K.fee]); if (!home) it.push(['保証金（家賃の6か月分）', rent * 6]); if (old) it.push(['机と黒板をゆずってもらうお金', L.buy]);
  it.push(['内装の工事', R1E4(l.per * (home ? 9 : z.tsubo) * L.tf)], [`机といす、仕切り ${z.desk}台`, R1E4(z.desk * 34000 * l.eq * e)], ['コピー機・電話・パソコン・本棚', R1E4(330000 + z.tsubo * 8000)], ['はじめの教材', R1E4(120000 + z.desk * 6000)], ['看板・チラシ・開校の案内', home ? 160000 : 320000]);
  if (o.loc === 'road') it.push(['駐車場の線と、自転車おき場', 500000]);
  return { rent, items: it, sum: it.reduce((a, b) => a + b[1], 0), dep: it.filter(x => /内装|机|コピー/.test(x[0])).reduce((a, b) => a + b[1], 0) };
}
export const MATE = { none: { n: 'ひとりで始める', d: '授業も、電話も、そうじも、全部自分。給料の心配がない。' }, uni: { n: '大学生の先生を1人つれて', d: '知り合いの大学生が、手伝ってくれる。週に6コマ。' }, sei: { n: '塾で長く教えてきた先生と2人で', d: '数学がとても強い。週に17コマ。月給がかかる。' } };
export function newGame(o, city, pref) {
  const mk = market(city, pref, o.loc), w = D.WHO[o.who], op = opening(mk, o), z = D.SIZES[o.size], L = D.LOCS[o.loc], B = D.BYE[o.bye], K = D.KANBAN[o.kan || 'own'], r = (...k) => rnd(o.seed, ...k);
  const S = { v: 1, seed: o.seed, m: 0, cfg: { ...o }, mk, open: op,
    cash: w.own + o.loan - op.sum, loan: { b: o.loan, p: o.loan, r: .028, n: 84, g: 6, name: '開校のときの借入（7年）' }, loans: [], leases: [],
    shop: { desk: z.desk, max: L.solo ? 8 : z.max, tsubo: z.tsubo, level: o.level, atm: D.LEVELS[o.level].atm + (o.loc === 'old' ? 2 : 0), sign: o.level ? 1 : 0, dirt: o.level ? 3 : 10, wear: o.loc === 'old' ? 46 : o.level ? 0 : 30, rent: op.rent, gear: {} },
    pol: { week: 6, hours: 'std', style: 'two', fee: mk.fee, nyu: 1, me: 2, koshu: 1, shibo: 1, prep: 1, shift: 1, men: 1, tel: 1, aim: 'all', open: { e: 1, j: 1 }, wait: 1, por: 0, meet: 0, soc: 0, acct: 1, corp: 0, hire: { uni: 'off', vet: 'off', sei: 'off' }, w: {}, ms: {}, st: {}, menu: { chu: 1, ko: 1, hiru: 1, eiken: 1, prog: 1, teiki: 0 }, words: ['near', 'city', 'rec'] },
    own: { id: 'me', me: 1, hp: w.hp, skill: w.skill, talk: w.talk, web: w.web, mng: w.mng, sk: {}, u: {} }, fame: (w.fame || 0) + (K.know ? .06 : 0), proj: [], wr: 50, boss: { rel: B.rel },
    st: [], grad: [], acc: { e: .2, j: .45, h: .2 }, side: { hiru: 0, prog: 0 }, res: [], cert: 0, wl: 0, kid: 1, staff: [], cand: [], deshi: [], lv: { meo: K.know ? 18 : 5, review: 0, hp: K.know ? 40 : 0, seo: K.know ? 14 : 0, llmo: 0, sns: 0, line: 0, tayori: 0, shokai: 0, setsu: 0 }, fol: 0, rev: { n: 0, avg: 4.2 }, kan: 0, orph: 0,
    mods: [], ev: [], done: {}, once: [], hist: [], red: 0, over: null, log: [], food: 1, tax: { prof: 0, sales: 0, ys: [] }, sid: 1, flags: {}, news: [], aiS: aiShare(0) };
  if (o.kan === 'fc') { S.flags.hpMon = 0; S.nm = `${K.name} ${mk.short}校`; }
  for (const k in D.ROLES) S.pol.w[k] = wageNow(S, k);
  S.rv = V.genRivals(S);
  for (let i = 0; i < B.n0; i++) newKid(S, i % 4 === 3 ? 'e' : 'j', 'koe', 'k' + i);
  if (o.mate === 'uni' && !L.solo) { const s = hireStart(S, 'uni', { yr: 2, skill: 52, k: 6 }); s.mood = 82; } if (o.mate === 'sei' && !L.solo) { const s = hireStart(S, 'sei', { age: 31, yrs: 8, skill: 64 + 8 * r('ms'), tal: 86 }); s.mood = 80; s.ind = 14; }
  S.ev = genEvents(S); return S;
}
function hireStart(S, role, o) { const s = cand(S, role, 0, 'start', o); s.start = 0; s.cond = null; S.staff.push(s); return s; }

/* ── 生徒 ── */
const GW = { e: [0, 1, 2], j: [3, 4, 5], h: [6, 7, 8] };
export const wkOf = (s, mo) => Math.max(1, D.GR[s.gr].w + (s.kd || 0) + (s.gr === 5 && (mo >= 9 || mo <= 2) ? 1 : 0));   // 週のコマ数。中3は9月から1つふえる
/* いちばん使われていない番号。同じなら、出た目 n から順に */
const least = (L, n, use) => { let b = n % L, c = 1e9; for (let i = 0; i < L && c > 0; i++) { const k = (n + i) % L, u = use(k); if (u < c) { c = u; b = k; } } return b; };
const ageG = g => g < 3 ? 0 : g < 6 ? 1 : 2;
const freeName = (S, sx, u) => { const N = sx === 'f' ? D.KF : D.KM; return N[least(N.length, Math.floor(u * N.length), k => S.st.reduce((a, s) => a + (s.n === N[k] ? 1 : 0), 0))]; };
const freeFace = (S, s, u) => { const L = S.st.filter(x => x.g === s.g && !x.sp && ageG(x.gr) === ageG(s.gr)); return least(12, Math.floor(u * 6), k => L.reduce((a, x) => a + (x.face % 6 === k % 6 ? 10 : 0) + (x.face === k ? 5 : 0), k > 5 ? 1 : 0)); };
export function newKid(S, b, src, key, o = {}) {
  const id = S.kid++, r = (...k) => rnd(S.seed, S.m, 'kid', key, ...k), sk = seekers(S.mk, S.m).w, aw = aimW(S), G = GW[b], W = G.map(g => Math.max(1e-6, sk[g] * aw[g])); let x = r('g') * W.reduce((a, c) => a + c, 0), gr = G[2]; for (let i = 0; i < 3; i++) if ((x -= W[i]) <= 0) { gr = G[i]; break; }
  const sx = r('sx') < .5 ? 'f' : 'm', lv = clamp(49 + 7.5 * (r('l1') + r('l2') + r('l3') - 1.5) * 1.5 + (src === 'seo' || src === 'ai' ? 1 : 0) + (S.fame - .1) * 5, 31, 69);
  const s = { i: id, n: freeName(S, sx, r('n')), g: sx, gr, lv, v0: lv, mot: clamp(.28 + .5 * r('m') + (gr === 5 ? .12 : 0), .15, .95), sat: 60, k: 2, kd: r('kd') < .22 ? -1 : r('kd') > .84 ? 1 : 0, m0: S.m, src, z: 0, th: Math.max(.05, -Math.log(1 - r('th') * .999)), t: null, face: 0, ...o };
  if (src === 'ref' && S.st.length) { const f = S.st[Math.floor(r('fr') * S.st.length)]; s.fr = f.i; if (Math.abs(f.gr - s.gr) < 2 && G.includes(f.gr) && !(f.gr === 5 && month(S.m) <= 3)) s.gr = f.gr; }
  if (b === 'e' && s.gr >= 1 && can(S, 'chu') && S.pol.menu.chu && r('chu') < .24 + .5 * clamp(S.mk.pri * 1.6)) s.chu = 1;
  if (o.face == null) s.face = freeFace(S, s, r('fc')); s.k = wkOf(s, month(S.m)); S.st.push(s); return s;
}
export const byKid = (S, i) => S.st.find(s => s.i === i), akari = S => S.st.find(s => s.sp === 'akari'), nG = S => { const a = Array(9).fill(0); for (const s of S.st) a[s.gr]++; return a; };
export const aimW = S => { const w = D.AIM[S.pol.aim].w; return [w[0], w[0], w[0], w[1], w[1], w[2], w[3], w[3], w[3]]; };
export const teach = (S, b) => b === 'h' ? can(S, 'ko') && S.pol.menu.ko !== 0 : !!S.pol.open[b];
export const riskOf = s => s.sp === 'akari' ? 0 : clamp(s.z / s.th);
/* やめそうな子に、気づけるか。親へのLINEの報告と、面談の勉強をすると、早く気づける */
export const signK = (S, s) => { const k = riskOf(s), see = .9 - .16 * S.lv.line / 100 - (S.own.u.mendan ? .12 : 0) - .04 * S.pol.men; return k > .93 ? 2 : k > see ? 1 : 0; };
/* 志望校。偏差値のめやすで、学校の名前は出さない */
export const GOAL = [[66, '県でいちばんの高校'], [61, '上から2ばんめの高校'], [56, '進学校'], [51, '制服のかわいい、中くらいの高校'], [46, '家から近い高校'], [41, '部活のさかんな高校'], [0, '少人数で教えてくれる高校']];
export const goalN = v => GOAL.find(g => v >= g[0])[1];
export const passP = s => sig((s.lv - (s.goal ?? s.lv) + 1.2) / 2.4), hantei = p => p >= .8 ? 'A' : p >= .6 ? 'B' : p >= .4 ? 'C' : p >= .2 ? 'D' : 'E';

/* ── 部品 ── */
export const seiPay = y => y < 1 ? 222000 : y < 5 ? 230000 + 7000 * y : y < 12 ? 266000 + 7500 * (y - 5) : Math.min(372000, 322000 + 5000 * (y - 12));   // 教室ではたらく先生の月給（賃金構造基本統計調査より低めの設定）
export const wageNow = (S, k, y) => k === 'sei' ? R1000(seiPay(y ?? 5) * (1 + .7 * (S.mk.wage - 1)) * Math.pow(1.026, S.m / 12) * (S.wup || 1)) : R10(S.mk.hw * (k === 'vet' ? 1.25 : 1) * Math.pow(1.034, S.m / 12) * (S.wup || 1));
export const pay = (S, n, label) => { S.cash -= n; S.once.push([label, -n]); }, gain = (S, n, label) => { S.cash += n; S.once.push([label, n]); };
export const mod = (S, k, v, mon, why) => S.mods.push({ k, v, to: S.m + mon, why });
export const mget = (S, k) => S.mods.reduce((a, b) => b.k === k && S.m < b.to ? a * b.v : a, 1);
export const msum = (S, k) => S.mods.reduce((a, b) => b.k === k && S.m < b.to ? a + b.v : a, 0);
export const hpAdd = (S, n) => { S.own.hp = clamp(S.own.hp + n, 0, 100); };
export const crew = (S, k) => S.staff.filter(s => s.start <= S.m && (!k || s.role === k));
export const byId = (S, id) => id === 'me' ? S.own : S.staff.find(s => s.id === id);
export const kidsOf = (S, id) => S.st.filter(s => s.t === id);
export const topOf = S => crew(S).filter(s => s.role !== 'uni').sort((a, b) => kidsOf(S, b.id).length - kidsOf(S, a.id).length || b.skill - a.skill)[0];
/* まわりとくらべた値段（1＝まわりと同じ）。教え方の値段のちがいは、入れない */
export const feeAvg = S => S.mk.fee * infl(S.m, PUP), priceR = S => S.pol.fee / feeAvg(S);
export const komaPrice = (S, gr) => S.pol.fee * D.GR[gr].k * D.STYLE[S.pol.style].p;
export const monthFee = (S, gr, k) => Math.round(komaPrice(S, gr) * k * WK / 100) * 100;
/* トリニアス（実在の会社・PR）。どの塾でも、いつでもたのめる。効きめはこのゲームの設定 */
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
export const skillOf = (S, id) => clamp(S.own.web + (S.own.sk[id] || 0) + (id === 'setsu' || id === 'shokai' || id === 'tayori' || id === 'line' ? (S.own.talk - 45) / 70 : 0), 0, .8);
export const webBest = S => crew(S).sort((a, b) => b.web - a.web)[0];
export function qual(S, id) { const p = S.pol.ms[id]; if (!p?.mode) return 0; if (p.mode === 1) return skillOf(S, id); if (p.mode === 2) { const b = webBest(S); return b ? b.web : 0; } return p.v.q; }
/* 塾をくらべるサイトでの強さ */
export const porMe = S => { const { pol, rev, shop, lv } = S; return D.YOYAKU[pol.por].w * (V.starW(rev.avg) * (rev.n < 3 ? .85 : 1)) * (.8 + .06 * shop.level + .12 * clamp(lv.hp / 60) + .12 * S.fame) * priceF(S) * mget(S, 'por'); };
export const priceF = S => { const Y = D.STYLE[S.pol.style]; return Math.pow(clamp(priceR(S) * Y.p / VAL[S.pol.style], .3, 3), -1.15); };
const VAL = { one: 1.3, two: 1, klass: .86, jiri: .72 }, SB = { one: [1, .9, 1.2], two: [1, 1, 1], klass: [.72, .78, .3], jiri: [.7, .9, 1.4] };   // 教え方の「ねうち」と、小・中・高の来やすさ（設定）
export const can = (S, k) => { const M = D.MENU[k]; return M ? !!((!M.need || S.own.u[M.need]) && (!M.gear || S.shop.gear[M.gear])) : k === 'jishu' ? !!S.shop.gear.jishu : true; };
export const words = S => Object.keys(D.WORDS).filter(k => { const w = D.WORDS[k], n = w.need; return (!n || can(S, n) && (!D.MENU[n] || S.pol.menu[n])) && (k !== 'kobe' || S.pol.style === 'two' || S.pol.style === 'one') && (k !== 'koko' || S.pol.open.j); });
export const wordName = (S, k) => D.WORDS[k].n.replace('{街}', townWord(S.mk.name));
/* 塾の名前の力 */
const NM0 = { pt: {}, seo: 0, ai: 0, ref: 1, churn: 1, walk: 1, g: 0, z: 0, stf: 0, ad: 0 };
export const nm = S => S.nm ?? S.cfg.name, NMAX = 16, nameCost = S => R1000(170000 * [1, 1.3, 1.9][S.shop.sign]);
export const nameFx = S => { if (!S.cfg.nv) return NM0; let N = nameOf(nm(S), S.mk); if (S.flags.nfix === nm(S) && N.ad) N = nameOf(N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join(' '), S.mk); return N; };
export function nameRank(mk, name) {
  const N = nameOf(name, mk), n = Math.max(3, Math.min(20, mk.nR + 1)), base = V.mapPt(35, 8, 4.3, 5, 1), sp = i => 60 - 30 * Math.pow(i / Math.max(1, n - 1), .72) * (1 + .02 * n), at = p => { let r = 1; for (let i = 0; i < n - 1; i++) if (sp(i) + 3 > base + p) r++; return r; };
  return { N, r: ['city', 'near', 'rec', 'kobe'].map(k => ({ k, n, a: at(0), b: at(N.pt[k] || 0) })) };
}
export function rename(S, n, free) { n = String(n || '').trim().slice(0, NMAX); const c = free ?? nameCost(S); if (S.cfg.kan === 'fc' || !n || n === nm(S) || nameOf(n, S.mk).ng.length || S.cash < c || (free == null && S.flags.ren > S.m - 6)) return false; pay(S, c, '看板のかけかえと、名前を変える手つづき'); S.nm = n; S.flags.ren = S.m; mod(S, 'ref', .84, 4, '塾の名前が変わって、まだ覚えられていない'); return true; }

/* AIは、教室の外に書かれたことを手がかりにする。塾では、くらべるサイトとまとめ記事がよく見られている */
export const aiTop = (S, ta) => Math.min(.94, .44 + [0, .13, .22][S.pol.por] + .12 * clamp(S.lv.hp / 60) + .06 * clamp(S.fame) + .04 * clamp(S.rev.n / 40) + (ta ? .12 : 0));
/* ねらう言葉ごとの順位 */
export function wordTable(S) {
  const { mk, lv, rev, pol } = S, ai = aiShare(S.m), pen = S.flags.pen > S.m ? 24 : 0, sg = [], N = nameFx(S), tm = isTr(S, 'meo'), ts = isTr(S, 'seo'), ta = isTr(S, 'llmo'), stop = S.flags.stop > S.m, Q = mk.Q0, H = V.shares(ai);
  for (const k of words(S)) {
    const w = D.WORDS[k], f = pol.words.includes(k), au = S.fame * 10, low = k === 'yasui' ? clamp((1 - priceR(S) * D.STYLE[pol.style].p) * 60, -14, 12) : 0;
    const me = { map: V.mapPt(lv.meo * (f || tm ? 1 : .74), rev.n, rev.avg, 5, f, pen) + (N.pt[k] || 0) + (tm ? lv.meo * .05 : 0) + low - (stop ? 90 : 0), seo: lv.hp ? V.seoPt(lv.seo * (f || ts ? 1 : .52), rev.n, lv.hp, f, au) + N.seo : null, xm: stop ? 0 : tm ? 1.3 : 1, xs: ts ? 1.6 : 1, xa: ta ? 1.5 : 1, ai: N.ai + V.aiPt(lv.llmo * (f || ta ? 1 : .52), rev.n, rev.avg, lv.hp, f, au, [0, 6, 10][pol.por]) };
    const L = V.rankings(S, k, me), pk = k === 'chu' ? clamp(.3 + mk.pri * 5, .2, 3) : 1, n = w.v * mk.T / 1000 * .05 * pk, rk = A => A.findIndex(x => x.me) + 1, ga = L.A.find(x => x.me), tp = aiTop(S, ta) / .95, ms = k === 'near' ? .9 : k === 'city' ? .4 : .24;
    sg.push({ k, f, pk, name: wordName(S, k), n: L.M.length + mk.oth, map: rk(L.M), seo: me.seo == null ? 0 : rk(L.G), ai: ga.p * tp, aiR: rk(L.A), L, vm: n * ms * (1 - ai * .4), vs: n * (1 - ms) * (1 - ai * .7), va: n * ai * .78 * (w.ai || 1), m0: N.pt[k] ? L.M.filter(x => !x.me && x.s >= me.map - N.pt[k]).length + 1 : 0 });
  }
  return sg;
}

/* ── 教えられる量 ── 1週間のコマで数える */
const KG = [.5, .55, .8, .75, .85, 1.9, .8, .9, 1.5];                                  // 講習のコマ数の、学年のちがい（中1〜2をめやすに）
export const koshuK = (S, s, mo) => (mo === 3 && (s.gr === 5 || s.gr === 8)) ? 0 : (D.KOMA[mo] || 0) * KG[s.gr] * D.KOSHU[S.pol.koshu].k * (s.mot < .3 ? .7 : 1);
/* 先生ひとりが、1週間に入れるコマ。大学生は、テストの月と帰省の月に、へる */
export const AV = { uni: [.8, .6, .85, 1, 1, 1, .75, .7, .95, 1, 1, .95], vet: [1, 1, 1, 1, 1, 1, .97, .88, 1, 1, 1, .97], sei: [1, 1, 1, 1, 1, 1, 1, 1.12, 1, 1, 1, 1.05] };
export const tkOf = (S, s, mo) => s.k * (1 - (1 - AV[s.role][mo - 1]) * (S.pol.shift ? 1 : .55)) * (D.KOMA[mo] ? D.KSUP[s.role] : 1) * (s.role === 'uni' && ((s.yr === 3 && (mo >= 10 || mo <= 3)) || (s.yr === 4 && mo <= 6 && mo >= 4)) ? .62 : 1) * (.86 + .14 * Math.min(1, s.mood / 60)) * mget(S, 'crewd') * (S.flags['off_' + s.id] > S.m ? 0 : 1);
const KLP = 2.4;   // 国の調査では、クラスの塾の月謝は個別より安く、授業の時間は長い。1人ぶんの月謝で、1対2の2倍より長く教える（設定）
export function capacity(S, mo = month(S.m)) {
  const { shop, pol, own } = S, H = D.HOURS[pol.hours], Y = D.STYLE[pol.style], km = D.KOMA[mo] ? 1 : 0, gc = Array(9).fill(0), gk = Array(9).fill(0); let k = 0, ks = 0;
  for (const s of S.st) { const w = wkOf(s, mo); k += w; ks += koshuK(S, s, mo) / 4.3; gc[s.gr]++; gk[s.gr] += w; }
  const tot = k + ks, need = Y.kl ? gc.reduce((a, n, g) => a + (n ? Math.ceil(n / Y.kl) * gk[g] / n * KLP : 0), 0) + ks / Y.r : tot / Y.r, hpF = own.hp < 40 ? 1 - (40 - own.hp) / 40 * .3 : 1, ownC = D.MEKOMA[pol.me].k * (km ? 1.5 : 1) * hpF * mget(S, 'own'), per = crew(S).map(s => ({ id: s.id, c: tkOf(S, s, mo) })), stC = per.reduce((a, x) => a + x.c, 0), cover = own.hp > 18 && mget(S, 'own') > .6 ? clamp(need - ownC - stC, 0, km ? 8 : 6) : 0, sup = ownC + stC + cover;
  const slot = Math.max(0, shop.desk - (shop.brk || 0)) * H.slot * pol.week * Y.fill * (km ? 1.8 : 1) * (shop.gear.ai && pol.style === 'jiri' ? 1.05 : 1);
  return { k, ks, tot, need, ownC, cover, per, stC, sup, slot, full: tot / Math.max(1, slot), ratio: need / Math.max(.01, sup), short: need > 0 ? clamp(1 - sup / need) : 0, km, hpF, gc, r: tot / Math.max(.01, need), more: Math.max(0, sup * Y.r - tot) };
}
/* 体力の見こみ */
export function hpPlan(S, mo = month(S.m)) {
  const { pol, own } = S, cp = capacity(S, mo), it = [], n = S.st.length, sf = crew(S).length, r1 = x => Math.round(x * 10) / 10, ownU = Math.min(cp.ownC, cp.need), boss = S.staff.some(s => s.boss);
  if (ownU > 0) it.push([`授業（週${Math.round(ownU)}コマ）`, -r1(ownU * 1.35)]); if (cp.cover > .3) it.push([`足りない先生のかわり（週${Math.round(cp.cover)}コマ）`, -r1(cp.cover * 1.7)]);
  it.push(['生徒とおうちの人のこと', -r1((2 + n * .13) * [.75, 1, 1.35][pol.men] * (boss ? .7 : 1))]); if (pol.tel) it.push(['夜10時の電話に出る', -r1(1.5 + n * .03)]);
  it.push([S.shop.gear.kanri ? '時間割と月謝（管理ソフト）' : '時間割・月謝・プリント作り', -r1((S.shop.gear.kanri ? 2 : 4.5) + n * (S.shop.gear.copy ? .03 : .045))]); it.push([pol.acct ? '税理士とのやりとり' : 'お金の計算', pol.acct ? -1 : -4]);
  if (cp.short > .02) it.push(['ふりかえの電話と、おわび', -r1(Math.min(8, 2 + cp.short * 16))]);
  if (cp.km) it.push([mo === 8 ? '夏期講習で、朝から晩まで' : '講習の月', -r1((mo === 8 ? 8 : 4) * [.7, 1, 1.4][pol.koshu] * (n ? Math.min(1, .3 + n / 40) : 0))]); if ((mo === 1 || mo === 2) && S.st.some(s => s.gr === 5)) it.push(['入試の前の追いこみ', -4]); if (can(S, 'teiki') && pol.menu.teiki && [5, 6, 9, 11, 2].includes(mo)) it.push(['テスト前の、土日の勉強会', -6]);
  if (sf) it.push(['先生たちの相談と、時間割', -r1(sf * .55 * (1.35 - own.mng) * (boss ? .6 : 1))]); if (pol.meet) it.push(['先生1人ずつと話す時間', -2.5]); if (S.side.hiru) it.push(['昼の教室', -r1(2 + S.side.hiru * .5)]); if (S.side.prog) it.push(['土曜の朝のプログラミング', -2.5]);
  for (const id in pol.ms) { const p = pol.ms[id]; if (p.mode === 1 && D.MEAS[id].self) it.push([D.MEAS[id].s, -D.MEAS[id].self]); else if (p.mode === 3 && !p.once) it.push([D.MEAS[id].s + '（業者と打ち合わせ）', -1]); }
  if (pol.por) it.push(['くらべるサイトからの電話', -1.5]); for (const id in pol.st) if (D.STUDY[id].hp) it.push([D.STUDY[id].n, -D.STUDY[id].hp]); if (pol.mk) it.push(['マケスクで勉強', -2]); for (const p of S.proj) it.push([D.COURSE[p.k].n, -r1(D.COURSE[p.k].hp / D.COURSE[p.k].mon)]);
  const h = Object.values(pol.hire).filter(x => x !== 'off').length; if (h) it.push(['先生の募集と面接', -1.5 * h]);
  it.push(['休んで回復', pol.week >= 7 ? 34 : pol.week >= 6 ? 41 : 48]); const sum = r1(it.reduce((a, b) => a + b[1], 0)); return { it, sum, end: clamp(own.hp + sum, 0, 100) };
}

/* ── 操作（記録して、あとで同じ運のまま計算し直せる） ── */
export function act(S, a, silent) {
  const [t, x, y] = a; let ok = true;
  if (t === 'pol') ok = policy(S, x, y); else if (t === 'hire') S.pol.hire[x] = y; else if (t === 'offer') S.pol.w[x] = x === 'sei' ? Math.max(R1000(S.mk.mw * 165), y) : Math.max(S.mk.mw, R10(y)); else if (t === 'words') S.pol.words = x.slice(0, 3);
  else if (t === 'ms') ok = setMeas(S, x, y || { mode: 0 }); else if (t === 'st') ok = study(S, x, y); else if (t === 'crs') ok = course(S, x);
  else if (t === 'eq') ok = buy(S, x, y); else if (t === 'take') ok = take(S, x, y); else if (t === 'no') S.cand = S.cand.filter(c => c.id !== x);
  else if (t === 'fire') { const s = S.staff.find(c => c.id === x); if (s) { leave(S, s, { w: 'quit' }); if (s.role === 'sei') pay(S, s.wage, 'やめてもらう先生への手当'); S.wr -= 7; S.staff.forEach(z => { z.mood = clamp(z.mood - 9, 0, 100); }); } else ok = false; }
  else if (t === 'raise') { const s = S.staff.find(c => c.id === x); if (s) { s.wage += y; s.mood = clamp(s.mood + 13, 0, 100); s.ind = Math.max(0, s.ind - 5); } else ok = false; }
  else if (t === 'boss') { const s = S.staff.find(c => c.id === x && c.role === 'sei'); if (s && !S.staff.some(z => z.boss)) { s.boss = 1; s.wage = R1000(s.wage + 30000); s.mood = clamp(s.mood + 16, 0, 100); s.ind = Math.max(0, s.ind - 16); } else ok = false; }
  else if (t === 'rest') { if (S.m - (S.flags.rest ?? -9) < 6 || D.KOMA[month(S.m)] >= 5) ok = false; else { S.flags.rest = S.m; hpAdd(S, 24); mod(S, 'own', S.staff.length ? .5 : .75, 1, '1週間の休み'); mod(S, 'rest', .8, 1, '1週間の休み'); S.staff.forEach(s => { s.mood = clamp(s.mood + 5, 0, 100); }); } }
  else if (t === 'loan') ok = borrow(S, x, y); else if (t === 'name') ok = rename(S, x); else if (t === 'talk') { hpAdd(S, -1); S.flags['tk' + x] = 1; }
  // 生徒ひとりと話す（ひと月に4人まで）
  else if (t === 'men') { const s = byKid(S, x), n = S.flags.mm === S.m ? S.flags.mn : 0; if (!s || n >= 4 || s.mm === S.m) ok = false; else { S.flags.mm = S.m; S.flags.mn = n + 1; const again = s.mm != null && S.m - s.mm < 5 ? .4 : 1; s.mm = S.m; hpAdd(S, -1.6); s.z = Math.max(0, s.z - s.th * (.24 + .0032 * (S.own.talk - 50) + (S.own.u.mendan ? .12 : 0)) * again); s.mot = clamp(s.mot + .05 * again, 0, 1); s.sat = clamp(s.sat + 5 * again, 0, 100); } }
  else if (t === 'goal') { const s = byKid(S, x); if (!s || s.gr !== 5 || s.goal == null || Math.abs(y) > 5 || month(S.m) === 3) ok = false; else { s.goal = clamp(s.goal + y, 34, 74); s.gc = (s.gc || 0) + 1; s.mot = clamp(s.mot + (y > 0 ? .03 : -.05)); if (y < 0) s.sat -= 2; } }
  else if (t === 'ask') { const e = S.ev.find(e => e.id === x && !e.sel); if (e && !e.asked) { e.asked = 1; EVENTS[x].ask?.f(S, e); } else ok = false; }
  else if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); if (e) { const c = EVENTS[x].c(S, e); e.sel = 1; e.pick = y; const z = c[Math.min(y, c.length - 1)]; e.res = z.f ? z.f(S, e, (...k) => rnd(S.seed, S.m, 'e' + x, ...k)) || '' : ''; } else ok = false; }
  if (ok && !silent) S.log.push([S.m, a]); return ok;
}
function policy(S, k, v) {
  const P = S.pol; if ((k === 'soc' && P.soc) || P[k] === undefined) return false;
  if (k === 'fee') { v = clamp(Math.round(v / 50) * 50, 1000, 9000); if (S.cfg.kan === 'fc') v = clamp(v, Math.ceil(feeAvg(S) * .95 / 50) * 50, Math.floor(feeAvg(S) * 1.1 / 50) * 50); const up = v / P.fee - 1; if (Math.abs(up) < .001) return false; if (up > 0 && S.st.length) { const soft = S.flags.tell > S.m - 4 ? .45 : 1; S.st.forEach(s => { s.z += s.th * clamp(up * 2.2 - .03, 0, .7) * soft; }); mod(S, 'ref', 1 - clamp(up, 0, .2), 3, '値上げの話'); S.flags.up = S.m; } }
  if (k === 'style' && v !== P.style) { if (!D.STYLE[v]) return false; S.st.forEach(s => { s.z += s.th * (v === 'jiri' ? .3 : v === 'klass' ? .22 : .06); }); mod(S, 'near', .9, 3, '教え方が変わった'); }
  if (k === 'koshu' && v > P.koshu) S.flags.push = S.m; if (k === 'prep' && v !== P.prep) S.staff.filter(s => s.role !== 'sei').forEach(s => { s.mood = clamp(s.mood + (v ? 12 : -16), 0, 100); }); if (k === 'shift' && !v) S.staff.forEach(s => { s.mood = clamp(s.mood - 8, 0, 100); });
  P[k] = v; return true;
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
function study(S, id, on) { const A = D.STUDY[id]; if (!A) return false; if (!on) { if (!S.pol.st[id]) return false; delete S.pol.st[id]; return true; } if (S.pol.st[id] || S.cash < A.once) return false; if (A.once && !S.flags['in_' + id]) pay(S, A.once, `${A.n}：はじめのお金`); S.flags['in_' + id] = 1; S.pol.st[id] = { since: S.m, q: A.luck ? rnd(S.seed, 'juku', S.m) : 0 }; return true; }
function course(S, k) { const C = D.COURSE[k]; if (!C || S.own.u[k] || S.proj.some(p => p.k === k) || S.proj.length >= 2 || S.cash < C.cost) return false; pay(S, C.cost, C.n); S.proj.push({ k, end: S.m + C.mon }); return true; }
export const price4 = (S, id) => id === 'renew' ? R1E4(D.LEVELS[Math.min(3, S.shop.level + 1)].per * S.shop.tsubo * .5) : id === 'clean' ? R1E4(D.EQUIP.clean.cost * (.5 + S.shop.desk * .03)) : id === 'ai' ? R1E4(120000 + S.shop.desk * 21000) : D.EQUIP[id].cost;
export const leaseFee = c => R100(c * .0195);                                        // 5年リースの月額
function buy(S, id, how) {
  const s = S.shop, E = D.EQUIP[id]; if (!E) return false; const c = Math.round(price4(S, id)), ls = how === 'lease' && E.lease; if (!ls && S.cash < c) return false;
  if (id === 'card' && s.gear.card) return false; if (id === 'desk') { if (s.desk + 2 > s.max) return false; s.desk += 2; } else if (id === 'sign1') { if (s.sign >= 1) return false; s.sign = 1; } else if (id === 'sign2') { if (s.sign >= 2) return false; s.sign = 2; }
  else if (id === 'clean') { s.dirt = Math.max(0, s.dirt - 34); s.wear = Math.max(0, s.wear - 6); } else if (id === 'air') { S.flags.air = S.m; s.wear = Math.max(0, s.wear - 28); }
  else if (id === 'renew') { if (s.level >= 3) return false; s.level++; s.atm = Math.max(s.atm, D.LEVELS[s.level].atm); s.dirt = 0; s.wear = Math.max(0, s.wear - 30); if (!s.sign) s.sign = 1; mod(S, 'rest', .55, 1, '内装工事で2週間お休み'); mod(S, 'near', 1.2, 5, '新しくなった教室'); }
  else { if (s.gear[id] || (id === 'jishu' && s.tsubo < 14)) return false; s.gear[id] = S.m + 1; }
  if (E.hp) hpAdd(S, -E.hp); if (ls) S.leases.push({ k: id, n: E.n, fee: leaseFee(c), to: S.m + 60 }); else pay(S, c, E.n); return true;
}
/* 社会保険：個人の塾は、いつもはたらく人が5人以上になると、入る義務がある。会社にすると必ず入る */
export const SOC = 1.157, NOSOC = 1.012;
export const socOn = S => !!(S.pol.soc || S.flags.corp || S.staff.filter(s => s.role === 'sei').length >= 5);
export const labK = S => socOn(S) ? SOC : NOSOC;

/* ── 先生がやめる・近くに塾を開く ── 受けもっていた子が、ゆれる */
export function leave(S, s, o = {}) {
  const K = kidsOf(S, s.id), near = o.w === 'near', p = near ? .46 * (o.rel > 0 ? .75 : o.rel < 0 ? 1.25 : 1) * (S.pol.men > 1 ? .8 : 1) : 0, go = [];
  for (const k of K) { const r = rnd(S.seed, 'go', s.id, k.i); k.t = null; if (k.sp !== 'akari' && p && r < p * (.7 + .006 * (s.skill - 50) + (s.mood > 60 ? .1 : 0)) + (k.gr === 5 && month(S.m) >= 9 ? -.12 : 0)) go.push(k); else { k.z += k.th * (o.soft ? .05 : .13) * (s.role === 'uni' ? .8 : 1.2) * (S.pol.men > 1 ? .7 : 1); k.sat = clamp(k.sat - 4, 0, 100); } }
  S.st = S.st.filter(k => !go.includes(k)); S.staff = S.staff.filter(z => z !== s); return { n: K.length, go: go.length, kids: go.map(k => k.n) };
}
export function indep(S, s, o = {}) {
  const x = leave(S, s, { ...o, w: 'near' }), r = (...k) => rnd(S.seed, 'ind', s.id, ...k), id = 'x' + (S.deshi.length + 1), R = V.make(S, id, 'ex', {}, 1);
  R.st = 'new'; R.op = S.m + (o.wait ?? 2); R.d = o.far ? 2000 + Math.round(60 * r('nd')) * 10 : 420 + Math.round(70 * r('d')) * 10; R.q = clamp(s.skill + 4, 40, 92); R.fans = 0; R.fans0 = x.go + 3; R.ex = id; R.hp = 74; S.rv.push(R);
  const d = { id, sid: s.id, name: s.name, g: s.g, face: s.face, age: s.age, raised: !!s.raised, akari: !!s.akari, m: S.m, rel: o.rel ?? 0, fans: x.go + 3, took: x.go, n: x.n, skill: s.skill, st: 'open', shop: R.n }; S.deshi.push(d); S.flags.ind = (S.flags.ind || 0) + 1; return { ...x, d };
}

/* 来てくれる見こみ */
export function yes(S, c, add = 0) { if (c.src === 'oshiego') return .97; const w = (c.wage + add) / wageNow(S, c.role, c.yrs), b = { uni: .7, vet: .72, sei: .5 }[c.role]; return clamp(b + (w - 1) * 2.4 + (S.wr - 50) * .007 + (S.pol.prep ? .06 : -.1) + (S.pol.shift ? .05 : -.1) + (S.pol.meet ? .04 : 0) + (c.role === 'sei' ? (socOn(S) ? .1 : -.08) : 0), .05, .97); }
function take(S, id, add = 0) {
  const c = S.cand.find(c => c.id === id); if (!c) return false; S.cand = S.cand.filter(z => z !== c); add = add | 0;
  if (rnd(S.seed, S.m, 'yes', id) > yes(S, c, add)) { S.said = { ok: 0, name: c.name, role: c.role, id }; S.flags.no = (S.flags.no || 0) + 1; return true; }
  const wage = c.wage + add, s = { ...c, wage, start: S.m + (c.role === 'sei' ? 1 : 0), since: S.m, mood: 70, ind: c.role === 'uni' ? 0 : Math.round(6 + 14 * rnd(S.seed, 'i0', id)) }; if (c.fee) pay(S, c.fee, '人材紹介の手数料'); if (S.own.u.anzen) pay(S, 3000, '先生の経歴をたしかめる手つづき');
  S.staff.filter(z => z.role === c.role && z.skill >= c.skill && z.wage < wage * .97).forEach(z => { z.mood = clamp(z.mood - 7, 0, 100); S.gyaku = 1; }); S.staff.push(s); S.pol.hire[c.role] = 'off'; S.said = { ok: 1, name: c.name, role: c.role, id }; return true;
}
export const loanMax = (S, k) => { const h = S.hist.slice(-12), net = h.reduce((a, b) => a + b.oper, 0) / Math.max(6, h.length); if (k === 'family') return S.flags.family ? 0 : 1000000; if (k === 'biz') { const v = Math.floor((3000000 - S.loans.filter(l => l.k === 'biz').reduce((a, l) => a + l.b, 0)) / 1e5) * 1e5; return v >= 2e5 ? v : 0; } return S.m < 6 || S.flags.kouko > S.m - 6 ? 0 : clamp(R1E4(net * 20 / 100) * 100, 0, Math.max(0, 15000000 - S.loan.b * .4 - S.loans.reduce((a, l) => a + l.b, 0) * .6)) | 0; };
function borrow(S, k, n) {
  n = Math.min(n, loanMax(S, k)); if (n <= 0) return false;
  if (k === 'family') { S.flags.family = 1; S.loans.push({ k, b: n, p: n, r: 0, n: 60, g: 12, name: '親から借りたお金' }); } else if (k === 'biz') S.loans.push({ k, b: n, p: n, r: .148, n: 36, g: 0, name: 'ビジネスローン（年14.8%）' });
  else { S.flags.kouko = S.m; S.loans.push({ k, b: n, p: n, r: .032, n: 84, g: 3, name: '追加の借入（公庫・信用金庫）' }); }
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

/* だれが、だれを教えるか。いまの先生をなるべく変えない */
function assign(S, mo, cp) {
  const { pol, own, shop } = S, g = shop.gear, T = {}, kl = pol.style === 'klass', up = (kl && g.kuro ? 3 : 0) + (pol.style === 'jiri' && g.ai ? 6 : 0) + (g.copy ? 1 : 0) + (pol.prep ? 0 : -2.5), q = x => kl ? 50 + (x - 50) * 1.25 : x;
  if (cp.ownC + cp.cover > .01) T.me = { id: 'me', c: (cp.ownC + cp.cover) * cp.r, u: 0, n: 0, q: q(own.skill) * (.75 + .25 * cp.hpF) + up }; for (const x of cp.per) { const s = byId(S, x.id); if (x.c > .01) T[x.id] = { id: x.id, c: x.c * cp.r, u: 0, n: 0, q: q(s.skill) * (.88 + .12 * Math.min(1, s.mood / 60)) + up }; }
  const L = Object.values(T);
  for (const s of S.st) { const w = wkOf(s, mo) + koshuK(S, s, mo) / 4.3; let t = T[s.t]; if (L.length && (!t || t.u + w > t.c * 1.08)) { const b = L.reduce((a, x) => x.c - x.u > a.c - a.u ? x : a); if (!t || b.c - b.u > w * .5) { t = b; s.t = b.id; } } if (!L.length) s.t = null; if (t) { t.u += w; t.n++; } }
  return T;
}

/* ── 1か月すすめる ── */
export function step(S) {
  if (S.over) return null;
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], d = E.auto ? E.auto(S, e) : E.c(S, e).length - 1; act(S, ['ev', e.id, d], true); }
  const { mk, shop, pol, own, lv, rev } = S, m = S.m, mo = month(m), r = (...k) => rnd(S.seed, m, ...k), t = m / 12, last = S.last, Loc = D.LOCS[S.cfg.loc], Y = D.STYLE[pol.style], spend = {}, news = S.news.splice(0), g = shop.gear, u = own.u;
  S.aiS = aiShare(m);
  for (const s of S.st) s.k = wkOf(s, mo);
  // 施策の力
  if (S.flags.hpNew && S.flags.hpNew.m <= m) { lv.hp = Math.max(lv.hp * .6, S.flags.hpNew.q); S.flags.hpMon = S.flags.hpNew.mon; S.flags.hpTr = S.flags.hpNew.tr || 0; S.flags.hpNew = null; } lv.hp = Math.max(S.cfg.kan === 'fc' ? 36 : 0, lv.hp - (S.flags.hpTr ? 0 : .38));
  for (const id of ['meo', 'review', 'seo', 'llmo', 'sns', 'line', 'tayori', 'shokai', 'setsu']) {
    const M = D.MEAS[id], E = eff(S, id), p = E.p;
    if (E.k) lv[id] = Math.min(100, lv[id] + M.grow * 3.2 * E.k * Math.max(.2, 1 - lv[id] / 118));
    else if (p && p.mode && !(M.need && !lv.hp)) { const q = qual(S, id), cap = 100 * (.22 + .78 * q), age = m - p.since, k = age < (M.wait || 0) ? .3 : 1; lv[id] = lv[id] > cap ? Math.max(cap, lv[id] - M.decay * .5) : Math.min(cap, lv[id] + M.grow * (.35 + .9 * q) * k * Math.max(.12, 1 - lv[id] / cap)); if (p.mode === 1) own.sk[id] = Math.min(.36, (own.sk[id] || 0) + .011); }
    else lv[id] = Math.max(id === 'meo' ? 5 : 0, lv[id] - M.decay);
  }
  const kp = pol.ms.kanban; S.kan += ((kp?.mode ? [.35, .7, 1.05][kp.plan] : 0) - S.kan) * (kp?.mode ? .25 : .1);
  // 学び
  for (const p of [...S.proj]) if (m + 1 >= p.end) { S.proj.splice(S.proj.indexOf(p), 1); u[p.k] = 1; if (p.k === 'coach') own.mng = Math.min(.9, own.mng + .1); if (p.k === 'mendan') own.talk = Math.min(94, own.talk + 5); if (p.k === 'juken' || p.k === 'koko' || p.k === 'eigo') own.skill = Math.min(95, own.skill + 1.5); if (p.k === 'anzen') { S.fame = clamp(S.fame + .03); own.anz = 1; } news.push(['study', '', `「${D.COURSE[p.k].n}」が終わりました。`]); }
  own.skill = Math.min(95, own.skill + .04 + (pol.st.kako ? .24 : 0) + (pol.st.ken ? .08 : 0)); own.talk = Math.min(93, own.talk + .05); own.web = Math.min(.7, own.web); if (pol.mk) own.web = Math.max(own.web, Math.min(.62, own.web + .014)); S.fame = clamp(S.fame - .0032 + (pol.st.pta ? .0032 : 0) + (pol.st.kumiai ? .0012 : 0)); if (pol.st.juku) own.mng = Math.min(.86, own.mng + (pol.st.juku.q > .45 ? .007 : .001));
  // だれが、だれを教えるか
  const cp = capacity(S, mo), T = assign(S, mo, cp), n0 = S.st.length, pr = priceR(S), prE = pr * Y.p / VAL[pol.style], s13 = Math.min(cp.short, .23), miss = Math.max(0, (cp.short - .23) / .77), busy = clamp(cp.full);
  const gotUp = [], joins = [], quits = []; let satS = 0, tqS = 0, grS = 0;
  const lineF = lv.line / 100, tayF = lv.tayori / 100, men = [1.22, 1, .8][pol.men], N = nameFx(S);
  const hzM = [1.1, 1, 1.75, 1.25, .9, .9, .85, 1, 1.5, 1, .9, .85][mo - 1] * (1 - .26 * lineF - .12 * tayF - (u.mendan ? .1 : 0)) * men * N.churn * (pol.tel ? .95 : 1.02) * mget(S, 'churn');
  for (const s of S.st) {
    const c = T[s.t], ov = c ? clamp(c.u / Math.max(.01, c.c) - 1, 0, 1) : 1, tq = clamp((c ? c.q : 24) - 14 * ov - 12 * s13 - 10 * (mget(S, 'own') < .7 && s.t === 'me' ? 1 : 0), 10, 98), j = pol.style === 'jiri';
    const gain = ((.05 + .38 * clamp((tq - 35) / 45, 0, 1.35)) * Y.g * (j ? .15 + 1.35 * s.mot : .45 + .9 * s.mot) * (.62 + .19 * s.k + .05 * Math.min(4, koshuK(S, s, mo))) * (1 - s.lv / 95) / .47 * (1 - miss * .8) * mget(S, 'rest') + (g.jishu ? .03 * s.mot : 0) + (can(S, 'teiki') && pol.menu.teiki && s.gr >= 3 && s.gr <= 5 ? .035 : 0) - .055) * (.86 + .28 * r('gn', s.i));
    s.lv = clamp(s.lv + gain, 28, 78); s.tq = tq; const age = m - s.m0, exp = clamp((s.lv - s.v0 - .11 * age) / 3, -1, 1.4);
    const want = 59 + .3 * (tq - 60) + .09 * (shop.atm - 54) - .13 * shop.dirt + Y.s * (s.mot > .6 && j ? 0 : 1) + 6 * exp - 34 * Math.max(-.12, prE - 1) - 34 * miss - 8 * s13 + 3.5 * lineF + 1.5 * tayF + (g.card && s.gr < 6 ? 1.2 : 0) + (g.jishu ? 1.5 : 0) + (u.anzen ? 1 : 0) + (cp.km ? D.KOSHU[pol.koshu].s * (s.gr === 5 ? .5 : 1) : 0) - (busy > .97 ? 3 : 0) + msum(S, 'sat');
    s.sat = clamp(s.sat + (want - s.sat) * .3, 5, 98); s.mot = clamp(s.mot + ((.4 + .004 * (s.sat - 50) + (s.gr === 5 ? (mo >= 9 || mo <= 2 ? .26 : .1) : 0) + (exp > .4 ? .08 : 0)) - s.mot) * .08 + (r('mt', s.i) - .5) * .03, .05, .99);
    if (s.up == null && s.lv - s.v0 >= 5) { s.up = m; gotUp.push(s); }
    s.z += .0115 * hzM * Math.exp((58 - s.sat) / 13) * (s.gr === 5 && (mo >= 10 || mo <= 2) ? .35 : 1) * (s.gr === 2 && mo === 3 ? 3.5 : 1); satS += s.sat; tqS += tq; grS += gain;
  }
  const sat = n0 ? satS / n0 : last?.sat ?? 60, tq = n0 ? tqS / n0 : own.skill;
  // 新しい子
  const sk = seekers(mk, m), aw = aimW(S), seen = V.starW(rev.avg) * (rev.n < 3 ? .85 : 1), pf = priceF(S), late = pol.hours === 'late', phone = .87 + (pol.tel ? .05 : 0) + (S.staff.some(s => s.role === 'sei') ? .04 : 0), rf = phone * (pol.week >= 7 ? 1.03 : pol.week <= 5 ? .93 : 1), kn = S.cfg.kan === 'fc' ? 1.3 : 1;
  const orph = S.orph * .3; S.orph *= .7; const tw = mget(S, 'town'), Q = { e: sk.e * tw + orph * .2, j: sk.j * tw + orph * .68, h: sk.h * tw + orph * .12 };
  const mixJ = sk.j ? (sk.w[3] * aw[3] + sk.w[4] * aw[4] + sk.w[5] * aw[5]) / sk.j : 1, B = { e: teach(S, 'e') ? Loc.e * SB[pol.style][0] * aw[0] : 0, j: teach(S, 'j') ? Loc.j * SB[pol.style][1] * mixJ * (late ? 1.06 : 1) : 0, h: teach(S, 'h') ? Loc.h * SB[pol.style][2] * aw[6] * (g.eizo ? 1.25 : .8) * (late ? 1.25 : .9) * (g.jishu ? 1.15 : 1) : 0 };
  const W = wordTable(S), PL = D.YOYAKU[pol.por], sat0 = last?.sat || 58;
  const me = { b: B, rf, near: .86 * Loc.vis * [.62, 1, 1.38][shop.sign] * (.86 + .08 * shop.level) * (1 + .6 * Math.exp(-m / 6)) * (1 + .45 * S.kan) * (.92 + .16 * busy) * N.walk * pf * kn * mget(S, 'near'), ref: N.ref * (n0 + 5 + .1 * Math.min(60, S.grad.length)) * clamp((sat0 - 44) / 18, .12, 1.9) * (1 + .75 * lv.shokai / 100 + .2 * tayF + .5 * S.fame + .15 * lv.setsu / 100) * mget(S, 'ref'), por: porMe(S) };
  const F = V.flows(S, Q, me, W), ch = F.ch; for (const b of V.BAND) { ch.near[b] *= phone; ch.ref[b] *= phone; ch.por[b] *= phone; }
  const tot3 = V.BAND.reduce((a, b) => a + Q[b] * B[b], 0) || 1, put = (k, n) => { if (n > 0) { ch[k] = {}; V.BAND.forEach(b => { ch[k][b] = n * Q[b] * B[b] / tot3; }); } }, ssn = clamp((sk.e + sk.j + sk.h) / Math.max(.1, mk.Q0.e + mk.Q0.j + mk.Q0.h), .3, 2);
  const hpB = .55 + .6 * clamp(lv.hp / 60), ad = (id, cpa, lim, x = 1) => { const p = pol.ms[id]; if (!p?.mode || (D.MEAS[id].need && !lv.hp)) return 0; const q = qual(S, id), e = (.45 + .85 * q) * x * (D.MEAS[id].need ? hpB : .8 + .2 * hpB) * clamp(seen, .4, 1.15) * rf * Math.min(1.25, pf) * Math.pow(ssn, .8) / infl(m, .03), Lm = (Q.e + Q.j + Q.h) * lim, n = p.budget / cpa * e; return Lm > 0 ? Lm * (1 - Math.exp(-n / Lm)) : 0; };
  put('search', ad('search', 25000, .07)); put('meta', ad('meta', 32000, .07, (m < 3 ? 1.4 : 1))); put('lineads', ad('lineads', 36000, .06)); put('gptads', ad('gptads', 90000 * Math.exp(-.17 * t), .01 + S.aiS * .12));
  if (pol.ms.flyer?.mode) { const p = pol.ms.flyer, run = m - p.since, n = Math.min(mk.T * .4, p.mode === 1 ? 2600 : p.mode === 2 ? 3400 : 10000); put('flyer', n * .00019 * ssn * Math.pow(.88, Math.min(8, run)) * (m < 3 ? 1.5 : 1) * (p.mode === 3 ? .6 + .7 * p.v.q : 1) * pf); }
  if (lv.sns > 0 || S.fol > 0) { S.fol = S.fol * .989 + (4 + lv.sns * .8) * (.7 + .9 * mk.u) * (lv.sns > 0 ? 1 : 0) * (isTr(S, 'sns') ? 2 : 1); put('sns', S.fol * .00042 * clamp(lv.sns / 45, .15, 1.15) * ssn * Math.min(1.2, pf)); if (lv.sns > 14 && r('buzz') < .006 + .03 * lv.sns / 100) { S.fol += 500 + 3600 * r('bz2') ** 2; put('buzz', .6 + 2.2 * r('bz2') ** 2); S.buzzed = m; S.wr = Math.min(96, S.wr + 5); } }
  if (lv.setsu > 0) put('setsu', (Q.j + Q.e * .3) * .045 * lv.setsu / 100 * (.6 + .012 * (own.talk - 40)));
  if (m < 5) put('open', [1.5, .9, .6, .4, .2][m] * (.6 + .4 * Loc.vis) * (kn > 1 ? 1.35 : 1)); if (S.guest) { put('event', S.guest); S.guest = 0; }
  // 問い合わせ → 体験 → 入る。体験した子の6割ほどが入る（調査では62％）
  const cv0 = .62 * (1 + .006 * (own.talk - 60)) * (1 + .0035 * (shop.atm - 54)) * (1 + .004 * (tq - 60)) * (u.mendan ? 1.06 : 1) * (u.anzen ? 1.05 : 1) * [1.06, 1, .96][pol.nyu] * (cp.short > .25 ? .85 : 1) * mget(S, 'cv'), conv = clamp(cv0, .15, .92), nz = .92 + .16 * r('n'), ask = {}, came = {}; let askN = 0, wait = 0;
  const room = Math.max(0, cp.slot - cp.tot) / Math.max(1, 2 / 1), stopT = pol.wait && (cp.km ? cp.short > .12 : 1 - (cp.ownC + cp.stC) / Math.max(1, cp.need) > .16) ? 1 : 0; let rm = Math.floor(room);
  for (const b of V.BAND) { let x = 0; for (const k in ch) { const v = ch[k][b] * nz; ch[k][b] = v; x += v; ask[k] = (ask[k] || 0) + v / .62; } askN += x / .62; S.acc[b] += x * conv / .62 + (b === 'j' && m === 1 && S.flags.akari == null ? 1 : 0); }
  if (S.wl > 0 && !stopT && rm > 0) { const n = Math.min(S.wl, rm); S.wl -= n; for (let i = 0; i < Math.round(n * .7); i++) { joins.push(newKid(S, 'j', 'wait', 'w' + i)); rm--; } } S.wl = Math.floor(S.wl * .6);
  for (const b of V.BAND) { let i = 0; while (S.acc[b] >= 1 && i < 24) { S.acc[b] -= 1; i++; if (!B[b]) continue; if ((stopT || rm <= 0) && S.flags.akari != null) { wait++; continue; } let x = r('src', b, i) * Object.keys(ch).reduce((a, k) => a + ch[k][b], 0), k0 = 'near'; for (const k in ch) if ((x -= ch[k][b]) <= 0) { k0 = k; break; }
    let s; if (b === 'j' && S.flags.akari == null) { s = newKid(S, 'j', k0, 'akari', { sp: 'akari', n: 'あかり', g: 'f', gr: 3, lv: 44, v0: 44, mot: .52, kd: 0, th: 1e9 }); s.gr = 3; s.k = wkOf(s, mo); S.flags.akari = s.i; S.flags.akariM = m; } else s = newKid(S, b, k0, b + i); joins.push(s); came[k0] = (came[k0] || 0) + 1; rm--; } }
  S.wl += wait;
  // やめる子
  for (const s of [...S.st]) if (s.z >= s.th && s.m0 < m) { const c = [['「授業料が、少し…」', Math.max(0, prE - .98) * 60], ['「先生が、しょっちゅう変わるので」', miss * 40 + s13 * 30], ['「点が、上がらなくて」', Math.max(0, .5 - (s.lv - s.v0)) * 5], ['「部活がいそがしくて」', s.gr >= 3 && s.gr <= 4 ? 7 : 2], ['「本人が、行きたくないと言うので」', s.mot < .4 ? 9 : 2], ['「引っこすことになりまして」', 2.2], ['「ほかの塾を、試してみます」', 4], [s.gr === 2 ? '「中学では、部活をがんばるそうです」' : '「しばらく、家でがんばってみます」', s.gr === 2 && mo === 3 ? 20 : 4]], x = c.reduce((a, b) => a + b[1], 0) * r('qw', s.i); let y = x, w = c[0][0]; for (const [a, b] of c) if ((y -= b) <= 0) { w = a; break; } quits.push({ i: s.i, n: s.n, g: s.g, gr: s.gr, why: w, mon: m - s.m0, face: s.face }); S.st = S.st.filter(z => z !== s); const f = S.st.find(z => z.i === s.fr); if (f) f.z += f.th * .2; S.st.forEach(z => { if (z.fr === s.i) z.z += z.th * .2; }); }
  for (const s of [...S.st]) if (s.sp !== 'akari' && s.m0 < m && !(s.gr === 5 && (mo >= 9 || mo <= 3)) && r('un', s.i) < FAREWELL * (mo === 3 ? 4 : s.gr === 3 && mo >= 5 && mo <= 6 ? 2.2 : 1) * clamp(1.5 - (s.sat - 50) * .02, .5, 1.5)) { const L = [['「引っこすことになりまして」', 3], ['「部活がいそがしくて」', s.gr >= 3 ? 5 : 0], ['「送り迎えが、できなくなって」', s.gr < 3 ? 5 : 2], ['「しばらく、家でがんばってみます」', 4], ['「中学では、部活をがんばるそうです」', s.gr === 2 && mo === 3 ? 12 : 0]]; let y = r('uw', s.i) * L.reduce((a, b) => a + b[1], 0), w = L[0][0]; for (const [a, b] of L) if ((y -= b) <= 0) { w = a; break; } quits.push({ i: s.i, n: s.n, g: s.g, gr: s.gr, why: w, mon: m - s.m0, face: s.face, un: 1 }); S.st = S.st.filter(x => x !== s); }
  // 昼の教室・プログラミング
  const sd = S.side; if (can(S, 'hiru') && pol.menu.hiru) sd.hiru = Math.min(9, sd.hiru * .955 + mk.T / 30000 * .16 * (1 + 1.5 * S.fame) * (pol.words.includes('futoko') ? 1.6 : 1) * (1 - sd.hiru / 12)); else sd.hiru *= .5; if (can(S, 'prog') && pol.menu.prog) sd.prog = Math.min(16, sd.prog * .95 + mk.T / 30000 * .75 * Loc.e * (1 + .4 * lv.sns / 100)); else sd.prog *= .4;
  // 入ってくるお金
  const inf = infl(m, PUP), P1 = gr => komaPrice(S, gr), hand = 1 - miss * .75; let t1 = 0, t2 = 0; for (const s of S.st) { const p = P1(s.gr); t1 += p * s.k * WK * (s.dis ?? 1); t2 += p * koshuK(S, s, mo) * (s.dis ?? 1); } t1 *= hand * mget(S, 'rest'); t2 *= hand; t1 += S.st.length * SHO * inf;
  const jn = joins.filter(s => s.src !== 'wait' || 1).length, t3 = (mo === 4 ? S.st.length * 13000 : jn * 7000) * inf, nyu = jn * D.NYUKAI[pol.nyu].v, cs = {}; { const c = S.st.filter(s => s.chu && s.gr < 3).length; if (c) cs.chu = c * D.MENU.chu.price * inf; if (sd.hiru > .3) cs.hiru = sd.hiru * D.MENU.hiru.price * inf; if (sd.prog > .3) cs.prog = sd.prog * D.MENU.prog.price * inf; if (can(S, 'eiken') && pol.menu.eiken && [5, 9, 12].includes(mo)) cs.eiken = S.st.filter(s => s.gr >= 3).length * .3 * D.MENU.eiken.price * 2 * inf; }
  { const n = S.deshi.reduce((a, d) => a + (d.noren && d.st === 'open' ? Math.max(0, d.fans) * 1300 : 0), 0); if (n) cs.noren = n * inf; }
  const csS = Object.values(cs).reduce((a, b) => a + b, 0), sales = Math.round(t1 + t2 + t3 + nyu + csS);
  // 出ていくお金
  S.food *= 1 + .026 / 12; const line = [], add = (k, l, n) => { n = Math.round(n); if (n) line.push([k, l, n]); }, ownU = Math.min(cp.ownC + cp.cover, cp.need), stU = clamp((cp.need - ownU) / Math.max(.01, cp.stC)), st = crew(S); let lab = 0, sei = 0, bon = 0;
  for (const s of st) { const c = cp.per.find(x => x.id === s.id).c * (s.role === 'sei' ? 1 : Math.min(1, stU * 1.02)); s.u = c; if (s.role === 'sei') { sei += s.wage * labK(S); if (mo === 7 || mo === 12) bon += s.wage * D.ROLES.sei.bonus / 2 * Math.min(1, (m - s.start + 1) / 6) * (pol.nobonus ? 0 : 1); } else { s.got = c * 4.3 * (s.wage * (1.5 + (pol.prep ? .33 : 0)) + 190); lab += s.got; } }
  add('teach', '先生の時給と交通費', lab); add('sei', '社員の先生の給料', sei); add('bonus', '賞与', bon); add('mat', '教材とプリント', (t3 * .6 + S.st.length * 620 * inf + t2 * .05) * S.food); add('rent', '家賃', shop.rent); add('util', '電気・ガス・水道・電話', (15000 + shop.desk * 1150 * ([1, 2, 7, 8, 9, 12].includes(mo) ? 1.35 : .85)) * infl(m, .034) * mget(S, 'util'));
  let kpC = 0; for (const k in g) kpC += D.EQUIP[k]?.keep || 0; add('keep', '機械とソフトの代金', kpC + 9000); S.leases = S.leases.filter(l => l.to > m); add('lease', 'リースなど', S.leases.reduce((a, l) => a + l.fee, 0)); add('other', '保険・引き落としの手数料・文房具など', 21000 + sales * .014 + shop.desk * 350);
  const porN = Math.round(PL.per * infl(m, .02)) * (came.por || 0); add('por', '塾をくらべるサイト', PL.fee * infl(m, .02) + porN); if (pol.por) spend.por = PL.fee * infl(m, .02) + porN;
  let ms = 0; const spx = (id, n) => { if (n) { spend[id] = Math.round(n); ms += n; } }; for (const id in pol.ms) { const p = pol.ms[id], M = D.MEAS[id]; let n = M.base || 0; if (M.plans) n = M.plans[p.plan]; else if (M.ad) n = p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0); else if (p.mode === 3) n += p.v.fee; else if (p.mode === 1 && M.selfCost) n += M.selfCost; else if (p.mode === 2 && id === 'flyer') n += 22000; spx(id, n * (M.ad ? 1 : infl(m, .015))); } if (S.flags.hpMon && lv.hp) spx('hp', S.flags.hpMon); if (S.flags.lease > 0) { spx('lease', 33000); S.flags.lease--; } add('promo', '生徒集め', ms);
  add('desk2', '受付の人の時給', Math.max(0, S.st.length - 34) * 2100 * Math.pow(1.034, m / 12) * (g.kanri ? .72 : 1) * (S.staff.some(s => s.boss) ? .8 : 1));
  let stu = 0; for (const id in pol.st) stu += D.STUDY[id].mon; add('study', '勉強', stu); if (pol.st.ken) add('ken', '見せ合いの時間の時給', st.filter(s => s.role !== 'sei').length * 2 * mk.hw); if (pol.acct) add('acct', '税理士', 20000 * infl(m, .02)); add('hire', '先生の募集', Object.values(pol.hire).reduce((a, x) => a + (D.HIRE[x]?.cost || 0), 0)); const roy = D.KANBAN[S.cfg.kan || 'own'].roy; if (roy) add('roy', '看板を借りているお金（売上の10％）', sales * roy);
  let intr = 0, prin = 0; for (const l of [S.loan, ...S.loans]) { if (l.b <= 0) continue; intr += l.b * l.r / 12; const g0 = l.t0 ?? (l.t0 = m), k = m - g0 >= l.g ? Math.min(l.b, l.p / l.n) : 0; l.b -= k; prin += k; } add('intr', '利子', intr);
  const costs = line.reduce((a, b) => a + b[2], 0), oper = sales - costs, live = Math.round(LIVE * infl(m, .02)); S.tax.prof += oper; S.tax.sales += sales; let tax = 0, ct = 0;
  if (mo === 3) { tax = Math.round(taxOf(S.tax.prof - (m < 84 ? S.open.dep / 8 : 0), S.flags.corp)); S.tax.ys.push(S.tax.sales); const y2 = S.tax.ys[S.tax.ys.length - 3]; if (y2 > 1e7) ct = Math.round(S.tax.sales * .0455); S.tax.prof = 0; S.tax.sales = 0; }   // 消費税：2年前の売上が1,000万円をこえていると払う（簡易課税・みなし仕入れ率50％で計算）
  const net = sales - costs - prin - live - tax - ct; S.cash += net;
  // 口コミ
  { const rn = (S.st.length * .008 + jn * .05) * (.35 + 3 * lv.review / 100) * (.7 + .6 * r('rv')), rv = clamp(1.6 + 3.5 * sig((sat - 46) / 12) + .1 * lv.review / 100 + (r('rq') - .5) * .3, 1, 5); if (rn > 0) { rev.avg = (rev.avg * (rev.n + 3) + rv * rn) / (rev.n + 3 + rn); rev.n += rn; } }
  // 11月：志望校を決める。3月：入試の結果
  if (mo === 11 || mo === 12 || mo <= 3) for (const s of S.st) if (s.gr === 5 && s.goal == null) s.goal = clamp(Math.round((s.lv + .22 * ((15 - mo) % 12) + D.SHIBO[pol.shibo].d + (r('gl', s.i) - .5) * 2.6) * 10) / 10, 33, 74);
  let exam = null, out = []; if (mo === 2) { const L = S.st.filter(s => s.gr === 2 && s.chu); if (L.length) { const li = L.map(s => { const p = r('ex', s.i) < sig((s.lv - 53) / 3.5); s.chuOk = p ? 1 : -1; return { i: s.i, n: s.n, p }; }), ps = li.filter(x => x.p).length; S.cert += li.filter(x => x.p && L.some(s => s.i === x.i && m - s.m0 >= 3)).length; S.fame = clamp(S.fame + ps * .012); exam = { k: 'chu', n: L.length, pass: ps, list: li }; } }
  if (mo === 3) {
    const L = S.st.filter(s => s.gr === 5), H = S.st.filter(s => s.gr === 8), li = []; for (const s of L) { const p = passP(s), ok = r('ex', s.i) < p; s.ps = ok ? 1 : 0; li.push({ i: s.i, n: s.n, g: s.g, p: ok, pr: p, goal: goalN(s.goal), up: s.lv - s.v0, sp: s.sp, mon: m - s.m0 }); } for (const s of H) { s.ps = r('ex', s.i) < sig((s.lv - 47) / 6) ? 1 : 0; li.push({ i: s.i, n: s.n, g: s.g, p: !!s.ps, h: 1, goal: s.ps ? '行きたかった大学' : '大学', up: s.lv - s.v0 }); }
    const ps = li.filter(x => x.p).length, n = li.length, ct = li.filter(x => x.p && S.st.some(s => s.i === x.i && m - s.m0 >= 3)).length; if (n) { const jl = li.filter(x => !x.h), rate = ps / n, upA = li.reduce((a, x) => a + x.up, 0) / n; S.cert += ct; S.fame = clamp(S.fame + Math.min(.13, ps * .011 * (.35 + rate)) + clamp(upA * .006, -.02, .04) - (1 - rate) * .025); if (ps) mod(S, 'ref', 1 + Math.min(.4, ps * .035 * (.4 + rate)), 6, '合格した子の話が、広まっている'); exam = { k: 'koko', n, pass: ps, jn: jl.length, jp: jl.filter(x => x.p).length, up: upA, list: li }; S.res.push({ y: year(m), n, pass: ps, jn: jl.length, jp: exam.jp, up: upA }); }
    // 卒業。高校生の部があれば、残る子もいる
    for (const s of [...L, ...H]) { if (s.gr === 5 && s.sp !== 'akari' && teach(S, 'h') && r('sty', s.i) < clamp(.3 + (s.sat - 60) * .011 + (s.ps ? .05 : -.06) + S.fame * .12, .04, .62)) { s.stay = 1; s.z *= .4; continue; } out.push({ i: s.i, n: s.n, g: s.g, gr: s.gr, ps: s.ps, up: s.lv - s.v0, sp: s.sp, face: s.face }); S.grad.push({ n: s.n, g: s.g, y: year(m), m, gr: s.gr, ps: s.ps, up: Math.round((s.lv - s.v0) * 10) / 10, sp: s.sp, i: s.i, sat: Math.round(s.sat), face: s.face }); } const O = new Set(out.map(x => x.i)); S.st = S.st.filter(s => !O.has(s.i));
  }
  // 体力・よごれ・こわれる
  const hpp = hpPlan(S, mo); own.hp = clamp(own.hp + hpp.sum + (r('hp') - .5) * 3, 0, 100); shop.dirt = clamp(shop.dirt + .7 + n0 / 62 - (st.length ? .35 : 0), 0, 100); shop.wear = clamp(shop.wear + .55, 0, 100); if (shop.brk && --shop.bt <= 0) shop.brk = 0;
  let sick = 0; if (own.hp <= 0) { sick = 1; own.hp = 44; pay(S, 90000, '病院代'); mod(S, 'own', .15, 2, 'あなたが倒れて休み'); (S.sick ||= []).push(m); S.st.forEach(s => { s.z += s.th * .12; }); }
  // 先生
  const gone = []; for (const s of [...S.staff]) {
    if (s.start > m) continue; s.yrs += 1 / 12; if (mo === 4) s.age++; const wr = s.wage / wageNow(S, s.role, s.yrs), eH = s.role === 'uni' ? 1 : .6;
    s.skill = Math.min(s.tal, s.skill + (s.role === 'uni' ? .62 : .3) * (.55 + .75 * own.mng + (u.coach ? .2 : 0)) + (pol.st.ken ? .4 : 0)); s.talk = Math.min(92, s.talk + .14); const load = T[s.id] ? T[s.id].u / Math.max(.01, T[s.id].c) : 0;
    s.mood = clamp(s.mood + clamp(wr - 1, -.4, .25) * (wr < 1 ? 26 : 14) + (own.mng - .42) * 7 - 13 * Math.max(0, load - 1.02) - (s.role !== 'sei' && stU < .55 && n0 > 3 ? 1.6 : 0) + (pol.prep ? 1.1 : -2.4 * eH) + (pol.shift ? .8 : -1.8 * eH) + (pol.meet ? 1.9 : 0) - (own.hp < 25 ? 3 : 0) - (cp.km && pol.koshu === 2 ? 1.6 : 0) + (S.wr - 50) * .02 + (g.copy ? .4 : 0) + (60 - s.mood) * .19, 0, 100);
    if (s.role !== 'uni') { const kd = kidsOf(S, s.id).length; s.ind = clamp(s.ind + Math.max(s.yrs > 3 && kd >= 5 ? (s.boss ? .6 : .82) : -.4, .5 + (s.yrs > 4 ? .35 : 0) + .05 * clamp(kd - 5, 0, 14) + (60 - s.mood) * .014 - (s.boss ? .5 : 0) - (own.mng - .4) * .9 + (s.skill - 64) * .02) * (s.role === 'sei' ? 2.4 : s.age < 56 ? 1.4 : .4), 0, 100); }
    if (s.role === 'uni' && s.yr >= 4 && mo === 3) { s.why = '大学を卒業するため'; s.gradu = 1; gone.push(s); continue; }
    const b = { uni: .013, vet: .0065, sei: .006 }[s.role] * (s.mood < 30 ? 7 : s.mood < 43 ? 3.6 : s.mood < 56 ? 1.7 : s.mood > 74 ? .5 : 1) * (mo === 3 ? 1.8 : 1) * (m - s.start < 3 ? 1.7 : 1) * (s.akari ? .1 : 1); if (S.leaving?.id !== s.id && rnd(S.seed, m, 'quit', s.id) < b) gone.push(s);
  }
  gone.forEach(s => { s.why ||= s.mood < 56 ? pick(pol.prep ? ['時給の高い塾にさそわれて', '時間割がきつくて', '塾長とうまくいかなくて', '体がもたなくて'] : ['準備の時間に、給料が出なくて', '時給の高い塾にさそわれて', '時間割がきつくて', '塾長とうまくいかなくて'], r('qw', s.id)) : pick(s.role === 'uni' ? ['就職活動が始まるため', '部活と研究がいそがしくなって', '留学するため', '実家に帰るため'] : ['家の都合で', '引っこしのため', '学校の先生にもどるため', '親の世話のため'], r('qw', s.id)); s.x = leave(S, s, { w: 'quit', soft: s.gradu }); S.wr = clamp(S.wr - (s.mood < 43 ? 5 : s.gradu ? 0 : 1), 0, 100); if (s.gradu) (S.ob ||= []).push({ name: s.name, m, akari: s.akari }); }); if (S.leaving && !S.staff.some(s => s.id === S.leaving.id)) S.leaving = null;
  const avM = S.staff.length ? S.staff.reduce((a, s) => a + s.mood, 0) / S.staff.length : 55; S.wr = clamp(S.wr + (avM - 58) * .05 + (50 - S.wr) * .012 + (lv.sns > 25 ? .3 : 0) + S.fame * .1 + (pol.prep ? .15 : -.35), 0, 100); S.cand = says(candidates(S), S);
  for (const d of S.deshi) { const R = S.rv.find(v => v.ex === d.id); if (!R) continue; if (R.st === 'closed' && d.st === 'open') { d.st = 'closed'; d.cl = m; } else if (R.st === 'open') d.fans = Math.round(R.fans); }
  // 3月の終わり：のこった全員の学年が、1つ上がる
  let up = null; if (mo === 3) { up = nG(S); for (const s of S.st) if (s.gr < 8) s.gr++; for (const s of S.staff) if (s.role === 'uni') s.yr++; }
  // 記録
  const WW = W.map(w => ({ k: w.k, f: w.f, name: w.name, n: w.n, map: w.map, seo: w.seo, ai: w.ai, aiR: w.aiR, vm: w.vm, vs: w.vs, va: w.va, gm: w.gm, gs: w.gs, ga: w.ga, m0: w.m0 })), chT = {}; for (const k in ch) chT[k] = (ch[k].e + ch[k].j + ch[k].h) / .62;
  const kid1 = s => ({ i: s.i, n: s.n, g: s.g, gr: s.gr, src: s.src, sp: s.sp, face: s.face });
  const R = { m, y: year(m), mo, ch: chT, ask: askN, conv, join: joins.map(kid1), quit: quits, wait, wl: S.wl, up, n: S.st.length, n0, gn: nG(S), sales, t1, t2, t3, nyu, cs, csS, line, costs, oper, live, prin, tax, ct, net, cash: S.cash, hp: own.hp, sat, tq, gain: n0 ? grS / n0 : 0, pr, cap: { need: cp.need, sup: cp.sup, ownC: cp.ownC, cover: cp.cover, stC: cp.stC, slot: cp.slot, tot: cp.tot, short: cp.short, full: cp.full, r: cp.r, stU, miss, s13 }, load: cp.ratio, busy, koma: cp.tot, upK: gotUp.filter(s => S.st.includes(s) || s.ps != null).map(kid1), exam, out, rev: { ...rev }, W: WW, spend, gone: gone.map(s => ({ id: s.id, name: s.name, role: s.role, why: s.why, age: s.age, face: s.face, g: s.g, gradu: s.gradu, akari: s.akari, x: s.x })), sick, staff: S.staff.length, fol: S.fol, lv: { ...lv }, side: { ...sd }, fame: S.fame, cert: S.cert, Q: Q.e + Q.j + Q.h };
  S.last = R; S.m = m; V.stepRivals(S, F.nw, news); R.news = news; R.rv = V.open(S).length + mk.oth; R.oneoff = S.once.reduce((a, b) => a + b[1], 0); R.once = S.once; S.once = []; S.hist.push(R); S.news = [];
  if (S.cash < 0) { S.red++; if (S.red >= 4) S.over = { why: 'cash', m }; } else S.red = 0; if (sick && S.sick.filter(x => x > m - 30).length >= 3) S.over = { why: 'body', m };
  S.mods = S.mods.filter(x => x.to > m + 1); S.m++; if (!S.over && S.m >= D.MONTHS) S.over = { why: 'end', m }; S.ev = genEvents(S); return R;
}
/* ── 採用 ── となりの居酒屋とも、大手の塾とも、取り合い */
const HSEA = [.55, .6, 1.05, 1.6, 1.35, 1, .65, .6, 1.05, 1.15, .95, .7];
export function pull(S, k) {
  const { pol } = S, w = pol.w[k] / wageNow(S, k), wg = V.open(S).filter(r => r.wage > S.m).length;
  return { pay: clamp(1 + (w - 1) * 5.5, .1, 2.3), prep: pol.prep ? 1.1 : .82, shift: pol.shift ? 1.08 : .8, rep: .55 + .9 * S.wr / 100, place: Math.pow(S.mk.sup, k === 'uni' ? .9 : .45), look: (.88 + .08 * S.shop.level) * (1 + .006 * S.lv.sns + .0012 * S.lv.hp) * (isTr(S, 'sns') ? 1.3 : 1) * (S.flags.hpTr && S.lv.hp ? 1.2 : 1), month: k === 'uni' ? HSEA[month(S.m) - 1] : 1, soc: k !== 'sei' ? 1 : socOn(S) ? 1.15 : .8, rival: Math.pow(.9, wg), year: Math.pow(.985, S.m / 12) };
}
const other = (c, P) => { const [a, b] = c.name.split(' '), i = D.PNAME.indexOf(a), K = c.role === 'uni' ? 8 : 2; if (i >= 0) c.name = D.PNAME[least(D.PNAME.length, i, k => P.reduce((n, p) => n + (p.name.startsWith(D.PNAME[k] + ' ') ? 1 : 0), 0))] + ' ' + b; c.face = least(K, c.face % K, k => P.reduce((n, p) => n + (p.role === c.role && p.g === c.g && p.face % K === k ? 1 : 0), 0)); };
/* 応募のひとこと：年や役に合わない言葉と、同じ月に2人が同じ言葉になるのをよける */
const okSay = c => c.role === 'uni' ? c.say !== 2 || c.age > 18 : c.role === 'vet' ? c.say !== 3 || c.age >= 38 : true;
const says = (L, S) => { L.forEach((c, i) => { other(c, [...S.staff, ...S.deshi, ...L.slice(0, i)]); for (let n = 0; n < 8 && (!okSay(c) || L.some((d, j) => j < i && d.say === c.say && d.role === c.role)); n++) c.say = (c.say + 1) % 8; }); return L; };
function candidates(S) {
  const L = [], m = S.m, r = (...k) => rnd(S.seed, m, 'cd', ...k), lim = D.LOCS[S.cfg.loc].solo; S.fun = {}; if (lim && S.staff.length) return L;
  for (const k in S.pol.hire) {
    const h = S.pol.hire[k]; if (h === 'off' || (lim && k === 'sei')) continue; const H = D.HIRE[h], P = pull(S, k), A = Object.values(P).reduce((a, b) => a * b, 1), p = (H.p[k] || 0) * (h === 'agent' ? Math.pow(A, .5) : h === 'dai' ? A * (S.mk.uni ? 1.2 : .35) : A), seen = Math.max(0, Math.round((H.see[k] || 0) * (.6 + .5 * S.mk.u) * P.look * P.month * (.75 + .5 * r('see', k)))); let n = 0;
    for (let i = 0; i < 3; i++) if (r(k, i) < clamp(p - i * .72, 0, .9)) { L.push(cand(S, k, i, h)); n++; } S.fun[k] = { h, seen, open: Math.round(seen * clamp(.1 * Math.pow(P.pay, .8), .02, .4)), n, mon: (S.fun0?.[k] || 0) + 1 };
  }
  S.fun0 = {}; for (const k in S.fun) S.fun0[k] = S.fun[k].mon;
  // 教え子が、大学生になって先生として帰ってくる（中3で卒業して3年後の4月）
  if (month(m) === 3) { let c = 0; for (const x of S.grad) if (x.gr === 5 && x.m === m - 36 && !x.sp && c < 2 && r('osh', x.i) < clamp(.05 + (x.sat - 55) * .006 + S.fame * .1 + (S.wr - 50) * .002, 0, .3) * (S.mk.uni ? 1 : .5)) { c++; const s = cand(S, 'uni', 20 + c, 'oshiego', { yr: 1, age: 18, g: x.g, skill: 46 + 10 * r('osk', x.i), tal: 84 }); s.name = pick(D.PNAME, r('osn', x.i)) + ' ' + x.n; s.raised = 1; L.push(s); } }
  if (S.staff.length && S.wr > 42 + 20 * r('fw') && r('fr') < .035 + .02 * S.fame) L.push(cand(S, 'uni', 9, 'friend')); return L.slice(0, 5);
}
export function cand(S, role, i, src, o = {}) {
  const r = (...k) => rnd(S.seed, S.m, 'cand', role, i, src, ...k), g = o.g || (r('g') < (role === 'uni' ? .52 : .5) ? 'f' : 'm'), uni = role === 'uni', yr = uni ? o.yr ?? (r('y') < .5 ? 1 : r('y') < .82 ? 2 : 3) : 0, yrs = o.yrs ?? (uni ? 0 : role === 'vet' ? 2 + Math.round(r('y') * 16) : 1 + Math.round(r('y') ** 1.3 * 13)), age = o.age ?? (uni ? 17 + yr + (r('a') < .2 ? 1 : 0) : role === 'vet' ? 28 + Math.floor(r('a') * 38) : 23 + yrs), sk = o.skill ?? (uni ? 30 + yr * 3 + r('s') * 24 : role === 'vet' ? 50 + r('s') * 26 : 46 + Math.min(16, yrs * 1.6) + r('s') * 14), x = r('c'), cond = src === 'start' || src === 'oshiego' ? null : x < .18 ? 'high' : x < .36 ? 'few' : x < .5 ? 'club' : null;
  const base = Math.max(S.pol.w?.[role] ?? 0, 0) || wageNow(S, role), adj = role === 'sei' ? wageNow(S, 'sei', yrs) / wageNow(S, 'sei') : 1, wage = role === 'sei' ? R1000(Math.max(base * adj, src === 'agent' ? wageNow(S, role, yrs) : 0) + (cond === 'high' ? 15000 : 0)) : R10(base * (src === 'oshiego' ? .97 : 1) + (cond === 'high' ? 100 : 0)), k = o.k ?? (role === 'sei' ? 17 : Math.max(2, Math.round((uni ? 5 : 6) + (r('k') - .5) * 3) - (cond === 'few' ? 2 : 0)));
  return { id: 't' + S.m + role + i + (src === 'friend' ? 'f' : src === 'oshiego' ? 'o' : ''), name: pick(D.PNAME, r('n1')) + ' ' + pick(g === 'f' ? D.GF : D.GM, r('n2')), g, age, yr, yrs, face: Math.floor(r('fc') * 8), role, wage, skill: sk, talk: 40 + r('tk') * 42, tal: o.tal ?? Math.min(96, sk + 12 + r('t') * 26), web: clamp((age < 30 ? .32 : .16) + r('w2') * .4), k, sub: r('sb') < .5 ? '理系' : '文系', ind: 0, cond, src, fee: src === 'agent' ? R1E4(Math.max(300000, wage * 12.8 * D.HIRE.agent.fee)) : 0, say: Math.floor(r('say') * 8) };
}
/* 生徒が1人もいなくても、毎月出ていくお金 */
export const fixedCost = S => S.shop.rent + 15000 + S.shop.desk * 1500 + 30000 + D.YOYAKU[S.pol.por].fee + (S.pol.acct ? 20000 : 0) + S.staff.reduce((a, s) => a + (s.role === 'sei' ? s.wage * labK(S) : 0), 0) + LIVE + S.leases.reduce((a, l) => a + l.fee, 0) + [S.loan, ...S.loans].reduce((a, l) => a + l.b * l.r / 12 + (l.b > 0 && S.m - (l.t0 ?? S.m) >= l.g ? l.p / l.n : 0), 0);
/* あと何か月もつか（いまのもうけ方が続いた場合。塾は月の波が大きいので、半年でならす） */
export function runway(S) { if (S.over) return 0; if (S.cash < 0) return Math.max(0, 4 - S.red); const h = S.hist.slice(-3); if (!h.length) return null; const n = h.reduce((a, b) => a + b.oper - b.prin - b.live, 0) / h.length; return n >= 0 ? Infinity : Math.floor(S.cash / -n) + 4; }
/* 模試の判定：いまの方針のまま3か月すすめたら、つぶれずにいられそうか。種を変えて12回計算し直す */
export function judge(S, n = 12) {
  if (S.over) return { p: 0, g: 'E' }; const J = JSON.stringify({ ...S, hist: S.hist.slice(-12), log: [] }), fx = fixedCost(S); let a = 0, c = 0; for (let i = 0; i < n; i++) { const X = JSON.parse(J); if (i) X.seed = X.seed + i * 7919 | 0; for (let j = 0; j < 3 && !X.over; j++) step(X); const end = X.over?.why === 'end'; c += X.cash; a += X.over && !end ? 0 : sig((X.cash + .35 * fx) / (.42 * fx)); }
  const p = clamp(a / n, .01, .99); return { p, g: p >= .8 ? 'A' : p >= .6 ? 'B' : p >= .4 ? 'C' : p >= .2 ? 'D' : 'E', cash: c / n };
}
export const yearSales = S => S.hist.slice(-12).reduce((a, b) => a + b.sales, 0);
