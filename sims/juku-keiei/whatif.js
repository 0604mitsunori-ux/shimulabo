// 振り返り：同じ運のまま、判断を1つだけ変えて最初から計算し直し、いちばん効いたものを出す
import { newGame, act, step, yearSales, wageNow, R1000, R10, trin, NMAX, crew, topOf } from './engine.js';
import { nameOf } from './namae.js'; import { townWord } from './namae-core.js';
import * as D from './data.js'; import { EVENTS } from './events.js';
const has = (log, id) => log.find(([, a]) => a[0] === 'ms' && a[1] === id && a[2]?.mode);
export function run(cfg, city, pref, log, o = {}) {
  const S = newGame(cfg, city, pref); let i = 0; o.init?.(S);
  while (!S.over) { while (i < log.length && log[i][0] <= S.m) { const a = log[i][1]; if (!o.skip || !o.skip(a, S)) act(S, o.map ? o.map(a, S) : a, true); i++; } o.each?.(S); step(S); }
  return S;
}
export const ym = m => { const y = Math.floor(m / 12), k = m % 12; return (y ? y + '年' : '') + (k || !y ? k + 'か月' : ''); };
export const kigen = m => m < 1 ? '開校の月' : '開校から' + ym(m) + '後';
/* もう一方の答えを選んでいたら：[文, よい答えの番号]。「0番（のってしまった）をやめていたら」もふくむ */
const ALT = {
  salescall: ['営業の電話を断っていたら', 2], reviewbuy: ['口コミを買わなかったら', 1], leasehp: ['5年契約のホームページを、断っていたら', 1], consul: ['「生徒100人の台本」を、断っていたら', 1], bank: ['「教室を、広くしませんか」の300万円を、借りなかったら', 1],
  dokuritsu: ['「塾長、お話があります」に、「おめでとう」と答えていたら', 0], junbi: ['「この時間、お給料は出ますか」に、「出す」と答えていたら', 0], testmae: ['「来週から、テストで……」に、「休んで」と答えていたら', 0], raise: ['給料の話に、こたえていたら', 0], kotai: ['先生が入れかわっていた時、紙1枚のきまりを作っていたら', 0], kenka: ['先生どうしのけんかの時、「おたがいの授業を見てみて」と言っていたら', 0], preg: ['赤ちゃんができた先生に、「席をあけて、待ってる」と答えていたら', 0], oshiego: ['教え子が応募してきた時、「おかえり」と言っていたら', 0],
  boss: ['前の職場から手紙が来た時、菓子折りを持って、あやまりに行っていたら', 0], yameru: ['「今月で、やめさせてください」に、「1か月、お休みにしましょう」と答えていたら', 1], ochita: ['「落ちたじゃないですか」と言われた時、べつの部屋で最後まで聞いていたら', 0], jisseki: ['合格の数に、講習だけの子を足さなかったら', 0], fukure: ['「その数、合っていますか」と聞かれた時、数え直していたら', 0], aisha: ['ノートが急に完ぺきになった時、「先生になって、説明して」と言っていたら', 0], futoko: ['昼にノックした子に、「お昼に、1時間だけ開けます」と答えていたら', 0], minou: ['月謝の引き落としができなかった時、分けて払ってもらっていたら', 1],
  tokutai: ['「月謝は、いりません」とさそわれた子に、「あなたが決めて」と言っていたら', 0], natsu: ['夏の講習のコマを、答案を見て1人ずつ決めていたら', 0], shibou: ['志望校の相談で、本人にわけを書いてもらっていたら', 2], denwa22: ['夜10時の電話を、「朝7時にかけます」と決めていたら', 1], kechi: ['「ケチ」と書かれた時、本をゆずる仕組みを作っていたら', 2], kyodai: ['きょうだいを、10％引きにしていたら', 0], muryo: ['テスト前の土日を、ただで開けていたら', 0], flu: ['かぜがはやった時、家でも受けられるようにしていたら', 0], aircon: ['エアコンがこわれた夜に、直してもらっていたら', 0], copyjam: ['コピー機がつまった夜、速いコピー機をリースしていたら', 1],
  kaidan: ['名ぼを書きかえる日に、中1と中2を集めると決めていたら', 0], wageup: ['最低賃金が上がる前に、全員の給料を上げていたら', 0], haiko: ['中学校がなくなる時、新しい学校のバスに合わせていたら', 0], nyushi: ['高校の席があまった時、「高校に入ってから」の会を開いていたら', 0], aiapp: ['AIのアプリに乗りかえそうな子に、「授業を見てください」と言っていたら', 0], fakeout: ['口コミが消えた時、本当のことを書いて配っていたら', 0], anzen: ['「先生の経歴は」と聞かれた時、確認の認定をとっていたら', 0],
  rvopen: ['となりに大きな塾ができる前に、いまの生徒の家に1軒ずつ電話していたら', 1], rvclose: ['近くの塾が閉まる時、「お金はいりません」と受け入れていたら', 0], fcvisit: ['本部の目標に、「うちは、1人ずつ決めます」と答えていたら', 1], fcend: ['看板の契約が切れた時、自分の名前でやり直していたら', 0],
};
const ONLY0 = /^(salescall|bank|consul|leasehp|reviewbuy)$/;
/* 変えてみる判断の一覧 */
export function plans(S0) {
  const { cfg, log } = S0, L = [], w = D.WHO[cfg.who], solo = D.LOCS[cfg.loc].solo, H = S0.hist, once = (at, a) => S => { if (S.m === at) act(S, a, true); }, fc = cfg.kan === 'fc';
  const add = (g, t, c, o) => L.push({ g, t, c, o }), did = (k, v) => log.some(([, a]) => a[0] === 'pol' && a[1] === k && (v === undefined || a[2] === v)), setAll = (k, v) => ({ init: S => { S.pol[k] = v; }, skip: a => a[0] === 'pol' && a[1] === k });
  // 開校の前に決めたこと
  if (cfg.loan < w.lmax - 1e6) add('loan', `はじめに、あと${cfg.loan + 3e6 <= w.lmax ? 300 : Math.round((w.lmax - cfg.loan) / 1e4)}万円多く借りていたら`, { loan: Math.min(w.lmax, cfg.loan + 3e6) });
  if (cfg.level > 0) add('level', `教室を1つ安いもの（${D.LEVELS[cfg.level - 1].n}）にして、お金を手元に残していたら`, { level: cfg.level - 1 });
  if (cfg.size !== 'one' && !solo) add('size', '1つ小さい教室で始めていたら', { size: { x: 'l', l: 'm', m: 's', s: 'one' }[cfg.size] });
  if (cfg.mate !== 'none') add('mate', 'はじめの何か月かを、1人でやっていたら', { mate: 'none' }); else if (!solo && cfg.size !== 'one') add('mate', 'はじめから、大学生の先生といっしょに始めていたら', { mate: 'uni' });
  if (cfg.bye !== 'zero') add('bye', '前の仕事のつながりにたよらず、ゼロから始めていたら', { bye: 'zero' }); if (cfg.bye !== 'suji') add('bye', '前の職場に話を通して、ついて来てくれる子といっしょに始めていたら', { bye: 'suji' });
  if (fc) add('kan', '本部の看板をかりずに、自分の名前で始めていたら', { kan: 'own', name: `${townWord(S0.mk.name)}の個別塾 まちあかり` });
  for (const l in D.LOCS) if (l !== cfg.loc && (!D.LOCS[l].solo || (cfg.size === 'one' && cfg.mate === 'none'))) add('loc', `「${D.LOCS[l].n}」で開いていたら`, { loc: l });
  // 塾の名前・トリニアス
  if (cfg.nv && !fc) {
    const N = nameOf(cfg.name, S0.mk), t = townWord(S0.mk.name), ok = x => [...x].length <= NMAX && x !== cfg.name && !nameOf(x, S0.mk).ng.length, hd = N.M.hard.length, core = !hd && N.core && [...N.core].length <= 7 ? N.core : '', to = [`${t}の個別塾 ${core || 'まちあかり'}`, `個別塾${core || 'まちあかり'} ${t}校`, `${t}の学習塾`].find(ok);
    if (to && (!N.pl || N.tr < .85 || hd) && !N.ad) add('name', `塾の名前を、${hd ? 'だれでも読める' : ''}「${to}」にしていたら`, { name: to });
    if (N.ad) { const c = N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join('').trim(); if (c && ok(c)) add('name', `塾の名前から「${N.seg.filter(s => s[1] === 'a').map(s => s[0]).join('」「')}」を外して、「${c}」にしていたら`, { name: c }); }
    const q = log.find(([, a]) => a[0] === 'ms' && a[1] === 'meo' && a[2]?.v?.tr); if (!q || q[0] > 3) add('do_meo', q ? `${kigen(q[0])}にたのんだ「${D.TR.ms.meo.p}」を、開校の月からたのんでいたら` : '開校の月から、トリニアスの長澤さんに地図の対策をたのんでいたら', null, { each: once(0, ['ms', 'meo', { mode: 3, v: trin('meo') }]), skip: a => a[0] === 'ms' && a[1] === 'meo' && !a[2]?.v?.tr });
  }
  // やらなかった・始めるのがおそかった生徒集め
  for (const [k, at] of [['review', 0], ['meo', 0], ['line', 1], ['shokai', 1], ['tayori', 2], ['setsu', 3], ['sns', 3]]) { const h = has(log, k); if (h && h[0] <= at + 2) continue; add('do_' + k, `「${D.MEAS[k].n}」を${at ? at + 1 + 'か月目' : '開校の月'}から続けていたら`, null, { each: S => { if (S.m === at) act(S, ['ms', k, { mode: 1 }], true); if (S.m === at + 6 && D.MEAS[k].staff && crew(S).length > 1 && S.pol.ms[k]?.mode === 1) act(S, ['ms', k, { mode: 2 }], true); }, skip: a => a[0] === 'ms' && a[1] === k && !a[2]?.mode }); }
  { const h = has(log, 'hp'); if (!h || h[0] > 2) add('do_hp', 'ホームページを、開校の月に作っていたら', null, { each: once(0, ['ms', 'hp', { mode: 1 }]), skip: a => a[0] === 'ms' && a[1] === 'hp' }); const a = has(log, 'llmo'); if (!a || a[0] > 26) add('do_llmo', `「${D.MEAS.llmo.n}」を、2年目から続けていたら`, null, { each: S => { if (S.m === 8 && !S.lv.hp && !S.flags.hpNew) act(S, ['ms', 'hp', { mode: 1 }], true); if (S.m >= 12 && S.lv.hp && !S.pol.ms.llmo?.mode && S.own.hp > 45) act(S, ['ms', 'llmo', { mode: 1 }], true); } }); }
  { const f = log.some(([m, a]) => a[0] === 'ms' && a[1] === 'flyer' && a[2]?.mode); if (!f) add('flyer', '毎年2月と6月に、チラシを配っていたら', null, { each: S => { const mo = (S.m + 3) % 12 + 1; if (mo === 2 || mo === 6) act(S, ['ms', 'flyer', { mode: 1 }], true); else if (S.pol.ms.flyer?.mode) act(S, ['ms', 'flyer', { mode: 0 }], true); } }); }
  // くらべるサイト
  const pAvg = H.reduce((a, h) => a + (h.line.find(l => l[0] === 'por')?.[2] || 0), 0) / Math.max(1, H.length);
  if (pAvg < 20000) add('por', `塾をくらべるサイトに、はじめから「${D.YOYAKU[1].n}」でのせていたら`, null, setAll('por', 1)); if (pAvg > 50000) add('por', '塾をくらべるサイトを、使わなかったら', null, setAll('por', 0));
  // 教え方・月謝・開ける時間
  const pr = k => ({ init: S => { S.pol.fee = Math.round(S.pol.fee * k / 50) * 50; }, map: a => a[0] === 'pol' && a[1] === 'fee' ? ['pol', 'fee', Math.round(a[2] * k / 50) * 50] : a }), P1 = S0.pol;
  if (!fc) { add('price', '月謝を1割下げていたら', null, pr(.9)); add('price', '月謝を1割上げていたら', null, pr(1.1)); add('price', '月謝を2割上げていたら', null, pr(1.2)); }
  for (const [k, t] of [['one', '1人の先生が、1人の生徒につく教え方にしていたら'], ['two', '1人の先生が、2人の生徒を見る教え方にしていたら'], ['klass', 'クラスで教えていたら'], ['jiri', '自分で進める勉強を、先生が見てまわる教え方にしていたら']]) if (P1.style !== k && D.STYLE[k]) add('style', t, null, setAll('style', k));
  if (P1.hours !== 'late') add('hours', '夜おそくまで開けていたら', null, setAll('hours', 'late')); else add('hours', '夜を、1コマ早く終わりにしていたら', null, setAll('hours', 'std'));
  for (const [k, t] of [[0, '講習を、やらなかったら'], [1, '講習を、いるコマだけにしていたら'], [2, '講習のコマを、多めにすすめていたら']]) if (P1.koshu !== k) add('koshu', t, null, setAll('koshu', k));
  for (const [k, t] of [['j', '中学生だけの塾にしていたら'], ['e', '小学生だけの塾にしていたら']]) if (P1.open.e && P1.open.j) add('open', t, null, { init: S => { S.pol.open = { e: +(k === 'e'), j: +(k === 'j') }; }, skip: a => a[0] === 'pol' && a[1] === 'open' });
  if (!did('men', 2)) add('men', '面談を、いつも多めにしていたら', null, setAll('men', 2)); if (did('wait', 0)) add('wait', '先生が足りない時、新しい子に待ってもらっていたら', null, setAll('wait', 1));
  // 先生
  const quit = H.reduce((a, h) => a + h.gone.filter(g => !g.gradu).length, 0) + S0.deshi.length;
  if (quit >= 2 && !did('meet', 1)) add('meet', '毎月、先生1人ずつと話す時間を作っていたら', null, { init: S => { S.pol.meet = 1; } });
  if (did('prep', 0)) add('prep', '準備の時間にも、ずっと時給を払っていたら', null, setAll('prep', 1)); if (did('shift', 0)) add('shift', 'テストの月は、大学生の先生に休んでもらっていたら', null, setAll('shift', 1));
  if (S0.deshi.length || H.some(h => h.gone.some(g => g.role === 'sei'))) add('boss', '人気の先生に、早めに教室長になってもらっていたら', null, { each: S => { const t = topOf(S); if (t && t.ind > 45 && t.role === 'sei' && !t.boss) act(S, ['boss', t.id], true); } });
  const pullUp = (k, m0, m1, t, g) => add(g, t, null, { each: S => { const mo = (S.m + 3) % 12 + 1; if (S.m < m0 || S.m > m1 || S.cash < 5e5) return; if (S.pol.hire[k] === 'off' && S.last && S.last.cap.r && (S.last.cap.short > .03 || S.last.cap.cover > 3 || mo === 4)) { act(S, ['hire', k, k === 'uni' ? 'dai' : 'site'], true); act(S, ['offer', k, k === 'sei' ? R1000(wageNow(S, k) * 1.03) : R10(wageNow(S, k) * 1.05)], true); } const c = S.cand.find(c => c.role === k); if (c && S.staff.length < 8) act(S, ['take', c.id, k === 'sei' ? 10000 : 50], true); } });
  if (!solo && H.some(h => h.cap.short > .06)) pullUp('uni', 0, 60, '大学生の先生を、足りなくなる前にさがしていたら', 'as'); if (!solo && !H.some(h => h.staff > 0 && S0.staff.some(s => s.role === 'vet')) && H.length > 20) pullUp('vet', 6, 60, 'もと学校の先生に、来てもらっていたら', 'as');
  if (H.some(h => h.m < 24 && h.staff >= 2 && h.cap.stC > 6 && h.cap.stU < .5)) add('late', '先生をふやすのを、半年おそくしていたら', null, { skip: (b, S) => b[0] === 'take' && S.m < 8 });
  // たのんだ業者・買ったもの
  const seen = {}; for (const [m, a] of log) {
    if (a[0] === 'ms' && a[2]?.mode === 3 && !a[2].v?.tr && !seen[a[1] + a[2].v?.name]) { seen[a[1] + a[2].v?.name] = 1; const id = a[1], nm = a[2].v?.name || '業者', M = D.MEAS[id]; add('v_' + id, `${kigen(m)}に、「${M.n}」を${nm}にたのまず、自分でやっていたら`, null, { skip: b => b === a, each: S => { if (S.m === m && !M.ad) act(S, ['ms', id, { mode: 1 }], true); } }); }
    if (a[0] === 'ms' && a[2]?.mode && (D.MEAS[a[1]].ad || D.MEAS[a[1]].plans) && !seen['ad' + a[1]]) { seen['ad' + a[1]] = 1; add('ad_' + a[1], `「${D.MEAS[a[1]].n}」にお金を使わなかったら`, null, { skip: b => b[0] === 'ms' && b[1] === a[1] }); }
    if (a[0] === 'eq' && ((D.EQUIP[a[1]].cost || 0) >= 3e5 || a[1] === 'renew') && !seen['e' + a[1]]) { seen['e' + a[1]] = 1; add('eq_' + a[1], `${kigen(m)}の「${D.EQUIP[a[1]].n}」を${a[2] === 'lease' ? 'リースで入れず' : 'やめて'}、お金を残していたら`, null, { skip: b => b[0] === 'eq' && b[1] === a[1] }); }
    if (a[0] === 'loan' && a[1] === 'biz' && !seen.biz) { seen.biz = 1; add('biz', '年14.8％のビジネスローンを、借りなかったら', null, { skip: b => b[0] === 'loan' && b[1] === 'biz' }); }
    if (a[0] === 'ev' && ALT[a[1]] && !seen['v' + a[1] + m]) { seen['v' + a[1] + m] = 1; const [t0, k] = ALT[a[1]], t = a[1] === 'boss' && cfg.bye !== 'koe' ? '前の職場の人に、お茶を出して教室を見てもらっていたら' : t0; if (a[2] === k || !EVENTS[a[1]] || (ONLY0.test(a[1]) && a[2] !== 0) || (a[1] === 'jisseki' && a[2] !== 2) || (a[1] === 'boss' && cfg.bye === 'zero')) continue; add('ev_' + a[1], `${kigen(m)}、${t}`, null, { map: b => b === a ? ['ev', a[1], k] : b }); }
  }
  for (const [k, t] of [['mendan', '開校の年に、「面談の勉強」をしていたら'], ['juken', '2年目までに、「中学受験の研究」をしていたら'], ['koko', '2年目までに、高校の範囲を学び直して、「高校生の部」を開いていたら']]) { if (!D.COURSE[k]) continue; const c = log.find(([, a]) => a[0] === 'crs' && a[1] === k), at = k === 'mendan' ? 4 : 10; if (!c || c[0] > at + 8) add('crs_' + k, t, null, { each: S => { if (S.m >= at && S.m < at + 12 && !S.own.u[k] && S.cash > D.COURSE[k].cost + 5e5 && S.own.hp > 40) act(S, ['crs', k], true); } }); }
  // 体力
  if (H.some(h => h.hp < 25)) add('rest', '体力が40を切るたびに、生徒集めを1つへらして、休みを取っていたら', null, { each: S => { if (S.own.hp < 40) { act(S, ['rest'], true); const k = Object.keys(S.pol.ms).filter(k => S.pol.ms[k].mode === 1 && D.MEAS[k].self > 1).sort((a, b) => D.MEAS[b].self - D.MEAS[a].self)[0]; if (k) act(S, ['ms', k, { mode: D.MEAS[k].staff && crew(S).length ? 2 : 0 }], true); } } });
  if (S0.over.why === 'body') { add('od', '自分が教えるコマをへらして、体を休めていたら', null, setAll('me', 1)); add('tel', '夜10時の電話に、出ないと決めていたら', null, setAll('tel', 0)); add('pro', '自分でやる生徒集めを、口コミと地図だけにしぼっていたら', null, { map: a => a[0] === 'ms' && a[2]?.mode === 1 && D.MEAS[a[1]].self > 2 && a[1] !== 'meo' ? ['ms', a[1], { mode: 0 }] : a }); }
  return L;
}
/* 1つずつ計算して、いちばん効いたものを出す。tick があれば、1回ごとに待つ（画面が止まらないように） */
function* work(S0, city, pref, max) {
  const { cfg, log } = S0, ended = S0.over.why === 'end', out = {}, L = plans(S0);
  for (const x of L) { let S; try { S = run(x.c ? { ...cfg, ...x.c } : cfg, city, pref, log, x.o || {}); } catch (e) { if (globalThis.WHATIF_STRICT) throw new Error(x.g + ' ' + x.t + ' ' + e.stack); continue; }
    const e = S.over.why === 'end', g = ended ? (e ? (S.cash - S0.cash) / 1e4 : -999) : (e ? 120 - S0.m + 40 + S.cash / 1e6 : S.m - S0.m); if (g > (ended ? 120 : 2) && (!out[x.g] || out[x.g].g < g)) out[x.g] = { t: x.t, g, end: e, m: S.m, why: S.over.why, cash: S.cash, ys: yearSales(S), n: S.st.length, gr: S.grad.length, x }; yield L.length; }
  const A = Object.values(out).sort((a, b) => b.g - a.g), r = A.slice(0, max); r.tried = L.length; r.better = A.length;
  // 効いたものを、ぜんぶ合わせていたら
  if (r.length > 1) { const xs = r.map(a => a.x), os = xs.map(x => x.o || {}), o = { init: S => os.forEach(o => o.init?.(S)), skip: (a, S) => os.some(o => o.skip?.(a, S)), map: (a, S) => os.reduce((b, o) => o.map ? o.map(b, S) : b, a), each: S => os.forEach(o => o.each?.(S)) }; try { const S = run({ ...cfg, ...Object.assign({}, ...xs.map(x => x.c || {})) }, city, pref, log, o); r.all = { end: S.over.why === 'end', m: S.m, why: S.over.why, cash: S.cash, ys: yearSales(S), n: r.length, st: S.st.length, gr: S.grad.length }; } catch (e) {} }
  r.forEach(a => delete a.x); return r;
}
export function whatif(S0, city, pref, max = 3) { const g = work(S0, city, pref, max); let v; while (!(v = g.next()).done); return v.value; }
export async function whatifA(S0, city, pref, tick, max = 3) { const g = work(S0, city, pref, max); let v, i = 0, t = performance.now(); while (!(v = g.next()).done) { i++; if (performance.now() - t > 24) { if (tick?.(i, v.value) === false) return null; await new Promise(r => setTimeout(r)); t = performance.now(); } } return v.value; }
