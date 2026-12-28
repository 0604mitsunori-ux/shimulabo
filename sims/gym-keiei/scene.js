// 3Dへ渡す物：計算の中身 S を、ジムの中・ロッカーの壁・バーベル・続く道・通える輪の街の形にする
import * as D from './data.js'; import * as G from './engine.js'; import { stage } from './stage.js'; import { plates } from './lines.js'; import { slots, order3, kako } from './town.js'; import { setupCfg } from './setup.js'; import { prefOf, last, cl, noOf, sn } from './u.js';
const TI = { asa: 0, hiru: 1, yu: 2, yoru: 3, shinya: 4 }, SZ = { s: [3, 1, 5, 1], m: [6, 3, 9, 1], l: [9, 4, 18, 2], x: [14, 7, 34, 3] };
const FL0 = { narabi: false, teiden: false, atsui: false, kouji: false, souji: false, kaigara: false, shimau: false, zenin: false }, wxOf = (S, mo) => S.mk.cold > 1.12 && (mo === 12 || mo < 3) ? 'yuki' : mo === 6 ? 'ame' : 'hare';
/* いまジムの中にいる人：時間ごとの人数を、来る時間のちがう人たちに分ける */
function nowOf(k, i, n) { const w = {}; let t = 0; for (const s of D.KS) t += w[s] = (k[s] || 0) * D.KIND[s].time[i] * D.KIND[s].stay; const o = {}; if (t > 0) for (const s of D.KS) o[s] = Math.round(w[s] / t * n); return o; }
const equipOf = (size, g = {}, lv = 0) => { const z = SZ[size]; return { run: z[0] + (g.run ? 2 : 0), bike: z[1], machine: z[2], rack: z[3] + (g.rack ? 1 : 0), dumb: 1, studio: !!g.studio || size === 'l' || size === 'x', pila: !!g.pila, kobeya: !!g.kobeya, kids: !!g.kids, sauna: !!g.sauna, shower: size !== 's' || !!g.shower, aed: !!g.aed, cam: !!g.cam, bell: false, plant: !!g.plant }; };
export function gymState({ S }, o = {}) {
  if (!S) return; const l = last(S), mo = G.month(S.m), time = o.time || 'yoru', i = TI[time], c = S.cnt || G.count(S), dead = S.over && S.over.why !== 'end', n = dead ? 0 : l ? l.at[i] : S.mem.length * [.03, .045, .04, .075, .008][i], st = r => S.staff.filter(s => s.role === r && s.start <= S.m).length, op = D.OPEN[S.pol.open].b[i];
  stage.gym({ size: S.cfg.size, loc: S.cfg.loc, level: S.gym.lv, month: mo, time, wx: wxOf(S, mo), name: G.nm(S), now: op ? nowOf(c.k, i, Math.min(72, Math.round(n))) : {}, wait: l && l.cr[i] > 1 ? Math.min(9, Math.round((l.cr[i] - 1) * 14) + 1) : 0, staff: dead ? { sensei: 0, uke: 0, souji: 0 } : { sensei: Math.min(4, st('sen') + (i === 3 ? Math.min(1, st('gyo')) : 0)), uke: Math.min(2, st('uke')), souji: S.pol.sou === 2 ? 1 : 0 }, owner: !dead, tired: cl(1 - S.own.hp / 100, 0, 1), ghost: cl(Math.round(c.ghost / 6), c.ghost ? 1 : 0, 40), far: cl(Math.round(c.far / 14), 0, 12),
    equip: { ...equipOf(S.cfg.size, S.gym.gear, S.gym.lv), bell: S.done?.a_kane != null }, broken: Math.min(4, S.gym.brk), dirt: cl(S.gym.dirt / 100, 0, 1), dark: dead ? .9 : S.cash < 0 ? .45 : 0, ...o, flags: { ...FL0, kouji: S.koji.length > 0, narabi: !!l && l.join > Math.max(24, l.n0 * .07), ...o.flags } });
}
/* ロッカーの壁：1つのとびら＝会員1人（多い時は、1つで2人・5人） */
const cellOf = e => ({ no: noOf(e.n), st: e.pz ? 'far' : G.isGhost(e) ? 'ghost' : G.isReg(e) ? 'reg' : 'far', d: cl((e.z || 0) / 12, 0, 1) });
export function cellsOf(mem, room = 8) { const N = mem.length, per = N <= 380 ? 1 : N <= 780 ? 2 : N <= 1900 ? 5 : 10, L = [...mem].sort((a, b) => (b.x ? 1 : 0) - (a.x ? 1 : 0) || a.n - b.n), cells = L.filter((e, i) => e.x || i % per === 0).slice(0, 392).map(cellOf); for (let i = 0; i < room; i++) cells.push({ no: '', st: 'free', d: 0 }); return { cells, per }; }
export function rokkaState({ S, U }, o = {}) { if (!S) return; const { cells, per } = cellsOf(S.mem); stage.rokka({ cells, per, month: G.month(S.m), time: 'yoru', name: G.nm(S), pick: U?.me != null ? cells.findIndex(c => c.no === noOf(U.me)) : -1, ...o }); }
/* バーベル：先月の重り。はじめの月は、いまのまま1か月すすんだ時の見こみ */
const pre = S => { const X = JSON.parse(JSON.stringify({ ...S, hist: [], log: [], ev: [] })); X.ev = []; return G.step(X); };
export function barState({ S, U }, o = {}) { if (!S) return; let R = last(S); if (!R) { if (!U._pre || U._pre.s !== S.seed) U._pre = { s: S.seed, R: pre(S) }; R = U._pre.R; } const d = plates([R]), c = S.cnt || G.count(S); stage.bar({ plates: d.L.filter(x => x.v > 0).map(x => ({ k: x.k, t: x.n, yen: x.v })), men: { reg: c.reg, far: c.far, ghost: c.ghost }, bare: false, ...o }); }
/* 続く道：入った30人のうち、その門まで、来るのをつづけている人。この店の記録が10人ぶんより少ない所は、ふつうの店の見こみ */
const GATE = [['1週間', 0, 0], ['1か月', 1, 2], ['3か月', 3, 4], ['半年', 5, 8], ['1年', 10, 15], ['3年', 30, 42]], BASE = [.97, .86, .64, .5, .38, .18];
export function gatesOf(S) {
  const on = {}, inn = {}; for (const e of S.mem) if (!e.x && e.z < 2 && !e.pz) on[e.m0] = (on[e.m0] || 0) + 1; for (const h of S.hist) inn[h.m] = h.join; const f = 1 + .05 * S.pol.ban + .03 * S.pol.koe; let p = 30;
  return GATE.map(([t, a, b], i) => { let J = 0, K = 0; if (i) for (let q = a; q <= b; q++) { const m = S.m - 1 - q; if (inn[m]) { J += inn[m]; K += Math.min(inn[m], on[m] || 0); } } const r = J >= 10 ? K / J : Math.min(.98, BASE[i] * f), n = Math.max(1, Math.min(p, Math.round(30 * r))); p = n; return { t, n }; });
}
export function michiState({ S }, o = {}) { if (!S) return; const mo = G.month(S.m), c = S.cnt || G.count(S); stage.michi({ month: mo, snow: S.mk.cold > 1.12, time: 'asa', gates: gatesOf(S), me: { reg: c.reg, far: c.far, ghost: c.ghost }, aid: { koe: S.pol.koe / 3, note: S.gym.gear.kiroku ? 1 : S.pol.ban > 1 ? .5 : 0, tomo: cl(c.fr / Math.max(1, c.n) * 2, 0, 1), sensei: S.pol.ban / 3 }, pick: -1, ...o }); }
/* 通える輪の街 */
const rv3 = r => ({ id: r.id, name: sn(r.n), kind: r.k, d: r.d, ang: r.ang, pow: cl(r.mem / 900, .08, 1), seo: r.seo / 100, map: r.map / 100, ai: r.ai / 100, ad: r.mv?.k === 'sale' ? 1 : 0, st: r.st }), VW = { map: 'map', seo: 'seo', ai: 'ai' };
const lights = c => { const t = Math.max(1, c.reg + c.far + c.ghost), k = Math.min(120, t) / t; return { reg: Math.round(c.reg * k), far: Math.round(c.far * k), ghost: Math.round(c.ghost * k) }; };
export function townState({ S, U }, o = {}) {
  if (!S) return; const l = S.lv, mo = G.month(S.m), K = safeKako(S.mk), ky = U.tab === 'machi' && U.ky != null ? U.ky : K.length - 1, view = o.view || (U.tab === 'net' && U.sub.net === 'miru' ? VW[U.ph] || 'people' : U.tab === 'machi' ? (ky < K.length - 1 ? 'kako' : 'ring') : 'people');
  stage.town({ seed: S.seed % 997, snow: S.mk.cold > 1.12, month: mo, time: 'yoru', me: { loc: S.cfg.loc, name: G.nm(S), pow: cl(S.mem.length / 900, .08, 1), seo: l.seo / 100, map: l.meo / 100, ai: l.llmo / 100, st: 'open' }, rivals: slots(S).slice(0, 12).map(rv3), order: view === 'map' || view === 'seo' || view === 'ai' ? order3(S, U.w) : null, others: Math.min(60, S.mk.oth || 0), crowd: cl(.25 + S.mk.u * .6, .1, 1), light: lights(S.cnt || G.count(S)), kako: K, year: ky, ...o, view });
}
const safeKako = mk => { const k = kako(mk); return Array.isArray(k) && k.length ? k.map(x => typeof x === 'number' ? x : x?.gym ?? x?.n ?? 0) : [mk.oth || 1]; };

/* ── 題名：夜7時。来ているのは41人。のこりの271人は、うっすら光って、床から少し浮いている ── */
export const title3d = () => stage.gym({ size: 'm', loc: 'eki', level: 0, month: 1, time: 'yoru', wx: 'yuki', name: 'まちのジム', now: { hatsu: 3, omo: 3, kaisha: 5, josei: 3, senior: 1, gaku: 2, kodomo: 0 }, wait: 0, staff: { sensei: 1, uke: 1, souji: 0 }, owner: true, tired: .4, ghost: 30, far: 5, equip: equipOf('m'), broken: 1, dirt: .35, dark: 0, flags: { ...FL0 } });
/* ── 引きつぐ準備：えらんだ場所と広さのジムが、目の前にできる ── */
export function setup3d(U, C) {
  const s = U.set; if (!s) return; const Z = D.SIZES[s.size], K = s.keep || [], nm = s.name || s.autoName || 'まちのジム', n0 = Math.min(40, Z.mem * .08);
  stage.gym({ size: s.size, loc: s.loc, level: 0, month: 4, time: s.step === 4 ? 'asa' : 'yoru', wx: 'hare', name: nm, now: nowOf({ hatsu: 30, omo: 9, kaisha: 23, josei: 17, senior: 13, gaku: 8 }, s.step === 4 ? 0 : 3, Math.round(s.step === 0 ? 14 : n0)), wait: 0, staff: { sensei: s.step > 2 && !K.includes('sensei') ? 0 : Math.min(4, Z.sen), uke: 1, souji: 0 }, owner: s.step > 0, tired: .3, ghost: Math.round(Z.mem * .3 / 6), far: 4, equip: equipOf(s.size), broken: 1, dirt: .3, dark: 0, flags: { ...FL0 } });
  if (!s.row || !s.mk) return; const key = [s.row[0], s.loc, s.size, s.who, K.join('-'), s.seed].join(); if (U.rk !== key) { U.rk = key; try { U.rvS = G.newGame(setupCfg(s), s.row, prefOf(C, s.row)); } catch (e) { return console.warn('準備の見本', e); } }
  const S = U.rvS; if (!S) return; townState({ S, U: { ...U, tab: 'machi', ky: null, w: 'gym' } }, { month: 4, time: 'yu', view: 'ring', me: { loc: s.loc, name: nm, pow: .3, seo: .08, map: .08, ai: .02, st: 'open' } }); const { cells, per } = cellsOf(S.mem); stage.rokka({ cells, per, month: 4, time: 'yoru', name: nm, pick: -1 });
}
