// 店の名前を決める画面と、「名前の見立て」。順位はゲームの計算と同じ式で出す（engine.js nameRank）
import * as D from './data.js'; import * as G from './engine.js';
import { SEGN, nameOf } from './namae.js'; import { townWord } from './namae-core.js';
import { esc, n0, cl, PT, yen } from './u.js';
const h2 = (t, s = '') => `<h2>${t}${s ? `<small>${s}</small>` : ''}</h2>`;
const NICK = ['まだまだ', 'あしたも', 'ひとやすみ', 'もう一杯', 'ゆげの下', '三度目', '灯り坂', '夜明け前', 'ゆげ日和', 'どんぶり坂', 'ぽっかぽか', 'まるみ', 'ただいま', '月とどんぶり'];
const len = s => [...s].length;
/* 長澤さんの案：地名＋業種＋呼び名 を、形を変えて4つ（14文字まで） */
export function ideas(mk, menu, seed, cur) {
  const t = townWord(mk.name), N = cur ? nameOf(cur, mk, menu) : null, k = N?.core && len(N.core) <= 7 && !N.ad ? N.core : NICK[seed % NICK.length], k2 = NICK[(seed * 7 + 3) % NICK.length], f = { shoyu: '醤油らーめん', miso: '味噌らーめん', tonkotsu: '豚骨らーめん', shio: '塩らーめん', tsuke: 'つけ麺', gattsuri: '大盛りらーめん' }[menu];
  return [...new Set([`${t}らーめん ${k}`, `らーめん ${k} ${t}店`, `${t} ${f} ${k}`, `${f} ${k}`, `麺屋 ${k2}`, `${t}らーめん ${k2}`])].filter(x => len(x) <= G.NMAX && x !== cur).slice(0, 4);
}
/* 長澤さんのひとこと。大事な順に2つまで */
export function advise(N, mk, menu, name) {
  const t = townWord(mk.name), L = [], M = D.MENUS[menu], seg = k => N.seg.filter(s => s[1] === k).map(s => s[0]), city = `『${t} ラーメン』`;
  if (N.ad) L.push([4, `「${seg('a').join('」「')}」は、宣伝の言葉です。Googleのきまりで、地図の店の名前には入れられません。見つかると、地図から店が消えることがあります。`]);
  if (N.M.hard.length) L.push([4, `「${N.M.hard.join('')}」は、読めない人が多い字です。読めない名前は、打って調べることも、人に教えることもできません。`]);
  if (!N.tr) L.push([3, 'これだけだと、何の店か分かりません。「らーめん」を足すと、地図でも、通りを歩く人にも伝わります。']);
  if (!N.core) L.push([3, '地名と業種だけですね。これでは、となりの店と区別がつきません。人に話したくなる呼び名を、1つ足しましょう。']);
  if (N.lie) L.push([4, `「${seg('e').join('') || '駅'}」と書いてありますが、駅前ではありませんよね。地図を見て来た人が、迷います。`]);
  if (N.fx) L.push([4, `名前は「${seg('f').join('')}」なのに、出すのは${M.n}。来た人が、とまどいます。`]);
  if (N.gx) L.push([3, `「${seg('g').join('')}」と聞くと、べつの味を思いうかべます。うちの${M.n}とは、少しちがいます。`]);
  if (N.ot) L.push([3, `「${seg('o').join('')}」は、よその街の名前です。${city}で調べた人には、出にくくなります。`]);
  if (N.all > 11) L.push([1, `${N.all}文字は、少し長いです。看板の字が小さくなって、電話でも言いにくい。`]);
  if (N.pl && N.tr && N.core && !L.length) L.push([2, `いいですね。地名・業種・呼び名の3つが、そろっています。${city}で調べた人に、見つけてもらえます。`]);
  if (!N.pl && !N.ot) L.push([1, `「${t}」を足すと、${city}で調べた人の地図で、上に出やすくなります。${L.length ? '' : '呼び名は、覚えやすくていいですね。'}`]);
  if (N.M.latin && L.length < 2) L.push([1, 'ローマ字は、電話で伝えるのがむずかしい。看板に、カタカナも小さく入れましょう。']);
  return L.slice(0, 2);
}
const strength = N => cl(56 + N.pt.city * 1.9 + N.pt.near * 1.4 + N.pt.type * .8, 4, 97);
const W = (mk, menu, k) => G.wordName({ mk, shop: { menu } }, k);
/* 看板：名前を部品にわけて、何の役目かを書く */
export function signHtml(N) {
  return `<div class="kan"><div class="in" style="--n:${Math.max(6, N.all + N.seg.length * .35)}">${N.seg.map(s => `<span class="k-${s[1]}"><b>${esc(s[0])}</b><small>${SEGN[s[1]]}</small></span>`).join('')}</div></div>`;
}
/* 名前の見立て（打つたびに作りなおす） */
export function judgeHtml(mk, name, menu, o = {}) {
  const { N, r } = G.nameRank(mk, name, menu), ad = advise(N, mk, menu, name), M = [['地図での強さ', strength(N)], ['覚えやすさ', N.mm], ['通りで伝わるか', N.tm]];
  const row = q => { const x = v => (v - 1) / Math.max(1, q.n - 1) * 100, d = q.a - q.b; return `<div class="nmr"><span class="w">『${esc(W(mk, menu, q.k))}』</span><span class="ln" style="--a:${x(q.fa)}%;--b:${x(q.fb)}%"><u class="${q.fb < q.fa ? 'up' : q.fb > q.fa ? 'dn' : ''}" style="--l:${Math.min(x(q.fa), x(q.fb))}%;--w:${Math.abs(x(q.fa) - x(q.fb))}%"></u><i></i><em></em></span><span class="v"><small>${d || Math.abs(N.pt[q.k]) < .5 ? `${q.a}番目 →` : N.pt[q.k] > 0 ? '上との差がちぢむ' : '上との差がひらく'}</small> <b class="${d < 0 ? 'r' : ''}">${q.b}<i>番目</i></b></span></div>`; };
  return `${signHtml(N)}<div class="nzs">${PT('nz_' + (ad[0]?.[0] ?? 2))}<div class="bb"><small><b>コンサルタント 長澤</b>（トリニアス）<i class="prl">PR</i></small>${ad.map(a => `<p>${esc(a[1])}</p>`).join('')}</div></div>
<div class="nmp"><h3>地図で調べると、何番目に出る？</h3><div class="lgd"><span><i></i>ふつうの名前</span><span><i class="me"></i>この名前</span></div>${r.map(row).join('')}<p class="nt">口コミ40件・★3.8・地図の対策が半分すすんだ店で、名前だけを変えて比べました。ゲームの設定です。</p></div>
<div class="nm3">${M.map(([t, v]) => `<div><span>${t}</span><i style="--w:${v}%"></i><b>${Math.round(v)}</b></div>`).join('')}<p class="nt">たての線が、ふつうの名前。</p></div>`;
}
/* 根拠（海外の調査と、Googleのきまり） */
export const nameFact = () => `<div class="nmf"><h3>本当に、名前で変わるの？</h3><p>海外の調査では、地図の3番目までに入った飲食店の割合が、2倍ちがいました。</p><div class="b2"><span>名前に、調べた言葉が入っている店</span><i style="--w:100%"></i><b>6.1%</b><span>入っていない店</span><i class="n" style="--w:48.8%"></i><b>3.0%</b></div><p class="nt">17の業種・140万店以上の集計（<a href="https://whitespark.ca/research/how-keywords-in-business-names-currently-impact-google-local-pack-rank-and-ai-search/" target="_blank" rel="noopener">Whitespark、2026年9月</a>）。名前だけが理由とは言いきれません。日本で同じ調査は、見つかりませんでした。</p><p class="nt">Googleのきまりでは、地図にのせてよいのは、看板と同じ本当の名前だけ（<a href="https://support.google.com/business/answer/3038177?hl=ja" target="_blank" rel="noopener">Google ビジネス プロフィール ヘルプ</a>）。だから、店を開く前に決めるのが大事です。</p></div>`;
/* 開店のしたく：名前 */
export function stName(U, C, s, row, pf, mk) {
  const nm = s.name || s.autoName;
  return h2('店の名前は？', `${G.NMAX}文字まで。看板と地図に出ます`) + `<div class="nmin"><input type="text" id="nm" maxlength="${G.NMAX}" value="${esc(s.name)}" placeholder="${esc(s.autoName)}" data-i="name" autocomplete="off" aria-label="店の名前"></div>
<div class="nmi" id="nmi">${ideaHtml(mk, s.menu, s.nk ?? s.seed, nm)}</div><div id="nmv">${judgeHtml(mk, nm, s.menu)}</div>${nameFact()}`;
}
export const ideaHtml = (mk, menu, k, cur) => `<span>長澤さんの案</span>${ideas(mk, menu, k, cur).map(x => `<button data-a="nmset|${esc(x)}">${esc(x)}</button>`).join('')}<button class="lk" data-a="nmroll">べつの案</button>`;
/* 店のページ：名前を変える */
export function renameBox(S, U) {
  if (!S.cfg.nv) return ''; const c = G.nameCost(S), last = S.flags.ren, wait = last != null ? Math.max(0, last + 6 - S.m) : 0, v = U.rn ?? '', nm = G.nm(S);
  if (!U.rno) return h2('店の名前') + `<div class="shopit"><div><b>${esc(nm)}</b><br><span class="nz">看板・のれん・地図の名前を、まとめて変えられます。</span></div><button class="sub" data-a="rno">名前を変える</button></div>`;
  return h2('店の名前を変える', `いまは「${esc(nm)}」`) + `<div class="nmin"><input type="text" id="rn" maxlength="${G.NMAX}" value="${esc(v)}" placeholder="新しい名前（${G.NMAX}文字まで）" data-i="rename" autocomplete="off" aria-label="新しい名前"></div><div class="nmi" id="nmi">${ideaHtml(S.mk, S.shop.menu, U.nk ?? S.seed, v || nm)}</div><div id="nmv">${judgeHtml(S.mk, v || nm, S.shop.menu)}</div>
<p class="le">看板とのれんの作りかえに ${yen(c)}。4か月ほど、前の名前で覚えていた人からの紹介がへり、2か月ほど、地図の順位も下がります。</p><div class="rnb"><button class="go" data-a="rngo"${wait || !v || v === nm || S.cash < c ? ' disabled' : ''}>${wait ? `あと${wait}か月は変えられない` : S.cash < c ? 'お金がたりない' : 'この名前に変える'}</button><button class="sub" data-a="rno">やめる</button></div>`;
}
/* 集客のページ：名前のおかげで、何番目あがっているか */
export function nameLine(S, T) {
  if (!S.cfg.nv) return ''; const w = T.filter(w => w.f && w.m0 && w.m0 !== w.map).sort((a, b) => Math.abs(b.m0 - b.map) - Math.abs(a.m0 - a.map))[0]; if (!w) return '';
  const up = w.m0 > w.map; return `<p class="nmx ${up ? '' : 'dn'}"><b>名前の力</b>『${esc(w.name)}』の地図は、${up ? `名前のおかげで <em>${w.m0}番目 → ${w.map}番目</em>` : `名前のせいで <em>${w.m0}番目 → ${w.map}番目</em>。店のページで、名前を変えられます`}。</p>`;
}
/* 調べた言葉と同じ所を、太く見せる（スマホの画面で） */
export const markWord = (name, word) => { let o = esc(name); for (const k of String(word).split(/[ 　]+/).filter(x => x.length > 1)) { const re = new RegExp(k === 'ラーメン' ? 'ラーメン|らーめん|らぁめん|拉麺' : k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'g'); o = o.replace(re, m => `<mark>${m}</mark>`); } return o; };
/* ライバルの名前：この街の名前が入った店も、まぜておく */
export const rivalName = (S, n, i) => S.cfg.nv && (i === 0 || i === 5) ? townWord(S.mk.name) + n : n;
