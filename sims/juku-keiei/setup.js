// 開校のしたく：あなた（どうやって前の職場をやめるか） → 街 → 場所 → 教室（広さ・内装・だれと・看板） → 名前 → お金
import * as D from './data.js'; import * as G from './engine.js'; import { outlook } from './advise.js'; import { factCard } from './u2.js';
import { esc, n0, yen, man, cl, PT, h2, short, src, bar, owFace } from './u.js';
import { row as lamps } from './lamp.js'; import { stName } from './name-ui.js';
const JP = [['北海道', 11, 0, 2], ['青森', 11, 2], ['秋田', 10, 3], ['岩手', 11, 3], ['山形', 10, 4], ['宮城', 11, 4], ['石川', 7, 5], ['富山', 8, 5], ['新潟', 9, 5], ['福島', 10, 5], ['福井', 7, 6], ['岐阜', 8, 6], ['長野', 9, 6], ['群馬', 10, 6], ['栃木', 11, 6], ['茨城', 12, 6], ['島根', 3, 7], ['鳥取', 4, 7], ['兵庫', 5, 7], ['京都', 6, 7], ['滋賀', 7, 7], ['愛知', 8, 7], ['山梨', 9, 7], ['埼玉', 10, 7], ['東京', 11, 7], ['千葉', 12, 7], ['山口', 2, 8], ['広島', 3, 8], ['岡山', 4, 8], ['大阪', 6, 8], ['奈良', 7, 8], ['三重', 8, 8], ['静岡', 9, 8], ['神奈川', 11, 8], ['佐賀', 0, 9], ['福岡', 1, 9], ['大分', 2, 9], ['和歌山', 7, 9], ['長崎', 0, 10], ['熊本', 1, 10], ['宮崎', 2, 10], ['愛媛', 4, 10], ['香川', 5, 10], ['鹿児島', 1, 11], ['高知', 4, 11], ['徳島', 5, 11], ['沖縄', 0, 12]];
const RC = ['#dde5f2', '#b2c1de', '#7c91bf', '#475d93', '#21335f'];
export const STEPS = ['あなた', '街', '場所', '教室', '名前', 'お金'];
export const MITATE = ['', '◎ 残しやすい', '○ 残せそう', '△ ぎりぎり', '▲ きびしい', '× かなり危ない'];
const nin = v => v >= 1e5 ? (Math.round(v / 1e3) / 10).toLocaleString('ja-JP') + '万人' : n0(v) + '人';
export function setupPage(U, C) { const s = U.set, row = s.row, pf = row && C.pref[+row[0].slice(0, 2) - 1], mk = row && G.market(row, pf, s.loc); return [stWho, stCity, stLoc, stShop, stName, stMoney][s.step](U, C, s, row, pf, mk); }

/* 1 あなた */
function stWho(U, C, s) {
  const k = D.BYE[s.bye].n0;
  return h2('あなたは、どんな先生？') + `<div class="opt who">${Object.keys(D.WHO).map(k => { const w = D.WHO[k]; return `<button data-a="set|who|${k}" aria-pressed="${s.who === k}">${PT(owFace(k))}<span class="x"><b>${w.n}</b><small>${w.d}</small><span class="mts">${bar('教える腕', w.skill)}${bar('話す力', w.talk)}${bar('まとめる力', w.mng * 100)}${bar('ネット', w.web * 100)}</span><small class="ink">貯金 ${man(w.own)}・借りられるお金 ${man(w.lmax)}まで</small></span></button>`; }).join('')}</div>
${h2('前の職場を、どうやってやめた？', '生徒は、ついて来てくれる？')}<div class="bye"><p class="lr">${lamps(k, '', 8)}</p><p>開校の日に、教室にいる生徒は <em>${k ? k + '人' : '0人'}</em>${k ? 'です。' : 'です。電話が鳴るのを待つところから始まります。'}</p></div><div class="opt">${Object.keys(D.BYE).map(b => { const B = D.BYE[b]; return `<button data-a="set|bye|${b}" aria-pressed="${s.bye === b}"><span class="m">${B.n0 ? B.n0 + '人' : '0人から'}</span><b>${B.n}</b><small>${B.d}</small></button>`; }).join('')}</div>${factCard('juku_kazu')}${factCard('nannin_juku')}`;
}
/* 2 街 */
let AV = null; const all = C => AV ||= (() => { let j = 0, k = 0; for (const r of C.rows) { j += r[12]; k += kidsOf(r); } return k / j; })();
const kidsOf = r => [21, 22, 23, 24, 25, 26, 27, 28, 29].reduce((a, i) => a + r[i], 0) + r[20] * .6;
function stCity(U, C, s, row, pf) {
  const P = C.pref.map(p => p[13]), cp = s.pref, list = s.q ? C.rows.filter(r => r[1].includes(s.q) || r[2].includes(s.q)).slice(0, 14) : cp != null ? C.rows.filter(r => +r[0].slice(0, 2) - 1 === cp).sort((a, b) => b[12] - a[12]) : [], cut = s.q || s.more ? list : list.slice(0, 16), so = [...P].sort((a, b) => b - a), q = [8, 18, 29, 38].map(i => so[i]), rc = v => q.filter(x => v <= x).length;
  return h2('どの街で開く？') + `<p class="le">日本の1,892の市・区・町・村。塾の数も、子どもの数も、国の調査の数字です。</p>
<div class="srch"><input type="search" id="q" value="${esc(s.q)}" placeholder="街の名前でさがす（例：ふなばし、長岡）" autocomplete="off" aria-label="街の名前でさがす"></div>${s.q || cp != null ? '' : `<div class="pk"><span>はじめてなら</span>${[['15202', '長岡市', 'やさしめ'], ['12204', '船橋市', 'ふつう'], ['13113', '渋谷区', 'むずかしい'], ['39201', '高知市', '生き残れたら本物']].map(([c, n, t]) => `<button data-a="city|${c}" aria-pressed="${!!row && row[0] === c}">${n}<small>${t}</small></button>`).join('')}</div>`}
<div id="qr">${cityList(cut, row, list.length > cut.length ? list.length : 0)}</div>
<div class="jp" ${s.q ? 'hidden' : ''}>${JP.map(([n, x, y, w = 1]) => { const i = C.pref.findIndex(p => p[0].replace(/[都府県]$/, '') === n || p[0] === n), k = rc(P[i]); return `<button style="grid-area:${y + 1}/${x + 1}/span ${w}/span ${w};--c:${RC[k]}" class="${k > 2 ? 'w' : ''}" data-a="pref|${i}" aria-pressed="${cp === i}" data-tip="${n}　10年後の中学生の年ごろの子|いまの${Math.round(P[i])}％">${n}</button>`; }).join('')}</div>
<div class="lg" ${s.q ? 'hidden' : ''}>10年後の、10〜14歳の子　多くのこる${RC.map(c => `<i style="background:${c}"></i>`).join('')}大きくへる ${src('kodomo10')}</div>
${row ? cityCard(C, row, pf) : ''}`;
}
export const cityList = (L, row, more) => `<div class="cl">${L.map(r => `<button data-a="city|${r[0]}" aria-pressed="${!!row && row[0] === r[0]}"><span>${short(r[1])}</span><small>${r[12] ? `塾 ${n0(r[12])}` : '塾 なし'}</small></button>`).join('')}</div>${more ? `<p class="ctr"><button class="lk" data-a="more">のこり${more - 16}の街も見る</button></p>` : ''}`;
/* 10年分の中学生の人数。いま生まれている子が、そのまま大きくなるとした数 */
export function decade(mk, o = {}) {
  const V = Array.from({ length: 10 }, (_, y) => (mk.C[Math.min(18, 12 - y)] + mk.C[Math.min(18, 13 - y)] + mk.C[Math.min(18, 14 - y)]) / (o.near ? 1 : mk.sh)), mx = Math.max(...V, 1);
  return { V, h: `<div class="dcd">${V.map((v, y) => `<div class="${o.y === y ? 'on' : ''}" data-tip="${2027 + y}年の中学生${o.near ? '（通える範囲）' : ''}|${n0(v)}人"><i style="--h:${Math.max(4, v / mx * 100).toFixed(1)}%"></i><b>${y === 0 || y === 9 || y === o.y ? n0(v) : ''}</b><small>${y % 3 ? '' : 2027 + y + '年'}</small></div>`).join('')}</div>` };
}
function cityCard(C, r, pf) {
  const na = all(C), kd = kidsOf(r), pp = r[12] ? kd / r[12] : 0, mx = Math.max(pp, na), M = G.market(r, pf, 'ekimae'), d = decade(M), ch = d.V[9] / Math.max(1, d.V[0]), pri = r[29] ? Math.max(0, 1 - r[30] / r[29]) : 0;
  return `<div id="cc">${h2(`${pf[0]} ${short(r[1])}`, 'この街の数字')}
${r[12] ? `<div class="ppl"><div class="bg"><span>学習塾は</span><b>${n0(r[12])}<i>か所</i></b>${r[33] ? `<small>中学校は ${r[33]}校</small>` : ''}</div>
<div class="vs"><span>1か所の塾のまわりの子</span><i style="--w:${pp / mx * 100}%" class="${pp < na ? 'lo' : ''}"></i><b>${n0(pp)}人</b><span>全国の平均</span><i style="--w:${na / mx * 100}%" class="nn"></i><b>${n0(na)}人</b></div><p class="le">${pp < na * .55 ? '塾がとても多い街です。1人の子を、たくさんの塾が取り合います。' : pp < na * .9 ? '塾が多めの街です。取り合いになります。' : pp < na * 1.3 ? '全国の平均に近い街です。' : '塾が少なめの街です。子どもは来ますが、先生になる大学生は、見つかりにくいことがあります。'}</p></div>` : '<p class="le">塾が1つもない街です。子どもは少ないけれど、ライバルもいません。</p>'}
<p class="dh">この街の中学生は、これから何人？</p>${d.h}<p class="le">${ch < .7 ? `10年目の中学生は、いまの<b class="r">約${Math.round(ch * 100)}％</b>。` : ch < .95 ? `10年目の中学生は、いまの約${Math.round(ch * 100)}％。` : '子どもが、あまりへらない街です。'}10年後の中学生は、もう全員、生まれています。${src('umareta', 'どうしてわかる？')}</p>
<div class="kv"><div>住んでいる人<b>${n0(r[3])}人</b></div><div>小学校・高校<b>${r[32]}校・${r[34]}校</b></div><div>大学生<b>${n0(r[35])}人</b><small class="nz">この街に住む人</small></div><div>公立でない中学に通う子<b>${Math.round(pri * 100)}%</b></div><div>中学生の月謝<b>${r[14] ? n0(r[14]) + '円' : '−'}</b><small class="nz">${r[14] ? (r[16] ? '県庁のある街の値' : 'この街の値') : ''}</small></div><div>塾に行く中3<b>${Math.round(pf[6])}%</b><small class="nz">都道府県の値</small></div><div>駅前の家賃（推計）<b>1坪 ${n0(M.tsubo)}円</b></div><div>先生の時給（見こみ）<b>${n0(M.hw)}円</b></div></div></div>`;
}
/* 3 場所 */
export const outCfg = (s, loc) => ({ code: s.row[0], loc, size: loc === 'home' ? 'one' : s.size, level: s.level, who: s.who, bye: s.bye, kan: s.kan, mate: loc === 'home' ? 'none' : s.mate });
const ages = L => [[L.e, '小学生'], [L.j, '中学生'], [L.h, '高校生']].filter(x => x[0] >= 1.2).map(x => x[1]);
function stLoc(U, C, s, row, pf) {
  return h2('どんな場所で？', short(row[1])) + `<p class="le">3Dの街に、まわりの塾を並べました。「見立て」は、ふつうにがんばる人が3年目に毎月いくら残せそうかを、このゲームの計算で試したものです。</p><div class="opt loc">${Object.keys(D.LOCS).map(k => {
    const L = D.LOCS[k], mk = G.market(row, pf, k), rent = G.R1000(mk.tsubo * D.SIZES[s.size].tsubo), kd = [0, 1, 2, 3, 4, 5, 6, 7, 8].reduce((a, g) => a + G.kidsAt(mk, 0, g), 0), a = ages(L);
    return `<button data-a="set|loc|${k}" aria-pressed="${s.loc === k}"><span class="m" data-out="${k}">${s.out?.[k] ? MITATE[s.out[k].star] : '見立て中'}</span><b>${L.n}</b><small>${L.d}</small><span class="fx"><span>家賃 <b>${L.solo ? '0円' : '月' + man(rent)}</b></span><span>通える子（小4〜高3） <b>${nin(Math.round(kd / 10) * 10)}</b></span><span>まわりの塾 <b>${n0(mk.nR + mk.oth)}</b></span>${a.length ? `<span>来やすい <b>${a.join('・')}</b></span>` : ''}${L.buy ? `<span>ゆずり受け <b>${man(L.buy)}</b></span>` : ''}</span></button>`; }).join('')}</div>${factCard('chikai')}`;
}
export function fillOut(s, C, done) { // 見立ては1つずつ、画面が止まらないように
  const row = s.row, pf = C.pref[+row[0].slice(0, 2) - 1], key = [row[0], s.size, s.level, s.who, s.bye, s.mate, s.kan].join(); if (s.outKey !== key) { s.outKey = key; s.out = {}; }
  const L = Object.keys(D.LOCS).filter(k => !s.out[k]), go = () => { const k = L.shift(); if (!k || s.outKey !== key) return done?.(); s.out[k] = outlook(outCfg(s, k), row, pf); const e = document.querySelector(`[data-out="${k}"]`); if (e) { e.textContent = MITATE[s.out[k].star]; e.className = 'm s' + s.out[k].star; } setTimeout(go, 12); }; setTimeout(go, 60);
}
/* 4 教室 */
const uniCost = mk => G.R1000(mk.hw * 6 * 1.5 * 4.3), seiCost = mk => G.R1000(G.seiPay(8) * (1 + .7 * (mk.wage - 1)) * G.NOSOC);
function stShop(U, C, s, row, pf, mk) {
  const solo = D.LOCS[s.loc].solo;
  return h2('どれくらいの教室にする？') + (solo ? '<p class="le">自宅の1室なので、机は8台。1人ずつ、玄関で「こんばんは」と迎えます。</p>' : `<div class="opt c2">${Object.keys(D.SIZES).map(k => { const z = D.SIZES[k]; return `<button data-a="set|size|${k}" aria-pressed="${s.size === k}"><b>${z.n}</b><small>生徒 約${z.desk * 4}人まで<br><span class="nw">${z.tsubo}坪・家賃 月${man(G.R1000(mk.tsubo * z.tsubo))}</span></small></button>`; }).join('')}</div>`) + `
${h2('内装は？')}<div class="opt">${D.LEVELS.map((l, i) => { const c = G.opening(mk, { ...s, size: solo ? 'one' : s.size, level: i }); return `<button data-a="set|level|${i}" aria-pressed="${s.level === i}"><span class="m">${man(c.dep)}</span><b>${l.n}</b><small>${l.d}</small></button>`; }).join('')}</div>
${solo ? '' : h2('だれと始める？') + `<div class="opt">${Object.keys(G.MATE).map(k => { const w = G.MATE[k], c = k === 'none' ? 0 : k === 'uni' ? uniCost(mk) : seiCost(mk); return `<button data-a="set|mate|${k}" aria-pressed="${s.mate === k}"><span class="m">${c ? '月' + man(c) : '0円'}</span><b>${w.n}</b><small>${w.d}</small></button>`; }).join('')}</div>`}
${h2('看板は、どうする？')}<div class="opt">${Object.keys(D.KANBAN).map(k => { const K = D.KANBAN[k]; return `<button data-a="set|kan|${k}" aria-pressed="${s.kan === k}"><span class="m">${K.fee ? man(K.fee) : '0円'}</span><b>${K.n}</b><small>${K.d}</small></button>`; }).join('')}</div>${factCard('fc_wari')}`;
}
/* 5 名前は name-ui.js。6 お金 */
export const setupCfg = s => { const solo = D.LOCS[s.loc].solo; return { nv: 1, seed: s.seed, code: s.row?.[0], loc: s.loc, size: solo ? 'one' : s.size, level: s.level, who: s.who, bye: s.bye, mate: solo ? 'none' : s.mate, kan: s.kan, loan: s.loan ?? recLoan(s), name: s.kan === 'fc' ? fcName(s.mk) : s.name || s.autoName }; };
export const fcName = mk => `${D.KANBAN.fc.name} ${mk.short}校`;
const cfg0 = s => ({ ...s, size: D.LOCS[s.loc].solo ? 'one' : s.size });
export const recLoan = s => { const op = G.opening(s.mk, cfg0(s)), w = D.WHO[s.who], sei = s.mate === 'sei' && !D.LOCS[s.loc].solo; return cl(Math.ceil((op.sum + (sei ? 5.5e6 : 3.5e6) - w.own) / 5e5) * 5e5, 5e5, w.lmax); };
export const leftMoney = s => { const o = cfg0(s), op = G.opening(s.mk, o), w = D.WHO[s.who], loan = s.loan ?? recLoan(s), left = w.own + loan - op.sum, z = D.SIZES[o.size], sal = o.mate !== 'sei' || D.LOCS[s.loc].solo ? 0 : seiCost(s.mk), fix = op.rent + 15000 + z.desk * 1500 + 30000 + 20000 + sal + G.LIVE + loan * .028 / 12; return { op, w, loan, left, fix, mon: left / fix }; };
function stMoney(U, C, s) {
  const q = leftMoney(s);
  return h2('いくら借りて始める？') + `<div class="fr"><label>借りるお金</label><input type="range" min="0" max="${q.w.lmax}" step="500000" value="${q.loan}" data-i="loan" aria-label="借りるお金"><span class="v" id="loanv">${man(q.loan)}</span></div><div id="opr">${openReceipt(s, q)}</div>${factCard('kaigyou_hi')}${factCard('nokoru')}`;
}
export const openReceipt = (s, q) => `<table><tr><th>開校にかかるお金</th><th></th></tr>${q.op.items.map(([l, n]) => `<tr><td>${l}</td><td>${yen(n)}</td></tr>`).join('')}<tr class="t"><td>合計</td><td>${yen(q.op.sum)}</td></tr><tr><td>あなたの貯金 ＋ 借りたお金</td><td>${yen(q.w.own + q.loan)}</td></tr><tr class="t"><td>開校の日に、手元に残るお金</td><td class="${q.left < 0 ? 'r' : ''}">${yen(q.left)}</td></tr></table><p class="le">年2.8%・7年で返します。はじめの半年は利子だけ。7か月目から、毎月${man(q.loan / 84)}の返済が始まります。</p>`;
export const leftBar = s => { const q = leftMoney(s); return q.left < 0 ? `<span class="r">お金が${man(-q.left)}たりません。</span><span>借りるお金をふやすか、小さくて安い教室に。</span>` : `手元に残るお金<b>${man(q.left)}</b><span>だれも来なければ <b class="${q.mon < 5 ? 'r' : ''}">${Math.max(0, Math.floor(q.mon))}か月</b> でなくなる</span>`; };
