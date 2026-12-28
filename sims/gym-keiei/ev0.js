// 出来事で使う、小さな道具（ジム版）。
import * as D from './data.js';
import { pay, gain, mod, mget, msum, hpAdd, vendor, month, year, clamp, wageNow, act, crew, can, cand, heads, heat, addMem, quitMem, count, callOne, wakeP, stOf, isReg, isGhost, isFar, tied, yearSales, runway, R1000, R100, R10, R1E4, nm, nameFx, isTr, trin, wordTable, leave, indep, quality, goodness, fairP, priceR, capN, bandsOf, canResche, loanSum, loanMax, price4, leaseFee, eqOK, infl, prinOf, fixedCost, minWage, dueOf, canRent, rentP, rentOf, oldFee, callsLeft, rn, townGyms, zenin, F0107 } from './engine.js';
import * as V from './rivals.js';
import { townWord } from './namae-core.js';
export { D, V, pay, gain, mod, mget, msum, hpAdd, vendor, month, year, clamp, wageNow, act, crew, can, cand, heads, heat, addMem, quitMem, count, callOne, wakeP, stOf, isReg, isGhost, isFar, tied, yearSales, runway, R1000, R100, R10, R1E4, nm, nameFx, isTr, trin, wordTable, leave, indep, quality, goodness, fairP, priceR, capN, bandsOf, canResche, loanSum, loanMax, price4, leaseFee, eqOK, infl, prinOf, fixedCost, minWage, dueOf, canRent, rentP, rentOf, oldFee, callsLeft, rn, townGyms, zenin, F0107, townWord };
export const yen = n => { const a = Math.abs(n), s = n < 0 ? '−' : ''; return s + (a >= 1e8 ? (Math.round(a / 1e6) / 100).toLocaleString('ja-JP') + '億円' : a >= 10000 ? (Math.round(a / 1000) / 10).toLocaleString('ja-JP') + '万円' : Math.round(a).toLocaleString('ja-JP') + '円'); };
export const L = S => S.last || {}, mo = S => month(S.m), by = (S, id) => S.staff.find(s => s.id === id), solo = S => !crew(S).length;
/* 働く人の気分（0〜100）・店の評判・地元での名前・口コミの星・あなたの力 */
export const md = (s, n) => { if (s) s.mood = clamp(s.mood + n, 0, 100); }, all = (S, n, k) => S.staff.forEach(s => { if (!k || s.role === k) md(s, n); }), wr = (S, n) => { S.wr = clamp(S.wr + n, 0, 100); }, fame = (S, n) => { S.fame = clamp(S.fame + n); }, rate = (S, d) => { S.rev.avg = clamp(S.rev.avg + d, 1, 4.9); }, stars = (S, n, v) => { S.rev.avg = (S.rev.avg * Math.min(S.rev.n, 150) + v * n) / (Math.min(S.rev.n, 150) + n); S.rev.n += n; };
export const none = (l, r, s = '') => ({ l, s, f: () => r }), mng = (S, n) => { S.own.mng = Math.min(.9, S.own.mng + n); }, sid = (S, n) => { S.own.sid = Math.min(92, S.own.sid + n); }, web = (S, n) => { S.own.web = Math.min(.72, S.own.web + n); };
export const news = (S, k, f) => (L(S).news || []).find(n => n[0] === k && (!f || f(n))), rv = (S, id) => S.rv.find(r => r.id === id);
/* 会員さん */
export const C = S => S.cnt || (S.cnt = count(S)), kN = (S, k) => C(S).k[k] || 0, day = S => Math.max(1, Math.round(L(S).vday || (C(S).reg * 6 + C(S).far * 1.6) / 30.4)), gyen = S => C(S).gyen;
const test = k => typeof k === 'function' ? k : k ? e => e.s === k : () => true;
/* 通っている人（reg・far）の熱を動かす。k＝種類の名前か、えらぶ関数。＋6で、1〜2か月よく来る、くらい */
export const warm = (S, n, k) => heat(S, e => !e.pz && e.z < 2 && test(k)(e), n);
/* n人が入会する（定員なら入れない）。k＝種類、ch＝どこで知ったか */
export const join = (S, n, k = 'hatsu', ch = 'word', o = {}) => { let c = 0; const cap = S.pol.teiin || Infinity; for (let i = 0; i < Math.round(n); i++) { if (S.mem.length >= cap) break; addMem(S, k, ch, o); c++; } S.cnt = null; return c; };
/* n人がやめる。k＝種類か関数。熱の低い人から。ほんとうにやめた人数を返す */
export const drop = (S, n, k, why = 'ev') => { const A = S.mem.filter(e => !e.x && !e.pz && test(k)(e)).sort((a, b) => a.h - b.h || a.n - b.n).slice(0, Math.max(0, Math.round(n))); return quitMem(S, A, why) || 0; };
/* 足が遠のいた人・幽霊から、n人がもどる */
export const wakeN = (S, n, k) => { const A = S.mem.filter(e => !e.x && !e.pz && (e.z > 0 || e.v < 3) && test(k)(e)).sort((a, b) => a.z - b.z || b.p - a.p).slice(0, Math.round(n)); for (const e of A) { e.h = Math.max(e.h, 56); e.z = 0; e.v = Math.max(3, e.v); } S.cnt = null; return A.length; };
/* お金の大きさを、店の広さと物価に合わせる（80坪・1年目の額で書く） */
export const U = (S, n) => R1000(n * Math.pow(S.gym.tsubo / 80, .7) * infl(S.m, .02)), P = (S, n) => R100(n * infl(S.m, .02)), sz = S => Math.pow(S.gym.tsubo / 80, .7), later = (S, n, mon, label) => S.recv.push({ m: S.m + mon, n: Math.round(n), label });
export const ten = S => S.cfg.who === 'ten', sen = S => S.cfg.who === 'sen', kai = S => S.cfg.who === 'kai';
export const staffIn = (e, s) => { e.s = s.id; e.nm = s.name.split(' ')[0]; e.g = s.g; e.face = s.face; e.role = s.role; e.k = s.k; }, low = (S, k) => [...crew(S, k)].sort((a, b) => a.mood - b.mood)[0], old = (S, k) => [...crew(S, k)].sort((a, b) => b.yrs - a.yrs)[0], young = (S, k) => [...crew(S, k)].sort((a, b) => a.age - b.age)[0], best = (S, k) => [...crew(S, k)].sort((a, b) => b.skill - a.skill)[0];
export const yuki = S => S.mk.yuki || 0, winter = S => [12, 1, 2].includes(mo(S)), summer = S => [7, 8].includes(mo(S)), full = S => (L(S).cr ? Math.max(...L(S).cr) : .5) > .86, g = S => S.gym.gear, open24 = S => S.pol.open === 2;
export const addMs = (S, id) => { if (!S.pol.ms[id]?.mode) act(S, ['ms', id, { mode: 1 }], true); };
/* 会員番号0107（物語の1人）。計算の上では動かないので、ここだけで扱う */
export const m0107 = S => S.mem.find(e => e.x), gone0107 = S => { S.mem = S.mem.filter(e => !e.x); S.cnt = null; };
