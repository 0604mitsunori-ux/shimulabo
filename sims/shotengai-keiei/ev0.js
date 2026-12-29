// 出来事で使う、小さな道具（商店街版）
import * as D from './data.js'; import * as G from './engine.js';
import { pay, gain, mod, mget, msum, hpAdd, airAdd, trAdd, trAll, clamp, month, infl, sei, opens, openN, shuts, allies, members, voters, act, isOpen, genCand, person, R1000 } from './engine.js';
export { D, G, pay, gain, mod, mget, msum, hpAdd, airAdd, trAdd, trAll, clamp, month, infl, sei, opens, openN, shuts, allies, members, voters, act, isOpen, person, R1000 };
export const yen = n => { const a = Math.abs(n), s = n < 0 ? '−' : ''; return s + (a >= 1e8 ? (Math.round(a / 1e6) / 100).toLocaleString('ja-JP') + '億円' : a >= 10000 ? (Math.round(a / 1000) / 10).toLocaleString('ja-JP') + '万円' : Math.round(a).toLocaleString('ja-JP') + '円'); };
export const mo = S => month(S.m), yr = S => Math.floor(S.m / 12) + 1, na = S => S.cfg.who === 'na', ma = S => S.cfg.who === 'ma', ka = S => S.cfg.who === 'ka', loc = S => S.cfg.loc, done = (S, id) => S.done[id] != null, since = (S, id) => S.done[id] == null ? -1 : S.m - S.done[id];
export const cash = S => yen(Math.round(S.cash / 1e4) * 1e4), P = (S, n) => { const v = n * infl(S.m, .018); return v >= 1e5 ? Math.round(v / 1e4) * 1e4 : v >= 1e4 ? Math.round(v / 1e3) * 1e3 : Math.round(v / 100) * 100; }, later = (S, n, mon, label) => S.recv.push({ m: S.m + mon, n: Math.round(n), label }), has = (S, n) => S.cash >= n;
/* 足（今月、歩ける回数）。使えるなら true。足りない時の選択肢は、can(S, 2) で消す */
export const can = (S, n) => S.ft >= n, ft = (S, n) => { S.ft = Math.max(0, S.ft + n); }, ftMon = (S, n, mon, why) => mod(S, 'feet', n, mon, why);
/* 店をえらぶ。k＝種類の鍵・種類の列・関数。r は運。無ければ undefined */
const tst = k => typeof k === 'function' ? k : Array.isArray(k) ? l => k.includes(l.k) : k ? l => l.k === k : () => true, oth = l => l.p && !l.me && !l.home && l.why !== 'tokei';
export const some = (S, k) => opens(S).filter(l => oth(l) && !l.chain && tst(k)(l)), somes = (S, k) => S.lots.filter(l => (l.st === 'shut' || l.st === 'ok') && oth(l) && l.why !== 'honbu' && tst(k)(l)), one = (S, k) => some(S, k).length > 0, onez = (S, k) => somes(S, k).length > 0;
export const take = (L, r) => L[Math.min(L.length - 1, Math.floor(r * L.length))], put = (e, l) => { if (l) { e.lot = l.id; e.nm = sei(l.p); e.sh = l.nm; e.kn = D.KIND[l.k].n; } return !!l; }, lt = (S, e) => S.lots[e.lot];
export const has1 = (S, k) => opens(S).some(l => l.k === k), kn = k => D.KIND[k].n, cat = c => l => (Array.isArray(c) ? c : [c]).includes(D.KIND[l.k].c), old = (S, k) => some(S, k).sort((a, b) => b.p.a - a.p.a)[0], young = (S, k) => some(S, k).sort((a, b) => a.p.a - b.p.a)[0], neo = S => some(S, l => l.neo && S.m - l.m0 < 30), side = (S, l) => [S.lots[l.id - 1], S.lots[l.id + 1]].filter(q => q && Math.abs(q.x - l.x) === 1), face = (S, l) => S.lots[(l.id + 20) % 40];
/* 動かす。tr＝信頼、md＝その店のやる気、q＝腕、sell＝その1軒の売れ行き、walk＝通りを歩く人、buy＝通りぜんぶの売上 */
export const tr = (S, x, n) => trAdd(typeof x === 'number' ? S.lots[x] : x, n), all = (S, n, k) => trAll(S, n, l => oth(l) && tst(k)(l)), md = (x, n) => { if (x) x.md = clamp(x.md + n, 0, 100); }, mdAll = (S, n, k) => some(S, k).forEach(l => md(l, n)), q = (l, n) => { l.q = clamp(l.q + n, 10, 95); }, sell = (S, l, v, mon = 1) => { l.bs = v; l.bt = S.m + mon; }, nak = (l, v) => { l.nak = Math.max(0, l.nak * v); };
export const walk = (S, v, mon, why, w) => mod(S, w ? 'dem_' + w : 'dem', v, mon, why), buy = (S, v, mon, why) => mod(S, 'buy', v, mon, why), cand = (S, v, mon, why) => mod(S, 'cand', v, mon, why), ev = (S, v, mon, why) => mod(S, 'evk', v, mon, why), kt = (S, n) => { if (S.pol.kata) S.kt = clamp(S.kt + n, 0, 100); }, wear = (S, n) => { if (S.roof.st !== 'none') S.roof.wear = clamp(S.roof.wear + n, 0, 100); }, clean = (S, n) => { S.clean = clamp(S.clean + n, 0, 100); };
export const own = (S, k, n) => { S.own[k] = clamp(S.own[k] + n, 0, k === 'web' ? .74 : .95); }, lv = (S, k, n) => { S.lv[k] = clamp(S.lv[k] + n, 0, 100); }, vote = (S, l, n) => { S.vt[l.id] = (S.vt[l.id] || 0) + n; }, flag = (S, k, v = 1) => { S.flags[k] = v; };
/* 店をやりたい人が、1人あらわれる（種類・腕の足し算）。かえり＝その人。もう5人いる時は null */
export const newc = (S, k, sk = 0, o = {}) => { if (S.cands.length >= 5) return null; genCand(S, 0, { k, sk }); const c = S.cands[S.cands.length - 1]; if (c && o.to) c.to = S.m + o.to; if (c && o.fund) c.fund = Math.max(c.fund, o.fund); return c; };
/* 閉まっている店：わけが分かる（1）／「貸してもいい」になる */
export const know = (S, l) => { if (l.st === 'shut' && !l.know) { l.know = 1; return true; } return false; }, okl = (S, l, news) => { if (l.st !== 'shut') return false; S.proj = S.proj.filter(p => !(p.k === 'why' && p.id === l.id)); l.pj = null; l.st = 'ok'; l.know = 3; l.yok = 1; l.rent ||= Math.round(S.mk.rent * .9 / 1000) * 1000; trAdd(l, 5); airAdd(S, 1.2); S.cnt.wake = (S.cnt.wake || 0) + 1; return true; };
export const why = (S, k) => somes(S, l => (Array.isArray(k) ? k : [k]).includes(l.why)), whyN = l => D.WHY[l.why]?.n || '';
export const none = (l, r, s = '') => ({ l, s, f: () => r }), winter = S => [12, 1, 2].includes(mo(S)), summer = S => [7, 8].includes(mo(S)), roofOn = S => S.roof.st !== 'none', yuki = S => S.mk.yuki || 0;
export const n40 = S => openN(S), walkN = S => Math.max(10, Math.round((S.last?.walk ?? S.W0) / 10) * 10);
/* 選択肢の作り。go＝足が n 回いる物（足りなければ、出ない）。buys＝お金がいる物（y＝1年目のねだん。物価で上がる。通帳に足りなければ、出ない。n＝足もいる時） */
export const go = (S, n, l, s, f) => S.ft >= n ? [{ l, s: `足 ${n}${s ? '・' + s : ''}`, f: (S, e, r) => { ft(S, -n); return f(S, e, r); } }] : [];
export const buys = (S, y, lab, l, s, f, n = 0) => { const v = P(S, y); return S.cash >= v && S.ft >= n ? [{ l, s: [n ? `足 ${n}` : '', yen(v), s].filter(Boolean).join('・'), f: (S, e, r) => { if (n) ft(S, -n); pay(S, v, lab); return f(S, e, r); } }] : []; };
/* 閉まってから（開いてから）何年 */
export const yrs = (S, l) => Math.max(1, Math.floor((S.m - l.m0) / 12)), tokeiya = S => S.lots.find(l => l.why === 'tokei'), tkn = S => { const l = tokeiya(S); return l?.p ? sei(l.p) : '時計屋'; };
