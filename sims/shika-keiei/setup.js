// 開院のしたく：街 → 場所 → 医院 → あなた → お金
import * as D from './data.js'; import * as G from './engine.js'; import { outlook } from './advise.js'; import { fact, factCard } from './u2.js';
import { esc, n0, yen, man, cl, PT, seg, h2, short, src } from './u.js';
import { tooth } from './arch.js';
const JP = [['北海道', 11, 0, 2], ['青森', 11, 2], ['秋田', 10, 3], ['岩手', 11, 3], ['山形', 10, 4], ['宮城', 11, 4], ['石川', 7, 5], ['富山', 8, 5], ['新潟', 9, 5], ['福島', 10, 5], ['福井', 7, 6], ['岐阜', 8, 6], ['長野', 9, 6], ['群馬', 10, 6], ['栃木', 11, 6], ['茨城', 12, 6], ['島根', 3, 7], ['鳥取', 4, 7], ['兵庫', 5, 7], ['京都', 6, 7], ['滋賀', 7, 7], ['愛知', 8, 7], ['山梨', 9, 7], ['埼玉', 10, 7], ['東京', 11, 7], ['千葉', 12, 7], ['山口', 2, 8], ['広島', 3, 8], ['岡山', 4, 8], ['大阪', 6, 8], ['奈良', 7, 8], ['三重', 8, 8], ['静岡', 9, 8], ['神奈川', 11, 8], ['佐賀', 0, 9], ['福岡', 1, 9], ['大分', 2, 9], ['和歌山', 7, 9], ['長崎', 0, 10], ['熊本', 1, 10], ['宮崎', 2, 10], ['愛媛', 4, 10], ['香川', 5, 10], ['鹿児島', 1, 11], ['高知', 4, 11], ['徳島', 5, 11], ['沖縄', 0, 12]];
const RC = ['#d5ece4', '#a4d6c9', '#5fb3a1', '#2a8172', '#124a41'], rc = v => v < 42 ? 0 : v < 46 ? 1 : v < 50 ? 2 : v < 57 ? 3 : 4;
export const STEPS = ['街', '場所', '医院', 'あなた', 'お金'];
export const MITATE = ['', '◎ 残しやすい', '○ 残せそう', '△ ぎりぎり', '▲ きびしい', '× かなり危ない'];
const wan = v => v >= 1e4 ? n0(v / 1e4) + '万人' : n0(v) + '人';
export function setupPage(U, C) { const s = U.set, row = s.row, pf = row && C.pref[+row[0].slice(0, 2) - 1], mk = row && G.market(row, pf, s.loc); return [stCity, stLoc, stShop, stWho, stMoney][s.step](U, C, s, row, pf, mk); }

/* 1 街 */
let nat = 0; const national = C => nat ||= C.rows.reduce((a, r) => a + r[3], 0) / C.rows.reduce((a, r) => a + r[10], 0);
function stCity(U, C, s, row, pf) {
  const cp = s.pref, list = s.q ? C.rows.filter(r => r[1].includes(s.q) || r[2].includes(s.q)).slice(0, 14) : cp != null ? C.rows.filter(r => +r[0].slice(0, 2) - 1 === cp).sort((a, b) => b[10] - a[10]) : [], cut = s.q || s.more ? list : list.slice(0, 16);
  return h2('どの街で開く？') + `<p class="le">日本の1,892の市・区・町・村。歯医者の数は、国の調査の数字です。</p>
<div class="srch"><input type="search" id="q" value="${esc(s.q)}" placeholder="街の名前でさがす（例：ふなばし、長岡）" autocomplete="off" aria-label="街の名前でさがす"></div>${s.q || cp != null ? '' : `<div class="pk"><span>はじめてなら</span>${[['32203', '出雲市', 'やさしめ'], ['15202', '長岡市', 'ふつう'], ['12204', '船橋市', 'むずかしい'], ['13113', '渋谷区', '生き残れたら本物']].map(([c, n, t]) => `<button data-a="city|${c}" aria-pressed="${!!row && row[0] === c}">${n}<small>${t}</small></button>`).join('')}</div>`}
<div id="qr">${cityList(cut, row, list.length > cut.length ? list.length : 0)}</div>
<div class="jp" ${s.q ? 'hidden' : ''}>${JP.map(([n, x, y, w = 1]) => { const i = C.pref.findIndex(p => p[0].replace(/[都府県]$/, '') === n || p[0] === n), v = C.pref[i][3], k = rc(v); return `<button style="grid-area:${y + 1}/${x + 1}/span ${w}/span ${w};--c:${RC[k]}" class="${k > 2 ? 'w' : ''}" data-a="pref|${i}" aria-pressed="${cp === i}" data-tip="${n}　歯医者 ${n0(C.pref[i][2])}軒|10万人に ${v.toFixed(1)}軒">${n}</button>`; }).join('')}</div>
<div class="lg" ${s.q ? 'hidden' : ''}>10万人あたりの歯医者　少ない${RC.map(c => `<i style="background:${c}"></i>`).join('')}多い ${src('clinics')}</div>
${row ? cityCard(C, row, pf) : ''}`;
}
export const cityList = (L, row, more) => `<div class="cl">${L.map(r => `<button data-a="city|${r[0]}" aria-pressed="${!!row && row[0] === r[0]}"><span>${short(r[1])}</span><small>${r[10] ? `歯医者 ${n0(r[10])}軒` : '歯医者 なし'}</small></button>`).join('')}</div>${more ? `<p class="ctr"><button class="lk" data-a="more">のこり${more - 16}の街も見る</button></p>` : ''}`;
function cityCard(C, r, pf) {
  const pp = r[10] ? r[3] / r[10] : 0, na = national(C), mx = Math.max(pp, na, 2600), t = G.market(r, pf, 'ekimae').tsubo, kj = G.kyujin(r[0]);
  return `<div id="cc">${h2(`${pf[0]} ${short(r[1])}`, 'この街の数字')}
${r[10] ? `<div class="ppl"><div class="bg"><span>歯医者は</span><b>${n0(r[10])}<i>軒</i></b></div><div class="rw">${Array.from({ length: Math.min(60, r[10]) }, () => tooth(0)).join('')}${r[10] > 60 ? `<em>…ほか${n0(r[10] - 60)}軒</em>` : ''}</div>
<div class="vs"><span>1軒を支える人</span><i style="--w:${pp / mx * 100}%" class="${pp < na ? 'lo' : ''}"></i><b>${n0(pp)}人</b><span>全国の平均</span><i style="--w:${na / mx * 100}%" class="nn"></i><b>${n0(na)}人</b></div><p class="le">${pp < na * .5 ? '1軒を支える人が、とても少ない街です。患者さんの取り合いになります。' : pp < na * .9 ? '歯医者が多めの街です。昼に働きに来る人もいますが、取り合いになります。' : pp < na * 1.35 ? '全国の平均に近い街です。' : '歯医者が少なめの街です。患者さんは来ますが、衛生士は見つかりにくいことがあります。'}</p></div>` : '<p class="le">歯医者が1軒もない街です。患者さんは少ないけれど、ライバルもいません。</p>'}
<div class="kv"><div>住んでいる人<b>${n0(r[3])}人</b></div><div>昼にいる人<b>${n0(r[5])}人</b></div><div>人口の増え方（5年）<b class="${r[3] < r[4] ? 'r' : ''}">${((r[3] / r[4] - 1) * 100).toFixed(1).replace('-', '−')}%</b></div><div>65歳以上<b>${Math.round(r[7] * 100)}%</b></div><div>1人あたりの所得<b>年${n0(r[9])}万円</b></div><div>駅前1階の家賃（推計）<b>1坪 ${n0(t)}円</b></div><div>新しい衛生士1人に来る求人<b>${kj.toFixed(1)}件</b></div><div>最低賃金（県）<b>${n0(pf[1])}円</b></div></div></div>`;
}
/* 2 場所 */
export const outCfg = (s, loc) => ({ code: s.row[0], loc, size: loc === 'bldg' && s.size === 'x' ? 'l' : s.size, level: s.level, who: s.who, naikan: s.naikan });
function stLoc(U, C, s, row, pf) {
  return h2('どんな場所で？', short(row[1])) + `<p class="le">左の街に、まわりの歯医者を並べました。「見立て」は、ふつうにがんばる院長が3年目に毎月いくら残せそうかを、この計算で試したものです。</p><div class="opt loc">${Object.keys(D.LOCS).map(k => {
    const L = D.LOCS[k], mk = G.market(row, pf, k), rent = G.R1000(mk.tsubo * D.SIZES[s.size].tsubo * (L.open7 ? 1.15 : 1));
    return `<button data-a="set|loc|${k}" aria-pressed="${s.loc === k}"><span class="m" data-out="${k}">${s.out?.[k] ? MITATE[s.out[k].star] : '見立て中'}</span><b>${L.n}</b><small>${L.d}</small><span class="fx"><span>家賃 <b>月${man(rent)}</b></span><span>通える人 <b>${wan(Math.round(mk.T / 100) * 100)}</b></span><span>まわりの歯医者 <b>${mk.nR}軒</b></span>${L.buy ? `<span>ゆずり受け <b>${man(L.buy)}</b></span>` : ''}</span></button>`; }).join('')}</div>`;
}
export function fillOut(s, C, done) { // 見立ては1つずつ、画面が止まらないように
  const row = s.row, pf = C.pref[+row[0].slice(0, 2) - 1], key = [row[0], s.size, s.level, s.who, s.naikan].join(); if (s.outKey !== key) { s.outKey = key; s.out = {}; }
  const L = Object.keys(D.LOCS).filter(k => !s.out[k]), go = () => { const k = L.shift(); if (!k || s.outKey !== key) return done?.(); s.out[k] = outlook(outCfg(s, k), row, pf); const e = document.querySelector(`[data-out="${k}"]`); if (e) { e.textContent = MITATE[s.out[k].star]; e.className = 'm s' + s.out[k].star; } setTimeout(go, 12); }; setTimeout(go, 60);
}
/* 3 医院 */
function stShop(U, C, s, row, pf, mk) {
  return h2('どれくらいの医院にする？') + `<div class="opt c2">${Object.keys(D.SIZES).map(k => { const z = D.SIZES[k]; return `<button data-a="set|size|${k}" aria-pressed="${s.size === k}"><b>${z.n}</b><small>${z.tsubo}坪・家賃 月${man(G.R1000(mk.tsubo * z.tsubo * (D.LOCS[s.loc].open7 ? 1.15 : 1)))}</small></button>`; }).join('')}</div>${factCard('dai3')}
${h2('内装と機械は？')}<div class="opt">${D.LEVELS.map((l, i) => { const c = G.opening(mk, { ...s, level: i }); return `<button data-a="set|level|${i}" aria-pressed="${s.level === i}"><span class="m">${man(c.dep)}</span><b>${l.n}</b><small>${l.d}</small></button>`; }).join('')}</div>
${h2('開く前の「内覧会」は？', '近所の人に、中を見てもらう日')}${seg([['', 'しない', '0円'], ['self', G.NAI.self.n, man(G.NAI.self.cost)], ['pro', G.NAI.pro.n, man(G.NAI.pro.cost)]], s.naikan || '', 'set|naikan')}${factCard('nairan_nin')}`;
}
/* 4 あなた */
const WB = { kinmu: 'oa_0', daigaku: 'ob_0', bunin: 'oc_0' };
function stWho(U, C, s) {
  const b = (l, v) => `<span class="mt">${l}<b>${Math.round(v)}</b><i style="--w:${cl(v, 0, 100)}%"></i></span>`;
  return h2('あなたは、どんな院長？') + `<div class="opt who">${Object.keys(D.WHO).map(k => { const w = D.WHO[k]; return `<button data-a="set|who|${k}" aria-pressed="${s.who === k}">${PT(WB[k])}<span class="x"><b>${w.n}</b><small>${w.d}</small><span class="mts">${b('治療の腕', w.skill)}${b('話す力', w.talk)}${b('まとめる力', w.mng * 100)}${b('ネット', w.web * 100)}</span><small class="ink">貯金 ${man(w.own)}・銀行から借りられる ${man(w.loan)}</small></span></button>`; }).join('')}</div>
${h2('医院の名前')}<div class="fr"><input type="text" id="nm" maxlength="12" value="${esc(s.name)}" placeholder="${esc(s.autoName)}" data-i="name" aria-label="医院の名前"></div><p class="le">看板に、この名前が入ります。</p>`;
}
/* 5 お金 */
export const setupCfg = s => ({ seed: s.seed, code: s.row?.[0], loc: s.loc, size: s.size, level: s.level, who: s.who, naikan: s.naikan || null, loan: s.loan ?? recLoan(s), name: s.name || s.autoName });
export const recLoan = s => { const op = G.opening(s.mk, s), w = D.WHO[s.who]; return cl(Math.ceil((op.sum + 1.5e7 - w.own) / 1e6) * 1e6, 1e6, w.loan); };
export const leftMoney = s => { const op = G.opening(s.mk, s), w = D.WHO[s.who], loan = s.loan ?? recLoan(s), left = w.own + loan - op.sum, z = D.SIZES[s.size], fix = op.rent + 52000 + z.chairs * 16500 + 136000 + (D.ROLES.da.wage + D.ROLES.rc.wage) * s.mk.wage * G.NOSOC + G.LIVE + loan * .028 / 12; return { op, w, loan, left, fix, mon: left / fix }; };
function stMoney(U, C, s) {
  const q = leftMoney(s);
  return h2('いくら借りて始める？') + `<div class="fr"><label>借りるお金</label><input type="range" min="0" max="${q.w.loan}" step="500000" value="${q.loan}" data-i="loan"><span class="v" id="loanv">${man(q.loan)}</span></div><div id="opr">${openReceipt(s, q)}</div>${factCard('kaigyo_hiyou')}${factCard('kuroji')}`;
}
export const openReceipt = (s, q) => `<table><tr><th>開院にかかるお金</th><th></th></tr>${q.op.items.map(([l, n]) => `<tr><td>${l}</td><td>${yen(n)}</td></tr>`).join('')}<tr class="t"><td>合計</td><td>${yen(q.op.sum)}</td></tr><tr><td>あなたの貯金 ＋ 借りたお金</td><td>${yen(q.w.own + q.loan)}</td></tr><tr class="t"><td>開院の日に、手元に残るお金</td><td class="${q.left < 0 ? 'r' : ''}">${yen(q.left)}</td></tr></table><p class="le">年2.8%・15年で返します。はじめの1年は利子だけ。2年目から、毎月${man(q.loan / 168)}の返済が始まります。</p>`;
export const leftBar = s => { const q = leftMoney(s); return q.left < 0 ? `<span class="r">お金が${man(-q.left)}たりません。</span><span>借りるお金をふやすか、小さくて安い医院に。</span>` : `手元に残るお金<b>${man(q.left)}</b><span>だれも来なければ <b class="${q.mon < 6 ? 'r' : ''}">${Math.max(0, Math.floor(q.mon))}か月</b> でなくなる</span>`; };
