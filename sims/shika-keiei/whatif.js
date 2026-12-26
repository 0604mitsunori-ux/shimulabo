// 振り返り：同じ運のまま、判断を1つだけ変えて最初から計算し直し、いちばん効いたものを出す
import { newGame, act, step, yearSales, wageNow, R1000, words, trin, NMAX, LW } from './engine.js'; import { nameOf } from './namae.js'; import { townWord } from './namae-core.js';
import * as D from './data.js';
import { EVENTS } from './events.js';
const has = (log, id) => log.find(([, a]) => a[0] === 'ms' && a[1] === id && a[2]?.mode);
export function run(cfg, city, pref, log, o = {}) {
  const S = newGame(cfg, city, pref); let i = 0; o.init?.(S);
  while (!S.over) { while (i < log.length && log[i][0] <= S.m) { const a = log[i][1]; if (!o.skip || !o.skip(a, S)) act(S, o.map ? o.map(a, S) : a, true); i++; } o.each?.(S); step(S); }
  return S;
}
export const ym = m => { const y = Math.floor(m / 12), k = m % 12; return (y ? y + '年' : '') + (k || !y ? k + 'か月' : ''); };
export const kigen = m => m < 1 ? '開院の月' : ym(m) + '目';
/* もう一方の答えを選んでいたら（後で大きな差になる出来事だけ） */
const ALT = {
  salescall: ['営業の電話を断っていたら', -1], reviewbuy: ['口コミを買わなかったら', -1], gift: ['「口コミで500円引き」をやらなかったら', -1], media: ['48万円の雑誌の話を、断っていたら', -1], leasehp: ['7年契約のホームページを、断っていたら', -1],
  consul: ['150万円のコンサルを、断っていたら', -1], setsu: ['節税のマンションを、買わなかったら', -1], machine: ['機械のリースを、見送っていたら', -1], bunin: ['2つ目の医院を、出さなかったら', -1], bank: ['銀行の話を断っていたら', -1],
  rvseo: ['ライバルが検索の対策を始めた時、自分も始めていたら', 0], rvmap: ['ライバルの口コミがふえた時、うちもお願いを始めていたら', 0], rvai: ['AIにライバルの名前が出た時、医院のページを書き直していたら', 0], rvopen: ['となりに新しい医院ができる前に、いまの患者さんを大事にしていたら', 0], rvwage: ['衛生士に声がかかった時、同じ月給まで上げていたら', 0], rvclose: ['近くの医院が閉まる時、時間をのばして受け入れていたら', 0],
  star1: ['★1の口コミに、ていねいに返事を書いていたら', 0], raise: ['「お給料、上がりませんか」に、こたえていたら', 0], fight: ['消毒室のけんかの時、1人ずつ話を聞いていたら', 0], newbie: ['泣いていた新人に、つき合っていたら', 0], visitreq: ['介護施設からの電話を受けて、訪問診療を始めていたら', 0], shido: ['新規個別指導の前に、くわしい先生に見てもらっていたら', 0], back: ['腰をいためた時に、道具を買いかえていたら', 0], bank_: null,
};
export function whatif(S0, city, pref, max = 3) {
  const { cfg, log } = S0, L = [], w = D.WHO[cfg.who], ended = S0.over.why === 'end', base = { m: S0.m, cash: S0.cash }, once = (at, a) => S => { if (S.m === at) act(S, a, true); };
  const add = (g, t, c, o) => L.push({ g, t, c, o });
  // 開院の前に決めたこと
  if (cfg.loan < w.loan - 1e6) add('loan', 'はじめに、あと1,000万円多く借りていたら', { loan: Math.min(w.loan, cfg.loan + 1e7) });
  if (cfg.level > 0) add('level', `内装を1つ安いもの（${D.LEVELS[cfg.level - 1].n}）にして、お金を手元に残していたら`, { level: cfg.level - 1 });
  if (cfg.size !== 's' && cfg.loc !== 'road') add('size', '1つ小さい医院で始めていたら', { size: { x: 'l', l: 'm', m: 's' }[cfg.size] });
  if (cfg.naikan !== 'pro') add('naikan', '開院前の内覧会を、専門の会社にたのんでいたら', { naikan: 'pro' });
  for (const l in D.LOCS) if (l !== cfg.loc) add('loc', `「${D.LOCS[l].n}」で開いていたら`, { loc: l });
  // 医院の名前・トリニアス・学会の名簿（nv のある医院だけ）
  if (cfg.nv) {
    const N = nameOf(cfg.name, S0.mk), t = townWord(S0.mk.name), ok = x => [...x].length <= NMAX && x !== cfg.name && !nameOf(x, S0.mk).ng.length, hd = N.M.hard.length, to = (hd ? [`${t}歯科`, `${t}みんなの歯科`] : N.tr >= .85 ? [`${t}${cfg.name}`, `${cfg.name} ${t}院`] : [`${t}${N.core}歯科`, `${N.core || t}歯科`]).find(ok);
    if (to && (!N.pl || N.tr < .85 || hd) && !N.ad) add('name', `医院の名前を、${hd ? 'だれでも読める' : ''}「${to}」にしていたら`, { name: to });
    if (N.ad) { const c = N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join(''); if (c && ok(c)) add('name', `医院の名前から「${N.seg.filter(s => s[1] === 'a').map(s => s[0]).join('」「')}」を外して、「${c}」にしていたら`, { name: c }); }
    const q = log.find(([, a]) => a[0] === 'ms' && a[1] === 'meo' && a[2]?.v?.tr); if (!q || q[0] > 3) add('do_meo', q ? `${kigen(q[0])}にたのんだ「${D.TR.ms.meo.p}」を、開院の月からたのんでいたら` : `開院の月から、トリニアスの長澤さんに地図の対策をたのんでいたら`, null, { each: once(0, ['ms', 'meo', { mode: 3, v: trin('meo') }]), skip: a => a[0] === 'ms' && a[1] === 'meo' && !a[2]?.v?.tr });
    const K = Object.keys(LW), EX = ['exam1', 'exam2', 'meibo', 'meibo0', 'koshin'], keep = S => { for (const e of S.ev) if (!e.sel && EX.includes(e.id)) act(S, ['ev', e.id, 0], true); for (const k of K) if (S.cert[k]) act(S, ['li', k], true); };
    if (K.some(k => S0.cert[k] || log.some(([, a]) => a[0] === 'st' && a[1] === k && a[2]))) add('li', '資格をとったらすぐに、学会の名簿に、いまの医院の名前でのせてもらっていたら', null, { each: keep });
    else add('li', '歯周病の学会に1年目から入り、資格をとって、学会の名簿にのっていたら', null, { each: S => { if (S.m === 4) act(S, ['st', 'perio', 1], true); keep(S); } });
  }
  // やらなかった・始めるのがおそかった施策
  for (const [k, at] of [['review', 0], ['meo', 0], ['yoyaku', 0], ['line', 1], ['hagaki', 2], ['kenko', 3], ['sns', 2]]) { const h = has(log, k); if (h && h[0] <= at + 2) continue; add('do_' + k, `「${D.MEAS[k].n}」を${at ? at + 1 + 'か月目' : '開院の月'}から${k === 'yoyaku' ? '入れて' : '続けて'}いたら`, null, { each: S => { if (S.m === at) act(S, ['ms', k, { mode: 1 }], true); if (S.m === at + 6 && D.MEAS[k].staff && S.staff.length > 1 && S.pol.ms[k]?.mode === 1) act(S, ['ms', k, { mode: 2 }], true); }, skip: a => a[0] === 'ms' && a[1] === k && !a[2]?.mode }); }
  { const h = has(log, 'hp'); if (!h || h[0] > 2) add('do_hp', 'ホームページを、開院の月に作っていたら', null, { each: once(0, ['ms', 'hp', { mode: 1 }]), skip: a => a[0] === 'ms' && a[1] === 'hp' }); const s = has(log, 'seo'); if (!s || s[0] > 14) add('do_seo', `「${D.MEAS.seo.n}」を、半年目から続けていたら`, null, { each: S => { if (S.m === 2 && !S.lv.hp && !S.flags.hpNew) act(S, ['ms', 'hp', { mode: 1 }], true); if (S.m >= 6 && S.lv.hp && !S.pol.ms.seo?.mode && S.own.hp > 45) act(S, ['ms', 'seo', { mode: 1 }], true); } }); const a = has(log, 'llmo'); if (!a || a[0] > 26) add('do_llmo', `「${D.MEAS.llmo.n}」を、2年目から続けていたら`, null, { each: S => { if (S.m >= 12 && S.lv.hp && !S.pol.ms.llmo?.mode && S.own.hp > 45) act(S, ['ms', 'llmo', { mode: 1 }], true); } }); }
  // 人
  const dh1 = S0.hist.findIndex(h => h.dhN > 0), noDh = S0.hist.filter(h => !h.dhN).length;
  if (dh1 < 0 || dh1 > 5 || noDh > 10) add('dh', '衛生士の求人を、月給2万円高くして出しつづけていたら', null, { each: S => { const n = S.staff.filter(s => s.role === 'dh').length; if (!n) { if (S.pol.hire.dh !== 'site') act(S, ['hire', 'dh', 'site'], true); act(S, ['offer', 'dh', R1000(wageNow(S, 'dh') + 20000)], true); const c = S.cand.find(c => c.role === 'dh'); if (c) act(S, ['take', c.id, 0], true); } } });
  if (dh1 < 0 || dh1 > 5) add('dh', '衛生士を、人材紹介で急いで見つけていたら', null, { each: S => { if (S.m < 24 && !S.staff.some(s => s.role === 'dh')) { if (S.pol.hire.dh !== 'agent') act(S, ['hire', 'dh', 'agent'], true); const c = S.cand.find(c => c.role === 'dh'); if (c) act(S, ['take', c.id, 10000], true); } } });
  if (S0.hist.filter(h => h.reLost > 20).length > 6) add('dh2', '定期検診の人がことわられ始めた時、2人目の衛生士をさがしていたら', null, { each: S => { const l = S.last; if (l && l.reLost > 15 && S.staff.filter(s => s.role === 'dh').length < Math.max(1, S.shop.chairs - 1)) { if (S.pol.hire.dh === 'off') act(S, ['hire', 'dh', 'site'], true); const c = S.cand.find(c => c.role === 'dh'); if (c) act(S, ['take', c.id, 10000], true); } } });
  const quit = S0.hist.reduce((a, h) => a + h.gone.length, 0); if (quit >= 3 && !log.some(([, a]) => a[0] === 'pol' && a[1] === 'meet' && a[2])) add('meet', '毎月、スタッフ1人ずつと話す時間を作っていたら', null, { init: S => act(S, ['pol', 'meet', 1], true) });
  if (S0.hist.some(h => h.load < .5 && h.staff >= 3 && h.m < 18)) add('late', '人を雇うのを、半年おそくしていたら', null, { skip: (b, S) => b[0] === 'take' && S.m < 6 });
  // たのんだ業者・買ったもの・研修
  const seen = {}; for (const [m, a] of log) {
    if (a[0] === 'ms' && a[2]?.mode === 3 && !a[2].v?.tr && !seen[a[1] + a[2].v?.name]) { seen[a[1] + a[2].v?.name] = 1; const id = a[1], nm = a[2].v?.name || '業者', M = D.MEAS[id]; add('v_' + id, `${kigen(m)}に、「${M.n}」を${nm}にたのまず、自分でやっていたら`, null, { skip: b => b === a, each: S => { if (S.m === m && !M.ad) act(S, ['ms', id, { mode: 1 }], true); } }); }
    if (a[0] === 'ms' && a[2]?.mode && D.MEAS[a[1]].ad && !seen['ad' + a[1]]) { seen['ad' + a[1]] = 1; add('ad_' + a[1], `「${D.MEAS[a[1]].n}」にお金を使わなかったら`, null, { skip: b => b[0] === 'ms' && b[1] === a[1] }); }
    if (a[0] === 'ms' && a[2]?.mode && D.MEAS[a[1]].plans && !seen['pl' + a[1]]) { seen['pl' + a[1]] = 1; add('pl_' + a[1], `「${D.MEAS[a[1]].n}」を使わなかったら`, null, { skip: b => b[0] === 'ms' && b[1] === a[1] }); }
    if (a[0] === 'eq' && (D.EQUIP[a[1]].cost >= 1e6 || a[1] === 'renew') && !seen['e' + a[1]]) { seen['e' + a[1]] = 1; add('eq_' + a[1], `${kigen(m)}に「${D.EQUIP[a[1]].n}」を${a[2] === 'lease' ? 'リースで入れず' : '買わず'}、お金を残していたら`, null, { skip: b => b[0] === 'eq' && b[1] === a[1] }); }
    if (a[0] === 'crs' && D.COURSE[a[1]].cost >= 4e5 && !seen['c' + a[1]]) { seen['c' + a[1]] = 1; add('crs_' + a[1], `「${D.COURSE[a[1]].n}」を受けていなかったら`, null, { skip: b => b[0] === 'crs' && b[1] === a[1] }); }
    if (a[0] === 'loan' && a[1] === 'biz' && !seen.biz) { seen.biz = 1; add('biz', '年14.8%のビジネスローンを、借りなかったら', null, { skip: b => b[0] === 'loan' && b[1] === 'biz' }); }
    if (a[0] === 'ev' && ALT[a[1]] && !seen['v' + a[1] + m]) { seen['v' + a[1] + m] = 1; const [t, k] = ALT[a[1]], bad = k < 0; if (bad ? a[2] !== 0 : a[2] === 0) continue; add('ev_' + a[1], `${kigen(m)}、${t}`, null, { map: b => b === a ? ['ev', a[1], bad ? 9 : 0] : b }); }
  }
  // 値段・時間・すすめ方・言葉
  const setAll = (k, v) => ({ init: S => { S.pol[k] = v; }, skip: a => a[0] === 'pol' && a[1] === k });
  if (S0.pol.pace !== 'care') add('pace', '1人45分かけて、ていねいに診ていたら', null, setAll('pace', 'care')); if (S0.pol.pace !== 'quick') add('pace', '1人20分にして、多くの人を診ていたら', null, setAll('pace', 'quick'));
  if (S0.pol.hours !== 'eve') add('hours', '夜8時まで開けていたら', null, setAll('hours', 'eve')); else add('hours', '夜の診療をやめて、18時で閉めていたら', null, setAll('hours', 'std'));
  if (S0.pol.jihi === 'push') add('jihi', '自費を強くすすめず、比べて説明するだけにしていたら', null, setAll('jihi', 'show')); if (S0.pol.jihi === 'ask') add('jihi', '自費の治療も、比べて説明していたら', null, setAll('jihi', 'show'));
  add('price', '自費の値段を1割下げていたら', null, { init: S => { S.pol.price = Math.round(S.pol.price * 9) / 10; }, map: a => a[0] === 'pol' && a[1] === 'price' ? ['pol', 'price', Math.round(a[2] * 9) / 10] : a }); add('price', '自費の値段を1割上げていたら', null, { init: S => { S.pol.price = Math.round(S.pol.price * 11) / 10; }, map: a => a[0] === 'pol' && a[1] === 'price' ? ['pol', 'price', Math.round(a[2] * 11) / 10] : a });
  if (!log.some(([, a]) => a[0] === 'words')) for (const k of ['kids', 'clean', 'rec']) add('words', `ねらう言葉を「${D.WORDS[k].n.replace('{街}', S0.mk.short)}」に変えていたら`, null, { init: S => { S.pol.words = ['near', 'city', k]; } });
  if (S0.hist.some(h => h.hp < 25)) add('rest', '体力が40を切るたびに、集客を1つ休んで、休みを取っていたら', null, { each: S => { if (S.own.hp < 40) { act(S, ['rest'], true); const k = Object.keys(S.pol.ms).filter(k => S.pol.ms[k].mode === 1 && D.MEAS[k].self > 2).sort((a, b) => D.MEAS[b].self - D.MEAS[a].self)[0]; if (k) act(S, ['ms', k, { mode: D.MEAS[k].staff && S.staff.length > 1 ? 2 : 0 }], true); } } });
  if (S0.over.why === 'body') { add('od', '診療を週4日にして、体を休めていたら', null, setAll('od', 4)); add('pro', '自分でやる集客を、1つにしぼっていたら', null, { map: a => a[0] === 'ms' && a[2]?.mode === 1 && D.MEAS[a[1]].self > 2 && a[1] !== 'meo' ? ['ms', a[1], { mode: 0 }] : a }); }
  const out = {}; for (const x of L) { let S; try { S = run(x.c ? { ...cfg, ...x.c } : cfg, city, pref, log, x.o || {}); } catch (e) { continue; }
    const e = S.over.why === 'end', g = ended ? (e ? (S.cash - base.cash) / 1e4 : -999) : (e ? 120 - base.m + 40 + S.cash / 2e6 : S.m - base.m); if (g > (ended ? 200 : 2) && (!out[x.g] || out[x.g].g < g)) out[x.g] = { t: x.t, g, end: e, m: S.m, why: S.over.why, cash: S.cash, ys: yearSales(S), x }; }
  const A = Object.values(out).sort((a, b) => b.g - a.g); A.tried = L.length; const r = A.slice(0, max); r.tried = L.length; r.better = A.length;
  // 効いたものを、ぜんぶ合わせていたら
  if (r.length > 1) { const xs = r.map(a => a.x), os = xs.map(x => x.o || {}), o = { init: S => os.forEach(o => o.init?.(S)), skip: (a, S) => os.some(o => o.skip?.(a, S)), map: (a, S) => os.reduce((b, o) => o.map ? o.map(b, S) : b, a), each: S => os.forEach(o => o.each?.(S)) }; try { const S = run({ ...cfg, ...Object.assign({}, ...xs.map(x => x.c || {})) }, city, pref, log, o); r.all = { end: S.over.why === 'end', m: S.m, why: S.over.why, cash: S.cash, ys: yearSales(S), n: r.length }; } catch (e) {} }
  r.forEach(a => delete a.x); return r;
}
