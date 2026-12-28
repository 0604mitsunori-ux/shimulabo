// 店の名前を決める画面と「名前の見え方」。順位は、ゲームの計算と同じ式で出す（engine.js の nameRank・nameOf）
import * as D from './data.js'; import * as G from './engine.js'; import { SEGN, nameOf } from './namae.js'; import { townWord } from './namae-core.js';
import { esc, n0, cl, PT, yen, man, sec, h3 } from './u.js'; import { factCard } from './u2.js';
const NICK = ['どんぐり', 'てくてく', 'よいしょ', 'こつこつ', 'ひだまり', 'そらまめ', 'からころ', 'あしぶみ', 'のびのび', 'とことこ', 'ふたこぶ', 'ぽかぽか', 'くまのこ', 'つくし', 'いっぽ', 'もくもく', 'ゆきんこ', 'たんぽぽ'], len = s => [...s].length, sp = (...L) => L.map(t => `<span>${t}</span>`).join('');
/* 長澤さんの案：街の名前・ジム・呼び名 を、形を変えて4つ */
export function ideas(mk, seed, cur) {
  const t = townWord(mk.name), N = cur ? nameOf(cur, mk) : null, own = N?.core && len(N.core) <= 6 && !N.ad && !N.ng.length && !N.M.hard.length ? N.core : '', a = NICK[seed % NICK.length], b = NICK[(seed * 7 + 5) % NICK.length], k = own || a, k2 = b === k ? NICK[(seed + 3) % NICK.length] : b, L = [`${t} ${k}ジム`, `${k2}フィットネス`, `${k}ジム`, `${t}トレーニング ${k2}`, `はじめてジム ${k2}`, `${k2}ジム ${t}`, `${k}スポーツクラブ`], r = seed % 3;
  return [...new Set([L[0], L[1 + r], L[3 + r], L[(r + 5) % 7], ...L])].filter(x => len(x) <= G.NMAX && x !== cur).slice(0, 4);
}
export const autoName = (mk, seed) => { const L = ideas(mk, seed, ''); return L[seed % 2 ? 0 : 1] || 'どんぐりジム'; };
export const nameNg = (mk, name) => nameOf(name, mk).ng;
/* 長澤さんのひとこと。大事な順に、2つまで */
export function say2(N, mk) {
  const t = townWord(mk.name), L = [], of = k => N.seg.filter(s => s[1] === k).map(s => s[0]), city = `『${t} ジム』`, J = x => x.join('」「');
  if (N.ng.length) { const g = N.ng.join(''); L.push([4, `「${J(N.ng)}」は、名前に入れられません。`, /治|医療|病院|くりにっく|クリニック|診療|clinic/i.test(g) ? 'ジムは、病院ではありません。病気やけがのことは、約束できません。' : /整体|接骨|整骨/.test(g) ? '資格のいる店と、まちがえられてしまいます。' : /立|営|公|政府|認可/.test(g) ? '市や国の施設と、まちがえられてしまいます。' : /kg|きろ|キロ/i.test(g) ? '体がどう変わるかは、人によってちがいます。約束には、できません。' : '証拠のない「一番」や「かならず」は、法律で止められています。']); }
  if (N.ad) L.push([4, `「${J(of('a'))}」は、宣伝の言葉です。`, '地図にのせる名前には、入れられません。見つかると、地図から消されることがあります。']);
  if (N.M.hard.length) L.push([4, `「${N.M.hard.join('')}」は、読めない人が多い字です。`, '読めない名前は、友だちに教えられません。']);
  if (N.lie) L.push([4, `「${of('e').join('') || '駅'}」とありますが、ここは、駅の前ではありません。`, 'さがして来た人が、道でまよいます。']);
  if (N.tr < .85) L.push([3, 'これだけだと、ジムだと分かりません。', '「ジム」か「トレーニング」を、足しましょう。']);
  if (!N.core && !N.ng.length) L.push([3, 'まちがえにくい名前です。でも、おぼえてもらえません。', '口に出したくなる呼び名を、1つ足しましょう。']);
  if (N.ot) L.push([3, `「${of('o').join('')}」は、よその街の名前です。`, `${city}で調べた人に、出にくくなります。`]);
  if (N.g >= 3) L.push([3, `「${J(of('s'))}」をさがす人には、まっすぐ届きます。`, 'そのかわり、ほかの人は「自分の店ではないかな」と、通りすぎます。']);
  if (N.pl && N.tr >= .85 && N.core && !L.length) L.push([5, 'いい名前ですね。', `街の名前と、ジムと、呼び名。${city}で調べた人に、見つかりやすくなります。`]);
  if (N.all > 12) L.push([1, `${N.all}文字は、少し長いです。`, '電話で言うと、とちゅうで聞き返されます。']);
  if (!N.pl && !N.ot) L.push([1, `「${t}」を足すと、地図で上に出やすくなります。`, L.length ? '' : '呼び名は、おぼえやすくて、いいですね。'.slice(0, N.mm >= 56 ? 99 : 0)]);
  if (N.M.latin && L.length < 2) L.push([1, 'ローマ字だけの呼び名は、年配の人に読みにくいです。', '看板に、カタカナもそえましょう。']);
  return L.slice(0, 2);
}
/* 地図での強さ（56＝ふつうの名前） */
export const strength = N => N.ng?.length ? 4 : cl(56 + (N.pt?.gym || 0) * 3 + (N.pt?.osusume || 0) * .6, 4, 97);
/* 内側から光る看板：名前を部品に分けて、何の役目かを下に書く */
export const signHtml = N => `<div class="sgn${N.ng.length ? ' ng' : ''}"><div class="sgb" style="--n:${Math.max(7, N.all + N.seg.length * .4)}">${N.seg.map(s => `<span class="k_${s[1]}"><b>${esc(s[0])}</b><small>${s[1] === 'x' ? '× ' : s[1] === 'a' ? '！ ' : ''}${SEGN[s[1]]}</small></span>`).join('')}</div></div>`;
/* 長澤さんの名刺サイズの札（PR） */
export const NZ = (i, L, x = '') => `<div class="nzs">${PT('nz_' + i)}<div class="bb"><small class="nmw">コンサルタント 長澤（トリニアス）<i class="prl">PR</i></small>${L.map(a => `<p>${sp(`<b>${esc(a[1])}</b>`, esc(a[2] || ''))}</p>`).join('')}${x}</div></div>`;
/* まん中が「◯◯ジム」という、ふつうの名前。右ほど良い、左ほど悪い */
const dv = (t, x, v, d) => { const k = Math.abs(x) < .04 ? 0 : x > 0 ? 1 : -1, w = cl(Math.abs(x), 0, 1) * 50; return `<li class="${k > 0 ? 'u' : k < 0 ? 'd' : ''}"><span class="t">${t}</span><i class="tr" aria-hidden="true"><i style="${k < 0 ? `right:50%` : 'left:50%'};width:${k ? Math.max(3, w) : 0}%"></i></i><b>${k > 0 ? '▲' : k < 0 ? '▼' : '−'} ${v}</b><small>${d}</small></li>`; };
const pm = x => { const p = Math.round((x - 1) * 100); return p ? `${p > 0 ? '＋' : '−'}${Math.abs(p)}%` : 'ふつう'; }, lv3 = x => Math.abs(x) < .3 ? 'ふつう' : x >= 2.6 ? 'とても有利' : x > 0 ? '有利' : x <= -2.6 ? 'とても不利' : '不利';
function looks(N) {
  return `<ul class="dvs">${[
    dv('検索（文字の結果）', N.seo / 3, lv3(N.seo), N.pl ? '街の名前が入っていると、少し上がります。' : '街の名前が入っていません。'),
    dv('AIの答え', N.ai / 5, lv3(N.ai), !N.core ? '呼び名がないので、AIがほかの店とまぜてしまいます。' : N.tr < .85 ? '何の店か、名前からは分かりません。' : N.z > .2 ? 'ほかの店と、まちがえられにくい名前です。' : N.ai >= .3 ? '街の名前があるので、どこの店か分かります。' : N.ai <= -.3 ? 'ほかの店と、まぎれやすい名前です。' : 'ふつうの名前と、同じくらいです。'),
    dv('おぼえやすさ', (N.mm - 56) / 40, `${Math.round(N.mm)}点`, N.M.rep ? 'くり返しの音は、口に出しやすいです。' : N.mm >= 60 ? '1回聞いたら、のこる名前です。' : N.mm >= 44 ? 'ふつうの店は、56点です。' : 'つぎの日には、わすれられています。'),
    dv('友だちに紹介', (N.ref - 1) / .16, pm(N.ref), '名前を思い出せないと、紹介は起きません。'),
    dv('通りがかりの人', (N.walk - 1) / .16, pm(N.walk), N.tr < .85 ? '何の店か、外から分かりません。' : N.g >= 3 ? '「だれの店か」が決まっていて、ほかの人は通りすぎます。' : '看板を見て、ジムだと分かります。'),
  ].join('')}</ul>`;
}
export function judgeHtml(mk, name) {
  const { N, r } = G.nameRank(mk, name), ad = say2(N, mk), w0 = `${mk.short}ジム`;
  const row = q => { const d = q.a - q.b, p0 = N.pt[q.k] || 0; return `<div class="nmr"><span class="w">「${esc(G.wordName({ mk }, q.k))}」</span><span class="ldr" role="img" aria-label="${q.n}か所のうち、${q.b}番目">${Array.from({ length: q.n }, (_, i) => `<i class="${i + 1 === q.b ? 'me' : i + 1 === q.a ? 'was' : ''}"></i>`).join('')}</span><span class="v"><b class="${d < 0 ? 'r' : ''}">${q.b}番目</b><small>${d ? `ふつうなら ${q.a}番目` : Math.abs(p0) < .5 ? 'ふつうの名前と、同じ' : p0 > 0 ? '上の店との差が、ちぢむ' : '上の店との差が、ひらく'}</small></span></div>`; };
  return `${signHtml(N)}${NZ(ad[0]?.[0] ?? 2, ad)}${N.ng.length ? '' : `${h3('地図で調べると、何番目？', `近くの${r[0].n}か所のうち`)}${r.map(row).join('')}<p class="lg nml"><i class="me"></i>この名前<i class="was"></i>「${esc(w0)}」という、ふつうの名前</p>${h3('ほかの所での見え方', 'まん中が、ふつうの名前')}${looks(N)}<p class="nt">口コミ60件・★4.1の店で、名前だけを変えて、くらべました。このゲームの中の計算です。</p>`}`;
}
export const ideaHtml = (mk, k, cur) => `<span>長澤さんの案</span>${ideas(mk, k, cur).map(x => `<button data-a="nmset|${esc(x)}">${esc(x)}</button>`).join('')}<button class="lk" data-a="nmroll">べつの案</button>`;
const box = (id, i, v, ph, lb) => `<label class="nmin"><span class="vh">${lb}</span><input type="text" id="${id}" maxlength="${G.NMAX}" value="${esc(v)}" placeholder="${esc(ph)}" data-i="${i}" autocomplete="off" enterkeyhint="done"></label>`;
/* 名前には、きまりがある */
export const nameRule = () => `<div class="nmf"><p><b>地図の名前は、看板と同じ、本当の名前だけ。</b>${sp('宣伝の言葉を足すと、', '地図から消されることがあります', '（<a href="https://support.google.com/business/answer/3038177?hl=ja" target="_blank" rel="noopener">Googleのきまり</a>）。')}</p><p><b>「治る」「医療」は、使えません。</b>${sp('ジムは、病院ではないからです。', 'このゲームでも、', '使えない言葉が入ると、', '先に進めません。')}</p></div>`;
/* はじめの画面の、さいごの段 */
export function stName(U, C, s, row, pf, mk) {
  const nm = s.name || s.autoName;
  return sec('店の名前', `<p class="le">${sp(`${G.NMAX}文字まで。`, '看板と、入口と、', '地図に出ます。', '前の会社の名前は、', 'もう使えません。')}</p>${box('nm', 'name', s.name, s.autoName, '店の名前')}<div class="nmi" id="nmi">${ideaHtml(mk, s.nk ?? s.seed, nm)}</div><div id="nmv">${judgeHtml(mk, nm)}</div>`) + sec('名前のきまり', nameRule() + factCard('kensaku'));
}
/* ゲームの中で、名前を変える */
export const renOk = (S, v) => !!v && v !== G.nm(S) && !nameNg(S.mk, v).length && S.cash >= G.nameCost(S) && !(S.flags.ren > S.m - 6);
export function renameBox(S, U) {
  if (!S.cfg.nv) return ''; const c = G.nameCost(S), was = S.flags.ren, wait = was != null ? Math.max(0, was + 6 - S.m) : 0, v = U.rn ?? '', nm = G.nm(S), N = G.nameFx(S);
  if (!U.rno) return `<div class="rnb"><p class="now"><small>いまの名前</small><b>${esc(nm)}</b></p><dl><div><dt>地図での強さ</dt><dd>${Math.round(strength(N))}</dd></div><div><dt>おぼえやすさ</dt><dd>${Math.round(N.mm)}</dd></div><div><dt>通りで、伝わるか</dt><dd>${Math.round(N.tm)}</dd></div></dl><p class="nt">どれも、56点がふつうです。</p><button class="sub" data-a="rno"${wait ? ' disabled' : ''}>${wait ? `つぎに変えられるのは、${wait}か月後` : `店の名前を変える（${man(c)}）`}</button></div>`;
  const short$ = S.cash < c;
  return `<div class="rnb op"><p class="le">${sp('看板・入口・会員カード。', `ぜんぶ作り直して、<b>${yen(c)}</b>。`, 'おぼえてもらうまで、', '4か月ほど、紹介がへります。')}</p>${box('rnm', 'rename', v, nm, '新しい店の名前')}<div class="nmi" id="nmi">${ideaHtml(S.mk, U.nk ?? S.seed, v || nm)}</div><div id="nmv">${judgeHtml(S.mk, v || nm)}</div>${short$ ? `<p class="nt r">通帳のお金が、たりません。</p>` : ''}<div class="row"><button class="go" data-a="rngo"${renOk(S, v) ? '' : ' disabled'}>この名前に、かけかえる</button><button class="sub" data-a="rno">やめておく</button></div></div>`;
}
/* 1行で：名前のききめ */
export const nameLine = S => { const N = G.nameFx(S), p = N.pt?.gym || 0; return N.seg ? `<p class="nt">名前のききめ：「${esc(G.wordName(S, 'gym'))}」の地図では、${p >= 1 ? '<b>有利</b>' : p <= -1 ? '<b class="r">不利</b>' : 'ふつう'}です。</p>` : ''; };
