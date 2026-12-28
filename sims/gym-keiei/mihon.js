// お手本の進め方：同じ店を、同じ運のまま、堅実に進めてみた時の記録（閉店の画面で、「助かる道があった」ことを見せる）
import * as D from './data.js'; import * as G from './engine.js'; import { EVENTS } from './events.js';
const { act, clamp } = G, has = (S, k) => !!S.gym.gear[k], avg = (H, k) => H.length ? H.reduce((a, h) => a + h[k], 0) / H.length : 0;
/* 足りない人をさがして、来てくれた人にたのむ。給料は、売上に見合うところまで */
function people(S, o) {
  const W = G.work(S), H = S.hist.slice(-3), sales = avg(H, 'sales') || G.yearSales(S) / 12, soon = S.staff.filter(s => s.start > S.m), wage = S.staff.reduce((a, s) => a + s.wage * (s.role === 'sen' ? G.SOC : 1.02), 0), fx = G.fixedCost(S) * .55, room = k => wage + G.wageNow(S, k) * 1.1 < sales * o.lab, sh = soon.reduce((a, s) => a + D.ROLES[s.role].h, 0), lack = W.need * o.cov - W.sup - sh, need = {};
  if (lack > 0) { const k = W.pres < .8 && room('sen') ? 'sen' : 'uke'; if (room(k) || W.cov < .8) need[k] = 1; } else if (W.pres < .45 && !soon.length && room('sen')) need.sen = 1;
  for (const k of ['sen', 'uke']) { const h = !need[k] ? 'off' : S.cash > fx * 1.2 ? (S.lv.sns > 30 && k === 'sen' ? 'sns' : 'site') : S.lv.sns > 12 ? 'sns' : k === 'uke' ? 'hari' : 'hello'; if (S.pol.hire[k] !== h) act(S, ['hire', k, h]); }
  for (const x of [...S.cand].sort((a, b) => b.skill - a.skill)) if (need[x.role] && (!x.fee || S.cash > x.fee * 2) && G.yes(S, x) > .35) { act(S, ['take', x.id, 0]); need[x.role] = 0; }
}
/* その街と場所に合う、店の型 */
const kataOf = S => { const w = S.mk.w, c = S.cfg.loc; return c === 'soko' ? 'omo' : w.senior / w.kaisha > .75 && (c === 'shote' || c === 'juta') ? 'asa' : 'hatsu'; };
/* ひと月ぶんの手入れ */
export function month1(S, o) {
  const A = (...a) => act(S, a), { pol, own, lv, m, gym } = S, H = S.hist, l = S.last, fx = G.fixedCost(S) * .55, y = avg(H.slice(-6), 'oper'), pay = (l ? l.live : 24e4) + G.prinOf({ ...S.loan, hold: 0 }, m) + S.loans.reduce((a, x) => a + G.prinOf(x, m), 0), free = avg(H.slice(-3), 'oper') - pay, due = -S.recv.reduce((a, x) => a + (x.m - m < 5 ? Math.min(0, x.n) : 0), 0), keep = 3.2 * Math.max(0, -free) + due + 15e4 + S.vat * .6, ok = p => S.cash - p > keep, k0 = o.kata ? kataOf(S) : '';
  for (const e of [...S.ev]) if (!e.sel && !S.over) { const b = EVENTS[e.id].best; A('ev', e.id, (typeof b === 'function' ? b(S, e) : b) || 0); }
  // お金：待ってもらう・分けてもらう・下げてもらう
  if (G.dueOf(S)) A('due'); if (G.canResche(S) && (m < 30 || S.cash < fx)) A('resche'); if (m >= 1 && G.canRent(S) && (own.u.saisei || m > 20 || S.cash < fx || m === 1)) A('yachin');
  if (S.cash < fx * .3 && !S.flags.family) A('loan', 'family'); else if (S.cash < 0 && y > -6e5) { const g = H.length > 6 ? S.mem.length / H[H.length - 7].n : 1; if (!S.loans.some(x => x.r > .1) || g > 1.1) A('loan', 'biz', 1500000); } if (S.cash < fx * .6 && m > 6 && G.loanMax(S, 'un') > 8e5) A('loan', 'un', Math.min(4e6, G.loanMax(S, 'un')));
  if (!pol.liv && own.hp > 30 && (S.cash < fx * o.liv || m === 0)) A('pol', 'liv', 1); if (pol.liv && ((free > 5e4 && S.cash > fx * 1.6) || own.hp < 20)) A('pol', 'liv', 0);
  // はじめの月に、変えること
  if (m === 0) { A('pol', 'sou', 1); A('pol', 'camp', 0); A('pol', 'tri', 3); A('pol', 'quit', 1); A('pol', 'ban', o.ban); A('pol', 'koe', o.koe); A('pol', 'man', 2); A('pol', 'pause', 1); A('pol', 'per', o.per); A('ms', 'meo', { mode: 1 }); A('ms', 'review', { mode: 1 }); }
  const f = G.fairP(S) * (o.kata ? 1.02 : 1) * o.fee, r = f / pol.fee; if (r > 1.03 || r < .97) A('pol', 'fee', pol.fee * clamp(r, .9, 1.09));
  if (m === 0 || (m % 12 === 9 && m > 12)) { const q = G.oldFee(S); if (q.n && q.d / q.n > 250) A('feeall'); }
  if (m === 0 || m === 1) { const W = G.work(S), t = G.crew(S, 'uke').sort((a, b) => a.skill - b.skill)[0]; if (t && (W.sup - D.ROLES.uke.h) / W.need > o.cut) A('fire', t.id); }
  if (m === 1) A('ms', 'shokai', { mode: 1 }); if (m === 2) A('ms', 'line', { mode: 1 }); if (m > 0 && !own.u.outai && ok(6e4)) A('crs', 'outai'); if (m === 3) A('crs', 'saisei'); if (m > 3 && !own.u.shikumi && ok(5e4) && own.hp > 30) A('crs', 'shikumi'); if (m > 7 && !own.u.keiyaku && ok(9e4) && own.hp > 40) A('crs', 'keiyaku'); if (m > 10 && !own.u.kyumei && ok(3e4) && own.hp > 40) A('crs', 'kyumei');
  if (m > 1 && ok(12e4) && !pol.ms.meta && y > -5e5) A('ms', 'meta', { mode: 1, budget: 30000 }); if (pol.ms.meta && S.cash > fx * 2 && m % 6 === 0) A('ms', 'meta', { mode: 1, budget: 80000 });
  if (lv.hp < 28 && !S.flags.hpNew && m >= 3 && own.hp > 40 && ok(6e4)) A('ms', 'hp', { mode: 1, redo: 1 }); if (m > 20 && S.cash > fx * 1.6 + 12e5 && lv.hp < 60 && !S.flags.hpNew) { let b = null; for (let i = 0; i < 3; i++) { const v = G.vendor(S, 'hp', i); if (!b || v.q > b.q) b = v; } if (b.q > .5) A('ms', 'hp', { mode: 3, v: b, redo: 1 }); } if (m >= 12 && !pol.ms.sns && own.hp > 45) A('ms', 'sns', { mode: 1 });
  const cv = G.work(S).cov; if (!pol.cls && m > 2 && cv > 1.02) A('pol', 'cls', 1); if (m > 8 && pol.quit < 2) A('pol', 'quit', 2); if (m > 14 && pol.cls < 2 && y > 3e5 && cv > 1) A('pol', 'cls', 2); if (m > 8 && pol.per === 1 && cv > 1.02) A('pol', 'per', 2);
  // 道具と工事
  const inv = (id, k = 1.1) => { if (G.eqOK(S, id)) return 0; const p = G.price4(S, id); if (D.EQUIP[id].lease && S.cash > fx * 1.1 && y > 3.5e5) return A('eq', id, 'lease'); if (S.cash > p + fx * k) return A('eq', id); if (G.loanMax(S, 'setsu') > p * 1.02 && y > p / 84 * 2.2 && S.cash > fx) return A('eq', id, 'loan'); return 0; };
  if (m > 5 && free > 0) inv('kiroku') || inv('plant') || inv('aed') || (k0 === 'omo' && inv('rack')) || (gym.wear > 46 && inv('repair')) || inv('renew') || inv('rack') || inv('gaikan') || inv('studio') || inv('cam') || inv('led') || inv('shower', 1.4) || inv('kobeya', 1.5) || (l && l.cr[3] > .95 && inv('run'));
  // だれの店か・開ける時間
  if (m > 6 && pol.open === 0 && k0 !== 'asa' && l && l.cr[3] > .85 && y > 7e5 && cv > .95) A('pol', 'open', 1); if (m > 24 && pol.open === 3 && l && Math.max(...l.cr) > .9 && y > 6e5) A('pol', 'open', 1);
  if (o.kata && !pol.kata && m > 4 && ok(D.KATA[k0].cost) && y > -1e5) { if (k0 === 'asa') { if (!pol.cls) A('pol', 'cls', 1); if (!pol.open) A('pol', 'open', 3); } if (A('pol', 'kata', k0)) A('words', [D.KATA[k0].w[0], 'gym', 'near']); }
  // 体力と、働く人
  if (own.hp < 42 && S.staff.length) for (const id of ['sns', 'llmo', 'line', 'shokai', 'review', 'meo']) if (pol.ms[id]?.mode === 1) { A('ms', id, { mode: 2 }); break; } if (own.hp < 30 && m - (S.flags.rest ?? -9) >= 6) A('rest'); if (own.hp < 45 && !pol.st.yasumu) A('st', 'yasumu', 1);
  if (m % 12 === 6 && S.cash > fx && free > 0) A('up', 3); if (m % 6 === 3 && S.cash > fx * 1.5 && l && l.avM < 50) A('up', 5); if (S.cash > fx * 2) for (const k of ['sen', 'uke']) { const w = G.wageNow(S, k) * 1.06; if (pol.w[k] < w * .98) A('offer', k, w); } if (m > 5 && !pol.meet) A('pol', 'meet', 1); if (m > 12 && S.cash > fx && !pol.st.sensei) A('st', 'sensei', 1);
  people(S, o);
}
const W0 = { kata: 1, ban: 2, koe: 1, per: 2, fee: 1.1, cut: .94, lab: .5, cov: .95, liv: .9 };
export const WAYS = [W0, { ...W0, fee: 1.08, lab: .42 }, { ...W0, ban: 1, fee: 1.12 }];
/* 何か月目に、何をしたか。[大事さ, 記録の条件, 文(記録, その時の年月, 前の値)] */
const yn = n => Math.round(n).toLocaleString('ja-JP') + '円', man = n => Math.round(n / 1e4).toLocaleString('ja-JP') + '万円', P0 = (k, v) => a => a[0] === 'pol' && a[1] === k && (v == null ? !!a[2] : a[2] === v), MS = (id, m) => a => a[0] === 'ms' && a[1] === id && a[2] && a[2].mode === m, EQ = id => a => a[0] === 'eq' && a[1] === id;
const PICK = [
  [30, P0('ban'), a => ['', '入会した人に、はじめの日の30分の説明をつけた', '入会した人の、はじめの3回に、先生との予約をつけた', '入会した人に、3か月のあいだ、担当の先生をつけた'][a[2]]],
  [29, P0('koe'), a => ['', '1週間来ない人に、その人あての一言を送りはじめた', '1週間来ない人には一言を、1か月来ない人には電話を、かけはじめた', '1年来ていない人にも、手紙を書いた'][a[2]]],
  [27, P0('quit'), a => a[2] === 2 ? 'スマホで、1分でやめられるようにした' : '電話でも、やめられるようにした'],
  [25, P0('camp', 0), () => '「入会金0円」の割引を、やめた'],
  [24, P0('per', 2), () => '1対1で教えることに、力を入れはじめた'],
  [22, P0('kata'), a => `「${D.KATA[a[2]].s}」にすると、決めた`],
  [21, a => a[0] === 'yachin', () => '大家さんに、家賃の相談をした'],
  [20, a => a[0] === 'resche', () => '銀行に、元金を1年、待ってもらった'],
  [19, a => a[0] === 'due', () => '引きつぎのお金の残りを、12回に分けてもらった'],
  [18, a => a[0] === 'feeall', () => '前からいる会員さんの会費も、紙で知らせて、同じ額にそろえた'],
  [17, MS('meo', 1), () => '地図のページと、口コミの返事を、自分で書きはじめた'],
  [16, a => a[0] === 'take', () => '足りなくなった人手を、1人むかえた'],
  [15, P0('tri', 3), () => '体験の前に、30分、話を聞くことにした'],
  [14, a => a[0] === 'loan', a => a[1] === 'family' ? '親せきから、150万円を借りた' : a[1] === 'biz' ? '足りない分を、ビジネスローンで借りた' : `${a[2] ? man(a[2]) : 'お金'}を、公庫と信用金庫から借りた`],
  [13, P0('cls'), () => 'みんなで動く教室を、はじめた'],
  [12.5, EQ('repair'), () => 'たまったマシンの直しを、まとめて終わらせた'], [12, EQ('renew'), () => 'マシンと内装を、新しくした'],
  [11.5, EQ('kiroku'), () => '記録のタブレットを、入れた'], [11, P0('open'), a => `開ける時間を、「${D.OPEN[a[2]].s || D.OPEN[a[2]].n}」に変えた`],
  [10, EQ('kobeya'), () => '1対1の、小さな部屋を作った'], [9.6, EQ('studio'), () => '教室のための部屋を、作った'], [9.4, EQ('rack'), () => '重い台を、ふやした'], [9.2, EQ('shower'), () => 'シャワーを、直した'], [9, EQ('gaikan'), () => '外の顔を、きれいにした'],
  [8.5, a => a[0] === 'crs' && a[1] === 'saisei', () => 'お金の立て直し方を、ならいに行った'], [8, a => a[0] === 'up', () => '働く人の給料を、みんな上げた'], [7, a => a[0] === 'rest', () => 'まる1週間、店をまかせて休んだ'], [6, MS('hp', 1), () => 'ホームページを、自分で作り直した'], [5, a => a[0] === 'st' && a[1] === 'sensei', () => '先生たちの、勉強のお金を出しはじめた'],
];
/* 記録（log）から、大事な物を、はじめの月は5つ、そのあとは7つまで。会費の動きは、1つにまとめる */
function story(S, f0) {
  const L = [], H = S.hist; for (const [w, ok, f] of PICK) { const x = S.log.find(z => ok(z[1])); if (x) L.push({ w, m: x[0], t: f(x[1]) }); }
  const fm = S.log.filter(z => z[1][0] === 'pol' && z[1][1] === 'fee' && z[0] < 12), f1 = H[Math.min(11, H.length - 1)].fee; if (fm.length && Math.abs(f1 / f0 - 1) > .04) L.push({ w: 26, m: fm[0][0], t: f1 > f0 ? `${fm.length > 1 ? `ここから${fm.length}回に分けて、` : ''}会費を、${yn(f0)}から${yn(f1)}に上げた` : `会費を、${yn(f0)}から${yn(f1)}に下げた` });
  L.sort((a, b) => b.w - a.w); return [...L.filter(x => x.m < 1).slice(0, 5), ...L.filter(x => x.m > 0).slice(0, 7)].sort((a, b) => a.m - b.m || b.w - a.w);
}
/* 1か月ごとに息つぎする計算。はじめのやり方でつぶれたら、少しちがうやり方で、もう一度 */
export function* mihonG(cfg, row, pref, ways = WAYS) {
  let b = null; for (const o of ways) {
    const S = G.newGame(cfg, row, pref), f0 = S.pol.fee; while (!S.over) { month1(S, o); G.step(S); yield 1; }
    const l = S.last, r = { end: S.over.why === 'end', m: S.m, why: S.over.why, cash: S.cash, debt: G.loanSum(S), ys: G.yearSales(S), n: l.n, reg: l.reg, ghost: l.ghost, S, f0 }; if (!b || (r.end && !b.end) || (r.end === b.end && r.m > b.m)) b = r; if (b.end) break;
  } b.L = story(b.S, b.f0); return b;
}
/* 画面が動けるように、ひと息つく（setTimeout より、待ち時間が短い） */
export const iki = () => new Promise(r => { if (typeof MessageChannel === 'undefined') return setTimeout(r); const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r(); }; c.port2.postMessage(0); });
export async function mihonA(cfg, row, pref, live) {
  const g = mihonG(cfg, row, pref); let v, t = performance.now(); while (!(v = g.next()).done) if (performance.now() - t > 14) { if (live && live() === false) return null; await iki(); t = performance.now(); }
  const { S, ...r } = v.value; return r;
}
