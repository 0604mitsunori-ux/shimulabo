// 終わりの画面：結果・4つの数字・会員番号0107・会員のうつり変わり・閉店の理由・「何をしておけば」・ていねいに進めてみたら・独立した先生・街の店・お金の行き先・記録
import * as D from './data.js'; import * as G from './engine.js'; import { standing } from './advise.js'; import { ym } from './whatif.js'; import { plates, yen100 } from './lines.js'; import { factCard } from './u2.js';
import { esc, n0, man, dateOf, short, sec, h3, stM, debtOf, cashChart, PT, sei, staffFace } from './u.js';
const manB = x => man(x).replace(/(億円|万円|円)$/, '<small>$1</small>');
const sm = (L, f) => L.reduce((a, h) => a + (f(h) || 0), 0), Y12 = S => S.hist.slice(-12), pc = (a, b) => b > 0 ? a / b : 0, P100 = x => Math.round(x * 100), silent = h => (h.q3.far || 0) + (h.q3.ghost || 0);
/* 10年つづいた店の、呼び名 */
export function rankOf(S) {
  const L = Y12(S), n = sm(L, h => h.n), reg = pc(sm(L, h => h.reg), n), gh = pc(sm(L, h => h.gyen), sm(L, h => h.yen)), now = n / Math.max(1, L.length), up = now / Math.max(1, S.mem0), pr = sm(L, h => h.pr) / Math.max(1, L.length);
  return gh > .26 ? '来ない人の会費で、もっているジム' : reg > .82 && up > 2.2 ? '街の人が、また来るジム' : reg > .82 && pr > 1.1 ? '値段では、くらべられないジム' : reg > .82 ? '名前を、おぼえてもらえるジム' : up > 2.2 ? '街で、いちばんにぎやかなジム' : reg > .7 ? '「おかえり」の、あるジム' : 'シャッターを、おろさなかったジム';
}
/* 閉店の理由（大きい順に3つ）。同じ組の話は、いちばん大きい1つだけ */
export function causes(S) {
  const H = S.hist, n = Math.max(1, H.length), l = H[H.length - 1], d = plates(H), p = k => (d.L.find(x => x.k === k)?.p || 0) * 100, R = [], add = (g, w, t) => { const o = R.find(x => x[0] === g); if (!o) R.push([g, w, t]); else if (w > o[1]) { o[1] = w; o[2] = t; } }, why = S.over.why, qt = sm(H, h => h.quit), jn = sm(H, h => h.join), si = sm(H, silent), nc = H.filter(h => !h.call).length, mem0 = Math.max(1, S.mem0), mo = k => `${k}か月`;
  if (why === 'body') add('body', 120, `${n < 31 ? ym(n) : '2年半'}のあいだに${(S.sick || []).filter(x => x > S.over.m - 30).length}回、あなたが倒れました。体力が30より低い月が、${mo(H.filter(h => h.hp < 30).length)}ありました。`); if (why === 'none') add('none', 120, '会員が、5人までへりました。会費では、家賃も電気代も、はらえません。');
  if (si > 5) add('quit', 22 + 60 * Math.min(1.2, si / mem0) + (nc > n * .5 ? 8 : 0), `来なくなって、そのままやめた人が、${n0(si)}人いました。${nc > 2 ? `来ない人に、だれも声をかけなかった月が、${mo(nc)}ありました。` : `やめた人${n0(qt)}人の、${P100(si / Math.max(1, qt))}％です。`}`);
  const nw = sm(H, h => h.q3.new); if (nw > 8 && jn > 10 && nw / jn > .2) add('new', 14 + 70 * Math.min(.8, nw / jn), `入った${n0(jn)}人のうち${n0(nw)}人が、4か月たたないうちに、やめました。はじめの4週間の、手あてが足りませんでした。`);
  if (qt > jn * 1.15 && qt - jn > 8) add('quit', 18 + 55 * Math.min(1, (qt - jn) / mem0), `入った人は${n0(jn)}人、やめた人は${n0(qt)}人。会員が、${n0(qt - jn)}人へりました。`);
  const lo = H.filter(h => h.pr < .93).length; if (lo > n * .3 && lo > 2) add('fee', 24 + lo / n * 26, `店の中身より、会費が安い月が、${mo(lo)}ありました。${l.pr < .97 ? `さいごの月は${n0(l.fee)}円。店の中身なら、${n0(G.R100(l.fp))}円くらいでした。` : ''}`); const hi = H.filter(h => h.pr > 1.16).length; if (hi > n * .3 && hi > 2) add('fee', 20 + hi / n * 22, `店の中身より、会費が高い月が、${mo(hi)}ありました。${l.pr > 1.05 ? `さいごの月は${n0(l.fee)}円。店の中身なら、${n0(G.R100(l.fp))}円くらいでした。` : ''}`);
  // 毎月、出ていくお金：いちばん重かった物を1つ
  for (const [k, base, t] of [['yachin', 21, '家賃'], ['jinken', 40, '働く人の給料'], ['konetsu', 11, '電気と水'], ['machine', 8, 'マシンを借りるお金']]) { const v = p(k); if (v > base) add('cost', 26 + (v - base) * 2.1, `売上100円のうち${n0(v)}円が、${t}でした。${k === 'yachin' ? '会員がへっても、家賃はへりません。' : k === 'jinken' ? '来る人の数より、働く人の手が、多すぎました。' : k === 'konetsu' ? 'だれもいない時間も、電気代は出ていきます。' : ''}`); }
  const hs = p('hensai'); if (hs > 8) add('debt', 14 + hs * 1.9, `売上100円のうち${n0(hs)}円が、借りたお金の返済と利子でした。`); const ad = p('koukoku'); if (ad > 6) add('ad', 14 + ad * 2.4, `売上100円のうち${n0(ad)}円を、広告と、業者へのお金に使いました。新しく入った人は、${n0(jn)}人でした。`);
  const lk = H.filter(h => h.cov < .88).length; if (lk > n * .2 && lk > 2) add('hito', 20 + lk / n * 46, `人手が足りない月が、${mo(lk)}ありました。教える人がいないと、はじめての人から、やめていきます。`); const cw = sm(H, h => h.why.crowd); if (cw > 10) add('crowd', 12 + 70 * Math.min(1, cw / mem0), `混みすぎて、${n0(cw)}人がやめました。`); const bk = H.filter(h => h.brk).length; if (bk > 3) add('brk', 15 + bk / n * 32, `こわれたままのマシンが、あった月は、${mo(bk)}でした。`);
  const rv = sm(H, h => h.why.rival), nb = S.rv.filter(r => r.op > 0 && r.st !== 'closed').sort((a, b) => b.mem - a.mem)[0]; if (rv > 8) add('rival', 14 + 60 * Math.min(1, rv / mem0), `近くの店に、${n0(rv)}人が、うつりました。${nb ? `「${esc(nb.n)}」が、${dateOf(nb.op)}に開きました。` : ''}`);
  const on = -sm(H, h => sm(h.once, x => Math.min(0, x[1]))); if (on > d.sales * .07 && on > 1e6) add('once', 16 + 95 * on / Math.max(1, d.sales), `工事や、道具や、急な出費に、合わせて${man(on)}がかかりました。`);
  if (S.two) { const c = -sm(H, h => sm(h.once, x => /^2つ目の店/.test(x[0]) ? x[1] : 0)); if (c > 1.5e6) add('two', 44 + 120 * c / Math.max(1, d.sales), `2つ目の店に、はじめのお金と、たりない分で、合わせて${man(c)}を使いました。${S.two.end == null ? '' : `${dateOf(S.two.end)}に、手をはなしました。`}`); }
  add('start', n < 9 ? 34 : 15, `引きついだ日の通帳は${man(S.cash0)}、借りているお金は${man(S.debtA ?? S.debt0)}。はじめから、時間のない店でした。`); return R.sort((a, b) => b[1] - a[1]).slice(0, 3).map(x => x[2]);
}
const isPR = t => /トリニアス|長澤| prime|マケスク/.test(t), PRB = '<i class="prl">PR</i>', PRN = '<small class="prn">ゲームの中の計算です。実際の成果を、約束するものではありません。</small>';
/* 何をしておけば：1つだけ変えて、計算し直した結果 */
export function wiHtml(S, W) {
  const end = S.over.why === 'end', sold = S.over.why === 'sold', nw0 = S.cash - G.loanSum(S);
  const ot = w => end ? `通帳の残り ${man(w.cash)}` : sold ? w.end ? '10年、つづいた' : `ゆずった日から、${ym(w.m - S.m)}で閉店` : w.end ? '10年、つぶれなかった' : `${ym(w.m - S.m)} 長くもった`;
  const sb = w => end ? `実際は、${man(S.cash)}。借りているお金を引いて、${man(w.nw - nw0)}多い` : w.end ? `10年目の会員 ${n0(w.n)}人・通帳の残り ${man(w.cash)}` : sold ? `ゆずらずに、${ym(w.m)}` : `${ym(w.m)}で閉店（実際は、${ym(S.m)}）`;
  const li = (i, t, w, c = '', pr = false) => `<li class="${c}${w && w.end && !end ? ' ok' : ''}"><i>${i}</i><div>${t}${w ? `<b>${ot(w)}</b><small>${sb(w)}</small>` : ''}${pr ? PRN : ''}</div></li>`, p = t => `<p>${esc(t)}${isPR(t) ? PRB : ''}</p>`;
  const all = W.all && W.all.k > 1 && (end ? W.all.nw > W[0].nw : W.all.end || W.all.m > W[0].m) ? W.all : null, set = W.set && (!all || W.set.end || W.set.m > all.m) ? W.set : null;
  const st = set ? li('全', `<p>つぎの${set.ts.length}つを、${set.ts.length === 2 ? '両方' : 'ぜんぶ'}やっていたら</p><ul class="ts">${set.ts.map(t => `<li>${esc(t)}${isPR(t) ? PRB : ''}</li>`).join('')}</ul>`, set, 'all', !!set.pr) : '';
  const tail = !end && !sold && (W.length || st) ? '<li class="fo"><small><span>閉店した月から先は、</span><span>ふつうの手入れをつづけた計算です。</span></small></li>' : '';
  if (!W.length) return (st ? li('✓', '<p>判断を1つ変えただけでは、足りませんでした。</p>') + st : li('✓', `<p>${end ? `${W.tried}通り、変えてみました。あなたの進め方を、大きく上回るものは、ありませんでした。` : `${W.tried}通り、変えてみました。1つ変えただけでは、結果は、ほとんど変わりませんでした。いくつかを、いっしょに変えてみましょう。`}</p>`)) + tail;
  return W.map((w, i) => li(i + 1, p(w.t), w, '', isPR(w.t))).join('') + (all && !set ? li('全', `<p>上の${all.k}つを、${all.k === 2 ? '両方' : 'ぜんぶ'}やっていたら</p>`, all, 'all', W.some(w => isPR(w.t))) : '') + st + tail;
}
/* ていねいに、進めてみたら（見本）。10年つづいた時は、その進め方を月の順に */
const mth = m => m < 12 ? `${m + 1}か月目` : `${Math.floor(m / 12) + 1}年目`;
export function mhHtml(M) {
  if (!M.end) return `<p class="ld">ていねいに進めても、${ym(M.m)}で、閉店しました。<span>とてもむずかしい、始まりです。</span><span>街や、場所や、広さを変えて、ためしてみてください。</span></p>`;
  const G1 = []; for (const x of M.L) { const k = mth(x.m), g = G1[G1.length - 1]; if (g && g.k === k) g.L.push(x.t); else G1.push({ k, L: [x.t] }); }
  return `<p class="mhd">10年、つづきました。</p><ol class="mhl">${G1.map(g => `<li><i>${g.k}</i><ul>${g.L.map(t => `<li>${esc(t)}</li>`).join('')}</ul></li>`).join('')}</ol><dl class="mhr"><div><dt>10年目の会員</dt><dd>${n0(M.n)}<small>人</small></dd></div><div><dt>通っている人</dt><dd>${P100(pc(M.reg, M.n))}<small>％</small></dd></div><div><dt>通帳の残り</dt><dd>${manB(M.cash)}</dd></div></dl>`;
}
/* 会員のうつり変わり：短い店は月ごと、長い店は年ごと。帯は下から、通っている・足が遠のいた・来ていない */
export function mem10(S) {
  const H = S.hist, n = H.length; if (n < 3) return ''; const st = n <= 14 ? 1 : n <= 42 ? 3 : 12, I = []; for (let i = st - 1; i < n; i += st) I.push(i); if (I[I.length - 1] !== n - 1 && st > 1) I.push(n - 1); const hi = Math.max(...I.map(i => H[i].n)), lab = i => st === 1 ? `${H[i].mo}月` : st === 3 ? `${i + 1}` : (i + 1) % 12 ? '最後' : `${(i + 1) / 12}年`;
  return `<div class="m10${I.length > 11 ? ' mny' : ''}" role="img" aria-label="会員の数の、うつり変わり">${I.map(i => { const h = H[i]; return `<div data-tip="${st === 12 ? `${dateOf(i)}` : `${i + 1}か月目`}・会員${n0(h.n)}人|通う${n0(h.reg)}・遠のく${n0(h.far)}・来ない${n0(h.ghost)}"><b>${n0(h.n)}</b><span style="--h:${h.n / hi * 100}%">${['ghost', 'far', 'reg'].map(k => h[k] ? `<i class="b_${k}" style="flex:${h[k]}"></i>` : '').join('')}</span><small>${lab(i)}</small></div>`; }).join('')}</div>${st === 3 ? '<p class="ax">引きついでからの月（3か月ごと）</p>' : ''}<p class="lg">${stM('reg')}${stM('far')}${stM('ghost')}</p>`;
}
/* 会員番号0107の、そのあと */
function story(S) {
  let n = 0; for (let i = 1; i < 11; i++) if (S.done['b' + i] != null) n = i; const w = S.over.why, f = S.flags, l = S.last, end = w === 'end', v = Math.max(1, Math.round(l ? l.vday : 1));
  const t = end ? n > 9 ? '土曜の夕方。<span>12キロの鉄の玉の前に、</span><span>はるさんと、みちさんが、</span><span>ならんでいます。</span><span>『孫をだっこする』で始まった、</span><span>0107番の記録カードは、</span><span>いま、3枚目です。</span>' : n > 1 ? '来ていない人に電話をする前に、<span>いまも、0107番のことを、思い出します。</span>大沢 正さん。目標は、『孫をだっこする（12キロ）』でした。' : '名簿のはじめのページに、<span>会員番号0107の行が、のこしてあります。</span>会費は、もう、いただいていません。'
    : w === 'sold' ? n > 1 ? '新しい店の会員証に、0107番は、ありません。<span>107番の札は、はずして、みちさんに、わたしました。</span>「なくしません」と、言ってくれました。' : '新しい店の会員証に、0107番は、ありません。<span>107番の札だけ、もらって帰りました。</span>'
    : [
      '会員番号0107、大沢 正さん。<span>最後に来たのは、3年前の3月です。</span>電話をかける前に、店が閉まりました。',
      f.b === 1 ? '会員番号0107の大沢さんは、3年前に、亡くなっていました。<span>107番のロッカーは、閉まったままです。</span>閉店の日、娘さんに、もう1度、電話をしました。' : f.b === 2 ? '会員番号0107の大沢さんに出した、はがき。<span>返事は、まだ来ていません。</span>107番のロッカーは、閉まったままです。' : '会員番号0107の会費は、最後の月も、きちんと入っていました。<span>最後に来たのは、3年前の3月。</span>電話は、かけないままでした。',
      '貼り紙を見て、みちさんと、はるちゃんが来ました。<span>はるちゃんが、</span><span>12キロの鉄の玉を、</span><span>指でつつきました。</span>「おじいちゃんの、つづき、どこでやるの？」',
      '閉店の日、はるちゃんが、12キロの前に立っていました。<span>両手で押しても、うごきません。</span>「おおきくなったら、もてるのに」。',
      '閉店の日、みちさんが、会員証を返しに来ました。<span>少し考えて、カバンにもどしました。</span>「やっぱり、持っていても、いいですか」。',
      '閉店の日、みちさんは、いつもより長く、走りました。<span>「最後くらいは、さぼりません」と、</span>笑っていました。',
      `はるさんの自由研究『ジムに来る人を、かぞえる』の、<span>さいごのページです。</span>『きょうで、おしまい。来た人、${n0(v)}人。みんな、「またね」って言ってた』。`,
      '『12キロ、1秒、上がる』。<span>大沢 正さんの記録カードは、みちさんが、持って帰りました。</span>れいぞうこの扉に、貼ってあるそうです。',
      '閉店の日、みちさんが、12キロのリュックを背おって来ました。<span>「ここで、練習したので」。</span>中身は、お米と、白い運動ぐつでした。',
      '107番のロッカーの札は、はるさんが、持って帰りました。<span>「つぎのジムでも、この番号にします」。</span>',
      '107番のロッカーの札は、はるさんが、持って帰りました。<span>「つぎのジムでも、この番号にします」。</span>'][n];
  const pic = end ? n > 9 ? 'mi_5' : '' : w === 'sold' ? n < 2 ? '' : n < 4 ? 'mi_0' : 'mi_2' : ['', '', 'mi_0', 'mi_1', 'mi_2', 'mi_2', 'mi_3', 'mi_2', 'mi_4', 'mi_5', 'mi_5'][n];
  return sec('会員番号、0107', `<div class="s107">${pic ? PT(pic, 'xl') : '<span class="lk107" aria-hidden="true"><i>107</i></span>'}<p class="ld">${t}</p></div>`);
}
/* 閉店のお知らせ（シャッターに、テープでとめた紙）／10年のスタンプカード */
const harig = S => `<div class="shut"><div class="harig"><i></i><i></i><h2>閉店のお知らせ</h2><p>${S.over.why === 'body' ? '店主の体の都合により、<br>' : ''}${esc(G.nm(S))}は、<br>${dateOf(S.m - 1)}で、閉店します。</p><p>のべ${n0(sm(S.hist, h => h.visit))}回、<br>ドアを開けてくださって、<br>ありがとうございました。</p><p>また、どこかで、<br>体を動かしてください。</p></div></div>`;
const stamps = S => `<ol class="stc" aria-label="10年ぶんのスタンプ">${Array.from({ length: 10 }, (_, i) => { const L = S.hist.slice(i * 12, i * 12 + 12); return `<li data-tip="${i + 1}年目|のべ ${n0(sm(L, h => h.visit))}回"><span><b>${i + 1}</b><small>年目</small></span></li>`; }).join('')}</ol>`;
const H1 = { cash: ['シャッターを、', 'おろしました。'], body: ['体が、先に、', '止まりました。'], sold: ['店を、', 'ゆずりました。'], none: ['だれも、', '来なくなりました。'], end: ['10年、', 'つぶれません', 'でした。'] };
export function overHtml(S, U, rec) {
  const H = S.hist, w = S.over.why, end = w === 'end', sold = w === 'sold', d = plates(H), top = H.reduce((a, h) => h.n > a.n ? h : a, { n: S.mem0, m: -1 }), vis = sm(H, h => h.visit), si = sm(H, silent), qt = sm(H, h => h.quit), F = H[0], l = S.last, nm = esc(G.nm(S)), T = standing(S), z = S.mk.R0, now = G.townGyms(S), dead = S.rv.filter(r => r.st === 'closed'), neu = S.rv.filter(r => r.op > 0 && r.st !== 'new'), nex = neu.filter(r => r.ex).length, c = end || sold ? [] : causes(S), ds = S.deshi, on = -sm(H, h => sm(h.once, x => Math.min(0, x[1]))), debt = debtOf(S), inc = end || sold;
  const a = pc(F.reg, F.n), b = pc(l.reg, l.n), ga = pc(F.gyen, F.yen), gb = pc(l.gyen, l.yen), lastN = end ? '10年目の終わり' : 'さいごの月', word = H.length < 4 ? '' : b - a > .14 && l.n > S.mem0 * .8 ? inc ? '来る人の店に、なりました。' : '来る人の店に、なりかけていました。' : gb > .22 ? '来ない人の会費に、たよったままでした。' : gb < ga - .08 ? '来ない人に、たよらない店へ、少しずつ、近づいていました。' : '';
  return `<div class="fin${end ? ' ok' : ''}"><h1>${H1[w].map(t => `<span>${t}</span>`).join('')}</h1>
<div class="tx"><p class="nm1">${nm}</p><p class="nt">${esc(S.mk.pref)} ${esc(short(S.mk.name))}・${esc(D.LOCS[S.cfg.loc].n)}・${S.gym.tsubo}坪</p></div>
${end ? `${stamps(S)}<p class="big3l">『${rankOf(S)}』</p>` : sold ? `<p class="ld sol">引きついでから${ym(S.m)}。<span>次の人に、鍵をわたしました。</span><span>店のあかりは、あしたも、つきます。</span></p>` : harig(S)}
<dl class="m4 fin4"><div><dt>いちばん多かった会員</dt><dd>${n0(top.n)}<small>人</small></dd><p>${top.m < 0 ? '引きついだ日' : dateOf(top.m)}</p></div><div><dt>来てくれた回数</dt><dd>${vis >= 1e6 ? `${n0(vis / 1e4)}<small>万回</small>` : `${n0(vis)}<small>回</small>`}</dd><p>${end ? '10年' : ym(S.m)}の、合計</p></div><div><dt>来なくなって、やめた人</dt><dd>${n0(si)}<small>人</small></dd><p>やめた${n0(qt)}人のうち</p></div><div><dt>${sold ? '手もとに、残るお金' : end ? '通帳の残り' : '残った借金'}</dt><dd class="${(sold ? S.cash - debt : end ? S.cash : -debt) < 0 ? 'r' : ''}">${manB(sold ? S.cash - debt : end ? S.cash : debt)}</dd><p>${inc ? debt > 0 ? sold ? `借金${man(debt)}を、返したあと` : `借りているお金 ${man(debt)}` : '借金は、ありません' : `はじめは、${man(S.debtA ?? S.debt0)}`}</p></div></dl>
${story(S)}
${H.length > 2 ? sec(end ? '会員の、10年' : '会員の、うつり変わり', `<p class="ld">通っている人は、はじめの月に<b>${P100(a)}％</b>。<span>${lastN}は、<b>${P100(b)}％</b>。</span>${word ? `<span>${word}</span>` : ''}</p>${mem10(S)}<p class="nt">会費100円のうち、来ていない人の分は、<span>${Math.round(gb * 100) === Math.round(ga * 100) ? `${Math.round(ga * 100)}円のまま、変わりませんでした` : `${Math.round(ga * 100)}円から、${Math.round(gb * 100)}円になりました`}。</span></p>`) : ''}
${c.length ? sec('閉店の理由', `<ol class="cau">${c.map((x, i) => `<li><i>${i + 1}</i><p>${x}</p></li>`).join('')}</ol>`) : ''}
${sec(end ? '1つだけ、変えていたら' : sold ? 'ゆずらなかったら' : '何をしておけば', `<p class="nt">同じ街、同じ運のまま、${sold ? 'つづけた時' : '判断を1つだけ変えて、はじめから'}の計算です。</p><ol class="wi" id="wi">${U.wi ? wiHtml(S, U.wi) : '<li class="wt"><i>…</i><div><p>計算し直しています <span id="wip"></span></p></div></li>'}</ol>`)}
${inc ? '' : sec('ていねいに進めてみたら', `<p class="nt">同じ店を、同じ運のまま、<span>コンピューターが進めてみた記録です。</span></p><div id="mh">${U.mh ? mhHtml(U.mh) : '<p class="nt wait">進めてみています…</p>'}</div>`)}
${S.two && S.m > S.two.m0 ? sec('2つ目の店', (T => `<p class="ld"><b>${dateOf(T.m0)}</b>に開店。${T.gave ? `<span>${dateOf(T.end)}から、${esc(sei(T.by))}さんの店になりました。</span>` : T.end != null ? `<span>${dateOf(T.end)}に、たたみました。</span>` : `<span>いまの会員は、<b>${n0(T.n)}人</b>。</span>`}<span>毎月の${T.sum < 0 ? 'たりない分' : 'もうけ'}は、合わせて<b>${man(Math.abs(T.sum))}</b>でした。</span></p>`)(S.two)) : ''}
${ds.length ? sec('独立した先生の店', ds.map(x => `<div class="dks">${PT(staffFace({ role: 'sen', face: x.face }), 's')}<p><b>${esc(x.shop)}</b><span>${esc(sei(x.name))}さん・${dateOf(x.m)}に独立。${x.st === 'open' ? 'いまも、開いています。' : `${dateOf(x.cl)}に、閉店しました。`}</span></p></div>`).join('')) : ''}
${sec('街のほかの店は', `<div class="two"><div><small>街のジムの数</small><b>${n0(z)}<em>→</em>${n0(now)}<small>軒</small></b><p>${end ? '10年' : ym(S.m)}で、${now > z ? `${n0(now - z)}軒、ふえた` : now < z ? `${n0(z - now)}軒、へった` : '数は、同じ'}</p></div><div><small>近くで、閉まった店</small><b>${dead.length}<small>軒</small></b><p>${neu.length ? `新しく開いた店は、${neu.length}軒${nex ? `（うち${nex}軒は、独立した先生）` : ''}` : '新しい店は、開いていない'}</p></div></div>${end ? `<p class="nt">近くの${T.n}軒で、口コミと店の中身をくらべると、<span>${nm}は、${T.rank}番目です。</span></p>${factCard('mare')}` : factCard(sold ? 'hikitsugi' : 'tousan')}`)}
${sec('お金の行き先', `${h3('売上100円の行き先', `${end ? '10年' : ym(S.m)}の合計`)}${yen100(d)}${on > 1e5 ? `<p class="nt">このほかに、工事・道具・急な出費に、${man(on)}。</p>` : ''}${h3('通帳の動き')}${cashChart(S, { all: 1 })}`)}
${rec ? sec('あなたの記録', `${rec}<p class="nt">この端末の中だけに、のこります。</p>`) : ''}
<div class="bt"><button class="go" data-a="again">同じ店で、もう一度</button><button class="sub" data-a="setup">べつの街のジムにする</button><button class="sub" data-a="share|x">結果をXで教える</button><button class="sub" data-a="share|copy">結果をコピーする</button></div></div>`;
}
