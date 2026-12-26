// 医院の名前を決める画面と、「名前の見立て」。順位はゲームの計算と同じ式で出す（engine.js nameRank）
import * as D from './data.js'; import * as G from './engine.js';
import { SEGN, nameOf } from './namae.js'; import { townWord } from './namae-core.js'; import { tooth } from './arch.js';
import { esc, n0, cl, PT, yen, h2 } from './u.js';
const NICK = ['まだまだ', 'あしたも', 'これから', 'もうひと磨き', 'かみしめ坂', 'おだいじに', 'はみがき日和', 'ゆうぐれ坂', 'にっこり坂', '半年後も', 'よくかんで', '三日坊主', 'ひとやすみ', 'つぎは春'];
const len = s => [...s].length;
/* 長澤さんの案：地名・歯科・呼び名 を、形を変えて4つ */
export function ideas(mk, seed, cur) {
  const t = townWord(mk.name), N = cur ? nameOf(cur, mk) : null, k = N?.core && len(N.core) <= 7 && !N.ad && !N.ng.length && !N.M.hard.length ? N.core : NICK[seed % NICK.length], k2 = NICK[(seed * 7 + 3) % NICK.length];
  return [...new Set([`${t}${k}歯科`, `${k}歯科 ${t}院`, `${t}${k2}歯科医院`, `${k}こども歯科`, `${k2}歯科クリニック`, `${t}${k2}歯科`])].filter(x => len(x) <= G.NMAX && x !== cur).slice(0, 4);
}
/* 長澤さんのひとこと。大事な順に2つまで */
export function advise(N, mk) {
  const t = townWord(mk.name), L = [], seg = k => N.seg.filter(s => s[1] === k).map(s => s[0]), city = `『${t} 歯医者』`, J = x => x.join('」「');
  if (N.ng.length) L.push([4, `「${J(N.ng)}」は、医療の決まりで、歯医者の名前に使えない言葉です。このままだと、保健所の届け出が通りません。`]);
  if (N.ad) L.push([4, `「${J(seg('a'))}」は、宣伝の言葉です。Googleのきまりで、地図の名前には入れられません。見つかると、地図から医院が消えることがあります。`]);
  if (N.M.hard.length) L.push([4, `「${N.M.hard.join('')}」は、読めない人が多い字です。電話で言えない名前は、家族にも、友だちにも、すすめてもらえません。`]);
  if (N.tr < .85) L.push([3, 'これだけだと、歯医者だと分かりません。「歯科」を足しましょう。日本の歯医者の9割は、名前に「歯科」が入っています。']);
  if (!N.core) L.push([3, '地名と「歯科」だけですね。となりの医院と、区別がつきません。人に話したくなる呼び名を、1つ足しましょう。']);
  if (N.lie) L.push([4, `「${seg('e').join('') || '駅'}」と書いてありますが、ここは駅前ではありませんよね。地図を見て来た人が、迷います。`]);
  if (N.ot) L.push([3, `「${seg('o').join('')}」は、よその街の名前です。${city}で調べた人には、出にくくなります。`]);
  if (N.g >= 4) L.push([3, `「${seg('s').join('」「')}」だけだと、むし歯の人は「ここはちがうかな」と思って、通りすぎます。専門で勝負すると決めたなら、強い名前です。`]);
  else if (N.sc.includes('kids')) L.push([2, `「${seg('s')[0]}」が入ると、お子さんのいる家族に、まっすぐ届きます。そのかわり、大人は少しだけ入りにくくなります。`]);
  if (N.all > 12) L.push([1, `${N.all}文字は、少し長いです。看板の字が小さくなって、電話でも言いにくい。`]);
  if (N.pl && N.tr >= .85 && N.core && !L.length) L.push([2, `いいですね。地名と「歯科」と呼び名が、そろっています。${city}で調べた人に、見つけてもらえます。`]);
  if (!N.pl && !N.ot) L.push([1, `「${t}」を足すと、${city}で調べた人の地図で、上に出やすくなります。${L.length ? '' : '呼び名は、覚えやすくていいですね。'}`]);
  if (N.M.latin && L.length < 2) L.push([1, 'ローマ字は、電話で伝えるのがむずかしい。看板に、カタカナも小さく入れましょう。']);
  return L.slice(0, 2);
}
export const strength = N => N.ng.length ? 4 : cl(56 + N.pt.city * 1.9 + N.pt.near * 1.4 + N.pt.rec * .5, 4, 97);
const W = (mk, k) => G.wordName({ mk }, k);
/* 夜に光る看板：名前を部品にわけて、何の役目かを書く */
export const signHtml = N => `<div class="kan${N.ng.length ? ' ng' : ''}"><div class="box">${tooth(0)}<div class="in" style="--n:${Math.max(6, N.all + N.seg.length * .3)}">${N.seg.map(s => `<span class="k-${s[1]}"><b>${esc(s[0])}</b><small>${SEGN[s[1]]}</small></span>`).join('')}</div></div></div>`;
/* 名前の見立て（打つたびに作りなおす） */
export function judgeHtml(mk, name) {
  const { N, r } = G.nameRank(mk, name), ad = advise(N, mk), M = [['地図での強さ', strength(N)], ['覚えやすさ', N.mm], ['通りで伝わるか', N.tm]];
  const row = q => { const d = q.a - q.b, T = Array.from({ length: q.n }, (_, i) => { const p = i + 1; return `<i class="${p === q.b ? 'me' : p === q.a ? 'was' : p > q.b && p < q.a ? 'up' : p < q.b && p > q.a ? 'dn' : ''}"></i>`; }).join(''); return `<div class="nmr"><span class="w">『${esc(W(mk, q.k))}』</span><span class="v"><small>${d || Math.abs(N.pt[q.k]) < .5 ? `${q.a}番目 →` : N.pt[q.k] > 0 ? '上との差がちぢむ' : '上との差がひらく'}</small> <b class="${d < 0 ? 'r' : ''}">${q.b}<i>番目</i></b></span><span class="ha">${T}</span></div>`; };
  return `${signHtml(N)}<div class="nzs">${PT('nz_' + (ad[0]?.[0] ?? 2))}<div class="bb"><small><b>コンサルタント 長澤</b>（トリニアス）<i class="prl">PR</i></small>${ad.map(a => `<p>${esc(a[1])}</p>`).join('')}</div></div>
${N.ng.length ? '' : `<div class="nmp"><h3>地図で調べると、何番目に出る？</h3><div class="lgd"><span><i class="was"></i>ふつうの名前</span><span><i class="me"></i>この名前</span></div>${r.map(row).join('')}<p class="nt">左が1番目。歯1本が、歯医者1軒です。口コミ20件・★4.0・地図の対策が3分の1すすんだ医院で、名前だけを変えて比べました。ゲームの設定です。</p></div>
<div class="nm3">${M.map(([t, v]) => `<div><span>${t}</span><i style="--w:${v}%"></i><b>${Math.round(v)}</b></div>`).join('')}<p class="nt">たての線が、ふつうの名前。</p></div>`}`;
}
/* 根拠（海外の調査・国のデータ・医療の決まり） */
export const nameFact = () => `<div class="nmf"><h3>本当に、名前で変わるの？</h3><p>海外の調査では、地図の3番目までに入った割合が、3倍以上ちがいました（病院や医院など）。</p><div class="b2"><span>調べた言葉が、そのまま名前に入っている</span><i style="--w:100%"></i><b>9.6%</b><span>一部だけ入っている</span><i class="m" style="--w:51.5%"></i><b>5.0%</b><span>入っていない</span><i class="n" style="--w:29.7%"></i><b>2.9%</b></div><p class="nt">17の業種・140万か所以上の集計（<a href="https://whitespark.ca/research/how-keywords-in-business-names-currently-impact-google-local-pack-rank-and-ai-search/" target="_blank" rel="noopener">Whitespark、2026年9月</a>）。名前だけが理由とは言いきれません。日本で同じ調査は、見つかりませんでした。</p>
<h3>ほんとうの歯医者の、名前の数</h3><div class="b2 s4"><span>◯◯歯科医院</span><i style="--w:100%"></i><b>48%</b><span>◯◯歯科クリニック</span><i style="--w:36.5%"></i><b>18%</b><span>「矯正」が入る</span><i class="m" style="--w:10.6%"></i><b>5%</b><span>「こども」「小児」が入る</span><i class="m" style="--w:4%"></i><b>2%</b></div><p class="nt">国が公開している54,883軒の名前を、このページのために数えました（<a href="https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/iryou/newpage_43373.html" target="_blank" rel="noopener">厚生労働省 医療情報ネットのデータ、2026年12月</a>）。</p>
<h3>名前には、決まりがある</h3><p>「日本一」「無痛」、病院とまちがえる名前は、使えません（<a href="https://www.mhlw.go.jp/content/001683595.pdf" target="_blank" rel="noopener">厚生労働省</a>）。院長の名字を頭につけ、地名は使わない決まりの街もあります（<a href="https://www.city.osaka.lg.jp/kenko/cmsfiles/contents/0000059/59220/k1sinryoukaisetu.pdf" target="_blank" rel="noopener">大阪市</a>など）。ゲームでは、どの街でも地名を使えます。地図の名前は、看板と同じ本当の名前だけ（<a href="https://support.google.com/business/answer/3038177?hl=ja" target="_blank" rel="noopener">Google</a>）。</p></div>`;
/* 開院のしたく：名前 */
export function stName(U, C, s, row, pf, mk) {
  const nm = s.name || s.autoName;
  return h2('医院の名前は？', `${G.NMAX}文字まで。看板と地図に出ます`) + `<div class="nmin"><input type="text" id="nm" maxlength="${G.NMAX}" value="${esc(s.name)}" placeholder="${esc(s.autoName)}" data-i="name" autocomplete="off" aria-label="医院の名前"></div>
<div class="nmi" id="nmi">${ideaHtml(mk, s.nk ?? s.seed, nm)}</div><div id="nmv">${judgeHtml(mk, nm)}</div>${nameFact()}`;
}
export const nameNg = (mk, name) => nameOf(name, mk).ng;
export const ideaHtml = (mk, k, cur) => `<span>長澤さんの案</span>${ideas(mk, k, cur).map(x => `<button data-a="nmset|${esc(x)}">${esc(x)}</button>`).join('')}<button class="lk" data-a="nmroll">べつの案</button>`;
/* 医院のページ：名前を変える */
export const renOk = (S, v) => !!v && v !== G.nm(S) && !nameNg(S.mk, v).length && S.cash >= G.nameCost(S) && !(S.flags.ren > S.m - 6);
export function renameBox(S, U) {
  if (!S.cfg.nv) return ''; const c = G.nameCost(S), last = S.flags.ren, wait = last != null ? Math.max(0, last + 6 - S.m) : 0, v = U.rn ?? '', nm = G.nm(S), li = Object.keys(G.LW).some(k => G.liOn(S, k) === 1);
  if (!U.rno) return h2('医院の名前') + `<div class="shopit"><div><b>${esc(nm)}</b><br><span class="nz">看板・診察券・地図の名前を、まとめて変えられます。</span></div><button class="sub" data-a="rno">名前を変える</button></div>`;
  return h2('医院の名前を変える', `いまは「${esc(nm)}」`) + `<div class="nmin"><input type="text" id="rn" maxlength="${G.NMAX}" value="${esc(v)}" placeholder="新しい名前（${G.NMAX}文字まで）" data-i="rename" autocomplete="off" aria-label="新しい名前"></div><div class="nmi" id="nmi">${ideaHtml(S.mk, U.nk ?? S.seed, v || nm)}</div><div id="nmv">${judgeHtml(S.mk, v || nm)}</div>
<p class="le">看板のかけかえと届け出に ${yen(c)}。4か月ほど、前の名前で覚えていた人からの紹介がへります。${li ? '<b>学会の名簿は、前の名前のまま残ります。</b>「自分」のページで、直してもらいましょう。' : ''}</p><div class="rnb"><button class="go" data-a="rngo"${renOk(S, v) ? '' : ' disabled'}>${wait ? `あと${wait}か月は変えられない` : S.cash < c ? 'お金がたりない' : 'この名前に変える'}</button><button class="sub" data-a="rno">やめる</button></div>`;
}
/* 集客のページ：名前のおかげで、何番目あがっているか */
export function nameLine(S, T) {
  if (!S.cfg.nv) return ''; const w = T.filter(w => w.f && w.m0 && w.m0 !== w.map).sort((a, b) => Math.abs(b.m0 - b.map) - Math.abs(a.m0 - a.map))[0]; if (!w) return '';
  const up = w.m0 > w.map; return `<p class="nmx ${up ? '' : 'dn'}"><b>名前の力</b>『${esc(w.name)}』の地図は、${up ? `名前のおかげで <em>${w.m0}番目 → ${w.map}番目</em>` : `名前のせいで <em>${w.m0}番目 → ${w.map}番目</em>。「医院」のページで、名前を変えられます`}。</p>`;
}
/* 調べた言葉と同じ所を、太く見せる（スマホの画面で） */
const RE = { 歯医者: '歯医者|歯科|デンタル', 小児歯科: '小児|こども|子ども|キッズ|歯科', 矯正歯科: '矯正|歯科', ホワイトニング: 'ホワイト(?:ニング)?|歯科', インプラント: 'インプラント', 訪問歯科: '訪問|歯科', 歯のクリーニング: 'クリーニング|予防|歯科' };
export const markWord = (name, word) => { const L = String(word).split(/[ 　]+/).filter(x => x.length > 1).map(k => RE[k] || (/近く|おすすめ|日曜|すぐみて|歯が痛い|セラミック/.test(k) ? '' : k.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'))).filter(Boolean); return L.length ? esc(name).replace(new RegExp(L.join('|'), 'g'), m => `<mark>${m}</mark>`) : esc(name); };
