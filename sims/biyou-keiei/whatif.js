// 振り返り：同じ運のまま、判断を1つだけ変えて最初から計算し直し、いちばん効いたものを出す
import { newGame, act, step, yearSales, wageNow, R1000, trin, NMAX, MATE, crew, topOf, isTr } from './engine.js';
import { nameOf } from './namae.js'; import { townWord } from './namae-core.js';
import * as D from './data.js'; import { EVENTS } from './events.js';
const has = (log, id) => log.find(([, a]) => a[0] === 'ms' && a[1] === id && a[2]?.mode);
export function run(cfg, city, pref, log, o = {}) {
  const S = newGame(cfg, city, pref); let i = 0; o.init?.(S);
  while (!S.over) { while (i < log.length && log[i][0] <= S.m) { const a = log[i][1]; if (!o.skip || !o.skip(a, S)) act(S, o.map ? o.map(a, S) : a, true); i++; } o.each?.(S); step(S); }
  return S;
}
export const ym = m => { const y = Math.floor(m / 12), k = m % 12; return (y ? y + '年' : '') + (k || !y ? k + 'か月' : ''); };
export const kigen = m => m < 1 ? '開店の月' : ym(m) + '目';
/* もう一方の答えを選んでいたら：[文, よい答えの番号]。-1 は「0番（のってしまった）をやめていたら」 */
const ALT = {
  salescall: ['営業の電話を断っていたら', 2], reviewbuy: ['口コミを買わなかったら', 1], gift: ['「★5を書いたら10％引き」をやらなかったら', 1], leasehp: ['5年契約のホームページを、断っていたら', 1], consul: ['店販のコンサルを、断っていたら', 1], gyomu: ['全員を業務委託に、しなかったら', 1], machine: ['髪の機械のリースを、見送っていたら', 1], dealer: ['薬のまとめ買いを、しなかったら', 1], branch: ['2つ目の店を、出さなかったら', 1], bank: ['銀行の500万円を、借りなかったら', 1],
  dokuritsu: ['「オーナー、お話があります」に、「おめでとう」と答えていたら', 0], nuki: ['「ほかの店に、さそわれました」と言われた時、「この店で何がしたい？」と聞いていたら', 1], raise: ['「お給料、上がりませんか」に、こたえていたら', 0], fight: ['お客さんの取り合いの時、順番の表を作っていたら', 0], preg: ['「赤ちゃんが、できました」に、「席は、空けておくよ」と答えていたら', 0], teare: ['アシスタントの手が荒れた時、手袋と薬を買っていたら', 0], idea: ['「やってみたいことが、あるんです」に、「やってみよう」と答えていたら', 0], debut: ['アシスタントの卒業を、待たせなかったら', 0],
  boss: ['前の店のオーナーから手紙が来た時、弁護士に相談していたら', 0], star1: ['★1の口コミに、ていねいに返事を書いていたら', 0], fakeout: ['口コミが消えた時、正直にあやまっていたら', 0], chigau: ['「写真とちがう」と言われた時、ただで直していたら', 0], kabure: ['カラーでかぶれた人に、すぐ会いに行っていたら', 0], senen: ['「1回だけ、行っちゃった」のあと、前髪カットを始めていたら', 1], buzz: ['動画がはねた時、新しい人を月20人までにしていたら', 0], shizuka: ['「静かな席」を作っていたら', 0], otoko: ['看板に「男の人も、どうぞ」と書き足していたら', 1],
  rvcut: ['10分カットの店ができた時、値段を下げずにいたら', 0], rvopen: ['となりに新しい店ができる前に、いまのお客さんを大事にしていたら', 0], rvclose: ['近くの店が閉まる時、すぐに会いに行っていたら', 0], rvhalf: ['ライバルの「半額」に、2回目のおまけで答えていたら', 1], rvyoy: ['予約サイトの一覧で抜かれた時、すぐに手を打っていたら', 0], rvwage: ['美容師の引きぬきが始まった時、先に全員と話していたら', 0], teken: ['手がしびれた時、1週間休んでいたら', 0], yu: ['お湯が出なくなった時、すぐに直していたら', 1], leak: ['水もれを、根もとから直していたら', 0], obaa: ['「もう、来られないかも」と言った人の家へ、切りに行っていたら', 0], yakuzai: ['薬が値上がりした時、1人ぶんずつはかっていたら', 1],
};
/* 変えてみる判断の一覧 */
function plans(S0) {
  const { cfg, log } = S0, L = [], w = D.WHO[cfg.who], solo = D.LOCS[cfg.loc].solo, H = S0.hist, once = (at, a) => S => { if (S.m === at) act(S, a, true); };
  const add = (g, t, c, o) => L.push({ g, t, c, o }), did = (k, v) => log.some(([, a]) => a[0] === 'pol' && a[1] === k && (v === undefined || a[2] === v));
  // 開店の前に決めたこと
  if (cfg.loan < w.lmax - 1e6) add('loan', `はじめに、あと${cfg.loan + 3e6 <= w.lmax ? 300 : Math.round((w.lmax - cfg.loan) / 1e4)}万円多く借りていたら`, { loan: Math.min(w.lmax, cfg.loan + 3e6) });
  if (cfg.level > 0) add('level', `内装を1つ安いもの（${D.LEVELS[cfg.level - 1].n}）にして、お金を手元に残していたら`, { level: cfg.level - 1 });
  if (cfg.size !== 'one' && !solo) add('size', '1つ小さい店で始めていたら', { size: { x: 'l', l: 'm', m: 's', s: 'one' }[cfg.size] });
  if (cfg.mate !== 'none') add('mate', 'はじめの何か月かを、1人でやっていたら', { mate: 'none' }); else if (!solo && cfg.size !== 'one') add('mate', 'はじめから、アシスタントと2人でやっていたら', { mate: 'as' });
  if (cfg.bye !== 'suji') add('bye', '前の店を、半年前に話して、引きついでからやめていたら', { bye: 'suji' });
  // 自宅は、場所だけでなく広さも人も変わる（1つだけ、にならない）ので、はじめから椅子1つで1人の時だけくらべる
  for (const l in D.LOCS) if (l !== cfg.loc && (!D.LOCS[l].solo || (cfg.size === 'one' && cfg.mate === 'none'))) add('loc', `「${D.LOCS[l].n}」で開いていたら`, { loc: l });
  // 店の名前・トリニアス（nv のある店だけ）
  if (cfg.nv) {
    const N = nameOf(cfg.name, S0.mk), t = townWord(S0.mk.name), ok = x => [...x].length <= NMAX && x !== cfg.name && !nameOf(x, S0.mk).ng.length, hd = N.M.hard.length, core = !hd && N.core && [...N.core].length <= 7 ? N.core : '', to = [`${t}の美容室 ${core || 'またあした'}`, `美容室${core || 'またあした'} ${t}店`, `${t}美容室`].find(ok);
    if (to && (!N.pl || N.tr < .85 || hd) && !N.ad) add('name', `店の名前を、${hd ? 'だれでも読める' : ''}「${to}」にしていたら`, { name: to });
    if (N.ad) { const c = N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join('').trim(); if (c && ok(c)) add('name', `店の名前から「${N.seg.filter(s => s[1] === 'a').map(s => s[0]).join('」「')}」を外して、「${c}」にしていたら`, { name: c }); }
    const q = log.find(([, a]) => a[0] === 'ms' && a[1] === 'meo' && a[2]?.v?.tr); if (!q || q[0] > 3) add('do_meo', q ? `${kigen(q[0])}にたのんだ「${D.TR.ms.meo.p}」を、開店の月からたのんでいたら` : '開店の月から、トリニアスの長澤さんに地図の対策をたのんでいたら', null, { each: once(0, ['ms', 'meo', { mode: 3, v: trin('meo') }]), skip: a => a[0] === 'ms' && a[1] === 'meo' && !a[2]?.v?.tr });
  }
  // やらなかった・始めるのがおそかった集客
  for (const [k, at] of [['review', 0], ['meo', 0], ['line', 2], ['hagaki', 3], ['shokai', 1], ['sns', 3], ['kaigo', 4]]) { const h = has(log, k); if (h && h[0] <= at + 2) continue; add('do_' + k, `「${D.MEAS[k].n}」を${at ? at + 1 + 'か月目' : '開店の月'}から続けていたら`, null, { each: S => { if (S.m === at) act(S, ['ms', k, { mode: 1 }], true); if (S.m === at + 6 && D.MEAS[k].staff && crew(S).length > 1 && S.pol.ms[k]?.mode === 1) act(S, ['ms', k, { mode: 2 }], true); }, skip: a => a[0] === 'ms' && a[1] === k && !a[2]?.mode }); }
  { const h = has(log, 'hp'); if (!h || h[0] > 2) add('do_hp', 'ホームページを、開店の月に作っていたら', null, { each: once(0, ['ms', 'hp', { mode: 1 }]), skip: a => a[0] === 'ms' && a[1] === 'hp' }); const a = has(log, 'llmo'); if (!a || a[0] > 26) add('do_llmo', `「${D.MEAS.llmo.n}」を、2年目から続けていたら`, null, { each: S => { if (S.m === 8 && !S.lv.hp && !S.flags.hpNew) act(S, ['ms', 'hp', { mode: 1 }], true); if (S.m >= 12 && S.lv.hp && !S.pol.ms.llmo?.mode && S.own.hp > 45) act(S, ['ms', 'llmo', { mode: 1 }], true); } }); }
  // 予約サイトと割引
  const setAll = (k, v) => ({ init: S => { S.pol[k] = v; }, skip: a => a[0] === 'pol' && a[1] === k }), yAvg = H.reduce((a, h) => a + (h.line.find(l => l[0] === 'yoy')?.[2] || 0), 0) / Math.max(1, H.length);
  if (yAvg < 18000) add('yoy', `予約サイトに、はじめから「${D.YOYAKU[2].n}」でのせていたら`, null, setAll('yoy', 2)); if (yAvg > 60000) add('yoy', `予約サイトを、「${D.YOYAKU[1].n}」におさえていたら`, null, setAll('yoy', 1));
  if (H.filter(h => h.dis < .93).length > H.length * .3) add('cp', 'はじめての人への割引を、やめていたら', null, setAll('cp', 0));
  if (!did('next', 1)) add('next', 'お会計の時に、毎回「次の予約」を取っていたら', null, { init: S => { S.pol.next = 1; } });
  if (!did('karte', 1)) add('karte', 'お客さんのカルテを、みんなで見ていたら', null, { init: S => { S.pol.karte = 1; } });
  // 人
  const quit = H.reduce((a, h) => a + h.gone.length, 0) + S0.deshi.length;
  if (quit >= 2 && !did('meet', 1)) add('meet', '毎月、スタッフ1人ずつと話す時間を作っていたら', null, { init: S => { S.pol.meet = 1; } });
  if (quit >= 2 && H.length > 30) add('rate', '指名の歩合を、はじめから20％にしていたら', null, setAll('rate', .2));
  if (S0.deshi.length || H.some(h => h.gone.some(g => g.role === 'st'))) { add('duo', '1人のお客さんを、2人で担当する決まりにしていたら', null, { init: S => { S.pol.duo = 1; } }); add('assign', '新しいお客さんを、若い人にもまわしていたら', null, setAll('assign', 'young')); add('boss', '人気の美容師に、早めに店長になってもらっていたら', null, { each: S => { const t = topOf(S); if (t && t.ind > 45 && !t.boss) act(S, ['boss', t.id], true); } }); }
  if (H.some(h => h.asN) && !did('prac', 'day')) add('prac', 'アシスタントの練習を、昼の時間に入れていたら', null, setAll('prac', 'day'));
  const as1 = H.findIndex(h => h.asN > 0); if (!solo && cfg.mate === 'none' && (as1 < 0 || as1 > 14) && H.some(h => h.load > .85)) add('as', '予約がうまり始めた時に、アシスタントをさがしていたら', null, { each: S => { const l = S.last; if (!l || crew(S, 'as').length || S.cash < 8e5) return; if (l.load > .8 && S.pol.hire.as === 'off') { act(S, ['hire', 'as', 'site'], true); act(S, ['offer', 'as', R1000(wageNow(S, 'as') * 1.04)], true); } const c = S.cand.find(c => c.role === 'as'); if (c) { act(S, ['take', c.id, 5000], true); if (S.staff.some(s => s.role === 'as')) act(S, ['hire', 'as', 'off'], true); } } });
  if (H.some(h => h.load < .5 && h.stN + h.asN >= 2 && h.m < 24)) add('late', '人を雇うのを、半年おそくしていたら', null, { skip: (b, S) => b[0] === 'take' && S.m < 8 });
  // たのんだ業者・買ったもの・講習
  const seen = {}; for (const [m, a] of log) {
    if (a[0] === 'ms' && a[2]?.mode === 3 && !a[2].v?.tr && !seen[a[1] + a[2].v?.name]) { seen[a[1] + a[2].v?.name] = 1; const id = a[1], nm = a[2].v?.name || '業者', M = D.MEAS[id]; add('v_' + id, `${kigen(m)}に、「${M.n}」を${nm}にたのまず、自分でやっていたら`, null, { skip: b => b === a, each: S => { if (S.m === m && !M.ad) act(S, ['ms', id, { mode: 1 }], true); } }); }
    if (a[0] === 'ms' && a[2]?.mode && (D.MEAS[a[1]].ad || D.MEAS[a[1]].plans) && !seen['ad' + a[1]]) { seen['ad' + a[1]] = 1; add('ad_' + a[1], `「${D.MEAS[a[1]].n}」にお金を使わなかったら`, null, { skip: b => b[0] === 'ms' && b[1] === a[1] }); }
    if (a[0] === 'eq' && ((D.EQUIP[a[1]].cost || 0) >= 3e5 || a[1] === 'renew') && !seen['e' + a[1]]) { seen['e' + a[1]] = 1; add('eq_' + a[1], `${kigen(m)}の「${D.EQUIP[a[1]].n}」を${a[2] === 'lease' ? 'リースで入れず' : 'やめて'}、お金を残していたら`, null, { skip: b => b[0] === 'eq' && b[1] === a[1] }); }
    if (a[0] === 'loan' && a[1] === 'biz' && !seen.biz) { seen.biz = 1; add('biz', '年14.8％のビジネスローンを、借りなかったら', null, { skip: b => b[0] === 'loan' && b[1] === 'biz' }); }
    if (a[0] === 'ev' && ALT[a[1]] && !seen['v' + a[1] + m]) { seen['v' + a[1] + m] = 1; const [t0, k] = ALT[a[1]], t = a[1] === 'boss' ? { suji: '前の店のオーナーの髪を、その場で切らせてもらっていたら', dama: '前の店のオーナーの留守番電話に、かけ直していたら' }[cfg.bye] || t0 : t0; if (a[2] === k || !EVENTS[a[1]]) continue; if (/^(salescall|bank|branch|machine|dealer|consul|leasehp|gyomu|reviewbuy|gift)$/.test(a[1]) && a[2] !== 0) continue; add('ev_' + a[1], `${kigen(m)}、${t}`, null, { map: b => b === a ? ['ev', a[1], k] : b }); }
  }
  for (const [k, t] of [['chem', '開店の年に、「髪と薬の勉強」をして、髪質改善を始めていたら'], ['iro', '2年目までに、「白髪ぼかし」の講習を受けていたら'], ['kyo', '2年目までに、「縮毛矯正」の講習を受けていたら']]) { const c = log.find(([, a]) => a[0] === 'crs' && a[1] === k), at = k === 'chem' ? 5 : 10; if (!c || c[0] > at + 8) add('crs_' + k, t, null, { each: S => { if (S.m >= at && S.m < at + 12 && !S.own.u[k] && S.cash > D.COURSE[k].cost + 5e5 && S.own.hp > 40) act(S, ['crs', k], true); } }); }
  // 値段・時間・すすめ方
  const pr = k => ({ init: S => { S.pol.cut = Math.round(S.pol.cut * k / 100) * 100; }, map: a => a[0] === 'pol' && a[1] === 'cut' ? ['pol', 'cut', Math.round(a[2] * k / 100) * 100] : a }), P1 = S0.pol;
  add('price', 'カットの値段を1割下げていたら', null, pr(.9)); add('price', 'カットの値段を1割上げていたら', null, pr(1.1)); add('price', 'カットの値段を2割上げていたら', null, pr(1.2));
  if (P1.style !== 'man') add('style', '1人のお客さんに、最後まで1人でついていたら', null, setAll('style', 'man')); if (P1.style !== 'multi') add('style', '2人、3人を同時に進めて、多くの人を切っていたら', null, setAll('style', 'multi'));
  if (P1.hours !== 'eve') add('hours', '夜9時まで開けていたら', null, setAll('hours', 'eve')); else add('hours', '夜の営業をやめて、18時で閉めていたら', null, setAll('hours', 'std'));
  if (H.some(h => h.hp < 25)) add('rest', '体力が40を切るたびに、集客を1つ休んで、休みを取っていたら', null, { each: S => { if (S.own.hp < 40) { act(S, ['rest'], true); const k = Object.keys(S.pol.ms).filter(k => S.pol.ms[k].mode === 1 && D.MEAS[k].self > 1).sort((a, b) => D.MEAS[b].self - D.MEAS[a].self)[0]; if (k) act(S, ['ms', k, { mode: D.MEAS[k].staff && crew(S).length ? 2 : 0 }], true); } } });
  if (S0.over.why === 'body') { add('od', '自分が切るのを週5日にして、体を休めていたら', null, setAll('od', 5)); add('pro', '自分でやる集客を、口コミと地図だけにしぼっていたら', null, { map: a => a[0] === 'ms' && a[2]?.mode === 1 && D.MEAS[a[1]].self > 2 && a[1] !== 'meo' ? ['ms', a[1], { mode: 0 }] : a }); }
  return L;
}
/* 1つずつ計算して、いちばん効いたものを出す。tick があれば、1回ごとに待つ（画面が止まらないように） */
function* work(S0, city, pref, max) {
  const { cfg, log } = S0, ended = S0.over.why === 'end', out = {}, L = plans(S0);
  for (const x of L) { let S; try { S = run(x.c ? { ...cfg, ...x.c } : cfg, city, pref, log, x.o || {}); } catch (e) { if (globalThis.WHATIF_STRICT) throw new Error(x.g + ' ' + x.t + ' ' + e.stack); continue; }
    const e = S.over.why === 'end', g = ended ? (e ? (S.cash - S0.cash) / 1e4 : -999) : (e ? 120 - S0.m + 40 + S.cash / 1e6 : S.m - S0.m); if (g > (ended ? 120 : 2) && (!out[x.g] || out[x.g].g < g)) out[x.g] = { t: x.t, g, end: e, m: S.m, why: S.over.why, cash: S.cash, ys: yearSales(S), x }; yield L.length; }
  const A = Object.values(out).sort((a, b) => b.g - a.g), r = A.slice(0, max); r.tried = L.length; r.better = A.length;
  // 効いたものを、ぜんぶ合わせていたら
  if (r.length > 1) { const xs = r.map(a => a.x), os = xs.map(x => x.o || {}), o = { init: S => os.forEach(o => o.init?.(S)), skip: (a, S) => os.some(o => o.skip?.(a, S)), map: (a, S) => os.reduce((b, o) => o.map ? o.map(b, S) : b, a), each: S => os.forEach(o => o.each?.(S)) }; try { const S = run({ ...cfg, ...Object.assign({}, ...xs.map(x => x.c || {})) }, city, pref, log, o); r.all = { end: S.over.why === 'end', m: S.m, why: S.over.why, cash: S.cash, ys: yearSales(S), n: r.length }; } catch (e) {} }
  r.forEach(a => delete a.x); return r;
}
export function whatif(S0, city, pref, max = 3) { const g = work(S0, city, pref, max); let v; while (!(v = g.next()).done); return v.value; }
export async function whatifA(S0, city, pref, tick, max = 3) { const g = work(S0, city, pref, max); let v, i = 0, t = performance.now(); while (!(v = g.next()).done) { i++; if (performance.now() - t > 24) { if (tick?.(i, v.value) === false) return null; await new Promise(r => setTimeout(r)); t = performance.now(); } } return v.value; }
