// 塾の名前を決める画面と、「名前の見立て」。順位はゲームの計算と同じ式で出す（engine.js nameRank）
import * as D from './data.js'; import * as G from './engine.js';
import { SEGN, nameOf } from './namae.js'; import { townWord } from './namae-core.js';
import { esc, n0, cl, PT, yen, h2, src } from './u.js'; import { factCard } from './u2.js';
const NICK = ['ともしび', 'つくえの灯', 'またあした', 'あと一問', 'なるほど', 'えんぴつ', 'よりみち', '三日坊主', 'はじめの一歩', 'まちのあかり', 'そろばん橋', 'ノートの余白', '赤ペン', '夕やけ'];
const len = s => [...s].length;
/* 長澤さんの案：地名・塾・呼び名 を、形を変えて4つ */
export function ideas(mk, seed, cur) {
  const t = townWord(mk.name), N = cur ? nameOf(cur, mk) : null, k = N?.core && len(N.core) <= 7 && !N.ad && !N.ng.length && !N.M.hard.length ? N.core : NICK[seed % NICK.length], k2 = NICK[(seed * 5 + 3) % NICK.length];
  return [...new Set([`${t}の塾 ${k}`, `${k}塾 ${t}教室`, `学習塾${k2}`, t.length > 1 ? `${t}${k2}塾` : `${t}の塾 ${k2}`, `個別指導${k}`, `${k2}学習教室`])].filter(x => len(x) <= G.NMAX && x !== cur).slice(0, 4);
}
/* 長澤さんのひとこと。大事な順に2つまで */
export function advise(N, mk) {
  const t = townWord(mk.name), L = [], seg = k => N.seg.filter(s => s[1] === k).map(s => s[0]), city = `『${t} 塾』`, J = x => x.join('」「');
  if (N.ng.length) {
    const g = N.ng.join(''), k = /合格|保証/.test(g) ? 'は、使えません。だれも約束できないことを名前にすると、法律で罰せられることがあります。' : /大学|高等学校|高校|中学校|小学校|学校/.test(g) ? 'は、学校とまちがえられます。学校でない所が、学校の名前を名乗ることは、法律で禁止されています。' : /国立|県立|市立|公立|文部|公認|認可/.test(g) ? 'は、国や県の教室と、まちがえられます。' : /無料/.test(g) ? 'は、いつでも無料の塾でないと、使えません。' : /必ず|絶対|確実/.test(g) ? 'は、証拠がないと使えません。' : 'は、証拠がないと使えない言葉です。根拠のない「一番」は、法律で禁止されています。';
    L.push([4, `「${J(N.ng)}」${k}`]);
  }
  if (N.ad) L.push([4, `「${J(seg('a'))}」は、宣伝の言葉です。Googleのきまりで、地図の名前には入れられません。見つかると、地図から塾が消えることがあります。`]);
  if (N.M.hard.length) L.push([4, `「${N.M.hard.join('')}」は、読めない人が多い字です。子どもが読めない名前は、友だちにも言ってもらえません。`]);
  if (N.tr < .85) L.push([3, 'これだけだと、塾だと分かりません。「塾」か「教室」を足しましょう。前を通る人は、2秒しか見てくれません。']);
  if (!N.core) L.push([3, '地名と「塾」だけですね。となりの塾と、区別がつきません。子どもが口にしたくなる呼び名を、1つ足しましょう。']);
  if (N.lie) L.push([4, `「${seg('e').join('') || '駅'}」と書いてありますが、ここは駅前ではありませんよね。地図を見て来た人が、迷います。`]);
  if (N.ot) L.push([3, `「${seg('o').join('')}」は、よその街の名前です。${city}で調べた人には、出にくくなります。`]);
  if (N.g >= 3) L.push([3, `「${seg('s').join('」「')}」が入ると、それを探す人にはまっすぐ届きます。そのかわり、ほかのことで塾をさがすおうちが、「うちとはちがうかな」と通りすぎます。`]);
  if (N.all > 12) L.push([1, `${N.all}文字は、少し長いです。看板の字が小さくなって、電話でも言いにくくなります。`]);
  if (N.pl && N.tr >= .85 && N.core && !L.length) L.push([2, `いいですね。地名と「塾」と呼び名が、そろっています。${city}で調べた人に、見つけてもらいやすくなります。`]);
  if (!N.pl && !N.ot) L.push([1, `「${t}」を足すと、${city}で調べた人の地図で、上に出やすくなります。${L.length ? '' : '呼び名は、覚えやすくていいですね。'}`]);
  if (N.M.latin && L.length < 2) L.push([1, 'ローマ字は、おじいちゃんやおばあちゃんに伝わりにくいです。看板に、カタカナも小さく入れましょう。']);
  return L.slice(0, 2);
}
export const strength = N => N.ng.length ? 4 : cl(56 + N.pt.city * 1.9 + N.pt.near * 1.4 + N.pt.rec * .5, 4, 97);
const W = (mk, k) => G.wordName({ mk }, k);
/* 2階の窓の字：名前を部品にわけて、何の役目かを書く。窓ガラス1枚に、部品が1つ */
export const signHtml = N => `<div class="kan${N.ng.length ? ' ng' : ''}"><div class="mado" style="--n:${Math.max(6, N.all + N.seg.length * .3)}">${N.seg.map(s => `<span class="k-${s[1]}"><b>${esc(s[0])}</b><small>${SEGN[s[1]]}</small></span>`).join('')}</div></div>`;
/* 名前の見立て（打つたびに作りなおす） */
export function judgeHtml(mk, name) {
  const { N, r } = G.nameRank(mk, name), ad = advise(N, mk), M = [['地図での強さ', strength(N)], ['覚えやすさ', N.mm], ['通りで伝わるか', N.tm]];
  const row = q => { const d = q.a - q.b, T = Array.from({ length: q.n }, (_, i) => { const p = i + 1; return `<i class="${p === q.b ? 'me' : p === q.a ? 'was' : p > q.b && p < q.a ? 'up' : p < q.b && p > q.a ? 'dn' : ''}"></i>`; }).join(''); return `<div class="nmr"><span class="w">『${esc(W(mk, q.k))}』</span><span class="v"><small>${d || Math.abs(N.pt[q.k] || 0) < .5 ? `${q.a}番目 →` : N.pt[q.k] > 0 ? '上との差がちぢむ' : '上との差がひらく'}</small> <b class="${d < 0 ? 'r' : ''}">${q.b}<i>番目</i></b></span><span class="ha">${T}</span></div>`; };
  return `${signHtml(N)}<div class="nzs">${PT('nz_' + (ad[0]?.[0] ?? 2))}<div class="bb"><small><b>コンサルタント 長澤</b>（トリニアス）<i class="prl">PR</i></small>${ad.map(a => `<p>${esc(a[1])}</p>`).join('')}</div></div>
${N.ng.length ? '' : `<div class="nmp"><h3>地図で調べると、何番目に出る？</h3><div class="lgd"><span><i class="was"></i>ふつうの名前</span><span><i class="me"></i>この名前</span></div>${r.map(row).join('')}<p class="nt">左が1番目。灯り1つが、塾1か所です。口コミ8件・★4.3・地図の対策が3分の1すすんだ塾で、名前だけを変えて比べました。ゲームの設定です。</p></div>
<div class="nm3">${M.map(([t, v]) => `<div><span>${t}</span><i style="--w:${v}%"></i><b>${Math.round(v)}</b></div>`).join('')}<p class="nt">たての線が、ふつうの名前。</p></div>`}`;
}
/* 根拠（海外の調査・Googleのきまり・学校の名前の決まり） */
export const nameFact = () => `<div class="nmf"><h3>本当に、名前で変わるの？</h3><p>海外の調査では、地図の3番目までに入った割合が、3倍以上ちがいました。</p><div class="b2"><span>調べた言葉が、そのまま名前に入っている</span><i style="--w:100%"></i><b>9.6%</b><span>一部だけ入っている</span><i class="m" style="--w:51.5%"></i><b>5.0%</b><span>入っていない</span><i class="n" style="--w:29.7%"></i><b>2.9%</b></div><p class="nt">17の業種・140万か所以上の集計から、病院や医院などの値（<a href="https://whitespark.ca/research/how-keywords-in-business-names-currently-impact-google-local-pack-rank-and-ai-search/" target="_blank" rel="noopener">Whitespark、2026年9月</a>）。名前だけが理由とは言いきれません。塾だけの値や、日本での同じような調査は、見つかりませんでした。</p>
<h3>名前には、きまりがある</h3><p>地図の名前は、看板と同じ本当の名前だけ。宣伝の言葉を足すと、地図から消されることがあります（<a href="https://support.google.com/business/answer/3038177?hl=ja" target="_blank" rel="noopener">Google</a>）。塾は、「◯◯高校」や「◯◯大学」と名乗れません。学校の名前は、法律で守られています（学校教育法 第135条）。</p></div>`;
/* 開校のしたく：名前 */
export function stName(U, C, s, row, pf, mk) {
  if (s.kan === 'fc') { const n = `${D.KANBAN.fc.name} ${mk.short}校`; return h2('塾の名前は？') + signHtml(nameOf(n, mk)) + `<p class="le">看板を借りる約束なので、名前は決まっています。本部のほうで、もう窓の字を作りはじめています。自分の名前で開きたいときは、「教室」にもどって、看板をえらび直してください。</p>${factCard('meishou')}`; }
  const nm = s.name || s.autoName;
  return h2('塾の名前は？', `${G.NMAX}文字まで。窓の字と、地図に出ます`) + `<div class="nmin"><input type="text" id="nm" maxlength="${G.NMAX}" value="${esc(s.name)}" placeholder="${esc(s.autoName)}" data-i="name" autocomplete="off" aria-label="塾の名前"></div>
<div class="nmi" id="nmi">${ideaHtml(mk, s.nk ?? s.seed, nm)}</div><div id="nmv">${judgeHtml(mk, nm)}</div>${nameFact()}${factCard('meishou')}`;
}
export const autoName = (mk, seed) => ideas(mk, seed, '')[seed % 2 ? 0 : 1] || '学習塾ともしび';
export const nameNg = (mk, name) => nameOf(name, mk).ng;
export const ideaHtml = (mk, k, cur) => `<span>長澤さんの案</span>${ideas(mk, k, cur).map(x => `<button data-a="nmset|${esc(x)}">${esc(x)}</button>`).join('')}<button class="lk" data-a="nmroll">べつの案</button>`;
/* 教室のページ：名前を変える */
export const renOk = (S, v) => !!v && v !== G.nm(S) && !nameNg(S.mk, v).length && S.cash >= G.nameCost(S) && !(S.flags.ren > S.m - 6);
export function renameBox(S, U) {
  if (!S.cfg.nv) return ''; const c = G.nameCost(S), last = S.flags.ren, wait = last != null ? Math.max(0, last + 6 - S.m) : 0, v = U.rn ?? '', nm = G.nm(S);
  if (S.cfg.kan === 'fc') return h2('塾の名前') + `<p class="le"><b>${esc(nm)}</b>　看板を借りているあいだは、名前を変えられません。</p>`;
  if (!U.rno) return h2('塾の名前') + `<div class="shopit"><div><b>${esc(nm)}</b><br><span class="nz">窓の字・月謝の封筒・地図の名前を、まとめて変えられます。</span></div><button class="sub" data-a="rno">名前を変える</button></div>`;
  return h2('塾の名前を変える', `いまは「${esc(nm)}」`) + `<div class="nmin"><input type="text" id="rn" maxlength="${G.NMAX}" value="${esc(v)}" placeholder="新しい名前（${G.NMAX}文字まで）" data-i="rename" autocomplete="off" aria-label="新しい名前"></div><div class="nmi" id="nmi">${ideaHtml(S.mk, U.nk ?? S.seed, v || nm)}</div><div id="nmv">${judgeHtml(S.mk, v || nm)}</div>
<p class="le">窓の字のはりかえと届け出に ${yen(c)}。4か月ほど、前の名前で覚えていた人からの紹介がへります。</p><div class="rnb"><button class="go" data-a="rngo"${renOk(S, v) ? '' : ' disabled'}>${wait ? `あと${wait}か月は変えられない` : S.cash < c ? 'お金がたりない' : 'この名前に変える'}</button><button class="sub" data-a="rno">やめる</button></div>`;
}
/* 集めるページ：名前のおかげで、何番目あがっているか */
export function nameLine(S, T) {
  if (!S.cfg.nv) return ''; const w = T.filter(w => w.f && w.m0 && w.m0 !== w.map).sort((a, b) => Math.abs(b.m0 - b.map) - Math.abs(a.m0 - a.map))[0]; if (!w) return '';
  const up = w.m0 > w.map; return `<p class="nmx ${up ? '' : 'dn'}"><b>名前の力</b>『${esc(w.name)}』の地図は、${up ? `名前のおかげで <em>${w.m0}番目 → ${w.map}番目</em>` : `名前のせいで <em>${w.m0}番目 → ${w.map}番目</em>。「教室」のページで、名前を変えられます`}。</p>`;
}
/* 調べた言葉と同じ所を、太く見せる（スマホの画面で） */
const RE = { 塾: '塾|じゅく|学習教室|ゼミ', 個別指導: '個別(?:指導)?', 高校受験: '高校受験|受験|進学|合格', 中学受験: '中学受験|中受|進学|受験', 大学受験: '大学受験|受験|進学|予備校', 不登校: '不登校|フリースクール', 英語: '英語|英検|イングリッシュ', 自習室: '自習(?:室)?', 定期テスト: '定期テスト|テスト', 対策: '対策' };
export const markWord = (name, word) => { const L = String(word).split(/[ 　]+/).filter(Boolean).map(k => RE[k] || (/近く|おすすめ|安い/.test(k) ? '' : k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))).filter(Boolean); return L.length ? esc(name).replace(new RegExp(L.join('|'), 'g'), m => `<mark>${m}</mark>`) : esc(name); };
