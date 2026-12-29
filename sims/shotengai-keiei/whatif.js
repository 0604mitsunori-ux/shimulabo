// 「もし、あの時、こうしていたら」：遊んだ記録を、同じ街・同じ運のまま、1つだけ変えて、はじめから計算し直す（終わりの画面で使う）
import * as D from './data.js'; import * as G from './engine.js'; import { EVENTS } from './events.js'; import { iki, month1, votes, puts, yures, kurus, fixes, visits, KATAOF } from './mihon.js'; import { n0, esc, ymN, kq } from './u.js';
const MO = D.MONTHS, act = G.act, V = (v, S, e) => typeof v === 'function' ? v(S, e) : v, Q = S => (...a) => act(S, a, true);
/* 計算の重さは「月」で数える（記録のとおりの月＝1、ふつうの手入れの月＝2.6）。合計がこの数になったら、新しくは始めない（どのPCでも、同じ答えになる） */
const BUD = 3000;
/* ── 1回ぶんのやり直し ──
   o = { init(S) はじめに, pre(S) 月のはじめ, skip(記録,S) しなかったことにする, map(記録,S) べつの手にかえる, each(S) 記録のあと, from 変わりはじめる月 } */
const at = (log, m) => { let i = 0; while (i < log.length && log[i][0] < m) i++; return i; };
const snap = S => ({ m: S.m, h: S.hist.slice(), j: JSON.stringify({ ...S, hist: 0, log: 0 }) }), thaw = p => Object.assign(JSON.parse(p.j), { hist: p.h.slice(), log: [] });
const runner = (cfg, city, log, o = {}, sn, B) => { const S = sn ? thaw(sn) : G.newGame({ ...cfg }, city); if (!sn) o.init?.(S); return { S, o, log, i: sn ? at(log, sn.m) : 0, W: [], want: 0, ans: B?.ans, seen: B?.seen, auto: null, u: 0 }; };
const do1 = (S, b) => { if (b[0] === 'put') { const c = S.cands.find(c => c.id === b[1]); if (!c || !G.canPut(S, b[2], c) || G.fit(S, b[2], c).no) return false; } return act(S, b, true); };
/* お金や足が足りずに断られた物は、できる月に、もう一度たのむ */
const late = (S, [t, x, k]) => t === 'work' ? !G.workNo(S, x) : t === 'roof' ? S.roof.st === 'old' && !S.proj.some(p => p.k === 'roof') : t === 'pol' ? S.pol[x] !== k : t === 'kata' ? S.pol.kata !== x : t === 'ms' ? k?.mode && S.pol.ms[x]?.mode !== k.mode : t === 'do' ? String(k).startsWith('fix') : t === 'kane' || t === 'loan';
function month(R) {
  const { S, log, o } = R; R.u++; o.pre?.(S);
  while (R.i < log.length && log[R.i][0] <= S.m) {
    const a = log[R.i++][1]; if (o.skip && o.skip(a, S)) continue; const b = o.map ? o.map(a, S) : a; if (!b) continue; if (b[0] === 'pol' || b[0] === 'ms') R.W = R.W.filter(w => !(w[1][0] === b[0] && w[1][1] === b[1])); if (do1(S, b)) continue;
    if (b[0] === 'put') R.want++; else if (late(S, b)) R.W.push([S.m, b]);
  }
  for (let j = R.W.length - 1; j >= 0; j--) if (R.W[j][0] < S.m && (!late(S, R.W[j][1]) || do1(S, R.W[j][1]) || S.m - R.W[j][0] > 12)) R.W.splice(j, 1);
  if (R.want > 0) R.want -= puts(S, Q(S), .3, R.want);
  if (R.ans) for (const e of [...S.ev]) if (!e.sel && R.ans[e.id] != null && !R.seen.has(e.id + S.m)) { let b = ['ev', e.id, R.ans[e.id]]; if (o.map) b = o.map(b, S); act(S, b, true); }   // 遊んだ時には出なかった出来事には、同じ出来事で、べつの日にえらんだ答えを使う
  o.each?.(S); if (R.auto != null && S.m >= R.auto) { R.u += 1.6; month1(S, { q: true, k: .5, max: 2, lite: 1 }); } G.step(S);   // なくなった月から先は、記録がないので、ふつうの手入れをつづける
}
export function run(cfg, city, log, o) { const R = runner(cfg, city, log, o); while (!R.S.over) month(R); return R.S; }
/* はじめに、遊んだとおりにやり直して、とちゅうの写しと、出来事の答えと、のこった足などを集める */
function* base(S0, city) {
  const evs = [], seen = new Set(), sn = [], ans = {}, st = { left: [], yure: 0, kuru: 0, fix: 0, cand: 0, hp: 0 };
  const R = runner(S0.cfg, city, S0.log, { map: (a, S) => { if (a[0] === 'ev') { const e = S.ev.find(e => e.id === a[1] && !e.sel), E = EVENTS[a[1]]; if (e && E) { const c = E.c(S, e), n = c.length, b = Math.max(0, Math.min(V(E.best, S, e) ?? 0, n - 1)); evs.push({ id: a[1], m: S.m, y: Math.min(a[2], n - 1), b, t: V(E.n, S, e), l: c[b].l, x: E.x ? 1 : 0 }); ans[a[1]] = a[2]; } } return a; },
    each: S => { st.left.push(Math.max(0, S.ft)); if (G.opens(S).some(l => l.yure === 1 && !l.res && !l.me)) st.yure++; if (S.lots.some(l => l.kuru > 1 && !l.kyu && G.kuruOf(S, l))) st.kuru++; if (S.lots.some(l => l.st === 'shut' && l.know === 1 && !l.pj && G.doable(S, l.id).some(q => q.k.startsWith('fix') && !q.no))) st.fix++; if (S.cands.length && S.lots.some(l => l.st === 'ok' && !l.res)) st.cand++; if (S.own.hp < 45) st.hp++; } });
  while (!R.S.over && R.S.m < S0.m) { if (R.S.m && R.S.m % 12 === 0) sn.push(snap(R.S)); for (const e of R.S.ev) seen.add(e.id + R.S.m); month(R); yield 0; }
  return { S: R.S, evs, seen, sn, ans, st, u: R.u };
}

/* ── 変えてみる案 ── g 組（同じ組からは、いちばん良い物を1つ）／w 先にためす順／t ことば */
const pol = k => a => a[0] === 'pol' && a[1] === k, setAll = (k, v, m0 = 0) => ({ from: m0, skip: pol(k), pre: S => { if (S.m >= m0 && S.pol[k] !== v) act(S, ['pol', k, v], true); } });
const gyo = (k, gap, ok = () => true) => ({ pre: S => { if (!S.plan && S.m > 0 && S.m - (S.evm[k]?.m ?? -99) >= gap && ok(S) && !G.evOK(S, k) && (!D.SHI[k].need || G.joiners(S, k).length >= D.SHI[k].need)) act(S, ['plan', k], true); } });
export function plans(S0, B) {
  const L = [], log = S0.log, N = Math.max(1, S0.m), end = S0.over?.why === 'end', why = S0.over?.why || '', st = B.st, add = (g, w, t, o, pr = 0) => L.push({ g, w, t, o: o || {}, pr });
  const cnt = f => log.reduce((n, [m, a]) => n + (f(a, m) ? 1 : 0), 0), first = f => { const z = log.find(([m, a]) => f(a, m)); return z ? z[0] : 999; }, W0 = 'はじめの月から、';
  const tl = (k, v0) => { const q = [[0, v0]]; for (const [m, a] of log) if (a[0] === 'pol' && a[1] === k) q.push([m, a[2]]); return q; }, P0 = { kaihi: 0, akari: 1, soji: 1, yoru: 0, todoke: 0, card: 0, pt: 0, hoso: 0, jimu: 0, boshu: 0, banso: 0 }, main = k => { const q = tl(k, P0[k]), d = {}; q.forEach(([m, v], i) => { d[v] = (d[v] || 0) + Math.max(0, (q[i + 1] ? q[i + 1][0] : N) - m); }); let b = P0[k], x = -1; for (const [, v] of q) if (d[v] > x) { x = d[v]; b = v; } return b; }, since = (k, v) => { const x = tl(k, P0[k]).find(z => z[1] >= v); return x ? x[0] : 999; };
  const talk = a => a[0] === 'do' && a[2] === 'talk', isPlan = (...k) => a => a[0] === 'plan' && a[1] && (!k.length || k.includes(a[1])), left = st.left.reduce((a, x) => a + x, 0) / N, l3 = st.left.slice(0, 3).reduce((a, x) => a + Math.floor(x), 0), else3 = cnt((a, m) => m < 3 && (a[0] === 'plan' || a[0] === 'kane' || a[0] === 'work'));
  // 会いに行く
  if (l3 >= 2) add('v3', 99, `はじめの3か月に、のこっていた足で、あと${l3}回、会いに行っていたら`, { each: S => { if (S.m < 3) visits(S, Q(S), 0); } });
  if (else3) add('v3', 95, 'はじめの3か月は、ほかの用事をせずに、店を回っていたら', { skip: (a, S) => S.m < 3 && ['plan', 'kane', 'work'].includes(a[0]), each: S => { if (S.m < 3) visits(S, Q(S), 0); } });
  if (left >= .8) add('visit', 97, '毎月、のこった足で、もう何軒か、会いに行っていたら', { each: S => visits(S, Q(S), 0) });
  if (cnt(isPlan()) > N / 4) add('visit', 72, '行事の回数を、およそ半分にして、店を回っていたら', { skip: (a, S) => isPlan()(a) && S.m % 2 === 0, each: S => visits(S, Q(S), 0) });
  add('vote', why === 'kaisan' ? 100 : 56, '総会の前に、1人ずつ、「総会の話」をしていたら', { pre: S => votes(S, Q(S)) });
  // シャッター・借りたい人・やめそうな店
  if (st.fix > 1) add('fix', 93, 'わけを話してくれたシャッターに、その月のうちに、手を打っていたら', { pre: S => fixes(S, Q(S), .5) });
  if (st.cand > 1) add('put', 91, '「店をやりたい」という人に、その月のうちに、場所を見せていたら', { pre: S => puts(S, Q(S), .4) });
  if (st.yure) add('yure', 94, '「やめようか」と言った店に、休みをふやす話と、手つだいをしていたら', { pre: S => yures(S, Q(S)) });
  if (st.kuru) add('kyu', 90, 'お金がつきかけた店と、その月のうちに、売り方を直していたら', { pre: S => kurus(S, Q(S)) });
  if (st.hp > 1 || why === 'body') add('rest', why === 'body' ? 101 : 58, 'つかれた月は、電話の線をぬいて、休んでいたら', { pre: S => { if (S.own.hp < 48 && S.ft >= 3) act(S, ['rest'], true); } });
  if (S0.m > 7 && since('banso', 1) > 12) add('banso', 53, '新しい店の人の顔を、月に1回、見に行っていたら', setAll('banso', 1, 6));
  // 屋根
  const rk = S0.flags.roof, rm = S0.flags.roofM ?? 999, RT = { none: '全部、外す', half: '半分だけ、のこす', fix: '直して、のこす' };
  if (S0.m > 14) for (const k of ['none', 'half', 'fix']) if (!(rk === k && rm < 24)) add('roof', { none: 86, half: 74, fix: 66 }[k] - (end ? 10 : 0), `2年目から、屋根を「${RT[k]}」と、総会にかけていたら`, { from: 13, skip: a => a[0] === 'roof', pre: S => { if (S.m >= 13 && S.roof.st === 'old' && !S.proj.some(p => p.k === 'roof') && G.voteNow(S, 'roof:' + k).pass) act(S, ['roof', k], true); } });
  if (rk) add('roof', 40, '屋根の工事を、しなかったら', { from: rm, skip: a => a[0] === 'roof' });
  // 何の通りか
  const kt0 = S0.pol.kata, fk = first(a => a[0] === 'kata'), M0 = S0.mk.M0, MT = Object.values(M0).reduce((a, x) => a + x, 0), ks = Object.keys(D.KATA).map(k => [k, Object.entries(D.KATA[k].ws).reduce((a, [w, x]) => a + (x - 1) * M0[w] / MT, 0) + (KATAOF[S0.cfg.loc] === k ? .05 : 0)]).sort((a, b) => b[1] - a[1]);
  if (S0.m > 8) ks.filter(([k]) => k !== kt0 || fk > 14).slice(0, 4).forEach(([k], i) => add('kata', (kt0 ? 60 : 84) - i * 5, `半年たったところで、「${D.KATA[k].n}」にすると、決めていたら`, { from: 6, skip: a => a[0] === 'kata', pre: S => { if (S.m >= 6 && S.pol.kata !== k) act(S, ['kata', k], true); } }));
  // 見つけてもらう
  const ms = (id, f) => a => a[0] === 'ms' && a[1] === id && (!f || f(a[2] || {})), own = (id, m0) => ({ from: m0, skip: ms(id), pre: S => { if (S.m >= m0 && !S.pol.ms[id]?.mode) act(S, ['ms', id, { mode: 1 }], true); } }), tr = (id, m0) => ({ from: m0, skip: (a, S) => S.m >= m0 && ms(id)(a), pre: S => { if (S.m >= m0 && S.pol.ms[id]?.mode !== 4) act(S, ['ms', id, { mode: 4 }], true); } }), isTr = first(a => a[0] === 'ms' && a[2]?.mode === 4), oth = cnt(a => a[0] === 'ms' && a[2]?.mode === 3);
  if (first(ms('meo', o => o.mode)) > 4) add('meo', 83, 'はじめの月から、店を1軒ずつ、地図に登録していたら', own('meo', 0)); if (S0.m > 12 && first(ms('sns', o => o.mode)) > 24) add('sns', 45, '写真と短い動画を、自分でつづけていたら', own('sns', 3)); if (S0.m > 12 && first(ms('hp', o => o.mode)) > 24) add('hp', 44, '通りのホームページに、空き店の一らんを、のせていたら', own('hp', 3)); if (S0.m > 6 && first(ms('chira', o => o.mode)) > 24) add('chira', 36, '近所の家に、毎月、ちらしを配っていたら', own('chira', 1));
  if (isTr > 12) { if (S0.m > 6) add('tr', 64, '半年たったところで、トリニアスの「MEO prime」に、地図の登録をたのんでいたら', tr('meo', 6), 1); if (S0.m > 16) add('tr', 62, '2年目から、トリニアスの「LLMO prime」に、AIと地図の対策をたのんでいたら', tr('llmo', 13), 1); }
  if (oth) add('oth', 70, 'ほかの会社にたのんだ分を、自分でやっていたら', { from: first(a => a[0] === 'ms' && a[2]?.mode === 3), map: a => a[0] === 'ms' && a[2]?.mode === 3 ? ['ms', a[1], { mode: 1 }] : a });
  // 組合のお金
  const led = first(a => a[0] === 'work' && a[1] === 'led'); if (led > 10 && S0.m > 6) add('led', 79, 'はじめの半年で、街灯を、LEDに替えていたら', { from: 1, pre: S => { if (S.m < 1 || S.th.led || G.workNo(S, 'led')) return; if (G.workY(S, 'led', 1) * 1e4 > S.cash && G.loanMax(S) >= 110 && !S.loans.length) act(S, ['loan', Math.min(G.loanMax(S), 140)], true); act(S, ['work', 'led', 1], true); } });
  const kh = main('kaihi'); if (since('kaihi', 1) > 12 && S0.m > 6) add('kaihi', why === 'cash' ? 92 : 65, '会費を、4か月目から、5,000円にしていたら', setAll('kaihi', 1, 3)); if (kh > 1) add('kaihi', 63, '会費を、5,000円までに、していたら', { map: a => pol('kaihi')(a) && a[2] > 1 ? ['pol', 'kaihi', 1] : a }); if (kh === 1) add('kaihi', 38, '会費を、上げなかったら', { from: since('kaihi', 1), skip: pol('kaihi') });
  if (cnt(a => a[0] === 'kane' && a[1] === 'hata') < N / 16 && S0.m > 3) add('kane', why === 'cash' ? 90 : 61, '近くの会社や病院に、旗の広告を、たのみに行っていたら', { from: 2, pre: S => { if (S.m >= 2) act(S, ['kane', 'hata'], true); } }); if (cnt(a => a[0] === 'kane' && a[1] === 'itaku') < N / 24 && S0.m > 5) add('kane', why === 'cash' ? 88 : 50, '市の仕事を、毎年、引き受けていたら', { from: 4, pre: S => { if (S.m >= 4) act(S, ['kane', 'itaku'], true); } }); if (cnt(a => a[0] === 'kane' && a[1] === 'akiya') < N / 20 && S0.m > 6) add('akiya', 68, '空き店の補助を、毎年、申しこんでいたら', { from: 3, pre: S => { if (S.m >= 3 && !(S.flags.akiya > S.m)) act(S, ['kane', 'akiya'], true); } });
  if (why === 'cash' && !cnt(a => a[0] === 'loan')) add('loan', 87, '通帳がへりきる前に、信用金庫に、行っていたら', { from: 3, pre: S => { if (S.m > 2 && S.cash < 35e4 && !S.loans.length && G.loanMax(S) >= 60) act(S, ['loan', Math.min(G.loanMax(S), 150)], true); } });
  // 行事
  const up = cnt(isPlan('uridashi', 'shohin')); if (up > 1 || (why === 'cash' && up)) add('uri', why === 'cash' ? 89 : 67, '大売り出しと、商品券に、お金を使っていなかったら', { from: first(isPlan('uridashi', 'shohin')), skip: isPlan('uridashi', 'shohin') });
  if (cnt(isPlan('semi')) < N / 14) add('gyo', 69, 'まちゼミを、年に2回、つづけていたら', gyo('semi', 6)); if (cnt(isPlan('kengaku')) < N / 14) add('gyo', 71, '空き店の見学会を、年に2回、開いていたら', gyo('kengaku', 6)); if (cnt(isPlan('hyaku')) < N / 8) add('gyo', 48, '100円の日を、年に3回、開いていたら', gyo('hyaku', 4)); if (cnt(isPlan('asaichi')) < N / 14) add('gyo', 42, '朝市を、年に3回、開いていたら', gyo('asaichi', 4)); if (cnt(isPlan('bar')) < N / 20) add('gyo', 39, 'はしご酒の日を、年に2回、開いていたら', gyo('bar', 6));
  if (cnt(isPlan()) > N / 3) add('gyo', 46, '行事を、1つも、しなかったら', { skip: isPlan() });
  // 決まりごと・工事
  if (S0.m > 6) { if (since('yoru', 1) > 14) add('yoru', 57, '金曜だけ、夜まで、開けていたら', setAll('yoru', 1, 3)); if (since('yoru', 2) > 14) add('yoru', 43, '毎日、夜の7時まで、開けていたら', setAll('yoru', 2, 3)); if (main('yoru')) add('yoru', 34, '夜まで開ける日を、作っていなかったら', setAll('yoru', 0)); if (since('soji', 2) > 14) add('soji', 41, '朝のそうじを、毎週、つづけていたら', setAll('soji', 2, 1)); if (since('todoke', 1) > 14) add('todoke', 52, '買い物を、週に1回、家まで届けていたら', setAll('todoke', 1, 3)); if (since('pt', 1) > 14) add('pt', 32, '紙のスタンプを、はじめていたら', setAll('pt', 1, 3)); if (since('jimu', 1) > 14) add('jimu', 55, '週に2日、事務の人をたのんで、その分、店を回っていたら', { ...setAll('jimu', 1, 8), each: S => visits(S, Q(S), 0) }); if (main('boshu') === 0) { add('boshu', 47, '「くらしに要る店」に、来てほしいと言っていたら', setAll('boshu', 2, 3)); add('boshu', 45, '「若い人の店」に、来てほしいと言っていたら', setAll('boshu', 3, 3)); } if (main('hoso') === 0) add('hoso', 26, '通りの放送を、店の人の声に、していたら', setAll('hoso', 1, 2)); }
  for (const [k, w, t] of [['bench', 49, '通りに、ベンチを4つ、置いていたら'], ['toilet', 37, 'きれいなトイレを、作っていたら'], ['hiroba', 35, '空き地を、広場にしていたら']]) if (S0.m > 12 && first(a => a[0] === 'work' && a[1] === k) > 36) add(k, w, t, { from: 5, pre: S => { if (S.m > 4 && !G.workNo(S, k) && G.workY(S, k, 1) * 1e4 < S.cash * .7) act(S, ['work', k, 1], true); } });
  // 出来事の、もう一方の答え（通りの物語と、早い月の物から）
  const sn = new Set(); B.evs.filter(e => e.y !== e.b && !/^t_/.test(e.id)).sort((a, b) => (b.x - a.x) || a.m - b.m).filter(e => !sn.has(e.id) && sn.add(e.id)).slice(0, end ? 14 : 10).forEach((e, i) => add('ev_' + e.id, 59 - i * 1.7, `${kq(e.t)}の時、${kq(e.l)}を、えらんでいたら`, { from: e.m, map: (a, S) => a[0] === 'ev' && a[1] === e.id ? ['ev', e.id, Math.max(0, Math.min(EVENTS[e.id].c(S, S.ev.find(q => q.id === e.id) || {}).length - 1, e.b))] : a }));
  return L.sort((a, b) => b.w - a.w);
}
const mixO = ps => { const O = ps.map(p => p.o); return { init: S => O.forEach(o => o.init?.(S)), pre: S => O.forEach(o => o.pre?.(S)), skip: (a, S) => O.some(o => o.skip?.(a, S)), map: (a, S) => O.reduce((x, o) => x && o.map ? o.map(x, S) : x, a), each: S => O.forEach(o => o.each?.(S)) }; };
const val = S => { const H = S.hist.slice(-12); return { m: S.m, end: S.over?.why === 'end', open: G.openN(S), al: G.allies(S).length, walk: Math.round(H.reduce((a, h) => a + h.walk, 0) / Math.max(1, H.length)), cash: S.cash - S.loans.reduce((a, l) => a + l.b, 0) }; };
const pt = v => v.open * 1.6 + v.walk / 26 + v.al * .5 + Math.max(-3, Math.min(3, v.cash / 2e6));
function* work0(S0, city, max) {
  const g0 = base(S0, city); let v; while (!(v = g0.next()).done) yield 0; const B = v.value, ended = S0.over.why === 'end', b0 = val(B.S), p0 = pt(b0), L = plans(S0, B); let used = B.u; const lim = Math.min(MO, S0.m + 14), out = [], near = [], live = [], one = Math.max(1, S0.m);
  const open = (o, f = 0) => { const sn = o.init ? null : [...B.sn].reverse().find(x => x.m <= f), R = runner(S0.cfg, city, S0.log, o, sn, B); if (!ended) R.auto = S0.m; return R; }, keep = (A, x) => { const i = A.findIndex(z => z.g === x.g); if (i < 0) A.push(x); else if (x.s > A[i].s) A[i] = x; };
  let tried = 0, n = 0, e = used; for (const p of L) { if (e > BUD * (ended ? .84 : .42)) break; n++; e += ended ? one - Math.floor((p.o.from || 0) / 12) * 12 : S0.m + 14 * 2.6 - Math.floor((p.o.from || 0) / 12) * 12; } n += ended ? 1 : 9;   // だいたい何通りためせるか（画面の「○／○」に使う）
  if (ended) {                                                                        // 10年のこった：さいごの通りの姿でくらべる
    for (const p of L) { if (used > BUD * .84) break; const R = open(p.o, p.o.from); while (!R.S.over) { month(R); yield 0; } used += R.u; tried++; const x = val(R.S), s = pt(x) - p0; if (x.end && s > 2.5 && x.open >= b0.open - 1 && x.walk > b0.walk * .97) keep(out, { ...x, s, g: p.g, t: p.t, pr: p.pr, p }); yield n; }
  } else {                                                                            // とちゅうで、なくなった：まず1年ちょっと先まで見て、長くもちそうな物だけ、10年まで
    for (const p of L) {
      if (used > BUD * .42) break; const R = open(p.o, p.o.from); while (!R.S.over && R.S.m < lim) { month(R); yield 0; } used += R.u; R.u = 0; tried++; const S = R.S, x = val(S), d = S.m - S0.m, s = d + (pt(x) - p0) / 60; if (!S.over) live.push({ R, p, g: p.g, s: pt(x) + p.w / 6 });   /* 少しの差は、偶然。わけに近い手を、上にする */
      else if (d > 1) keep(out, { ...x, s, g: p.g, t: p.t, pr: p.pr, p }); const q = s + (S.over ? 0 : 200 + pt(x)); if (q > .04) keep(near, { p, g: p.g, s: q }); yield n;
    }
    const best = []; live.sort((a, b) => b.s - a.s).forEach(x => { if (!best.some(z => z.g === x.g)) best.push(x); }); let k = 0;
    for (const x of best) { if (used > BUD * .74 || k >= 7) break; while (!x.R.S.over) { month(x.R); yield 0; } used += x.R.u; k++; const z = val(x.R.S); keep(out, { ...z, s: z.end ? 1000 + pt(z) + x.p.w / 6 : z.m - S0.m, g: x.g, t: x.p.t, pr: x.p.pr, p: x.p }); yield n; } live.length = 0;
  }
  const A = out.sort((a, b) => b.s - a.s), r = A.slice(0, max); r.tried = tried; r.better = A.length; r.base = b0;
  const both = function* (ps) { const R = open(mixO(ps)); while (!R.S.over) { month(R); yield 0; } used += R.u; return val(R.S); };
  if (r.length > 1 && used < BUD) { const x = yield* both(r.map(x => x.p)); if (ended ? x.end && pt(x) > pt(r[0]) : x.end && (!r[0].end || pt(x) > pt(r[0])) || x.m > r[0].m) r.all = { k: r.length, ...x, pr: r.some(x => x.pr) ? 1 : 0 }; }
  if (!ended && !r.some(x => x.end) && !r.all?.end) {                                  // 1つだけでは足りない時：効いた物から順に、1つずつ重ねて、長くなった物だけ残す
    near.sort((a, b) => b.s - a.s); let q = near.slice(0, 2), x = null; if (q.length > 1) { x = yield* both(q.map(z => z.p)); yield n; for (const z of near.slice(2, 14)) { if (x.end || used > BUD || q.length > 5) break; const y = yield* both([...q, z].map(z => z.p)); yield n; if (y.end || y.m - x.m > 1) { x = y; q = [...q, z]; } } }
    if (x && (x.end || x.m - S0.m > 2) && x.m > Math.max(r.all ? r.all.m : 0, r[0] ? r[0].m : 0)) r.set = { ts: q.map(z => [z.p.t, z.p.pr]), pr: q.some(z => z.p.pr) ? 1 : 0, ...x };
  }
  for (const x of r) delete x.p; r.used = used; return r;
}
export function whatif(S0, city, max = 4) { const g = work0(S0, city, max); let v; while (!(v = g.next()).done); return v.value; }
/* 画面を止めないように、少しずつ計算する。tick(いま何通り目, 全部で何通り) が false を返したら、やめる */
export async function whatifA(S0, city, tick, max = 4) {
  const g = work0(S0, city, max); let v, i = 0, n = 0, t = performance.now(); if (tick && tick(0, 0) === false) return null;
  while (!(v = g.next()).done) { if (v.value) { i++; n = Math.max(v.value, i); } if (performance.now() - t > 14) { if (tick && tick(i, n) === false) return null; await iki(); t = performance.now(); } } return v.value;
}
/* 画面 */
const PRB = '<i class="prl">PR</i>', PRN = '<small class="prn">ゲームの中の計算です。実際の成果を、約束するものではありません。</small>';
export function wiHtml(S, W) {
  const end = S.over.why === 'end', b = W.base, bar = (l, v0, v, hi, u) => `<div class="wib"><span>${l}</span><p><s style="--w:${Math.max(1, v0 / hi * 100)}%"></s><u style="--w:${Math.max(1, v / hi * 100)}%"></u></p><b>${n0(v)}<i>${u}</i></b></div>`;
  const hiW = Math.max(b.walk, ...W.map(w => w.walk), W.all?.walk || 0), out = w => end ? `<div class="wbs">${bar('開いている店', b.open, w.open, 40, '軒')}${bar('歩く人', b.walk, w.walk, hiW, '人')}</div>` : `<strong>${w.end ? '10年、なくならなかった' : `${ymN(w.m - S.m)}、長くもった`}</strong><div class="wbs">${bar('もった月', S.m, w.m, MO, 'か月')}</div><small>${w.end ? `10年目：開いている店 ${w.open}軒・歩く人 ${n0(w.walk)}人・味方 ${w.al}人` : `${ymN(w.m)}で、なくなった（実際は、${ymN(S.m)}）`}</small>`;
  const li = (i, t, w, c = '') => `<li class="${c}${w?.end && !end ? ' ok' : ''}"><i>${i}</i><div>${t}${w ? out(w) : ''}${w?.pr ? PRN : ''}</div></li>`, p = (t, pr) => `<p class="wt">${esc(t)}${pr ? PRB : ''}</p>`;
  const all = W.all, set = W.set && (!all || W.set.end || W.set.m > all.m) ? W.set : null, lg = `<p class="wlg"><s></s>実際<u></u>変えていたら</p>`, tail = end ? '' : '<p class="nt">なくなった月から先は、ふつうの手入れ（会いに行く・店と人をつなぐ・休む）を、つづけた計算です。</p>';
  const st = set ? li('全', `<p class="wt">つぎの${set.ts.length}つを、${set.ts.length === 2 ? '両方' : 'ぜんぶ'}やっていたら</p><ul class="ts">${set.ts.map(([t, pr]) => `<li>${esc(t.replace(/(し|せ|い|っ)?(て|で)いたら$/, m => m.replace('いたら', 'いる')).replace(/いなかったら$/, 'いない').replace(/なかったら$/, 'ない'))}${pr ? PRB : ''}</li>`).join('')}</ul>`, set, 'all') : '';
  if (!W.length && !st) return `<p class="ld">${W.tried}通り、変えてみました。${end ? 'あなたの進め方を、大きく上回るものは、ありませんでした。' : '1つ変えただけでは、結果は、ほとんど変わりませんでした。いくつかを、いっしょに変えてみましょう。'}</p>${tail}`;
  return `${W.length ? lg : '<p class="ld">判断を1つ変えただけでは、足りませんでした。</p>' + lg}<ol class="wif">${W.map((w, i) => li(i + 1, p(w.t, w.pr), w)).join('')}${all && !set ? li('全', `<p class="wt">上の${all.k}つを、${all.k === 2 ? '両方' : 'ぜんぶ'}やっていたら</p>`, all, 'all') : ''}${st}</ol>${tail}`;
}
