// 宿の名前を決める画面と「名前の見立て」。順位はゲームの計算と同じ式で出す（engine.js nameRank）
import * as D from './data.js'; import * as G from './engine.js';
import { SEGN, nameOf } from './namae.js'; import { townWord } from './namae-core.js';
import { esc, n0, cl, PT, yen, sec } from './u.js'; import { factCard } from './u2.js';
const NICK = ['まつかぜ', 'ささぶね', 'ふたえだ', 'ひぐらし', 'おとぎり', 'つくばね', 'かわせみ', 'あさぎり', 'ほたるび', 'くれない', 'ゆきあかり', 'なぎさ', 'こまち草', 'とまりぎ'], len = s => [...s].length;
/* 長澤さんの案：地名・宿・呼び名 を、形を変えて4つ */
export function ideas(mk, seed, cur) {
  const t = townWord(mk.name), N = cur ? nameOf(cur, mk) : null, k = N?.core && len(N.core) <= 6 && !N.ad && !N.ng.length && !N.M.hard.length ? N.core : NICK[seed % NICK.length], k2 = NICK[(seed * 5 + 3) % NICK.length];
  return [...new Set([mk.on ? `${t}温泉 ${k}` : `${t}の宿 ${k}`, `${t}旅館 ${k2}`, mk.on ? `湯の宿 ${k}` : `旅館 ${k}`, `${k2}旅館`, `${k}荘`])].filter(x => len(x) <= G.NMAX && x !== cur).slice(0, 4);
}
/* 長澤さんのひとこと。大事な順に2つまで */
export function say2(N, mk) {
  const t = townWord(mk.name), L = [], seg = k => N.seg.filter(s => s[1] === k).map(s => s[0]), city = `『${t} 旅館』`, J = x => x.join('」「');
  if (N.ng.length) { const g = N.ng.join(''), k = /治|療|効|若返|万病/.test(g) ? 'は、使えません。お湯で病気が治る、という言い方は、法律で禁止されています。' : /国立|県営|市営|公営|政府|環境省|公認|認可/.test(g) ? 'は、国や県の宿と、まちがえられます。' : /温泉/.test(g) && !mk.on ? 'は、使えません。この街のお湯は、わかしたお湯です。温泉でないものを温泉とは言えません。' : 'は、証拠がないと使えない言葉です。根拠のない「一番」は、法律で禁止されています。'; L.push([4, `「${J(N.ng)}」${k}`]); }
  if (N.ad) L.push([4, `「${J(seg('a'))}」は、宣伝の言葉です。Googleのきまりで、地図の名前には入れられません。見つかると、地図から宿が消えることがあります。`]);
  if (N.M.hard.length) L.push([4, `「${N.M.hard.join('')}」は、読めない人が多い字です。読めない名前は、お友だちに教えてもらえません。`]);
  if (N.tr < .85) L.push([3, 'これだけだと、泊まれる所だと分かりません。「旅館」か「宿」を、足しましょう。']);
  if (!N.core) L.push([3, '地名と「旅館」だけですね。となりの宿と、区別がつきません。口に出したくなる呼び名を、1つ足しましょう。']);
  if (N.lie) L.push([4, `「${seg('e').join('') || '駅'}」と書いてありますが、駅から歩ける所ではありませんよね。荷物を引いた人が、泣きます。`]);
  if (N.ot) L.push([3, `「${seg('o').join('')}」は、よその街の名前です。${city}で調べた人には、出にくくなります。`]);
  if (N.g >= 3) L.push([3, `「${J(seg('s'))}」が入ると、それを探す人には、まっすぐ届きます。そのかわり、ほかの人は「自分の宿ではないかな」と通りすぎます。`]);
  if (N.all > 12) L.push([1, `${N.all}文字は、少し長いです。電話でも、看板でも、言いにくくなります。`]);
  if (N.pl && N.tr >= .85 && N.core && !L.length) L.push([2, `いいですね。地名と、宿と、呼び名がそろっています。${city}で調べた人に、見つけてもらいやすくなります。`]);
  if (!N.pl && !N.ot) L.push([1, `「${t}」を足すと、${city}で調べた人の地図で、上に出やすくなります。${L.length ? '' : '呼び名は、覚えやすくていいですね。'}`]);
  if (N.M.latin && L.length < 2) L.push([1, 'ローマ字は、年配のお客さんに伝わりにくいです。看板に、かなも小さく入れましょう。']);
  return L.slice(0, 2);
}
export const strength = N => N.ng.length ? 4 : cl(56 + N.pt.ryokan * 2.1 + N.pt.osusume * .8, 4, 97);
/* 木の看板：名前を部品にわけて、何の役目かを書く */
export const signHtml = N => `<div class="kanb${N.ng.length ? ' ng' : ''}"><div class="ita" style="--n:${Math.max(7, N.all + N.seg.length * .35)}">${N.seg.map(s => `<span class="k-${s[1]}"><b>${esc(s[0])}</b><small>${SEGN[s[1]]}</small></span>`).join('')}</div></div>`;
export const NZ = (i, t, x = '') => `<div class="nzs">${PT('nz_' + i)}<div class="bb"><small><b>コンサルタント 長澤</b>（トリニアス）<i class="prl">PR</i></small>${t}${x}</div></div>`;
export function judgeHtml(mk, name) {
  const { N, r } = G.nameRank(mk, name), ad = say2(N, mk), M = [['地図での強さ', strength(N)], ['覚えやすさ', N.mm], ['通りで伝わるか', N.tm]];
  const row = q => { const d = q.a - q.b, T = Array.from({ length: q.n }, (_, i) => { const p = i + 1; return `<i class="${p === q.b ? 'me' : p === q.a ? 'was' : p > q.b && p < q.a ? 'up' : p < q.b && p > q.a ? 'dn' : ''}"></i>`; }).join(''); return `<div class="nmr"><span class="w">${esc(G.wordName({ mk }, q.k))}</span><span class="v"><small>${d || Math.abs(N.pt[q.k] || 0) < .5 ? `${q.a}番目から` : N.pt[q.k] > 0 ? '上との差がちぢむ' : '上との差がひらく'}</small><b class="${d < 0 ? 'r' : ''}">${q.b}番目</b></span><span class="ha">${T}</span></div>`; };
  return `${signHtml(N)}${NZ(ad[0]?.[0] ?? 2, ad.map(a => `<p>${esc(a[1])}</p>`).join(''))}
${N.ng.length ? '' : `<div class="nmp"><h4>地図で調べると、何番目に出る？</h4>${r.map(row).join('')}<p class="nt">左が1番目。灯り1つが、宿1軒です。うすい灯りは「◯◯旅館」という、ふつうの名前の時の場所。口コミ60件・★4.1の宿で、名前だけを変えてくらべました。ゲームの設定です。</p></div>
<div class="nm3">${M.map(([t, v]) => `<div><span>${t}</span><i style="--w:${v}%"></i><b>${Math.round(v)}</b></div>`).join('')}</div>`}`;
}
/* 根拠（海外の調査・Googleのきまり・温泉法と景品表示法） */
export const nameFact = () => `<div class="nmf"><h4>本当に、名前で変わるの？</h4><p>海外の調査では、地図の3番目までに入った割合が、3倍以上ちがいました。</p><div class="b2"><span>調べた言葉が、そのまま名前に入っている</span><i style="--w:100%"></i><b>9.6%</b><span>一部だけ入っている</span><i class="m" style="--w:51.5%"></i><b>5.0%</b><span>入っていない</span><i class="n" style="--w:29.7%"></i><b>2.9%</b></div><p class="nt">17の業種・140万か所以上の集計から、病院や医院などの値（<a href="https://whitespark.ca/research/how-keywords-in-business-names-currently-impact-google-local-pack-rank-and-ai-search/" target="_blank" rel="noopener">Whitespark、2026年9月</a>）。名前だけが理由とは、言いきれません。旅館だけの値や、日本での同じような調査は、見つかりませんでした。</p><h4>名前には、きまりがある</h4><p>地図の名前は、看板と同じ本当の名前だけ。宣伝の言葉を足すと、地図から消されることがあります（<a href="https://support.google.com/business/answer/3038177?hl=ja" target="_blank" rel="noopener">Google</a>）。温泉でないお湯を「温泉」と名乗ることも、できません。</p></div>`;
export const autoName = (mk, seed) => ideas(mk, seed, '')[seed % 2 ? 0 : 2] || '旅館 まつかぜ';
export const nameNg = (mk, name) => nameOf(name, mk).ng;
export const ideaHtml = (mk, k, cur) => `<span>長澤さんの案</span>${ideas(mk, k, cur).map(x => `<button data-a="nmset|${esc(x)}">${esc(x)}</button>`).join('')}<button class="lk" data-a="nmroll">べつの案</button>`;
/* はじまり：名前 */
export function stName(U, C, s, row, pf, mk) {
  const nm = s.name || s.autoName;
  return sec('宿の名前', `<p class="le">${G.NMAX}文字まで。玄関の木の看板と、軒の提灯と、地図に出ます。親の代の名前のままでも、変えてもかまいません。</p><div class="nmin"><input type="text" id="nm" maxlength="${G.NMAX}" value="${esc(s.name)}" placeholder="${esc(s.autoName)}" data-i="name" autocomplete="off" aria-label="宿の名前"></div><div class="nmi" id="nmi">${ideaHtml(mk, s.nk ?? s.seed, nm)}</div><div id="nmv">${judgeHtml(mk, nm)}</div>`) + sec('名前のうら話', nameFact() + factCard('na_koukoku'));
}
/* 宿づくりのページ：名前を変える */
export const renOk = (S, v) => !!v && v !== G.nm(S) && !nameNg(S.mk, v).length && S.cash >= G.nameCost(S) && !(S.flags.ren > S.m - 6);
export function renameBox(S, U) {
  if (!S.cfg.nv) return ''; const c = G.nameCost(S), last = S.flags.ren, wait = last != null ? Math.max(0, last + 6 - S.m) : 0, v = U.rn ?? '', nm = G.nm(S);
  if (!U.rno) return `<div class="rnb"><div class="kv"><div>いまの名前<b>${esc(nm)}</b></div><div>地図での強さ<b>${Math.round(strength(G.nameFx(S)))}</b></div></div><button class="sub" data-a="rno"${wait ? ' disabled' : ''}>${wait ? `つぎに変えられるのは${wait}か月後` : '宿の名前を変える'}<small>看板とのれんで${yen(c)}</small></button></div>`;
  return `<div class="rnb op"><p class="le">看板・のれん・提灯・浴衣・しおり。全部かけかえて<b>${yen(c)}</b>。覚えてもらうまで、4か月ほど電話がへります。</p><div class="nmin"><input type="text" id="rnm" maxlength="${G.NMAX}" value="${esc(v)}" placeholder="${esc(nm)}" data-i="rename" autocomplete="off" aria-label="新しい宿の名前"></div><div class="nmi" id="nmi">${ideaHtml(S.mk, U.nk ?? S.seed, v || nm)}</div><div id="nmv">${judgeHtml(S.mk, v || nm)}</div><div class="bt"><button class="go" data-a="rngo"${renOk(S, v) ? '' : ' disabled'}>この名前に、かけかえる</button><button class="sub" data-a="rno">やめておく</button></div></div>`;
}
export const nameLine = S => { const N = G.nameFx(S); return N?.seg ? `<p class="nt">名前のききめ：地図で「${esc(G.wordName(S, 'ryokan'))}」と調べた時、${(N.pt.ryokan || 0) >= 1 ? '有利' : (N.pt.ryokan || 0) <= -1 ? '不利' : 'ふつう'}です。</p>` : ''; };
