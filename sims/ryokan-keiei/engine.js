// 旅館経営ゲームの計算。画面には触らない（Nodeでも動く）。運は「種＋月＋名前」から作るので、判断を変えても運の並びはずれない。
// いちばんの芯：①夜を1つずつ計算する（今夜の空室は、明日には売れない）②お客さんは「どこで見つけて、どの道で予約するか」を選ぶ（道ごとに、宿に残るお金がちがう）
import * as D from './data.js';
import { EVENTS } from './events.js';
import * as V from './rivals.js';
import * as Y from './yoyaku.js';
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
/* 夜ごとの計算で何万回も使うので、文字にしない早いほう（引数は整数） */
export function rni(seed, ...k) { let h = 2166136261 ^ seed; for (let i = 0; i < k.length; i++) { h = Math.imul(h ^ (k[i] + 1013 * (i + 1)), 16777619); h ^= h >>> 15; } h = Math.imul(h, 0x5bd1e995); h ^= h >>> 13; h = Math.imul(h, 0x27d4eb2d); h ^= h >>> 15; return (h >>> 0) / 4294967296; }
export const pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];
export const R1000 = n => Math.round(n / 1000) * 1000, R1E4 = n => Math.round(n / 1e4) * 1e4, R100 = n => Math.round(n / 100) * 100, R10 = n => Math.round(n / 10) * 10;
export const month = m => ((m + D.START.mo - 1) % 12 + 12) % 12 + 1, year = m => D.START.y + Math.floor((m + D.START.mo - 1) / 12);
export const infl = (m, r) => Math.pow(1 + r, m / 12);
export const aiShare = m => .03 + .022 * Math.max(0, m) / 12;                          // 宿をさがすときにAIに聞く人の割合（設定。2026年の調査では、旅の下調べに使う人が13.3％）
export const shortOf = n => n.replace(/^(.+?)市(.+区)$/, '$2').replace(/(.{2,})(市|区|町|村)$/, '$1');
export const FEE0 = 15500, PUP = .02;                                                  // 平日・2食つき・大人1人の値段の土台（設定）／まわりの値段の上がり方（年）

/* ── 街（国の統計）── */
export function market(c, p, locId) {
  const L = D.LOCS[locId], [code, name, kana, pop, old, ha, lc, lr, yado, yadoS, yadoL, yw, kan, yado24, nyu, nyu10, est, p150, p300, sea, yuki] = c, [pn, wage, kado, k12, nobe, gaiP, kall] = p;
  const on = nyu > 0 ? 1 : 0, fame = on ? clamp(.55 * clamp((Math.log10(nyu + 1) - 3.2) / 2.6) + .45 * clamp((Math.log10(nyu / Math.max(1, yado) + 1) - 1.2) / 2.2)) : 0, u = clamp((Math.log10(pop / Math.max(50, ha) + .02) + 1.3) / 3.2), acc = Math.pow(clamp(p150 / 3000, .01, 1.4), .3);
  const kq = .5 + .5 * clamp(kall * .62 / kado, .7, 1.9), kado12 = k12.map(x => 38 * Math.pow(x * kq / 38, .8));   // 旅館だけの数字がかたよっている県（宿の数が少ない県）は、宿ぜんぶの埋まり方を半分まぜる
  const cf = clamp(.8 + .24 * fame + .14 * (acc - .6) + (on ? .03 : -.03), .8, 1.2), rr = pop / Math.max(40, yw || yado * 6 || 40), sup = L.hire * clamp(.44 + .28 * Math.log10(rr + 1), .46, 1.2);
  const nR = Math.min(13, Math.round(yado <= 7 ? yado : 7 + (yado - 7) * .16)), oth = Math.max(0, yado - nR), gai = clamp((gaiP || 6) / 100 * (.55 + .8 * fame + .25 * u), .01, .5);
  return { code, name, kana, loc: locId, L, short: shortOf(name), pref: pn, on, fame, u, acc, cf, sup, rr, nR, oth, yado, yadoS, yadoL, bigR: yado ? yadoL / yado : .1, yw, kan, yado24, nyu, est, p150, p300, sea, yuki, pop, old, ha, gai, gaiP, kado: kado12, kadoY: kado, sz: 1, wage, kw: wage / 1177, tr: -.004 - .018 * clamp(old - .28, 0, .3), kp: clamp(.8 + .32 * fame + .1 * acc, .8, 1.24), cold: [1, 1.12, 1.24][yuki] * (/沖縄/.test(pn) ? .8 : 1) };
}
/* この街の部屋の数（つぶれた宿の分は、残った宿へまわる） */
export const townRooms = S => S.rv.filter(r => r.st === 'open').reduce((a, r) => a + r.rm, 0) + S.mk.oth * 22 + S.inn.rooms;
export const supK = S => clamp(Math.pow((S.mk.R0 || 1) / Math.max(1, townRooms(S)), .8), .82, 1.45);

/* ── はじまり ── */
export function newGame(o, city, pref) {
  const mk = market(city, pref, o.loc), w = D.WHO[o.who], Z = D.SIZES[o.size], r = (...k) => rnd(o.seed, ...k), kau = o.who === 'kau';
  mk.sz = clamp(mk.kp * mk.L.p * mk.cf * mk.kado.reduce((a, b) => a + b, 0) / 12 / 40, .62, 1.3); const sales0 = Z.sales * mk.sz, debt = R1E4(sales0 * 1.3 * w.debt);
  const S = { v: 1, seed: o.seed, m: 0, cfg: { ...o }, mk, cash: 0, loan: { b: debt, p: debt, r: .0185, n: 180, name: kau ? '宿を買ったときの借金' : o.who === 'ban' ? '先代からの借金' : '親の代からの借金' }, loans: [], leases: [], recv: [], koji: [], vat: 0, fuel: 1, foodx: 1,
    inn: { rooms: Z.rooms, lv: 0, rot: 0, wear: kau ? 56 : 62, dirt: 12, sign: 0, gear: {}, brk: 0, gu: Z.gu },
    pol: { fee: 0, week: 0, close: 0, ota: 1, boost: 0, stock: 0, kai: 0, dai: Z.rooms >= 15 ? 1 : 0, best: 0, meal: 'heya', food: 1, solo: 0, kata: '', shift: 0, din: 0, higa: 0, mae: 0, meet: 0, mk: 0, hire: { naka: 'off', ita: 'off', fro: 'off', uke: 'off' }, w: {}, ms: {}, st: {}, words: ['ryokan', 'onsen', 'osusume'] },
    own: { id: 'me', me: 1, hp: w.hp, web: w.web, mng: w.mng, omo: w.omo, sk: {}, u: {} }, fame: .04, proj: [], wr: kau ? 44 : 50, bank: 50, reg: { c: Math.round((Z.reg * (.9 + .2 * r('rg'))) * w.reg), x: Math.round(Z.reg * .55 * w.reg), rv: .5 }, kt: 0,
    staff: [], cand: [], deshi: [], lv: { meo: 8, review: 0, hp: 15, seo: 4, llmo: 0, sns: 0, line: 0, dm: 0, shokai: 0, ryoko: 14, eng: 6 }, fol: 0, rev: { n: Math.round(Z.rev * (.9 + .2 * r('rv'))), avg: 3.72 + .1 * r('ra') }, kan: 0, sid: 1, book: {}, mt: [],
    mods: [], ev: [], done: {}, once: [], hist: [], red: 0, over: null, log: [], tax: { prof: 0, sales: 0, ys: [sales0, sales0], loss: sales0 * .3 }, flags: {}, news: [], aiS: aiShare(0) };
  for (const k in D.ROLES) S.pol.w[k] = wageNow(S, k); S.rv = V.genRivals(S); mk.R0 = townRooms(S);
  const T = w.trust, add = (k, i, o2) => { const s = cand(S, k, i, 'start', o2); other(s, S.staff); s.start = 0; s.cond = null; s.n = Z.gu; s.mood = clamp(T - 6 + 14 * r('md', k, i), 20, 90); S.staff.push(s); return s; };
  Z.crew.naka.forEach((x, i) => add('naka', i, x)); Z.crew.ita.forEach((x, i) => add('ita', i, x)); Z.crew.fro.forEach((x, i) => add('fro', i, x)); Z.crew.uke.forEach((x, i) => add('uke', i, x));
  const less = k => { const L = S.staff.filter(s => s.role === k); if (L.length > 1) S.staff.splice(S.staff.indexOf(L[L.length - 1]), 1); }; if (mk.sz < .9) less('naka'); if (mk.sz < .8) less('uke'); if (mk.sz < .7) less('naka');
  const b = S.staff.find(s => s.role === 'ita'); if (b) { b.boss = 1; b.skill = 66 + 8 * r('bs'); b.wage = R1000(b.wage * 1.28); b.ind = kau ? 34 : 12; } if (kau) { S.staff.filter(s => s.role === 'naka').slice(-1).forEach(s => { S.staff.splice(S.staff.indexOf(s), 1); }); }
  S.pol.fee = R100(fairP(S) * .97);
  // 3か月前から入っている予約（引きついだ宿帳）
  for (let i = -3; i < 0; i++) { S.aiS = aiShare(0); Y.fill(S, wordTable(S), i); } for (const k in S.book) if (+k < 0) delete S.book[k];
  S.cash = R1E4(Z.cash * w.cash * (.35 + .65 * mk.sz)); S.cash0 = S.cash; S.debt0 = debt; S.reg0 = S.reg.c;
  // 先代が払っていなかった税金。引きついで3か月目が、最後の日付。何もしなければ、どの街でも3か月で通帳が0円を下回る
  { const X = JSON.parse(JSON.stringify(S)); for (let i = 0; i < 3 && !X.over; i++) step(X); const d = R1E4(X.cash + S.cash0 * .05); if (d > 3e5) S.recv.push({ m: 2, n: -d, label: kau ? '建物を買った時の税金' : '払っていなかった税金', due: 1 }); }
  S.ev = genEvents(S); return S;
}

/* ── 部品 ── */
export const wageNow = (S, k, y) => R1000(D.ROLES[k].w * D.ROLES[k].h * Math.pow(S.mk.kw, .8) * (.9 + .02 * Math.min(12, y ?? 5)) * Math.pow(1.03, S.m / 12) * (S.wup || 1));
export const pay = (S, n, label) => { S.cash -= n; S.once.push([label, -n]); }, gain = (S, n, label) => { S.cash += n; S.once.push([label, n]); };
export const mod = (S, k, v, mon, why) => S.mods.push({ k, v, to: S.m + mon, why });
export const mget = (S, k) => { let a = 1; for (const b of S.mods) if (b.k === k && S.m < b.to) a *= b.v; return a; };
export const msum = (S, k) => S.mods.reduce((a, b) => b.k === k && S.m < b.to ? a + b.v : a, 0);
export const hpAdd = (S, n) => { S.own.hp = clamp(S.own.hp + n, 0, 100); };
export const crew = (S, k) => S.staff.filter(s => s.start <= S.m && (!k || s.role === k));
export const heads = S => S.staff.reduce((a, s) => a + (s.start <= S.m ? s.n || 1 : 0), 0);
export const boss = S => S.staff.find(s => s.boss);
export const can = (S, k) => k === 'solo' ? !!S.pol.solo : k === 'food2' ? S.pol.food === 2 : k === 'rot' ? S.inn.rot > 0 : k === 'rot4' ? S.inn.rot >= Math.max(4, S.inn.rooms * .25) : k === 'higa' ? S.pol.higa > 0 : k === 'repair' ? S.inn.wear < 45 : k === 'inu' || k === 'toji' ? S.pol.kata === k : k === 'eng' ? !!S.own.u.eng : k === 'engine' ? !!S.inn.gear.engine : k === 'dai' ? S.pol.dai > 0 : k === 'hp' ? S.lv.hp > 3 : !!S.inn.gear[k];
export const kataOK = (S, k) => D.KATA[k].need.every(n => can(S, n));

/* 宿の良さ（0〜100）。部屋・お湯・料理・もてなし・きれいさ */
export function goodness(S) {
  const { inn, pol, own } = S, A = crew(S), av = (k, d) => { const L = A.filter(s => s.role === k); return L.length ? L.reduce((a, s) => a + s.skill * (.75 + .25 * Math.min(1, s.mood / 60)), 0) / L.length : d; }, b = boss(S), nk = av('naka', own.omo * .8);
  const room = D.LEVELS[inn.lv].v + (inn.gear.bed ? 4 : 0) + (inn.gear.led ? 2 : 0) - .24 * inn.wear, bath = (S.mk.on ? 54 : 36) + (inn.gear.kashi ? 12 : 0) + (inn.gear.sauna ? 5 : 0) + 22 * Math.min(1, inn.rot / inn.rooms * 1.6) - (pol.higa === 2 ? 5 : pol.higa ? 2 : 0) - .08 * inn.wear + msum(S, 'bath');
  const food = clamp((b ? b.skill : av('ita', 34) * .8) * .86 + D.FOOD[pol.food].f + (pol.meal === 'dokoro' ? 3 : pol.meal === 'buf' ? -8 : 0) + (pol.st.genka ? 1 : 0), 5, 98), omo = clamp(.3 * own.omo + .62 * nk + 6 + (S.own.u.shikumi ? 2 : 0) + (pol.st.omoten ? 2 : 0), 5, 98), clean = clamp(96 - inn.dirt * 1.1, 5, 98);
  const cook = D.MEAL[pol.meal].cook, wf = cook > .7 ? .27 : cook > .2 ? .12 : 0, wr = (.27 - wf) * .6;
  return { room: clamp(room, 3, 98), bath: clamp(bath, 3, 98), food, omo, clean, q: clamp((.3 + wr) * room + (.16 + (.27 - wf) * .4) * bath + wf * food + .19 * omo + .08 * clean, 3, 98) };
}
export const quality = S => goodness(S).q;
/* 納得の値段（平日・大人1人・2食つきの値打ち）。口コミが1点上がると、11％高くしても客がへらなかったという研究がある */
/* 部屋を直した673軒は、まん中で＋24％（いちばん下からの2段で、およそ＋30％になるように合わせた） */
export function fairP(S, m = S.m) { const K = S.pol.kata ? D.KATA[S.pol.kata] : null; return FEE0 * D.LEVELS[S.inn.lv].pr * (1 + .35 * S.inn.rot / S.inn.rooms) * S.mk.kp * S.mk.L.p * infl(m, PUP) * Math.exp((quality(S) - 50) * .0125) * (1 + .112 * (S.rev.avg - 3.9)) * (K ? 1 + (K.p - 1) * S.kt / 100 : 1) * mget(S, 'fair'); }
/* 値段の高い宿ほど、お客さんは手をかけてもらうのを待っている（材料と、人の時間がふえる） */
export const kurai = S => clamp(S.pol.fee / (FEE0 * infl(S.m, PUP)), .6, 3);
export const priceR = S => S.pol.fee / fairP(S);

/* ── 人手：1日にこなせる時間と、1部屋にかかる時間 ── */
export function hoursOf(S, m = S.m) {
  const { pol, inn, own } = S, sh = D.SHIFT[pol.shift], N = Y.nightsOf(m), open = N.filter(n => !Y.wkOff(S, m, n)).length || 1, H = { naka: 0, ita: 0, fro: 0, uke: 0 }, k = sh.k + (pol.shift && own.u.multi ? .1 : 0);
  for (const s of crew(S)) H[s.role] += D.ROLES[s.role].h * (s.n || 1) * (s.role === 'uke' ? 1 : k) * (.72 + .0045 * s.skill) * (.82 + .18 * Math.min(1, s.mood / 55)) * mget(S, 'crewh') * (S.flags['off_' + s.id] > m ? 0 : 1);
  const f = D.SIZES[S.cfg.size].fam * (own.hp < 35 ? .7 : 1) * mget(S, 'own') * (S.flags.oyaoff ? .68 : 1); H.naka += 110 * f; H.fro += 170 * f; H.uke += 46 * f; H.ita += 40 * f;
  const day = {}; for (const x in H) day[x] = H[x] / Math.max(open, 20.5);   // 1人が1か月に働ける日は、20日ほど。休館日を週3日にしても、開ける夜の人手は、それ以上ふえない
  return { H, day, open, pk: pol.shift ? [1, 1.26, 1.34] : [1, 1.34, 1.42] };
}
export function perRoom(S) {
  const { pol, inn, own } = S, g = inn.gear, M = D.MEAL[pol.meal], K = pol.kata ? D.KATA[pol.kata] : null, sk = (own.u.shikumi ? .92 : 1) * Math.max(.9, kurai(S)), din = M.cook > .5 ? D.DIN[pol.din].h : 1, kh = K?.hrs || 1, big = inn.rooms >= 30;
  return { naka: (M.h * (g.robo ? (big ? .84 : .93) : 1) * din + (g.bed ? .08 : .42)) * sk * kh, ita: M.cook * 1.38 * Math.pow(Math.max(.9, kurai(S)), .9) * din * (own.u.allergy ? 1.02 : 1), fro: (.4 - (g.pms ? .08 : 0) - (g.check ? .14 : 0)) * sk, uke: (1.12 + .35 * inn.rot / inn.rooms + (pol.kata === 'inu' ? .25 : 0)) * sk * (kh < 1 ? .85 : 1), fix: { naka: .9 + inn.rooms * .02, ita: M.cook > .05 ? 2.2 + inn.rooms * .03 : 0, fro: (2 + inn.rooms * .2) * (1 - (g.check ? .2 : 0) - (g.pms ? .08 : 0)), uke: 1.9 + inn.rooms * .05 + (pol.higa ? .8 : 0) } };
}
/* 夜の種類（平日・休みの前の日・連休）ごとに、人手で受けられる部屋の数 */
export function capOf(S, m, t) { const c = capacity(S, m); return c.cap[t]; }
const X3 = ['naka', 'fro', 'uke']; export const SHI = .4;                              // 板場の手が足りない夜に、仕出し屋さんにたのめる部屋の数（全体の4割まで）
let CC = { S: null, k: '' };
export function capacity(S, m = S.m) {
  const key = m + '|' + S.m + '|' + S.staff.length + '|' + S.pol.meal + S.pol.shift + S.pol.close + S.pol.din + S.pol.kata + '|' + S.mods.length + '|' + S.log.length + '|' + (S.tick || 0); if (CC.S === S && CC.k.has?.(key)) return CC.k.get(key); if (CC.S !== S || !CC.k.has || CC.k.size > 40) CC = { S, k: new Map() };
  const h = hoursOf(S, m), P = perRoom(S), cap = [], why = [], ci = [], Rm = S.inn.rooms, hlp = S.own.u.multi ? .95 : .5;
  for (let t = 0; t < 3; t++) {
    const D0 = x => h.day[x] * h.pk[t]; let n = Rm, b = 'naka', v = 1e9; for (const x of X3) { const z = (D0(x) - P.fix[x]) / P[x]; if (z < v) { v = z; b = x; } }
    for (; n > 0; n--) { let lack = 0, rest = 0, w = 0, bx = b; for (const x of X3) { const d = P.fix[x] + P[x] * n - D0(x); if (d > 0) { lack += d; if (d / P[x] > w) { w = d / P[x]; bx = x; } } else rest -= d; } if (lack <= rest * hlp) break; b = bx; }
    const it = P.ita > .02 ? Math.max(0, (D0('ita') - P.fix.ita) / P.ita) : 999, i2 = it > 900 ? it : it + Math.ceil(Rm * SHI); ci.push(Math.floor(it)); if (i2 < n) { n = Math.floor(i2); b = 'ita'; } cap.push(clamp(n, 0, Rm)); why.push(it < n && it / Math.max(1, n) < .75 ? 'ita' : b);
  }
  const c = { ...h, P, cap, why, ci }; CC.k.set(key, c); return c;
}

/* 体力の見こみ */
export function hpPlan(S, m = S.m) {
  const { pol, own, inn } = S, it = [], r1 = x => Math.round(x * 10) / 10, mo = month(m), g = inn.gear, c = capacity(S, m), l = S.last, occ = l ? l.occ : .4, nF = crew(S, 'fro').reduce((a, s) => a + (s.n || 1), 0), full = Y.nightsOf(m).filter(n => n.t).length * clamp(occ * 1.3);
  it.push(['帳場と、玄関のおむかえ', -r1(9 - Math.min(5, nF * 1.5) - (g.check ? 1.4 : 0) - (g.pms ? 1.2 : 0))]); it.push(['夜中の「お湯が出ません」', -r1(g.boiler ? 1 : 2.6)]); it.push([`いそがしい夜（${Math.round(full)}回）`, -r1(full * .42)]);
  if (c.cap[1] < inn.rooms * .7 || c.cap[0] < inn.rooms * .5) it.push(['足りない人の分を、自分が動く', -r1(clamp((inn.rooms * .7 - c.cap[1]) / inn.rooms * 14, 1.5, 8))]);
  it.push([S.own.u.saisei ? '銀行と、お金の計算（計画がある）' : '銀行と、お金の計算', S.own.u.saisei ? -2 : -4]); if (crew(S).length) it.push(['働く人の相談と、休みの表', -r1(crew(S).length * .5 * (1.35 - own.mng))]); if (pol.meet) it.push(['1人ずつと話す時間', -2.5]); if (pol.higa) it.push(['日帰りの人の受付', pol.higa === 2 ? -2.4 : -1.4]);
  if (pol.week === 2) it.push(['毎日の値段を決める', -2]); if (inn.wear > 55) it.push(['こわれた所を直して回る', -r1((inn.wear - 50) * .09)]);
  for (const id in pol.ms) { const p = pol.ms[id]; if (p.mode === 1 && D.MEAS[id].self) it.push([D.MEAS[id].s, -D.MEAS[id].self]); else if (p.mode === 3 && !p.once) it.push([D.MEAS[id].s + '（業者と打ち合わせ）', -1]); }
  for (const id in pol.st) if (D.STUDY[id].hp) it.push([D.STUDY[id].n, -D.STUDY[id].hp]); if (pol.mk) it.push(['マケスクで勉強', -2]); for (const p of S.proj) it.push([D.COURSE[p.k].n, -r1(D.COURSE[p.k].hp / D.COURSE[p.k].mon)]);
  const h = Object.values(pol.hire).filter(x => x !== 'off').length; if (h) it.push(['人さがしと面接', -1.2 * h]); if (mo === 12) it.push(['大そうじと、お正月の用意', -3]);
  it.push([pol.close ? `休館日に休む（週${pol.close}日）` : '合間に、休む', [24, 31, 36, 40][pol.close]]); const sum = r1(it.reduce((a, b) => a + b[1], 0)); return { it, sum, end: clamp(own.hp + sum, 0, 100) };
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
export const skillOf = (S, id) => clamp(S.own.web + (S.own.sk[id] || 0) + (['dm', 'line', 'shokai', 'ryoko', 'review'].includes(id) ? (S.own.omo - 45) / 90 : 0), 0, .8);
export const webBest = S => crew(S, 'fro').concat(crew(S, 'naka')).sort((a, b) => b.web - a.web)[0];
export function qual(S, id) { const p = S.pol.ms[id]; if (!p?.mode) return 0; if (p.mode === 1) return skillOf(S, id); if (p.mode === 2) { const b = webBest(S); return b ? b.web : 0; } return p.v.q; }

/* ── ねらう言葉ごとの順位 ── */
export const words = S => Object.keys(D.WORDS).filter(k => { const w = D.WORDS[k]; return (!w.on || S.mk.on) && (!w.need || can(S, w.need)); });
export const wordName = (S, k) => D.WORDS[k].n.replace('{街}', townWord(S.mk.name));
const NM0 = { pt: {}, seo: 0, ai: 0, ref: 1, churn: 1, walk: 1, g: 0, z: 0, stf: 0, ad: 0 };
export const nm = S => S.nm ?? S.cfg.name, NMAX = 16, nameCost = S => R1000(240000 * (1 + S.inn.rooms / 30));
export const nameFx = S => S.cfg.nv ? nameOf(nm(S), S.mk) : NM0;
export function nameRank(mk, name) {
  const N = nameOf(name, mk), n = Math.max(3, Math.min(20, mk.nR + 1)), base = V.mapPt(35, 60, 4.1, 4, 1), sp = i => 66 - 32 * Math.pow(i / Math.max(1, n - 1), .72) * (1 + .02 * n), at = p => { let r = 1; for (let i = 0; i < n - 1; i++) if (sp(i) + 3 > base + p) r++; return r; };
  return { N, r: ['ryokan', mk.on ? 'onsen' : 'osusume', 'osusume', 'hitori'].filter((k, i, a) => a.indexOf(k) === i).map(k => ({ k, n, a: at(0), b: at(N.pt[k] || 0) })) };
}
export function rename(S, n, free) { n = String(n || '').trim().slice(0, NMAX); const c = free ?? nameCost(S); if (!n || n === nm(S) || nameOf(n, S.mk).ng.length || S.cash < c || (free == null && S.flags.ren > S.m - 6)) return false; pay(S, c, '看板とのれんのかけかえ、名前を変える手つづき'); S.nm = n; S.flags.ren = S.m; mod(S, 'word', .8, 4, '宿の名前が変わって、まだ覚えられていない'); S.reg.x *= .7; return true; }
export const aiTop = (S, ta) => Math.min(.94, .42 + [0, .13, .15][S.pol.ota] + .12 * clamp(S.lv.hp / 60) + .06 * clamp(S.fame) + .05 * clamp(S.rev.n / 300) + (S.pol.kata ? .08 * S.kt / 100 : 0) + (ta ? .12 : 0));
export function wordTable(S) {
  const { mk, lv, rev, pol } = S, ai = aiShare(S.m), pen = S.flags.pen > S.m ? 24 : 0, sg = [], N = nameFx(S), tm = isTr(S, 'meo'), ts = isTr(S, 'seo'), ta = isTr(S, 'llmo'), stop = S.flags.stop > S.m, ok = new Set(words(S)), A = { map: {}, seo: {}, ai: {} }, den = { map: {}, seo: {}, ai: {} };
  for (const k in D.WORDS) {
    const w = D.WORDS[k]; if (w.on && !mk.on) continue; const v = w.v, me0 = ok.has(k); let row = null;
    if (me0) {
      const f = pol.words.includes(k), au = S.fame * 10, kb = pol.kata && D.KATA[pol.kata].w.includes(k) ? S.kt * .12 : 0;
      const me = { map: V.mapPt(lv.meo * (f || tm ? 1 : .74), rev.n, rev.avg, 4, f, pen) + (N.pt[k] || 0) + (tm ? lv.meo * .05 : 0) + kb * .5 - (stop ? 90 : 0), seo: lv.hp ? V.seoPt(lv.seo * (f || ts ? 1 : .52), rev.n, lv.hp, f, au) + N.seo + kb : null, xm: stop ? 0 : tm ? 1.3 : 1, xs: ts ? 1.6 : 1, xa: ta ? 1.5 : 1, ai: N.ai + V.aiPt(lv.llmo * (f || ta ? 1 : .52), rev.n, rev.avg, lv.hp, f, au, [0, 6, 7][pol.ota]) + kb };
      const L = V.rankings(S, k, me), n = v * (.25 + 1.6 * mk.fame) * (1 + mk.yado / 60) * 3.2, rk = Z => Z.findIndex(x => x.me) + 1, ga = L.A.find(x => x.me), tp = aiTop(S, ta) / .95, ms = k === 'higa' ? .85 : .34;
      row = { k, f, name: wordName(S, k), n: L.M.length + mk.oth, map: rk(L.M), seo: me.seo == null ? 0 : rk(L.G), ai: ga.p * tp, aiR: rk(L.A), L, vm: n * ms * (1 - ai * .4), vs: n * (1 - ms) * (1 - ai * .7), va: n * ai * .78 * (w.ai || 1), m0: N.pt[k] ? L.M.filter(x => !x.me && x.s >= me.map - N.pt[k]).length + 1 : 0, fm: V.facOf(S, L.M, mk.oth), fs: me.seo == null ? 0 : V.facOf(S, L.G.filter(x => !x.por), mk.oth), fa: V.facOf(S, L.A, mk.oth) * tp };
      sg.push(row);
    }
    for (const s in w.seg) { const z = v * w.seg[s]; for (const [c, q] of [['map', 'fm'], ['seo', 'fs'], ['ai', 'fa']]) { const zz = z * (c === 'ai' ? w.ai || 1 : 1); den[c][s] = (den[c][s] || 0) + zz; if (row) A[c][s] = (A[c][s] || 0) + zz * row[q]; } }
  }
  for (const c in A) for (const s in A[c]) A[c][s] /= den[c][s]; for (const c in A) if (A[c].dan == null) A[c].dan = c === 'seo' ? (A.seo.nen || 0) * .6 : 0;
  sg.A = A; sg.higa = sg.find(x => x.k === 'higa')?.fm || 0; return sg;
}

/* ── 操作（記録して、あとで同じ運のまま計算し直せる） ── */
export function act(S, a, silent) {
  const [t, x, y] = a; let ok = true; if (S.over) return false; S.tick = (S.tick || 0) + 1;
  if (t === 'pol') ok = policy(S, x, y);
  else if (t === 'hire') { if (!D.ROLES[x] || (y !== 'off' && !D.HIRE[y]?.p[x])) ok = false; else S.pol.hire[x] = y; }
  else if (t === 'offer') { if (!D.ROLES[x]) ok = false; else S.pol.w[x] = clamp(R1000(y), minWage(S, x), 700000); }
  else if (t === 'words') { const L = [...new Set(x)].filter(k => words(S).includes(k)).slice(0, 3); if (!L.length) ok = false; else S.pol.words = L; }
  else if (t === 'ms') ok = setMeas(S, x, y || { mode: 0 }); else if (t === 'st') ok = study(S, x, y); else if (t === 'crs') ok = course(S, x);
  else if (t === 'eq') ok = buy(S, x, y); else if (t === 'take') ok = take(S, x, y); else if (t === 'no') S.cand = S.cand.filter(c => c.id !== x);
  else if (t === 'fire') { const s = S.staff.find(c => c.id === x); if (s) { leave(S, s); pay(S, s.wage * (s.n || 1), 'やめてもらう人への手当'); S.wr -= 7; S.staff.forEach(z => { z.mood = clamp(z.mood - 9, 0, 100); }); } else ok = false; }
  else if (t === 'raise') { const s = S.staff.find(c => c.id === x); if (s) { s.wage += y; s.mood = clamp(s.mood + 12, 0, 100); s.ind = Math.max(0, (s.ind || 0) - 6); } else ok = false; }
  else if (t === 'up') { if (S.flags.upAll > S.m - 3 || !S.staff.length) ok = false; else { S.flags.upAll = S.m; S.staff.forEach(s => { s.wage = R1000(s.wage * (1 + x / 100)); s.mood = clamp(s.mood + 3 * x, 0, 100); }); } }
  else if (t === 'boss') { const s = S.staff.find(c => c.id === x && c.role === 'ita'); if (s && !boss(S)) { s.boss = 1; s.wage = R1000(s.wage * 1.2); s.mood = clamp(s.mood + 16, 0, 100); s.ind = Math.max(0, (s.ind || 0) - 16); } else ok = false; }
  else if (t === 'rest') { if (S.m - (S.flags.rest ?? -9) < 6 || [8, 12, 1, 5].includes(month(S.m))) ok = false; else { S.flags.rest = S.m; hpAdd(S, 24); S.flags.kyuA = S.m; S.staff.forEach(s => { s.mood = clamp(s.mood + 6, 0, 100); }); } }
  else if (t === 'loan') ok = borrow(S, x, y); else if (t === 'resche') ok = resche(S); else if (t === 'due') ok = splitDue(S); else if (t === 'name') ok = rename(S, x); else if (t === 'talk') { hpAdd(S, -1); S.flags['tk' + x] = 1; }
  else if (t === 'less') { if (S.inn.rooms - x < 6 || S.flags.less > S.m - 12) ok = false; else { S.flags.less = S.m; S.inn.rooms -= x; S.inn.rot = Math.min(S.inn.rot, S.inn.rooms); S.inn.wear = Math.max(6, S.inn.wear * (1 - x / (S.inn.rooms + x) * .8)); S.inn.shut = (S.inn.shut || 0) + x; } }
  else if (t === 'ask') { const e = S.ev.find(e => e.id === x && !e.sel); if (e && !e.asked) { e.asked = 1; EVENTS[x].ask?.f(S, e); } else ok = false; }
  else if (t === 'ev') { const e = S.ev.find(e => e.id === x && !e.sel); if (e) { const c = EVENTS[x].c(S, e); e.sel = 1; e.pick = y; const z = c[Math.min(y, c.length - 1)]; e.res = z.f ? z.f(S, e, (...k) => rnd(S.seed, S.m, 'e' + x, ...k)) || '' : ''; } else ok = false; }
  S.tick++; if (ok && !silent) S.log.push([S.m, a]); return ok;
}
function policy(S, k, v) {
  const P = S.pol; if (P[k] === undefined || typeof P[k] === 'object') return false;
  if (k === 'fee') { v = clamp(Math.round(v / 100) * 100, 4000, 80000); if (v === P.fee) return false; const up = v / P.fee - 1; if (up > .09 && S.reg.c) S.reg.c *= 1 - clamp(up * .25, 0, .12); if (up > 0) S.flags.up = S.m; }
  if (k === 'week' && (!D.WEEK[v] || (D.WEEK[v].need && !can(S, D.WEEK[v].need)))) return false;
  if (k === 'boost' && !P.ota && v) return false;
  if (k === 'meal') { const M = D.MEAL[v]; if (!M || v === P.meal || (M.need && !can(S, M.need)) || (M.min && S.inn.rooms < M.min)) return false; if (P.meal === 'heya') { S.reg.c *= .96; S.staff.filter(s => s.role === 'naka').forEach(s => { s.mood = clamp(s.mood + 5, 0, 100); }); } if (M.cook < .5 && D.MEAL[P.meal].cook > .5) { S.reg.c *= .82; S.staff.filter(s => s.role === 'ita').forEach(s => { s.mood = clamp(s.mood - 26, 0, 100); }); } }
  if (k === 'kata') { if (v === P.kata) return false; if (v) { const K = D.KATA[v]; if (!K || !K.need.every(n => can(S, n)) || S.cash < K.cost) return false; pay(S, K.cost, `「${K.s}」になる用意`); S.kt = P.kata ? 4 : 8; S.flags.kata = S.m; } else S.kt = 0; }
  if (k === 'shift') { if (v === P.shift) return false; S.staff.filter(s => s.role !== 'uke').forEach(s => { s.mood = clamp(s.mood + (v ? 14 : -18), 0, 100); }); }
  if (k === 'close') { if (!D.CLOSE[v]) return false; if (v > P.close) S.staff.forEach(s => { s.mood = clamp(s.mood + 5 * (v - P.close), 0, 100); }); else S.staff.forEach(s => { s.mood = clamp(s.mood - 8 * (P.close - v), 0, 100); }); }
  if (k === 'ota' && v === 0 && P.ota) P.boost = 0;
  if (k === 'food' && v < P.food) S.staff.filter(s => s.role === 'ita').forEach(s => { s.mood = clamp(s.mood - 14, 0, 100); });
  P[k] = v; return true;
}
function setMeas(S, id, p) {
  const M = D.MEAS[id], cur = S.pol.ms[id]; if (!M) return false;
  if (p.mode && ((M.need && !can(S, M.need)) || (M.need2 && !can(S, M.need2)) || (p.mode === 1 && M.noself && !M.plans) || (p.mode === 2 && (!M.staff || !webBest(S))) || (p.mode === 3 && ((!M.pro && !M.ad) || !p.v)) || p.mode > 3)) return false;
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
function course(S, k) { const C = D.COURSE[k]; if (!C || S.own.u[k] || S.proj.some(p => p.k === k) || S.proj.length >= 2 || S.cash < C.cost) return false; if (C.cost) pay(S, C.cost, C.n); S.proj.push({ k, end: S.m + C.mon }); return true; }

/* ── 設備と工事 ── 値段は、部屋の数で変わる */
const ESC = { shokuji: .75, boiler: .8, led: 1, robo: .5, check: .4, gaikan: .5, dorm: .6, pms: .35, sc: .2, engine: .2, kashi: .15, sauna: .2, barrier: 0 };
export const price4 = (S, id) => { const n = S.inn.rooms, up = infl(S.m, .028); return R1E4(up * (id === 'renew' ? D.LEVELS[Math.min(3, S.inn.lv + 1)].per * n : id === 'bed' ? 130000 * n : id === 'taishin' ? 950000 * n : id === 'repair' ? 4600 * S.inn.wear * n : id === 'rot' ? 17000000 : D.EQUIP[id].cost * Math.pow(n / 15, ESC[id] ?? 0))); };
export const leaseFee = c => R100(c * .0158);                                         // 6年リースの月額
export const LEASE = 72;
export const hojoOn = S => (S.flags.hojo ?? -1) >= S.m && (S.flags.hojoN || 0) > 0;     // 補助金に選ばれている間
export const subOf = (S, id) => { const E = D.EQUIP[id]; return E.sub && hojoOn(S) ? Math.min(S.flags.hojoN, R1E4(price4(S, id) * E.sub)) : 0; };
export function eqOK(S, id) { const s = S.inn, E = D.EQUIP[id]; if (!E) return 'no'; if (id === 'renew') return s.lv >= 3 ? 'max' : S.koji.length ? 'koji' : ''; if (id === 'rot') return s.rot + 2 > Math.floor(s.rooms * .7) ? 'max' : S.koji.length ? 'koji' : ''; if (id === 'repair') return s.wear < 14 ? 'max' : ''; if (s.gear[id]) return 'have'; if (id === 'kashi' && s.rooms < 7) return 'small'; if (E.need && !can(S, E.need)) return 'need'; return ''; }
function buy(S, id, how) {
  const s = S.inn, E = D.EQUIP[id]; if (!E || eqOK(S, id)) return false; const c = price4(S, id), ls = how === 'lease' && E.lease, ln = how === 'loan'; if (!ls && !ln && S.cash < c) return false; if (ln && loanMax(S, 'setsu') < c) return false;
  if (ln) { S.loans.push({ k: 'setsu', b: c, p: c, r: .034, n: 180, g: 6, name: `${E.n}の借入（公庫）` }); S.cash += c; S.once.push([`${E.n}の借入`, c]); }
  const sb = ls ? 0 : subOf(S, id); if (sb) { S.recv.push({ m: S.m + 8, n: sb, label: `補助金（${E.n}）` }); S.flags.hojoN -= sb; }
  if (id === 'renew') { s.lv++; s.wear = Math.max(4, s.wear - 26); S.koji.push({ k: id, to: S.m + 2, n: Math.ceil(s.rooms / 2) }); S.flags.photo = S.m + 14; } else if (id === 'rot') { s.rot += 2; S.koji.push({ k: id, to: S.m + 2, n: 2 }); S.flags.photo = S.m + 10; } else if (id === 'repair') s.wear = Math.max(6, s.wear - 36);
  else { s.gear[id] = S.m + 1; if (id === 'kashi') { s.rooms--; S.flags.photo = S.m + 8; } if (id === 'taishin') s.wear = Math.max(4, s.wear - 8); if (id === 'shokuji') S.flags.shk = S.m; if (id === 'dorm') S.staff.forEach(z => { z.mood = clamp(z.mood + 6, 0, 100); }); }
  if (c > 2e6 && !ls) s.inv = (s.inv || 0) + c - sb; s.brk = kojiN(S); if (ls) S.leases.push({ k: id, n: E.n, fee: leaseFee(c), to: S.m + LEASE }); else pay(S, c, E.n); return true;
}
/* 工事や故障で、売れない部屋の数 */
export const kojiN = (S, m = S.m) => Math.min(S.inn.rooms - 1, S.koji.reduce((a, k) => a + (k.to > m ? k.n : 0), 0));

/* ── お金を借りる・返すのを待ってもらう ── */
export const SOC = 1.155, LIVE = 250000;
const opY = (S, n = 12) => { const h = S.hist.slice(-n); return h.length ? h.reduce((a, b) => a + b.oper, 0) / h.length : 0; };
export const loanSum = S => S.loan.b + S.loans.reduce((a, l) => a + l.b, 0);
export function loanMax(S, k) {
  const held = S.loan.hold > S.m, y = opY(S);
  if (k === 'family') return S.flags.family ? 0 : 1500000;
  if (k === 'biz') { const v = Math.floor((3000000 - S.loans.filter(l => l.k === 'biz').reduce((a, l) => a + l.b, 0)) / 1e5) * 1e5; return v >= 2e5 ? v : 0; }
  if (S.hist.length < 6 || (held && !S.own.u.saisei)) return 0; const cap = Math.max(0, y * 12 * (S.own.u.saisei ? 11 : 8) - (loanSum(S) - S.debt0 * .55)) * clamp(.4 + S.bank / 90, .3, 1.35);
  if (k === 'setsu') return clamp(R1E4(cap), 0, 6e8); return S.flags.kouko > S.m - 8 ? 0 : clamp(R1E4(Math.min(cap, S.hist.slice(-12).reduce((a, b) => a + b.sales, 0) / Math.min(12, S.hist.length) * 2.2)), 0, 6e7);
}
function borrow(S, k, n) {
  n = Math.min(+n || Infinity, loanMax(S, k)); if (!(n > 0)) return false;
  if (k === 'family') { S.flags.family = 1; S.loans.push({ k, b: n, p: n, r: 0, n: 60, g: 12, name: '親せきから借りたお金' }); } else if (k === 'biz') S.loans.push({ k, b: n, p: n, r: .148, n: 36, g: 0, name: 'ビジネスローン（年14.8%）' });
  else { S.flags.kouko = S.m; S.loans.push({ k: 'un', b: n, p: n, r: .0385, n: 84, g: 3, name: '運転資金の借入（公庫・信用金庫）' }); }
  gain(S, n, '借りたお金'); return true;
}
/* 元金を1年待ってもらう。そのあいだは、新しく借りられない */
export const canResche = S => !(S.loan.hold > S.m) && S.loan.b > 0 && !S.flags.rsNo;
/* 役所に、税金を12回に分けてもらう */
export const dueOf = S => S.recv.find(x => x.due);
function splitDue(S) { const d = dueOf(S); if (!d) return false; S.recv = S.recv.filter(x => x !== d); const n = R1000(-d.n * 1.01 / 12); for (let i = 0; i < 12; i++) S.recv.push({ m: Math.max(S.m, d.m) + i, n: -n, label: `税金の、分けた分（${i + 1}／12）` }); hpAdd(S, -3); return true; }
function resche(S) { if (!canResche(S)) return false; S.loan.hold = S.m + 12; S.flags.rs = (S.flags.rs || 0) + 1; S.flags.rsM = S.m; S.bank = clamp(S.bank - 8, 0, 100); hpAdd(S, -4); return true; }
/* その月に返す元金 */
export const prinOf = (l, m) => l.b <= 0 || l.hold > m || m - (l.t0 ?? m) < (l.g || 0) ? 0 : Math.min(l.b, l.p / l.n);

/* ── 人 ── */
export const minWage = (S, k) => R1000(S.mk.wage * Math.pow(1.04, Math.floor((S.m + 6) / 12)) * D.ROLES[k].h);
export function leave(S, s) {
  const b = !!s.boss; S.staff = S.staff.filter(z => z !== s); let reg = 0; if (b) { reg = Math.round(S.reg.c * .05); S.reg.c -= reg; if (S.pol.kata === 'ryori') S.kt *= .35; } return { b, reg };
}
/* 板長が、近くに小さな宿を開く */
export function indep(S, s, o = {}) {
  const x = leave(S, s), r = (...k) => rnd(S.seed, 'ind', s.id, ...k), id = 'x' + (S.deshi.length + 1), R = V.make(S, id, 'ex', {}, 1);
  R.st = 'new'; R.op = S.m + (o.wait ?? 5); R.d = 500 + Math.round(120 * r('d')) * 10; R.q = clamp(s.skill + 6, 50, 94); R.ex = id; R.hp = 72; S.rv.push(R);
  const d = { id, sid: s.id, name: s.name, g: s.g, face: s.face, age: s.age, m: S.m, rel: o.rel ?? 0, st: 'open', shop: R.n }; S.deshi.push(d); S.flags.ind = (S.flags.ind || 0) + 1; return { ...x, d };
}
export function yes(S, c, add = 0) { const w = (c.wage + add) / (wageNow(S, c.role, c.yrs) * (D.HIRE[c.src]?.k || 1)), b = { haken: .97, hello: .6, site: .58, resort: .72, toku: .8, agent: .62, friend: .9 }[c.src] ?? .6; return clamp(b + (w - 1) * 2.2 + (S.wr - 50) * .007 + (S.pol.shift ? .1 : -.06) + .035 * S.pol.close + (S.inn.gear.dorm && ['resort', 'toku'].includes(c.src) ? .12 : 0), .05, .97); }
function take(S, id, add = 0) {
  const c = S.cand.find(c => c.id === id); if (!c) return false; S.cand = S.cand.filter(z => z !== c); add = add | 0;
  if (rnd(S.seed, S.m, 'yes', id) > yes(S, c, add)) { S.said = { ok: 0, name: c.name, role: c.role, id }; S.flags.no = (S.flags.no || 0) + 1; return true; }
  const wage = c.wage + add, s = { ...c, wage, start: S.m + (c.src === 'toku' ? 6 : c.src === 'resort' || c.src === 'haken' || c.src === 'friend' ? 0 : 1), since: S.m, mood: 70, ind: 0 }; if (c.mon) s.to = s.start + c.mon; if (c.fee) pay(S, c.fee, '人材紹介の手数料'); if (c.src === 'toku') pay(S, D.HIRE.toku.once * s.n, '海外から来てもらう手つづき');
  if (!c.mon) S.staff.filter(z => z.role === c.role && z.skill >= c.skill && z.wage < wage * .97).forEach(z => { z.mood = clamp(z.mood - 7, 0, 100); S.gyaku = 1; }); S.staff.push(s); S.pol.hire[c.role] = 'off'; S.said = { ok: 1, name: c.name, role: c.role, id, to: s.start }; return true;
}

/* ── 出来事 ── */
function genEvents(S) {
  const out = [], ease = S.m < 24 ? 1 : S.m < 48 ? .85 : .7; if (S.over) return out;
  for (const id in EVENTS) { const e = EVENTS[id]; if (e.x || (e.once && S.done[id] != null)) continue; if (S.done[id] != null && S.m - S.done[id] < (e.cool || 8)) continue;
    let p = e.p(S); if (!e.pri && p < 1) p *= ease; if (p > 0 && rnd(S.seed, S.m, 'ev', id) < p) out.push({ id, w: rnd(S.seed, S.m, 'evw', id) - (e.pri || 0) }); }
  out.sort((a, b) => a.w - b.w); const r = out.slice(0, 2); for (const id in EVENTS) { const e = EVENTS[id]; if (e.x && (S.done[id] == null || !e.once && S.m - S.done[id] >= (e.cool || 6)) && !r.some(q => EVENTS[q.id].x) && e.p(S)) r.unshift({ id }); }
  return r.filter((e, i) => { const E1 = EVENTS[e.id]; if (i && !(E1.p(S) > 0)) return false; const d0 = S.done[e.id]; S.done[e.id] = S.m; e.kai = (S.evN?.[e.id] || 0) + 1;
    try { if (E1.init) E1.init(S, e, (...k) => rnd(S.seed, S.m, 'i' + e.id, ...k)); E1.t(S, e); if (!E1.c(S, e).length) throw new Error('選ぶものがない ' + e.id); (S.evN ||= {})[e.id] = e.kai; return true; } catch (x) { if (globalThis.STRICT) throw x; if (d0 == null) delete S.done[e.id]; else S.done[e.id] = d0; return false; } });   // 1つの出来事がこわれても、ゲームは止めない
}
/* 会社の税金（おおよそ）。昔の赤字があるうちは、ほとんどかからない */
export function taxOf(S, p) { if (p <= 0) { S.tax.loss += -p; return 70000; } const u = Math.min(S.tax.loss, p); S.tax.loss -= u; p -= u; return Math.round(70000 + p * (p > 8e6 ? .3 : .23)); }

/* ── 1か月すすめる ── */
const COLD = [1.42, 1.42, 1.22, 1, .86, .8, .84, .88, .82, .9, 1.08, 1.34], ELE = [1.1, 1.08, .98, .9, .92, 1, 1.16, 1.22, 1.08, .92, .94, 1.06];
export function step(S) {
  if (S.over) return null;
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], d = typeof E.auto === 'function' ? E.auto(S, e) : E.auto ?? E.c(S, e).length - 1; act(S, ['ev', e.id, d], true); }
  const { mk, inn, pol, own, lv, rev } = S, m = S.m, mo = month(m), r = (...k) => rnd(S.seed, m, ...k), t = m / 12, last = S.last, spend = {}, news = S.news.splice(0), g = inn.gear, u = own.u; S.tick = (S.tick || 0) + 1;
  S.aiS = aiShare(m); S.koji = S.koji.filter(k => k.to > m); inn.brk = kojiN(S); for (const x of S.recv) if (x.m === m) gain(S, x.n, x.label); S.recv = S.recv.filter(x => x.m > m);
  // 集客のしかけの力
  if (S.flags.hpNew && S.flags.hpNew.m <= m) { const h = S.flags.hpNew; lv.hp = Math.max(lv.hp * .6, h.q); S.flags.hpMon = h.mon; S.flags.hpTr = h.tr || 0; S.flags.hpNew = null; news.push(['hp', '', '新しいホームページが、公開されました。']); } lv.hp = Math.max(0, lv.hp - (S.flags.hpTr ? 0 : .34));
  for (const id of ['meo', 'review', 'seo', 'llmo', 'sns', 'line', 'dm', 'shokai', 'ryoko']) {
    const M = D.MEAS[id], E = eff(S, id), p = E.p;
    if (E.k) lv[id] = Math.min(100, lv[id] + M.grow * 3.2 * E.k * Math.max(.2, 1 - lv[id] / 118));
    else if (p && p.mode && !(M.need && !can(S, M.need)) && !(M.need2 && !can(S, M.need2))) { const q = qual(S, id), cap = 100 * (.22 + .78 * q), age = m - p.since, k = age < (M.wait || 0) ? .3 : 1; lv[id] = lv[id] > cap ? Math.max(cap, lv[id] - M.decay * .5) : Math.min(cap, lv[id] + M.grow * (.35 + .9 * q) * k * Math.max(.12, 1 - lv[id] / cap)); if (p.mode === 1) own.sk[id] = Math.min(.36, (own.sk[id] || 0) + .011); }
    else lv[id] = Math.max(id === 'meo' ? 5 : id === 'ryoko' ? 8 : 0, lv[id] - M.decay);
  }
  lv.eng = clamp((u.eng ? 56 : 6) + crew(S).filter(s => s.gk).length * 9 + (pol.kata === 'tabi' ? .16 * S.kt : 0), 0, 100);
  const kp = pol.ms.kanban; S.kan += ((kp?.mode ? [.35, .7, 1.05][kp.plan] : 0) - S.kan) * (kp?.mode ? .25 : .1);
  // 宿の型は、何年もかけて育つ
  if (pol.kata) S.kt = kataOK(S, pol.kata) ? Math.min(100, S.kt + (2.1 + 1.2 * lv.sns / 100 + 1 * lv.review / 100 + .8 * lv.seo / 100 + .8 * lv.llmo / 100) * Math.max(.25, 1 - S.kt / 120)) : Math.max(0, S.kt - 3);
  // 学び
  for (const p of [...S.proj]) if (m + 1 >= p.end) { S.proj.splice(S.proj.indexOf(p), 1); u[p.k] = 1; if (p.k === 'saisei') { S.bank = clamp(S.bank + 16, 0, 100); own.mng = Math.min(.9, own.mng + .05); } if (p.k === 'multi') own.mng = Math.min(.9, own.mng + .04); news.push(['study', '', `「${D.COURSE[p.k].n}」が、できるようになりました。`]); }
  own.omo = Math.min(94, own.omo + .06 + (pol.st.omoten ? .2 : 0)); if (pol.mk) own.web = Math.max(own.web, Math.min(.62, own.web + .014)); if (pol.st.juku) own.mng = Math.min(.86, own.mng + (pol.st.juku.q > .45 ? .007 : .001)); own.mng = Math.min(.8, own.mng + .0012); S.fame = clamp(S.fame - .0035 + (pol.st.kumiai ? .0026 : 0));
  // 予約が入る → 今月の夜が決まる
  const W = wordTable(S), F = Y.fill(S, W), N = Y.nightsOf(m), B = Y.page(S, m), cp = capacity(S, m), G0 = goodness(S), CH = Y.CH, chN = CH.map(() => 0), chV = CH.map(() => 0), rmS = inn.rooms - inn.brk; let nR = 0, nP = 0, ov = 0, full = 0, open = 0, capN = 0, shi = 0; const nt = [];
  N.forEach((n, d) => { const a = B.n[d], q = a.reduce((x, y) => x + y, 0), shut = Y.isShut(S, m, n) && !q, c = Math.min(rmS, cp.cap[n.t]); if (!shut) { open++; capN += c; } nR += q; nP += B.p[d]; a.forEach((x, i) => { chN[i] += x; chV[i] += B.v[d][i]; }); ov += Math.max(0, q - c); shi += Math.max(0, Math.min(q, c) - cp.ci[n.t]); if (q && q >= c * .95) full++; nt.push([n.t, shut ? 1 : 0, ...a]); });
  const occ = open ? nR / (open * inn.rooms) : 0, occA = nR / (N.length * inn.rooms), sp = 1 - clamp((ov / Math.max(1, nR)) * .5, 0, .2);
  // お客さんの満足
  const fp = fairP(S), ap = nP ? chV.reduce((a, b) => a + b, 0) / nP : pol.fee, pr = pol.fee / fp, ovR = nR ? ov / nR : 0, shR = nR ? shi / nR : 0, fR = open ? full / open : 0, want = 55 + .56 * (G0.q - 46) + .1 * (G0.omo - 54) - 30 * Math.max(-.22, pr - 1) - 34 * ovR - 9 * shR - 5 * fR + D.MEAL[pol.meal].sat + (D.MEAL[pol.meal].cook > .5 ? D.DIN[pol.din].s : 0) + (pol.kata ? .055 * S.kt : 0) + (g.kashi ? 1.6 : 0) + (u.allergy ? 1 : 0) + (pol.higa === 2 ? -2 : pol.higa ? -.6 : 0) + (inn.brk ? -2.5 : 0) + msum(S, 'sat'), sat = clamp(last ? last.sat + (want - last.sat) * .45 : want, 4, 98);
  // 入ってくるお金
  const t1 = chV.reduce((a, b) => a + b, 0) * sp, t2 = t1 * (.05 + .012 * D.FOOD[pol.food].c) + nP * 180, hig = pol.higa ? N.reduce((a, n) => a + (pol.higa === 1 ? (n.t ? 0 : 1) : n.t === 1 ? 1.5 : .85), 0) * 6.5 * mk.L.vis * (mk.on ? 1 : .45) * (.45 + 1.1 * mk.fame + .4 * mk.u) * Math.pow(inn.rooms / 15, .35) * (.6 + .55 * Math.min(2.2, W.higa || .4)) * (1 + .45 * S.kan) * clamp((S.rev.avg - 2.8) / 1.1, .3, 1.3) * (1 + .15 * inn.lv) : 0, t3 = hig * 850 * infl(m, .02), cxl = pol.mae ? (F.cv || 0) * .3 : 0, sales = Math.round(t1 + t2 + t3 + cxl);
  // 出ていくお金
  S.foodx *= 1 + .026 / 12; S.fuel = clamp(S.fuel + (1 + .012 * t - S.fuel) * .06 + (r('fu') - .5) * .05, .8, 2.2); const line = [], add = (k, l, n) => { n = Math.round(n); if (n) line.push([k, l, n]); }, cold = COLD[mo - 1] * (1 + (mk.cold - 1) * ([12, 1, 2, 3].includes(mo) ? 1 : .3)), iw = infl(m, .025), st = crew(S), fee = CH.map((k, i) => chV[i] * sp * Y.feeOf(S, k)), fees = fee.reduce((a, b) => a + b, 0), genka = pol.st.genka ? 1 - Math.min(.1, .012 * (m - pol.st.genka.since)) : 1;
  const food = nP * D.MEAL[pol.meal].c * D.FOOD[pol.food].c * Math.pow(kurai(S), .85) * S.foodx * genka * (pol.kata === 'ryori' ? 1 + .1 * S.kt / 100 : 1) * mget(S, 'food'); add('food', '料理の材料と飲み物', food + t2 * .3); if (shi) add('shi', '仕出し屋さんにたのんだ料理', shi * (nR ? nP / nR : 2.2) * 3200 * Math.pow(kurai(S), .6) * infl(m, .026));
  const lab = {}; let labS = 0; for (const s of st) { const c = s.wage * (s.n || 1) * SOC + (s.src === 'toku' ? D.HIRE.toku.keep * (s.n || 1) : 0); lab[s.role] = (lab[s.role] || 0) + c; labS += c; } if (mo === 12 || mo === 7) { const b = st.filter(s => !s.to && m - s.start >= 5).reduce((a, s) => a + s.wage * (s.n || 1), 0) * (S.flags.bonus ?? .3); labS += b; lab.bonus = b; } add('jin', '働く人の給料と保険', labS); add('zan', '手が足りない夜の、残業代', ov * 2900 * iw); add('part', '短い時間だけ来る人と、外にたのむ仕事', nR * 8300 * Math.pow(Math.max(0, kurai(S) - 1), 1.2) * infl(m, .03));
  add('fee', '予約サイト・旅行会社・カードの手数料', fees); const kq = Math.pow(Math.max(1, kurai(S)), .5), fuelN = (inn.rooms * 10500 + inn.rot * 34000 + nP * 480 * kq + hig * 60) * cold * (g.boiler ? .7 : 1) * S.fuel * (g.sauna ? 1.08 : 1) * (pol.close ? 1 - .06 * pol.close : 1), eleN = (inn.rooms * 7800 + nP * 250 * kq) * ELE[mo - 1] * (g.led ? .64 : 1) * infl(m, .03); add('util', 'ボイラーの燃料・電気・水道', (fuelN + eleN) * mget(S, 'util'));
  add('linen', 'ふとん・浴衣・タオルの洗濯と、部屋の消耗品', (nP * 720 * kurai(S) + hig * 90) * iw); add('fix', 'こわれた所の修理', inn.rooms * 9200 * (.75 + inn.wear / 110) * (1 + .4 * inn.lv) * Math.pow(Math.max(1, kurai(S)), .8) * (mk.L.sea ? 1.25 : 1) * iw); add('off', '電話・保険・税理士・庭の手入れなど', (140000 + inn.rooms * 12500) * infl(m, .02) + sales * .042); add('kotei', '建物と土地の税金', inn.rooms * 9500 + (inn.inv || 0) * .0085 / 12);
  let kp2 = 0; for (const k in g) kp2 += D.EQUIP[k]?.keep || 0; add('keep', 'ソフトと機械の代金', kp2 * Math.pow(inn.rooms / 15, .4)); S.leases = S.leases.filter(l => l.to > m); add('lease', 'リース', S.leases.reduce((a, l) => a + l.fee, 0));
  let ms = 0; const spx = (id, n) => { if (n) { spend[id] = Math.round(n); ms += n; } }; for (const id in pol.ms) { const p = pol.ms[id], M = D.MEAS[id]; let n = M.base || 0; if (M.plans) n = M.plans[p.plan]; else if (M.ad) n = p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0); else if (p.mode === 3) n += p.v.fee; spx(id, n * (M.ad ? 1 : infl(m, .015))); } if (S.flags.hpMon && lv.hp) spx('hp', S.flags.hpMon); if (S.flags.lease > 0) { spx('lease', 38000); S.flags.lease--; } add('promo', '集客のしかけ', ms);
  let stu = 0; for (const id in pol.st) stu += D.STUDY[id].mon; add('study', '勉強と、組合', stu); add('hire', '人さがしの広告', Object.values(pol.hire).reduce((a, x) => a + (D.HIRE[x]?.cost || 0), 0));
  const ct = Math.round(sales * .0455); add('ct', '消費税の分（あずかっているお金）', ct); let intr = 0, prin = 0; for (const l of [S.loan, ...S.loans]) { if (l.b <= 0) continue; if (l.t0 == null) l.t0 = m; intr += l.b * l.r / 12; const k = prinOf(l, m); l.b -= k; prin += k; } S.loans = S.loans.filter(l => l.b > 1); add('intr', '利子', intr);
  const costs = line.reduce((a, b) => a + b[2], 0), oper = sales - costs, live = Math.round(LIVE * infl(m, .02)); S.tax.prof += oper; S.tax.sales += sales; let tax = 0; if (mo === 3) { tax = taxOf(S, S.tax.prof - S.inn.rooms * 160000 - (inn.inv || 0) / 18); S.tax.ys.push(S.tax.sales); S.tax.prof = 0; S.tax.sales = 0; }
  const net = Math.round(oper - prin - live - tax); S.vat += ct; S.cash += net + ct; let vatP = 0; if (mo === 11 || mo === 5) { vatP = S.vat; S.cash -= S.vat; S.vat = 0; }
  // 口コミ
  { const rn = nR * (.021 + .058 * lv.review / 100) * (.7 + .6 * r('rv')), rv = clamp(1.6 + 3.45 * sig((sat - 46) / 12.5) + .12 * lv.review / 100 + (r('rq') - .5) * .3, 1, 5), n0 = Math.min(rev.n, 170); if (rn > 0) { rev.avg = (rev.avg * (n0 + 6) + rv * rn) / (n0 + 6 + rn); rev.n += rn; } }
  // 常連さん：連絡先を知っている人が、直接、また来る
  const Nm = nameFx(S), kpR = clamp((sat - 41) / 36, 0, 1.4) * .175 * (pol.kata ? 1 + .35 * S.kt / 100 : 1) * Nm.ref, ln = lv.line / 100, rg = S.reg, [oN, kN, dN, tN, hN, jN] = chN, c0 = rg.c, inC = kpR * ((tN + hN) * .9 + oN * (.1 + .55 * ln) + dN * .08 + kN * .02), mv = rg.x * .012 * (.3 + 2.2 * ln); rg.c = rg.c * (1 - .0112 * clamp(1.75 - (sat - 42) / 26, .5, 2.6) * Nm.churn) + inC + mv; rg.x = Math.max(0, rg.x * (1 - .02 * clamp(1.6 - (sat - 42) / 30, .6, 2.2)) - mv + kpR * oN * .8 * (.9 - .55 * ln)); rg.rv = .5 * (1 + .4 * ln + .3 * lv.dm / 100 + .12 * lv.shokai / 100) * (pol.kata ? 1 + .3 * S.kt / 100 : 1) * clamp(.72 + (sat - 50) * .012, .5, 1.25);
  if (lv.sns > 0 || S.fol > 0) { S.fol = S.fol * .989 + (5 + lv.sns * 1.05) * (.8 + .5 * mk.L.vis) * (lv.sns > 0 ? 1 : 0) * (isTr(S, 'sns') ? 2 : 1) * (1 + .12 * inn.lv + (pol.kata ? .4 * S.kt / 100 : 0)); if (lv.sns > 14 && r('buzz') < .006 + .03 * lv.sns / 100) { S.fol += 600 + 4200 * r('bz2') ** 2; mod(S, 'dem', 1.12 + .16 * r('bz2'), 2, '動画が、よく見られた'); S.buzzed = m; S.wr = Math.min(96, S.wr + 5); S.flags.buzz = m; } }
  S.fame = clamp(S.fame + (sat > 68 ? .0042 : sat > 60 ? .0016 : sat < 44 ? -.004 : 0) + (pol.kata && S.kt > 55 ? .0022 : 0));
  // 体力・古さ・よごれ
  const hpp = hpPlan(S, m); own.hp = clamp(own.hp + hpp.sum + (r('hp') - .5) * 3, 0, 100); inn.wear = clamp(inn.wear + .33 + (mk.L.sea ? .12 : 0) + (mk.yuki && [12, 1, 2].includes(mo) ? .16 : 0) + (pol.higa === 2 ? .06 : 0) - (g.boiler && g.led ? .04 : 0), 0, 100); const uk = cp.day.uke * open - (cp.P.fix.uke * open + cp.P.uke * nR); inn.dirt = clamp(inn.dirt + (12 + inn.wear * .1 + (pol.kata === 'inu' ? 7 : 0) + 70 * clamp(-uk / Math.max(60, cp.H.uke)) - inn.dirt) * .3, 0, 100);
  let sick = 0; if (own.hp <= 0) { sick = 1; own.hp = 44; pay(S, 120000, '病院代'); mod(S, 'own', .2, 2, 'あなたが倒れて休み'); (S.sick ||= []).push(m); }
  // 働く人
  const gone = [], load = capN ? nR / capN : 0; for (const s of [...S.staff]) {
    if (s.start > m) continue; s.yrs += 1 / 12; if (mo === 4) s.age++; if (mo === 10) s.wage = Math.max(s.wage, minWage(S, s.role)); const wr = s.wage / (wageNow(S, s.role, s.yrs) * (D.HIRE[s.src]?.k || 1)), uk1 = s.role === 'uke' ? .25 : 1;
    s.skill = Math.min(s.tal, s.skill + .28 * (.55 + .75 * own.mng) + (u.shikumi && s.yrs < 2 ? .8 : 0) + (pol.st.omoten && s.role === 'naka' ? .22 : 0) + (pol.st.genka && s.role === 'ita' ? .12 : 0));
    s.mood = clamp(s.mood + clamp(wr - 1, -.4, .25) * (wr < 1 ? 30 : 14) + (own.mng - .42) * 7 + D.SHIFT[pol.shift].mood * uk1 + [0, 1.3, 3, 3.6][pol.close] + (pol.meet ? 1.8 : 0) - 9 * Math.max(0, load - .82) - 26 * Math.min(.2, ovR) + (g.dorm && s.src !== 'start' ? .8 : 0) + (u.shikumi ? .6 : 0) + (S.wr - 50) * .02 - (own.hp < 25 ? 2.5 : 0) + (pol.meal === 'heya' && s.role === 'naka' ? -1 : 0) + (g.bed && s.role !== 'ita' ? .7 : 0) + (g.robo && s.role === 'naka' ? .6 : 0) + (60 - s.mood) * .19, 0, 100);
    if (s.boss) s.ind = clamp((s.ind || 0) + (.56 + (60 - s.mood) * .014 + (pol.kata === 'ryori' ? .5 * S.kt / 100 : 0) - (own.mng - .4) * .4 + (s.skill - 66) * .032 + (pol.food === 0 ? .8 : 0)) * (s.age < 62 ? 1.2 : .6), 0, 100);
    if (s.to && m + 1 >= s.to) { s.why = '約束の月が終わったため'; s.end = 1; gone.push(s); continue; } if (s.age >= 71 && r('old', s.id) < .006 + (s.age - 71) * .005) { s.why = '体が、きつくなったため'; s.old = 1; gone.push(s); continue; }
    const b = { naka: .0165, ita: .0125, fro: .0155, uke: .014 }[s.role] * (s.mood < 28 ? 4.2 : s.mood < 42 ? 2.3 : s.mood < 55 ? 1.4 : s.mood > 74 ? .55 : 1) * (mo === 3 ? 1.6 : 1) * (m - s.start < 3 ? 1.8 : 1) * (s.src === 'toku' ? .45 : s.src === 'start' && s.yrs > 10 ? .6 : 1) * (s.n > 1 ? .8 : 1) * (s.to ? .3 : 1); if (S.leaving?.id !== s.id && rnd(S.seed, m, 'quit', s.id) < b) gone.push(s);
  }
  gone.forEach(s => { s.why ||= s.mood < 56 ? pick(pol.shift ? ['ほかの宿の、高い給料にさそわれて', '腰を痛めて', '夜の仕事が、きつくて', 'あなたと、うまくいかなくて'] : ['昼の5時間の中抜けが、つらくて', 'ほかの宿の、高い給料にさそわれて', '休みが、ばらばらで', '腰を痛めて'], r('qw', s.id)) : pick(['家族の都合で', '引っこしのため', '親の世話のため', '別の街で、やってみたいことができて'], r('qw', s.id)); s.x = leave(S, s); S.wr = clamp(S.wr - (s.mood < 43 ? 5 : s.end || s.old ? 0 : 1), 0, 100); }); if (S.leaving && !S.staff.some(s => s.id === S.leaving.id)) S.leaving = null;
  const avM = S.staff.length ? S.staff.reduce((a, s) => a + s.mood, 0) / S.staff.length : 55; S.wr = clamp(S.wr + (avM - 57) * .05 + (50 - S.wr) * .012 + (lv.sns > 25 ? .35 : 0) + S.fame * .1 + (pol.shift ? .3 : -.1) + (g.dorm ? .1 : 0), 0, 100); S.bank = clamp(S.bank + (oper - prin > 0 ? .5 : -.7) + (S.cash < 0 ? -2.5 : 0) + (u.saisei ? .15 : 0) + (S.loan.hold > m ? -.2 : .1), 0, 100); S.cand = says(candidates(S), S);
  for (const d of S.deshi) { const R = S.rv.find(v => v.ex === d.id); if (R && R.st === 'closed' && d.st === 'open') { d.st = 'closed'; d.cl = m; } }
  // 記録
  const WW = W.map(w => ({ k: w.k, f: w.f, name: w.name, n: w.n, map: w.map, seo: w.seo, ai: w.ai, aiR: w.aiR, vm: w.vm, vs: w.vs, va: w.va, fm: w.fm, fs: w.fs, fa: w.fa, m0: w.m0 })), src = {}; for (const s in F.R.src) for (const k in F.R.src[s]) src[k] = (src[k] || 0) + F.R.src[s][k]; const srcS = Object.values(src).reduce((a, b) => a + b, 0) || 1, adr = {}; for (const k in F.R.ads) adr[k] = Math.round(nR * F.R.ads[k] / srcS * 10) / 10;
  const dir = nR ? (chN[3] + chN[4] + chN[5]) / nR : 0, inn2 = { rooms: inn.rooms, brk: inn.brk, lv: inn.lv, rot: inn.rot }, R = { m, y: year(m), mo, nR, nP, open, occ, occA, chN, chV: chV.map(x => Math.round(x * sp)), fee: fee.map(Math.round), fees: Math.round(fees), dir, ap: Math.round(ap), rp: nR ? Math.round(t1 / nR) : 0, sales, t1, t2, t3, cxl, hig, line, costs, oper, live, prin, tax, ct, vatP, net, cash: S.cash, vat: S.vat, hp: own.hp, sat, want, q: G0.q, good: G0, pr, fp: Math.round(fp), ov, shi, full, capN, cap: cp.cap, why: cp.why, load, ref: F.ref, refV: F.refV, cn: F.cn || 0, cv: F.cv || 0, lost: F.R.lost, c: F.R.c, list: F.R.A, src, adr, new: F.new, by: F.by, rev: { ...rev }, reg: { ...rg }, dReg: rg.c - c0, W: WW, wHig: W.higa, spend, lab, gone: gone.map(s => ({ id: s.id, name: s.name, role: s.role, why: s.why, age: s.age, face: s.face, g: s.g, end: s.end, old: s.old, boss: s.boss, n: s.n, x: s.x })), sick, staff: heads(S), avM, fol: S.fol, lv: { ...lv }, fame: S.fame, kt: S.kt, inn: inn2, wear: inn.wear, bank: S.bank, fuel: S.fuel, nt };
  // 見せる「ことわった部屋」。人手で閉めた部屋があった月は、開けていれば売れた部屋の数まで
  const lk = open * (inn2.rooms - inn2.brk) - Math.max(nR, capN); R.short = lk >= 4 ? 1 : 0; R.turn = Math.round(Math.min(R.ref, lk >= 4 ? lk : nR * .5));
  delete S.book[m]; if (last) delete last.nt; S.last = R; S.m = m; V.stepRivals(S, occA, news); R.news = news; R.rv = V.open(S).length + mk.oth; R.oneoff = S.once.reduce((a, b) => a + b[1], 0); R.once = S.once; S.once = []; S.hist.push(R); S.news = [];
  if (S.cash < 0) { S.red++; if (S.red >= 4) S.over = { why: 'cash', m }; } else S.red = 0; if (sick && S.sick.filter(x => x > m - 30).length >= 3) S.over = { why: 'body', m }; if (S.flags.sold) S.over = { why: 'sold', m };
  S.mods = S.mods.filter(x => x.to > m + 1); S.m++; S.tick++; if (!S.over && S.m >= D.MONTHS) S.over = { why: 'end', m }; S.ev = genEvents(S); return R;
}
/* ── 採用 ── 宿の仕事をさがす人1人に、求人は2件より多い */
const HSEA = [.8, .9, 1.25, 1.2, .95, .9, 1.1, .9, 1, 1.05, 1, .75];
export function pull(S, k) {
  const { pol } = S, w = pol.w[k] / wageNow(S, k), wg = V.open(S).filter(r => r.wage > S.m).length;
  return { pay: clamp(1 + (w - 1) * 5, .1, 2.4), shift: k === 'uke' ? 1 : D.SHIFT[pol.shift].hire, close: 1 + .1 * pol.close, rep: .55 + .9 * S.wr / 100, place: S.mk.sup * (S.cfg.loc === 'yama' && !S.inn.gear.dorm ? .8 : 1), look: (.9 + .06 * S.inn.lv) * (1 + .006 * S.lv.sns + .0014 * S.lv.hp) * (isTr(S, 'sns') ? 1.3 : 1) * (S.flags.hpTr && S.lv.hp ? 1.2 : 1), dorm: S.inn.gear.dorm ? 1.12 : 1, month: HSEA[month(S.m) - 1], rival: Math.pow(.9, wg), year: Math.pow(.985, S.m / 12) };
}
const other = (c, P) => { const [a, b] = c.name.split(' '), i = D.PNAME.indexOf(a), K = 8; if (i >= 0 && b) c.name = D.PNAME[least(D.PNAME.length, i, k => P.reduce((n, p) => n + (p.name.startsWith(D.PNAME[k] + ' ') ? 1 : 0), 0))] + ' ' + b; c.face = least(K, c.face % K, k => (FACE_OK(c, k) ? 0 : 9) + P.reduce((n, p) => n + (p.role === c.role && p.face === k ? 1 : 0), 0)); };
/* 顔の絵：役ごとに8人。「絵の名前＋男女（gは海外から来た人）＋年」。年と、男女の合う人をえらぶ */
export const FACES = { naka: ['sn0f22', 'sn1f58', 'sn2f35', 'sn3m25', 'sn4f46', 'sn5f67', 'sn6fg29', 'sn7m41'], ita: ['sk0m55', 'sk1m24', 'sk2f38', 'sk3m47', 'sk4m31', 'sk5f27', 'sk6m62', 'sk7mg33'], fro: ['sf0f30', 'sf1m52', 'sf3f23', 'sf4mg26', 'sf5m44', 'sf6m20', 'sf7f39', 'su0f55'], uke: ['sf2f64', 'su1f48', 'su2f36', 'su3m61', 'su4f57', 'su5fg27', 'su6m34', 'su7f44'] };
export const faceRef = s => { const f = FACES[s.role]?.[s.face] || 'sn0f22'; return f.slice(0, 2) + '_' + f[2]; };
const FACE_OK = (c, k) => { const f = FACES[c.role][k].slice(3), g = f[0], fg = f[1] === 'g', a = +f.slice(fg ? 2 : 1); return g === c.g && fg === !!c.gk && (fg || Math.abs(a - c.age) < 12); };
const least = (n, i0, f) => { let b = i0 % n, v = f(b); for (let j = 1; j < n && v > 0; j++) { const k = (i0 + j) % n, x = f(k); if (x < v) { v = x; b = k; } } return b; };
const okSay = c => c.gk ? c.say >= 8 : c.say !== 2 || c.age >= 45;
const says = (L, S) => { L.forEach((c, i) => { other(c, [...S.staff, ...S.deshi, ...L.slice(0, i)]); for (let n = 0; n < 12 && (!okSay(c) || L.some((d, j) => j < i && d.say === c.say)); n++) c.say = (c.say + 1) % (c.gk ? 12 : 8) || (c.gk ? 8 : 0); }); return L; };
function candidates(S) {
  const L = [], m = S.m, r = (...k) => rnd(S.seed, m, 'cd', ...k); S.fun = {};
  for (const k in S.pol.hire) {
    const h = S.pol.hire[k]; if (h === 'off') continue; const H = D.HIRE[h], P = pull(S, k), A = Object.values(P).reduce((a, b) => a * b, 1), p = (H.p[k] || 0) * (h === 'agent' ? Math.pow(A, .5) : h === 'toku' ? Math.pow(A, .4) * (S.inn.gear.dorm ? 1.4 : .8) : h === 'haken' ? Math.pow(A, .25) : h === 'resort' ? Math.pow(A, .6) * (S.inn.gear.dorm ? 1.3 : .85) * [1.1, 1.1, 1, .8, .9, .9, 1.5, 1.3, .8, .9, .9, 1.4][month(m) - 1] : A), seen = Math.max(0, Math.round({ hello: 26, site: 120, resort: 160, haken: 18, toku: 40, agent: 12 }[h] * (.7 + .3 * S.mk.sup) * P.look * P.month * (.75 + .5 * r('see', k)))); let n = 0;
    for (let i = 0; i < 3; i++) if (r(k, i) < clamp(p - i * .72, 0, .92)) { L.push(cand(S, k, i, h)); n++; } S.fun[k] = { h, seen, open: Math.round(seen * clamp(.09 * Math.pow(P.pay, .8), .02, .4)), n, mon: (S.fun0?.[k] || 0) + 1 };
  }
  S.fun0 = {}; for (const k in S.fun) S.fun0[k] = S.fun[k].mon;
  if (S.staff.length && S.wr > 44 + 20 * r('fw') && r('fr') < .03 + .03 * S.fame) L.push(cand(S, r('frk') < .6 ? 'naka' : 'uke', 9, 'friend')); return L.slice(0, 5);
}
/* 同じ宿に、同じ名字の人が2人いないように */
const uniq = (S, L, x) => { const used = new Set([...S.staff, ...S.cand].map(s => s.name.split(' ')[0])), n = L.length; let i = Math.min(n - 1, Math.floor(x * n)); for (let k = 0; k < n && used.has(L[i]); k++) i = (i + 1) % n; return L[i]; };
export function cand(S, role, i, src, o = {}) {
  const r = (...k) => rnd(S.seed, S.m, 'cand', role, i, src, ...k), gk = src === 'toku' ? 1 : 0, g = o.g || (r('g') < { naka: .8, ita: .2, fro: .58, uke: .72 }[role] ? 'f' : 'm'), age = o.age ?? Math.round(gk ? 21 + r('a') * 8 : src === 'resort' ? 20 + r('a') ** 1.6 * 32 : src === 'haken' ? 26 + r('a') * 32 : role === 'uke' ? 34 + r('a') * 34 : role === 'ita' ? 21 + r('a') * 38 : 22 + r('a') * 38), yrs = o.yrs ?? (gk ? 0 : src === 'resort' ? r('y') * 2 : Math.round(clamp(r('y') ** 1.5 * (age - 19), 0, 30) * (role === 'uke' ? .4 : .7))), base = { naka: 36, ita: 34, fro: 38, uke: 42 }[role], sk = o.skill ?? base + Math.min(26, yrs * 1.6) + r('s') * 15, x = r('c'), cond = src === 'start' || gk ? null : x < .18 ? 'high' : x < .34 ? 'sat' : x < .46 ? 'dorm' : null;
  const wn = wageNow(S, role, yrs), mk1 = D.HIRE[src]?.k || 1, bs = src === 'start' ? wn * .985 : Math.max(S.pol.w?.[role] * wn / wageNow(S, role), src === 'agent' ? wn * 1.05 : 0) * mk1, wage = Math.max(R1000(bs + (cond === 'high' ? 15000 : 0)), minWage(S, role)), n = S.inn.gu;
  return { id: (src === 'start' ? 'z' : 't') + S.m + role + i + (src === 'friend' ? 'f' : ''), name: gk ? uniq(S, D.GK, r('n2')) : uniq(S, D.PNAME, r('n1')) + ' ' + pick(g === 'f' ? D.GF : D.GM, r('n2')), g, age, yrs, face: Math.floor(r('fc') * 8), role, wage, skill: sk, tal: Math.min(96, sk + 10 + r('t') * 26), web: clamp((age < 32 ? .3 : age < 46 ? .18 : .05) + r('w2') * .34), ind: 0, cond, src, gk, n, mon: src === 'resort' ? 3 + Math.floor(r('mn') * 3) : src === 'haken' ? D.HIRE.haken.mon : 0, fee: src === 'agent' ? R1E4(wage * 12 * D.HIRE.agent.fee * n) : 0, say: Math.floor(r('say') * 8) + (gk ? 8 : 0) };
}
/* お客さんが1人も来なくても、毎月出ていくお金 */
export const fixedCost = S => { const n = S.inn.rooms; return S.staff.reduce((a, s) => a + s.wage * (s.n || 1) * SOC, 0) + n * 18300 + 140000 + n * 15500 + n * 9500 + n * 9200 + LIVE + S.leases.reduce((a, l) => a + l.fee, 0) + [S.loan, ...S.loans].reduce((a, l) => a + l.b * l.r / 12 + prinOf(l, S.m), 0); };
/* あと何か月もつか（いまのもうけ方が続いた場合。返済は、いまの約束の額で数える＝待ってもらうと、すぐ伸びる）。あずかっている消費税は、のぞいて数える */
export function runway(S) {
  if (S.over) return 0; if (S.cash < 0) return Math.max(0, 4 - S.red); const h = S.hist.slice(-3); if (!h.length) return null; const n = h.reduce((a, b) => a + b.oper - b.live, 0) / h.length, pr = m => [S.loan, ...S.loans].reduce((a, l) => a + prinOf(l, m), 0); let c = Math.max(0, S.cash - S.vat);
  for (let i = 0; i < 72; i++) { const x = n - pr(S.m + i); c += x + S.recv.reduce((a, x) => a + (x.m === S.m + i ? x.n : 0), 0); if (c < 0) return i + 1; if (x >= 0 && i > 13) break; } return Infinity;
}
/* いまの方針のまま3か月すすめたら、つぶれずにいられそうか。運を変えて何回も計算し直す */
export function judge(S, n = 8) {
  if (S.over) return { p: 0, g: 'E' }; const J = JSON.stringify({ ...S, hist: S.hist.slice(-12).map(h => ({ sales: h.sales, oper: h.oper, prin: h.prin, live: h.live })), log: [] }), fx = fixedCost(S); let a = 0, c = 0; for (let i = 0; i < n; i++) { const X = JSON.parse(J); if (i) X.seed = X.seed + i * 7919 | 0; for (let j = 0; j < 3 && !X.over; j++) step(X); const end = X.over?.why === 'end'; c += X.cash; a += X.over && !end ? 0 : sig((X.cash - X.vat - .15 * fx) / (.42 * fx)); }
  const p = clamp(a / n, .01, .99); return { p, g: p >= .8 ? 'A' : p >= .6 ? 'B' : p >= .4 ? 'C' : p >= .2 ? 'D' : 'E', cash: c / n };
}
/* 通帳がへる、いちばん大きなわけは、返済のほうか（いまから3か月） */
export const ana = S => { const h = S.hist.slice(-3), n = Math.max(1, h.length); return h.reduce((a, x) => a + x.prin, 0) / n > -h.reduce((a, x) => a + x.oper - x.live, 0) / n; };
export const yearSales = S => S.hist.slice(-12).reduce((a, b) => a + b.sales, 0);
