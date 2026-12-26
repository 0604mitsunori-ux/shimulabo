// いま気をつけること・場所の見立て・街の中の順番（画面が使う、engine の読みもの）
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import { EVENTS } from './events.js';
const n0 = n => Math.round(n).toLocaleString('ja-JP'), man = n => Math.abs(n) >= 1e8 ? (Math.round(n / 1e6) / 100) + '億円' : Math.abs(n) >= 1e6 ? n0(n / 1e4) + '万円' : (Math.round(n / 1e3) / 10) + '万円', avg = (h, k) => h.length ? h.reduce((a, b) => a + (typeof k === 'function' ? k(b) : b[k]), 0) / h.length : 0;
export const CHN = { yoy: ['yoy'], search: ['search'], meta: ['meta'], lineads: ['lineads'], gptads: ['gptads'], flyer: ['flyer'], sns: ['sns', 'buzz'] };

/* 1人の美容師に、売上がどれだけかたよっているか（この作品のいちばんの芯） */
export function lean(S) {
  const l = S.last; if (!l || !l.sales) return null; const L = l.ppl.filter(p => p.id !== 'me').map(p => ({ p, s: S.staff.find(s => s.id === p.id) })).filter(x => x.s && x.s.ty !== 'gyo').sort((a, b) => b.p.s - a.p.s)[0];
  return L ? { s: L.s, p: L.p.s / l.sales, n: L.s.fans } : null;
}
/* 次の3月の税金の見こみ */
export function taxForecast(S) {
  const left = (3 - G.month(S.m) + 12) % 12, h = S.hist.slice(-3), op = avg(h, 'oper'), sl = avg(h, 'sales'), pf = S.tax.prof + op * (left + 1), ys = S.tax.ys, y2 = ys[ys.length - 2];
  return { left, inc: G.taxOf(pf - (S.m < 84 ? S.open.dep / 8 : 0), S.flags.corp), cons: y2 > 1e7 ? (S.tax.sales + sl * (left + 1)) * .0455 : 0, y2 };
}
const SEAT = { chair: '椅子が足りません。', basin: 'シャンプー台が足りません。', staff: '切る人が足りません。' };

/* [重さ, 種類, 文, 行き先のページ] を作り、重い順に7つまで返す */
export function advise(S) {
  const o = [], l = S.last, P = S.pol, r = G.runway(S), plan = G.hpPlan(S), h3 = S.hist.slice(-3), add = (w, k, t, to) => o.push([w, k, t, to]), st = G.crew(S, 'st').filter(s => s.ty !== 'gyo'), as = G.crew(S, 'as'), solo = D.LOCS[S.cfg.loc].solo;
  if (S.over) return [];
  if (S.cash < 0) add(100, 'bad', `通帳が0円を下回っています。あと${Math.max(1, 4 - S.red)}か月のうちにもどさないと、店を閉めることになります。`, 'money');
  else if (r != null && r <= 6) add(95, 'bad', `このペースだと、あと${r}か月でつぶれます。`, 'money');
  else if (r != null && r <= 14) add(74, 'warn', `このペースだと、あと${r}か月でつぶれます。`, 'money');
  const sk = (S.sick || []).filter(x => x > S.m - 30).length; if (sk >= 2) add(93, 'bad', `この2年半で${sk}回、倒れています。もう1回倒れたら、店を続けられません。`, 'ude');
  if (plan.end < 8) add(92, 'bad', 'このままだと、来月あなたが倒れます。', 'ude'); else if (plan.end < 24) add(72, 'warn', `体力が減りつづけています。来月は${Math.round(plan.end)}になる見こみです。`, 'ude');
  if (S.cand.length) add(90, 'good', `${S.cand.map(c => c.name).join('さん、')}さんから応募が来ています。返事は今月中に。`, 'staff');
  if (S.leaving) add(88, 'warn', `${S.leaving.nm}さんの最後の日まで、${S.leaving.at > S.m ? `あと${S.leaving.at - S.m}か月` : 'あと少し'}。${S.leaving.notice ? 'お客さんに、次の担当を1人ずつ紹介しています。' : ''}`, 'staff');
  // 独立の気配
  const ind = [...st].filter(s => s.ind >= 50 && s.id !== S.leaving?.id).sort((a, b) => b.ind * b.fans - a.ind * a.fans)[0]; if (ind) add(ind.ind >= 66 ? 87 : 64, 'warn', `${ind.name}さんが、${G.signInd(ind)}。指名のお客さんは、${n0(ind.fans)}人です。`, 'staff');
  const ln = lean(S); if (ln && ln.p > .34 && !P.duo) add(63 + ln.p * 20, 'warn', `売上の${Math.round(ln.p * 100)}％が、${ln.s.name}さん1人のお客さんです。辞めた月に、そのほとんどが来なくなります。`, 'staff');
  if (st.length && !G.kanriOk(S)) add(79, 'warn', '美容師が2人以上いるのに、管理美容師がいません。講習は3日間です。', 'ude');
  if (l) {
    if (l.wait >= 8) add(70, 'warn', `予約が${Math.round(l.wait)}日先までいっぱいです。先月は、新しいお客さん約${n0(l.lostN)}人が、待てずによその店へ行きました。${SEAT[l.cap.by] || ''}`, l.cap.by === 'staff' ? 'staff' : 'shop');
    else if (l.load > .96 && l.cap.by !== 'staff') add(61, 'warn', `${SEAT[l.cap.by]}切れる人はいるのに、受けきれていません。`, 'shop');
    if (l.load < .42 && S.m > 1) add(l.load < .27 ? 71 : 58, 'warn', `椅子が、${l.load < .27 ? 'ほとんど' : '半分以上'}あいています。先月受けたのは、できる人数の${Math.round(l.load * 100)}％。`, 'promo');
    if (as.length >= 2 && as.length > (1 + st.length) * 1.4 && l.load > .7) add(59, 'warn', `アシスタントが${as.length}人いて、髪を切れるのは${1 + st.length}人。アシスタントだけをふやしても、受けられる人数はあまりふえません。`, 'staff');
    if (S.rev.n >= 5 && S.rev.avg < 3.7) add(66, 'warn', `口コミが★${S.rev.avg.toFixed(1)}。4.0を下回ると、見つけてもらっても選ばれにくくなります。`, l.sat < 52 ? 'shop' : 'promo');
    if (l.sat < 48) add(67, 'warn', `お客さんの満足が${Math.round(l.sat)}点。${l.pr > 1.15 ? '値段のわりに、と思われています。' : S.shop.dirt > 34 ? '店のよごれも、見られています。' : '切る腕か、話す時間が足りません。'}`, l.pr > 1.15 || S.shop.dirt > 34 ? 'shop' : 'ude');
    const yn = l.nw ? (l.ch.yoy || 0) / Math.max(1, Object.values(l.ch).reduce((a, b) => a + b, 0)) : 0; if (P.yoy > 1 && yn > .5 && S.m > 6) add(57, 'warn', `新しいお客さんの${Math.round(yn * 100)}％が、予約サイトからです。プランを下げた月から、来なくなります。`, 'promo');
    if (P.cp >= 2 && l.dis < .93) add(60, 'warn', `割引で、売上が${Math.round((1 - l.dis) * 100)}％へっています。割引で来た人ほど、次は来ません。`, 'promo');
    const nt = avg(h3, h => h.oper - h.prin - h.live); if (S.hist.length >= 12 && nt < 0 && (r == null || r > 14)) add(52, 'warn', `直近3か月は、毎月${man(-nt)}ずつ減っています。`, 'money');
    if (S.m > 10 && l.pr < .86 && l.sat > 56) add(54, 'warn', `カットの値段が、まわりより${Math.round((1 - l.pr) * 100)}％安いままです。薬も給料も、毎年上がっています。`, 'shop');
    const g = S.shop; if (g.brk) add(78, 'warn', `椅子が${g.brk}つ、こわれて使えません。`, 'shop'); if (g.wear > 72) add(53, 'warn', '給湯器も椅子も古くなり、こわれやすくなっています。お湯が出ないと、店を開けられません。', 'shop'); if (g.dirt > 38) add(48, 'warn', '店がよごれてきました。鏡のくもりは、お客さんからよく見えます。', 'shop');
    const mvs = V.open(S).filter(x => x.mv && x.mv.at >= S.m - 2); if (mvs.length) add(56, 'warn', `${mvs[0].n}が、${D.MOVES[mvs[0].mv.k].n}に力を入れ始めています。`, 'town'); const nb = S.rv.find(x => x.st === 'new' && x.k !== 'ex'); if (nb) add(60, 'warn', `${nb.d}m先で、${nb.n}が工事中です。あと${Math.max(1, nb.op - S.m)}か月で開きます。`, 'town'); const nx = S.rv.find(x => x.st === 'new' && x.k === 'ex'); if (nx) add(65, 'warn', `${nx.d}m先に、${S.deshi.find(d => d.id === nx.ex)?.name || 'あなたの弟子'}さんの店が、もうすぐ開きます。`, 'town');
    const cr = Object.entries(l.spend).map(([k, v]) => [k, v, (CHN[k] || []).reduce((a, c) => a + (l.ch[c] || 0), 0)]).filter(x => (D.MEAS[x[0]]?.g === 'ad' || x[0] === 'yoy') && x[1] >= 30000 && x[1] / Math.max(.4, x[2]) > 14000)[0]; if (cr) add(47, 'warn', `${cr[0] === 'yoy' ? '予約サイト' : D.MEAS[cr[0]].n}は、1人に来てもらうのに${man(cr[1] / Math.max(.4, cr[2]))}かかっています。`, 'promo');
  }
  if (!solo && !S.staff.length && l && l.load > .88 && S.cash > 1.2e6) add(62, 'warn', 'ひとりでは、もう受けきれません。シャンプーを手伝う人がいれば、月に20人ほど多く切れます。', 'staff');
  const low = [...S.staff].filter(s => s.start <= S.m && s.ty !== 'gyo').sort((a, b) => a.mood - b.mood)[0]; if (low && low.mood < 43) add(low.role === 'st' ? 76 : 65, 'warn', `${low.name}さん（${D.ROLES[low.role].n}）が、辞めそうな顔をしています。`, 'staff');
  if (as.length && P.prac === 'none' && S.m > 1) add(51, 'warn', 'アシスタントの練習が、自分まかせです。一人前になるまで、4年より長くかかります。', 'staff');
  const up = as.find(s => s.tr >= 88); if (up) add(46, 'good', `${up.name}さんが、もうすぐ一人前です。`, 'staff');
  if (as.length && !S.shop.gear.glove && !S.shop.gear.wash) add(44, 'warn', 'アシスタントの手が、荒れはじめています。手袋と薬は、4万円です。', 'shop');
  if (!S.lv.hp && !S.flags.hpNew && S.m >= 2) add(55, 'warn', '店のホームページがありません。予約サイトをやめると、店の写真も口コミも、全部消えます。', 'promo');
  if (S.m >= 1 && !P.ms.meo?.mode && !P.ms.review?.mode) add(56, 'warn', '地図の対策も、口コミのお願いもしていません。', 'promo');
  const t = taxForecast(S), tx = t.inc + t.cons; if (t.left <= 4 && tx > 1.5e5 && l) add(tx > S.cash * .5 ? 73 : 45, 'warn', `${t.left ? t.left + 'か月後' : '今月'}に、税金がおよそ${man(tx)}出ていきます。${t.cons > 0 ? '消費税も入っています。' : ''}`, 'money');
  if (S.loan.g && S.m < 6 && S.m >= 3 && S.loan.b > 0) add(43, 'warn', `${6 - S.m}か月後から、毎月${man(S.loan.p / S.loan.n)}の返済が始まります。`, 'money');
  return o.sort((a, b) => b[0] - a[0]).slice(0, 7).map(x => x.slice(1));
}

/* 街の中の順番：1か月に切った人数（ライバルは、通う人数と新しいお客さんから） */
export const visitsOf = r => r.fans * G.VISIT + r.nw * .8;
export function standing(S) { const L = V.open(S).map(r => ({ r, id: r.id, n: r.n, v: visitsOf(r) })); L.push({ me: 1, id: 'me', n: G.nm(S), v: S.last ? S.last.served : 0 }); L.sort((a, b) => b.v - a.v); return { L, rank: L.findIndex(x => x.me) + 1, of: L.length, sum: L.reduce((a, b) => a + b.v, 0) }; }

/* 場所の見立て：ふつうにがんばる人を、3つの運で3年ずつ動かしてみる */
const memo = {};
export function outlook(cfg, city, pref) {
  const key = [cfg.code || city[0], cfg.loc, cfg.size, cfg.level, cfg.who, cfg.bye, cfg.mate].join(); if (memo[key]) return memo[key]; let net = 0, live = 0, ns = 0; const N = 3, w = D.WHO[cfg.who];
  for (let i = 0; i < N; i++) { const S = G.newGame({ name: 'x', bye: 'suji', mate: 'none', ...cfg, nv: 0, seed: 1100 + i * 41, loan: cfg.loan ?? w.loan }, city, pref); while (!S.over && S.m < 34) { plain(S); G.step(S); } const h = S.hist.slice(-12); net += avg(h, x => x.oper - x.prin - x.live) / N; ns += avg(h, 'nw') / N; if (!S.over && S.cash > 0) live++; }
  return memo[key] = { net, live, nw: ns, star: live < 2 ? 5 : net > 1.1e5 ? 1 : net > 3e4 ? 2 : net > -3e4 ? 3 : net > -1e5 ? 4 : 5 };
}
const SKIP = ['reviewbuy', 'gift', 'leasehp', 'consul', 'gyomu', 'machine', 'salescall', 'bank', 'influ', 'yoysales'];
/* ふつうにがんばる人：地図・口コミ・小さい予約サイト・LINEを自分でやり、いそがしくなったらアシスタントを1人入れる */
export function plain(S) {
  const A = (...a) => G.act(S, a, true), P = S.pol, m = S.m, l = S.last, solo = D.LOCS[S.cfg.loc].solo, on = (k, p) => { if (!P.ms[k]?.mode && !(D.MEAS[k].need && !S.lv.hp)) A('ms', k, p); }, n = G.crew(S).length;
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], c = E.c(S, e), b = typeof E.best === 'function' ? E.best(S, e) : E.best ?? 0; A('ev', e.id, SKIP.includes(e.id) || (/万円/.test(c[b]?.s || '') && S.cash < 1.2e6) ? c.length - 1 : b); }
  if (m === 0) { on('review', { mode: 1 }); on('meo', { mode: 1 }); A('pol', 'yoy', 2); A('pol', 'cp', 1); A('pol', 'next', 1); } if (m === 2 && S.cash > 6e5 && !S.lv.hp && !S.flags.hpNew) A('ms', 'hp', { mode: 1 }); if (m === 3) on('line', { mode: 1 }); if (m === 4) { on('shokai', { mode: 1 }); if (S.cash > 9e5) A('crs', 'chem'); } if (m === 8) { if (S.own.hp > 45) on('sns', { mode: 1 }); A('pol', 'cp', 0); } if (m === 9 && S.cash > 1.2e6) A('crs', S.mk.old > .28 ? 'iro' : 'kyo'); if (m === 12 && S.own.hp > 45) on('llmo', { mode: 1 });
  if (!l) return; if (m % 12 === 6 && G.priceR(S) < 1.02 && l.sat > 58) A('pol', 'cut', P.cut + 200); if (m > 20 && l.load > .95 && P.yoy > 1) A('pol', 'yoy', P.yoy - 1);
  if (!solo) { const as = G.crew(S, 'as').length, w = l.load > .86 && S.cash > 1.2e6 && as < 1 && S.shop.chairs > 1; A('hire', 'as', w ? 'site' : 'off'); for (const c of [...S.cand]) if (c.role === 'as' && w) A('take', c.id, 0); if (n && P.prac === 'none') A('pol', 'prac', 'day'); if (n && m > 5) for (const k of ['line', 'shokai', 'review', 'sns', 'meo']) if (P.ms[k]?.mode === 1 && D.MEAS[k].staff && G.webBest(S)?.web > .25) A('ms', k, { mode: 2 }); }
  if (S.own.hp < 36) A('rest'); for (let i = 0; i < 5 && G.hpPlan(S).sum < (S.own.hp < 45 ? 3 : -5); i++) { const k = ['llmo', 'sns', 'meo', 'line', 'review'].find(k => P.ms[k]?.mode === 1); if (!k) break; A('ms', k, D.MEAS[k].staff && n ? { mode: 2 } : { mode: 0 }); }
  if (S.cash < 5e5 && G.loanMax(S, 'kouko') >= 1e6) A('loan', 'kouko', 2e6); else if (S.cash < 3e5) A('loan', 'family', 1e6);
}
