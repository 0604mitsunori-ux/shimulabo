// 今月のメモ：いま、気をつけること（わけのある物だけ・大事な順）／街の中の順番／はじまりの見立て（ていねいに進めた時の、2年）
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import { EVENTS } from './events.js'; import { man, n0, sei } from './u.js'; import { month1, WAYS } from './mihon.js';
/* 開いている店の中の順番：口コミの数と点、店の中身 */
const score = (n, avg, q) => V.rateW(n, avg) * (q / 60);
export const standing = S => { const L = V.open(S), me = score(S.rev.n, S.rev.avg, G.quality(S)); return { rank: 1 + L.filter(r => score(r.rn, r.ra, r.q) > me).length, n: L.length + 1, me }; };

/* 種類（bad いそぐ・good いい知らせ・空 できたら）、文、札、小さな札（と、開く物） */
export function advise(S) {
  const L = [], add = (w, k, t, to, sub) => L.push([w, k, t, to, sub]), l = S.last, P = S.pol, m = S.m, own = S.own, c = S.cnt || G.count(S), r = G.runway(S), W = G.work(S), H = S.hist, b2 = H[H.length - 2], good = G.goodness(S), fee = P.fee / G.fairP(S), mo = i => G.month(m + i), names = A => A.slice(0, 2).map(s => sei(s.name) + 'さん').join('と');
  /* お金 */
  if (S.cash < 0) add(100, 'bad', `通帳が、0円より下です。このまま、あと${Math.max(1, 4 - S.red)}か月つづくと、シャッターをおろします。`, 'okane', 'kari');
  { const d = G.dueOf(S); if (d) add(97, 'bad', `${d.label.replace(/、/g, '')}が、${man(-d.n)}。${G.month(d.m)}月の末までに、はらいます。12回に分けてもらう相談が、できます。`, 'okane', 'kari|@due'); }
  { const i = [0, 1, 2].find(i => mo(i) === 5 || mo(i) === 11); if (i != null && S.vat > 1e5 && S.cash >= 0 && S.cash < S.vat * 1.5) add(94, 'bad', `${mo(i)}月の末に、あずかっている消費税を納めます。いま${man(S.vat)}。通帳は、${man(S.cash)}です。`, 'okane', 'kin'); }
  if (G.canResche(S) && (r == null || r <= 12)) { const p = G.prinOf({ ...S.loan, hold: 0 }, m); if (p > 0) add(r != null && r <= 6 ? 95 : 83, 'bad', `銀行に、借りたお金の元金を、1年待ってもらえます。毎月${man(p)}、出ていくお金がへります。`, 'okane', 'kari|@resche'); }
  { const T = S.two, a = T && T.end == null ? m - T.m0 : 0; if (a > 5 && T.v < 0) add(a > 15 ? 86 : 58, a > 15 ? 'bad' : '', a > 15 ? `2つ目の店が、${a}か月たっても、赤字です。先月は、${man(-T.v)}。つづけるか、たたむか、決める時です。` : `2つ目の店は、先月も${man(-T.v)}、たりません。もうけが出るまで、12〜18か月は、かかると言われています。`, 'mise', 'kon'); }
  if (G.canRent(S) && r != null && r <= 18) add(r <= 6 ? 76 : 57, '', `家賃は、毎月${man(G.rentOf(S))}。大家さんに、下げてもらう相談が、まだです。`, 'okane', 'kari|@yachin');
  { const x = r != null && r <= 5 && S.cash >= 0 ? G.loanMax(S, 'un') : 0; if (x > 5e5) add(71, '', `信用金庫などから、${man(x)}まで借りられます。借りる相談は、お金がのこっているうちに。`, 'okane', 'kari'); }
  /* 会員 */
  { const nw = S.mem.filter(e => !e.x && m - e.m0 < 2).length, l3 = l ? l.q3.new : 0;
    if (P.ban === 0 && nw > 2) add(87, 'bad', `はじめの4週の人が、${n0(nw)}人。鍵をわたしただけで、だれも声をかけていません。`, 'kaiin', 'tsuzuku');
    else if (P.koe === 0 && c.far + c.ghost > c.n * .3) add(85, 'bad', `足が遠のいた人が${n0(c.far)}人、来ていない人が${n0(c.ghost)}人。声をかけるきまりが、まだありません。`, 'kaiin', 'tsuzuku');
    else if (l3 > 4 && l3 > l.join * .3 && P.ban < 3) add(70, '', `入って3か月までの人が、先月だけで${n0(l3)}人、やめました。`, 'kaiin', 'tsuzuku');
    else if (!P.pause && H.length > 2) { const q = H.slice(-3).reduce((a, h) => a + h.why.busy, 0); if (q > 7) add(46, '', `いそがしくて来られなくなった人が、3か月で${n0(q)}人、やめました。「お休みもできます」と、まだ言っていません。`, 'kaiin', 'tsuzuku'); } }
  { const t = S.mem.filter(e => !e.x && !e.pz && (e.z === 1 || e.z === 2) && e.cl !== m).length, k = G.callsLeft(S), up = l && b2 && l.fall > 7 && l.fall > b2.fall * 1.6;
    if (up) add(80, 'bad', `来なくなった人が、先月だけで${n0(l.fall)}人。${b2.fall < 3 ? `前の月は、${n0(b2.fall)}人でした。` : `前の月の、${l.fall / b2.fall >= 3 ? Math.round(l.fall / b2.fall) : (l.fall / b2.fall).toFixed(1)}倍です。`}${k ? `電話は、今月あと${k}本。` : ''}`, 'kaiin', 'meibo');
    else if (t > 2 && k && own.hp > 18) add(77, '', `この2か月で来なくなった人が、${n0(t)}人。電話は、今月あと${k}本、かけられます。`, 'kaiin', 'meibo'); }
  if (fee < .9) add(72, '', `会費が、店の中身より${Math.round((1 - fee) * 100)}％安いです。混むのに、お金がのこりません。`, 'kaiin', 'kaihi'); else if (fee > 1.1) add(74, 'bad', `会費が、店の中身より${Math.round((fee - 1) * 100)}％高いです。入る人がへり、やめる人がふえます。`, 'kaiin', 'kaihi');
  else { const o = G.oldFee(S); if (o.n > 15 && o.d / o.n > 350) add(54, '', `前の会費のままの人が、${n0(o.n)}人。そろえると、ひと月に${man(o.d)}ふえます。`, 'kaiin', 'kaihi|@feeall'); else if (P.quit === 0 && m > 1) add(53, '', 'やめる時は、「店に来て、紙に書く」のままです。怒ってやめた人は、もどってきません。', 'kaiin', 'kaihi'); }
  /* 店 */
  if (l) { const i = l.cr.reduce((a, x, j) => x > l.cr[a] ? j : a, 0), q = l.why.crowd; if (l.cr[i] > 1.02) add(81, 'bad', `${D.BAND[i]}は、マシンの前に列ができます。気持ちよく使えるのは${n0(l.cap)}人まで、来ているのは${n0(l.at[i])}人です。${q > 1.5 ? `先月、${n0(q)}人が、混むのがいやでやめました。` : ''}`, 'mise', 'dougu'); }
  if (S.gym.brk) add(S.gym.brk > 1 ? 75 : 55, S.gym.brk > 1 ? 'bad' : '', `マシンが、${S.gym.brk}台こわれたままです。直るまで、順番を待つ人がふえます。`, 'mise', 'dougu'); else if (S.gym.wear > 62) add(59, '', `マシンの古さが、100のうち${Math.round(S.gym.wear)}まで進みました。こわれる月が、ふえていきます。`, 'mise', 'dougu');
  if (good.clean < 45) add(62, '', P.sou ? `きれいさが、100点のうち${Math.round(good.clean)}点です。そうじをする手が、足りていません。` : `きれいさが、100点のうち${Math.round(good.clean)}点です。そうじは、「気づいた時に」のままです。`, 'mise', 'kimari');
  else if (l && !P.cls && l.cr[1] < .34 && m > 3) add(43, '', `昼に来るのは、いちどに${n0(l.at[1])}人ほど。朝と昼の教室なら、混まずに、友だちのいる会員がふえます。`, 'mise', 'kimari');
  if (m > 3 && !P.kata) { const k = Object.keys(D.KATA).find(k => k !== 'josei' && k !== 'mujin' && G.kataOK(S, k) && S.cash > D.KATA[k].cost * 2); add(58, '', k ? `「${D.KATA[k].s}」になる用意が、できています。だれの店かを決めると、その人たちが、つづくようになります。` : 'だれの店かを、まだ決めていません。「だれでもどうぞ」の店は、会費の安さでくらべられます。', 'mise', 'kata'); }
  /* 人 */
  if (S.cand.length) add(92, 'good', `${S.cand.length}人から、「働きたい」と返事が来ています。来月まで、待ってはくれません。`, 'hito', 'boshu');
  if (own.hp < 32) { const k = (S.sick || []).filter(x => x > m - 30).length; add(90, 'bad', `あなたの体力が、あと${Math.round(own.hp)}です。0になると、倒れます。${k ? `この2年半で、もう${k}回。3回倒れると、店はつづけられません。` : '休む月を、作れませんか。'}`, 'hito', 'me|@rest'); }
  { const hiring = Object.values(P.hire).some(x => x !== 'off'), T = G.crew(S).filter(s => s.role !== 'uke'), lo = S.staff.filter(s => s.mood < 42), out = T.filter(s => (s.ind || 0) > 58).sort((a, b) => b.ind - a.ind)[0];
    if (W.cov < .9 && !S.cand.length) add(84, 'bad', `1か月に${n0(W.need)}時間の仕事に、手は${n0(W.sup)}時間ぶん。のこりは、残業と、あなたの体力です。${hiring ? '' : '人は、まださがしていません。'}`, 'hito', 'boshu');
    else if (!T.length && own.sid < 45) add(82, 'bad', '教える人が、いません。会員さんに、「きょう、先生は？」と聞かれます。', 'hito', 'boshu');
    if (out) add(79, 'bad', `${sei(out.name)}さんは、自分の店を持ちたいのかもしれません。受けもちの人は、${n0(G.tied(S, out).length)}人です。`, 'hito', 'team'); else if (lo.length) add(64, '', `${names(lo)}が、やめたそうにしています。`, 'hito', 'team'); }
  /* 集客 */
  if (P.camp > 1 && m > 0) add(68, '', `「${D.CAMP[P.camp].n}」を、つづけています。安いから入った人は、早くいなくなります。`, 'net', 'taiken');
  if (!P.ms.meo?.mode && !G.isTr(S, 'meo') && S.lv.meo < 40) { const w = l?.W.find(x => x.k === 'gym'); add(69, '', w ? `「${w.name}」と地図でさがすと、この店は${w.map}番目。写真も、開いている時間も、前の会社の時のままです。` : '地図の写真も、開いている時間も、前の会社の時のままです。', 'net', 'shikake|meo'); }
  if (S.lv.hp < 20 && !S.flags.hpNew && m > 0) add(67, '', S.lv.hp < 4 ? '店のホームページが、まだありません。会費とやめ方が分からない店には、電話もかかってきません。' : 'ホームページが、古いままです。会費や先生の顔が、いまと合っていません。', 'net', 'shikake|hp');
  if (!P.ms.review?.mode && !G.isTr(S, 'review')) add(52, '', `口コミは、${n0(S.rev.n)}件で${S.rev.avg.toFixed(1)}点。返事を、1つも書いていません。`, 'net', 'shikake|review');
  /* 街 */
  { const N = S.rv.filter(x => x.st === 'new' && x.k !== 'ex' && x.d < 1000 && x.op > m - 1).sort((a, b) => a.op - b.op)[0], z = S.flags.nokori; if (N) add(73, '', `${N.d}m先に、「${N.n}」が${G.month(N.op)}月に開きます。会費は、月${n0(N.fee)}円です。`, 'machi', 'mise'); else if (z && m - z.m < 3 && z.d < 1200) add(61, 'good', `近くの店が、閉まりました。${n0(Math.round(z.n / 10) * 10)}人くらいの会員さんが、つぎの店をさがしています。`, 'net', 'miru'); }
  if (S.wait > 3) add(41, 'good', `入るのを待っている人が、${n0(S.wait)}人います。`, 'kaiin', 'tsuzuku');
  /* 同じ行き先は1つ、同じ札は2つまで */
  L.sort((a, b) => b[0] - a[0]); const seen = {}, tab = {}, O = [];
  for (const x of L) { const k = x[3] + x[4]; if (seen[k] || (tab[x[3]] || 0) > 1) continue; seen[k] = 1; tab[x[3]] = (tab[x[3]] || 0) + 1; O.push(x.slice(1)); if (O.length > 5) break; }
  if (!O.length) O.push(['good', 'いまは、大きな心配はありません。つぎの季節の用意を、しましょう。', 'mise', 'kata']); return O;
}

/* ── はじまりの見立て：ふつうに がんばる人が、3年やってみる ── */
export function plain(S) {
  const A = (...a) => G.act(S, a, true), m = S.m, P = S.pol, own = S.own, c = S.cash, s = G.fixedCost(S) * .55;
  for (const e of [...S.ev]) if (!e.sel && !S.over) { const b = EVENTS[e.id].best; A('ev', e.id, (typeof b === 'function' ? b(S, e) : b) || 0); }
  if (m >= 1 && G.dueOf(S)) A('due'); if (m >= 1 && G.canResche(S)) A('resche'); if (m === 4) A('yachin');
  if (m === 0) { A('pol', 'sou', 1); A('pol', 'camp', 0); A('pol', 'tri', 3); A('pol', 'ban', 1); A('pol', 'koe', 1); A('pol', 'quit', 1); A('ms', 'meo', { mode: 1 }); A('ms', 'review', { mode: 1 }); }
  if (m === 2) A('pol', 'ban', 2); if (m === 3) A('crs', 'saisei'); if (m > 3 && S.lv.hp < 24 && !S.flags.hpNew && own.hp > 42 && c > s * .5) A('ms', 'hp', { mode: 1, redo: 1 }); if (m === 6) { A('pol', 'cls', 1); A('pol', 'per', 1); } if (m > 9 && S.gym.wear > 58 && c > s + G.price4(S, 'repair')) A('eq', 'repair');
  if (c < s * .8 && !P.liv && own.hp > 30) A('pol', 'liv', 1); else if (P.liv && c > s * 2) A('pol', 'liv', 0); if (c < s * .3 && !S.flags.family) A('loan', 'family');
  const W = G.work(S), soon = S.staff.filter(x => x.start > m).length, need = W.cov < .92 && !soon ? (W.pres < .7 ? 'sen' : 'uke') : W.pres < .45 && !soon ? 'sen' : '';
  for (const k of ['sen', 'uke']) { const h = k === need ? (c > s * .7 ? 'site' : 'hello') : 'off'; if (P.hire[k] !== h) A('hire', k, h); } if (need) { const x = [...S.cand].sort((a, b) => b.skill - a.skill).find(x => x.role === need && !x.fee); if (x) A('take', x.id, 0); }
  const f = G.fairP(S), r = f / P.fee; if (r > 1.04 || r < .96) A('pol', 'fee', P.fee * G.clamp(r, .93, 1.06)); if (own.hp < 32) A('rest'); if (m % 12 === 6 && c > s) A('up', 3);
}
/* 店をえらぶ画面の「見立て」：ていねいに進めた時の2年を、3つの運で。k＝2年目の後ろ半分に、売上のうちどれだけ残るか（つぶれた回は、早いほど低い）、dead＝2年もたなかった回数、star＝1（立て直しやすい）〜5（かなり危ない） */
export function* outlookG(cfg, row, pf, n = 3) {
  let a = 0, dead = 0; for (let i = 0; i < n; i++) { const S = G.newGame({ ...cfg, seed: 4211 + i * 97 }, row, pf); while (!S.over && S.m < 24) { month1(S, WAYS[0]); G.step(S); yield 1; } if (S.over) { dead++; a += -.36 + S.over.m / 150; continue; } const L = S.hist.slice(-6); a += G.clamp(L.reduce((x, h) => x + h.oper - h.live - h.prin, 0) / Math.max(1, L.reduce((x, h) => x + h.sales, 0)), -.3, .5); }
  a /= n; return { k: a, dead, star: a > .06 ? 1 : a > 0 ? 2 : a > -.07 ? 3 : a > -.15 ? 4 : 5 };
}
export const outlook = (...a) => { const g = outlookG(...a); let r; do r = g.next(); while (!r.done); return r.value; };
