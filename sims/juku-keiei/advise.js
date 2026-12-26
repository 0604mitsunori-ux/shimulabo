// いま気をつけること・場所の見立て・街の中の順番（画面が使う、engine の読みもの）
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import { EVENTS } from './events.js';
const n0 = n => Math.round(n).toLocaleString('ja-JP'), man = n => Math.abs(n) >= 1e8 ? (Math.round(n / 1e6) / 100) + '億円' : Math.abs(n) >= 1e6 ? n0(n / 1e4) + '万円' : (Math.round(n / 1e3) / 10) + '万円', avg = (h, k) => h.length ? h.reduce((a, b) => a + (typeof k === 'function' ? k(b) : b[k]), 0) / h.length : 0;
export const CHN = { por: ['por'], search: ['search'], meta: ['meta'], lineads: ['lineads'], gptads: ['gptads'], flyer: ['flyer'], sns: ['sns', 'buzz'], setsu: ['setsu'] };
/* 独立の気配 */
export const signInd = s => s.ind >= 82 ? '話があるような顔をしています' : s.ind >= 66 ? '帰りに、駅前の空き部屋を見ていました' : '「自分の教室なら」と、よく言うようになりました';
export const feeOf = (S, s) => G.monthFee(S, s.gr, s.k) * (s.dis ?? 1);

/* 3月に、いっせいにいなくなる子（中3と、高3）。この作品のいちばんの芯 */
export function cliff(S) {
  const all = S.st.reduce((a, s) => a + feeOf(S, s), 0); if (!all) return null; const ko = G.teach(S, 'h'), L = S.st.filter(s => s.gr === 8 || s.gr === 5), mo = G.month(S.m);
  return { n: L.length, j3: S.st.filter(s => s.gr === 5).length, p: L.reduce((a, s) => a + feeOf(S, s), 0) / all, next: S.st.filter(s => s.gr === 4).length, left: (3 - mo + 12) % 12, ko };
}
/* 1人の先生に、生徒がどれだけついているか */
export function lean(S) { const L = G.crew(S).filter(s => s.role !== 'uni').map(s => ({ s, n: G.kidsOf(S, s.id).length })).sort((a, b) => b.n - a.n)[0]; return L && S.st.length ? { ...L, p: L.n / S.st.length } : null; }
/* 次の3月の税金の見こみ */
export function taxForecast(S) {
  const left = (3 - G.month(S.m) + 12) % 12, h = S.hist.slice(-6), op = avg(h, 'oper'), sl = avg(h, 'sales'), pf = S.tax.prof + op * (left + 1), ys = S.tax.ys, y2 = ys[ys.length - 2];
  return { left, inc: G.taxOf(pf - (S.m < 84 ? S.open.dep / 8 : 0), S.flags.corp), cons: y2 > 1e7 ? (S.tax.sales + sl * (left + 1)) * .0455 : 0, y2 };
}
/* 先の3か月で、先生がいちばん足りない月 */
export function gapAhead(S) { let w = null; for (let i = 0; i < 4; i++) { const mo = (G.month(S.m) - 1 + i) % 12 + 1, c = G.capacity(S, mo), g = c.need - c.ownC - c.stC; if (!w || g > w.g) w = { g, i, mo, c }; } return w; }

/* [重さ, 種類, 文, 行き先のページ] を作り、重い順に7つまで返す */
export function advise(S) {
  const o = [], l = S.last, P = S.pol, r = G.runway(S), plan = G.hpPlan(S), h3 = S.hist.slice(-3), add = (w, k, t, to) => o.push([w, k, t, to]), mo = G.month(S.m), cp = G.capacity(S), n = S.st.length, sf = G.crew(S), solo = D.LOCS[S.cfg.loc].solo;
  if (S.over) return [];
  if (S.cash < 0) add(100, 'bad', `通帳が0円を下回っています。あと${Math.max(1, 4 - S.red)}か月のうちにもどさないと、教室を閉めることになります。`, 'money');
  else if (r != null && r <= 6) add(95, 'bad', `このペースだと、あと${r}か月でつぶれます。`, 'money');
  else if (r != null && r <= 14) add(74, 'warn', `このペースだと、あと${r}か月でつぶれます。`, 'money');
  const sk = (S.sick || []).filter(x => x > S.m - 30).length; if (sk >= 2) add(93, 'bad', `この2年半で${sk}回、倒れています。もう1回倒れたら、教室を続けられません。`, 'staff');
  if (plan.end < 8) add(92, 'bad', 'このままだと、来月あなたが倒れます。', 'staff'); else if (plan.end < 24) add(72, 'warn', `体力がへりつづけています。来月は${Math.round(plan.end)}になる見こみです。`, 'staff');
  if (S.cand.length) add(90, 'good', `${S.cand.map(c => c.name).join('さん、')}さんから応募が来ています。返事は今月中に。`, 'staff');
  // やめそうな子
  const W = S.st.filter(s => G.signK(S, s) > 0).sort((a, b) => G.riskOf(b) - G.riskOf(a)); if (W.length) add(G.signK(S, W[0]) > 1 ? 86 : 69, 'warn', `${W.slice(0, 2).map(s => s.n).join('さん、')}さん${W.length > 2 ? `ほか${W.length - 2}人` : ''}のようすが、いつもとちがいます。面談は、月に4人まで。`, 'kids');
  if (S.leaving) { const s = S.staff.find(x => x.id === S.leaving.id); if (s) add(88, 'warn', `${s.name}先生の最後の授業まで、${S.leaving.at > S.m ? `あと${S.leaving.at - S.m}か月` : 'あと少し'}です。`, 'staff'); }
  const ind = [...sf].filter(s => s.role !== 'uni' && s.ind >= 50 && s.id !== S.leaving?.id).sort((a, b) => b.ind - a.ind)[0]; if (ind) add(ind.ind >= 66 ? 87 : 64, 'warn', `${ind.name}先生が、${signInd(ind)}。担当の生徒は、${G.kidsOf(S, ind.id).length}人です。`, 'staff');
  // 先生が足りない・席がいっぱい
  const g = gapAhead(S); if (g && n && g.g > 1) { const now = g.i === 0 || cp.short > .03; add(now ? 84 : 66, 'warn', now ? `先生が、週に${Math.ceil(Math.max(1, cp.need - cp.ownC - cp.stC))}コマ足りません。${cp.short > .03 ? 'お休みの連絡をする授業が出ます。' : 'いまは、あなたがかわりに教えています。'}` : `${g.mo}月に、先生が週${Math.ceil(g.g)}コマ足りなくなります。${g.c.km ? '講習の月です。' : 'テストと帰省の月です。'}募集は、早めに。`, 'staff'); }
  if (n && cp.full > .97) add(70, 'warn', `席がいっぱいです。${S.wl ? `${S.wl}人が、空くのを待っています。` : '新しい子を、受けられません。'}`, 'room'); else if (S.wl > 0) add(62, 'warn', `入りたい子が${S.wl}人、先生が見つかるのを待っています。`, 'staff');
  // 3月のがけ
  const c = cliff(S); if (c && c.j3 >= 3 && (mo >= 7 || mo <= 3)) add(c.p > .4 ? 80 : 57, 'warn', `${c.n > c.j3 ? `中3と高3が${c.n}人` : `中3が${c.j3}人`}、月謝の${Math.round(c.p * 100)}％。${c.left ? `あと${c.left}か月で` : '今月'}、${c.ko ? '高校の部に残る子のほかは、' : ''}みんな卒業します。次の中3は、${c.next}人です。`, 'kids');
  if (l) {
    if (l.busy < .42 && S.m > 1) add(l.busy < .24 ? 71 : 58, 'warn', `席が、${l.busy < .24 ? 'ほとんど' : '半分以上'}空いています。うまっているのは、${Math.round(l.busy * 100)}％。`, 'promo');
    if (S.rev.n >= 5 && S.rev.avg < 3.7) add(66, 'warn', `口コミが★${S.rev.avg.toFixed(1)}。4.0を下回ると、見つけてもらっても選ばれにくくなります。`, 'promo');
    if (l.sat < 48 && n > 3) add(67, 'warn', `おうちの人の満足が${Math.round(l.sat)}点。${l.pr > 1.15 ? '月謝のわりに、と思われています。' : l.cap.short > .05 ? '休みの連絡が多いことを、見られています。' : S.shop.dirt > 34 ? '教室のよごれも、見られています。' : '教える腕か、話す時間が足りません。'}`, l.pr > 1.15 || S.shop.dirt > 34 ? 'room' : 'staff');
    const nt = avg(h3, h => h.oper - h.prin - h.live); if (S.hist.length >= 12 && nt < 0 && (r == null || r > 14)) add(52, 'warn', `直近3か月は、通帳のお金が、毎月${man(-nt)}ずつへっています。`, 'money');
    if (S.m > 10 && l.pr < .86 && l.sat > 56) add(54, 'warn', `月謝が、まわりより${Math.round((1 - l.pr) * 100)}％安いままです。先生の時給は、毎年上がっています。`, 'room');
    const e = S.shop; if (e.brk) add(78, 'warn', `机が${e.brk}台、使えません。`, 'room'); if (e.wear > 72) add(53, 'warn', 'エアコンが古くなっています。夏に止まると、授業ができません。', 'room'); if (e.dirt > 38) add(48, 'warn', '教室がよごれてきました。消しゴムのかすは、おうちの人からよく見えます。', 'room');
    const mvs = V.open(S).filter(x => x.mv && x.mv.at >= S.m - 2); if (mvs.length) add(56, 'warn', `${mvs[0].n}が、${D.MOVES[mvs[0].mv.k].n}に力を入れ始めています。`, 'town'); const nb = S.rv.find(x => x.st === 'new' && x.k !== 'ex'); if (nb) add(60, 'warn', `${nb.d}m先で、${nb.n}が工事中です。あと${Math.max(1, nb.op - S.m)}か月で開きます。`, 'town'); const nx = S.rv.find(x => x.st === 'new' && x.k === 'ex'); if (nx) add(65, 'warn', `${nx.d}m先に、${S.deshi.find(d => d.id === nx.ex)?.name || 'もと'}先生の塾が、もうすぐ開きます。`, 'town');
    const cr = Object.entries(l.spend || {}).map(([k, v]) => [k, v, (CHN[k] || []).reduce((a, c) => a + (l.ch[c] || 0), 0)]).filter(x => (D.MEAS[x[0]]?.g === 'ad' || x[0] === 'por' || x[0] === 'flyer') && x[1] >= 30000 && x[1] / Math.max(.4, x[2]) > 42000)[0]; if (cr) add(47, 'warn', `${cr[0] === 'por' ? 'くらべるサイト' : D.MEAS[cr[0]].n}は、問い合わせ1件に${man(cr[1] / Math.max(.4, cr[2]))}かかっています。`, 'promo');
  }
  const low = [...sf].sort((a, b) => a.mood - b.mood)[0]; if (low && low.mood < 43) add(65, 'warn', `${low.name}先生が、やめそうな顔をしています。`, 'staff');
  const gr = sf.filter(s => s.role === 'uni' && s.yr >= 4); if (gr.length && (mo >= 11 || mo <= 3)) add(63, 'warn', `${gr.map(s => s.name).join('先生、')}先生は、3月に大学を卒業します。`, 'staff');
  if (!P.prep && sf.some(s => s.role !== 'sei')) add(59, 'warn', '先生の準備の時間に、お金を払っていません。払うのが、国のきまりです。', 'staff');
  const og = S.st.filter(s => s.gr === 5 && s.goal != null); if (og.length && (mo >= 11 || mo <= 2)) { const e = og.filter(s => G.passP(s) < .2).length; if (e) add(61, 'warn', `志望校がE判定の子が、${e}人います。入試まで、${mo === 2 ? '1か月' : `${(3 - mo + 12) % 12}か月`}。`, 'kids'); }
  if (mo === 5 || mo === 6) add(41, 'good', `${mo === 5 ? '再来月' : '来月'}から、夏期講習です。すすめ方で、売上も、体力も、口コミも変わります。`, 'kids');
  if (!S.lv.hp && !S.flags.hpNew && S.m >= 2) add(55, 'warn', '塾のホームページがありません。おうちの人は、電話の前に、まず調べます。', 'promo');
  if (S.m >= 1 && !P.ms.meo?.mode && !P.ms.review?.mode && !G.isTr(S, 'meo')) add(56, 'warn', '地図の対策も、口コミのお願いもしていません。', 'promo');
  const t = taxForecast(S), tx = t.inc + t.cons; if (t.left <= 4 && tx > 1.5e5 && l) add(tx > S.cash * .5 ? 73 : 45, 'warn', `${t.left ? t.left + 'か月後' : '今月'}に、税金がおよそ${man(tx)}出ていきます。${t.cons > 0 ? '消費税も入っています。' : ''}`, 'money');
  if (S.loan.g && S.m < 6 && S.m >= 3 && S.loan.b > 0) add(43, 'warn', `${6 - S.m}か月後から、毎月${man(S.loan.p / S.loan.n)}の返済が始まります。`, 'money');
  if (!solo && !S.staff.length && n >= 14 && S.cash > 9e5) add(50, 'warn', 'ひとりで教えられるのは、25人くらいまでです。先生をさがすなら、4月と5月が、いちばん集まりやすい月です。', 'staff');
  return o.sort((a, b) => b[0] - a[0]).slice(0, 7).map(x => x.slice(1));
}

/* 街の中の順番：通っている生徒の数 */
export function standing(S) { const L = V.open(S).map(r => ({ r, id: r.id, n: r.n, v: r.fans })); L.push({ me: 1, id: 'me', n: G.nm(S), v: S.st.length }); L.sort((a, b) => b.v - a.v); return { L, rank: L.findIndex(x => x.me) + 1, of: L.length, sum: L.reduce((a, b) => a + b.v, 0) }; }

/* 場所の見立て：ふつうにがんばる人を、3つの運で3年ずつ動かしてみる */
const memo = {};
export function outlook(cfg, city, pref) {
  const key = [cfg.code || city[0], cfg.loc, cfg.size, cfg.level, cfg.who, cfg.bye, cfg.mate, cfg.kan].join(); if (memo[key]) return memo[key]; let net = 0, live = 0, ns = 0; const N = 3, w = D.WHO[cfg.who];
  for (let i = 0; i < N; i++) { const S = G.newGame({ name: 'x', bye: 'suji', mate: 'none', kan: 'own', ...cfg, nv: 0, seed: 1100 + i * 41, loan: cfg.loan ?? w.loan }, city, pref); while (!S.over && S.m < 36) { plain(S); G.step(S); } const h = S.hist.slice(-12); net += avg(h, x => x.oper - x.prin - x.live) / N; ns += avg(h, 'n') / N; if (!S.over && S.cash > 0) live++; }
  return memo[key] = { net, live, n: ns, star: live < 2 ? 5 : net > 3.1e5 ? 1 : net > 1.8e5 ? 2 : net > 1e5 ? 3 : net > 4e4 ? 4 : 5 };
}
const SKIP = ['reviewbuy', 'leasehp', 'consul', 'salescall', 'bank', 'semi', 'fcvisit'];
/* ふつうにがんばる人：地図・口コミ・チラシ・親へのLINEを自分でやり、足りなくなったら大学生の先生を入れる */
export function plain(S) {
  const A = (...a) => G.act(S, a, true), P = S.pol, m = S.m, l = S.last, solo = D.LOCS[S.cfg.loc].solo, n = G.crew(S).length, on = (k, p) => { if (!P.ms[k]?.mode && !(D.MEAS[k].need && !S.lv.hp) && !(D.MEAS[k].once && (S.lv.hp || S.flags.hpNew))) A('ms', k, p); };
  for (const e of S.ev) if (!e.sel) { const E = EVENTS[e.id], c = E.c(S, e), b = typeof E.best === 'function' ? E.best(S, e) : E.best ?? 0; A('ev', e.id, SKIP.includes(e.id) || (/万円/.test(c[b]?.s || '') && S.cash < 1.2e6) ? c.length - 1 : b); }
  if (m === 0) { on('review', { mode: 1 }); on('meo', { mode: 1 }); on('flyer', { mode: 1 }); A('pol', 'por', 1); } if (m === 3) A('ms', 'flyer', { mode: 0 }); if (m === 2 && S.cash > 6e5) on('hp', { mode: 1 }); if (m === 3) on('line', { mode: 1 }); if (m === 4) on('shokai', { mode: 1 }); if (m === 5 && S.cash > 9e5) A('crs', 'mendan'); if (m === 13 && S.cash > 1.5e6) A('crs', 'koko'); if (m === 13 && S.own.hp > 45) on('llmo', { mode: 1 });
  if (!l) return; if (m % 12 === 10 && G.priceR(S) < 1.04 && l.sat > 60) A('pol', 'fee', Math.round(P.fee * 1.02 / 50) * 50);
  if (!solo) {
    const g = gapAhead(S).g + .8, want = g > 1.4; A('hire', 'uni', want ? (S.cash > 1.5e6 ? 'site' : 'dai') : 'off'); if (want) A('offer', 'uni', G.R10(G.wageNow(S, 'uni') * 1.04)); let got = 0;
    for (const c of [...S.cand].sort((a, b) => b.skill - a.skill)) if (c.role === 'uni' && (want || c.src === 'oshiego') && got < 1) { A('take', c.id, 0); got++; } for (const s of S.staff) if (s.wage < G.wageNow(S, s.role, s.yrs) * .97 && S.cash > 1e6) A('raise', s.id, s.role === 'sei' ? 8000 : 40);
    if (n && m > 5) for (const k of ['line', 'shokai', 'review', 'meo']) if (P.ms[k]?.mode === 1 && D.MEAS[k].staff && G.webBest(S)?.web > .25) A('ms', k, { mode: 2 });
  }
  if (m % 2 && S.own.hp > 40) for (const s of S.st.filter(s => G.signK(S, s) > 0 && s.sp !== 'akari').sort((a, b) => G.riskOf(b) - G.riskOf(a)).slice(0, 2)) A('men', s.i);
  if (S.own.hp < 40) A('rest'); if (S.own.hp < 34 && P.tel) A('pol', 'tel', 0); if (n > 3 && S.st.length > 34 && P.me > 1) A('pol', 'me', 1);
  for (let i = 0; i < 5 && G.hpPlan(S).sum < (S.own.hp < 45 ? 3 : -6); i++) { const k = ['llmo', 'flyer', 'meo', 'line', 'review'].find(k => P.ms[k]?.mode === 1 && D.MEAS[k].self); if (!k) break; A('ms', k, D.MEAS[k].staff && n ? { mode: 2 } : { mode: 0 }); }
  if (S.cash < 8e5 && G.loanMax(S, 'kouko') >= 1e6) A('loan', 'kouko', 2e6); else if (S.cash < 4e5) A('loan', 'family', 1e6);
}
