// 振り返り：同じ運のまま、判断を1つだけ変えて最初から計算し直し、いちばん効いたものを出す
import { newGame, act, step, yearSales, trin, NMAX } from './engine.js'; import * as D from './data.js'; import { EVENTS } from './events.js'; import { nameOf } from './namae.js'; import { townWord } from './namae-core.js';
const has = (log, id) => log.find(([, a]) => a[0] === 'ms' && a[1] === id && a[2]?.mode);
function run(cfg, city, pref, log, o = {}) {
  const S = newGame(cfg, city, pref); let i = 0; o.init?.(S);
  while (!S.over) { while (i < log.length && log[i][0] <= S.m) { const a = log[i][1]; if (!o.skip || !o.skip(a, S)) act(S, o.map ? o.map(a, S) : a, true); i++; } o.each?.(S); step(S); }
  return S;
}
export const ym = m => { const y = Math.floor(m / 12), k = m % 12; return (y ? y + '年' : '') + (k || !y ? k + 'か月' : ''); };
export function whatif(S0, city, pref) {
  const { cfg, log } = S0, L = [], w = D.WHO[cfg.who], base = { m: S0.m, end: S0.over.why === 'end', cash: S0.cash, ys: yearSales(S0) }, once = (at, a) => S => { if (S.m === at) act(S, a, true); };
  const add = (g, t, c, o, l = log) => L.push({ g, t, c, o, l });
  // はじめに選んだこと
  if (cfg.loan < w.loan - 1e6) add('loan', 'はじめに、あと300万円多く借りていたら', { loan: Math.min(w.loan, cfg.loan + 3e6) });
  if (cfg.level > 0) add('level', `内装を1つ安いもの（${D.LEVELS[cfg.level - 1].n}）にして、お金を手元に残していたら`, { level: cfg.level - 1 });
  if (cfg.size !== 's' && cfg.loc !== 'road') add('size', '1つ小さい店で始めていたら', { size: { x: 'l', l: 'm', m: 's' }[cfg.size] });
  // 店の名前・トリニアス（nv のある店だけ）
  if (cfg.nv) {
    const N = nameOf(cfg.name, S0.mk, cfg.menu), t = townWord(S0.mk.name), rm = '(?:ラーメン|らーめん|らぁめん)', cand = N.tr ? [cfg.name.replace(new RegExp('^' + rm), m => t + m), `${t}らーめん ${N.core}`, `${cfg.name} ${t}店`] : [`${t}らーめん ${N.core}`, `らーめん ${N.core}`], to = cand.map(x => x.trim()).find(x => [...x].length <= NMAX && x !== cfg.name);
    if (to && (!N.pl || !N.tr) && !N.ad) add('name', `店の名前を「${to}」にしていたら`, { name: to });
    if (N.ad) { const c = N.seg.filter(s => s[1] !== 'a').map(s => s[0]).join(' ').trim(); if (c) add('name', `店の名前から「${N.seg.filter(s => s[1] === 'a').map(s => s[0]).join('」「')}」を外して、「${c}」にしていたら`, { name: c }); }
    if (!log.some(([, a]) => a[0] === 'ms' && a[1] === 'meo' && a[2]?.v?.tr)) add('do_meo', '開店の月から、トリニアスの長澤さんに地図の対策をたのんでいたら', null, { each: S => { if (S.m === 0) act(S, ['ms', 'meo', { mode: 3, v: trin('meo') }], true); }, skip: a => a[0] === 'ms' && a[1] === 'meo' });
  }
  // やらなかった・始めるのがおそかった施策
  for (const [k, at] of [['review', 0], ['meo', 0], ['line', 1], ['dev', 1], ['stamp', 0], ['sns', 1], ['portal', 0]]) { const h = has(log, k); if (h && h[0] <= at + 2) continue; add('do_' + k, `「${D.MEAS[k].n}」を${at ? at + 1 + 'か月目' : '開店の月'}から${k === 'portal' ? '使って' : '自分で続けて'}いたら`, null, { each: once(at, ['ms', k, { mode: 1, plan: 1 }]), skip: a => a[0] === 'ms' && a[1] === k && !a[2]?.mode }); }
  // たのんだ業者・買ったもの
  const seen = {}; for (const [m, a] of log) {
    if (a[0] === 'ms' && a[2]?.mode === 3 && !seen[a[1] + a[2].v?.name]) { seen[a[1] + a[2].v?.name] = 1; const id = a[1], nw = a[2].v?.name || '業者'; if (a[2].v?.tr) { if (m < S0.m - 14) add('v_' + id, `${ym(m)}目に始めた「${a[2].v.name.replace(/^.+（|）$/g, '')}」を、1年あとから始めていたら`, null, { skip: b => b === a, each: S => { if (S.m === m + 12) act(S, a, true); } }); continue; } add('v_' + id, `${ym(m)}目に、「${D.MEAS[id].n}」を${nw}にたのまず、自分でやっていたら`, null, { skip: b => b === a, each: S => { if (S.m === m && !D.MEAS[id].ad && !D.MEAS[id].once && id !== 'dev') act(S, ['ms', id, { mode: 1 }], true); } }); }
    if (a[0] === 'ms' && a[2]?.mode && D.MEAS[a[1]].ad && !seen['ad' + a[1]]) { seen['ad' + a[1]] = 1; add('ad_' + a[1], `「${D.MEAS[a[1]].n}」にお金を使わなかったら`, null, { skip: b => b[0] === 'ms' && b[1] === a[1] }); }
    if (a[0] === 'eq' && D.EQUIP[a[1]].cost >= 4e5) add('eq_' + a[1], `${ym(m)}目に「${D.EQUIP[a[1]].n}」を買わず、お金を残していたら`, null, { skip: b => b === a });
    if (a[0] === 'take' && !seen.take) { seen.take = 1; add('take', `最初の1人を雇うのを、半年おそくしていたら`, null, { skip: (b, S) => b[0] === 'take' && S.m < m + 6 }); }
    if (a[0] === 'ev' && ['salescall', 'lease', 'coupon', 'fake', 'star1', 'rival'].includes(a[1]) && !(a[1] === 'salescall' && a[2])) { const alt = { salescall: 1, lease: 1, coupon: 1, fake: 1, star1: 0, rival: 0 }[a[1]]; if (a[2] !== alt) add('ev_' + a[1], { salescall: `${ym(m)}目の営業の電話を、断っていたら`, lease: '5年契約のホームページを、断っていたら', coupon: '半額クーポンを、断っていたら', fake: '口コミを買わなかったら', star1: '★1の口コミに、ていねいに返事を書いていたら', rival: '大手チェーンができたとき、味で勝負していたら' }[a[1]], null, { map: b => b === a ? ['ev', a[1], alt] : b }); }
  }
  // 値段・休み・人手
  add('price', '値段を1割下げていたら', null, { init: S => { S.pol.price = Math.round(S.pol.price * .9 / 10) * 10; }, map: a => a[0] === 'pol' && a[1] === 'price' ? ['pol', 'price', Math.round(a[2] * .9 / 10) * 10] : a });
  add('price', '値段を1割上げていたら', null, { init: S => { S.pol.price = Math.round(S.pol.price * 1.1 / 10) * 10; }, map: a => a[0] === 'pol' && a[1] === 'price' ? ['pol', 'price', Math.round(a[2] * 1.1 / 10) * 10] : a });
  if (S0.hist.some(h => h.hp < 25)) add('rest', '体力が40を切ったとき、施策を1つ休んでいたら', null, { each: S => { if (S.own.hp < 40) { const k = Object.keys(S.pol.ms).filter(k => S.pol.ms[k].mode === 1 && D.MEAS[k].self > 2).sort((a, b) => D.MEAS[b].self - D.MEAS[a].self)[0]; if (k) act(S, ['ms', k, { mode: 0 }], true); } } });
  const lostM = S0.hist.find(h => h.lost > h.want * .08 && h.cap.by === 'labor'); if (lostM) add('hire', `${ym(lostM.m)}目、お客さんが入れなくなったときに求人を出していたら`, null, { each: S => { const l = S.hist[S.hist.length - 1]; if (l && l.load > .85 && l.cap.by === 'labor' && S.staff.length < 4) { act(S, ['pol', 'hire', 'site'], true); if (S.cand[0]) act(S, ['take', S.cand[0].id], true); } } });
  const out = {}; for (const x of L) { let S; try { S = run(x.c ? { ...cfg, ...x.c } : cfg, city, pref, x.l, x.o || {}); } catch (e) { continue; }
    const g = base.end ? (S.over.why === 'end' ? (S.cash - base.cash) / 1e4 : -999) : (S.over.why === 'end' ? 120 - base.m + 40 + S.cash / 1e6 : S.m - base.m); if (g > (base.end ? 60 : 2) && (!out[x.g] || out[x.g].g < g)) out[x.g] = { t: x.t, g, end: S.over.why === 'end', m: S.m, cash: S.cash, ys: yearSales(S) }; }
  return Object.values(out).sort((a, b) => b.g - a.g).slice(0, 3);
}
