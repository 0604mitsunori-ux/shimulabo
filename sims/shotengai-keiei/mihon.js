// 終わりの画面の「1軒ずつ、訪ねてみたら」：同じ街・同じ運のまま、もう一度、はじめから計算してみる。
// month1（ふつうの手入れ）は、「もしも」（whatif.js）で、記録のとぎれた先をつづける時にも使う
import * as D from './data.js'; import * as G from './engine.js'; import { EVENTS } from './events.js'; import { n0, man, sei, kn, esc, ymN, dateOf } from './u.js';
const V = (v, S, e) => typeof v === 'function' ? v(S, e) : v;
/* 画面が動けるように、ひと息つく */
export const iki = () => new Promise(r => { if (typeof MessageChannel === 'undefined') return setTimeout(r); const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r(); }; c.port2.postMessage(0); });
export function answer(S, q) { for (const e of [...S.ev]) if (!e.sel) { const E = EVENTS[e.id], n = E.c(S, e).length; G.act(S, ['ev', e.id, Math.max(0, Math.min(n - 1, V(E.best, S, e) ?? 0))], q); } }
/* 総会の前に、あと少しの人と話す */
export function votes(S, A, keep = 0) { if (G.nextMeet(S.m) - S.m > 2) return; const L = G.voters(S).map(l => [l.id, G.voteU(S, l)]).filter(x => x[1] > -.2 && x[1] < .75).sort((a, b) => a[1] - b[1]), t = G.tally(S); let need = Math.floor(t.all / 3) + 2 - t.no.length; for (const [id] of L) { if (need <= 0 || S.ft < 1 + keep) break; if (A('do', id, 'vote')) need--; } }
/* 借りたい人と、場所をつなぐ */
export function puts(S, A, low = .42, max = 99) { let n = 0; for (const c of [...S.cands]) { if (S.ft < 2 || n >= max) break; const L = S.lots.filter(l => l.st === 'ok' && G.canPut(S, l.id, c)).map(l => [l.id, G.fit(S, l.id, c)]).filter(x => !x[1].no).sort((a, b) => (b[1].sv + b[1].walk / 260) - (a[1].sv + a[1].walk / 260))[0]; if (L && L[1].sv > low && A('put', c.id, L[0])) n++; } return n; }
/* やめそうな店 */
/* お金がつきかけた店 */
export function kurus(S, A) { for (const l of G.opens(S).filter(l => G.kuruOf(S, l) && !l.kyu)) if (S.ft >= 2) A('do', l.id, 'kyu'); }
export function yures(S, A) {
  for (const l of G.opens(S).filter(l => l.yure && !l.me && !l.res)) {
    const c = S.cands.filter(c => G.canPut(S, l.id, c)).map(c => [c, G.fit(S, l.id, c)]).filter(x => !x[1].no && x[1].sv > .4).sort((a, b) => b[1].sv - a[1].sv)[0]; if (c && S.ft >= 2 && A('put', c[0].id, l.id)) continue;
    if (!l.wk3 && l.md < 60) A('do', l.id, 'heru'); if (l.yure) A('do', l.id, 'tetsu'); if (l.yure && l.yure <= 2) A('do', l.id, 'okuru');
  }
}
/* わけの分かったシャッターを、1つずつ */
export function fixes(S, A, k = .45) { for (const l of S.lots.filter(l => l.st === 'shut' && l.know === 1 && !l.pj).sort((a, b) => a.x - b.x)) { if (S.ft < 2) break; const q = G.doable(S, l.id).filter(q => q.k.startsWith('fix') && q.ok && (q.y || 0) < Math.max(4, S.cash / 1e4 * k)).sort((a, b) => b.p - a.p)[0]; if (q) A('do', l.id, q.k); } }
/* 会いに行く。keep＝のこす足 */
export function visits(S, A, keep = 1, max = 99) {
  const m = S.m, due = G.nextMeet(m) - m <= 2, sh = S.lots.filter(l => l.st === 'shut' && l.why !== 'tokei' && l.vm !== m && !(l.know === 1 && (l.pj || l.tr > 60))), op = G.opens(S).filter(l => !l.me && !l.chain && l.vm !== m && l.tr < 62); let n = 0;
  for (const [id] of [...sh.map(l => [l.id, 30 - Math.abs(l.x - 9) * .5 + l.tr * .5]), ...op.map(l => [l.id, (due ? 60 : 18) + (l.md < 40 ? 18 : 0) + (60 - l.tr) * .2])].sort((a, b) => b[1] - a[1])) { if (S.ft < keep + 1 || n >= max) break; if (A('do', id, 'talk')) n++; } return n;
}
export const KATAOF = { juta: 'kura', eki: 'yoko', mon: 'tabe', mati: 'waka', umi: 'tabe' };
/* 1か月ぶんの、ふつうの手入れ。o＝{ q 記録しない, k 腕（0 ひかえめ〜1）, max 会いに行く数 } */
export function month1(S, o = {}) {
  const A = (...a) => G.act(S, a, o.q), m = S.m, P = S.pol, k = o.k ?? 1; answer(S, o.q); if (S.own.hp < 42 && S.ft >= 3 && m > 3) A('rest');
  votes(S, A); if (S.ft >= 3) kurus(S, A); yures(S, A); if (!o.lite || m % 2) puts(S, A, o.lite ? .5 : .42, o.lite ? 1 : 99); if (S.lots.filter(l => l.st === 'ok').length < (o.lite ? 2 : 3)) fixes(S, A);
  if (k > .3) {
    if (P.kaihi < 1 && m >= 3 && S.air > 38) A('pol', 'kaihi', 1); if (P.kaihi < 2 && m >= 20 && S.air > 48 && S.last?.net < 20000) A('pol', 'kaihi', 2);
    if (!S.th.led && !G.workNo(S, 'led') && m >= 4) { if (G.workY(S, 'led', 1) * 1e4 > S.cash && G.loanMax(S) >= 110 && !S.loans.length) A('loan', Math.min(G.loanMax(S), 140)); A('work', 'led', 1); }
    if (S.cash > 2.2e6 && S.th.led) for (const w of ['bench', 'chari', 'ama', 'mon', 'cam', 'toilet', 'hiroba']) if (!G.workNo(S, w) && G.workY(S, w, 1) * 1e4 < S.cash * .5 && S.ft >= 4 && (w !== 'ama' || S.roof.wear > 74)) { A('work', w, 1); break; }
    if (m >= 3 && S.ft >= 3 && !(S.flags.akiya > m)) A('kane', 'akiya'); if (m >= 2) A('kane', 'hata'); if (S.cash < 9e5 && S.air > 42) A('kane', 'kifu'); if (S.cash < 1.4e6 && m > 4) A('kane', 'itaku');
    if (S.ft >= 4 && S.own.hp > 48 && (!o.lite || m % 3 === 0)) for (const e of ['semi', 'bar', 'kengaku', 'hyaku', 'shashin', 'tanabata', 'asaichi']) if (!S.plan && !G.evOK(S, e) && (!D.SHI[e].need || G.joiners(S, e).length >= D.SHI[e].need) && (e !== 'hyaku' || m % 4 === 0) && (e !== 'asaichi' || m % 3 === 0)) A('plan', e);
    if (m > 6 && !P.banso && S.ft >= 2) A('pol', 'banso', 1);
  }
  if (k > .6) { if (m === 13 && !P.kata) A('kata', KATAOF[S.cfg.loc]); if (m === 5 && !P.ms.meo?.mode) A('ms', 'meo', { mode: 1 }); if (m === 16 && !P.ms.hp?.mode) A('ms', 'hp', { mode: 1 }); }
  if (S.roof.st === 'old' && S.roof.wear > 78 && !S.proj.some(p => p.k === 'roof')) for (const r of ['none', 'half', 'fix']) if (G.voteNow(S, 'roof:' + r).pass && G.roofPlan(S, r).per < 9000) { A('roof', r); break; }
  visits(S, A, S.own.hp < 60 ? 2 : S.own.hp < 80 ? 1 : 0, o.max ?? 99);
}
/* ていねいに訪ねた10年を、計算する。ことばも集める */
export function* mihonG(cfg, city) {
  const S = G.newGame(cfg, city), L = [], add = (m, t, w = 1) => L.push({ m, t, w }), one = {}; let vis = 0;
  while (!S.over) {
    const n0L = S.log.length, m = S.m; month1(S); for (const [, a] of S.log.slice(n0L)) {
      if (a[0] === 'do' && (a[2] === 'talk' || a[2] === 'vote')) vis++; if (a[0] === 'roof') add(m, `総会で、「${D.ROOF[a[1]].n}」に決まった`, 8); if (a[0] === 'kata') add(m, `この通りを、「${D.KATA[a[1]].n}」にする、と決めた`, 6); if (a[0] === 'work' && a[1] === 'led') add(m, '街灯を、LEDに替えることにした', 5); if (a[0] === 'plan' && !one['p' + a[1]] && ['semi', 'kengaku'].includes(a[1])) { one['p' + a[1]] = 1; add(m, `はじめての「${D.SHI[a[1]].n}」`, 4); }
      if (a[0] === 'do' && a[2] === 'heru' && !one.heru && !S.lots[a[1]].yure) { one.heru = 1; add(m, `「やめる」と言った${sei(S.lots[a[1]].p)}さんに、休みをふやして、つづけてもらった`, 6); }
    }
    const kn1 = S.lots.find(l => l.st === 'shut' && l.know === 1 && !l.home); if (kn1 && !one.k) { one.k = 1; add(m, `${sei(kn1.p)}さん（${kn(kn1.k)}）が、閉めているわけを話してくれた。「${D.WHY[kn1.why].n}」`, 7); }
    const R = G.step(S); if (m === 2) add(m, `総会。「解散」に手をあげた人は、${R.vote.yes.length}人。${R.vote.need}人に、とどかなかった`, 9); if (R.solved.length && !one.s) { one.s = 1; add(m, 'シャッターが1枚、「貸してもいい」になった', 7); } if (R.opened.length && !one.o) { one.o = 1; const l = S.lots[R.opened[0]]; add(m, `「${l.nm}」（${D.KIND[l.k].n}）が、開店した`, 8); } if (S.cnt.open >= 10 && !one.o10) { one.o10 = 1; add(m, '新しい店が、10軒になった', 6); } yield 1;
  }
  const H = S.hist, wa = H.slice(-12).reduce((a, h) => a + h.walk, 0) / Math.min(12, H.length); add(2, `はじめの3か月に、${S.log.filter(([m, a]) => m < 3 && a[0] === 'do' && (a[2] === 'talk' || a[2] === 'vote')).length}回、会いに行った`, 9.5);
  return { end: S.over.why === 'end', why: S.over.why, m: S.m, open: G.openN(S), open0: S.open0, al: G.allies(S).length, walk: wa, W0: S.W0, vis, cnt: { ...S.cnt }, L: L.sort((a, b) => b.w - a.w).slice(0, 9).sort((a, b) => a.m - b.m || b.w - a.w) };
}
export async function mihonA(cfg, city, live) { const g = mihonG(cfg, city); let v, t = performance.now(); while (!(v = g.next()).done) if (performance.now() - t > 14) { if (live && live() === false) return null; await iki(); t = performance.now(); } return v.value; }
export function mhHtml(M) {
  const tl = `<ol class="tl">${M.L.map(x => `<li><small>${dateOf(x.m)}</small><span>${esc(x.t)}</span></li>`).join('')}</ol>`, kv = `<dl class="kv"><div><dt>開いている店</dt><dd>${M.open}<small>軒（はじめは${M.open0}軒）</small></dd></div><div><dt>会いに行った回数</dt><dd>${n0(M.vis)}<small>回</small></dd></div><div><dt>味方になった人</dt><dd>${M.al}<small>人</small></dd></div></dl>`;
  return M.end ? `<div class="mh"><small>同じ街・同じ運で</small><b>10年、のこった</b></div>${tl}${kv}<p class="nt">毎月、足のあるかぎり、1軒ずつ訪ねていくやり方で、計算し直した結果です。</p>` : `<div class="mh"><small>同じ街・同じ運で</small><b>${ymN(M.m)}</b><span>もった</span></div>${tl}<p class="nt">ていねいに訪ねても、10年はもちませんでした。とても、むずかしい始まりです。街や、通りの場所を変えて、ためしてみてください。</p>`;
}
