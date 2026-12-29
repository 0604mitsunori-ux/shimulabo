// いま、気をつけること・できること（上から4つまで）と、「あと何か月」の計算
import * as D from './data.js'; import * as G from './engine.js'; import { man, n0, sei, adr, kn, dateOf } from './u.js';
/* つぎの総会で、解散が決まりそうか。{ m 何か月目 / mon あと何か月 / yes / may / no / need / pass } */
export function meeting(S) { const m = G.nextMeet(S.m), T = G.tally(S), V = G.voteNow(S); return { m, mon: m - S.m + 1, yes: T.yes.length, may: T.may.length, no: T.no.length, all: T.all, need: V.need, now: V.yes.length, pass: V.pass, risk: !V.pass && T.yes.length + T.may.length >= V.need ? 1 : 0, T, V }; }
/* あと何か月：総会で終わる・お金で終わる の、近いほう */
let c0 = { k: '', v: null };
export function limit(S) {
  const k = [S.seed, S.m, S.tick, Math.round(S.cash)].join(); if (c0.k === k) return c0.v; const M = meeting(S), r = G.runway(S), L = [];
  if (S.cash < 0) L.push({ n: Math.max(1, 3 - S.red), w: 'red' }); else if (r < 60) L.push({ n: r, w: 'cash' }); if (M.pass) L.push({ n: M.mon, w: 'kai' }); L.sort((a, b) => a.n - b.n); const v = { ...(L[0] || { n: Infinity, w: '' }), M, r }; c0 = { k, v }; return v;
}
export function advise(S) {
  const L = [], q = limit(S), M = q.M, lots = S.lots, add = (c, t, to, s = '', f = null) => L.push([c, t, to, s, f]), can = S.cands.length, ok = lots.filter(l => l.st === 'ok' && !l.res), yu = lots.filter(l => l.st === 'open' && l.yure && !l.res), kn1 = lots.filter(l => l.st === 'shut' && l.know === 1 && !l.pj && l.why !== 'tokei'), solv = kn1.filter(l => G.doable(S, l.id).some(d => d.k.startsWith('fix:') && !d.no));
  if (S.cash < 0) add('bad', `通帳が、0円より下です。あと${Math.max(1, 3 - S.red)}か月つづくと、組合が終わります。`, 'kane', 'tsucho'); else if (q.r <= 6) add('bad', `このままだと、${dateOf(S.m + q.r - 1)}に、通帳が0円になります。`, 'kane', 'tsucho');
  if (M.mon <= 3 && (M.pass || M.risk || M.now > M.need - 3)) add(M.pass ? 'bad' : 'warn', `${G.month(M.m)}月の総会。解散に手をあげそうな人が、${M.now}人${M.risk ? `。まよっている人が、${M.may}人` : ''}（決まるのは${M.need}人から）。`, 'sou');
  for (const l of yu.slice(0, 2)) add('bad', `「${l.nm}」が、あと${l.yure}か月で、店をやめます。`, 'lot', l.id);
  for (const l of lots.filter(l => G.kuruOf(S, l) && !l.kyu).slice(0, 2)) add('bad', `「${l.nm}」のお金が、つきかけています。いっしょに、売り方を直せます。`, 'lot', l.id);
  if (S.own.hp < 30) add('bad', 'あなたの体が、もう、むりをしています。', 'ima', 'me');
  if (S.roof.st === 'old' && S.roof.wear > 82) add('bad', `屋根のいたみが、${Math.round(S.roof.wear)}%。落ちる前に、決めないといけません。`, 'kane', 'yane');
  if (can && ok.length) add('good', `店をやりたい人が、${can}人。貸してもいい場所が、${ok.length}か所。`, 'tuna'); else if (can) add('good', `店をやりたい人が、${can}人います。でも、貸せる場所が、ありません。`, 'tuna');
  if (solv.length) add('good', `わけが分かった店が、${solv.length}軒。${solv[0].home ? 'あなたの実家' : sei(solv[0].p) + 'さん'}に、手を打てます。`, 'lot', solv[0].id);
  if (!S.plan && S.ft >= 3 && S.m > 0 && (!S.hist.length || S.m - Math.max(-9, ...Object.values(S.evm).map(e => e.m)) > 2)) add('', '今月は、行事の予定が、ありません。', 'yaru', 'gyoji');
  if (!Object.values(S.pol.ms).some(p => p.mode) && S.m > 1) add('', 'この通りを知らない人に、見つけてもらう道が、まだ1つもありません。', 'miru', 'michi');
  if (S.m >= 6 && !S.pol.kata) add('', 'この通りは、「何の通り」ですか。まだ、決めていません。', 'yaru', 'kata');
  if (!can && ok.length && S.m > 1) add('', `「貸してもいい」場所が${ok.length}か所、待っています。`, 'tuna');
  if (S.ft >= 4 && L.length < 4) { const l = [...lots].filter(l => l.p && l.st === 'shut' && !l.know && l.vm !== S.m && l.why !== 'tokei').sort((a, b) => b.tr - a.tr)[0]; if (l) add('', `${sei(l.p)}さん（${kn(l.k)}・${adr(l.id)}）は、あと少しで、わけを話してくれそうです。`, 'lot', l.id); }
  const o = { bad: 0, warn: 1, good: 2, '': 3 }; return L.sort((a, b) => o[a[0]] - o[b[0]]).slice(0, 5);
}
/* 進んでいること */
export const running = S => S.proj.map(p => { const l = p.id != null ? S.lots[p.id] : null, n = Math.max(1, p.end - S.m); return p.k === 'why' ? [n, `${sei(l.p)}さん：${D.WHY[l.why]?.st.find(q => q.k === p.f)?.l || '相談'}`, p.id] : p.k === 'open' ? [n, `${sei(p.c.p)}さんの${kn(p.c.k)}が、開く（${adr(p.id)}）`, p.id] : p.k === 'sub' ? [n, `「${D.WORK[p.w].n}」の補助金を、待っている`, null] : p.k === 'roof' ? [n, `屋根の工事（${D.ROOF[p.w].n}）`, null] : [n, `${D.WORK[p.w].n}`, null]; }).sort((a, b) => a[0] - b[0]);
export const ftL = n => n % 1 ? n.toFixed(1) : n0(n);
export { man };
