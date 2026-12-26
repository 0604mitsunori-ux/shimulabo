// 開店のしたく：あなた（どうやって前の店をやめるか） → 街 → 場所 → 店 → 名前 → お金
import * as D from './data.js'; import * as G from './engine.js'; import { outlook } from './advise.js'; import { fact, factCard } from './u2.js';
import { esc, n0, yen, man, cl, PT, seg, h2, short, src, bar } from './u.js';
import { tr, SCI } from './tress.js'; import { stName } from './name-ui.js';
const JP = [['北海道', 11, 0, 2], ['青森', 11, 2], ['秋田', 10, 3], ['岩手', 11, 3], ['山形', 10, 4], ['宮城', 11, 4], ['石川', 7, 5], ['富山', 8, 5], ['新潟', 9, 5], ['福島', 10, 5], ['福井', 7, 6], ['岐阜', 8, 6], ['長野', 9, 6], ['群馬', 10, 6], ['栃木', 11, 6], ['茨城', 12, 6], ['島根', 3, 7], ['鳥取', 4, 7], ['兵庫', 5, 7], ['京都', 6, 7], ['滋賀', 7, 7], ['愛知', 8, 7], ['山梨', 9, 7], ['埼玉', 10, 7], ['東京', 11, 7], ['千葉', 12, 7], ['山口', 2, 8], ['広島', 3, 8], ['岡山', 4, 8], ['大阪', 6, 8], ['奈良', 7, 8], ['三重', 8, 8], ['静岡', 9, 8], ['神奈川', 11, 8], ['佐賀', 0, 9], ['福岡', 1, 9], ['大分', 2, 9], ['和歌山', 7, 9], ['長崎', 0, 10], ['熊本', 1, 10], ['宮崎', 2, 10], ['愛媛', 4, 10], ['香川', 5, 10], ['鹿児島', 1, 11], ['高知', 4, 11], ['徳島', 5, 11], ['沖縄', 0, 12]];
const RC = ['#efe2e6', '#d9b4c1', '#b47a92', '#85456a', '#4b1f45'];
export const STEPS = ['あなた', '街', '場所', '店', '名前', 'お金'];
export const MITATE = ['', '◎ 残しやすい', '○ 残せそう', '△ ぎりぎり', '▲ きびしい', '× かなり危ない'];
const wan = v => v >= 1e4 ? n0(v / 1e4) + '万人' : n0(v) + '人';
export function setupPage(U, C) { const s = U.set, row = s.row, pf = row && C.pref[+row[0].slice(0, 2) - 1], mk = row && G.market(row, pf, s.loc); return [stWho, stCity, stLoc, stShop, stName, stMoney][s.step](U, C, s, row, pf, mk); }

/* 県ごとの、10万人あたりの美容室（街の合計から） */
let PER, NAT = 0; const per100 = C => { if (PER) return PER; const a = Array.from({ length: 47 }, () => [0, 0]); for (const r of C.rows) { const p = a[+r[0].slice(0, 2) - 1]; p[0] += r[3]; p[1] += r[10]; } PER = a.map(p => p[1] / p[0] * 1e5); PER.n = a.map(p => p[1]); NAT = a.reduce((s, p) => s + p[0], 0) / a.reduce((s, p) => s + p[1], 0); return PER; };
/* 1 あなた */
const WB = { tencho: 'oa_0', tokai: 'ob_0', modori: 'oc_0' };
export const f0Of = s => Math.round(D.WHO[s.who].f0 * D.BYE[s.bye].k);
function stWho(U, C, s) {
  const w = D.WHO[s.who], k = f0Of(s);
  return h2('あなたは、どんな美容師？') + `<div class="opt who">${Object.keys(D.WHO).map(k => { const w = D.WHO[k]; return `<button data-a="set|who|${k}" aria-pressed="${s.who === k}">${PT(WB[k])}<span class="x"><b>${w.n}</b><small>${w.d}</small><span class="mts">${bar('切る腕', w.skill)}${bar('話す力', w.talk)}${bar('まとめる力', w.mng * 100)}${bar('ネット', w.web * 100)}</span><small class="ink">前の店の指名客 <b>${w.f0}人</b>・貯金 ${man(w.own)}・借りられるお金 ${man(w.lmax)}まで</small></span></button>`; }).join('')}</div>
${h2('前の店を、どうやってやめた？', 'お客さんは、ついて来てくれる？')}<div class="bye"><div class="btb">${tr(w.f0, '#8d8488', { seed: 9, max: 220, c: 'ghost' })}${tr(k, '#6d2f63', { seed: 9, max: 220, from: 0 })}</div><p>前の店での指名のお客さん <b>${w.f0}人</b>のうち、<br>ついて来てくれるのは <em>約${k}人</em></p></div><div class="opt">${Object.keys(D.BYE).map(b => { const B = D.BYE[b]; return `<button data-a="set|bye|${b}" aria-pressed="${s.bye === b}"><span class="m">約${Math.round(w.f0 * B.k)}人</span><b>${B.n}</b><small>${B.d}</small></button>`; }).join('')}</div>${factCard('meibobatsu')}${factCard('keiken15')}`;
}
/* 2 街 */
function stCity(U, C, s, row, pf) {
  const P = per100(C), cp = s.pref, list = s.q ? C.rows.filter(r => r[1].includes(s.q) || r[2].includes(s.q)).slice(0, 14) : cp != null ? C.rows.filter(r => +r[0].slice(0, 2) - 1 === cp).sort((a, b) => b[10] - a[10]) : [], cut = s.q || s.more ? list : list.slice(0, 16), so = [...P].sort((a, b) => a - b), q = [8, 18, 29, 38].map(i => so[i]), rc = v => q.filter(x => v >= x).length;
  return h2('どの街で開く？') + `<p class="le">日本の1,892の市・区・町・村。美容室の数は、国の調査の数字です。</p>
<div class="srch"><input type="search" id="q" value="${esc(s.q)}" placeholder="街の名前でさがす（例：ふなばし、長岡）" autocomplete="off" aria-label="街の名前でさがす"></div>${s.q || cp != null ? '' : `<div class="pk"><span>はじめてなら</span>${[['39201', '高知市', 'やさしめ'], ['15202', '長岡市', 'ふつう'], ['12204', '船橋市', 'むずかしい'], ['13113', '渋谷区', '生き残れたら本物']].map(([c, n, t]) => `<button data-a="city|${c}" aria-pressed="${!!row && row[0] === c}">${n}<small>${t}</small></button>`).join('')}</div>`}
<div id="qr">${cityList(cut, row, list.length > cut.length ? list.length : 0)}</div>
<div class="jp" ${s.q ? 'hidden' : ''}>${JP.map(([n, x, y, w = 1]) => { const i = C.pref.findIndex(p => p[0].replace(/[都府県]$/, '') === n || p[0] === n), k = rc(P[i]); return `<button style="grid-area:${y + 1}/${x + 1}/span ${w}/span ${w};--c:${RC[k]}" class="${k > 2 ? 'w' : ''}" data-a="pref|${i}" aria-pressed="${cp === i}" data-tip="${n}　美容室 ${n0(P.n[i])}軒|10万人に ${n0(P[i])}軒">${n}</button>`; }).join('')}</div>
<div class="lg" ${s.q ? 'hidden' : ''}>10万人あたりの美容室　少ない${RC.map(c => `<i style="background:${c}"></i>`).join('')}多い ${src('machi_salon')}</div>
${row ? cityCard(C, row, pf) : ''}`;
}
export const cityList = (L, row, more) => `<div class="cl">${L.map(r => `<button data-a="city|${r[0]}" aria-pressed="${!!row && row[0] === r[0]}"><span>${short(r[1])}</span><small>${r[10] ? `美容室 ${n0(r[10])}軒` : '美容室 なし'}</small></button>`).join('')}</div>${more ? `<p class="ctr"><button class="lk" data-a="more">のこり${more - 16}の街も見る</button></p>` : ''}`;
function cityCard(C, r, pf) {
  per100(C); const pp = r[10] ? r[3] / r[10] : 0, na = NAT, mx = Math.max(pp, na, 1100), t = G.market(r, pf, 'ekimae').tsubo;
  return `<div id="cc">${h2(`${pf[0]} ${short(r[1])}`, 'この街の数字')}
${r[10] ? `<div class="ppl"><div class="bg"><span>美容室は</span><b>${n0(r[10])}<i>軒</i></b></div><div class="rw">${SCI().repeat(Math.min(60, r[10]))}${r[10] > 60 ? `<em>…ほか${n0(r[10] - 60)}軒</em>` : ''}</div>
<div class="vs"><span>1軒を支える人</span><i style="--w:${pp / mx * 100}%" class="${pp < na ? 'lo' : ''}"></i><b>${n0(pp)}人</b><span>全国の平均</span><i style="--w:${na / mx * 100}%" class="nn"></i><b>${n0(na)}人</b></div><p class="le">${pp < na * .55 ? '1軒を支える人が、とても少ない街です。遠くからも切りに来ますが、店の数はもっと多い。' : pp < na * .9 ? '美容室が多めの街です。お客さんの取り合いになります。' : pp < na * 1.25 ? '全国の平均に近い街です。' : '美容室が少なめの街です。お客さんは来ますが、美容師は見つかりにくいことがあります。'}</p></div>` : '<p class="le">美容室が1軒もない街です。お客さんは少ないけれど、ライバルもいません。</p>'}
<div class="kv"><div>住んでいる人<b>${n0(r[3])}人</b></div><div>昼にいる人<b>${n0(r[5])}人</b></div><div>人口の増え方（5年）<b class="${r[3] < r[4] ? 'r' : ''}">${((r[3] / r[4] - 1) * 100).toFixed(1).replace('-', '−')}%</b></div><div>65歳以上<b>${Math.round(r[7] * 100)}%</b></div><div>カットの値段<b>${r[18] ? n0(r[18]) + '円' : '−'}</b><small class="nz">${r[18] ? (r[19] ? 'この街の値' : '県庁のある街の値') : ''}</small></div><div>1人あたりの所得<b>年${n0(r[9])}万円</b></div><div>駅前1階の家賃（推計）<b>1坪 ${n0(t)}円</b></div><div>美容師1人に来る求人（県）<b>${pf[5] ? pf[5].toFixed(1) + '件' : '−'}</b></div></div></div>`;
}
/* 3 場所 */
export const outCfg = (s, loc) => ({ code: s.row[0], loc, size: loc === 'home' ? 'one' : loc === 'bldg' && s.size === 'x' ? 'l' : s.size, level: s.level, who: s.who, bye: s.bye, mate: loc === 'home' ? 'none' : s.mate });
function stLoc(U, C, s, row, pf) {
  return h2('どんな場所で？', short(row[1])) + `<p class="le">3Dの街に、まわりの美容室を並べました。「見立て」は、ふつうにがんばる人が3年目に毎月いくら残せそうかを、この計算で試したものです。</p><div class="opt loc">${Object.keys(D.LOCS).map(k => {
    const L = D.LOCS[k], mk = G.market(row, pf, k), rent = G.R1000(mk.tsubo * D.SIZES[s.size].tsubo * (L.open7 ? 1.15 : 1));
    return `<button data-a="set|loc|${k}" aria-pressed="${s.loc === k}"><span class="m" data-out="${k}">${s.out?.[k] ? MITATE[s.out[k].star] : '見立て中'}</span><b>${L.n}</b><small>${L.d}</small><span class="fx"><span>家賃 <b>${L.solo ? '0円' : '月' + man(rent)}</b></span><span>通える人 <b>${wan(Math.round(mk.T / 100) * 100)}</b></span><span>まわりの美容室 <b>${n0(mk.nR + mk.oth)}軒</b></span>${L.buy ? `<span>ゆずり受け <b>${man(L.buy)}</b></span>` : ''}</span></button>`; }).join('')}</div>${factCard('chikai')}`;
}
export function fillOut(s, C, done) { // 見立ては1つずつ、画面が止まらないように
  const row = s.row, pf = C.pref[+row[0].slice(0, 2) - 1], key = [row[0], s.size, s.level, s.who, s.bye, s.mate].join(); if (s.outKey !== key) { s.outKey = key; s.out = {}; }
  const L = Object.keys(D.LOCS).filter(k => !s.out[k]), go = () => { const k = L.shift(); if (!k || s.outKey !== key) return done?.(); s.out[k] = outlook(outCfg(s, k), row, pf); const e = document.querySelector(`[data-out="${k}"]`); if (e) { e.textContent = MITATE[s.out[k].star]; e.className = 'm s' + s.out[k].star; } setTimeout(go, 12); }; setTimeout(go, 60);
}
/* 4 店 */
function stShop(U, C, s, row, pf, mk) {
  const solo = D.LOCS[s.loc].solo;
  return h2('どれくらいの店にする？') + (solo ? '<p class="le">自宅の1室なので、椅子は1つ。お客さんを、1人ずつ迎えます。</p>' : `<div class="opt c2">${Object.keys(D.SIZES).map(k => { const z = D.SIZES[k]; return `<button data-a="set|size|${k}" aria-pressed="${s.size === k}"><b>${z.n}</b><small>シャンプー台${z.basin}台・${z.tsubo}坪・家賃 月${man(G.R1000(mk.tsubo * z.tsubo * (D.LOCS[s.loc].open7 ? 1.15 : 1)))}</small></button>`; }).join('')}</div>`) + factCard('hitori_mise') + `
${h2('内装は？')}<div class="opt">${D.LEVELS.map((l, i) => { const c = G.opening(mk, { ...s, size: solo ? 'one' : s.size, level: i }); return `<button data-a="set|level|${i}" aria-pressed="${s.level === i}"><span class="m">${man(c.dep)}</span><b>${l.n}</b><small>${l.d}</small></button>`; }).join('')}</div>
${solo ? '' : h2('だれと始める？') + `<div class="opt">${Object.keys(G.MATE).map(k => { const w = G.MATE[k], c = k === 'none' ? 0 : G.R1000(G.payOf(k === 'as' ? 1 : 8) * (1 + .8 * (mk.wage - 1)) * G.NOSOC); return `<button data-a="set|mate|${k}" aria-pressed="${s.mate === k}"><span class="m">${c ? '月' + man(c) : '0円'}</span><b>${w.n}</b><small>${w.d}</small></button>`; }).join('')}</div>`}${factCard('isu_kimari')}`;
}
/* 5 名前は name-ui.js。6 お金 */
export const setupCfg = s => { const solo = D.LOCS[s.loc].solo; return { nv: 1, seed: s.seed, code: s.row?.[0], loc: s.loc, size: solo ? 'one' : s.size, level: s.level, who: s.who, bye: s.bye, mate: solo ? 'none' : s.mate, loan: s.loan ?? recLoan(s), name: s.name || s.autoName }; };
const cfg0 = s => ({ ...s, size: D.LOCS[s.loc].solo ? 'one' : s.size });
export const recLoan = s => { const op = G.opening(s.mk, cfg0(s)), w = D.WHO[s.who]; return cl(Math.ceil((op.sum + 3e6 - w.own) / 5e5) * 5e5, 5e5, w.lmax); };
export const leftMoney = s => { const o = cfg0(s), op = G.opening(s.mk, o), w = D.WHO[s.who], loan = s.loan ?? recLoan(s), left = w.own + loan - op.sum, z = D.SIZES[o.size], sal = o.mate === 'none' || D.LOCS[s.loc].solo ? 0 : G.R1000(G.payOf(o.mate === 'as' ? 1 : 8) * (1 + .8 * (s.mk.wage - 1)) * G.NOSOC), fix = op.rent + 13000 + z.chairs * 6200 + 24000 + 22000 + sal + G.LIVE + loan * .026 / 12; return { op, w, loan, left, fix, mon: left / fix }; };
function stMoney(U, C, s) {
  const q = leftMoney(s);
  return h2('いくら借りて始める？') + `<div class="fr"><label>借りるお金</label><input type="range" min="0" max="${q.w.lmax}" step="500000" value="${q.loan}" data-i="loan" aria-label="借りるお金"><span class="v" id="loanv">${man(q.loan)}</span></div><div id="opr">${openReceipt(s, q)}</div>${factCard('kaigyou_hi')}${factCard('keikaku_miman')}`;
}
export const openReceipt = (s, q) => `<table><tr><th>開店にかかるお金</th><th></th></tr>${q.op.items.map(([l, n]) => `<tr><td>${l}</td><td>${yen(n)}</td></tr>`).join('')}<tr class="t"><td>合計</td><td>${yen(q.op.sum)}</td></tr><tr><td>あなたの貯金 ＋ 借りたお金</td><td>${yen(q.w.own + q.loan)}</td></tr><tr class="t"><td>開店の日に、手元に残るお金</td><td class="${q.left < 0 ? 'r' : ''}">${yen(q.left)}</td></tr></table><p class="le">年2.6%・7年で返します。はじめの半年は利子だけ。7か月目から、毎月${man(q.loan / 84)}の返済が始まります。</p>`;
export const leftBar = s => { const q = leftMoney(s); return q.left < 0 ? `<span class="r">お金が${man(-q.left)}たりません。</span><span>借りるお金をふやすか、小さくて安い店に。</span>` : `手元に残るお金<b>${man(q.left)}</b><span>だれも来なければ <b class="${q.mon < 5 ? 'r' : ''}">${Math.max(0, Math.floor(q.mon))}か月</b> でなくなる</span>`; };
