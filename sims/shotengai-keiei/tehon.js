// お手本：日本じゅうの121か所が、ほんとうにやったこと。手で見る／地図で見る／近い街／うまくいかなかった。中身は tehon-data.js
import * as D from './data.js'; import * as G from './engine.js'; import { esc, n0, sec, seg, cl, SKY, RED, INK, SUB } from './u.js'; import { TH, WN, FN, WS } from './tehon-data.js';
const PF = '北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄'.split(' ');
/* 日本地図の、ます目の場所（左から・上から） */
const MP = '11,0 11,2 11,3 11,4 10,3 10,4 11,5 12,6 11,6 10,6 10,7 12,7 11,7 11,8 9,5 8,5 7,5 7,6 9,7 9,6 8,6 9,8 8,7 8,8 7,7 6,7 6,8 5,7 7,8 7,9 4,7 3,7 4,8 3,8 2,8 4,10 4,9 3,9 3,10 1,8 0,8 0,9 1,9 2,9 2,10 1,10 0,11'.split(' ').map(s => s.split(',').map(Number));
const OK = TH.filter(r => r[0]), NG = TH.filter(r => !r[0]), NW = OK.length, yrs = OK.map(r => r[3]).filter(y => y > 0).sort((a, b) => a - b), MID = yrs[yrs.length >> 1];
const evAll = S => Object.values(S.evm || {}).reduce((a, x) => a + (x.n || 0), 0), opn = (S, ks) => S.lots.filter(l => l.st === 'open' && ks.includes(l.k)).length;
/* 12の手。[ひとこと, いまのようす(S)→[0まだ 1とちゅう 2できている, 文], 行き先, 押す字] */
const TE = [
  ['「貸してください」の前に、わけを聞く。1軒に、2か月から1年かかる', S => { const A = S.lots.filter(l => l.st === 'shut' && l.p), k = A.filter(l => l.know).length; return [A.length && k / A.length > .6 ? 2 : k ? 1 : 0, A.length ? `閉まっている店は、${A.length}軒。わけを聞けたのは、${k}軒です。` : '閉まっている店は、もう、ありません。']; }, 'tuna', '閉まった店を、見る'],
  ['買い物をしなくても、いていい場所を作る', S => { const L = [S.th.bench && 'ベンチ', S.th.hiroba && '広場', S.th.toilet && 'トイレ', opn(S, ['kodomo']) && '子どもの場所', opn(S, ['tana']) && '本だな'].filter(Boolean); return [L.length > 1 ? 2 : L.length, L.length ? `${L.join('・')}があります。` : 'すわれる所が、まだ、ありません。']; }, 'yaru|kouji', '工事を、見る'],
  ['毎日でなくていい。棚1つ、週に1日から', S => { const n = opn(S, ['tana', 'cowork', 'kitchen']), i = S.evm.asaichi?.n || 0; return [n && i ? 2 : n || i ? 1 : 0, n || i ? [n && `ためせる場所が、${n}つ`, i && `朝市が、${i}回`].filter(Boolean).join('。') + '。' : '小さくためせる場所は、まだ、ありません。']; }, 'tuna', '開きたい人を、見る'],
  ['場所をしぼる。となりが開くと、つぎの人が開きやすい', S => { const A = S.lots.filter(l => l.st === 'open' && l.neo), p = A.filter(l => A.some(q => q !== l && Math.abs(q.x - l.x) <= 1)).length; return [p > 3 ? 2 : A.length ? 1 : 0, A.length ? `新しい店は、${A.length}軒。${p ? `そのうち${p}軒が、すぐ近くにならんでいます。` : 'まだ、はなればなれです。'}` : '新しい店は、まだ、ありません。']; }, 'tuna', '開きたい人を、見る'],
  ['物を売る通り、だけでなくていい', S => { const k = S.pol.kata; return [k ? (S.kt >= 45 ? 2 : 1) : 0, k ? `「${D.KATA[k].n}」に、すると決めました。` : '何の通りにするか、まだ、決めていません。']; }, 'yaru|kata', '通りの型を、見る'],
  ['教える、見せる、ためしてもらう。開いたあとも、そばにいる', S => { const b = S.pol.banso, t = S.cnt.tsugu || 0; return [b === 2 || b && t ? 2 : b || t ? 1 : 0, `新しい店のそばには、「${D.POL.banso.lv[b][0]}」。${t ? `店をついだ人は、${t}人。` : ''}`]; }, 'yaru|kimari', '決まりごとを、見る'],
  ['「あの通りといえば」を、1つ持つ', S => [S.kt >= 55 ? 2 : S.kt > 12 ? 1 : 0, S.pol.kata ? `「${D.KATA[S.pol.kata].n}」としての知られ方は、${Math.round(S.kt)}点です。` : '街の人は、まだ「あの通り」とだけ、よんでいます。'], 'yaru|kata', '通りの型を、見る'],
  ['街の会社が、建物を買うか、まとめて借りる', () => [0, '会費でやっている組合には、まだ、大きすぎる手です。'], '', ''],
  ['年に1度の大きな日より、毎月の、小さな日', S => { const n = evAll(S); return [n > 7 ? 2 : n ? 1 : 0, n ? `行事は、これまでに、${n}回。` : '行事は、まだ、していません。']; }, 'yaru|gyoji', '行事を、見る'],
  ['カードや教室で、また来る人をふやす', S => { const p = S.pol.pt, k = S.evm.semi?.n || 0; return [p && k ? 2 : p || k ? 1 : 0, p && k ? `「${D.POL.pt.lv[p][0]}」と、まちゼミ${k}回。` : p ? `「${D.POL.pt.lv[p][0]}」を、つづけています。` : k ? `まちゼミを、${k}回、ひらきました。` : 'また来る人のための物は、まだ、ありません。']; }, 'yaru|kimari', '決まりごとを、見る'],
  ['直すお金や家賃を、少しだけ助ける', S => [S.flags.akiya ? 2 : 0, S.flags.akiya ? '空き店の補助を、市に出しました。' : '開く人への助けは、まだ、ありません。'], 'kane|atsu', 'お金の集め方を、見る'],
  ['外すか、直すか。外したあとの使い方を、先に決める', S => { const s = S.roof.st; return [s === 'old' ? 0 : 2, s === 'old' ? `屋根は、古いままです。いたみは、${Math.round(S.roof.wear)}点。` : `「${D.ROOF[s].n}」に、決めました。`]; }, 'kane|yane', '屋根のことを、見る'],
];
const ST = ['まだ', 'とちゅう', 'うちも'], cnt = i => OK.filter(r => r[2] === i).length, ORD = TE.map((_, i) => i).sort((a, b) => cnt(b) - cnt(a));
/* 消印：県の名前と、年 */
const kei = r => { const c = PF[r[1]]; return `<span class="km${r[0] ? '' : ' ng'}" aria-hidden="true"><i>${c}</i><b>${r[5] || ''}</b><i>${r[3] ? r[3] + '年' : '・・・'}</i></span>`; };
const pop = p => p >= 1 ? `${p < 10 ? p.toFixed(1).replace('.0', '') : Math.round(p)}万人` : `${n0(Math.round(p * 1e4 / 100) * 100)}人`;
const card = r => `<article class="tg0${r[0] ? '' : ' ng'}">${kei(r)}<div><p class="t">${esc(r[7])}</p><p class="k"><i>${r[0] ? '決め手' : 'つまずいた所'}</i>${esc(r[8])}</p><p class="m">${PF[r[1]]}・人口${pop(r[4])}${r[11] >= 0 ? `・はじめは「${FN[r[11]]}」${r[12] >= 0 ? `・${WS[r[12]]}から` : ''}` : ''}</p><a href="${esc(r[10])}" target="_blank" rel="noopener">${esc(r[9])}</a></div></article>`;
const P = 4, page = (L, t) => { const n = Math.max(1, Math.ceil(L.length / P)), g = (t.p || 0) % n; return `<div id="thl">${L.slice(g * P, g * P + P).map(card).join('')}</div>${n > 1 ? `<div class="pgr"><button class="sub" data-a="th|p|${(g + n - 1) % n}">前へ</button><span>${g + 1}／${n}</span><button class="sub" data-a="th|p|${(g + 1) % n}">つぎへ</button></div>` : ''}`; };
/* 1つの手の札 */
const panel = (S, i) => { const [d, f, go, b] = TE[i], [s, w] = f(S); return `<div class="tpn s${s}"><p class="h"><b>${WN[i]}</b><span>${cnt(i)}か所の決め手</span></p><p class="d">${d}</p><p class="u"><em class="s${s}">${ST[s]}</em><span>${w}</span></p>${go ? `<button class="${s === 2 ? 'sub' : 'go'}" data-a="go|${go}">${b}</button>` : ''}</div>`; };
/* 何年かかったか：1つの点が、1つの街 */
function years(S) {
  const W = 340, x0 = 16, x1 = 324, mx = 12, X = y => x0 + (x1 - x0) * Math.min(y, mx) / mx, H = {}, now = S.m / 12; let g = ''; for (const y of yrs) { const k = Math.min(y, mx), j = H[k] = (H[k] || 0) + 1; g += `<circle cx="${X(k).toFixed(1)}" cy="${(141 - j * 6.6).toFixed(1)}" r="2.9" fill="${y <= 1 ? RED : SKY}"/>`; }
  const nx = X(now), l = nx > 250; return `<svg class="yrs" viewBox="0 -18 ${W} 190" role="img" aria-label="よくなるまでの年数。まん中は${MID}年。1年でよくなったのは${yrs.filter(y => y <= 1).length}か所"><line x1="${x0 - 8}" x2="${x1 + 8}" y1="140" y2="140" stroke="${INK}" stroke-width="1.5"/>${[1, 3, 5, 7, 10, 12].map(y => `<text x="${X(y)}" y="156" text-anchor="middle" font-size="11.5" fill="${SUB}">${y}年${y === 12 ? '〜' : ''}</text>`).join('')}<path d="M${nx.toFixed(1)} -14V140" stroke="${RED}" stroke-width="2"/><text x="${(nx + (l ? -7 : 7)).toFixed(1)}" y="-4"${l ? ' text-anchor="end"' : ''} font-size="13" font-weight="700" fill="${RED}">いま、ここ</text>${g}</svg>`;
}
const mapV = (S, t) => { const N = PF.map((_, i) => TH.filter(r => r[1] === i).length), me = PF.findIndex(p => S.mk.pref.startsWith(p)); return `<div class="jm">${PF.map((p, i) => { const [x, y] = MP[i], big = i === 0; return `<button class="c${N[i] > 7 ? 3 : N[i] > 2 ? 2 : 1}${me === i ? ' me' : ''}" style="grid-area:${y + 1}/${x + 1}/span ${big ? 2 : 1}/span ${big ? 2 : 1}" data-a="th|pf|${i}" aria-pressed="${t.pf === i}" aria-label="${p}（${N[i]}か所）"><b${p.length > 2 ? ' class="l3"' : ''}>${p}</b>${N[i] > 1 ? `<i>${N[i]}</i>` : ''}</button>`; }).join('')}</div><p class="nt">47の都道府県ぜんぶに、お手本がありました。数字は、その県の数。赤いわくが、あなたの県です。</p>`; };
const near = S => { const p = S.mk.pop / 1e4; return OK.map(r => [Math.abs(Math.log(r[4] / p)), r]).sort((a, b) => a[0] - b[0]).map(a => a[1]); };
export function tehon(S, U) {
  const t = U.th ||= { v: 'te', w: null, pf: null, p: 0 }, me = PF.findIndex(p => S.mk.pref.startsWith(p)), top = `<p class="mt0">「うまくいった」とよばれる${NW}か所と、うまくいかなかった${NG.length}か所を、集めました。街の名前は、出どころに書いてあります。</p>${seg([['te', '手で見る', '12の手'], ['map', '地図で見る', '47の県'], ['near', '近い大きさ', `${pop(S.mk.pop / 1e4)}の街`], ['x', 'つまずいた', `${NG.length}の話`]], t.v, 'th|v', 's4')}`; let b;
  if (t.v === 'map') { const i = t.pf ?? me, L = TH.filter(r => r[1] === i); b = mapV(S, { ...t, pf: i }) + `<h3><span>${PF[i]}</span><small>${L.length}か所</small></h3>` + page(L, t); }
  else if (t.v === 'near') b = `<p>あなたの街の人口は、およそ<b>${pop(S.mk.pop / 1e4)}</b>。大きさの近い街から、ならべました。</p>` + page(near(S).slice(0, 12), t);
  else if (t.v === 'x') b = '<p>同じ所で、つまずかないために。うまくいかなかったと、話してくれた街があるから、次の街が、助かります。</p>' + page(NG, t);
  else { const w = t.w ?? ORD[0], mx = cnt(ORD[0]); b = `<div class="tel">${ORD.map(i => { const s = TE[i][1](S)[0]; return `<button data-a="th|w|${i}" aria-pressed="${w === i}" aria-label="${WN[i]}（${cnt(i)}か所・うちは${ST[s]}）"><b>${WN[i]}</b><span class="br"><i style="--w:${(cnt(i) / mx * 100).toFixed(0)}%"></i></span><small>${cnt(i)}</small><em class="s${s}">${s ? ST[s] : ''}</em></button>`; }).join('')}</div>${panel(S, w)}` + page(OK.filter(r => r[2] === w), t); }
  const f1 = yrs.filter(y => y <= 1).length; return sec('日本じゅうの、お手本', top + b, 'thp', 'tehon', `${TH.length}か所`)
    + sec('よくなるまで、何年かかったか', `${years(S)}<p>まん中は、<b>${MID}年</b>。1年でよくなった街は、${yrs.length}のうち、${f1}つだけでした。あなたは、いま、${S.m < 12 ? `${S.m + 1}か月目` : `${Math.floor(S.m / 12) + 1}年目`}です。</p><p class="nt">1つの点が、1つの街。年数が書いてある${yrs.length}か所。「うまくいった」と記事や国の事例に出た街だけを集めているので、やれば必ずこうなる、という数字ではありません。</p>`);
}
/* 「いま」のページに出す、今月の1枚。同じ県と、近い大きさの街から */
export function kyoTehon(S) { const me = PF.findIndex(p => S.mk.pref.startsWith(p)), A = OK.filter(r => r[1] === me), B = near(S).filter(r => r[1] !== me).slice(0, 34 - A.length), L = S.m % 3 === 0 && A.length ? A : B, r = L[Math.floor(S.m * 7 + S.seed) % L.length]; return sec('よその街の、やり方', card(r) + '<button class="lk" data-a="go|yaru|tehon">お手本を、もっと見る</button>', 'thp', '', '今月の1枚'); }
