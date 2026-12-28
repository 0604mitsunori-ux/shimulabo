// お手本の進め方：同じ宿を、同じ運のまま、堅実に進めてみた時の記録（閉館の画面で、「助かる道があった」ことを見せる）
import * as D from './data.js'; import * as G from './engine.js'; import { EVENTS } from './events.js';
const { act, can, clamp } = G, has = (S, k) => S.inn.gear[k] || S.koji.some(x => x.k === k), lim = S => G.fixedCost(S) * .55;
/* 足りない役の人をさがして、来てくれた人にたのむ */
function people(S, lvl) {
  const c = G.capacity(S), W = S.inn.rooms - S.inn.brk, need = {}, occ = S.last?.occ || .4, tgt = Math.min(W, Math.max(W * lvl, W * occ * 1.5)); for (const k in D.ROLES) need[k] = 0;
  if (c.cap[1] < tgt) need[c.why[1]] = c.cap[1] < W * .34 ? 2 : 1; if (c.cap[0] < Math.min(W * .75, W * occ * 1.35)) need[c.why[0]] = 1; if (!G.crew(S, 'ita').length) need.ita = 2;
  for (const k in need) { const poor = S.cash < lim(S) * .3, h = need[k] && poor && need[k] < 2 ? (k === 'uke' || k === 'fro' ? 'hello' : 'site') : need[k] ? (need[k] > 1 ? (S.cash > 4e6 && S.m % 2 ? 'agent' : 'haken') : (S.m % 12 === 3 || S.m % 12 === 8) && k === 'naka' ? 'resort' : S.m > 14 && k === 'naka' && S.cash > 4e6 ? 'toku' : 'site') : 'off'; if (S.pol.hire[k] !== h) act(S, ['hire', k, h]); if (need[k]) { const w = G.R1000(G.wageNow(S, k) * (S.cash > lim(S) ? 1.05 : 1.01)); if (Math.abs(S.pol.w[k] - w) > 4000) act(S, ['offer', k, w]); } }
  for (const x of [...S.cand].sort((a, b) => b.skill - a.skill)) if (need[x.role] && (!x.fee || S.cash > x.fee * 2) && G.yes(S, x) > .35) { act(S, ['take', x.id, 0]); need[x.role] = 0; }
}
/* ひと月ぶんの手入れ */
function month1(S, o) {
  const A = (...a) => act(S, a), { pol, own, lv, m } = S, c = S.cash, s = lim(S), y = S.hist.slice(-6).reduce((a, h) => a + h.oper, 0) / Math.max(1, Math.min(6, S.hist.length));
  for (const e of [...S.ev]) if (!e.sel && !S.over) { const b = EVENTS[e.id].best; A('ev', e.id, (typeof b === 'function' ? b(S, e) : b) || 0); }
  if (m >= 1 && G.canResche(S) && (m < 40 || S.cash < s * 2)) A('resche'); if (S.cash < s * .3 && !S.flags.ktFam) { S.flags.ktFam = 1; A('loan', 'family'); } else if (S.cash < 0 && !S.loans.some(l => l.r > .1) && y > -8e5) A('loan', 'biz', 2000000);
  if (m === 0) { A('pol', 'week', 1); A('pol', 'close', 1); A('ms', 'meo', { mode: 1 }); A('ms', 'review', { mode: 1 }); A('pol', 'best', 1); A('pol', 'solo', 1); }
  if (m === 1) { A('pol', 'din', 1); A('ms', 'line', { mode: 1 }); A('pol', 'kai', 1); if (S.mk.on) A('pol', 'higa', 1); }
  if (m === 2 && c > 2e5) A('crs', 'shikumi'); if (m === 3) A('crs', 'saisei'); if (m === 5 && c > 6e5) A('crs', 'multi'); if (m === 9 && c > 1e6) A('crs', 'eng');
  if (lv.hp < 28 && !S.flags.hpNew && m >= 3 && own.hp > 40) A('ms', 'hp', { mode: 1, redo: 1 }); if (m === 14 && own.hp > 40) A('ms', 'sns', { mode: 1 });
  if (!has(S, 'pms') && m > 2 && c > 5e5) A('eq', 'pms'); if (!has(S, 'engine') && lv.hp > 24 && c > 3e5) A('eq', 'engine'); if (!has(S, 'sc') && m > 8 && c > 5e5) A('eq', 'sc');
  if (has(S, 'pms') && m > 10 && pol.week < 2) A('pol', 'week', 2); if (m === 30 && pol.higa) A('pol', 'higa', 0); if (lv.hp > 45 && has(S, 'engine') && pol.stock < 1) A('pol', 'stock', 1); if (S.last && S.last.dir > .5 && pol.stock < 2 && m > 40) A('pol', 'stock', 2);
  const inv = (id, k = 1.15) => { if (G.eqOK(S, id)) return 0; const p = G.price4(S, id); if (D.EQUIP[id].lease && c > s * 1.2 && y > 5e5) return A('eq', id, 'lease'); if (c > p + s * k) return A('eq', id); if (G.loanMax(S, 'setsu') > p * 1.02 && y > p / 180 * 2.2 && c > s) return A('eq', id, 'loan'); return 0; };
  if (m > 6) inv('boiler') || inv('bed') || inv('shokuji') || inv('dorm') || inv('repair') || inv('kashi') || inv('led') || inv('renew', 1.4) || (o.kata && S.inn.lv >= 1 && inv('rot', 1.5)) || (S.inn.lv >= 1 && inv('gaikan', 2));
  if (has(S, 'shokuji') && pol.meal === 'heya') A('pol', 'meal', 'dokoro'); if (m > 16 && pol.shift === 0 && S.staff.length && y > 1e6) A('pol', 'shift', 1); if (m > 16 && pol.close < 2 && S.inn.rooms <= 30 && own.hp < 55) A('pol', 'close', 2);
  if (o.kata && !pol.kata && m > 4) { if (!pol.solo) A('pol', 'solo', 1); const k = has(S, 'kashi') ? 'kodomo' : S.mk.gai > .25 && own.u.eng ? 'tabi' : 'hitori'; if (c > D.KATA[k].cost + s * .8 && A('pol', 'kata', k)) A('words', [D.KATA[k].w[0], 'ryokan', 'onsen']); }
  if (own.hp < 42 && S.staff.length) for (const id of ['sns', 'dm', 'line', 'review', 'meo']) if (pol.ms[id]?.mode === 1) { A('ms', id, { mode: 2 }); break; } if (own.hp < 30 && m - (S.flags.rest ?? -9) >= 6) A('rest'); if (own.hp < 45 && !pol.st.yasumu) A('st', 'yasumu', 1); if (m % 12 === 6 && c > s) A('up', 3); if (m > 5 && !pol.meet) A('pol', 'meet', 1);
  const f = G.fairP(S) * (o.kata ? 1.02 : 1), r = f / S.pol.fee; if (r > 1.035 || r < .97) A('pol', 'fee', S.pol.fee * clamp(r, .9, 1.08)); people(S, .85);
}
/* 記録から、大事な順にひろう。[大事さ, 合う記録か, 文] */
const P = [
  [9, a => a[0] === 'resche' || (a[0] === 'ev' && a[1] === 'fuutou' && a[2] === 0), () => '銀行へ行って、借りたお金の元金を、1年待ってもらう'], [9, a => a[0] === 'due' || (a[0] === 'ev' && a[1] === 'kigen' && a[2] === 0), () => '税金を、12回に分けてもらう'],
  [8, a => a[0] === 'ms' && a[1] === 'meo', () => '地図の店の情報と、口コミへの返事を、自分で始める'], [7, a => a[0] === 'pol' && a[1] === 'close', () => '週に1日、休館日を作って、全員で休む'],
  [8, a => a[0] === 'hire' && a[2] !== 'off', a => `${D.ROLES[a[1]].n}を、足りなくなる前にさがす`], [6, a => a[0] === 'ms' && a[1] === 'line', () => '帰るお客さんに、LINEを案内する'], [8, a => a[0] === 'ms' && a[1] === 'hp', () => '宿のホームページを、作り直す'],
  [8, a => a[0] === 'eq' && a[1] === 'engine', () => 'ホームページから、夜中でも予約できるようにする'], [5, a => a[0] === 'eq' && a[1] === 'boiler', () => 'むだの少ないボイラーを、リースで入れる'], [7, a => a[0] === 'pol' && a[1] === 'kata' && a[2], a => `「${D.KATA[a[2]].s}」になると、決める`],
  [6, a => a[0] === 'pol' && a[1] === 'stock' && a[2], () => '土曜の部屋を、予約サイトには半分だけ出す'], [6, a => a[0] === 'pol' && a[1] === 'meal', () => '部屋に運ぶ夕食をやめて、食事処にする'], [7, a => a[0] === 'eq' && a[1] === 'renew', a => a[2] === 'loan' ? 'お金を借りて、部屋を直す' : 'たまったお金で、部屋を直す'],
  [4, a => a[0] === 'up', () => '全員の給料を、上げはじめる'], [4, a => a[0] === 'eq' && a[1] === 'kashi', () => '貸切風呂を作る'], [3, a => a[0] === 'pol' && a[1] === 'week' && a[2] === 2, () => '毎日、予約を見て値段を変える'],
];
export function* mihonG(cfg, row, pref) {
  let b = null; for (const o of [{ kata: 1 }, {}]) {
    const S = G.newGame(cfg, row, pref); while (!S.over) { month1(S, o); G.step(S); yield 1; }
    const L = P.map(([w, f, t]) => { const x = S.log.find(([, a]) => f(a)); return x && { w, m: x[0], t: t(x[1]) }; }).filter(Boolean).sort((a, z) => z.w - a.w || a.m - z.m).slice(0, 9).sort((a, z) => a.m - z.m), r = { end: S.over.why === 'end', m: S.m, cash: S.cash, ys: G.yearSales(S), occ: S.hist.slice(-12).reduce((a, h) => a + h.occ, 0) / 12, dir: S.hist[S.hist.length - 1]?.dir || 0, L };
    if (!b || (r.end && !b.end) || r.m > b.m) b = r; if (b.end) break;
  } return b;
}
export async function mihonA(cfg, row, pref, live) { const g = mihonG(cfg, row, pref); let v, t = performance.now(); while (!(v = g.next()).done) if (performance.now() - t > 16) { if (live && !live()) return null; await new Promise(r => setTimeout(r)); t = performance.now(); } return v.value; }
