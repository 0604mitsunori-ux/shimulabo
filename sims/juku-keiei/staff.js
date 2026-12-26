// 先生のページ：1週間のコマを、だれが教えるか・先生・募集・はたらきやすさ／あなたの体力・学び
import * as D from './data.js'; import * as G from './engine.js'; import { signInd, lean } from './advise.js'; import { factCard } from './u2.js';
import { esc, n0, yen, man, pct, cl, last, PT, ownerFace, staffFace, moodOf, seg, stp, h2, bar, ymN, sei } from './u.js';
export const RC = { me: '#24427c', uni: '#6f9ad8', vet: '#b0673a', sei: '#3f7a5e', cover: '#24427c' };
const RN = { uni: '大学生', vet: 'もと先生', sei: '社員' };
/* 1週間のコマ。四角1つが、1コマ（80分） */
export function komaGrid(S) {
  const c = G.capacity(S), need = c.need, L = []; let rest = need; const put = (k, n) => { const v = Math.min(rest, n); if (v > .05) { L.push([k, v]); rest -= v; } return n - v; };
  const by = { uni: 0, vet: 0, sei: 0 }; for (const s of G.crew(S)) by[s.role] += c.per.find(x => x.id === s.id).c; let free = put('me', c.ownC); for (const k of ['sei', 'vet', 'uni']) free += put(k, by[k]); put('cover', c.cover); const short = Math.max(0, rest); if (short > .3) L.push(['short', short]);
  const tot = Math.max(need, 1) + free, u = tot > 150 ? 4 : tot > 72 ? 2 : 1; let cells = ''; let ac = 0, at = 0; for (const [k, v] of L) { ac += v; while (at < Math.round(ac / u)) { cells += `<i class="k-${k}"></i>`; at++; } } if (!need) cells = ''; const em = Math.round(free / u); cells += '<i class="k-free"></i>'.repeat(cl(em, 0, 40));
  const lg = [['me', 'あなた', RC.me], ['sei', '社員の先生', RC.sei], ['vet', 'もと先生', RC.vet], ['uni', '大学生の先生', RC.uni]].filter(x => L.some(l => l[0] === x[0]));
  return `<div class="kom"><div class="kg" role="img" aria-label="1週間に${Math.round(need)}コマ。足りないのは${Math.round(short + c.cover)}コマ">${cells}</div><div class="lgd">${lg.map(([k, t]) => `<span><i class="k-${k}"></i>${t} ${Math.round(L.find(l => l[0] === k)[1])}</span>`).join('')}${c.cover > .3 ? `<span><i class="k-cover"></i>あなたが、無理して入る ${Math.round(c.cover)}</span>` : ''}${short > .3 ? `<span class="r b7"><i class="k-short"></i>教える人がいない ${Math.round(short)}</span>` : ''}${free > 1 ? `<span><i class="k-free"></i>手があいている ${Math.round(free)}</span>` : ''}</div>${u > 1 ? `<p class="s nz">四角1つが、${u}コマぶんです。</p>` : ''}</div>`;
}
/* この先の4か月：いるコマと、いる先生 */
export function ahead(S) {
  const R = [0, 1, 2, 3].map(i => { const mo = (G.month(S.m) - 1 + i) % 12 + 1, c = G.capacity(S, mo); return { mo, need: c.need, own: c.ownC, st: c.stC, km: c.km }; }), mx = Math.max(...R.map(r => Math.max(r.need, r.own + r.st)), 1);
  return `<div class="ahd">${R.map((r, i) => { const h = r.own + r.st, ng = r.need > h * 1.03 + .4; return `<div class="${ng ? 'ng' : ''}"><span>${i ? '' : '<em>今月</em>'}${r.mo}月${r.km ? '<small>講習</small>' : ''}</span><div class="ab"><i class="o" style="--w:${r.own / mx * 100}%"></i><i class="t" style="--w:${r.st / mx * 100}%;--x:${r.own / mx * 100}%"></i><u style="--x:${r.need / mx * 100}%"></u></div><b>${ng ? `<span class="r">${Math.round(r.need - h)}コマ足りない</span>` : 'だいじょうぶ'}</b></div>`; }).join('')}<p class="s nz">棒は、教えられるコマ（こい色があなた、うすい色が先生たち）。赤い線は、その月に必要なコマ。生徒の数が、いまのままの場合です。</p></div>`;
}
/* 先生のひとこと */
const SAYU = ['人に教えるのは、はじめてです', '中学のとき、塾の先生に助けてもらいました', '前の塾は、準備の時間に給料が出ませんでした', 'テストの前の週は、休めますか', '', '求人の文と、ほんとうの条件は同じですか', '小さい子に、すぐ好かれるほうです', '学校の先生になりたくて、応募しました'];
const SAYV = ['学校をやめても、教えることは、やめられなくて', '夕方の3時間だけなら、はたらけます', 'いまの入試を、もう一度勉強しています', '子育てが、ひと段落しました', 'ゆっくりな子を、待つのが得意です', '前の塾は、準備の時間に給料が出ませんでした', '求人の文と、ほんとうの条件は同じですか', '字が大きい、とよく言われます'];
const SAYS = ['いつか、自分の教室を持ちたいんです', '前の会社は、夜の11時まででした', '面談には、自信があります', '教えるより、教室を動かすほうが得意です', '社会保険は、ありますか', 'クラスで教えるのも、1人ずつも、できます', '合格の電話を、また聞きたいんです', '日曜は、休めますか'];
const sayOf = c => c.src === 'oshiego' ? '先生。こんどは、わたしたちの番ですね' : c.role === 'sei' ? SAYS[c.say] : c.role === 'vet' ? SAYV[c.say] : SAYU[c.say] || (c.sub === '理系' ? '数学と理科なら、まかせてください' : '英語と国語なら、まかせてください');
const COND = { high: '時給を高めに', few: '週に1日か2日だけ', club: '部活のある週は、休みたい' }, SRC = { dai: '大学の掲示板から', site: '求人サイトから', hai: '求人サイトから', agent: '人材紹介から', friend: 'うちの先生の紹介', oshiego: '3年前に卒業した、教え子' };
const FN = { pay: '時給（給料）', prep: '準備の時間に払うか', shift: 'テストの月の休み', rep: 'はたらきやすさの評判', place: 'この街の大学生・はたらく人', look: '教室とネットでの印象', month: '応募が来る季節か', soc: '社会保険', rival: 'ほかの塾の求人', year: '年々へる、はたらき手' };
const wageS = (s, w = s.wage) => s.role === 'sei' ? `月給 <b>${man(w)}</b>` : `時給 <b>${n0(w)}円</b>`;
const tag = s => `${s.role === 'uni' ? `大学${s.yr}年・${s.sub}` : s.role === 'vet' ? `もと先生・${s.sub}` : s.boss ? '教室長' : '社員の先生'}`;
function team(S, U) {
  const P = S.pol, L = S.leaving && S.staff.find(s => s.id === S.leaving.id), solo = D.LOCS[S.cfg.loc].solo, ln = lean(S), c = G.capacity(S);
  return h2('1週間の授業を、だれが教える？', `いまの生徒で、週に${Math.round(c.need)}コマ`) + (S.st.length ? komaGrid(S) + h2('この先の4か月') + ahead(S) : '<p class="le">生徒が来ると、ここに1週間のコマが並びます。</p>')
    + (L ? `<div class="vac"><div><b>${esc(L.name)}先生の、最後の日まで</b><span>${S.leaving.at > S.m ? `<em>${S.leaving.at - S.m}</em>か月` : 'あと少し'}</span></div><p>受けもっている生徒は、${G.kidsOf(S, L.id).length}人です。次の先生を、1人ずつ決めておきましょう。</p></div>` : '')
    + (ln && ln.n >= 6 ? ifGo(S, ln) : '')
    + (S.cand.length ? h2('応募が来ています', '返事は、今月のうちに') + S.cand.map(x => candCard(S, x)).join('') : '') + (S.said ? `<p class="sd ${S.said.ok ? 'ok' : 'no'}">${S.said.ok ? `${esc(S.said.name)}さんは、「よろしくお願いします」と言ってくれました。${S.said.role === 'sei' ? '来月から来ます。' : ''}` : `${esc(S.said.name)}さんからは、「ほかに決まりました」と電話がありました。`}</p>` : '')
    + h2('先生', S.staff.length ? `${S.staff.length}人` : '') + (S.staff.length ? S.staff.map(s => person(S, s, U)).join('') : '<p class="le">まだ、あなた1人です。</p>')
    + h2('募集') + ['uni', 'vet', ...(solo ? [] : ['sei'])].map(k => hireBox(S, U, k)).join('') + (solo ? '<p class="s nz">自宅の教室でやとえる先生は、1人までです。</p>' : '') + factCard('jikyu')
    + h2('はたらきやすさ', `いまの評判 ${Math.round(S.wr)}／100`) + `<div class="wr"><i style="left:${S.wr}%"></i></div>
<div class="fr"><label>授業の準備と、報告書の時間</label>${seg(D.PREP.map((p, i) => [i, p.n, p.d]), P.prep, 'pol|prep', 'tall')}</div><div class="fr"><label>テストと帰省の月</label>${seg([[1, '休んでもらう', '先生が長く続く。そのかわり、人が足りなくなる'], [0, '来てもらう', '人は足りる。やめる先生がふえる']], P.shift, 'pol|shift', 'tall')}</div><div class="fr"><label>1人ずつと話す</label>${seg([[0, 'しない', ''], [1, '毎月する', '体力 −2.5・やる気が上がる']], P.meet, 'pol|meet')}</div><div class="fr"><label>先生が足りないとき</label>${seg([[1, '新しい子に、待ってもらう', 'いまいる子を守る'], [0, 'すぐ入ってもらう', '授業が、お休みになることがある']], P.wait, 'pol|wait', 'tall')}</div>
${S.staff.some(s => s.role === 'sei') ? `<div class="fr"><label>社員の賞与</label>${seg([[0, 'ふつうに出す', '7月と12月'], [1, '出さない', 'やめる人がふえる']], P.nobonus ? 1 : 0, 'pol|nobonus')}</div>` : ''}<div class="fr"><label>社会保険</label>${G.socOn(S) ? `<p class="nz"><b>入っている</b>　社員の給料の15.7％を、塾が足して払う。${S.flags.corp ? '会社なので、必ず入る。' : ''}いちど入ると、かんたんにはやめられない。</p>` : seg([[0, '入らない', '個人で、社員が4人までなら選べる'], [1, '入る', '社員の応募がふえる']], 0, 'pol|soc')}</div>${factCard('junbi')}${factCard('hitode')}`;
}
/* もし、この先生が近くに塾を開いたら */
function ifGo(S, { s, n }) {
  const p = .46 * (S.pol.men > 1 ? .8 : 1) * (.7 + .006 * (s.skill - 50) + (s.mood > 60 ? .1 : 0)), go = Math.round(cl(p, 0, .8) * n), nm = esc(sei(s.name)), sg = s.ind >= 50 ? signInd(s) : '', fee = S.st.length ? S.st.reduce((a, k) => a + G.monthFee(S, k.gr, k.k), 0) / S.st.length : 0;
  return `<div class="ifg"><h3>もし、${nm}先生が、近くに塾を開いたら</h3><p class="le">${nm}先生が受けもつ<b>${n}人</b>のうち、<b class="r">約${go}人</b>が、ついて行くかもしれません。月謝にして、毎月 約${man(go * fee)}です。</p><div class="spl" role="img" aria-label="残る${n - go}人、ついて行く${go}人"><i class="k" style="width:${(n - go) / n * 100}%"></i><i class="g" style="width:${go / n * 100}%"></i></div><div class="spk3"><span><b class="k">${n - go}人</b>うちに残る</span><span><b class="g">${go}人</b>ついて行く</span></div>${sg ? `<p class="sgn">${nm}先生は、最近<b>${sg}</b>。</p>` : '<p class="s nz">あなたが、おうちの人と毎月話していると、残る子がふえます。</p>'}</div>`;
}
/* 上乗せの選択肢：見こみが1.5％より上がるものだけ */
const offers = (S, c, op) => { const L = []; for (const a of op) { const y = G.yes(S, c, a); if (!L.length || y - L[L.length - 1][1] >= .015) L.push([a, y]); } return L; };
function candCard(S, c) {
  const op = offers(S, c, c.role === 'sei' ? [0, 10000, 20000, 30000] : [0, 50, 100, 200]), pay = c.role === 'sei' ? '月給' : '時給', one = op.length < 2;
  return `<div class="cd"><div class="hd2">${PT(staffFace(c))}<div class="x"><b class="n">${esc(c.name)}</b>　${c.age}歳　<em class="tg">${tag(c)}</em><br><span class="nz">${SRC[c.src] || ''}${c.role !== 'uni' ? `・教えて${Math.max(1, Math.round(c.yrs))}年` : ''}</span><br>${bar('教える腕', c.skill)}${bar('話す力', c.talk)}${bar('ネット', c.web * 100)}<q>${sayOf(c)}</q>${c.cond ? `<p class="s"><b>希望：${c.cond === 'high' && c.role === 'sei' ? '月給を高めに' : COND[c.cond]}</b></p>` : ''}</div></div>
<p class="s">${wageS(c)}・週に${c.k}コマ${c.fee ? `　＋　紹介会社への手数料 <b class="r">${man(c.fee)}</b>` : ''}</p>
<div class="ofr"><small>${one ? `この${pay}で、来てほしいと伝える？` : `${pay}をいくら上乗せして、来てほしいと伝える？`}</small>${op.map(([a, y]) => `<button data-a="take|${c.id}|${a}"><b>${a ? '＋' + (c.role === 'sei' ? man(a) : a + '円') : one ? 'たのむ' : 'そのまま'}</b><i style="--w:${y * 100}%"></i><span>${pct(y)}</span></button>`).join('')}</div><button class="lk s" data-a="no|${c.id}">見送る</button></div>`;
}
function person(S, s, U) {
  const [mi, md] = moodOf(s.mood), wn = G.wageNow(S, s.role, s.yrs), lo = s.wage < wn * .97, nxt = s.start > S.m, n = G.kidsOf(S, s.id).length, mo = G.month(S.m), gl = s.role === 'uni' ? (4 - s.yr) * 12 + (3 - mo + 12) % 12 : 99, off = S.flags['off_' + s.id] > S.m, sg = s.role !== 'uni' && s.ind >= 50 ? signInd(s) : '', bossOk = s.role === 'sei' && !nxt && !S.staff.some(z => z.boss);
  return `<div class="pr ${s.mood < 40 ? 'bad' : ''}" id="pr_${s.id}">${PT(staffFace(s))}<div class="x"><b class="n">${esc(s.name)}</b>　${s.age}歳　<em class="tg t_${s.role}">${tag(s)}</em>${s.akari || s.raised ? '<em class="tg oshi">教え子</em>' : ''}${nxt ? '<em class="tg">来月から</em>' : ''}<br><span class="nz">${wageS(s)}${lo ? '<span class="r">（まわりより安い）</span>' : ''}・週に${s.k}コマ・受けもつ子 <b>${n}人</b></span>${off ? `<br><span class="s r">いまは、お休み中</span>` : ''}${gl < 13 ? `<br><span class="s ${gl < 7 ? 'r b7' : ''}">大学を卒業するまで、あと${gl ? gl + 'か月' : 'わずか'}</span>` : ''}<br>${bar('教える腕', s.skill)}${bar('話す力', s.talk)}${bar('ネット', s.web * 100)}${bar('やる気', s.mood, s.mood < 43 ? 'lo' : '')}<span class="md m${mi}">${md}</span>${sg ? `<p class="sgn">${sg}</p>` : ''}<div class="f"><button class="sub" data-a="raise|${s.id}|${s.role === 'sei' ? 10000 : 50}">${s.role === 'sei' ? '月給を1万円上げる' : '時給を50円上げる'}</button>${bossOk ? `<button class="sub" data-a="boss|${s.id}">教室長にする（月 ＋3万円）</button>` : ''}<button class="lk s" data-a="fire|${s.id}">${U.fire === s.id ? `もう一度押すと、やめてもらう（${s.role === 'sei' ? '1か月分の給料を払う・' : ''}受けもつ${n}人が、ゆれる）` : 'やめてもらう'}</button></div></div></div>`;
}
const HN = { dai: ['大学の掲示板', '0円'], site: ['求人サイト', '月2万5千円'], hai: ['目立つ枠', '月7万円'], agent: ['人材紹介', '決まると約80万円'] };
function hireBox(S, U, k) {
  const R = D.ROLES[k], h = S.pol.hire[k], n = S.staff.filter(s => s.role === k).length, w = S.pol.w[k], mw = G.wageNow(S, k), f = S.fun?.[k], op = U.hire === k, P = G.pull(S, k), bad = Object.entries(P).filter(x => Math.abs(x[1] - 1) > .03).sort((a, b) => a[1] - b[1]), O = Object.keys(D.HIRE).filter(x => D.HIRE[x].p[k]), hr = k !== 'sei', wv = v => hr ? n0(v) + '円' : man(v);
  return `<div class="hb2 ${h !== 'off' ? 'on' : ''} ${op ? 'op' : ''}"><button class="h" data-a="hbox|${k}" aria-expanded="${op}"><b>${R.n}</b><small>いま${n}人${h !== 'off' ? `・${D.HIRE[h].n}で募集中` : ''}</small>${f && h !== 'off' ? `<span class="fn">見た <b>${f.seen}</b> → くわしく <b>${f.open}</b> → 応募 <b class="${f.n ? '' : 'r'}">${f.n}</b></span>` : ''}<u></u></button>${op ? `<div class="bd"><p class="le">${R.d}</p>
${seg([['off', '募集しない', ''], ...O.map(x => [x, ...HN[x]])], h, 'hire|' + k, 'n4')}${h !== 'off' ? `<p class="le">${D.HIRE[h].d}。</p>` : ''}
<div class="fr"><label>出す${hr ? '時給' : '月給'}</label>${stp(wv(w), 'offer|' + k, hr ? 20 : 5000)}<span class="nz s">この街のめやすは 約${wv(Math.round(mw / (hr ? 10 : 1000)) * (hr ? 10 : 1000))}${w > mw * 1.02 ? `・<b>${wv(w - mw)}高い</b>` : w < mw * .98 ? `・<b class="r">${wv(mw - w)}安い</b>` : ''}</span></div>
${f && h !== 'off' ? `<div class="fun"><div><b>${n0(f.seen)}</b><small>求人を見た人</small></div><i></i><div><b>${n0(f.open)}</b><small>くわしく見た人</small></div><i></i><div class="${f.n ? '' : 'z'}"><b>${f.n}</b><small>応募した人</small></div></div><p class="s nz">募集して${f.mon}か月目</p>` : ''}
<p class="b7 mt8">応募の来やすさに、効いているもの</p><div class="pul">${bad.map(([q, v]) => `<span>${FN[q]}</span><i class="${v < 1 ? 'm' : 'p'}" style="--w:${Math.min(48, Math.abs(v < 1 ? 1 - v : v - 1) * 62)}%"></i><b class="${v < 1 ? 'r' : ''}">×${v.toFixed(2)}</b>`).join('')}</div></div>` : ''}</div>`;
}
/* ── あなた ── */
function mine(S) {
  const P = S.pol, hp = G.hpPlan(S), o = S.own, rows = [], VB = /（業者と打ち合わせ）$/;
  for (const x of hp.it) { const g = VB.test(x[0]) && rows.find(r => r.g); if (g) { g[1] = Math.round((g[1] + x[1]) * 10) / 10; g.g++; } else rows.push(Object.assign([...x], { g: VB.test(x[0]) ? 1 : 0 })); }   // 業者との打ち合わせは、1行にまとめる
  const mx = Math.max(...rows.map(x => Math.abs(x[1])), 1), left = 6 - (S.m - (S.flags.rest ?? -9)), kmo = D.KOMA[G.month(S.m)] >= 5, down = (S.sick || []).filter(x => x > S.m - 30).length;
  return h2('あなたの体力', '毎月、体力をつかって教えます') + `<div class="me1">${PT(ownerFace(S))}<div class="x"><div class="hpb"><b class="${o.hp < 30 ? 'r' : ''}">${Math.round(o.hp)}</b><span>→ 来月 <em class="${hp.end < 25 ? 'r' : ''}">${Math.round(hp.end)}</em></span></div><div class="hpl">${rows.map(({ 0: t, 1: n, g }) => `<span>${(g > 1 ? `業者との打ち合わせ（${g}件）` : esc(t)).replace(/（[^）]*）$/, '<em>$&</em>')}</span><i class="${n > 0 ? 'p' : ''}" style="--w:${Math.abs(n) / mx * 100}%"></i><b>${n > 0 ? '＋' : '−'}${Math.abs(n)}</b>`).join('')}</div></div></div>
${down ? `<p class="r b7">この2年半で${down}回、倒れています。3回目になると、塾を続けられません。</p>` : ''}
<h3 class="mt16">あなたが教える量</h3>${seg(D.MEKOMA.map((k, i) => [i, k.n, k.d]), P.me, 'pol|me', 'n4 tall')}
<div class="rest"><div><b>まとめて休む</b><small>体力 ＋24。その月は、授業が2割ほどへる</small></div><button class="sub" data-a="rest"${left > 0 || kmo ? ' disabled' : ''}>${left > 0 ? `あと${left}か月は休めない` : kmo ? '講習の月は休めない' : '1週間、休む'}</button></div>
<div class="fr"><label>夜10時の電話</label>${seg([[1, '出る', 'おうちの人が、安心する'], [0, '出ない', '体力が、へりにくい。「朝にかけます」と、貼っておく']], P.tel, 'pol|tel')}</div>
<div class="fr"><label>お金の計算</label>${seg([[1, '税理士に', '月2万円'], [0, '自分で', '体力 −3']], P.acct, 'pol|acct')}</div>
${h2('腕と、人がら')}<div class="abi">${[['教える腕', o.skill, '生徒ののび・満足'], ['話す力', o.talk, '体験から入る人・やめない人'], ['人をまとめる力', o.mng * 100, '先生の育ち方・続き方'], ['ネットの腕', o.web * 100, '自分でやる生徒集め'], ['名前の知られ方', S.fame * 100, '紹介・検索・AI・求人']].map(([l, v, d]) => `<div><span>${l}<small>${d}</small></span><i style="--w:${cl(v, 0, 100)}%"></i><b>${Math.round(v)}</b></div>`).join('')}</div>
<div id="crs"></div>${h2('学びに行く', S.proj.length ? `受けている最中 ${S.proj.length}つ（同時に2つまで）` : '同時に2つまで')}${Object.keys(D.COURSE).map(k => crs(S, k)).join('')}${factCard('kodomo_mamoru')}
${h2('毎月、つづけること')}${Object.keys(D.STUDY).map(k => stud(S, k)).join('')}`;
}
function stud(S, k) {
  const A = D.STUDY[k], on = S.pol.st[k], paid = S.flags['in_' + k];
  return `<div class="shopit ${on ? 'on' : ''}"><div><b>${A.n}</b>${on ? `<em class="tg">${ymN(Math.max(1, S.m - on.since))}</em>` : ''}<br><span class="nz">${A.d}</span><br><span class="s">${A.once && !paid ? `はじめに${man(A.once)}・` : ''}${A.mon ? `毎月 ${n0(A.mon)}円・` : ''}体力 ${A.hp < 0 ? '＋' + -A.hp : '−' + A.hp}</span></div><button class="sub" data-a="st|${k}"${!on && A.once && !paid && S.cash < A.once ? ' disabled' : ''}>${on ? 'やめる' : 'はじめる'}</button></div>`;
}
function crs(S, k) {
  const C = D.COURSE[k], done = S.own.u[k], p = S.proj.find(p => p.k === k), poor = S.cash < C.cost;
  return `<div class="shopit ${done ? 'done' : p ? 'on' : ''}"><div><b>${C.n}</b>${done ? '<em class="tg">修了</em>' : ''}<br><span class="nz">${C.d}</span><br><span class="s">${man(C.cost)}・${C.mon}か月・体力 −${C.hp}</span>${p ? `<span class="prg" style="--w:${cl(100 - (p.end - S.m) / C.mon * 100, 4, 100)}%"></span>` : ''}</div>${done ? '' : `<button class="sub" data-a="crs|${k}"${p || poor || S.proj.length > 1 ? ' disabled' : ''}>${p ? `あと${p.end - S.m}か月` : poor ? 'お金がたりない' : S.proj.length > 1 ? '同時に2つまで' : '申しこむ'}</button>`}</div>`;
}
export function pStaff(S, U) { const c = U.ss || 'team'; return `<div class="stb">${[['team', '先生と、募集'], ['me', 'あなたの体力と、学び']].map(([k, t]) => `<button data-a="ss|${k}" aria-pressed="${c === k}">${t}</button>`).join('')}</div>` + (c === 'me' ? mine(S) : team(S, U)); }
