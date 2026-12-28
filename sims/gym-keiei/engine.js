// ジム経営ゲームの計算。画面には触らない（Nodeでも動く）。運は「種＋月＋会員番号」から作るので、判断を変えても運の並びはずれない。
// いちばんの芯：①会員は1人ずつ。熱がさがると来る回数がへり、幽霊になり、ある日やめる ②来ない人は、いちばんもうかる。でも、いつか静かにやめる ③はじめの3か月で、その人の「習慣」が決まる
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
/* 会員1人ずつの運（月と番号から作る。速い） */
export const rn = (seed, m, n, k) => { let h = seed ^ Math.imul(m * 16 + k + 1, 0x9e3779b1) ^ Math.imul(n + 7, 0x85ebca6b); h ^= h >>> 15; h = Math.imul(h, 0x2c1b3c6d); h ^= h >>> 12; h = Math.imul(h, 0x297a2d39); h ^= h >>> 15; return (h >>> 0) / 4294967296; };
export const poi = (l, u) => { if (l <= 0) return 0; if (l > 14) return Math.max(0, Math.round(l + Math.sqrt(l) * (u - .5) * 3.2)); let p = Math.exp(-l), s = p, k = 0; while (u > s && k < 40) { k++; p *= l / k; s += p; } return k; };
export const pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];
export const R1000 = n => Math.round(n / 1000) * 1000, R1E4 = n => Math.round(n / 1e4) * 1e4, R100 = n => Math.round(n / 100) * 100, R10 = n => Math.round(n / 10) * 10;
export const month = m => ((m + D.START.mo - 1) % 12 + 12) % 12 + 1, year = m => D.START.y + Math.floor((m + D.START.mo - 1) / 12);
export const infl = (m, r) => Math.pow(1 + r, m / 12);
export const aiShare = m => .05 + .026 * Math.max(0, m) / 12;                          // ジムをさがすときにAIに聞く人の割合（設定）
export const shortOf = n => n.replace(/^(.+?)市(.+区)$/, '$2').replace(/(.{2,})(市|区|町|村)$/, '$1');

/* ── 街（国の統計）── */
export function market(c, p, locId) {
  const L = D.LOCS[locId], [code, name, kana, pop, kid, old, young, day, inc, ha, lc, lr, gym, gymS, gymL, gw, gym24, hoka, hall, yuki, est] = c, [pn, wage, tr, yoga, swim, walk, days] = p;
  const N = pop * (.62 + .38 * day), dens = N / Math.max(30, ha), u = clamp((Math.log10(dens + .02) + .5) / 3.1);
  const T = Math.min(N * .92, 10300 * Math.sqrt(dens) + 21000 * Math.pow(1 - u, 1.2)) * L.T * (1 + .3 * L.park * (1 - u));   // 通える輪の中の人（会員の61%は2キロ以内、75%は3キロ以内に住んでいた、という駅前の店の調査をもとに）
  const kT = clamp(Math.pow(T / 84000, .32), .55, 1.16), trk = Math.pow(tr / 12.9, .6), J0 = 150 * Math.pow(T * .0018 * trk / 150, 0.65);                 // J0＝輪の中で、1か月にどこかのジムに入る人
  const all = gym * 2.16 * (T / Math.max(500, N)) * L.conc, nR = Math.min(12, Math.round(all <= 6 ? all : 6 + (all - 6) * .3)), oth = Math.max(0, Math.round(all - nR));   // いまは2021年の2倍より多い（2026年の調査 16,340か所）
  const kc = clamp(Math.pow(lc / 300000, .07) * Math.pow(inc / 385, .16), .87, 1.22), base = L.rent[0] === 'c' ? lc : lr, tsubo = Math.max(1500, 146.85 * Math.pow(base, 0.38) * L.rent[1] * (.72 + .28 * clamp(u / .7))), kw = wage / 1177;
  const w = {}; for (const s of D.KS) { const K = D.KIND[s]; w[s] = K.w * (L.k[s] ?? 1) * (s === 'senior' ? clamp(old / .29, .5, 1.7) : s === 'gaku' ? clamp(young / .046, .4, 1.8) : s === 'josei' ? Math.pow(clamp(yoga / 5.5, .4, 1.7), .6) : s === 'kaisha' ? Math.pow(clamp(day, .7, 6), .22) : 1); } w.kodomo = 13 * (L.k.kodomo ?? 1) * clamp(kid / Math.max(300, pop) / .112, .5, 1.5);
  return { code, name, kana, loc: locId, L, short: shortOf(name), pref: pn, pop, kid, old, young, day, inc, ha, u, dens, T, kT, J0, tr, trd: days, nR, oth, gym, gymS, gymL, gw, gym24, hoka, hall, yuki, est, kc, tsubo: R10(tsubo), wage, kw, w, sup: clamp(.62 + .5 * u, .6, 1.12) * (L.park || u > .5 ? 1 : .92), cold: [1, 1.08, 1.16][yuki] || 1, sz: 1 };
}
export const townGyms = S => V.open(S).length + S.mk.oth + 1;

/* ── はじまり ── */
export const feeS0 = mk => R100(D.FEE0 * mk.kc * .9);
export function newGame(o, city, pref) {
  const mk = market(city, pref, o.loc), w = D.WHO[o.who], Z = D.SIZES[o.size], r = (...k) => rnd(o.seed, ...k), kp = k => (o.keep || ['meibo', 'sensei']).includes(k), debt = R1E4(Z.loan * w.debt * (.25 + .75 * mk.kT) * (kp('meibo') ? 1 : .24));
  const S = { v: 1, seed: o.seed, m: 0, cfg: { ...o, keep: o.keep || ['meibo', 'sensei'] }, mk, cash: 0, loan: { b: debt, p: debt, r: .034, n: 96, name: '店を引きつぐ時の借金' }, loans: [], leases: [], recv: [], koji: [], vat: 0, fuel: 1,
    gym: { tsubo: Z.tsubo, lv: 0, wear: kp('machine') ? 50 : 62, dirt: 22, brk: 0, gear: {}, mach: Z.mach, inv: 0 },
    pol: { fee: feeS0(mk), nyu: 5500, camp: 1, lock: 0, quit: 0, ban: 0, koe: 0, tri: 1, open: 0, sou: 0, cls: 0, clt: 0, per: 0, man: 0, pause: 0, teiin: 0, hiru: 0, u25: 0, kazoku: 0, kata: '', meet: 0, mk: 0, liv: 0, hire: { sen: 'off', uke: 'off', gyo: 'off' }, w: {}, ms: {}, st: {}, words: ['gym', 'near', 'osusume'] },
    own: { id: 'me', me: 1, hp: w.hp, web: w.web, mng: w.mng, sid: w.sid, sk: {}, u: {} }, fame: .03, proj: [], wr: 46, bank: 50, mem: [], no: 0, ex: { g: 0, b: 0 }, hj: [], wait: 0, kt: 0, sk: 0,
    staff: [], cand: [], deshi: [], lv: { meo: 9, review: 0, hp: 0, seo: 0, llmo: 0, sns: 0, line: 0, shokai: 0, hojin: 0 }, fol: 0, rev: { n: Math.round(46 * Math.pow(Z.tsubo / 80, .7) * (.8 + .4 * r('rv'))), avg: 3.36 + .14 * r('ra') }, kan: 0,
    mods: [], ev: [], done: {}, once: [], hist: [], red: 0, over: null, log: [], tax: { prof: 0, sales: 0, ys: [], loss: 0 }, flags: {}, news: [], aiS: aiShare(0) };
  for (const k in D.ROLES) if (D.ROLES[k].w) S.pol.w[k] = wageNow(S, k); S.rv = V.genRivals(S); mk.R0 = townGyms(S);
  // 働く人
  const add = (role, i, x) => { const s = cand(S, role, i, 'start', x); s.start = 0; s.cond = null; s.k = ++S.sk; s.mood = clamp(w.trust - 8 + 16 * r('md', role, i), 20, 90); S.staff.push(s); return s; };
  const nS = Math.max(1, Math.round(Z.sen * Math.min(1, mk.kT * .88))), nU = Math.max(1, Math.round(Z.uke * Math.min(1, mk.kT * .95)) - (kp('meibo') ? 0 : 1)); if (kp('sensei')) for (let i = 0; i < nS; i++) add('sen', i, [{ age: 34, yrs: 9 }, { age: 27, yrs: 4 }, { age: 41, yrs: 15 }, { age: 24, yrs: 2 }, { age: 30, yrs: 6 }][i]);
  for (let i = 0; i < nU; i++) add('uke', i, [{ age: 52, yrs: 6 }, { age: 21, yrs: 1 }, { age: 45, yrs: 4 }, { age: 63, yrs: 5 }, { age: 20, yrs: 1 }, { age: 38, yrs: 3 }, { age: 56, yrs: 7 }][i]);
  // 会員
  startMem(S, Math.round(Z.mem * mk.kT * (.97 + .06 * r('mn'))), kp('meibo'), kp('sensei'));
  if (!kp('machine')) { const c = R1E4({ s: 2600000, m: 4600000, l: 8600000, x: 17000000 }[o.size] * (.4 + .6 * mk.kT)); S.loans.push({ k: 'setsu', b: c, p: c, r: .034, n: 84, g: 0, name: '中古のマシンを買った借金' }); S.gym.mach = Math.round(Z.mach * .66); }
  else S.leases.push({ k: 'mach', n: 'マシンのリース（前の会社から）', fee: Z.lease, to: 40 });
  S.cash = R1E4(1.12 * Z.own * w.cash * (.4 + .6 * mk.kT) * (kp('meibo') ? 1 : 1.35) * (kp('sensei') ? 1 : 0.45)); if (!kp('meibo')) S.rk = .7; S.cash0 = S.cash; S.debt0 = debt; S.debtA = loanSum(S); S.mem0 = S.mem.length;
  // 前の会社にはらう、引きつぎのお金の残り。3か月目が、最後の日付。何もしなければ、どの街でも3か月で通帳が0円を下回る
  { const X = JSON.parse(JSON.stringify(S)); for (let i = 0; i < 3 && !X.over; i++) step(X); const d = R1E4(X.cash + S.cash0 * .05); if (d > 2e5) S.recv.push({ m: 2, n: -d, label: '引きつぎのお金の、残り', due: 1 }); }
  S.ev = genEvents(S); return S;
}
/* 引きついだ名簿。約3割は、もう来ていない */
export const F0107 = 107;                                                              // 物語の1人。計算では動かさない
function startMem(S, n, all, sen) {
  const { mk, seed } = S, W = D.KS.filter(s => s !== 'kodomo').map(s => [s, mk.w[s]]), sw = W.reduce((a, b) => a + b[1], 0), kinds = x => { x *= sw; for (const [s, w] of W) if ((x -= w) <= 0) return s; return 'hatsu'; }, y = S.pol.fee, L = [], tops = S.staff.filter(s => s.role === 'sen'), top = Math.round(n * 2.7) + 130;
  const nos = new Set([F0107]); for (let i = 0; nos.size < n && i < n * 9; i++) nos.add(1 + Math.floor(Math.pow(rn(seed, 900, i, 1), .62) * top)); const ns = [...nos].sort((a, b) => a - b);
  for (const no of ns) {
    const q = k => rn(seed, 901, no, k), s = no === F0107 ? 'senior' : kinds(q(1)), K = D.KIND[s], a = Math.max(1, Math.round((1 - no / top) * 92 + 6 * q(2))), px = K.t + 14 * (q(3) - .5);
    const u = q(4) + (px - 37) * .0085 - (a < 3 ? -.2 : 0), e = { n: no, m0: -a, s, h: 0, hb: 0, p: 0, v: 0, z: 0, ch: pickCh(q(5)), fr: 0, t: 0, y, lk: 0 };
    if (no === F0107) { e.x = 1; e.m0 = -61; e.z = 36; e.h = 4; e.p = -.4; L.push(e); continue; }
    if (u > .56) { e.h = 48 + 42 * q(6); e.hb = clamp(a * 7, 0, 62) + 30 * q(7); e.p = clamp(.35 + 1.1 * (q(8) - .35), -1, 2); e.v = 4 + Math.floor(q(9) * 6); e.fr = q(10) < .3 * K.fr ? 1 : 0; e.t = tops.length && q(11) < .3 * K.coach ? tops[Math.floor(q(12) * tops.length)].k : 0; }
    else if (u > .29) { e.h = 20 + 17 * q(6); e.hb = 22 * q(7); e.p = -.15 + 1 * (q(8) - .6); e.v = 1 + Math.floor(q(9) * 3); e.fr = q(10) < .1 * K.fr ? 1 : 0; }
    else { e.z = Math.min(a - 1, 1 + Math.floor(-Math.log(1 - q(6) * .97) * 9)); e.h = Math.max(3, 14 - e.z); e.p = -.9 + .8 * (q(8) - .6); if (e.z < 1) { e.z = 0; e.h = 24; e.v = 1; } }
    if (!all && !(e.v >= 4 && q(13) < .96) && !(e.v && q(13) < .72)) continue; if (!sen && e.v && q(14) < (e.v >= 4 ? .12 : .06)) continue; L.push(e);
  }
  S.mem = L; S.no = top;
}
const CH0 = [['map', 24], ['seo', 17], ['word', 25], ['chira', 14], ['kan', 14], ['port', 3], ['sns', 3]], pickCh = x => { x *= 100; for (const [k, w] of CH0) if ((x -= w) <= 0) return k; return 'kan'; };

/* ── 部品 ── */
export const wageNow = (S, k, y) => R1000(D.ROLES[k].w * D.ROLES[k].h * Math.pow(S.mk.kw, .85) * (.9 + .024 * Math.min(12, y ?? 4)) * Math.pow(1.04, Math.min(60, S.m) / 12) * Math.pow(1.03, Math.max(0, S.m - 60) / 12) * (S.wup || 1));
export const pay = (S, n, label) => { S.cash -= n; S.once.push([label, -n]); }, gain = (S, n, label) => { S.cash += n; S.once.push([label, n]); };
export const mod = (S, k, v, mon, why) => S.mods.push({ k, v, to: S.m + mon, why });
export const mget = (S, k) => { let a = 1; for (const b of S.mods) if (b.k === k && S.m < b.to) a *= b.v; return a; };
export const msum = (S, k) => S.mods.reduce((a, b) => b.k === k && S.m < b.to ? a + b.v : a, 0);
export const hpAdd = (S, n) => { S.own.hp = clamp(S.own.hp + n, 0, 100); };
export const crew = (S, k) => S.staff.filter(s => s.start <= S.m && (!k || s.role === k));
export const heads = S => crew(S).length;
export const stOf = e => e.pz ? 'pz' : e.z >= 2 ? 'ghost' : e.v >= 4 ? 'reg' : 'far';
export const isReg = e => !e.pz && e.v >= 4, isGhost = e => !e.pz && e.z >= 2, isFar = e => !e.pz && e.z < 2 && e.v < 4;
export function count(S) { const c = { n: 0, reg: 0, far: 0, ghost: 0, pz: 0, fr: 0, t: 0, yen: 0, gyen: 0, k: {} }; for (const e of S.mem) { const s = stOf(e); c.n++; c[s]++; if (e.fr) c.fr++; if (e.t) c.t++; if (!e.pz) { c.yen += e.y; if (s === 'ghost') c.gyen += e.y; } c.k[e.s] = (c.k[e.s] || 0) + 1; } return c; }
export const can = (S, k) => k === 'ban2' ? S.pol.ban >= 2 : k === 'clean' ? S.pol.sou >= 1 : k === 'cls' ? S.pol.cls > 0 : k === 'asa' ? S.pol.open > 0 : k === 'sen' ? crew(S).some(s => s.role !== 'uke' && s.skill >= 58) || S.own.sid >= 62 : k === 'hojin' ? S.hj.length > 0 : k === 'open24' ? S.pol.open === 2 : k === 'per' ? S.pol.per > 0 : k === 'josei' ? S.pol.kata === 'josei' : k === 'hp' ? S.lv.hp > 3 : k === 'sns' ? S.lv.sns > 12 : !!S.gym.gear[k];
export const kataOK = (S, k) => D.KATA[k].need.every(n => can(S, n));

/* 人手：1か月にいる時間と、こなせる時間 */
export const FRN = { 40: 1.05, 80: 1.3, 150: 1.95, 300: 3.05 };
export const CLSH = 1.35 * 4.35;                                                       // 教室1本（週に1回）にかかる、1か月の時間
export const sessN = S => { const P = S.pol, w = D.PER[P.per].w; if (!w) return 0; const mx = (52 + (S.gym.gear.kobeya ? 62 : 0) + (P.kata === 'koshi' ? 150 * S.kt / 100 : 0)) * Math.sqrt(S.gym.tsubo / 80), cut = x => mx * (1 - Math.exp(-x / mx)); const c = S.cnt || count(S), a = crew(S).filter(s => s.role !== 'uke'), sk = Math.max(S.own.sid * .82, ...a.map(s => s.skill)), g = a.filter(s => s.role === 'gyo').length; return (.35 + .65 * (S.pt ?? 0)) * cut((c.reg * .24 + c.far * .08) * w * clamp((sk - 24) / 40, .15, 1.5) * (S.gym.gear.kobeya ? 1.5 : .75) * (P.kata === 'koshi' ? 1 + 1.9 * S.kt / 100 : 1) * (1 + .3 * g) * mget(S, 'per')); };
const condH = (s, p) => s.cond === 'yoru' ? (p.open === 1 ? 1.06 : .9) : s.cond === 'sat' ? .94 : 1;   // 夜に働きたい人・土曜は休みたい人
export function work(S) {
  const { pol, gym, own } = S, t = gym.tsubo, l = S.last, c = S.cnt || count(S), g = gym.gear, sh = own.u.shikumi ? .86 : 1, A = crew(S), J = l ? l.join : 8, vis = l ? l.visit : c.reg * 7 + c.far * 2, look = l ? l.look : 16;
  const H = { own: 236 * D.SIZES[S.cfg.size].fam * (own.hp < 35 ? .7 : 1) * mget(S, 'own'), sen: 0, uke: 0 }; for (const s of A) if (s.role !== 'gyo') H[s.role] += D.ROLES[s.role].h * condH(s, pol) * (.8 + .2 * Math.min(1, s.mood / 55)) * (S.flags['off_' + s.id] > S.m ? 0 : 1);
  const gy = A.filter(s => s.role === 'gyo').length, sess = sessN(S), perG = Math.min(sess, gy * 46), perI = sess - perG, tgt = koeTargets(S), ty = { front: D.OPEN[pol.open].hs * FRN[t] + vis * .125, clean: t * D.SOU[pol.sou].hr * sh + vis * .012, care: t * .15 * (1 + gym.wear / 90), koe: tgt * (g.kiroku ? .8 : 1), off: (26 + .06 * c.n * (g.kiroku ? .65 : 1)) * sh, onb: J * D.BAN[pol.ban].hr, tri: look * D.TRI[pol.tri].hr, cls: D.CLS[pol.cls].n1 * CLSH, per: perI * 1.2 };
  const mst = H.sen + H.own * (own.sid >= 45 ? .5 : own.sid >= 34 ? .28 : .12), clsI = Math.min(ty.cls, mst * .42), outC = ty.cls - clsI, back = ty.clean + ty.care + ty.koe + ty.off, need = ty.front + Math.max(0, back - ty.front * .5) + ty.onb + ty.tri + clsI + ty.per, sup = H.own + H.sen + H.uke;
  return { ty, H, need, sup, cov: clamp(sup / Math.max(1, need), .2, 1.3), pres: clamp((H.sen * .9 + H.own * (own.sid >= 45 ? .5 : own.sid >= 34 ? .3 : .16)) / D.OPEN[pol.open].hs, .05, 1.25), outC, sess, perG, perI, back };
}
const koeTargets = S => { const p = S.pol.koe; if (!p) return 0; const K = D.KOE[p]; let n = 0; for (const e of S.mem) { if (e.pz || e.x) continue; if (e.z === 0 && e.v < 4) n += .8 * K.hr; else if (e.z === 1 || e.z === 2) n += (p > 1 ? 1.6 : .6) * K.hr; else if (e.z > 2 && p > 2) n += .3 * K.hr; } return n; };

/* 店の良さ（0〜100）。マシン・きれいさ・先生・ふんいき・広さ */
export function goodness(S) {
  const { gym, pol, own } = S, g = gym.gear, A = crew(S), W = S.wk || (S.wk = work(S)), T = A.filter(s => s.role !== 'uke'), c = S.cnt || count(S), cov = Math.min(1, W.cov);
  const mach = D.LEVELS[gym.lv].v + (g.rack ? 3 : 0) + (g.run ? 2 : 0) + (g.shower ? 5 : 0) + (g.sauna ? 5 : 0) + (g.kiroku ? 2 : 0) + (g.led ? 2 : 0) + (g.pila ? 3 : 0) + (S.cfg.keep.includes('machine') || gym.lv ? 0 : -6) - .24 * gym.wear - gym.brk * 1.6;
  const clean = clamp(96 - gym.dirt * .95, 5, 98), ow = .9, coach = clamp((own.sid * ow + T.reduce((a, s) => a + s.skill * (.75 + .25 * Math.min(1, s.mood / 60)), 0)) / (ow + T.length) * (.5 + .4 * Math.min(1, W.pres) + .1 * cov) + (own.u.shinia ? 2 : 0) + (pol.st.sensei ? 2 : 0) + [0, 1, 3, 4][pol.ban], 5, 98);
  const uk = A.filter(s => s.role === 'uke'), atm = clamp(42 + D.MAN[pol.man].v + (g.plant ? 7 : 0) + 22 * (c.n ? c.fr / c.n : 0) + (uk.length ? (uk.reduce((a, s) => a + s.mood, 0) / uk.length - 52) * .14 : -3) + 2 * gym.lv + (pol.meet ? 1 : 0) + msum(S, 'atm'), 5, 98), space = clamp(98 - 62 * Math.max(0, (S.last ? Math.max(...S.last.cr) : .5) - .62), 8, 98);
  return { mach: clamp(mach, 3, 98), clean, coach, atm, space, q: clamp(.27 * clamp(mach, 3, 98) + .17 * clean + .27 * coach + .16 * atm + .13 * space, 3, 98) };
}
export const quality = S => goodness(S).q;
/* 納得の会費（月・税こみ） */
export function fairP(S, m = S.m) {
  const g = S.gym.gear, K = S.pol.kata ? D.KATA[S.pol.kata] : null; let pr = 1; for (const r of S.rv) if (r.st === 'open' && r.fee < 6000 && r.k !== 'city') pr *= 1 - .05 * Math.exp(-r.d / 900);
  return D.FEE0 * S.mk.kc * D.LEVELS[S.gym.lv].pr * infl(m, D.PUP) * Math.exp((quality(S) - 48) * .0008) * (1 + .7 * clamp(regR(S) - .66, 0, .15)) * (1 + .035 * (S.rev.avg - 3.6)) * (K ? 1 + (K.p - 1) * S.kt / 100 : 1) * (1 + (g.pila ? .05 : 0) + (g.sauna ? .03 : 0) + (g.shower ? .015 : 0) + [0, .005, .015, .03][S.pol.cls] + (S.pol.open === 2 ? .02 : 0)) * Math.max(.88, pr) * mget(S, 'fair');
}
/* 会員のうち、通っている人の割合（通っている人が多い店は、会費に納得してもらいやすい） */
const regR = S => { const c = S.cnt || count(S); return c.n ? c.reg / Math.max(1, c.n - c.pz) : 0; };
export const priceR = S => S.pol.fee / fairP(S);

/* 混みぐあい：いちどに気持ちよく使える人数と、時間ごとの人数 */
export const capN = S => { const g = S.gym.gear, t = S.gym.tsubo; return t * .185 * Math.pow(80 / t, .13) * (S.gym.mach / D.SIZES[S.cfg.size].mach * .5 + .5) * (S.koji.length ? .6 : 1) * (1 - .012 * S.gym.brk) + (g.rack ? 2 : 0) + (g.run ? 1.6 : 0) + (g.studio ? 2 : 0) + (g.pila ? 1.6 : 0) + (g.plant ? .6 : 0); };
export const capMax = S => Math.round(S.gym.tsubo * .42);                               // 立っているだけで、いっぱいになる人数
export function bandsOf(S, vs) { const O = D.OPEN[S.pol.open], b = [0, 0, 0, 0, 0]; for (const s in vs) { const T = D.KIND[s].time, w = T.map((x, i) => x * O.b[i] * (i < 2 && S.pol.cls && !S.pol.clt ? 1 + .12 * S.pol.cls : 1) * (i === 3 && S.pol.cls && S.pol.clt ? 1 + .06 * S.pol.cls : 1)), z = w.reduce((a, x) => a + x, 0) || 1; w.forEach((x, i) => b[i] += vs[s] * x / z); } return b; }

/* 体力の見こみ */
export function hpPlan(S) {
  const { pol, own, gym } = S, it = [], r1 = x => Math.round(x * 10) / 10, mo = month(S.m), W = work(S), A = crew(S), se = A.filter(s => s.role === 'sen').length, uk = A.filter(s => s.role === 'uke').length;
  it.push(['店をあけて、しめる', -r1(10.5 - Math.min(5.5, se * 1.7 + uk * .8))]); if (W.cov < 1) it.push(['足りない人の分を、自分が動く', -r1((1 - W.cov) * 34)]); if (pol.open === 2) it.push(['夜中の「入れません」の電話', -2.6]); if (gym.wear > 46) it.push(['こわれたマシンを直して回る', -r1((gym.wear - 42) * .1)]);
  it.push([own.u.saisei ? 'お金の計算（計画がある）' : 'お金の計算と、銀行', own.u.saisei ? -2 : -4]); if (A.length) it.push(['働く人の相談と、休みの表', -r1(A.length * .55 * (1.35 - own.mng))]); if (pol.meet) it.push(['1人ずつと話す時間', -2.5]); if (pol.liv) it.push([pol.liv === 1 ? '家のお金の心配' : '家族と、海へ行く', -D.LIV[pol.liv].hp]); const gh = S.cnt ? S.cnt.ghost : 0; if (pol.koe) it.push([['', '一言を書く', '電話をかける', '手紙を書く'][pol.koe], -r1(1.2 * pol.koe + (pol.koe > 2 ? gh * .008 : 0))]);
  for (const id in pol.ms) { const p = pol.ms[id]; if (p.mode === 1 && D.MEAS[id].self) it.push([D.MEAS[id].s, -D.MEAS[id].self]); else if (p.mode === 3 && !p.once) it.push([D.MEAS[id].s + '（業者と打ち合わせ）', -1]); }
  for (const id in pol.st) if (D.STUDY[id].hp) it.push([D.STUDY[id].n, -D.STUDY[id].hp]); if (pol.mk) it.push(['マケスクで勉強', -2]); for (const p of S.proj) it.push([D.COURSE[p.k].n, -r1(D.COURSE[p.k].hp / D.COURSE[p.k].mon)]);
  if (S.two && S.two.end == null) it.push(S.two.by ? ['2つ目の店からの、電話', -2] : ['2つの店を、行ったり来たり', S.m - S.two.m0 < 12 ? -15 : -10]);
  const h = Object.values(pol.hire).filter(x => x !== 'off').length; if (h) it.push(['人さがしと面接', -1.2 * h]); if (mo === 4) it.push(['4月の、入会の手つづき', -3]);
  it.push(['家に帰って、ねる', 27]); const sum = r1(it.reduce((a, b) => a + b[1], 0)); return { it, sum, end: clamp(own.hp + sum, 0, 100) };
}

/* ── トリニアス（実在の会社・PR）と、ほかの業者 ── */
export const trin = id => { const T = D.TR.ms[id]; return T ? { id, slot: 't', epoch: 0, tr: 1, name: `トリニアス（${T.p}）`, person: D.TR.who, fee: T.fee, mon: T.mon || T.fee, lock: 1, q: 1.25, sg: [] } : null; };
export const eff = (S, id) => { const p = S.pol.ms[id]; if (p?.mode === 3 && p.v.tr) return { p, k: 1 }; const L = S.pol.ms.llmo, i = L?.mode === 3 && L.v.tr && S.lv.hp ? D.TR.ms.llmo.inc[id] : 0; return i ? { p: L, k: i, by: 'llmo' } : { p, k: 0 }; };
export const isTr = (S, id) => eff(S, id).k > 0;
export function vendor(S, id, slot, epoch = Math.floor(S.m / 4)) {
  const at = (s, k, n) => Math.floor(rnd(S.seed, 'v', id, s, epoch, k) * n), uniq = (k, n) => { if (typeof slot !== 'number') return at(slot, k, n); const L = []; for (let s = 0; s <= slot; s++) { let j = at(s, k, n); while (L.includes(j)) j = (j + 1) % n; L.push(j); } return L[slot]; };
  if (slot === 't') return trin(id);
  const M = D.MEAS[id], r = (...k) => rnd(S.seed, 'v', id, slot, epoch, ...k), t = r('t'), q = t < .28 ? .12 + r('q') * .25 : t < .72 ? .42 + r('q') * .28 : .74 + r('q') * .26;
  const [lo, hi] = M.ad ? [20000, 60000] : M.pro || [M.plans?.[0] || 20000, M.plans?.[2] || 60000], fee = (M.once ? R1E4 : R1000)(lo + (hi - lo) * clamp(.25 * q + .75 * r('fee'))), sg = [], used = {};
  for (let i = 0; i < 3; i++) { const x = r('s', i), a = x < .3 ? 'neutral' : (x - .3) / .7 < q ? 'good' : 'bad'; let j = Math.floor(r('sj', i) * D.SIGNS[a].length); while (used[a + j]) j = (j + 1) % D.SIGNS[a].length; used[a + j] = 1; sg.push(D.SIGNS[a][j]); }
  const lk = r('lock'), lock = M.once ? 0 : q < .4 ? (lk < .5 ? 12 : lk < .7 ? 24 : 6) : lk < .5 ? 1 : lk < .8 ? 6 : 12;
  return { id, slot, epoch, name: D.VNAME[uniq('n', D.VNAME.length)], person: D.PNAME[uniq('p', D.PNAME.length)], face: uniq('f', 6), fee, mon: M.mon ? R1000(M.mon[0] + (M.mon[1] - M.mon[0]) * r('mon')) : fee, lock: sg.includes('契約は1か月ごとでよいと言った') ? 1 : lock, q, sg };
}
export const skillOf = (S, id) => clamp(S.own.web + (S.own.sk[id] || 0) + (['line', 'shokai', 'hojin', 'review'].includes(id) ? (S.own.mng - .4) * .5 : 0), 0, .8);
export const webBest = S => crew(S).filter(s => s.role !== 'gyo').sort((a, b) => b.web - a.web)[0];
export function qual(S, id) { const p = S.pol.ms[id]; if (!p?.mode) return 0; if (p.mode === 1) return skillOf(S, id); if (p.mode === 2) { const b = webBest(S); return b ? b.web : 0; } return p.v.q; }

/* ── ねらう言葉ごとの順位 ── */
export const words = S => Object.keys(D.WORDS).filter(k => { const w = D.WORDS[k]; return !w.need || can(S, w.need); });
export const wordName = (S, k) => D.WORDS[k].n.replace('{街}', townWord(S.mk.name));
const NM0 = { pt: {}, seo: 0, ai: 0, ref: 1, churn: 1, walk: 1, g: 0, z: 0, stf: 0, ad: 0 };
export const nm = S => S.nm ?? S.cfg.name, NMAX = 16, nameCost = S => R1000(180000 * (1 + S.gym.tsubo / 120));
export const nameFx = S => S.cfg.nv ? nameOf(nm(S), S.mk) : NM0;
export function nameRank(mk, name) {
  const N = nameOf(name, mk), n = Math.max(3, Math.min(20, mk.nR + 1)), base = V.mapPt(35, 60, 4.1, 4, 1), sp = i => 66 - 32 * Math.pow(i / Math.max(1, n - 1), .72) * (1 + .02 * n), at = p => { let r = 1; for (let i = 0; i < n - 1; i++) if (sp(i) + 3 > base + p) r++; return r; };
  return { N, r: ['gym', 'osusume', 'hatsu'].map(k => ({ k, n, a: at(0), b: at(N.pt[k] || 0) })) };
}
export function rename(S, n, free) { n = String(n || '').trim().slice(0, NMAX); const c = free ?? nameCost(S); if (!n || n === nm(S) || nameOf(n, S.mk).ng.length || S.cash < c || (free == null && S.flags.ren > S.m - 6)) return false; pay(S, c, '看板のかけかえと、名前を変える手つづき'); S.nm = n; S.flags.ren = S.m; mod(S, 'word', .8, 4, '店の名前が変わって、まだ覚えられていない'); return true; }
/* 輪の中の人の、種類ごとの割合 */
const mix = (S, k) => { const o = {}; let t = 0; for (const s of D.KS) { const x = S.mk.w[s] * (k ? (k[s] ?? 0) : s === 'kodomo' ? 0 : 1); o[s] = x; t += x; } for (const s in o) o[s] /= t || 1; return o; };
export function wordTable(S) {
  const { mk, lv, rev, pol } = S, ai = aiShare(S.m), pen = S.flags.pen > S.m ? 24 : 0, sg = [], N = nameFx(S), tm = isTr(S, 'meo'), ts = isTr(S, 'seo'), ta = isTr(S, 'llmo'), stop = S.flags.stop > S.m, ok = new Set(words(S)), sv = Object.values(D.WORDS).reduce((a, w) => a + w.v, 0) * .72;
  for (const k in D.WORDS) {
    if (!ok.has(k)) continue; const w = D.WORDS[k], f = pol.words.includes(k), au = S.fame * 10, kb = pol.kata && D.KATA[pol.kata].w.includes(k) ? S.kt * .12 : 0;
    const me = { map: V.mapPt(lv.meo * (f || tm ? 1 : .74), rev.n, rev.avg, 4, f, pen) + (N.pt[k] || 0) + (tm ? lv.meo * .05 : 0) + kb * .5 - (stop ? 90 : 0), seo: lv.hp ? V.seoPt(lv.seo * (f || ts ? 1 : .52), rev.n, lv.hp, f, au) + N.seo + kb : null, xm: stop ? 0 : tm ? 1.3 : 1, xs: ts ? 1.6 : 1, xa: ta ? 1.5 : 1, ai: N.ai + V.aiPt(lv.llmo * (f || ta ? 1 : .52), rev.n, rev.avg, lv.hp, f, au, 3) + kb };
    const L = V.rankings(S, k, me), n = mk.J0 * .95 * w.v / sv, rk = Z => Z.findIndex(x => x.me) + 1, ga = L.A.find(x => x.me), cs = (A, b, o) => { const x = A.find(q => q.me); if (!x) return 0; return x.c / (A.reduce((s, q) => s + q.c, 0) + b + o); }, tp = clamp(.5 + .18 * clamp(lv.hp / 60) + .06 * S.fame + (pol.kata ? .1 * S.kt / 100 : 0) + (ta ? .14 : 0), 0, .96);
    const oth = Math.min(8, mk.oth) * .03, sm = cs(L.M, .13, oth), ss = me.seo == null ? 0 : cs(L.G, .06, oth * .3), sa = cs(L.A, .5, oth * 2) * tp * 1.35, vm = n * .62 * (1 - ai * .4), vs = n * .34 * (1 - ai * .7), va = n * ai * 1.05 * (w.ai || 1);
    sg.push({ k, f, name: wordName(S, k), n: L.M.length + mk.oth, map: rk(L.M), seo: me.seo == null ? 0 : rk(L.G), ai: clamp(ga.p * tp / .95), aiR: rk(L.A), L, vm, vs, va, m0: N.pt[k] ? L.M.filter(x => !x.me && x.s >= me.map - N.pt[k]).length + 1 : 0, sm, ss, sa, k2: w.k });
  }
  return sg;
}

/* ── 新しい人：どの道から、どんな人が来るか ── */
export const SEA = [1.12, .97, 1.03, 1.28, 1.16, 1.2, 1.1, .92, 1.16, .94, .8, .64];   // 1月から。日本のクラブの会員の動き（6月と9月にふえ、12月にへる）と、「ジム」の検索の回数をもとに設定
export const fitK = (S, s) => { const K = S.pol.kata ? D.KATA[S.pol.kata] : null, k = K?.k[s] ?? 1, g = S.gym.gear, f = K ? (k > 1 ? 1 + (k - 1) * (.3 + .7 * S.kt / 100) : s === 'kodomo' ? k : 1 - (1 - k) * .92) : 1; return f * (D.OPEN[S.pol.open].k[s] || 1) * (s === 'omo' ? (g.rack ? 1.35 : .8) : s === 'josei' ? (g.pila ? 1.5 : 1) * (1 + .1 * S.pol.cls) * (S.pol.open === 2 && !g.cam ? .72 : 1) * (S.pol.sou ? 1 : .86) : s === 'senior' ? (S.pol.open || S.pol.cls ? 1.1 : .8) * (1 + .12 * S.pol.cls) * (S.own.u.shinia ? 1.12 : 1) : s === 'gaku' ? (S.pol.u25 ? 1.45 : 1) : s === 'kodomo' ? (g.kids ? 1 : 0) : 1) * (S.pol.hiru && (s === 'senior' || s === 'josei') ? 1.12 : 1); };
export function demand(S, W) {
  const { mk, pol, lv } = S, r = (...k) => rnd(S.seed, S.m, 'dm', ...k), sea = SEA[month(S.m) - 1] * mget(S, 'dem') , out = {}, spend = {}, base = mix(S), c = S.cnt || count(S), sat = S.last ? S.last.sat : 50, bill = {}, N = nameFx(S), rel = Math.pow(townGyms(S) / Math.max(1, mk.R0), -.25);
  const zr = S.gym.tsubo / 80, OP = S.cfg.keep.includes('meibo') ? 1 : 1 + 1.2 * Math.exp(-S.m / 8), AZ = (zr > 1 ? Math.pow(zr, .3) : 1) * OP, CZ = Math.pow(zr, zr > 1 ? .42 : .2) * OP;   // 大きな店は、遠くからも来る。名簿なしの始まりは、「新しく開いた店」として見に来る
  const put = (ch, n, kx) => { const M = kx ? mix(S, kx) : base; for (const s in M) { const v = n * M[s] * fitK(S, s); if (v > 0) { (out[ch] ||= {}); out[ch][s] = (out[ch][s] || 0) + v; } } };
  for (const w of W) { put('map', w.vm * w.sm * sea * rel * AZ, w.k2); put('seo', w.vs * w.ss * sea * rel * AZ, w.k2); put('ai', w.va * w.sa * sea * AZ, w.k2); }
  const sg = .62 + .16 * S.gym.lv + (S.gym.gear.gaikan ? .5 : 0) + .85 * S.kan; put('kan', mk.T / 1000 * .03 * mk.L.vis * sg * sea * N.walk * OP);
  const word = (c.reg * .0082 + c.far * .002) * clamp((sat - 28) / 26, .15, 1.8) * (1 + 1.5 * lv.shokai / 100) * D.QUIT[pol.quit].rf * N.ref * (1 + .6 * S.fame) * (pol.kata ? 1 + .3 * S.kt / 100 : 1) * mget(S, 'word') * (1 + .5 * (1 - mk.u)); put('word', word * Math.pow(sea, .4), refMix(S, c));
  if (lv.sns > 0) put('sns', (S.fol * .0021 + lv.sns * .028) * (isTr(S, 'sns') ? 1.6 : 1) * Math.pow(mk.T / 84000, .3), { hatsu: 1, omo: 1.2, kaisha: .8, josei: 1.7, senior: .25, gaku: 1.8, kodomo: .8 });
  const ch = pol.ms.chira, cm = D.MEAS.chira; if (ch?.mode) { const n = cm.sheets[ch.plan], far = clamp(mk.T / 2.3 / n, .35, 1.15), fr = Math.pow(.93, Math.min(8, S.flags.chN || 0)); put('chira', n * .00052 * far * fr * sea * (.55 + .9 * r('ch')) * (pol.camp ? 1 + .12 * pol.camp : 1) * (S.gym.gear.gaikan ? 1.1 : 1), { hatsu: 1.1, omo: .4, kaisha: .6, josei: 1.2, senior: 2.1, gaku: .5, kodomo: 2.4 }); }
  const pt = pol.ms.port; if (pt?.mode && S.m - pt.since >= 1) put('port', [1.6, 4, 7.6][pt.plan] * clamp(1.9 - priceR(S), .3, 1.4) * Math.pow(mk.J0 / 150, .5) * sea, { hatsu: 1.2, omo: .9, kaisha: 1.2, josei: 1, senior: .4, gaku: 1.4 });
  for (const id of ['search', 'meta', 'gptads']) { const p = pol.ms[id]; if (!p?.mode) continue; const M = D.MEAS[id]; if (M.need && !can(S, M.need)) continue; const q = p.mode === 3 ? p.v.q : skillOf(S, id), cp = (id === 'search' ? 4500 : id === 'meta' ? 4900 : 8600 * Math.pow(.86, S.m / 12)) * infl(S.m, .03) * clamp(priceR(S), .75, 1.7), lim = mk.J0 * (id === 'gptads' ? .4 * aiShare(S.m) * 4 : .5), e = p.budget / cp * (.45 + .8 * q) * (.7 + .3 * clamp(lv.hp / 60)) * Math.pow(sea, .7) * clamp((S.rev.avg - 2.4) / 1.2, .4, 1.2), n = lim * (1 - Math.exp(-e / Math.max(1, lim))); bill[id] = n; put('ads', n, id === 'meta' ? { hatsu: 1.3, omo: .7, kaisha: .8, josei: 1.9, senior: .5, gaku: 1.1, kodomo: .8 } : { hatsu: 1.2, omo: 1, kaisha: 1.2, josei: 1, senior: .6, gaku: .9 }); }
  const bk = S.ex.g * .0034 * D.QUIT[pol.quit].back * (1 + .8 * lv.line / 100) * clamp((sat - 30) / 24, .2, 1.5) * sea + S.ex.b * .0012; put('back', bk);
  { const x = msum(S, 'closeIn'); if (x) put('kan', x); }
  let t = 0, wb = 0; for (const c in out) for (const s in out[c]) { t += out[c][s]; if (c === 'map' || c === 'seo' || c === 'ai') wb += out[c][s]; } const nT = ['meo', 'llmo', 'sns', 'review'].filter(x => isTr(S, x)).length + (S.flags.hpTr && lv.hp ? 1 : 0), C = (1.45 + 0.42 * Math.min(1.5, wb / (mk.J0 * 0.16)) + 0.2 * nT) * CZ * Math.sqrt(mk.J0 * sea), k = Math.pow(1 + Math.pow(t / C, 3), -1 / 3); for (const c in out) for (const s in out[c]) out[c][s] *= k;   // 街にいる「これから始める人」の数には、かぎりがある。地図・検索・AIで見つかる店ほど、その中の多くの人が来る
  return { out, bill, sea, k };
}
const refMix = (S, c) => { const o = {}; for (const s of D.KS) o[s] = (c.k[s] || 0) * D.KIND[s].ref / Math.max(.02, S.mk.w[s]); return o; };
/* その人たちが来る時間に、どれだけあふれているか */
export const crowdOf = (S, s) => { const c = S.last?.cr; if (!c) return 0; let x = 0; D.KIND[s].time.forEach((t, i) => { x += t * Math.max(0, c[i] - .68); }); return x; };
/* 来た人が、入会する割合 */
export function convOf(S, s, ch) {
  const { pol, own } = S, K = D.KIND[s], pr = priceR(S) * (s === 'gaku' && pol.u25 ? .74 : pol.hiru && (s === 'senior' || s === 'josei') ? .87 : 1), q = quality(S), T = D.TRI[pol.tri], cov = Math.min(1, (S.wk || work(S)).cov), nt = pol.nyu / 5500 * D.CAMP[pol.camp].nyu;
  let cheap = 0; for (const r of S.rv) if (r.st === 'open' && r.k === 'conv') cheap = Math.max(cheap, Math.exp(-r.d / 700) * clamp(1 - r.fee / pol.fee));
  const pl = (pol.hiru ? 1 : 0) + (pol.u25 ? 1 : 0) + (pol.kazoku ? 1 : 0), th = T.hr > .7 ? .72 + .28 * cov : 1;
  const b = clamp(.5 * th * D.QUIT[pol.quit].cv * D.LOCK[pol.lock].cv * Math.pow(campJ(S), .62) * Math.exp(-1.45 * K.fee * clamp(pr - 1, -.4, 1.4) - K.fee * Math.max(0, pr - 1.1)) * (1 + (q - 48) * .0072) * Math.exp(-4.2 * crowdOf(S, s)) * (own.u.outai ? 1.17 : 1) * (own.u.keiyaku ? 1.04 : 1) * (S.lv.hp > 20 ? 1.05 : .94) * (1 - .055 * (nt - .6) * K.fee) * (1 - .3 * cheap * K.fee * (s === 'omo' ? .3 : 1)) * (ch === 'word' || ch === 'back' ? 1.42 : ch === 'port' || ch === 'ads' ? .84 : ch === 'ai' ? 1.12 : 1) * (pl > 2 ? .95 : 1) * clamp(.55 + .13 * S.rev.avg, .8, 1.16) * (.55 + .45 * cov) * (pol.kata && (D.KATA[pol.kata].k[s] ?? 1) > 1.1 ? 1 + .22 * S.kt / 100 : 1) * mget(S, 'cv'), .02, .9); return 1 - Math.pow(1 - b, T.c);
}
/* 割引の効き目：1〜2か月は、よく効く。ずっと貼ってあるのぼりには、街の人が慣れる */
export const campJ = S => { const n = S.flags.cpN || 0, j = D.CAMP[S.pol.camp].j; return 1 + (j - 1) * clamp(1.24 - .12 * n, .1, 1); };
/* 会員になる（名簿に1行ふえる） */
export const PCH = { map: 0, seo: 0, ai: .12, sns: .08, word: .4, kan: .1, chira: -.05, port: -.32, ads: -.2, hojin: .12, back: .32 };
export function addMem(S, s, ch, o = {}) {
  const n = ++S.no, m = S.m, q = k => rn(S.seed, 902, n, k), P = S.pol, C = D.CAMP[P.camp], T = D.TRI[P.tri], K = D.KIND[s], cov = Math.min(1, (S.wk || work(S)).cov); let f = 1;
  if (s === 'gaku' && P.u25) f = 1 - D.PLAN.u25.off; else if (P.hiru && (s === 'senior' ? q(1) < .74 : s === 'josei' ? q(1) < .42 : s === 'hatsu' && q(1) < .1)) f = 1 - D.PLAN.hiru.off; else if (P.kazoku && ch === 'word' && q(1) < .34) f = .5;
  const e = { n, m0: m, s, h: clamp(72 + 9 * (q(2) - .5) * 2 + C.h + T.h + (ch === 'word' ? 5 : ch === 'port' || ch === 'ads' ? -4 : 0) + D.BAN[P.ban].h0 * cov + (o.h || 0), 20, 99), hb: ch === 'back' ? 34 : 0, p: clamp((q(3) + q(4) + q(5) - 1.5) * 2 + C.p + (PCH[ch] || 0) + (T.p) + (o.p || 0), -2.4, 2.4), v: 0, z: 0, ch, fr: ch === 'word' ? 1 : 0, t: 0, y: R10(P.fee * f), lk: D.LOCK[P.lock].mo ? m + D.LOCK[P.lock].mo : C.free ? m + C.free * 3 : 0 }; if (C.free) e.fz = m + C.free; if (o.c) e.c = o.c; if (f < 1) e.f = f; S.mem.push(e); return e;
}
/* 会員がやめる */
export function quitMem(S, L, why) { if (!L.length) return; const X = new Set(L.filter(e => !e.x)); S.mem = S.mem.filter(e => !X.has(e)); for (const e of X) { const bad = D.QUIT[S.pol.quit].mad * .55 + D.LOCK[S.pol.lock].mad * .3 + (e.z > 5 ? .1 : 0); if (rn(S.seed, S.m, e.n, 13) < bad) S.ex.b++; else S.ex.g++; } S.cnt = null; (S.quitE ||= []).push([why, X.size]); return X.size; }
/* 出来事などで、会員の熱を動かす f=えらぶ人、n=動かす幅 */
export const heat = (S, f, n) => { let c = 0; for (const e of S.mem) if (!e.x && f(e)) { e.h = clamp(e.h + n, 0, 100); if (n > 0 && e.z && e.h > 26) e.z = 0; c++; } S.cnt = null; return c; };
/* 幽霊会員に声をかけた時、どうなるか：もどる／思い出してやめる／返事なし */
export const wakeP = z => z <= 0 ? [.62, .02] : z === 1 ? [.5, .045] : z === 2 ? [.35, .085] : z === 3 ? [.24, .13] : z <= 6 ? [.155, .17] : z <= 12 ? [.095, .21] : [.05, .25];
export function callOne(S, e, k = 1, salt = 14) { if (e.x) return 'x'; const [a, b] = wakeP(e.z), x = rn(S.seed, S.m, e.n, salt), up = (.75 + .5 * S.own.mng) * (e.t || e.fr ? 1.3 : 1) * k; if (x < a * up) { e.h = clamp(Math.max(e.h, 44) + 12, 0, 92); e.z = 0; e.v = 3; e.cl = S.m; e.p = Math.min(2.4, e.p + .3); return 'back'; } if (x > 1 - b) return 'quit'; e.cl = S.m; return 'none'; }

/* ── 会員の1か月 ── */
const KTM = 6;                                                                          // 店がどれだけよくても、続けられる力は、これ以上は上がらない
/* その人たちが来たい時間のうち、開いている割合 */
export const accOf = (s, o) => { const T = D.KIND[s].time, b = D.OPEN[o].b; let a = 0, t = 0; for (let i = 0; i < 5; i++) { a += T[i] * b[i]; t += T[i]; } return a / t; };
const HZ = [0, .046, .082, .07, .056, .046, .046, .038, .038, .032, .032, .032, .032, .026, .026], QSEA = [1.02, .95, 1.18, 1.06, .95, .9, .94, .98, .97, 1, 1.12, 1.26], VSEA = [.96, .96, 1.04, 1.02, 1.03, 1.03, 1.05, .94, 1.01, 1.03, .98, .95];
export function threat(S) {                                                             // 近くに店ができた時の、引かれる力
  const o = { s: 0, k: {} }; for (const r of S.rv) { if (r.st !== 'open' && r.st !== 'new') continue; if (r.k === 'city') continue; const K = D.RIVAL[r.k], a = r.st === 'new' ? (r.op - S.m <= 3 ? .75 : .1) : S.m - (r.op ?? -99) < 4 ? 1 : S.m - (r.op ?? -99) < 10 ? .42 : .085, x = 1.4 * K.th * Math.exp(-r.d / 620) * clamp((S.pol.fee - r.fee) / S.pol.fee * 1.5 + .22, .06, 1.15) * a * (r.sale > S.m ? 1.35 : 1); for (const s of D.KS) o.k[s] = (o.k[s] || 0) + x * (K.k[s] ?? .7); o.s += x; } return o;
}
export function stepMem(S, W, G0) {
  const { pol, seed, gym } = S, m = S.m, mo = month(m), g = gym.gear, cov = Math.min(1, W.cov), cE = Math.pow(cov, 1.4), B = D.BAN[pol.ban], KO = D.KOE[pol.koe], Q = D.QUIT[pol.quit], K = pol.kata ? D.KATA[pol.kata] : null, kt = S.kt / 100, th = threat(S), N = nameFx(S), qk = mget(S, 'quit'), nt = S.flags.notice === m ? S.flags.noticeUp || .1 : 0, ks = Math.pow(cov, 1.2) * (1 + .5 * S.lv.line / 100) * (g.kiroku ? 1.18 : 1), cls = pol.cls, sea = QSEA[mo - 1], sat0 = S.last ? S.last.sat : 47, T = crew(S).filter(s => s.role !== 'uke'), cn = T.length + .8, res = { vs: {}, vis: 0, q: { reg: 0, far: 0, ghost: 0, new: 0 }, why: { move: 0, busy: 0, rival: 0, notice: 0, fade: 0, crowd: 0, fee: 0 }, wake: 0, wquit: 0, call: 0, list: [], back: 0, fall: 0, w4: [0, 0] }, keep = [], kT = {}, kC = {}, tn = { [-1]: 0 }, tc = { [-1]: tieCap(S, S.own) }, FP = fairP(S); for (const s of T) { tn[s.k] = 0; tc[s.k] = tieCap(S, s); } for (const e of S.mem) if (e.t) tn[e.t] = (tn[e.t] || 0) + 1;
  for (const s of D.KS) { const I = D.KIND[s]; const up = .25 * (G0.q - 47) + 8 * I.coach * (Math.min(1.1, W.pres) - .8) - 15 * Math.max(0, .94 - W.cov) + (K?.t[s] ? (K.t[s] < 0 ? K.t[s] : K.t[s] * (.35 + .65 * kt)) : 0) + 18 * (accOf(s, pol.open) - accOf(s, 0)) + (cls ? (s === 'senior' ? 2.6 : s === 'josei' ? 2 : s === 'hatsu' ? .9 : .2) * cls : 0) + (s === 'omo' && g.rack ? 7 : 0) + (s === 'josei' && g.pila ? 5 : 0) + (s === 'senior' && S.own.u.shinia ? 3 : 0) + (g.shower && s !== 'senior' ? 1.6 : 0) + (g.sauna ? 2 : 0) + (s === 'josei' && pol.man === 0 ? -3 : 0) + msum(S, 'T'); kT[s] = I.t + (up > 0 ? KTM * (1 - Math.exp(-up / KTM)) : up); const x = crowdOf(S, s); kC[s] = x; kT[s] -= 50 * x * (s === 'omo' ? 1.3 : s === 'senior' ? .9 : 1); }
  for (const e of S.mem) {
    if (e.x) { keep.push(e); e.z++; continue; } const q = k => rn(seed, m, e.n, k), I = D.KIND[e.s], a = m - e.m0;
    if (e.pz) { if (e.pz > m) { keep.push(e); continue; } e.pz = 0; if (q(9) < .44) { e.h = 50; e.z = 0; res.back++; } else { res.q.far++; res.why.busy++; res.list.push([e, 'pause']); continue; } }
    // 落ちつく所
    let t = kT[e.s] + 24 * e.p + (e.fr ? 6 * I.fr : 0) + (e.t ? 5.5 * I.coach : 0) + .08 * e.hb + (a < 3 ? 24 * B.k * cE * Math.sqrt(I.coach) : 0) - (e.y > pol.fee * 1.02 ? 2 : 0); if (e.z >= 2) t = Math.min(t * .12, 7); else if (e.z === 1) t -= 9;
    e.h = clamp(e.h + (t - e.h) * (t < e.h ? .32 : .12) + (q(1) - .5) * 11, 0, 100);
    if (a > 0 && q(15) < .105) { e.h *= .52; e.hb *= .6; e.sh = m; }                    // 仕事・けが・家のことで、ぱたっと足が止まる
    // 声かけ
    if (pol.koe && e.cl !== m) { if (e.z === 0 && e.v < 4 && a > 0) { if (q(2) < KO.far * ks) { e.h += (e.sh > m - 3 ? 14 : 4.5) * (e.t || e.fr ? 1.25 : 1); if (e.p < 1.2) e.p += .05; res.call++; } } else if (e.z === 1 || e.z === 2) { if (q(2) < KO.new * ks) { res.call++; const r = callOne(S, e, .9, 14); if (r === 'back') res.wake++; else if (r === 'quit') { res.wquit++; res.q.ghost++; res.why.notice++; res.list.push([e, 'call']); continue; } } } else if (e.z > 2 && KO.old && (e.cl == null || m - e.cl > 7) && q(2) < KO.old * ks) { res.call++; const r = callOne(S, e, .9, 14); if (r === 'back') res.wake++; else if (r === 'quit') { res.wquit++; res.q.ghost++; res.why.notice++; res.list.push([e, 'call']); continue; } } }
    // 来た回数
    const v = poi(18 * Math.pow(e.h / 100, 1.8) * VSEA[mo - 1] * (a === 0 ? .62 * (.72 + .45 * B.k * cE) : a === 1 ? .85 + .3 * B.k * cE : 1), q(3)); e.v = v; if (v) { e.z = 0; res.vs[e.s] = (res.vs[e.s] || 0) + v; res.vis += v; } else { if (e.z === 1) res.fall++; e.z++; e.h = Math.max(0, e.h - 5); } e.hb = clamp(e.hb + (v >= 8 ? 9 : v >= 4 ? 5 : v >= 2 ? 0 : -8), 0, 100);
    // はじめの4週に、8回来たか（来た人は8か月後も約9割、7回までの人は約6割がのこる）
    if (a === 0) e.w = v; else if (a === 1 && e.w != null) { e.w = e.w + .4 * v >= 8 ? -1 : -2; res.w4[0]++; if (e.w === -1) res.w4[1]++; } else if (a > 8 && e.w) delete e.w;
    if (!e.fr && v >= 3 && q(4) < .0125 * I.fr * (1 + .75 * cls + (g.plant ? .7 : 0) + (S.lv.shokai > 20 ? .3 : 0) + (pol.kata ? .5 * kt : 0)) * (pol.man === 2 ? 1.1 : 1)) e.fr = 1; if (!e.t && v >= 2 && q(5) < (.016 + (a < 3 ? [.01, .04, .2, .42][pol.ban] * cE : 0) + .008 * cls) * I.coach) { { const k = T.length && q(6) < T.length / cn ? T[Math.floor(q(7) * T.length)].k : -1; if (tn[k] < tc[k]) { e.t = k; tn[k]++; } } }
    // やめる
    let h = 0, w = 'fade'; if (a >= 1) {
      const mf = e.y > FP * 1.06 ? 1 + Math.min(2, (e.y / FP - 1.06) * 1.1 * I.fee) : 1;   // 店の良さに合う会費より、だいぶ高いと、やめる人がふえる
      const st = e.z >= 2 ? 2 : v >= 4 ? 0 : 1; if (e.lk > m) h = .0022; else { h = st === 0 ? (v >= 9 ? .0105 : .0135) / I.stay : e.z ? e.z >= 15 ? .019 : HZ[e.z] : .0255; h *= sea * (e.w === -1 ? .5 : e.w === -2 ? 1.85 : 1) * (st ? Q.hz : 1) * (e.fr ? .84 : 1) * (e.t ? .91 : 1) * (e.z < 2 ? clamp(1 + (50 - sat0) * .02, .74, 1.7) : 1) * qk * N.churn * (e.lk && e.lk === m ? 2.4 : 1) * (e.fz === m ? 2.1 : 1); if (kC[e.s] > .05) h *= 1 + Math.min(2.4, 4.8 * kC[e.s]) * (v ? 1 : .3); h *= mf; }
      if (e.s === 'gaku' && mo === 3) h += .13; if (e.s === 'kodomo' && mo === 3) h += .13; if (e.s === 'kaisha' && (mo === 3 || mo === 9)) h += .008;
      const x = th.k[e.s] * [.02, .062, .07][st] * (e.fr || e.t ? .45 : 1) * (e.lk > m ? .15 : 1), y = nt ? [.014, .05, .15][st] * (.5 + nt * 5) * (e.y0 && e.y > e.y0 ? 1 : .3) : 0; h += x + y + (e.lk > m ? 0 : .0028); if (q(8) < h) { const z = q(10) * h; w = z < x ? 'rival' : z < x + y ? 'notice' : mf > 1 && q(16) < (mf - 1) / mf ? 'fee' : st === 0 ? (kC[e.s] > .1 && q(11) < Math.min(.75, 2.6 * kC[e.s]) ? 'crowd' : 'move') : st === 1 ? 'busy' : 'fade'; if (pol.pause && w !== 'rival' && st < 2 && q(12) < .3) { e.pz = m + 3; keep.push(e); continue; } res.q[a <= 3 ? 'new' : st === 0 ? 'reg' : st === 1 ? 'far' : 'ghost']++; res.why[w]++; res.list.push([e, w]); continue; }
    } if (e.y0) delete e.y0; keep.push(e);
  }
  for (const [e, w] of res.list) { const bad = Q.mad * (S.own.u.keiyaku ? .55 : 1) * (e.z > 1 ? .5 : .3) + D.LOCK[pol.lock].mad * .3; if (rn(seed, m, e.n, 13) < bad) { S.ex.b++; res.mad = (res.mad || 0) + 1; } else S.ex.g++; } S.mem = keep; S.ex.g *= .994; S.ex.b *= .994; S.cnt = null; return res;
}

/* ── 操作（記録して、あとで同じ運のまま計算し直せる） ── */
export function act(S, a, silent) {
  const [t, x, y] = a; let ok = true; if (S.over) return false; S.tick = (S.tick || 0) + 1; S.wk = null;
  if (t === 'pol') ok = policy(S, x, y);
  else if (t === 'hire') { if (!D.ROLES[x] || (y !== 'off' && (!D.HIRE[y]?.p[x] || (D.HIRE[y].need && !can(S, D.HIRE[y].need))))) ok = false; else S.pol.hire[x] = y; }
  else if (t === 'offer') { if (!D.ROLES[x]?.w) ok = false; else S.pol.w[x] = clamp(R1000(y), minWage(S, x), 700000); }
  else if (t === 'words') { const L = [...new Set(x)].filter(k => words(S).includes(k)).slice(0, 3); if (!L.length) ok = false; else S.pol.words = L; }
  else if (t === 'ms') ok = setMeas(S, x, y || { mode: 0 }); else if (t === 'st') ok = study(S, x, y); else if (t === 'crs') ok = course(S, x);
  else if (t === 'eq') ok = buy(S, x, y); else if (t === 'take') ok = take(S, x, y); else if (t === 'no') S.cand = S.cand.filter(c => c.id !== x);
  else if (t === 'feeall') ok = feeAll(S); else if (t === 'call') ok = callMem(S, x);
  else if (t === 'fire') { const s = S.staff.find(c => c.id === x); if (s) { leave(S, s); if (s.wage) pay(S, s.wage, 'やめてもらう人への手当'); S.wr -= 6; S.staff.forEach(z => { z.mood = clamp(z.mood - 9, 0, 100); }); } else ok = false; }
  else if (t === 'raise') { const s = S.staff.find(c => c.id === x); if (s && s.wage) { s.wage += y; s.mood = clamp(s.mood + 12, 0, 100); s.ind = Math.max(0, (s.ind || 0) - 6); } else ok = false; }
  else if (t === 'up') { if (S.flags.upAll > S.m - 3 || !S.staff.some(s => s.wage)) ok = false; else { S.flags.upAll = S.m; S.staff.forEach(s => { s.wage = R1000(s.wage * (1 + x / 100)); s.mood = clamp(s.mood + 3 * x, 0, 100); }); } }
  else if (t === 'rest') { if (S.m - (S.flags.rest ?? -9) < 6 || [1, 4].includes(month(S.m))) ok = false; else { S.flags.rest = S.m; hpAdd(S, 24); S.flags.kyuA = S.m; S.staff.forEach(s => { s.mood = clamp(s.mood + 6, 0, 100); }); } }
  else if (t === 'loan') ok = borrow(S, x, y); else if (t === 'resche') ok = resche(S); else if (t === 'due') ok = splitDue(S); else if (t === 'two') ok = x === 'close' && twoClose(S); else if (t === 'yachin') ok = askRent(S); else if (t === 'name') ok = rename(S, x); else if (t === 'talk') { hpAdd(S, -1); S.flags['tk' + x] = 1; }
  else if (t === 'ask') { const e = S.ev.find(e => e.id === x && !e.sel); if (e && !e.asked) { e.asked = 1; EVENTS[x].ask?.f(S, e); } else ok = false; }
  else if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); if (e) { const c = EVENTS[x].c(S, e); e.sel = 1; e.pick = y; const z = c[Math.min(y, c.length - 1)]; e.res = z.f ? z.f(S, e, (...k) => rnd(S.seed, S.m, 'e' + x, ...k)) || '' : ''; } else ok = false; }
  S.tick++; S.wk = null; S.cnt = null; if (ok && !silent) S.log.push([S.m, a]); return ok;
}
/* 名簿から1人えらんで、あなたが電話する（1か月に5人まで） */
export const CALLS = 5, callsLeft = S => Math.max(0, CALLS - (S.flags.callM === S.m ? S.flags.callN || 0 : 0));
function callMem(S, n) {
  const e = S.mem.find(e => e.n === n); if (!e || e.x || e.pz || e.cl === S.m || !callsLeft(S) || S.own.hp < 4) return false; if (S.flags.callM !== S.m) { S.flags.callM = S.m; S.flags.callN = 0; } S.flags.callN++; hpAdd(S, -1.2);
  const r = callOne(S, e, 1.25, 15); S.said1 = { n, r, z: e.z }; if (r === 'quit') { quitMem(S, [e], 'call1'); (S.callQ ||= []).push(e.y); } return true;
}
/* 今いる会員の会費も、新しい額にする。お知らせの紙がとどくと、忘れていた人も思い出す */
function feeAll(S) { const f = S.pol.fee; let n = 0, up = 0; for (const e of S.mem) { const y = R10(f * (e.f || 1)); if (y !== e.y) { n++; up += y / e.y - 1; e.y0 = e.y; e.y = y; } } if (!n) return false; up /= n; S.flags.notice = S.m; S.flags.noticeUp = Math.max(.02, up); if (up < 0) for (const e of S.mem) delete e.y0; S.flags.up = S.m; return true; }
export const oldFee = S => { let n = 0, d = 0; for (const e of S.mem) { const y = R10(S.pol.fee * (e.f || 1)); if (y !== e.y) { n++; d += y - e.y; } } return { n, d }; };
function policy(S, k, v) {
  const P = S.pol; if (P[k] === undefined || typeof P[k] === 'object') return false;
  if (k === 'fee') { v = clamp(Math.round(v / 100) * 100, 2000, 40000); if (v === P.fee) return false; }
  if (k === 'nyu') v = clamp(Math.round(v / 1100) * 1100, 0, 33000); if (k === 'teiin') v = Math.max(0, v | 0);
  if (['camp', 'lock', 'quit', 'ban', 'koe', 'tri', 'open', 'sou', 'cls', 'per', 'man', 'liv'].includes(k)) { const L = { liv: D.LIV, camp: D.CAMP, lock: D.LOCK, quit: D.QUIT, ban: D.BAN, koe: D.KOE, tri: D.TRI, open: D.OPEN, sou: D.SOU, cls: D.CLS, per: D.PER, man: D.MAN }[k]; if (!L[v] || v === P[k] || (L[v].need && !can(S, L[v].need))) return false; if (k === 'open') heat(S, e => e.s !== 'kodomo' && rn(S.seed, S.m, e.n, 6) < 1.1 * (accOf(e.s, P.open) - accOf(e.s, v)), -24); }
  if (k === 'kata') { if (v === P.kata) return false; if (v) { const K = D.KATA[v]; if (!K || !K.need.every(n => can(S, n)) || S.cash < K.cost) return false; pay(S, K.cost, `「${K.s}」になる用意`); S.kt = P.kata ? 4 : 8; S.flags.kata = S.m; if (v === 'josei') { const L = S.mem.filter(e => !e.x && (e.s === 'omo' ? rn(S.seed, S.m, e.n, 5) < .9 : e.s === 'kaisha' ? rn(S.seed, S.m, e.n, 5) < .62 : e.s === 'gaku' ? rn(S.seed, S.m, e.n, 5) < .55 : e.s === 'josei' || e.s === 'kodomo' ? 0 : rn(S.seed, S.m, e.n, 5) < .45)); quitMem(S, L, 'josei'); } } else S.kt = 0; }
  P[k] = v; return true;
}
function setMeas(S, id, p) {
  const M = D.MEAS[id], cur = S.pol.ms[id]; if (!M) return false;
  if (p.mode && ((M.need && !can(S, M.need)) || (p.mode === 1 && M.noself && !M.plans) || (p.mode === 2 && (!M.staff || !webBest(S))) || (p.mode === 3 && ((!M.pro && !M.ad) || !p.v)) || p.mode > 3)) return false;
  if (cur && cur.mode === 3 && cur.v.lock > 1 && !M.once) { const left = cur.since + cur.v.lock - S.m; if (left > 0 && (p.mode !== 3 || p.v.name !== cur.v.name)) pay(S, Math.round(left * cur.v.fee * .5), `${M.n}の契約を途中でやめたお金`); }
  if (!p.mode) { delete S.pol.ms[id]; return true; }
  const q = { mode: p.mode, since: cur && cur.mode === p.mode && (p.mode !== 3 || (p.v && cur.v && p.v.name === cur.v.name)) ? cur.since : S.m, budget: M.ad ? clamp(p.budget || M.min, M.min, M.max) : 0, plan: p.plan ?? 1 };
  if (p.mode === 3) q.v = p.v.q != null ? p.v : vendor(S, id, p.v.slot, p.v.epoch);
  if (M.once) {
    if (S.flags.hpNew || (S.lv.hp > 30 && !p.redo)) return false;
    if (p.mode === 1) { pay(S, M.selfCost, 'ホームページ作成サービスの代金'); hpAdd(S, -M.self); S.flags.hpNew = { m: S.m + 2, q: 20 + 44 * skillOf(S, id), mon: 2500, by: 0 }; }
    else { if (S.cash < q.v.fee) return false; pay(S, q.v.fee, `ホームページ制作（${q.v.name}）`); S.flags.hpNew = q.v.tr ? { m: S.m + 1, q: 100, mon: q.v.mon, by: 1, tr: 1 } : { m: S.m + 3, q: 34 + 60 * q.v.q, mon: q.v.mon, by: q.v.q }; }
    return true;
  }
  if (id === 'llmo' && q.v?.tr) for (const k in D.TR.ms.llmo.inc) if (S.pol.ms[k]?.v?.tr) delete S.pol.ms[k];
  S.pol.ms[id] = q; return true;
}
function study(S, id, on) { const A = D.STUDY[id]; if (!A) return false; if (!on) { if (!S.pol.st[id]) return false; delete S.pol.st[id]; return true; } if (S.pol.st[id] || S.cash < A.once) return false; if (A.once && !S.flags['in_' + id]) pay(S, A.once, `${A.n}：はじめのお金`); S.flags['in_' + id] = 1; S.pol.st[id] = { since: S.m, q: A.luck ? rnd(S.seed, 'juku', S.m) : 0 }; return true; }
function course(S, k) { const C = D.COURSE[k]; if (!C || S.own.u[k] || S.proj.some(p => p.k === k) || S.proj.length >= 2 || (C.cost && S.cash < C.cost)) return false; if (C.cost) pay(S, C.cost, C.n); S.proj.push({ k, end: S.m + C.mon }); return true; }

/* ── 設備 ── 値段は、広さで変わる */
const ESC = { rack: .55, run: .3, studio: .45, pila: .3, kobeya: .2, kids: .2, shower: .5, sauna: .35, kagi: .15, cam: .45, aed: 0, kiroku: .3, floor: .8, led: .9, plant: .4, gaikan: .4 };
export const price4 = (S, id) => { const n = S.gym.tsubo, up = infl(S.m, .026); return R1E4(up * (id === 'renew' ? D.LEVELS[Math.min(3, S.gym.lv + 1)].per * D.SIZES[S.cfg.size].mach : id === 'repair' ? 215 * S.gym.wear * n * (1 + clamp((S.m - (S.gym.rn ?? S.m - 24)) / 72, 0, 1.2)) : D.EQUIP[id].cost * Math.pow(n / 80, ESC[id] ?? 0))); };
export const leaseFee = c => R100(c * .0186), LEASE = 60;                                // 5年リースの月額
export const hojoOn = S => (S.flags.hojo ?? -1) >= S.m && (S.flags.hojoN || 0) > 0;     // 補助金に選ばれている間
export const subOf = (S, id) => { const E = D.EQUIP[id]; return hojoOn(S) && id !== 'repair' ? Math.min(S.flags.hojoN, R1E4(price4(S, id) * (E.sub || .5))) : 0; };
export function eqOK(S, id) { const s = S.gym, E = D.EQUIP[id]; if (!E) return 'no'; if (id === 'renew') return s.lv >= 3 ? 'max' : S.koji.length ? 'koji' : ''; if (id === 'repair') return s.wear < 14 && !s.brk ? 'max' : ''; if (s.gear[id]) return 'have'; if (E.need && !can(S, E.need)) return 'need'; return ''; }
function buy(S, id, how) {
  const s = S.gym, E = D.EQUIP[id]; if (!E || eqOK(S, id)) return false; const c = price4(S, id), ls = how === 'lease' && E.lease, ln = how === 'loan'; if (!ls && !ln && S.cash < c) return false; if (ln && loanMax(S, 'setsu') < c) return false;
  if (ln) { S.loans.push({ k: 'setsu', b: c, p: c, r: .036, n: 84, g: 3, name: `${E.s}（公庫から）` }); S.cash += c; S.once.push([`${E.s}のために、借りたお金`, c]); }
  const sb = ls ? 0 : subOf(S, id); if (sb) { S.recv.push({ m: S.m + 8, n: sb, label: `補助金（${E.n}）` }); S.flags.hojoN -= sb; }
  if (id === 'renew') { s.lv++; s.rn = S.m; s.wear = Math.max(5, s.wear - (s.lv > 1 ? 44 : 22)); s.brk = 0; s.mach = Math.max(s.mach, D.SIZES[S.cfg.size].mach); if (s.lv > 1) { S.leases = S.leases.filter(l => l.k !== 'mach'); S.koji.push({ k: id, to: S.m + 1 }); } S.flags.photo = S.m + 12; } else if (id === 'repair') { s.wear = Math.max(8, s.wear - 32); s.brk = 0; } else { s.gear[id] = S.m + 1; if (id === 'rack' || id === 'run') s.mach += 1; }
  if (c > 1e6 && !ls) s.inv = (s.inv || 0) + c - sb; if (ls) S.leases.push({ k: id, n: E.s, fee: leaseFee(c), to: S.m + LEASE }); else pay(S, c, E.n); return true;
}

/* ── お金を借りる・返すのを待ってもらう ── */
export const SOC = 1.155, LIVE = 240000, ELEC = 2100;                                 // 電気と水：1坪で1か月2,100円（大きなチェーンは電気だけで約2,400円）
const opY = (S, n = 12) => { const h = S.hist.slice(-n); return h.length ? h.reduce((a, b) => a + b.oper, 0) / h.length : 0; };
export const loanSum = S => S.loan.b + S.loans.reduce((a, l) => a + l.b, 0);
export function loanMax(S, k) {
  const held = S.loan.hold > S.m, y = opY(S);
  if (k === 'family') return S.flags.family ? 0 : 1500000;
  if (k === 'biz') { const v = Math.floor((3000000 - S.loans.filter(l => l.k === 'biz').reduce((a, l) => a + l.b, 0)) / 1e5) * 1e5; return v >= 2e5 ? v : 0; }
  if (S.hist.length < 6 || (held && !S.own.u.saisei)) return 0; const cap = Math.max(0, y * 12 * (S.own.u.saisei ? 8 : 5.5) - (loanSum(S) - S.debt0 * .5)) * clamp(.4 + S.bank / 90, .3, 1.35);
  if (k === 'setsu') return clamp(R1E4(cap), 0, 1e8); return S.flags.kouko > S.m - 8 ? 0 : clamp(R1E4(Math.min(cap, S.hist.slice(-12).reduce((a, b) => a + b.sales, 0) / Math.min(12, S.hist.length) * 2)), 0, 2e7);
}
function borrow(S, k, n) {
  n = Math.min(+n || Infinity, loanMax(S, k)); if (!(n > 0)) return false;
  if (k === 'family') { S.flags.family = 1; S.loans.push({ k, b: n, p: n, r: 0, n: 60, g: 12, name: '親せきから借りたお金' }); } else if (k === 'biz') S.loans.push({ k, b: n, p: n, r: .148, n: 36, g: 0, name: 'ビジネスローン（年14.8%）' });
  else { S.flags.kouko = S.m; S.loans.push({ k: 'un', b: n, p: n, r: .0385, n: 72, g: 3, name: '運転資金の借入（公庫・信用金庫）' }); }
  gain(S, n, '借りたお金'); return true;
}
/* 元金を1年待ってもらう。そのあいだは、新しく借りられない */
/* 1回目は、まず通る。つぎからは、通帳に余裕がない時だけ。4回まで */
export const rescheNo = S => { const k = S.flags.rs || 0; return S.flags.rsNo ? 'no' : k > 3 ? 'kai' : k && S.cash > fixedCost(S) * 2.5 ? 'rich' : ''; };
export const canResche = S => !(S.loan.hold > S.m) && S.loan.b > 0 && !rescheNo(S);
/* 前の会社に、残りのお金を12回に分けてもらう */
export const dueOf = S => S.recv.find(x => x.due);
function splitDue(S) { const d = dueOf(S); if (!d) return false; S.recv = S.recv.filter(x => x !== d); const n = R1000(-d.n * 1.02 / 12); for (let i = 0; i < 12; i++) S.recv.push({ m: Math.max(S.m, d.m) + i, n: -n, label: `引きつぎのお金の、分けた分（${i + 1}／12）` }); hpAdd(S, -3); return true; }
/* 家賃を下げてもらう相談。計画の紙があると、通りやすい。だめなら、1年は話を聞いてもらえない */
export const canRent = S => S.m >= 1 && !(S.flags.rentM > S.m - (S.flags.rentOK ? 36 : 12));
export const rentP = S => clamp(.34 + (S.own.u.saisei ? .26 : 0) + (S.cfg.loc === 'eki' ? -.1 : S.cfg.loc === 'shote' || S.cfg.loc === 'soko' ? .1 : 0) + (S.mk.u < .4 ? .12 : 0) - .2 * (S.flags.rentOK || 0), .08, .85);
function askRent(S) { if (!canRent(S)) return false; S.flags.rentM = S.m; hpAdd(S, -4); if (rnd(S.seed, S.m, 'rent') < rentP(S)) { const d = .07 + .06 * rnd(S.seed, S.m, 'rentd'); S.rk = (S.rk || 1) * (1 - d); S.flags.rentOK = (S.flags.rentOK || 0) + 1; S.saidR = { ok: 1, d }; } else { S.flags.rentOK = 0; S.saidR = { ok: 0 }; } return true; }
function resche(S) { if (!canResche(S)) return false; S.loan.hold = S.m + 12; S.flags.rs = (S.flags.rs || 0) + 1; S.flags.rsM = S.m; S.bank = clamp(S.bank - 8, 0, 100); hpAdd(S, -4); return true; }
/* ── 2つ目の店（5年目からの決断） ── 開いてしばらくは赤字。1つ目の店が、あなたなしで回るほど、うまくいく。数字はゲームの設定 */
const TWOW = '2つの店を、行ったり来たり';
export const twoPlan = S => { const c = R1E4(2.6e7 * infl(S.m, .02) * Math.pow(S.mk.wage / 1100, .5)), v = R1E4(c * .42); return { c, v, b: c - v }; };
export const twoMgr = S => S.staff.filter(s => s.role === 'sen' && s.wage && !s.me && s.yrs >= 1.5 && s.start <= S.m && S.leaving?.id !== s.id).sort((a, b) => b.skill + b.yrs * 3 - a.skill - a.yrs * 3)[0];
export const twoReady = (S, s) => { const c = S.cnt || count(S); return .47 + .3 * S.own.mng + .17 * c.reg / Math.max(1, c.n) + .12 * (S.pol.kata ? S.kt / 100 : 0) + (S.own.u.shikumi ? .05 : 0) + (s ? .2 * s.skill / 100 + .05 * Math.min(1, s.yrs / 5) : .04 + .08 * S.own.hp / 100); };
export function twoOpen(S, id) {
  if (S.two) return false; const P = twoPlan(S), s = id ? S.staff.find(x => x.id === id) : null, q = twoReady(S, s) + (rnd(S.seed, 'two', 1) - .5) * .4;
  S.two = { m0: S.m + 3, n: 0, K: Math.round(330 * q * clamp(Math.pow(S.mk.J0 / 130, .12), .86, 1.1)), rent: Math.round(rentOf(S) / S.gym.tsubo * 57), fee: Math.min(S.pol.fee, fairP(S) * 1.05) * .97, i0: infl(S.m, .02), keep: s ? { ...s } : null, by: s ? s.name : '', v: 0, sum: 0, h: [] };
  pay(S, P.v, '2つ目の店の、はじめのお金'); S.loans.push({ k: 'two', b: P.b, p: P.b, r: .034, n: 84, g: 4, name: '2つ目の店を出した借金' });
  if (s) { S.staff = S.staff.filter(z => z !== s); for (const e of S.mem) if (e.t === s.k) { e.t = 0; e.h = clamp(e.h - 4, 0, 100); } } else mod(S, 'own', .68, 30, TWOW);
  return true; }
export const twoOut = S => R1E4(4.2e6 * infl(S.m, .02)), twoPrice = S => R1E4(clamp(S.two.v * 24, 0, 2.5e7) + 7e6);
/* たたむ（gv なら、店長にゆずる） */
export function twoClose(S, gv) {
  const T = S.two; if (!T || T.end != null) return false; T.end = S.m; S.mods = S.mods.filter(x => x.why !== TWOW);
  if (gv) { const l = S.loans.find(x => x.k === 'two'), b = l ? l.b : 0; T.gave = 1; S.loans = S.loans.filter(x => x !== l); const v = twoPrice(S) - b; if (v >= 0) gain(S, v, '2つ目の店をゆずった、のこりのお金'); else pay(S, -v, '2つ目の店の借金の、たりない分'); return true; }
  pay(S, twoOut(S), '2つ目の店を、たたむお金'); S.gym.wear = clamp(S.gym.wear - 10, 0, 100); if (T.keep) S.staff.push({ ...T.keep, start: S.m, yrs: T.keep.yrs + Math.max(0, S.m - T.m0) / 12, mood: clamp(T.keep.mood - 6, 0, 100) }); return true; }
function twoStep(S) {
  const T = S.two; if (!T || T.end != null || S.m < T.m0) return; const a = S.m - T.m0, I = infl(S.m, .02) / T.i0; T.n = Math.max(0, T.n + (T.K - T.n) * (a < 2 ? .2 : .092) * SEA[month(S.m) - 1] + (rnd(S.seed, S.m, 'twon') - .5) * 8);
  const v = T.n * T.fee * .95 * Math.pow(1.018, a / 12) - (T.rent + 1.2e6 * S.mk.wage / 1100 + 6e5) * I; T.v = R1000(v > 0 ? v * .78 : v); T.sum += T.v; T.h.push([Math.round(T.n), T.v]); if (T.v >= 0) gain(S, T.v, '2つ目の店の、もうけ'); else pay(S, -T.v, '2つ目の店の、たりない分'); }
/* その月に返す元金 */
export const prinOf = (l, m) => l.b <= 0 || l.hold > m || m - (l.t0 ?? m) < (l.g || 0) ? 0 : Math.min(l.b, l.p / l.n);

/* ── 人 ── */
export const minWage = (S, k) => R1000(S.mk.wage * Math.pow(1.04, Math.floor((S.m + 6) / 12)) * D.ROLES[k].h);
/* その先生についている会員 */
export const tieCap = (S, s) => Math.round(s.me ? 44 * clamp(s.sid / 55, .4, 1.4) : (s.role === 'gyo' ? 26 : 60) * clamp(.55 + .008 * s.skill, .7, 1.35));
export const tied = (S, s) => S.mem.filter(e => e.t === s.k);
export function leave(S, s, o = {}) {
  S.staff = S.staff.filter(z => z !== s); if (s.role === 'uke') return { n: 0 }; const L = tied(S, s), go = L.filter(e => rn(S.seed, S.m, e.n, 11) < (o.rate ?? (s.role === 'gyo' ? .42 : .1))); quitMem(S, go, 'sensei'); for (const e of S.mem) if (e.t === s.k) { e.t = 0; e.h = clamp(e.h - 9, 0, 100); } if (S.pol.kata === 'koshi') S.kt *= .6; return { n: go.length, all: L.length };
}
/* 先生が、近くに小さなジムを開く */
export function indep(S, s, o = {}) {
  const x = leave(S, s, { rate: o.rate ?? .38 }), r = (...k) => rnd(S.seed, 'ind', s.id, ...k), id = 'x' + (S.deshi.length + 1), R = V.make(S, id, 'ex', {}, 1);
  R.st = 'new'; R.op = S.m + (o.wait ?? 2); R.d = 350 + Math.round(110 * r('d')) * 10; R.q = clamp(s.skill + 6, 50, 94); R.ex = id; R.hp = 72; R.mem = 8 + x.n; S.rv.push(R);
  const d = { id, sid: s.id, name: s.name, g: s.g, face: s.face, role: s.role, age: s.age, m: S.m, rel: o.rel ?? 0, st: 'open', shop: R.n }; S.deshi.push(d); S.flags.ind = (S.flags.ind || 0) + 1; return { ...x, d };
}
export function yes(S, c, add = 0) { if (c.role === 'gyo') return .8; const w = (c.wage + add) / wageNow(S, c.role, c.yrs), b = { hari: .8, hello: .62, site: .58, sns: .7, gakko: .62, agent: .62, friend: .9 }[c.src] ?? .6; return clamp(b + (w - 1) * 2.2 + (S.wr - 50) * .007, .05, .97); }
function take(S, id, add = 0) {
  const c = S.cand.find(c => c.id === id); if (!c) return false; S.cand = S.cand.filter(z => z !== c); add = add | 0;
  if (rnd(S.seed, S.m, 'yes', id) > yes(S, c, add)) { S.said = { ok: 0, name: c.name, role: c.role, id }; S.flags.no = (S.flags.no || 0) + 1; return true; }
  const wage = c.wage ? c.wage + add : 0, s = { ...c, wage, start: S.m + (c.src === 'friend' || c.role === 'gyo' ? 0 : 1), since: S.m, mood: 70, ind: 0, k: ++S.sk }; if (c.fee) pay(S, c.fee, '人材紹介の手数料');
  if (wage) S.staff.filter(z => z.role === c.role && z.skill >= c.skill && z.wage < wage * .97).forEach(z => { z.mood = clamp(z.mood - 7, 0, 100); S.gyaku = 1; }); S.staff.push(s); S.pol.hire[c.role] = 'off'; if (c.role === 'gyo') for (let i = 0; i < c.own; i++) { const e = addMem(S, pick(['hatsu', 'josei', 'kaisha'], rnd(S.seed, 'gy', id, i)), 'word', { h: 8 }); e.t = s.k; e.hb = 40; } S.said = { ok: 1, name: c.name, role: c.role, id, to: s.start }; return true;
}

/* ── 出来事 ── */
function genEvents(S) {
  const out = [], ease = S.m < 24 ? 1 : S.m < 48 ? .85 : .7; if (S.over) return out;
  for (const id in EVENTS) { const e = EVENTS[id]; if (e.x || (e.once && S.done[id] != null)) continue; if (S.done[id] != null && S.m - S.done[id] < (e.cool || 8)) continue;
    let p = e.p(S); if (!e.pri && p < 1) p *= ease; if (p > 0 && rnd(S.seed, S.m, 'ev', id) < p) out.push({ id, w: rnd(S.seed, S.m, 'evw', id) - (e.pri || 0) }); }
  out.sort((a, b) => a.w - b.w); const r = out.slice(0, 2); for (const id in EVENTS) { const e = EVENTS[id]; if (e.x && (S.done[id] == null || !e.once && S.m - S.done[id] >= (e.cool || 6)) && !r.some(q => EVENTS[q.id].x) && e.p(S)) r.unshift({ id }); }
  return r.filter((e, i) => { const E1 = EVENTS[e.id]; if (i && !(E1.p(S) > 0)) return false; const d0 = S.done[e.id]; S.done[e.id] = S.m; e.kai = (S.evN?.[e.id] || 0) + 1;
    try { if (E1.init) E1.init(S, e, (...k) => rnd(S.seed, S.m, 'i' + e.id, ...k)); E1.t(S, e); if (!E1.c(S, e).length) throw new Error('選ぶものがない ' + e.id); (S.evN ||= {})[e.id] = e.kai; return true; } catch (x) { if (typeof globalThis.STRICT === 'function') globalThis.STRICT(e.id, x); else if (globalThis.STRICT) throw x; if (d0 == null) delete S.done[e.id]; else S.done[e.id] = d0; return false; } });   // 1つの出来事がこわれても、ゲームは止めない
}
/* 会社の税金（おおよそ）。昔の赤字があるうちは、ほとんどかからない */
export function taxOf(S, p) { if (p <= 0) { S.tax.loss += -p; return 70000; } const u = Math.min(S.tax.loss, p); S.tax.loss -= u; p -= u; return Math.round(70000 + p * (p > 8e6 ? .3 : .23)); }

/* ── 1か月すすめる ── */
const ELE = [1.12, 1.1, .96, .86, .9, 1.02, 1.26, 1.34, 1.12, .9, .92, 1.08];
export function step(S) {
  if (S.over) return null;
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], d = typeof E.auto === 'function' ? E.auto(S, e) : E.auto ?? E.c(S, e).length - 1; act(S, ['ev', e.id, d], true); }
  const { mk, gym, pol, own, lv, rev } = S, m = S.m, mo = month(m), r = (...k) => rnd(S.seed, m, ...k), t = m / 12, last = S.last, spend = {}, news = S.news.splice(0), g = gym.gear, u = own.u; S.tick = (S.tick || 0) + 1;
  S.aiS = aiShare(m); S.koji = S.koji.filter(k => k.to > m); for (const x of S.recv) if (x.m === m) gain(S, x.n, x.label); S.recv = S.recv.filter(x => x.m > m);
  // 集客のしかけの力
  if (S.flags.hpNew && S.flags.hpNew.m <= m) { const h = S.flags.hpNew; lv.hp = Math.max(lv.hp * .6, h.q); S.flags.hpMon = h.mon; S.flags.hpTr = h.tr || 0; S.flags.hpNew = null; news.push(['hp', '', 'ホームページが、公開されました。']); } if (lv.hp) lv.hp = Math.max(4, lv.hp - (S.flags.hpTr ? 0 : .34));
  for (const id of ['meo', 'review', 'seo', 'llmo', 'sns', 'line', 'shokai', 'hojin']) {
    const M = D.MEAS[id], E = eff(S, id), p = E.p;
    if (E.k) lv[id] = Math.min(100, lv[id] + M.grow * 3.2 * E.k * Math.max(.2, 1 - lv[id] / 118));
    else if (p && p.mode && !(M.need && !can(S, M.need))) { const q = qual(S, id), cap = 100 * (.22 + .78 * q), age = m - p.since, k = age < (M.wait || 0) ? .3 : 1; lv[id] = lv[id] > cap ? Math.max(cap, lv[id] - M.decay * .5) : Math.min(cap, lv[id] + M.grow * (.35 + .9 * q) * k * Math.max(.12, 1 - lv[id] / cap)); if (p.mode === 1) own.sk[id] = Math.min(.36, (own.sk[id] || 0) + .011); }
    else lv[id] = Math.max(id === 'meo' ? 5 : 0, lv[id] - M.decay);
  }
  const kp = pol.ms.kanban; S.kan += ((kp?.mode ? [.35, .7, 1.05][kp.plan] : 0) - S.kan) * (kp?.mode ? .25 : .1);
  if (pol.kata) S.kt = kataOK(S, pol.kata) ? Math.min(100, S.kt + (2.1 + 1.2 * lv.sns / 100 + 1 * lv.review / 100 + .8 * lv.seo / 100 + .8 * lv.llmo / 100) * Math.max(.25, 1 - S.kt / 120)) : Math.max(0, S.kt - 3);
  // 学び
  for (const p of [...S.proj]) if (m + 1 >= p.end) { S.proj.splice(S.proj.indexOf(p), 1); u[p.k] = 1; if (p.k === 'saisei') { S.bank = clamp(S.bank + 16, 0, 100); own.mng = Math.min(.9, own.mng + .05); } news.push(['study', '', `「${D.COURSE[p.k].n}」が、おわりました。`]); }
  own.sid = Math.min(92, own.sid + .06 + (pol.st.sensei ? .26 : 0)); if (pol.mk) own.web = Math.max(own.web, Math.min(.62, own.web + .014)); if (pol.st.juku) own.mng = Math.min(.86, own.mng + (pol.st.juku.q > .45 ? .007 : .001)); own.mng = Math.min(.8, own.mng + .0012); S.fame = clamp(S.fame - .0035 + (pol.st.shoten ? .0028 : 0));
  // 見に来た人 → 入会
  S.cnt = count(S); S.wk = work(S); const W = wordTable(S), G0 = goodness(S), DM = demand(S, W), look = {}, join = {}, jk = {}, jc = {}; if (pol.ms.chira?.mode) S.flags.chN = (S.flags.chN || 0) + 1; else if (S.flags.chN) S.flags.chN = Math.max(0, S.flags.chN - 1.5); let lookN = 0, joinN = 0, nyuS = 0, full = 0; if (pol.camp) S.flags.cpN = (S.flags.cpN || 0) + 1; else if (S.flags.cpN) S.flags.cpN = Math.max(0, S.flags.cpN - .5); const TV = D.TRI[pol.tri].v * Math.pow(campJ(S), .5), C0 = D.CAMP[pol.camp], cap0 = pol.teiin || Infinity; let i = 0;
  for (const ch in DM.out) { look[ch] = 0; join[ch] = 0; for (const s in DM.out[ch]) { const n = DM.out[ch][s] * TV; look[ch] += n; lookN += n; const c = convOf(S, s, ch), k = poi(n * c, rn(S.seed, m, ++i, 0)); jc[s] = c; for (let j = 0; j < k; j++) { if (S.mem.length >= cap0) { full++; continue; } addMem(S, s, ch); join[ch]++; joinN++; jk[s] = (jk[s] || 0) + 1; nyuS += pol.nyu * C0.nyu; if (ch === 'back') S.ex.g = Math.max(0, S.ex.g - 1); } } }
  if (full) { S.wait += full * .7; } if (S.wait > 0 && S.mem.length < cap0) { const k = Math.min(Math.floor(S.wait), cap0 === Infinity ? 99 : cap0 - S.mem.length); for (let j = 0; j < k; j++) { addMem(S, pick(['hatsu', 'josei', 'senior', 'kaisha'], rn(S.seed, m, j, 1)), 'word', { p: .4, h: 8 }); joinN++; join.word = (join.word || 0) + 1; } S.wait -= k; } S.wait *= .82;
  // 会社の契約
  if (lv.hojin > 26 && S.hj.length < 5 && r('hj') < .02 + .11 * lv.hojin / 100 * clamp(mk.u + .3, .4, 1.2) * (pol.kata === 'kaisha' ? 1.6 : 1)) { const k = { id: 'h' + m, n: pick(['町工場', '市役所の近くの会計事務所', '病院', '運送の会社', '印刷の会社', '建設の会社', '介護の施設', '信用金庫'].filter(x => !S.hj.some(h => h.n === x)), r('hn')), m }, z = 4 + Math.round(9 * r('hz') * (pol.kata === 'kaisha' ? 1.5 : 1)); for (let j = 0; j < z; j++) { addMem(S, rn(S.seed, m, j, 2) < .3 ? 'hatsu' : 'kaisha', 'hojin', { c: k.id }); joinN++; join.hojin = (join.hojin || 0) + 1; } k.z = z; S.hj.push(k); news.push(['hojin', '', `${k.n}と、契約がきまりました。社員の人が${z}人、来てくれます。`]); }
  for (const h of [...S.hj]) if (m - h.m > 14 && r('hx', h.id) < .012) { S.hj.splice(S.hj.indexOf(h), 1); const L = S.mem.filter(e => e.c === h.id && rn(S.seed, m, e.n, 4) < .7); quitMem(S, L, 'hojin'); news.push(['hojinx', '', `${h.n}の担当の人がかわって、契約が終わりました。${L.length}人が、いなくなりました。`]); }
  // 会員の1か月
  S.pt = pol.per ? Math.min(1, (S.pt || 0) + .13) : Math.max(0, (S.pt || 0) - .25); S.cnt = count(S); const n0 = S.mem.length, M1 = stepMem(S, S.wk, G0), bands = bandsOf(S, M1.vs), cap = capN(S), at = bands.map((b, i) => { const h = D.BANDH[i] * D.OPEN[pol.open].b[i]; return h ? b / 30.4 * 1.12 / Math.max(h, 1.5) * 1.5 : 0; }), cr = at.map(x => x / Math.max(1, cap)), c = S.cnt = count(S);
  let qe = 0; for (const x of S.quitE || []) qe += x[1]; const qx = S.quitE || []; S.quitE = [];
  // お客さんの満足
  const pr = priceR(S), kC = Math.max(0, ...cr.map(x => x - .78)), want = 50 + .62 * (G0.q - 47) - 20 * Math.max(-.2, pr - 1) - 34 * Math.min(.8, kC) + [-1, 1, 3.5, 5][pol.ban] * Math.min(1, S.wk.cov) + (pol.kata ? .05 * S.kt : 0) + (g.aed ? .5 : 0) - 1.8 * gym.brk - 26 * Math.max(0, .96 - S.wk.cov) + (pol.quit ? 1 : -1.5) - D.CAMP[pol.camp].sat * Math.min(1, (S.flags.cpN || 0) / 6) + D.KOE[pol.koe].sat * Math.min(1, S.wk.cov) + msum(S, 'sat'), sat = clamp(last ? last.sat + (want - last.sat) * .4 : want, 4, 98);
  // 入ってくるお金
  let t1 = 0, bad = 0; for (const e of S.mem) { if (e.pz) t1 += 1100; else if (!(e.fz > m)) t1 += e.y; } bad = t1 * .009; const ps = S.wk.sess, pp = R100(6600 * Math.pow(mk.kc, .8) * infl(m, .02) * (.8 + .4 * clamp((G0.coach - 30) / 50))), t2 = ps * pp, act1 = c.reg + c.far * .4, t3 = act1 * 600 * infl(m, .02) * (1 + 1.3 * (c.k.omo || 0) / Math.max(1, c.n)) * (g.plant ? 1.12 : 1), t4 = 9.5 * mk.L.vis * Math.pow(gym.tsubo / 80, .3) * (.6 + 1.3 * mk.u) * (1 + .3 * S.gym.lv) * 1650 * mget(S, 'dem'), sales = Math.round(t1 - bad + t2 + t3 + t4 + nyuS);
  // 出ていくお金
  S.fuel = clamp(S.fuel + (1 + .012 * t - S.fuel) * .06 + (r('fu') - .5) * .05, .8, 2.2); const line = [], add = (k, l, n) => { n = Math.round(n); if (n) line.push([k, l, n]); }, iw = infl(m, .025), st = crew(S), ts = gym.tsubo;
  add('yachin', '家賃と、ビルの共益費', rentOf(S) * mget(S, 'rent'));
  const lab = {}; let labS = 0; for (const s of st) { if (!s.wage) continue; const x = s.wage * (s.role === 'sen' ? SOC : 1.02); lab[s.role] = (lab[s.role] || 0) + x; labS += x; } if (mo === 12 || mo === 7) { const b = st.filter(s => s.role === 'sen' && m - s.start >= 5).reduce((a, s) => a + s.wage, 0) * (S.flags.bonus ?? .3); labS += b; lab.bonus = b; } add('jinken', '働く人の給料と保険', labS); if (S.wk.cov < 1) add('jinken', '手が足りない日の、残業代', (1 - S.wk.cov) * S.wk.need * 1500 * iw * .5);
  const gyo = S.wk.outC / CLSH * 4.35 * 5000 * iw + S.wk.perG * pp * .8; add('gyo', '外の先生にはらうお金', gyo);
  S.leases = S.leases.filter(l => l.to > m); const lm = S.leases.reduce((a, l) => a + l.fee, 0); add('machine', 'マシンなどのリース', lm); add('shuzen', '修理と、部品の取りかえ', ts * 560 * (.45 + gym.wear / 62) * (1 + .22 * gym.lv) * (1 + M1.vis / ts * .012) * iw);
  add('konetsu', '電気と水', (ts * ELEC * ELE[mo - 1] * mk.cold * D.OPEN[pol.open].ele * (g.led ? .68 : 1) * S.fuel + M1.vis * (g.shower ? 34 : 12) + (g.sauna ? 38000 : 0)) * mget(S, 'util') * infl(m, .02));
  add('sonota', 'プロテインや水の、仕入れ', t3 * .62);
  let kp2 = 0; for (const k in g) kp2 += D.EQUIP[k]?.keep || 0; add('tesuryo', '会費を集める手数料と、会員のしくみ', 38500 + kp2 + (t1 * .025 + 100 * c.n) + (t2 + t3) * .03);
  add('sonota', '保険・税理士・電話・音楽・石けん', (96000 + ts * 950 + M1.vis * 32) * infl(m, .02) + sales * .006);
  let ms = 0; const spx = (id, n) => { if (n) { spend[id] = Math.round(n); ms += n; } }; for (const id in pol.ms) { const p = pol.ms[id], M = D.MEAS[id]; let n = M.base || 0; if (M.plans) n = M.plans[p.plan]; else if (M.ad) n = p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0); else if (p.mode === 3) n += p.v.fee; spx(id, n * (M.ad ? 1 : infl(m, .015))); } if (S.flags.hpMon && lv.hp) spx('hp', S.flags.hpMon); add('koukoku', '集客のしかけ', ms); add('koukoku', '入会の人にわたす、はじめのセット', joinN * 900 + (pol.camp === 3 ? 22000 : 0));
  let stu = 0; for (const id in pol.st) stu += D.STUDY[id].mon; add('sonota', '勉強と、商店会', stu); add('jinken', '人さがしの広告', Object.values(pol.hire).reduce((a, x) => a + (D.HIRE[x]?.cost || 0), 0));
  const ct = Math.round(sales * .0455); add('zei', '消費税の分（あずかっているお金）', ct); let intr = 0, prin = 0; for (const l of [S.loan, ...S.loans]) { if (l.b <= 0) continue; if (l.t0 == null) l.t0 = m; intr += l.b * l.r / 12; const k = prinOf(l, m); l.b -= k; prin += k; } S.loans = S.loans.filter(l => l.b > 1); add('hensai', '利子', intr);
  const costs = line.reduce((a, b) => a + b[2], 0), oper = sales - costs, live = Math.round(D.LIV[pol.liv].v * infl(m, .02)); S.tax.prof += oper; S.tax.sales += sales; let tax = 0; if (mo === 3) { tax = taxOf(S, S.tax.prof - ts * 9000 - (gym.inv || 0) / 7); S.tax.ys.push(S.tax.sales); S.tax.prof = 0; S.tax.sales = 0; }
  const net = Math.round(oper - prin - live - tax); S.vat += ct; S.cash += net + ct; let vatP = 0; if (mo === 11 || mo === 5) { vatP = S.vat; S.cash -= S.vat; S.vat = 0; }
  // 口コミ
  { const rn1 = (c.reg + c.far * .4) * (.0042 + .031 * lv.review / 100) * (.7 + .6 * r('rv')), rv = clamp(1.7 + 3.35 * sig((sat - 45) / 12.5) + .14 * lv.review / 100 + (r('rq') - .5) * .3, 1, 5), n1 = Math.min(rev.n, 150), mad = (M1.mad || 0) * .16; if (rn1 + mad > 0) { rev.avg = (rev.avg * (n1 + 6) + rv * rn1 + 1.4 * mad) / (n1 + 6 + rn1 + mad); rev.n += rn1 + mad; } }
  if (lv.sns > 0 || S.fol > 0) { S.fol = S.fol * .989 + (5 + lv.sns * 1.05) * (lv.sns > 0 ? 1 : 0) * (isTr(S, 'sns') ? 2 : 1) * (1 + .12 * gym.lv + (pol.kata ? .4 * S.kt / 100 : 0)); if (lv.sns > 14 && r('buzz') < .006 + .03 * lv.sns / 100) { S.fol += 600 + 4200 * r('bz2') ** 2; mod(S, 'dem', 1.1 + .14 * r('bz2'), 2, '動画が、よく見られた'); S.buzzed = m; S.wr = Math.min(96, S.wr + 5); S.flags.buzz = m; } }
  S.fame = clamp(S.fame + (sat > 66 ? .0042 : sat > 57 ? .0016 : sat < 42 ? -.004 : 0) + (pol.kata && S.kt > 55 ? .0022 : 0) + (pol.koe === 3 ? .0014 : 0));
  // 体力・古さ・よごれ
  const hpp = hpPlan(S); own.hp = clamp(own.hp + hpp.sum + (r('hp') - .5) * 3, 0, 100); gym.wear = clamp(gym.wear + .5 + M1.vis / ts * .013 + (S.cfg.loc === 'soko' ? .08 : 0) - (pol.sou === 2 ? .06 : 0), 0, 100); if (gym.brk && r('fix') < (.34 + .05 * gym.brk) * Math.min(1, S.wk.cov)) gym.brk--; if (r('brk') < .03 + gym.wear * .0038) gym.brk = Math.min(9, gym.brk + 1);
  if (gym.lv >= 2 && m - (gym.rn ?? 0) >= 78) { gym.lv--; gym.rn = m; gym.wear = clamp(gym.wear + 14, 0, 100); news.push(['old', '', `入れかえてから、6年半。マシンが古くなりました。店の格が、「${D.LEVELS[gym.lv].n}」に下がります。`]); }
  gym.dirt = clamp(gym.dirt + ((100 - D.SOU[pol.sou].v * Math.min(1, S.wk.cov)) * .62 + M1.vis / ts * .55 - gym.dirt) * .34, 0, 100);
  let sick = 0; if (own.hp <= 0) { sick = 1; own.hp = 44; pay(S, 120000, '病院代'); mod(S, 'own', .2, 2, 'あなたが倒れて休み'); (S.sick ||= []).push(m); }
  // 働く人
  const gone = []; for (const s of [...S.staff]) {
    if (s.start > m) continue; s.yrs += 1 / 12; if (mo === 4) s.age++; if (mo === 10 && s.wage) s.wage = Math.max(s.wage, minWage(S, s.role)); const wr = s.wage ? s.wage / wageNow(S, s.role, s.yrs) : 1; s.skill = Math.min(s.tal, s.skill + .28 * (.55 + .75 * own.mng) + (pol.st.sensei && s.role !== 'uke' ? .26 : 0));
    s.mood = clamp(s.mood + clamp(wr - 1, -.4, .25) * (wr < 1 ? 30 : 14) + (own.mng - .42) * 7 + (pol.meet ? 1.8 : 0) - 22 * Math.max(0, 1 - S.wk.cov) + (u.shikumi ? .7 : 0) + (S.wr - 50) * .02 - (own.hp < 25 ? 2.5 : 0) + (pol.koe === 0 && s.role === 'sen' && c.ghost > c.n * .33 ? -.8 : 0) + (sat - 52) * .03 + (60 - s.mood) * .18, 0, 100);
    if (s.role !== 'uke') { const tn = tied(S, s).length; s.tn = tn; s.ind = clamp((s.ind || 0) + (.3 + (60 - s.mood) * .013 + .022 * tn + (s.skill - 62) * .03 - (own.mng - .4) * .5 + (s.role === 'gyo' ? .5 : 0)) * (s.age < 45 ? 1.15 : .55), 0, 100); }
    const b = { sen: .0142, uke: .0205, gyo: .019 }[s.role] * (s.mood < 28 ? 4.2 : s.mood < 42 ? 2.3 : s.mood < 55 ? 1.4 : s.mood > 74 ? .55 : 1) * (mo === 3 ? 1.6 : 1) * (m - s.start < 3 ? 1.6 : 1); if (S.leaving?.id !== s.id && rnd(S.seed, m, 'quit', s.id) < b) gone.push(s);
  }
  gone.forEach(s => { s.why ||= s.mood < 56 ? pick(['ほかの店の、高い給料にさそわれて', '腰を痛めて', '夜の仕事が、きつくて', 'あなたと、うまくいかなくて'], r('qw', s.id)) : pick(['家族の都合で', '引っこしのため', '学校を卒業するため', '別の街で、やってみたいことができて'].filter(x => s.age < 24 || !x.startsWith('学校')), r('qw', s.id)); s.x = leave(S, s); S.wr = clamp(S.wr - (s.mood < 43 ? 5 : 1), 0, 100); }); if (S.leaving && !S.staff.some(s => s.id === S.leaving.id)) S.leaving = null;
  const avM = S.staff.length ? S.staff.reduce((a, s) => a + s.mood, 0) / S.staff.length : 55; S.wr = clamp(S.wr + (avM - 57) * .05 + (50 - S.wr) * .012 + (lv.sns > 25 ? .35 : 0) + S.fame * .1, 0, 100); S.bank = clamp(S.bank + (oper - prin > 0 ? .5 : -.7) + (S.cash < 0 ? -2.5 : 0) + (u.saisei ? .15 : 0) + (S.loan.hold > m ? -.2 : .1), 0, 100); S.cand = says(candidates(S), S);
  for (const d of S.deshi) { const R = S.rv.find(v => v.ex === d.id); if (R && R.st === 'closed' && d.st === 'open') { d.st = 'closed'; d.cl = m; } }
  twoStep(S);
  // 記録
  const c2 = S.cnt = count(S), WW = W.map(w => ({ k: w.k, f: w.f, name: w.name, n: w.n, map: w.map, seo: w.seo, ai: w.ai, aiR: w.aiR, vm: w.vm, vs: w.vs, va: w.va, m0: w.m0, sm: w.sm, ss: w.ss, sa: w.sa })), quit = M1.list.length, adr = DM.bill;
  const R = { m, y: year(m), mo, n: c2.n, came: S.mem.reduce((a, e) => a + (e.v > 0 && !e.pz ? 1 : 0), 0), n0, reg: c2.reg, far: c2.far, ghost: c2.ghost, pz: c2.pz, fr: c2.fr, tie: c2.t, k: c2.k, yen: c2.yen, gyen: c2.gyen, look: lookN, lookC: look, join: joinN, joinC: join, jk, jc, quit: quit + qe, quitN: quit, qEv: qx, q3: M1.q, why: M1.why, wake: M1.wake, wquit: M1.wquit, call: M1.call, w4: M1.w4, fall: M1.fall, back: M1.back, mad: M1.mad || 0, visit: M1.vis, vday: M1.vis / 30.4, vs: M1.vs, bands, at, cr, cap, full, wait: S.wait, fee: pol.fee, fp: Math.round(fairP(S)), pr, sales, t1: Math.round(t1), t2: Math.round(t2), t3: Math.round(t3), t4: Math.round(t4), nyuS, pp, sess: ps, line, costs, oper, live, prin, tax, ct, vatP, net, cash: S.cash, vat: S.vat, hp: own.hp, sat, want, q: G0.q, good: G0, cov: S.wk.cov, need: S.wk.need, sup: S.wk.sup, rev: { ...rev }, W: WW, spend, adr, ms, lab, gone: gone.map(s => ({ id: s.id, name: s.name, role: s.role, why: s.why, age: s.age, face: s.face, g: s.g, x: s.x })), sick, staff: heads(S), avM, fol: S.fol, lv: { ...lv }, fame: S.fame, kt: S.kt, lvl: gym.lv, wear: gym.wear, dirt: gym.dirt, brk: gym.brk, bank: S.bank, fuel: S.fuel, hj: S.hj.length, sea: DM.sea };
  R.l3 = M1.list.slice(0, 40).map(([e, w]) => [e.n, e.s, m - e.m0, e.z, w, e.y]); if (last) delete last.l3; S.last = R; V.stepRivals(S, news); R.news = news; R.rv = V.open(S).length + mk.oth; R.oneoff = S.once.reduce((a, b) => a + b[1], 0); R.once = S.once; S.once = []; S.hist.push(R); S.news = [];
  if (S.cash < 0) { S.red++; if (S.red >= 4) S.over = { why: 'cash', m }; } else S.red = 0; if (sick && S.sick.filter(x => x > m - 30).length >= 3) S.over = { why: 'body', m }; if (S.flags.sold) S.over = { why: 'sold', m }; if (!S.over && c2.n < 6) S.over = { why: 'none', m };
  S.mods = S.mods.filter(x => x.to > m + 1); S.m++; S.tick++; S.wk = null; if (!S.over && S.m >= D.MONTHS) S.over = { why: 'end', m }; S.ev = genEvents(S); return R;
}
/* ── 採用 ── */
const HSEA = [.8, .9, 1.25, 1.2, .95, .9, 1.1, .9, 1, 1.05, 1, .75];
export function pull(S, k) {
  const { pol } = S, w = pol.w[k] ? pol.w[k] / wageNow(S, k) : 1, wg = V.open(S).filter(r => r.wage > S.m).length;
  return { pay: clamp(1 + (w - 1) * 5, .1, 2.4), rep: .55 + .9 * S.wr / 100, place: S.mk.sup, look: (.9 + .06 * S.gym.lv) * (1 + .006 * S.lv.sns + .0014 * S.lv.hp) * (isTr(S, 'sns') ? 1.3 : 1) * (S.flags.hpTr && S.lv.hp ? 1.2 : 1), kata: pol.kata ? 1 + .15 * S.kt / 100 : 1, month: HSEA[month(S.m) - 1], rival: Math.pow(.9, wg), year: Math.pow(.985, S.m / 12) };
}
/* 顔の絵：役ごとに。「絵の名前＋男女＋年」 */
export const FACES = { sen: ['gt0m27', 'gt1f29', 'gt2m41', 'gt3f35', 'gt4m23', 'gt5f46', 'gt6m33', 'gt7f24'], uke: ['gu0f52', 'gu1m21', 'gu2f38', 'gu3f20', 'gu4m63', 'gu5f45', 'gu6m30', 'gu7f58'], gyo: ['gt3f35', 'gt6m33', 'gt5f46', 'gt2m41', 'gt1f29', 'gt0m27', 'gt7f24', 'gt4m23'] };
export const faceRef = s => { const f = FACES[s.role]?.[s.face] || 'gt0m27'; return f.slice(0, 2) + '_' + f[2]; };
const FACE_OK = (c, k) => { const f = FACES[c.role][k]; return f[3] === c.g && Math.abs(+f.slice(4) - c.age) < 11; };
const least = (n, i0, f) => { let b = i0 % n, v = f(b); for (let j = 1; j < n && v > 0; j++) { const k = (i0 + j) % n, x = f(k); if (x < v) { v = x; b = k; } } return b; };
const other = (c, P) => { const [a, b] = c.name.split(' '), i = D.PNAME.indexOf(a), K = 8; if (i >= 0 && b) c.name = D.PNAME[least(D.PNAME.length, i, k => P.reduce((n, p) => n + (p.name.startsWith(D.PNAME[k] + ' ') ? 1 : 0), 0))] + ' ' + b; c.face = least(K, c.face % K, k => (FACE_OK(c, k) ? 0 : 9) + P.reduce((n, p) => n + (faceRef(p) === faceRef({ role: c.role, face: k }) ? 1 : 0), 0)); };
const says = (L, S) => { L.forEach((c, i) => { other(c, [...S.staff, ...S.deshi, ...L.slice(0, i)]); for (let n = 0; n < 12 && L.some((d, j) => j < i && d.say === c.say); n++) c.say = (c.say + 1) % 8; }); return L; };
function candidates(S) {
  const L = [], m = S.m, r = (...k) => rnd(S.seed, m, 'cd', ...k); S.fun = {};
  for (const k in S.pol.hire) {
    const h = S.pol.hire[k]; if (h === 'off') continue; const H = D.HIRE[h], P = pull(S, k), A = Object.values(P).reduce((a, b) => a * b, 1), p = (H.p[k] || 0) * (h === 'agent' ? Math.pow(A, .5) : h === 'hari' ? Math.pow(A, .7) * Math.pow((S.cnt?.reg || 100) / 130, .5) : A), seen = Math.max(0, Math.round({ hari: 40, hello: 26, site: 130, sns: 180, gakko: 30, agent: 10 }[h] * (.7 + .3 * S.mk.sup) * P.look * P.month * (.75 + .5 * r('see', k)))); let n = 0;
    for (let i = 0; i < 3; i++) if (r(k, i) < clamp(p - i * .72, 0, .92)) { L.push(cand(S, k, i, h)); n++; } S.fun[k] = { h, seen, open: Math.round(seen * clamp(.09 * Math.pow(P.pay, .8), .02, .4)), n, mon: (S.fun0?.[k] || 0) + 1 };
  }
  S.fun0 = {}; for (const k in S.fun) S.fun0[k] = S.fun[k].mon;
  if (S.staff.length && S.wr > 44 + 20 * r('fw') && r('fr') < .028 + .03 * S.fame) L.push(cand(S, r('frk') < .4 ? 'sen' : 'uke', 9, 'friend')); return L.slice(0, 5);
}
/* 同じ店に、同じ名字の人が2人いないように */
const uniq = (S, L, x) => { const used = new Set([...S.staff, ...S.cand].map(s => s.name.split(' ')[0])), n = L.length; let i = Math.min(n - 1, Math.floor(x * n)); for (let k = 0; k < n && used.has(L[i]); k++) i = (i + 1) % n; return L[i]; };
export function cand(S, role, i, src, o = {}) {
  const r = (...k) => rnd(S.seed, S.m, 'cand', role, i, src, ...k), g = o.g || (r('g') < { sen: .42, uke: .66, gyo: .6 }[role] ? 'f' : 'm'), age = o.age ?? Math.round(src === 'gakko' ? 20 + r('a') * 3 : role === 'uke' ? 18 + r('a') ** 1.3 * 44 : 22 + r('a') ** 1.4 * 26), yrs = o.yrs ?? (src === 'gakko' ? 0 : Math.round(clamp(r('y') ** 1.5 * (age - 19), 0, 22) * (role === 'uke' ? .35 : .75))), base = { sen: 38, uke: 34, gyo: 52 }[role], sk = o.skill ?? base + Math.min(26, yrs * 1.9) + r('s') * 16, x = r('c'), cond = src === 'start' ? null : x < .2 ? 'high' : x < .36 ? 'yoru' : x < .48 ? 'sat' : null;
  const wn = D.ROLES[role].w ? wageNow(S, role, yrs) : 0, bs = src === 'start' ? wn * .985 : Math.max((S.pol.w?.[role] || 0) * (wn ? wn / wageNow(S, role) : 0), src === 'agent' ? wn * 1.05 : 0), wage = wn ? Math.max(R1000(bs + (cond === 'high' ? 12000 : 0)), minWage(S, role)) : 0;
  return { id: (src === 'start' ? 'z' : 't') + S.m + role + i + (src === 'friend' ? 'f' : ''), name: uniq(S, D.PNAME, r('n1')) + ' ' + pick(g === 'f' ? D.GF : D.GM, r('n2')), g, age, yrs, face: Math.floor(r('fc') * 8), role, wage, skill: sk, tal: Math.min(96, sk + 10 + r('t') * 26), web: clamp((age < 32 ? .32 : age < 46 ? .2 : .06) + r('w2') * .34), ind: 0, cond, src, own: role === 'gyo' ? 3 + Math.floor(r('ow') * 6) : 0, fee: src === 'agent' ? R1E4(wage * 12 * D.HIRE.agent.fee) : 0, say: Math.floor(r('say') * 8) };
}
/* 会員が1人もいなくても、毎月出ていくお金 */
export const rentOf = S => (R1000(S.mk.tsubo * D.SIZES[S.cfg.size].rk * S.gym.tsubo * (S.rk || 1)) + S.gym.tsubo * 520) * infl(S.m, .008);
export const fixedCost = S => { const n = S.gym.tsubo; return rentOf(S) + S.staff.reduce((a, s) => a + s.wage * (s.role === 'sen' ? SOC : 1.02), 0) + n * ELEC + 38500 + 96000 + n * 950 + n * 560 + D.LIV[S.pol.liv].v + S.leases.reduce((a, l) => a + l.fee, 0) + [S.loan, ...S.loans].reduce((a, l) => a + l.b * l.r / 12 + prinOf(l, S.m), 0); };
/* あと何か月もつか（いまのもうけ方が続いた場合。返済は、いまの約束の額で数える）。あずかっている消費税は、のぞいて数える */
export function runway(S) {
  if (S.over) return 0; if (S.cash < 0) return Math.max(0, 4 - S.red); const h = S.hist.slice(-3); if (!h.length) return null; const n = h.reduce((a, b) => a + b.oper - b.live, 0) / h.length - [S.loan, ...S.loans].reduce((a, l) => a + prinOf(l, S.m), 0), tr = S.hist.length > 3 ? (h[h.length - 1].n - S.hist[S.hist.length - 4].n) / 3 * S.pol.fee : -6 * S.pol.fee; let c = S.cash - S.vat, x = n; const R = {}; for (const q of S.recv) R[q.m] = (R[q.m] || 0) + q.n;
  for (let i = 0; i < 36; i++) { c += x + (R[S.m + i] || 0); x += clamp(tr, -60000, 20000) * .6; if (c < 0) return i + 1; } return 99;
}
export const yearSales = S => { const h = S.hist.slice(-12); return h.length ? h.reduce((a, b) => a + b.sales, 0) / h.length * 12 : S.mem.length * S.pol.fee * 12; };
/* もし、いまの会員が、今夜ぜんいん来たら */
export function zenin(S) { const c = count(S), cap = capN(S), mx = capMax(S), n = c.n - c.pz; return { n, cap: Math.round(cap), max: mx, per: n / Math.max(1, S.gym.mach), out: Math.max(0, n - mx), k: c.k }; }
