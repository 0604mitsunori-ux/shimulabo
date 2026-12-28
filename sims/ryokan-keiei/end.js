// 終わりの画面：結果・松の間の家族・予約の道の10年・閉館の理由・「もし、1つだけ変えていたら」・お金の行き先・街の宿・記録
import * as D from './data.js'; import * as G from './engine.js'; import { standing } from './advise.js'; import { ym } from './whatif.js'; import { alive } from './town.js'; import { dishes, yen100 } from './lines.js'; import { factCard } from './u2.js';
import { esc, n0, man, dateOf, short, sec, h3, debtOf, cashChart, PT, sei, staffFace, CHO, CHC, CHS } from './u.js';
const sm = (L, f) => L.reduce((a, h) => a + f(h), 0), Y12 = S => S.hist.slice(-12), dirOf = L => { const n = sm(L, h => h.nR); return n ? sm(L, h => h.dir * h.nR) / n : 0; };
/* 10年つづいた宿の、呼び名 */
export function rankOf(S) { const L = Y12(S), d = dirOf(L), p = G.yearSales(S) / S.inn.rooms; return d > .6 && p > 1.8e7 ? '名前で、選ばれる宿' : d > .5 ? '「また来ます」で、うまる宿' : p > 1.5e7 ? '街の、顔になる宿' : d > .34 ? '灯りを、守りぬいた宿' : '予約サイトで、見つかる宿'; }
/* 閉館の理由（大きい順に3つ） */
export function causes(S) {
  const H = S.hist, n = Math.max(1, H.length), d = dishes(H), p = k => (d.L.find(x => x.k === k)?.p || 0) * 100, R = [], add = (w, t) => R.push([w, t]), nR = sm(H, h => h.nR), oc = sm(H, h => h.occ) / n;
  if (S.over.why === 'body') add(99, `2年半のあいだに3回、あなたが倒れました。体力が30より低い月が、${H.filter(h => h.hp < 30).length}か月ありました。`);
  const q = S.log.find(([, a]) => a[0] === 'pol' && a[1] === 'ota' && a[2] === 0); if (q && q[0] < 36 && S.m - q[0] < 22) add(70, `${q[0] < 1 ? '引きついだ月' : `引きついで${q[0] + 1}か月目`}に、予約サイトをやめました。自分の宿を知っている人がふえる前だったので、電話は鳴りませんでした。`);
  const fl = H.filter(h => h.occ > .58 && h.oper - h.prin - h.live < 0).length; if (fl > 2) add(30 + fl * 2, `部屋が6割より多くうまったのに、お金がへった月が、${fl}か月ありました。満室ともうけは、べつのものでした。`);
  const hs = p('hensai'); if (hs > 10) add(hs * 2, `売上100円のうち${n0(hs)}円が、借りたお金の返済と利子に出ていきました。`); const fe = p('tesuryo'); if (fe > 8) add(fe * 2.5, `売上100円のうち${n0(fe)}円が、予約サイトなどの手数料で、宿の外へ流れました。`);
  const lo = H.filter(h => h.pr < .92).length; if (lo > n * .3) add(24 + lo / n * 22, `宿の値打ちより安い値段で売っていた月が、${lo}か月ありました。`); const hi = H.filter(h => h.pr > 1.15).length; if (hi > n * .3) add(20 + hi / n * 18, `宿の値打ちより高い値段で売っていた月が、${hi}か月ありました。口コミの点が、のびませんでした。`);
  const al = sm(H, h => h.open * (h.inn.rooms - h.inn.brk)), cp = sm(H, h => h.capN), lk = Math.max(0, al - cp), ls = sm(H.filter(h => h.short), h => h.turn), fr = cp ? 1 - nR / cp : 0;
  if (lk > al * .15) add(20 + lk / al * 90 + Math.min(20, ls / n), `人手が足りず、1晩に平均${Math.max(1, Math.round(lk / Math.max(1, sm(H, h => h.open))))}部屋の灯りを、つけられませんでした。${ls > 20 ? `開けていれば、あと${n0(ls)}部屋は、売れていました。` : ''}`);
  if (fr > .4) add(fr * 80 - 18, `お客さんをむかえる用意のできた部屋の、${Math.round(fr * 100)}％が、売れ残りました。`); const ov = sm(H, h => h.ov); if (ov > nR * .05) add(16 + ov / nR * 90, `手が足りないまま受けた部屋が、のべ${n0(ov)}室ありました。残業と苦情が、ふえました。`);
  const jn = p('jinken'); if (jn > 40) add((jn - 33) * 2.1, `売上100円のうち${n0(jn)}円が、働く人の給料でした。`); const pr = p('koukoku'); if (pr > 6) add(pr * 3, `売上100円のうち${n0(pr)}円を、集客に使っていました。`);
  const on = -sm(H, h => sm(h.once, x => Math.min(0, x[1]))); if (on > d.sales * .06) add(18 + on / d.sales * 120, `工事や、急にこわれた物に、合わせて${man(on)}がかかりました。`); const nb = S.rv.filter(r => r.op > 0 && r.st !== 'new').length; if (nb > 1) add(10 + nb * 2, `近くに、新しい宿が${nb}軒できました。`);
  add(15, `引きついだ日の通帳は${man(S.cash0)}、借りているお金は${man(S.debt0)}。はじめから、時間のない宿でした。`); return R.sort((a, b) => b[0] - a[0]).slice(0, 3).map(x => x[1]);
}
const isPR = t => /トリニアス|長澤| prime/.test(t);
export function wiHtml(S, W) {
  const end = S.over.why === 'end', ot = w => end ? `通帳の残り ${man(w.cash)}` : w.end ? '10年、つぶれなかった' : `${ym(w.m - S.m)} 長くもった`, sb = w => end ? `実際は${man(S.cash)}。借りているお金を引いても、${man(w.nw - (S.cash - G.loanSum(S)))}多い` : w.end ? `10年目の売上 ${man(w.ys)}` : `${ym(w.m)}で閉館（実際は${ym(S.m)}）`;
  const st = W.set ? `<li class="all"><i>合</i><div><p>つぎの${W.set.ts.length}つを、ぜんぶやっていたら${W.set.ts.some(isPR) ? '<i class="prl">PR</i>' : ''}</p><ul class="ts">${W.set.ts.map(t => `<li>${esc(t)}</li>`).join('')}</ul><b>${ot(W.set)}</b><small>${sb(W.set)}</small></div></li>` : '';
  if (!W.length && st) return `<li><i>✓</i><div><p>判断を1つ変えただけでは、足りませんでした。</p></div></li>${st}`;
  if (!W.length) return `<li><i>✓</i><div><p>${end ? `${W.tried}通り変えてみましたが、あなたのやり方を大きく上回るものは、ありませんでした。` : '判断を1つ変えただけでは、結果はほとんど変わりませんでした。いくつかを、合わせて変えてみましょう。'}</p></div></li>`;
  return W.map((w, i) => `<li><i>${'一二三四'[i]}</i><div><p>${esc(w.t)}${isPR(w.t) ? '<i class="prl">PR</i>' : ''}</p><b>${ot(w)}</b><small>${sb(w)}${isPR(w.t) ? '<br>ゲームの中の計算です。実際の成果を約束するものではありません。' : ''}</small></div></li>`).join('') + (W.all && W.all.n > 1 && (end ? W.all.cash > W[0].cash : W.all.end || W.all.m > W[0].m) ? `<li class="all"><i>合</i><div><p>上の${W.all.n}つを、ぜんぶやっていたら</p><b>${ot(W.all)}</b><small>${sb(W.all)}</small></div></li>` : '') + st;
}
export const mhHtml = M => M.end ? `<ol class="mh">${M.L.map(x => `<li><i>${ym(x.m) === '0か月' ? 'はじめの月' : ym(x.m)}</i><p>${esc(x.t)}</p></li>`).join('')}</ol><p class="mhr"><span>10年目の売上 <b>${man(M.ys)}</b></span><span>部屋がうまった割合 <b>${Math.round(M.occ * 100)}%</b></span><span>通帳の残り <b>${man(M.cash)}</b></span></p>` : `<p class="ld">堅実に進めても、${ym(M.m)}で、のれんをおろしました。この宿は、とてもむずかしい始まりです。街や、宿の大きさを変えて、ためしてみてください。</p>`;
/* 予約の道の、年ごとのうつり変わり（下が直接の道） */
export function roads(S) { const C = k => k === 'joren' ? '#b9a57f' : CHC[k];
  const H = S.hist, Y = []; for (let i = 0; i < H.length; i += 12) { const L = H.slice(i, i + 12), n = CHO.map(k => sm(L, h => h.chN[['ota', 'kai', 'dai', 'tel', 'hp', 'joren'].indexOf(k)])), t = n.reduce((a, b) => a + b, 0); if (t && (L.length > 5 || !i)) Y.push({ y: i / 12 + 1, n, t, d: dirOf(L) }); } if (Y.length < 2) return '';
  return `<div class="rds" role="img" aria-label="年ごとの、予約の道の割合">${Y.map(y => `<div class="rd"><b>${Math.round(y.d * 100)}%</b><span>${CHO.map((k, i) => y.n[i] ? `<i data-tip="${y.y}年目・${CHS[k]}|${Math.round(y.n[i] / y.t * 100)}%（${n0(y.n[i])}部屋）" style="--h:${y.n[i] / y.t * 100}%;--c:${C(k)}"></i>` : '').join('')}</span><small>${y.y}年</small></div>`).join('')}</div><ul class="lgn sm">${CHO.map(k => `<li><i class="q" style="background:${C(k)}"></i>${CHS[k]}</li>`).join('')}</ul><p class="nt">上の数字は、直接の予約（自分のページ・常連さん・電話）の割合。</p>`;
}
/* 松の間の家族の、そのあと */
function matsuEnd(S) {
  let n = 0; for (let i = 1; i < 11; i++) if (S.done['matsu' + i] != null) n = i; if (!n) return ''; const end = S.over.why === 'end', f = S.flags, age = 4 + n, w = age > 13 ? 'はなさん' : 'はなちゃん';
  const t = end ? f.hana === 2 ? '春になって、はなさんから手紙が来ました。「鍵、まだ持っています。なくしてません」。松の間は、合鍵であけています。' : f.hana ? '春になって、はなさんから手紙が来ました。「よく食べて、よく寝ています」。最後の1行に、「あと、3年です」。' : '大みそかの松の間は、来年も、同じ名前で取ってあります。'
    : S.over.why === 'sold' ? `次のあるじに、1つだけ、おねがいをしました。「大みそかの松の間だけは、とっておいてください」。` : n > 6 ? `${age}歳の${w}から、手紙が来ました。「ろうかの音、録音してあります。いつでも、ききに来てください」。` : n > 2 ? `松の間の柱を、はずして持ち帰りたい人がいました。${age}歳の、${w}です。${f.hashira === 1 ? '「せが、のびたぶんが、かいてあるから」。' : '「わたしの、すきな場所だから」。'}` : `大みそかに来た家族から、手紙が来ました。「はなが、つぎの年こしは、どこで鐘をきくの、と言っています」。`;
  return `<div class="mtf">${PT('mt_' + [0, 0, 1, 1, 2, 2, 3, 3, 4, 5][n - 1], 'xl')}<p>${t}</p></div>`;
}
const KAN = { cash: ['のれんを、', 'おろしました。'], body: ['休む時が、', '来ました。'], sold: ['宿を、', 'ゆずりました。'] };
export function overHtml(S, U, rec) {
  const H = S.hist, end = S.over.why === 'end', sold = S.over.why === 'sold', d = dishes(H), fees = sm(H, h => h.fees), nP = sm(H, h => h.nP), T = standing(S), n = alive(S), z = S.mk.nR + S.mk.oth, dead = S.rv.filter(r => r.st === 'closed' || r.st === 'gone').length, ds = S.deshi, c = end || sold ? [] : causes(S), wg = G.wageNow(S, 'naka') * G.SOC * 12, d0 = dirOf(H.slice(0, 12)), d1 = dirOf(Y12(S)), nm = esc(G.nm(S)), on = -sm(H, h => sm(h.once, x => Math.min(0, x[1])));
  return `<div class="fin${end ? ' ok' : ''}">${end ? `<h1><span>10年、</span><span>のれんを、</span><span>守りました。</span></h1>` : `<h1><span>${KAN[S.over.why][0]}</span><span>${KAN[S.over.why][1]}</span></h1>`}
<div class="tx"><p class="nm1">${nm}</p><p class="nt">${esc(S.mk.pref)} ${esc(short(S.mk.name))}・${esc(S.cfg.loc === 'kawa' && !S.mk.on ? '川ぞいの宿場' : D.LOCS[S.cfg.loc].n)}・${S.inn.rooms}室</p>${end ? `<p class="big3l">『${rankOf(S)}』</p><p class="nt">10年目の売上は、${man(G.yearSales(S))}。</p>` : sold ? `<p class="ld">${ym(S.m)}で、次の人に鍵を渡しました。宿の名前も、玄関の灯りも、残りました。</p>` : `<div class="harig"><i></i><i></i><h2>閉館のお知らせ</h2><p>${nm}は、<br>${dateOf(S.m - 1)}をもって、<br>のれんをおろします。<br>ここで眠ってくださった、のべ${n0(nP)}人のみなさま、<br>ありがとうございました。</p></div>`}</div>
<dl class="m4 fin4"><div><dt>ここで眠った人</dt><dd>${n0(nP)}<i>人</i></dd></div><div class="fe"><dt>宿の外へ流れた手数料</dt><dd class="r">${man(fees)}</dd></div><div><dt>${sold ? 'さいごの1年の売上' : '残った借金'}</dt><dd class="${sold || debtOf(S) < 1 ? '' : 'r'}">${man(sold ? G.yearSales(S) : debtOf(S))}</dd></div><div><dt>通帳の残り</dt><dd class="${S.cash < 0 ? 'r' : ''}">${man(S.cash)}</dd></div></dl>
<p class="nt">流れた手数料は、仲居さん1人の給料にすると、${fees > wg * 1.5 ? `およそ${n0(fees / wg)}年ぶん` : `およそ${Math.max(1, Math.round(fees / wg * 12))}か月ぶん`}です。</p>${matsuEnd(S)}
${H.length > 17 ? sec('予約の道', `<p class="ld">直接の予約は、はじめの年に${Math.round(d0 * 100)}％、${end ? '10年目' : 'さいごの1年'}に${Math.round(d1 * 100)}％。${d1 - d0 > .2 ? '道が、太くなりました。' : d1 - d0 < -.05 ? '人の道に、たよる割合がふえました。' : ''}</p>${roads(S)}`) : ''}
${c.length ? sec('閉館の理由', `<ul class="why">${c.map(x => `<li>${x}</li>`).join('')}</ul>`) : ''}
${sec(end ? '1つだけ、変えていたら' : '何をしておけば', `<p class="ld">同じ街・同じ運のまま、判断を1つだけ変えて、最初から計算し直しました。</p><ul class="wi" id="wi">${U.wi ? wiHtml(S, U.wi) : '<li class="wt"><i>…</i><div><p>計算し直しています <span id="wip"></span></p></div></li>'}</ul>`)}
${end || sold ? '' : sec('10年つづいた、進め方', `<p class="ld">同じ宿を、同じ運のまま、コンピューターが堅実に進めてみた時の記録です。</p><div id="mh">${U.mh ? mhHtml(U.mh) : '<p class="nt wait">進めてみています…</p>'}</div>`)}
${ds.length ? sec('板長の宿', ds.map(x => `<div class="row">${PT(staffFace({ role: 'ita', face: x.face }), 's')}<p><b>${esc(x.shop)}</b><br>${esc(sei(x.name))}さんが、${dateOf(x.m)}に独立。${x.st === 'open' ? 'いまも、のれんが出ています。' : `${dateOf(x.cl)}に、のれんをおろしました。`}</p></div>`).join('')) : ''}
${sec('街の宿は', `<div class="two"><div><small>街にのこる宿</small><b>${n0(n)}<i>軒</i></b><em>始まりは${n0(z)}軒</em></div><div><small>のれんをおろした、近くの宿</small><b>${dead}<i>軒</i></b><em>名前の分かっている宿のうち</em></div></div>${end ? `<p class="nt">口コミと宿の良さでは、近くの${T.n}軒のうち${T.rank}番目。また来てくれる常連さんは、${n0(S.reg.c)}組。</p>${factCard('atotsugi')}` : factCard('tousan') + factCard('tousan_wake')}`)}
${sec('お金の行き先', `<h3><span>売上100円の、行き先</span><small>${end ? '10年' : ym(S.m)}の合計</small></h3>${yen100(d)}${on > 1e5 ? `<p class="nt">このほかに、工事・道具・急な出費に、${man(on)}。</p>` : ''}${h3('通帳の動き')}${cashChart(S, { all: 1 })}`)}
${sec('あなたの記録', `${rec}<p class="nt">この端末の中だけに残ります。</p>`)}
<div class="bt"><button class="go" data-a="again">同じ宿で、もう一度</button><button class="sub" data-a="setup">べつの街の宿にする</button><button class="sub" data-a="share|x">結果をXで教える</button><button class="sub" data-a="share|copy">結果をコピーする</button></div></div>`;
}
