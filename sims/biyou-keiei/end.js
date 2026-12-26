// 終わりの画面：結果・つぶれた理由・弟子の木・「もし、1つだけ変えていたら」・お金の行き先・記録
import * as D from './data.js'; import * as G from './engine.js'; import { standing } from './advise.js'; import { ym } from './whatif.js'; import { deshiTree, alive, rack } from './town.js'; import { factCard } from './u2.js';
import { esc, n0, man, dateOf, short, h2, cash0, debtOf, cashChart, sei, ownerFace, PT } from './u.js';
export const RANK = [[45e6, '街でいちばん、予約のとれない美容室'], [28e6, '予約のとれない美容室'], [17e6, '街の行きつけ'], [9e6, '街の美容室'], [0, '小さな灯り']];
export const rankOf = ys => RANK.find(r => ys >= r[0])[1];
/* 入ったお金と、出ていったお金 */
export function money(S) {
  const o = { open: S.open.sum, sales: 0, live: 0, prin: 0, tax: 0, once: 0, got: 0, served: 0, days: 0 }, ln = {}; for (const h of S.hist) { o.sales += h.sales; o.live += h.live; o.prin += h.prin; o.tax += h.tax + h.ct; o.served += h.served; o.days += h.cap.days; for (const [k, l, v] of h.line) (ln[k] ||= [l, 0])[1] += v; for (const [, v] of h.once) v < 0 ? o.once -= v : o.got += v; }
  const L = [['開店のお金', o.open], ...Object.values(ln), ['あなたの生活費', o.live], ['借金の返済', o.prin], ['税金', o.tax], ['設備と、急な出費', o.once]].filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]); return { ...o, ln, L, out: L.reduce((a, b) => a + b[1], 0) };
}
export function causes(S, w) {
  const H = S.hist, p = k => (w.ln[k]?.[1] || 0) / Math.max(1, w.sales) * 100, c0 = cash0(S), day = w.served / Math.max(1, w.days), mg = (w.sales - (w.ln.mat?.[1] || 0)) / Math.max(1, w.served), fx = w.L.filter(x => !['薬と材料', '開店のお金', '設備と、急な出費', '税金'].includes(x[0])).reduce((a, b) => a + b[1], 0), need = fx / mg / Math.max(1, w.days), R = [], open = S.rv.filter(r => r.op > 0 && r.st !== 'new').length, one = x => x < 10 ? (Math.round(x * 10) / 10).toString() : n0(x);
  if (S.over.why === 'body') R.push([90, `2年半のあいだに3回、あなたが倒れました。体力が30より低い月が、${H.filter(h => h.hp < 30).length}か月ありました。`]);
  if (need > day * 1.04) R.push([(need / day - 1) * 55, `1日に切った人は、平均${one(day)}人。続けるには、1日${one(need)}人ほど必要でした。`]); if (c0 < 3e6) R.push([34 - c0 / 1.5e5, `開店に${man(w.open)}つかい、手元に${man(c0)}しか残っていませんでした。`]);
  const nw = H.reduce((a, h) => a + h.nw, 0), kp = H.reduce((a, h) => a + h.conv * h.nw, 0) / Math.max(1, nw); if (nw > 20 && kp < .27) R.push([(.3 - kp) * 260, `はじめて来た${n0(nw)}人のうち、また来てくれそうだったのは${Math.round(kp * 100)}％だけでした。`]);
  const out = [...S.deshi.filter(d => d.took > 15).map(d => [d.name, d.took, 1]), ...H.flatMap(h => h.gone.filter(g => g.x && g.x.n - g.x.keep > 25).map(g => [g.name, g.x.n - g.x.keep, 0]))].sort((a, b) => b[1] - a[1])[0]; if (out) R.push([18 + out[1] / 5, out[2] ? `${sei(out[0])}さんが独立した時に、お客さんが${n0(out[1])}人、ついて行きました。` : `${sei(out[0])}さんがやめた時に、お客さんが約${n0(out[1])}人、いなくなりました。`]);
  if (p('yoy') > 12) R.push([p('yoy') - 2, `売上100円のうち、${n0(p('yoy'))}円が予約サイトの代金でした。`]); if (p('rent') > 14) R.push([p('rent') - 4, `売上100円のうち、${n0(p('rent'))}円が家賃でした。`]); if (p('labor') + p('bonus') > 42) R.push([p('labor') + p('bonus') - 28, `売上100円のうち、${n0(p('labor') + p('bonus'))}円が給料でした。`]); if (p('promo') > 10) R.push([p('promo') - 3, `売上100円のうち、${n0(p('promo'))}円が集客のお金でした。`]);
  const cp = H.filter(h => h.dis < .9).length; if (cp > H.length * .35) R.push([20, `${H.length}か月のうち${cp}か月、割引で1割以上安く切っていました。`]); if (open > 1) R.push([11 + open * 2, `近くに、新しい美容室が${open}軒できました。`]); const lost = H.reduce((a, h) => a + h.lostN, 0); if (lost > nw * .15 && lost > 12) R.push([17, `新しいお客さん${n0(lost)}人が、予約を待てずによそへ行きました。`]);
  return R.sort((a, b) => b[0] - a[0]).slice(0, 3).map(x => x[1]);
}
export function wiHtml(S, W) {
  const end = S.over.why === 'end', ot = w => end ? `通帳の残りが ${man(w.cash)}` : w.end ? '10年、つぶれなかった' : `${ym(w.m - S.m)} 長くもった`, sb = w => end ? `実際は${man(S.cash)}` : w.end ? `10年目の売上 ${man(w.ys)}` : `${ym(w.m)}で閉店（実際は${ym(S.m)}）`;
  if (!W.length) return `<li><i>✓</i><div><p>${end ? `${W.tried}通り変えてみましたが、あなたのやり方を上回るものは、ありませんでした。` : '判断を1つ変えただけでは、結果はほとんど変わりませんでした。場所や大きさなど、はじめの選び方から変えてみましょう。'}</p></div></li>`;
  return W.map((w, i) => `<li><i>${i + 1}</i><div><p>${esc(w.t)}${/トリニアス|長澤| prime/.test(w.t) ? '<i class="prl">PR</i>' : ''}</p><b>${ot(w)}</b><small>${sb(w)}${/トリニアス|長澤| prime/.test(w.t) ? '<br>ゲームの中の計算です。実際の成果を約束するものではありません。' : ''}</small></div></li>`).join('') + (W.all && W.all.n > 1 && (end ? W.all.cash > W[0].cash : W.all.end || W.all.m > W[0].m) ? `<li class="all"><i>＋</i><div><p>上の${W.all.n}つを、ぜんぶやっていたら</p><b>${ot(W.all)}</b><small>${sb(W.all)}</small></div></li>` : '');
}
export function overHtml(S, U, rec) {
  const w = money(S), end = S.over.why === 'end', ys = G.yearSales(S), n = alive(S), z = S.mk.nR + S.mk.oth, dead = S.rv.filter(r => r.st === 'closed').length, T = standing(S), ds = S.deshi, op = ds.filter(d => d.st === 'open'), c = end ? [] : causes(S, w);
  return `<div class="pg fin">${end ? `<h1>10年、<br>鏡の前に、<br>立ちつづけました。</h1>` : `<div class="hin"><h2>閉店のお知らせ</h2><p>${esc(G.nm(S))}は、${dateOf(S.m - 1)}をもちまして、閉店いたしました。<br>長いあいだ、ありがとうございました。</p></div><h1>${esc(G.nm(S))}は、<br>${ym(S.m)}で閉店しました。</h1>`}<p class="nz">${esc(S.mk.pref)} ${esc(short(S.mk.name))}・${D.LOCS[S.cfg.loc].n}・椅子${S.shop.chairs}つ</p>
${end ? `<div class="mt16">10年目の売上</div><div class="huge">${n0(ys / 1e4)}<i>万円</i></div><p class="b7">「${rankOf(ys)}」</p>` : `<div class="mt16">残った借金</div><div class="huge r">${n0(debtOf(S) / 1e4)}<i>万円</i></div>`}
${end || ds.length ? h2('弟子の木', ds.length ? `あなたの店から出た人 ${ds.length}人` : '') + `<div class="dtr">${deshiTree(S)}</div><p class="tre">${ds.length ? `あなたの店から出た${ds.length}人のうち、${op.length ? `<b>${op.length}人</b>が、いまもこの街で鏡の前に立っています。` : 'いまも店を続けている人は、いません。それでも、はさみは置いていないそうです。'}${op.length && !end ? '<br>店はなくなっても、あなたの手は、この街に残りました。' : ''}` : D.LOCS[S.cfg.loc].solo || !S.hist.some(h => h.staff) ? 'ずっと1人で、切りつづけました。枝はなくても、通ってくれた人が、あなたの木です。' : 'あなたの店から独立した人は、まだいません。'}</p>` : ''}
${c.length ? h2('つぶれた理由') + `<ul class="why">${c.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}
${h2(end ? 'もし、1つだけ変えていたら' : '何をしておけば、よかったか')}<p class="le">同じ街・同じ運のまま、判断を1つだけ変えて、最初から計算し直しました。</p><ul class="wi" id="wi">${U.wi ? wiHtml(S, U.wi) : '<li><i>…</i><div><p>計算し直しています <span id="wip"></span></p></div></li>'}</ul>
${h2('街の美容室は、こうなった')}${rack(S, { sm: 1 })}<div class="bgs"><div><small>この${ym(S.m)}で、閉まった店</small><b>${dead}<i>軒</i></b><em>名前の分かっている店のうち</em></div><div><small>いま通える所にある店</small><b>${n0(n)}<i>軒</i></b><em>始まりは${n0(z)}軒</em></div></div>
<div class="kv"><div>切った人数<b>のべ${n0(w.served)}人</b></div><div>通うお客さん<b>${n0(G.fansAll(S))}人</b></div><div>街の中の順番<b>${end ? T.rank + '位' : '−'}</b></div><div>通帳の残り<b class="${S.cash < 0 ? 'r' : ''}">${man(S.cash)}</b></div></div>
${h2(`${end ? '10年' : ym(S.m)}で出ていったお金`, `合わせて${man(w.out)}`)}<div class="hb">${w.L.slice(0, 10).map(([l, v]) => `<span>${esc(l)}</span><span><i style="width:${v / w.L[0][1] * 100}%"></i></span><b>${man(v)}</b>`).join('')}</div>
${h2('通帳の動き')}${cashChart(S, { all: 1 })}${end ? factCard('jibun41') + factCard('gonen_kieta') : factCard('tosan') + factCard('tousan_wake')}
${h2('あなたの記録', 'この端末の中だけに残ります')}${rec}
<div class="bt"><button class="go" data-a="again">同じ街で、もう一度</button><button class="sub" data-a="setup">べつの街で開く</button><button class="sub" data-a="share|x">結果をXで教える</button><button class="sub" data-a="share|copy">結果をコピーする</button></div></div>`;
}
