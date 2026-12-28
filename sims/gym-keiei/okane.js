// お金のページ：今月のお金（会費100円のゆくえ・先月の表・これから出ていくお金） ／ 借金と家賃 ／ 通帳の記録
import * as D from './data.js'; import * as G from './engine.js'; import { factCard } from './u2.js'; import { plates, yen100, PC } from './lines.js'; import { P1, ysB } from './pages.js';
import { esc, n0, yen, sgn, man, pct, cl, last, dateOf, ymN, sec, h3, src, cashChart, yearBars, debtOf, NAVY } from './u.js';
const y1 = n => (n < 0 ? '−' : '') + n0(Math.abs(n)), sum = (L, f) => L.reduce((a, x) => a + f(x), 0);

/* ── 引きついだ日の、ようす（はじめの月だけ） ── */
export function hikitsugi(S) {
  const L = S.loan, p = G.prinOf({ ...L, hold: 0 }, S.m), it = L.b * L.r / 12, c = S.cnt || G.count(S), lm = sum(S.leases, x => x.fee), no = Object.keys(D.KEEP).find(k => !S.cfg.keep.includes(k)), d = G.dueOf(S), T = [
    ['会員', `${n0(c.n)}人<small>うち${n0(c.ghost)}人は、2か月以上、来ていない</small>`], ['ひと月の会費', `${man(c.yen)}<small>うち、来ていない人の分が ${man(c.gyen)}</small>`], ['家賃と共益費', `${man(G.rentOf(S))}<i>／月</i>`], ['働く人', `${n0(S.staff.length)}人<small>あなたのほかに</small>`],
    ['借りているお金', `${man(L.b)}<small>毎月 ${man((L.hold > S.m ? 0 : p) + it)}を返す</small>`], ['マシンのリース', lm ? `${man(lm)}<small>1か月・あと${ymN(Math.max(...S.leases.map(x => x.to)) - S.m)}</small>` : 'なし<small>中古を、買い取った</small>']];
  return sec('引きついだ物', `<dl class="kv">${T.map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')}</dl>${no ? `<p class="ld">${D.KEEP[no].no}</p>` : ''}<p class="ld">何もしなければ、通帳は<b>あと3か月で、0円</b>になります。${d ? `${esc(d.label)} ${man(-d.n)}の、最後の日付が来るからです。` : ''}</p>`);
}

/* ── 今月のお金 ── */
/* 大きなスポーツクラブ187店の、じっさいの費用（公開された決算から計算）とくらべる */
const AV = [['働く人', ['jinken'], 25.8], ['家賃', ['yachin'], 19], ['電気と水', ['konetsu'], 11.9]];
function kurabe(S) {
  const h = S.hist.slice(-12), d = plates(h), p = k => d.L.filter(x => k.includes(x.k)).reduce((a, x) => a + x.p * 100, 0), R = AV.map(([n, k, v]) => ({ n, v, o: p(k), c: PC[k[0]] })), hi = Math.max(...R.map(r => Math.max(r.o, r.v)));
  return `${h3('大きなクラブとくらべる', `売上100円のうち・${h.length > 11 ? 'この1年' : `この${h.length}か月`}`)}<div class="kai hik">${R.map(r => `<div><span>${r.n}</span><p class="me"><i style="--w:${r.o / hi * 100}%"></i><b class="${r.o > r.v * 1.25 ? 'r' : ''}">${r.o.toFixed(1)}円</b></p><p class="av"><i style="--w:${r.v / hi * 100}%"></i><b>${r.v.toFixed(1)}円</b></p></div>`).join('')}</div><p class="lg"><span><i class="q f"></i>この店</span><span><i class="q a"></i>大きなスポーツクラブ（187店）の、じっさい</span></p>${factCard('club187')}`;
}
/* 会員が何人いれば、お金が残るか */
function tonton(S) {
  const h = S.hist.slice(-3), l = last(S), av = sum(h, x => x.t1) / Math.max(1, sum(h, x => x.n)), left = sum(h, x => x.oper - x.prin - x.live) / h.length, per = Math.max(900, av * (1 - .009 - .025 - .0455) - 100 - 60), need = Math.max(0, Math.round(l.n - left / per)), hi = Math.max(need, l.n) * 1.15, ok = l.n >= need;
  return `<div class="ton"><p class="ld">いまの家賃と人のままで、お金が残りはじめるのは、会員が<b class="n">${n0(need)}</b>人から。いまは<b class="n">${n0(l.n)}</b>人です。${ok ? `<b class="g">${n0(l.n - need)}人の、余裕があります。</b>` : `<b class="r">あと${n0(need - l.n)}人、たりません。</b>`}</p><i class="tb"><u class="${ok ? '' : 'x'}" style="--w:${l.n / hi * 100}%"></u><s style="--w:${need / hi * 100}%"></s></i><p class="nt">会員が80人へっても、家賃と人と電気のお金は、ほとんどへりません。だから、1人やめると、1人ぶんの会費が、ほぼそのまま、なくなります。</p></div>`;
}
function hyou(S) {
  const l = last(S), dc = l.net + (l.oneoff || 0) + l.ct - l.vatP, pv = S.hist[S.hist.length - 2], lin = (h, k) => h ? sum(h.line.filter(x => x[0] === k[0] && x[1] === k[1]), x => x[2]) : 0, tr = (n, a, b, c = '') => `<tr class="${c}"><th scope="row">${n}</th><td class="v${a < 0 && c ? ' r' : ''}">${y1(a)}</td><td class="v">${(a / Math.max(1, l.sales) * 100).toFixed(1).replace('-', '−')}</td><td class="v pv">${pv ? y1(b) : '−'}</td></tr>`;
  const T = [['会費', 't1'], ['入る時のお金', 'nyuS'], ['1対1の指導', 't2'], ['プロテインや水', 't3'], ['1日だけの利用', 't4']].filter(([, k]) => l[k] > 0 || pv?.[k] > 0), sm = Math.round(sum(T, ([, k]) => l[k])) - l.sales;
  return sec(`${l.mo}月のお金の表`, `<div class="twr"><table class="mn"><tr><th></th><th class="v">円</th><th class="v">％</th><th class="v pv">前の月</th></tr>${T.map(([n, k]) => tr(n, Math.round(l[k]), Math.round(pv?.[k] || 0))).join('')}${sm > 0 ? tr('とどかなかった会費', -sm, pv ? -(Math.round(sum(T, ([, k]) => pv[k])) - pv.sales) : 0) : ''}${tr('売上', l.sales, pv?.sales || 0, 't')}${l.line.map(x => tr(x[1], -x[2], -lin(pv, x))).join('')}${tr('店のもうけ', Math.round(l.oper), Math.round(pv?.oper || 0), 't')}</table></div>
<dl class="flow"><dt>店のもうけ</dt><dd class="${l.oper < 0 ? 'r' : ''}">${sgn(l.oper)}</dd><dt>借りたお金の元金を返す</dt><dd>${l.prin ? '−' + n0(l.prin) : '0'}</dd><dt>家に入れるお金</dt><dd>−${n0(l.live)}</dd>${l.tax ? `<dt>もうけへの税金</dt><dd class="r">−${n0(l.tax)}</dd>` : ''}${l.oneoff ? `<dt>その月だけの出入り</dt><dd class="${l.oneoff < 0 ? 'r' : ''}">${sgn(l.oneoff)}</dd>` : ''}<dt>あずかった消費税</dt><dd>${sgn(l.ct)}</dd>${l.vatP ? `<dt>消費税を国に納めた</dt><dd class="r">−${n0(l.vatP)}</dd>` : ''}<dt class="t">通帳の${dc < 0 ? 'へった' : 'ふえた'}分</dt><dd class="t ${dc < 0 ? 'r' : ''}">${sgn(dc)}</dd></dl>${l.once?.length ? `<ul class="onc">${l.once.map(([t, v]) => `<li>${esc(t)}<b class="${v < 0 ? 'r' : ''}">${sgn(v)}</b></li>`).join('')}</ul>` : ''}`);
}
/* これから、出ていくお金・入ってくるお金（この1年） */
function yotei(S) {
  const L = [], ys = G.yearSales(S), add = (m, t, n, d = '') => L.push({ m, t, n, d });
  for (const x of S.recv) add(x.m, x.label, x.n); for (let i = 0; i < 12; i++) { const mo = G.month(S.m + i); if (mo === 5 || mo === 11) { const k = i - ((L.v ?? -1) + 1) + 1; add(S.m + i, '消費税を、国に納める', -Math.round((L.v == null ? S.vat : 0) + ys / 12 * .0455 * k)); L.v = i; } if (mo === 3) add(S.m + i, 'もうけへの税金', null, S.tax.prof > 0 ? 'もうけが出ているので、かかる見こみ' : '赤字の年でも、7万円はかかる'); }
  for (const x of S.leases) if (x.to - S.m < 12) add(x.to, `${x.n}が、終わる`, null, `毎月${n0(x.fee)}円が、いらなくなる`);
  const R = []; let sp = null; for (const x of L.sort((a, b) => a.m - b.m)) { if (/分けた分/.test(x.t)) { if (sp) { sp.k++; continue; } sp = { ...x, t: '引きつぎのお金（12回に分けた分）', k: 1 }; R.push(sp); continue; } const y = R.find(r => r.t === x.t && r.n === x.n && x.n != null && r.m + (r.k || 1) === x.m); if (y) y.k = (y.k || 1) + 1; else R.push({ ...x }); }
  return sec('これからの出入り', `<ul class="yot">${R.map(x => `<li><small>${dateOf(Math.max(S.m, x.m))}${x.k > 1 ? `から、${x.k}か月` : ''}</small><span>${esc(x.t)}${x.d ? `<em>${x.d}</em>` : ''}</span><b class="${x.n < 0 ? 'r' : ''}">${x.n == null ? '' : (x.n < 0 ? '−' : '＋') + man(Math.abs(x.n))}</b></li>`).join('')}</ul><dl class="kv mt12"><div><dt>あずかっている消費税</dt><dd>${man(S.vat)}</dd></div><div><dt>それを引いた、使えるお金</dt><dd class="${S.cash - S.vat < 0 ? 'r' : ''}">${man(S.cash - S.vat)}</dd></div></dl><p class="nt">消費税は、会員さんから、あずかっているだけのお金です。5月と11月に、まとめて出ていきます。先の消費税は、いまの売上からの見こみです。</p>`);
}
function kin(S, U) {
  const l = last(S); if (!l) return hikitsugi(S) + yotei(S) + factCard('hyoujun60');
  return sec('会費100円のゆくえ', `<p class="ld">${l.mo}月の売上は、<b class="n">${man(l.sales)}</b>。100円にすると、こう出ていきました。</p>${yen100(plates([l]))}${tonton(S)}${kurabe(S)}`) + hyou(S) + yotei(S)
    + sec('家に入れるお金', `${P1(S, 'liv', D.LIV)}${S.pol.liv === 1 ? '<p class="nt">体力の、もどり方が、少しおそくなります。</p>' : ''}${ysB(U, 'liv')}`);
}

/* ── 借金と家賃 ── */
function dueBox(S) {
  const d = G.dueOf(S), w = S.recv.filter(x => /分けた分/.test(x.label)); if (!d && !w.length) return '';
  return d ? `<div class="res due"><p><b>${esc(d.label)}　${man(-d.n)}</b><br>${dateOf(d.m)}の末までに、前の会社へ払う約束です。言えば、分けてもらえます。</p><button class="go" data-a="due">12回に、分けてもらう<small>毎月 ${man(-d.n * 1.02 / 12)}ずつ、1年</small></button></div>` : `<p class="ok2">引きつぎのお金を、分けて払っています。毎月${man(-w[0].n)}、<b>あと${w.length}回</b>です。</p>`;
}
export function reBox(S) {
  const hold = S.loan.hold > S.m, can = G.canResche(S), p0 = G.prinOf({ ...S.loan, hold: 0 }, S.m);
  return hold ? `<p class="ok2">元金の返済は、<b>${dateOf(S.loan.hold)}</b>まで、待ってもらっています。そのあいだに、もうけの出る店に。</p>` : can ? `<div class="res"><p>店がつぶれたら、銀行も、お金を返してもらえません。だから、早めに言えば、相談に乗ってくれます。</p><button class="go" data-a="resche">元金を、1年待ってもらう<small>毎月 ${man(p0)}が、出ていかなくなる</small></button><p class="nt">利子は、はらいつづけます。待ってもらうあいだは、公庫と設備のお金を、新しく借りられません。</p></div>` : S.loan.b > 0 ? G.rescheNo(S) === 'rich' ? `<p class="ok2">通帳に、余裕があります。「もう、返していけますね」と、銀行の人。毎月${man(p0)}ずつ、借金がへっていきます。</p>` : `<p class="wn">${G.rescheNo(S) === 'kai' ? 'もう4回、待ってもらいました。' : ''}銀行は、これ以上は待てないと言っています。</p>` : '';
}
function kari(S, U) {
  const L = [S.loan, ...S.loans].filter(x => x.b > 0), ys = G.yearSales(S), rP = G.rentP(S), w = S.flags.rentM == null ? 0 : S.flags.rentM + (S.flags.rentOK ? 36 : 12) - S.m, r = S.saidR, l = last(S);
  return sec('借りているお金', (L.length ? `<div class="twr"><table class="lnt"><tr><th></th><th class="v">のこり</th><th class="v">利子</th><th class="v">毎月の元金</th></tr>${L.map(x => { const p = G.prinOf(x, S.m), g = Math.max(0, (x.g || 0) - (S.m - (x.t0 ?? S.m))); return `<tr><th scope="row">${esc(x.name)}</th><td class="v">${man(x.b)}</td><td class="v">${(x.r * 100).toFixed(1)}％</td><td class="v">${x.hold > S.m ? `あと${ymN(x.hold - S.m)}休み` : g ? `${ymN(g)}後から` : man(p)}</td></tr>`; }).join('')}</table></div>${l && ys ? `<p class="ld">ぜんぶで、1年の売上の<b class="n">${(debtOf(S) / ys).toFixed(1)}</b>倍です。</p>` : ''}` : '<p class="ld">借りているお金は、ありません。</p>') + dueBox(S) + reBox(S) + (S.leases.length ? `${h3('リース', '毎月、決まった額をはらう')}<ul class="yot">${S.leases.map(x => `<li><small>あと${ymN(Math.max(1, x.to - S.m))}</small><span>${esc(x.n)}</span><b>${n0(x.fee)}円</b></li>`).join('')}</ul>` : '') + factCard('matte'), '', 'resche')
    + sec('家賃の相談', `<p class="ld">いまの家賃は、1か月<b class="n">${man(G.rentOf(S))}</b>。${l ? `売上100円のうち、${(sum(l.line.filter(x => x[0] === 'yachin'), x => x[2]) / l.sales * 100).toFixed(1)}円です。` : ''}</p>${G.canRent(S) ? `<div class="res"><p>大家さんも、空き店舗になるのは、こまります。帳面を見せて、たのんでみましょう。通る見こみは、<b>およそ${pct(rP)}</b>。${S.own.u.saisei ? '' : '「立て直しの計画」を作ってからだと、通りやすくなります。'}</p><button class="go" data-a="yachin">家賃を下げてもらえないか、聞いてみる<small>体力を、少し使う</small></button></div>` : S.m < 1 ? '<p class="nt">引きついだばかりの月は、まだ話を聞いてもらえません。来月から、相談できます。</p>' : `<p class="${r?.ok ? 'ok2' : 'nt'}">${r?.ok ? `家賃を、${(r.d * 100).toFixed(1)}％下げてもらいました。` : 'ことわられました。'}つぎに相談できるのは、あと${ymN(Math.max(1, w))}たってからです。</p>`}${factCard('yachin_sagaru')}`, '', 'yachin')
    + sec('お金を借りる', LN.map(([k, n, d]) => { const m = G.loanMax(S, k), v = U.loan[k] == null ? m : Math.min(m, U.loan[k]); return `<div class="lon"><p><b>${n}</b><small>${d}</small></p>${m > 5e5 && k !== 'family' ? `<input type="range" min="${Math.min(3e5, m)}" max="${m}" step="100000" value="${v}" data-i="brw|${k}" aria-label="借りる額">` : ''}<button class="sub" data-a="loan|${k}" id="b_${k}"${m <= 0 ? ' disabled' : ''}>${m > 0 ? man(v) + 'を借りる' : k === 'family' ? 'もう借りた' : 'いまは、借りられない'}</button></div>`; }).join('') + factCard('kinri'), '', 'kariru');
}
const LN = [['family', '親せきに、頭を下げる', '150万円まで。利子はなし。1回だけ。'], ['un', '公庫か信用金庫に、もう一度借りる', '年3.85％。6か月ぶんの記録と、最近のもうけで、上限が決まる。'], ['biz', 'ビジネスローン', '年14.8％。すぐ借りられる。返すのは、とても大変。']];

/* ── 通帳の記録 ── */
function kiroku(S) {
  if (S.hist.length < 2) return sec('通帳の記録', '<p class="ld">ふた月めから、ここに記録がならびます。</p>'); const Y = {}; for (const h of S.hist) { const k = Math.floor((h.m + 0) / 12), o = Y[k] ||= { k, n: 0, s: 0, o: 0, d: 0, j: 0, q: 0, c: 0, e: 0, g: 0, v: 0 }; o.n++; o.s += h.sales; o.o += h.oper; o.d += h.net + (h.oneoff || 0) + h.ct - h.vatP; o.j += h.join; o.q += h.quit; o.c = h.cash; o.e = h.n; o.g = h.ghost; o.v += h.visit; }
  const L = Object.values(Y), h = S.hist.slice(-24), tot = sum(S.hist, x => x.visit);
  return sec('通帳の残り', cashChart(S, { all: 1 })) + (h.length > 2 ? sec('会員の数', yearBars(h.map((x, i) => ({ b: x.n, n: h.length > 13 && i % 2 ? '' : x.mo, v: `${n0(x.n)}人（来ていない人 ${n0(x.ghost)}人）`, tip: dateOf(x.m), c: NAVY })), { t: '月ごとの会員の数' }), '', '', h.length > 23 ? 'この2年' : '') : '')
    + sec('年ごとの記録', `<div class="twr"><table class="yr"><tr><th></th><th class="v">売上</th><th class="v">入った</th><th class="v">やめた</th><th class="v">会員</th><th class="v"><span class="nph">年のおわりの</span>通帳</th></tr>${L.map(o => `<tr class="${o.k === Math.floor((S.m - 1) / 12) ? 'me' : ''}"><th scope="row">${o.k + 1}年目${o.n < 12 ? `<small>${o.n}か月</small>` : ''}</th><td class="v">${man(o.s)}</td><td class="v">${n0(o.j)}人</td><td class="v">${n0(o.q)}人</td><td class="v">${n0(o.e)}人</td><td class="v${o.c < 0 ? ' r' : ''}">${man(o.c)}</td></tr>`).join('')}</table></div><p class="ld">引きついだ日から、のべ<b class="n">${n0(tot)}</b>回、だれかが、このドアを開けました。</p>`);
}
export const pOkane = (S, U) => { const s = U.sub.okane; return s === 'kari' ? kari(S, U) : s === 'kiroku' ? kiroku(S) : kin(S, U); };
