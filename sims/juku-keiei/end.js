// 終わりの画面：結果・閉校の理由・卒業した子の空・ここから生まれた塾・「もし、1つだけ変えていたら」・お金の行き先・記録
import * as D from './data.js'; import * as G from './engine.js'; import { standing } from './advise.js'; import { ym } from './whatif.js'; import { alive, night, sky } from './town.js'; import { factCard } from './u2.js';
import { esc, n0, man, dateOf, short, h2, cash0, debtOf, cashChart, sei, PT, staffFace } from './u.js';
export const RANK = [[55e6, '街でいちばん、灯りの多い塾'], [36e6, '席のあかない塾'], [22e6, '街のたよれる塾'], [11e6, '街の塾'], [0, '小さな灯り']];
export const rankOf = ys => RANK.find(r => ys >= r[0])[1];
/* 入ったお金と、出ていったお金 */
export function money(S) {
  const o = { open: S.open.sum, sales: 0, live: 0, prin: 0, tax: 0, once: 0, got: 0, koma: 0 }, ln = {}; for (const h of S.hist) { o.sales += h.sales; o.live += h.live; o.prin += h.prin; o.tax += h.tax + h.ct; o.koma += h.koma * 4.3; for (const [k, l, v] of h.line) (ln[k] ||= [l, 0])[1] += v; for (const [, v] of h.once) v < 0 ? o.once -= v : o.got += v; }
  const L = [['開校のお金', o.open], ...Object.values(ln), ['あなたの生活費', o.live], ['借金の返済', o.prin], ['税金', o.tax], ['買い物と、急な出費', o.once]].filter(x => x[1] > 0).sort((a, b) => b[1] - a[1]); return { ...o, ln, L, out: L.reduce((a, b) => a + b[1], 0) };
}
export function causes(S, w) {
  const H = S.hist, p = (...k) => k.reduce((a, x) => a + (w.ln[x]?.[1] || 0), 0) / Math.max(1, w.sales) * 100, c0 = cash0(S), av = H.reduce((a, h) => a + h.n0, 0) / H.length, per = w.sales / Math.max(1, H.reduce((a, h) => a + h.n0, 0)), need = H.reduce((a, h) => a + h.costs + h.live + h.prin, 0) / H.length / Math.max(1, per), R = [], open = S.rv.filter(r => r.op > 0 && r.st !== 'new').length;
  if (S.over.why === 'body') R.push([90, `2年半のあいだに3回、あなたが倒れました。体力が30より低い月が、${H.filter(h => h.hp < 30).length}か月ありました。`]);
  if (need > av * 1.04) R.push([(need / Math.max(1, av) - 1) * 55, `生徒は、平均で${Math.round(av)}人。続けるには、${Math.round(need)}人ほど必要でした。`]); if (c0 < 3e6) R.push([34 - c0 / 1.5e5, `開校に${man(w.open)}つかい、手元に${man(c0)}しか残っていませんでした。`]);
  const big = H.map(h => [h.out.length, h.m, h.n]).sort((a, b) => b[0] - a[0])[0]; if (big && big[0] >= 6 && big[0] > big[2] * .45) R.push([26 + big[0], `${dateOf(big[1])}に、${big[0]}人がいっせいに卒業しました。残ったのは、${big[2]}人でした。`]);
  const ask = H.reduce((a, h) => a + h.ask, 0), jn = H.reduce((a, h) => a + h.join.length, 0), qt = H.reduce((a, h) => a + h.quit.length, 0), cv = jn / Math.max(1, ask); if (ask > 15 && cv < .42) R.push([(.5 - cv) * 120, `体験に来た${n0(ask)}人のうち、入ってくれたのは${n0(jn)}人でした。`]); if (qt > jn * .45 && qt > 6) R.push([16 + qt / 3, `${jn}人が入るあいだに、${qt}人が、卒業の前にやめていきました。`]);
  const go = [...S.deshi.filter(d => d.took > 4).map(d => [d.name, d.took, 1]), ...H.flatMap(h => h.gone.filter(g => g.x && g.x.go > 4).map(g => [g.name, g.x.go, 0]))].sort((a, b) => b[1] - a[1])[0]; if (go) R.push([18 + go[1], go[2] ? `${sei(go[0])}先生が独立した時に、生徒が${n0(go[1])}人、ついて行きました。` : `${sei(go[0])}先生がやめた時に、生徒が${n0(go[1])}人、いなくなりました。`]);
  if (p('rent') > 22) R.push([p('rent') - 6, `売上100円に対して、家賃に${n0(p('rent'))}円かかっていました。`]); if (p('teach', 'sei', 'bonus') > 48) R.push([p('teach', 'sei', 'bonus') - 32, `売上100円に対して、先生の給料に${n0(p('teach', 'sei', 'bonus'))}円かかっていました。`]); if (p('promo', 'por') > 12) R.push([p('promo', 'por') - 3, `売上100円に対して、生徒集めに${n0(p('promo', 'por'))}円かかっていました。`]);
  const sh = H.filter(h => h.cap.short > .1).length; if (sh > 5) R.push([14 + sh, `教える人が足りない月が、${sh}か月ありました。`]); const wt = H.reduce((a, h) => a + (h.wait || 0), 0); if (wt > 8) R.push([13 + wt / 3, `席か先生が足りず、入りたいと言った${n0(wt)}人を、受け入れられませんでした。`]); if (open > 1) R.push([11 + open * 2, `近くに、新しい塾が${open}か所できました。`]);
  return R.sort((a, b) => b[0] - a[0]).slice(0, 3).map(x => x[1]);
}
const isPR = t => /トリニアス|長澤| prime/.test(t);
export function wiHtml(S, W) {
  const end = S.over.why === 'end', ot = w => end ? `通帳の残りが ${man(w.cash)}` : w.end ? '10年、つぶれなかった' : `${ym(w.m - S.m)} 長くもった`, sb = w => end ? `実際は${man(S.cash)}` : w.end ? `卒業した子 ${n0(w.gr)}人` : `${ym(w.m)}で閉校（実際は${ym(S.m)}）`;
  if (!W.length) return `<li><i>✓</i><div><p>${end ? `${W.tried}通り変えてみましたが、あなたのやり方を上回るものは、ありませんでした。` : '判断を1つ変えただけでは、結果はほとんど変わりませんでした。いくつかを、合わせて変えてみましょう。'}</p></div></li>`;
  return W.map((w, i) => `<li><i>${i + 1}</i><div><p>${esc(w.t)}${isPR(w.t) ? '<i class="prl">PR</i>' : ''}</p><b>${ot(w)}</b><small>${sb(w)}${isPR(w.t) ? '<br>ゲームの中の計算です。実際の成果を約束するものではありません。' : ''}</small></div></li>`).join('') + (W.all && W.all.n > 1 && (end ? W.all.cash > W[0].cash : W.all.end || W.all.m > W[0].m) ? `<li class="all"><i>＋</i><div><p>上の${W.all.n}つを、ぜんぶやっていたら</p><b>${ot(W.all)}</b><small>${sb(W.all)}</small></div></li>` : '');
}
/* あかりのその後（1＝この塾の社員／2＝よその世界へ／3＝学校の先生に） */
function akariEnd(S) {
  const a = G.akari(S), g = S.grad.find(x => x.sp === 'akari'), t = S.staff.find(s => s.akari), k = S.flags.aksuc; if (!a && !g && !t) return '';
  const [f, x] = k === 1 ? ['ak_5', S.over.why === 'end' ? 'はじめての生徒だったあかりさんは、いま、この塾の先生です。だれよりも早く来て、教室の灯りをつけています。' : 'はじめての生徒だったあかりさんは、さいごの日まで、この塾の先生でした。だれよりも早く来て、教室の灯りをつけていました。'] : k === 3 ? ['ak_5', 'はじめての生徒だったあかりさんは、学校の先生になりました。机の灯りの写真を、いまも手帳にはさんでいるそうです。'] : k === 2 ? ['ak_5', 'はじめての生徒だったあかりさんは、街を出て、はたらいています。帰ってくるたびに、教室の窓を見に来るそうです。'] : t ? ['ak_4', S.over.why === 'end' ? 'はじめての生徒だったあかりさんは、大学に通いながら、この教室で教えています。' : 'はじめての生徒だったあかりさんは、さいごの日まで、大学に通いながら、この教室で教えていました。'] : g ? ['ak_3', `はじめての生徒だったあかりさんは、${g.y}年の春に、ここを卒業しました。`] : ['ak_1', S.over.why === 'end' ? 'はじめての生徒のあかりさんは、いまも、いつもの席にいます。' : 'はじめての生徒のあかりさんは、さいごの日まで、いつもの席にいました。'];
  return `<div class="ake">${PT(f, 'xl')}<p>${x}</p></div>`;
}
export function overHtml(S, U, rec) {
  const w = money(S), end = S.over.why === 'end', ys = G.yearSales(S), n = alive(S), z = S.mk.nR + S.mk.oth, dead = S.rv.filter(r => r.st === 'closed').length, T = standing(S), ds = S.deshi, op = ds.filter(d => d.st === 'open'), c = end ? [] : causes(S, w), gr = S.grad.length, ps = S.grad.filter(g => g.ps === 1).length;
  return `<div class="pg fin">${end ? `<h1>10年、<br>教室の灯りを、<br>ともしつづけました。</h1>` : `<div class="hin"><h2>閉校のお知らせ</h2><p>${esc(G.nm(S))}は、<br>${dateOf(S.m - 1)}で、教室を閉じました。<br>通ってくれたみなさん、<br>ありがとうございました。</p></div><h1>${esc(G.nm(S))}は、<br>${ym(S.m)}で閉校しました。</h1>`}<p class="nz">${esc(S.mk.pref)} ${esc(short(S.mk.name))}・${D.LOCS[S.cfg.loc].n}・机${S.shop.desk}台</p>
<div class="two"><div><div class="mt16">ここから、卒業した子</div><div class="huge">${n0(gr)}<i>人</i></div></div><div><div class="mt16">${end ? '10年目の売上' : '残った借金'}</div><div class="huge ${end ? '' : 'r'}">${n0((end ? ys : debtOf(S)) / 1e4)}<i>万円</i></div></div></div>${end ? `<p class="b7">「${rankOf(ys)}」</p>` : ''}${akariEnd(S)}${sky(S)}
${ds.length ? h2('ここから生まれた塾', `${ds.length}か所`) + ds.map(d => `<div class="shopit ${d.st === 'open' ? 'on' : ''}">${PT(staffFace(d), 's')}<div><b>${esc(d.shop)}</b><br><span class="nz">${esc(sei(d.name))}先生・${dateOf(d.m)}に独立。${d.st === 'open' ? `いま生徒 約${n0(d.fans)}人` : `${dateOf(d.cl)}に閉校`}</span></div></div>`).join('') + (op.length && !end ? '<p class="le">この教室はなくなっても、あなたの教え方は、この街に残りました。</p>' : '') : ''}
${c.length ? h2('閉校の理由') + `<ul class="why">${c.map(x => `<li>${x}</li>`).join('')}</ul>` : ''}
${h2(end ? 'もし、1つだけ変えていたら' : '何をしておけば、よかったか')}<p class="le">同じ街・同じ運のまま、判断を1つだけ変えて、最初から計算し直しました。</p><ul class="wi" id="wi">${U.wi ? wiHtml(S, U.wi) : '<li><i>…</i><div><p>計算し直しています <span id="wip"></span></p></div></li>'}</ul>
${h2('街の塾は、こうなった')}${night(S, { sm: 1 })}<div class="bgs"><div><small>この${ym(S.m)}で、閉まった塾</small><b>${dead}<i>か所</i></b><em>名前の分かっている塾のうち</em></div><div><small>いま通える所にある塾</small><b>${n0(n)}<i>か所</i></b><em>始まりは${n0(z)}か所</em></div></div>
<div class="kv"><div>教えたコマ<b>のべ${n0(w.koma)}コマ</b></div><div>第1志望に合格<b>${n0(ps)}人</b></div><div>近くの塾の中の順番<b>${end ? T.rank + '位' : '−'}</b></div><div>通帳の残り<b class="${S.cash < 0 ? 'r' : ''}">${man(S.cash)}</b></div></div>
${h2(`${end ? '10年' : ym(S.m)}で出ていったお金`, `合わせて${man(w.out)}`)}<div class="hb">${w.L.slice(0, 10).map(([l, v]) => `<span>${esc(l)}</span><span><i style="width:${v / w.L[0][1] * 100}%"></i></span><b>${man(v)}</b>`).join('')}</div>
${h2('通帳の動き')}${cashChart(S, { all: 1 })}${end ? factCard('kieru5') + factCard('kodomo10') : factCard('tousan') + factCard('kyuhaigyou')}
${h2('あなたの記録', 'この端末の中だけに残ります')}${rec}
<div class="bt"><button class="go" data-a="again">同じ街で、もう一度</button><button class="sub" data-a="setup">べつの街で開く</button><button class="sub" data-a="share|x">結果をXで教える</button><button class="sub" data-a="share|copy">結果をコピーする</button></div></div>`;
}
