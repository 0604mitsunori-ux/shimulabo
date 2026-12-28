// 帳場のメモ：いま、いちばん気をつけること（大事な順）
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import * as Y from './yoyaku.js'; import { EVENTS } from './events.js'; import { lackOf, lackN } from './band.js'; import { man, n0, cl, sei } from './u.js';
export const standing = S => { const V0 = V.open(S), sc = r => V.rateW(r.rn, r.ra) * (r.q / 60), me = V.rateW(S.rev.n, S.rev.avg) * (G.quality(S) / 60); return { rank: 1 + V0.filter(r => sc(r) > me).length, n: V0.length + 1 }; };
/* 1部屋（大人2人・2食つき・平日）が、道ごとに、宿にいくら残るか */
export const perStay = S => { const f0 = 2 * S.pol.fee * D.WEEK[S.pol.week].k[0] * D.MEAL[S.pol.meal].p; return Y.CH.map(k => { const off = /^(ota|kai|dai)$/.test(k) && !S.pol[k], X = off ? { ...S, pol: { ...S.pol, [k]: 1 } } : S, g = f0 * (k === 'hp' || k === 'joren' ? 1 - D.BEST[S.pol.best].v : k === 'ota' ? D.OTA[X.pol.ota].cut : 1), r = Y.feeOf(X, k); return { k, g, fee: r, left: g * (1 - r), off }; }); };
export function advise(S) {
  const L = [], l = S.last, P = S.pol, add = (w, k, t, to, sub) => L.push([w, k, t, to, sub]), r = G.runway(S), b = G.boss(S), left = l ? l.oper - l.prin - l.live : 0, fair = G.fairP(S), pr = P.fee / fair, mo = G.month(S.m);
  if (S.cash < 0) add(100, 'bad', `通帳が、0円を下回っています。あと${Math.max(1, 4 - S.red)}か月で、のれんをおろすことになります。`, 'okane', 'kin'); else if (S.cash < S.vat) add(88, 'bad', `通帳の${man(S.cash)}は、あずかっている消費税（${man(S.vat)}）より少なくなりました。つぎの納める月に、足りません。`, 'okane', 'kin');
  { const d = G.dueOf(S); if (d) add(96, 'bad', `${d.label}が、${man(-d.n)}あります。${G.month(d.m)}月の末までです。役所に、12回に分けてもらう相談ができます。`, 'okane', 'kin'); }
  if (S.cand.length) add(92, 'good', `${S.cand.length}人から、「働きたい」と返事が来ています。来月まで、待ってくれません。`, 'hito', 'boshu');
  if (r != null && r <= 8 && G.canResche(S)) add(90, 'bad', '銀行に、元金を1年待ってもらう相談ができます。へっていく速さが、ゆるみます。', 'okane', 'kin');
  if (S.own.hp < 30) add(86, 'bad', `あなたの体力が、あと${Math.round(S.own.hp)}です。3回倒れると、宿はつづけられません。`, 'hito', 'me');
  if (l) {
    if (l.occ > .7 && left < 0) add(84, 'bad', `部屋は${Math.round(l.occ * 100)}％うまったのに、${man(-left)}たりません。安く売りすぎか、手数料のはらいすぎです。`, 'yoyaku', 'michi');
    if (l.nR && l.ov / l.nR > .05) add(80, 'bad', `先月、手が足りない部屋が${n0(l.ov)}ありました。残業と、苦情がふえます。`, 'hito', 'boshu'); else if (l.nR && l.shi / l.nR > .12) add(66, 'bad', `板場の手が足りず、${n0(l.shi)}部屋ぶんを仕出し屋さんにたのみました。1部屋で、およそ1万円かかります。`, 'hito', 'boshu');
    if (l.fees > l.sales * .085) add(70, 'warn', `先月、手数料だけで${man(l.fees)}が、宿の外へ流れました。直接の予約は、${Math.round(l.dir * 100)}％です。`, 'yoyaku', 'michi');
    const K = lackOf(l); if (K && l.turn > 5) add(82, 'bad', `手が足りず、1晩に${lackN(K)}しか開けられません。先月は、開けていれば売れた部屋が、あと${n0(l.turn)}ありました。足りないのは、${D.ROLES[K.role].n}です。`, 'hito', 'boshu');
    if (!K && l.turn > 8 && !P.stock && P.ota) add(58, 'warn', `先月、満室で${n0(l.turn)}部屋をことわりました。土曜の部屋を、手数料をはらって売っていませんか。`, 'yoyaku', 'michi');
  }
  if (pr < .9) add(74, 'warn', `いまの値段は、宿の値打ちより${Math.round((1 - pr) * 100)}％安いです。うまっても、残りません。`, 'yoyaku', 'nedan'); if (pr > 1.16) add(68, 'warn', `いまの値段は、宿の値打ちより${Math.round((pr - 1) * 100)}％高いです。帰ったあとの口コミに、出ます。`, 'yoyaku', 'nedan');
  if (S.lv.hp < 30 && !S.flags.hpNew) add(64, 'warn', '宿のホームページが、10年前のままです。予約サイトで見つけた人が、公式を見て、またもどっていきます。', 'yoyaku', 'miru'); else if (S.lv.hp >= 30 && !G.can(S, 'engine')) add(65, 'warn', 'ホームページに、予約のしくみがありません。「お電話ください」では、夜中の人が予約できません。', 'tsukuri', 'dougu');
  if (b && b.ind > 58) add(78, 'bad', `板長の${sei(b.name)}さんが、よく外を見ています。自分の店を持ちたいのかもしれません。`, 'hito', 'team'); const lo = S.staff.filter(s => s.mood < 42); if (lo.length) add(62, 'warn', `${lo.slice(0, 2).map(s => sei(s.name) + 'さん').join('と')}が、やめたそうにしています。`, 'hito', 'team');
  if (!P.ms.review?.mode && !G.isTr(S, 'review')) add(52, 'warn', '口コミに、返事を書いていません。となりの宿も、ほとんど書いていません。', 'yoyaku', 'miru'); if (S.m > 3 && !P.kata) { const k = Object.keys(D.KATA).find(k => G.kataOK(S, k)); add(54, 'warn', k ? `「${D.KATA[k].s}」になる用意が、できています。どんな人の宿かを決めると、値段が通るようになります。` : 'どんな人の宿かを、まだ決めていません。「だれでも」の宿は、値段でしかくらべてもらえません。', 'tsukuri', 'kata'); }
  if (S.inn.wear > 66) add(60, 'warn', '雨もり、さび、がたつく戸。直していない所が、たまっています。', 'tsukuri', 'heya'); if (!P.close && S.staff.length > 3 && S.m > 2 && S.wr < 56) add(44, 'warn', '年中無休です。働く人が、いっしょに休める日がありません。', 'hito', 'kata2');
  if ([6, 7].includes(mo) && !P.week) add(48, 'warn', '夏が来ます。お盆も平日も、ほとんど同じ値段のままです。', 'yoyaku', 'nedan'); if ([9, 10].includes(mo) && !P.week) add(47, 'warn', '紅葉の土曜日が、いつもと同じ値段で、いちばんに売りきれていきます。', 'yoyaku', 'nedan');
  L.sort((a, b) => b[0] - a[0]); const seen = {}, O = []; for (const x of L) { const k = x[3] + x[4]; if (seen[k]) continue; seen[k] = 1; O.push(x.slice(1)); } if (!O.length) O.push(['good', 'いまは、大きな心配はありません。つぎの季節の用意をしましょう。', 'tsukuri', 'kata']); return O;
}
/* はじまりの「見立て」：ふつうにがんばる人の、3年目のひと月 */
const hasG = (S, k) => S.inn.gear[k] || S.koji.some(x => x.k === k);
export function plain(S) { // 毎月の、ふつうの手入れ
  const A = (...a) => G.act(S, a, true), m = S.m, P = S.pol, c = S.cash, s = G.fixedCost(S) * .55, cp = G.capacity(S), W = S.inn.rooms - S.inn.brk, occ = S.last?.occ || .4, tgt = Math.min(W, Math.max(W * .82, W * occ * 1.5)), need = {};
  for (const e of [...S.ev]) if (!e.sel && !S.over) { const b = EVENTS[e.id].best; A('ev', e.id, (typeof b === 'function' ? b(S, e) : b) || 0); }
  if (m >= 1 && G.canResche(S)) A('resche'); if (m === 0) { A('pol', 'week', 1); A('pol', 'close', 1); A('ms', 'meo', { mode: 1 }); A('ms', 'review', { mode: 1 }); A('pol', 'best', 1); A('pol', 'solo', 1); } if (m === 1) { A('pol', 'din', 1); A('ms', 'line', { mode: 1 }); A('pol', 'kai', 1); if (S.mk.on) A('pol', 'higa', 1); } if (m === 2) A('crs', 'shikumi'); if (m === 3) { A('crs', 'saisei'); A('ms', 'hp', { mode: 1, redo: 1 }); } if (m > 5) A('pol', 'meet', 1); if (!hasG(S, 'engine') && S.lv.hp > 24 && c > 3e5) A('eq', 'engine'); if (!hasG(S, 'pms') && m > 3 && c > 6e5) A('eq', 'pms'); if (hasG(S, 'pms') && m > 10) A('pol', 'week', 2); if (m > 6 && c > s * 1.2 && !hasG(S, 'boiler')) A('eq', 'boiler', 'lease'); if (m > 8 && S.inn.wear > 60 && c > s * 1.2 + G.price4(S, 'repair')) A('eq', 'repair'); if (m % 12 === 6 && c > s) A('up', 3);
  if (cp.cap[1] < tgt) need[cp.why[1]] = 1; if (!G.crew(S, 'ita').length) need.ita = 2; for (const k in D.ROLES) { const h = need[k] ? (need[k] > 1 || cp.cap[1] < W * .34 ? 'haken' : c > s * .3 ? 'site' : 'hello') : 'off'; if (P.hire[k] !== h) A('hire', k, h); } for (const x of [...S.cand].sort((a, b) => b.skill - a.skill)) if (need[x.role] && !x.fee) { A('take', x.id, 0); need[x.role] = 0; }
  const f = G.fairP(S), r = f / P.fee; if (r > 1.035 || r < .97) A('pol', 'fee', P.fee * G.clamp(r, .92, 1.07)); if (S.own.hp < 34) A('rest'); if (S.cash < s * .3 && !S.flags.family) A('loan', 'family');
}
export function* outlookG(cfg, row, pf, n = 4) {
  let a = 0, dead = 0; for (let i = 0; i < n; i++) { const S = G.newGame({ ...cfg, seed: 4211 + i * 97 }, row, pf); while (!S.over && S.m < 36) { plain(S); G.step(S); yield 1; } if (S.over) { dead++; a += -.9 + S.over.m / 90; continue; } const L = S.hist.slice(-12); a += Math.max(-.45, L.reduce((x, h) => x + h.oper - h.live - S.debt0 / 180, 0) / L.reduce((x, h) => x + h.sales, 0)); }
  a /= n; return { k: a, dead, star: a > -.1 ? 1 : a > -.2 ? 2 : a > -.32 ? 3 : a > -.46 ? 4 : 5 };
}
export const outlook = (...a) => { const g = outlookG(...a); let r; do r = g.next(); while (!r.done); return r.value; };
