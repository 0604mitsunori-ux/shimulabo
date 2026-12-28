// 街：ちょうちんの列（灯りの明るさ＝その宿の具合）・宿の番付・1軒ずつの札・閉まった宿・30年の街／閉館のはり紙・1年のしめ
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import * as Y from './yoyaku.js'; import { standing } from './advise.js'; import { fact, factCard } from './u2.js';
import { esc, rn, sn, jnS, n0, cl, man, PT, rivalFace, staffFace, sec, h3, seg, last, dateOf, ymN, sei, yearBars, NAVY, RED } from './u.js';
export const slots = S => S.rv.filter(r => r.st !== 'gone'), alive = S => V.open(S).length + S.mk.oth;
/* 3Dの温泉街へわたす形 */
export const rv3 = r => ({ id: r.id, name: sn(r.n), kind: { minp: 'min', ex: 'min', gai: 'guest' }[r.k] || r.k, d: r.d, ang: r.ang, pow: cl(r.oc || .4, .05, 1), seo: r.seo / 100, map: r.map / 100, ai: r.ai / 100, ad: r.mv?.k === 'boost' ? 1 : 0, por: cl(r.ox / 2, 0, 1), st: r.st });
export function order3(S, k) { // 選んでいる言葉での、ならび順。何番目かが、そのまま3Dの札に出る（宿でない行は null）
  if (S.over) return null; const T = G.wordTable(S), w = T.find(x => x.k === k) || T[0]; if (!w) return null; const id = x => x.me ? 'me' : x.r?.id ?? null, O = w.L.A.filter(x => !x.me).slice(0, 3).map(id), A = V.portalList(S).map(r => r.id), o = V.otaRank(S);
  if (S.pol.ota && o) { const i = o.r - 1; if (i < A.length) A.splice(i, 0, 'me'); else A[i] = 'me'; }
  return { map: w.L.M.map(id), seo: w.L.G.map(id), ai: w.ai >= .5 ? ['me', O[0], O[1]].filter(Boolean) : w.ai >= .2 ? [O[0], O[1], 'me'].filter(Boolean) : O, ota: A };
}
const KN = [...'一二三四五六七八九十'], CH = r => /big|chain|lux|biz/.test(r.k), head = r => CH(r) ? '支配人' : '主人';
/* その宿の、平日の1人分の値段（2食つきなら2食つき） */
const rvPrice = (S, r) => G.R100(G.FEE0 * S.mk.kp * r.pr * G.infl(S.m, G.PUP));
/* ちょうちんの列：近い順 */
function lanterns(S, sel) {
  const L = [{ me: 1, id: 'me', n: G.nm(S), h: S.cash < 0 ? 4 : S.over ? 5 : G.runway(S) === Infinity ? 0 : (G.runway(S) ?? 5) < 9 ? 2 : 1, st: 'open' }, ...S.rv.filter(r => r.st === 'open' || r.st === 'new' || (r.st === 'closed' && r.cl > S.m - 36)).sort((a, b) => a.d - b.d).map(r => ({ r, id: r.id, n: sn(r.n), h: r.st === 'new' ? 6 : V.hanOf(r), st: r.st }))];
  return `<div class="chos"><i class="rope" aria-hidden="true"></i>${L.map((x, i) => `<button class="cho h${x.h}${x.me ? ' me' : ''}${sel === x.id ? ' sel' : ''}" data-a="${x.me ? 'riv|me' : 'riv|' + x.id}" style="--i:${i}" aria-label="${esc(x.n)}（${x.st === 'closed' ? '閉館' : x.st === 'new' ? '工事中' : x.me ? 'あなたの宿' : V.HAN[x.h][0]}）"><i></i><b style="--n:${Math.max(7, Math.min(13, [...x.n].length))}">${esc([...x.n].slice(0, 13).join(''))}</b><small>${x.me ? 'あなた' : x.st === 'closed' ? '閉館' : x.st === 'new' ? '工事中' : `${n0(x.r.d)}m`}</small></button>`).join('')}</div>`;
}
/* 番付：評判のよい順に、東と西へ */
function banzuke(S) {
  const sc = r => V.rateW(r.rn, r.ra) * (r.q / 60), L = [{ me: 1, n: G.nm(S), s: V.rateW(S.rev.n, S.rev.avg) * (G.quality(S) / 60) }, ...V.open(S).map(r => ({ id: r.id, n: sn(r.n), s: sc(r) }))].sort((a, b) => b.s - a.s || (a.me ? -1 : 1)), RK = ['横綱', '横綱', '大関', '大関', '関脇', '関脇', '小結', '小結'], i0 = L.findIndex(x => x.me); let E = L.slice(0, 12); if (i0 >= 12) E = [...L.slice(0, 11), L[i0]];
  const it = (x, i) => { const k = x.me && i0 >= 12 ? i0 : i, r = RK[k] || `前頭${KN[Math.floor((k - 8) / 2)] || ''}`; return `<button class="r${Math.min(4, Math.floor(k / 2))}${x.me ? ' me' : ''}" data-a="riv|${x.me ? 'me' : x.id}"><small>${r}</small><b style="--n:${Math.max(6, Math.min(12, [...x.n].length))}">${esc([...x.n].length > 13 ? [...x.n].slice(0, 12).join('') + '…' : x.n)}</b></button>`; };
  return `<div class="bz"><div class="e">${E.map((x, i) => i % 2 ? '' : it(x, i)).join('')}</div><div class="c"><small>${G.year(S.m)}年${G.month(S.m)}月</small><b>${esc([...S.mk.short].slice(0, 6).join(''))}宿番付</b></div><div class="w">${E.map((x, i) => i % 2 ? it(x, i) : '').join('')}</div></div>`;
}
/* 30年の街：全国の旅館のへり方（2000年度64,831軒→2017年度38,622軒）と同じ速さだったとした計算 */
export const kako = mk => Array.from({ length: 30 }, (_, i) => Math.round(Math.max(1, mk.yado) * Math.exp(.0305 * (29 - i))));
const STATE = ['夜になると、どの窓も明るい', '落ちついている', '平日は、暗い窓が目立つ', '灯りのついていない部屋が多い', 'いつ、のれんがおりてもおかしくない'];
const TIP = { boost: ['まねして上乗せすると、1部屋で残るお金がへります。先に、直接の道を太くします', 'yoyaku', 'michi'], sale: ['安売りの宿とくらべられない場所へ。どんな人の宿かを決めます', 'tsukuri', 'kata'], map: ['口コミのお願いと、返事をつづけます。数で負けると、地図で下がります', 'yoyaku', 'miru'], seo: ['検索で抜かれる前に、街の歩き方のページをふやします', 'yoyaku', 'miru'], ai: ['「どんな人に合う宿か」を、自分のページにはっきり書きます', 'yoyaku', 'miru'], renew: ['部屋で負けても、人とお湯と料理で勝てます', 'tsukuri', 'kata'], sns: ['まかないの動画は、働きたい人にも見られています', 'yoyaku', 'miru'], wage: ['うちの仲居さんにも、声がかかるかもしれません', 'hito', 'team'] };
/* 1軒の札 */
export function card(S, r) {
  const K = D.RIVAL[r.k], no = r.st === 'closed', t = V.hanOf(r), m = r.mv ? D.MOVES[r.mv.k] : null, ex = r.k === 'ex' && S.deshi.find(d => d.id === r.ex), l = last(S), lv = S.lv, tp = TIP[r.mv?.k], price = rvPrice(S, r), mine = Math.round(Y.priceAt(S, 0));
  const R = [['平日の1人分', price, mine, x => n0(x) + '円', 0], ['部屋がうまる割合', r.oc * 100, l ? l.occ * 100 : null, x => x == null ? '−' : Math.round(x) + '%'], ['口コミの点', r.ra, S.rev.avg, x => x.toFixed(1) + '点'], ['口コミの数', r.rn, S.rev.n, x => n0(x) + '件'], ['地図の対策', r.map, lv.meo, n0], ['検索の対策', r.seo, lv.seo, n0], ['AIの対策', r.ai, lv.llmo, n0]];
  return `<div class="rvc${no ? ' dead' : ''}"><div class="hd2">${PT(rivalFace(r, S), 'l')}<div><b>${rn(r.n)}</b><small>${ex ? `あなたの宿にいた板長、${esc(sei(ex.name))}さんの宿` : K.n}<br>${n0(r.d)}m先・${n0(r.rm)}室・${head(r)} ${Math.round(r.age)}歳</small></div>${no ? '' : `<em class="hn h${t}">${V.HAN[t][0]}</em>`}</div>
${no ? `<p class="r b7">${dateOf(r.cl)}に、のれんをおろしました。${why(r)}</p>` : r.st === 'new' ? `<p class="b7">いま工事中。あと${Math.max(1, r.op - S.m)}か月で開きます。</p>` : `<table class="cmp"><tr><th></th><th>あちら</th><th>あなた</th></tr>${R.map(([n, a, b, f, w], i) => `<tr><th>${n}</th><td class="${w !== 0 && b != null && a > b ? 'w' : ''}">${f(a)}</td><td class="${w !== 0 && b != null && b > a ? 'w' : ''}">${f(b)}</td></tr>`).join('')}</table><p class="nt">ようす：${STATE[t]}。${r.sale > S.m ? '<b class="r">いま、大安売りをしています。</b>' : ''}${m ? `<b>いま「${m.n}」に力を入れています（あと約${Math.max(1, r.mv.to - S.m)}か月）。</b>` : ''}</p>${tp ? `<button class="lk" data-a="go|${tp[1]}|${tp[2]}">${tp[0]}</button>` : ''}`}</div>`;
}
const why = r => r.why === 'age' ? `主人は${Math.round(r.age)}歳。あとをつぐ人が、いませんでした。` : 'お客さんがへり、お金がつづきませんでした。';
export function pTown(S, U) {
  const r = S.rv.find(x => x.id === U.riv), T = standing(S), n = alive(S), z = S.mk.nR + S.mk.oth, K = kako(S.mk), ky = U.ky ?? 29, dead = S.rv.filter(x => x.st === 'closed' || x.st === 'gone').sort((a, b) => b.cl - a.cl), nw = S.rv.filter(x => x.st === 'new'), born = S.rv.filter(x => x.st === 'open' && x.op > 0), mv = V.open(S).filter(x => x.mv);
  const H = [...nw.map(x => [S.m + 9, `${n0(x.d)}m先で「${x.n}」が工事中。あと${Math.max(1, x.op - S.m)}か月で開きます。`, 'n']), ...dead.map(x => [x.cl, `「${x.n}」が、のれんをおろしました。${why(x)}`, 'd']), ...born.map(x => [x.op, `「${x.n}」が開きました。${x.k === 'ex' ? 'あなたの宿にいた、板長の宿です。' : ''}`, 'b'])].sort((a, b) => b[0] - a[0]).slice(0, 12);
  return sec('街の灯り', `${lanterns(S, U.riv)}<p class="nt">ちょうちんの明るさは、その宿の具合です（ゲームの設定）。さわると、くわしい札が出ます。</p>${r ? card(S, r) : ''}${mv.length ? `<ul class="mvs">${mv.slice(0, 4).map(x => `<li><button class="lk" data-a="riv|${x.id}">${rn(x.n)}</button><span>${D.MOVES[x.mv.k].n}に、力を入れている</span></li>`).join('')}</ul>` : ''}`)
    + sec('宿番付', `${banzuke(S)}<p class="nt">口コミと宿の良さで、近くの${T.n}軒の中の${T.rank}番目。右が、上の位です。</p>`)
    + sec('宿の数', `<div class="two"><div><small>街にのこる宿</small><b>${n0(n)}<i>軒</i></b><em>${n < z ? `引きついだ時より、${n0(z - n)}軒へった` : n > z ? `引きついだ時より、${n0(n - z)}軒ふえた` : '引きついだ時と同じ'}</em></div><div><small>${2027 - 29 + ky}年ごろ</small><b>${n0(K[ky])}<i>軒</i></b><em>計算した数</em></div></div>${seg([[29, 'いま'], [19, '10年前'], [9, '20年前'], [0, '29年前']], ky, 'ky', 'n4')}<p class="nt">昔の数は、全国の旅館と同じ速さでへったとした計算です。この街の記録ではありません。</p>${factCard('ryokan_kazu')}${factCard('tousan')}`)
    + (S.deshi.length ? sec('板長の宿', S.deshi.map(d => `<div class="row">${PT(staffFace({ role: 'ita', face: d.face }), 's')}<p><b>${esc(d.shop)}</b><br>${esc(sei(d.name))}さんが、${dateOf(d.m)}に独立。${d.st === 'open' ? 'いまも、のれんが出ています。' : `${dateOf(d.cl)}に、のれんをおろしました。`}</p></div>`).join('')) : '')
    + (H.length ? sec('街の出来事', `<ul class="hist">${H.map(([m, t, c]) => `<li class="${c}"><i>${m > S.m ? 'これから' : dateOf(m)}</i><span>${esc(jnS(S, t))}</span></li>`).join('')}</ul>`) : '') + sec('街の数字', `${factCard('akiyado')}${factCard('yumeguri')}${factCard('yu_heru')}${factCard('shukuhakuzei')}${factCard('tonari_jishin')}`);
}
/* 閉館のはり紙（月のしめのあとに、大きく見せる） */
export function closeCard(S, r) {
  const d = r.k === 'ex' && S.deshi.find(d => d.id === r.ex), f = fact(S.done.close1 ? 'akiyado' : 'tousan'), left = alive(S);
  return `<div class="sh"><div class="hei" role="dialog" aria-modal="true" aria-label="閉館のお知らせ"><div class="toita"><div class="harig"><i></i><i></i><h2>閉館のお知らせ</h2><p>長いあいだ、<br>ありがとうございました。<br>${rn(r.n)}は、${dateOf(r.cl)}をもって、<br>のれんをおろします。</p><p>${r.why === 'age' ? 'お湯は、いまも、わいています。' : '廊下の灯りだけ、つけておきます。'}</p><p class="sg">${head(r)}</p></div></div><div class="b"><div class="row">${PT(rivalFace(r, S))}<p>${d ? `${esc(sei(d.name))}さんは、あなたの宿で板場にいた人です。独立から、${ymN(Math.max(1, r.cl - d.m))}でした。` : why(r)}</p></div><p class="lft">街にのこる宿　<b>${n0(left)}</b>軒</p>${f ? `<button class="evf" data-a="src|${f.k}"><i>実データ</i><span>${esc(f.t)}</span><b>${esc(f.big)}${esc(f.unit)}</b></button>` : ''}<button class="nxb" data-a="nextcard" data-f>つぎへ</button></div></div></div>`;
}
/* 1年のしめ：3月の月のしめのあとに出る */
const NK = [33.0, 36.6, 38.2, 35.3, 38.5, 35.0, 37.2, 45.7, 38.8, 41.8, 42.1, 35.1];   // 旅館の客室稼働率 2025年1〜12月（観光庁 宿泊旅行統計・全国）
export function yearCard(S, y) {
  const h = S.hist.slice(y * 12, y * 12 + 12), p = y ? S.hist.slice(y * 12 - 12, y * 12) : [], sm = (L, k) => L.reduce((a, b) => a + (typeof k === 'function' ? k(b) : b[k] || 0), 0), sl = sm(h, 'sales'), ps = sm(p, 'sales'), fee = sm(h, 'fees'), nP = sm(h, 'nP'), nR = sm(h, 'nR'), dir = nR ? sm(h, x => x.dir * x.nR) / nR : 0, d0 = p.length ? sm(p, x => x.dir * x.nR) / Math.max(1, sm(p, 'nR')) : null, net = sm(h, x => x.net + x.oneoff + x.ct - x.vatP), a0 = y * 12, occ = nR / Math.max(1, sm(h, x => x.open * x.inn.rooms));
  const gone = S.rv.filter(r => (r.st === 'closed' || r.st === 'gone') && r.cl >= a0 && r.cl < a0 + 12).length, q = sm(h, x => x.gone.reduce((a, s) => a + (s.n || 1), 0)), rw = G.runway(S), mk = S.done['matsu' + (y + 1)] != null ? [0, 0, 1, 1, 2, 2, 3, 3, 4, 5][y] : null;
  const say = S.cash < 0 ? '通帳は、0円を下回っています。' : rw === Infinity || rw > 60 ? 'いまのペースなら、しばらくつぶれません。' : `いまのペースだと、あと${rw >= 12 ? `${Math.floor(rw / 12)}年${rw % 12 ? `${rw % 12}か月` : ''}` : `${rw}か月`}でつぶれます。`, cmp = (a, b, f, inv) => b == null ? '' : `<small class="${(a - b) * (inv ? -1 : 1) < 0 ? 'r' : ''}">前の年より<wbr><span>${a >= b ? '＋' : '−'}${f(Math.abs(a - b))}</span></small>`;
  return `<div class="sh"><div class="yr" role="dialog" aria-modal="true" aria-label="${y + 1}年目のしめ"><div class="yh"><div class="ti"><small>${G.year(a0)}年度</small><b>${KN[y] || y + 1}年目</b></div><div><p class="bigs"><b>${n0(nP)}</b>人が、<br>この宿で眠りました。</p><p>${gone ? `まわりの宿は、この1年で${gone}軒、のれんをおろしました。` : 'まわりの宿は、1軒もへっていません。'}${say}</p></div>${mk != null ? `<figure>${PT('mt_' + mk, 'xl')}<figcaption>大みそか、松の間</figcaption></figure>` : ''}</div>
<dl class="m4"><div><dt>1年の売上</dt><dd>${man(sl)}</dd>${cmp(sl, ps || null, man)}</div><div class="fe"><dt>はらった手数料</dt><dd class="r">${man(fee)}</dd>${cmp(fee, p.length ? sm(p, 'fees') : null, man, 1)}</div><div><dt>直接の予約</dt><dd>${Math.round(dir * 100)}<i>%</i></dd>${cmp(dir * 100, d0 == null ? null : d0 * 100, v => Math.round(v) + 'ポイント')}</div><div><dt>${net < 0 ? '通帳のへった分' : '通帳のふえた分'}</dt><dd class="${net < 0 ? 'r' : ''}">${man(Math.abs(net))}</dd></div></dl>
<h3><span>部屋がうまった割合</span><small>1年で ${Math.round(occ * 100)}%</small></h3>${yearBars(h.map(l => ({ n: `${l.mo}月`, b: l.occA * 100, l: NK[l.mo - 1], v: `${Math.round(l.occA * 100)}%（全国の旅館 ${NK[l.mo - 1]}%）`, tip: dateOf(l.m) })), { h: 132, f: v => Math.round(v) + '%', t: '月ごとの、部屋がうまった割合' })}<p class="nt"><i class="ln"></i>赤い線は、全国の旅館（2025年・観光庁の宿泊旅行統計）。休館日もふくめた、1年の全部の夜の割合です。</p>
<p class="nt">${[q ? `この1年で、${n0(q)}人がやめました。` : 'この1年で、やめた人はいません。', `口コミは ${S.rev.avg.toFixed(2)}点、${n0(S.rev.n)}件。`, `また来てくれる常連さんは、${n0(S.reg.c)}組。`].join('')}</p><button class="nxb" data-a="nextcard" data-f>${KN[y + 1] || y + 2}年目へ</button></div></div>`;
}
