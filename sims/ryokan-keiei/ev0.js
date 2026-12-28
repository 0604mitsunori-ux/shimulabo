// 出来事で使う、小さな道具。
import * as D from './data.js';
import { pay, gain, mod, hpAdd, vendor, month, clamp, wageNow, act, crew, can, cand, yearSales, runway, R1000, R100, R1E4, nm, nameFx, isTr, trin, wordTable, leave, indep, boss, heads, quality, fairP, kurai, capacity, canResche, loanSum, loanMax, price4, eqOK, ana, infl, prinOf, fixedCost, townRooms, kojiN, minWage, dueOf } from './engine.js';
import * as V from './rivals.js';
import * as Y from './yoyaku.js';
import { townWord } from './namae-core.js';
export { D, V, Y, pay, gain, mod, hpAdd, vendor, month, clamp, wageNow, act, crew, can, cand, yearSales, runway, R1000, R100, R1E4, nm, nameFx, isTr, trin, wordTable, leave, indep, boss, heads, quality, fairP, kurai, capacity, canResche, loanSum, loanMax, price4, eqOK, ana, infl, prinOf, fixedCost, townRooms, kojiN, minWage, dueOf, townWord };
export const yen = n => { const a = Math.abs(n), s = n < 0 ? '−' : ''; return s + (a >= 1e8 ? (Math.round(a / 1e6) / 100).toLocaleString('ja-JP') + '億円' : a >= 10000 ? (Math.round(a / 1000) / 10).toLocaleString('ja-JP') + '万円' : Math.round(a).toLocaleString('ja-JP') + '円'); };
export const L = S => S.last || {}, mo = S => month(S.m), solo = S => !crew(S).length, by = (S, id) => S.staff.find(s => s.id === id), md = (s, n) => { if (s) s.mood = clamp(s.mood + n, 0, 100); }, all = (S, n, k) => S.staff.forEach(s => { if (!k || s.role === k) md(s, n); }), wr = (S, n) => { S.wr = clamp(S.wr + n, 0, 100); }, fame = (S, n) => { S.fame = clamp(S.fame + n); }, rate = (S, d) => { S.rev.avg = clamp(S.rev.avg + d, 1, 4.9); };
export const none = (l, r, s = '') => ({ l, s, f: () => r }), mng = (S, n) => { S.own.mng = Math.min(.9, S.own.mng + n); }, omo = (S, n) => { S.own.omo = Math.min(94, S.own.omo + n); }, web = (S, n) => { S.own.web = Math.min(.72, S.own.web + n); };
export const news = (S, k, f) => (L(S).news || []).find(n => n[0] === k && (!f || f(n))), rv = (S, id) => S.rv.find(r => r.id === id);
export const reg = (S, x) => { S.reg.c = Math.max(0, S.reg.c * (1 + x)); }, regN = (S, n) => { S.reg.c = Math.max(0, S.reg.c + n * Math.pow(S.inn.rooms / 15, .8)); };
export const night = S => L(S).rp || S.pol.fee * 2.2, U = (S, n) => R1000(n * Math.pow(S.inn.rooms / 15, .7) * infl(S.m, .02)), later = (S, n, mon, label) => S.recv.push({ m: S.m + mon, n: Math.round(n), label });
export const kau = S => S.cfg.who === 'kau', chi = S => S.cfg.who === 'ko' ? '父' : S.cfg.who === 'ban' ? '旦那さん' : '前の主人', haha = S => S.cfg.who === 'ko' ? '母' : S.cfg.who === 'ban' ? 'おかみさん' : '';
export const staffIn = (e, s) => { e.s = s.id; e.nm = s.name.split(' ')[0]; e.g = s.g; e.face = s.face; e.role = s.role; e.gk = s.gk; }, low = (S, k) => [...crew(S, k)].sort((a, b) => a.mood - b.mood)[0], old = (S, k) => [...crew(S, k)].sort((a, b) => b.yrs - a.yrs)[0], young = (S, k) => [...crew(S, k)].sort((a, b) => a.age - b.age)[0];
export const on = S => !!S.mk.on, yuki = S => S.mk.yuki || 0, winter = S => [12, 1, 2].includes(mo(S)), sea = S => !!S.mk.L.sea, yama = S => S.cfg.loc === 'yama' || S.cfg.loc === 'mizu';
/* 今月の夜の予約を消す。from〜to は日にち */
export const cut = (S, frac, o = {}) => Y.cancel(S, S.m, frac, o), stop = (S, days, from = 1) => Y.stopNights(S, days, from);
/* 今月、いちばん予約の多い夜 */
export const topNight = S => { const B = S.book[S.m], N = Y.nightsOf(S.m); let b = 0, v = -1; if (B) B.n.forEach((a, d) => { const x = a.reduce((p, q) => p + q, 0); if (x > v) { v = x; b = d; } }); return { d: N[b].d, n: Math.max(0, v), t: N[b].t }; };
export const booked = (S, m = S.m) => { const B = S.book[m]; return B ? B.n.reduce((a, x) => a + x.reduce((p, q) => p + q, 0), 0) : 0; };
export const addMs = (S, id) => { if (!S.pol.ms[id]?.mode) act(S, ['ms', id, { mode: 1 }], true); };
