// はじまり：だれがつぐか → どの街か → どんな場所か → 宿の大きさ → 名前 → 引きつぐ通帳
import * as D from './data.js'; import * as G from './engine.js'; import { outlookG } from './advise.js'; import { ahead } from './band.js'; import { factCard } from './u2.js';
import { esc, n0, yen, man, cl, short, src, bar, owFace, sec, opt, yearBars, cashChart, prefOf, staffFace, PT, sei, dateOf } from './u.js'; import { stName } from './name-ui.js';
export { stName } from './name-ui.js';
export const STEPS = ['あるじ', '街', '場所', '大きさ', '名前', '通帳'], MITATE = ['', '◎ 立て直しやすい', '○ 立て直せそう', '△ ぎりぎり', '▲ きびしい', '× かなり危ない'];
/* 県の札をかける場所（たて・よこ） */
const JP = [['北海道', 11, 0, 2], ['青森', 11, 2], ['秋田', 10, 3], ['岩手', 11, 3], ['山形', 10, 4], ['宮城', 11, 4], ['石川', 7, 5], ['富山', 8, 5], ['新潟', 9, 5], ['福島', 10, 5], ['福井', 7, 6], ['岐阜', 8, 6], ['長野', 9, 6], ['群馬', 10, 6], ['栃木', 11, 6], ['茨城', 12, 6], ['島根', 3, 7], ['鳥取', 4, 7], ['兵庫', 5, 7], ['京都', 6, 7], ['滋賀', 7, 7], ['愛知', 8, 7], ['山梨', 9, 7], ['埼玉', 10, 7], ['東京', 11, 7], ['千葉', 12, 7], ['山口', 2, 8], ['広島', 3, 8], ['岡山', 4, 8], ['大阪', 6, 8], ['奈良', 7, 8], ['三重', 8, 8], ['静岡', 9, 8], ['神奈川', 11, 8], ['佐賀', 0, 9], ['福岡', 1, 9], ['大分', 2, 9], ['和歌山', 7, 9], ['長崎', 0, 10], ['熊本', 1, 10], ['宮崎', 2, 10], ['愛媛', 4, 10], ['香川', 5, 10], ['鹿児島', 1, 11], ['高知', 4, 11], ['徳島', 5, 11], ['沖縄', 0, 12]];
export const PICKS = [['10426', '草津町', 'はじめて向き'], ['14382', '箱根町', 'ふつう'], ['28209', '豊岡市', '雪とカニの街'], ['34207', '福山市', 'むずかしい']];
export const setupCfg = s => ({ nv: 1, seed: s.seed, code: s.row?.[0], loc: s.loc, size: s.size, who: s.who, name: s.name || s.autoName });
export const locName = (k, on) => k === 'kawa' && !on ? '川ぞいの宿場' : D.LOCS[k].n;
/* 引きつぐ宿を、1回だけ作って見せる */
let PV = { k: '', S: null, d: null }; export const preview = (s, C) => { const k = [s.row[0], s.loc, s.size, s.who, s.seed, s.name || s.autoName].join(); if (PV.k !== k) PV = { k, S: G.newGame(setupCfg(s), s.row, prefOf(C, s.row)), d: null }; return PV.S; };
export const doomed = (s, C) => { preview(s, C); if (!PV.d) { const X = JSON.parse(JSON.stringify(PV.S)); X.ev = []; for (let i = 0; i < 6 && !X.over; i++) G.step(X); PV.d = X; } return PV.d; };
export function setupPage(U, C) { const s = U.set, row = s.row, pf = row && prefOf(C, row), mk = row && G.market(row, pf, s.loc); return [stWho, stCity, stLoc, stSize, stName, stMoney][s.step](U, C, s, row, pf, mk); }

function stWho(U, C, s) {
  return sec('だれがつぐか', `<p class="le">主人が倒れて、銀行から電話が来ました。通帳のお金は、あと3か月ぶん。この宿を引きつぐのは、どの人ですか。</p>` + opt(Object.entries(D.WHO).map(([k, w]) => ({ a: `set|who|${k}`, on: s.who === k, im: owFace(k), t: w.n, d: w.d, x: `<span class="mts">${bar('もてなし', w.omo)}${bar('人をまとめる', w.mng * 100)}${bar('ネット', w.web * 100)}${bar('働く人の信頼', w.trust)}</span>` })), 'who'))
    + sec('いまの旅館', factCard('ryokan_kazu') + factCard('kado') + factCard('atotsugi'));
}
/* 街：鍵の板に、47の県の札 */
const RC = ['#e7efe6', '#b9d6d1', '#7fb5ae', '#458a85', '#1f5a59'];
function stCity(U, C, s, row, pf) {
  const cp = s.pref, list = s.q ? C.rows.filter(r => r[1].includes(s.q) || r[2].includes(s.q)).slice(0, 14) : cp != null ? C.rows.filter(r => +r[0].slice(0, 2) - 1 === cp).sort((a, b) => b[14] - a[14] || b[8] - a[8]) : [], cut = s.q || s.more ? list : list.slice(0, 16), so = C.pref.map(p => p[2]).sort((a, b) => a - b), q = [9, 19, 28, 38].map(i => so[i]), rc = v => q.filter(x => v >= x).length;
  return sec('どの街の宿か', `<p class="le">日本の1,892の市・区・町・村。宿の数も、部屋のうまり方も、国の調査の数字です。</p>
<div class="srch"><input type="search" id="q" value="${esc(s.q)}" placeholder="街の名前でさがす（例：はこね、別府）" autocomplete="off" aria-label="街の名前でさがす"></div>${s.q || cp != null ? '' : `<div class="pk"><span>おすすめ</span>${PICKS.map(([c, n, t]) => `<button data-a="city|${c}" aria-pressed="${!!row && row[0] === c}">${n}<small>${t}</small></button>`).join('')}</div>`}
<div id="qr">${cityList(cut, row, list.length > cut.length ? list.length : 0)}</div>
<div class="jp" ${s.q ? 'hidden' : ''}>${JP.map(([n, x, y, w = 1], j) => { const i = C.pref.findIndex(p => p[0].replace(/[都府県]$/, '') === n || p[0] === n), k = rc(C.pref[i][2]); return `<button style="grid-area:${y + 1}/${x + 1}/span ${w}/span ${w};--c:${RC[k]};--r:${((j * 37) % 7 - 3) * .5}deg" class="${k > 2 ? 'w' : ''}" data-a="pref|${i}" aria-pressed="${cp === i}" data-tip="${n}の旅館。1年で部屋がうまる割合|${C.pref[i][2]}％">${n}</button>`; }).join('')}</div>
<div class="lg" ${s.q ? 'hidden' : ''}>旅館の部屋がうまる割合　ひくい${RC.map(c => `<i style="background:${c}"></i>`).join('')}高い ${src('kado_ken')}</div>`) + (row ? cityCard(C, row, pf) : '');
}
export const cityList = (L, row, more) => L.length ? `<div class="cl">${L.map(r => `<button data-a="city|${r[0]}" aria-pressed="${!!row && row[0] === r[0]}"><span>${short(r[1])}</span><small>${r[8] ? `宿${n0(r[8])}軒` : '宿なし'}${r[14] ? '・温泉' : ''}</small></button>`).join('')}</div>${more ? `<p class="ctr"><button class="lk" data-a="more">のこり${more - 16}の街も見る</button></p>` : ''}` : '';
function cityCard(C, r, pf) {
  const nin = r[14] * 1000 / 150, wan = v => v >= 1e4 ? n0(v / 1e4) + '万人' : n0(v) + '人';
  return sec(short(r[1]), `<p class="cty"><b>${pf[0]} ${short(r[1])}</b>${r[14] ? '<i class="on">温泉の街</i>' : '<i>温泉ではない街</i>'}${r[20] === 2 ? '<i>雪がとても多い</i>' : r[20] ? '<i>雪が多い</i>' : ''}${r[19] ? '<i>海がある</i>' : ''}</p>
<div class="big2"><div><span>旅館とホテル</span><b>${n0(r[8])}</b>軒</div>${r[14] ? `<div><span>1年に、お湯に入った人${r[16] ? '（推計）' : ''}</span><b>${wan(nin).replace(/[万人]+$/, '')}</b>${nin >= 1e4 ? '万人' : '人'}</div>` : `<div><span>車で3時間までに住む人</span><b>${n0(r[17])}</b>万人</div>`}</div>
<h4>${pf[0]}の旅館。月ごとの、部屋がうまった割合</h4>${yearBars(pf[3].map((v, i) => ({ n: (i + 1) + '月', b: v, tip: `${pf[0]}の旅館・${i + 1}月`, v: v + '％', dim: v < pf[2] })), { h: 132, f: v => v + '%', t: '月ごとの、部屋がうまった割合' })}<p class="nt">2025年の1年では${pf[2]}％。全国の旅館は38.2％です。こい棒は、この県の1年の割合より多い月。</p>
<div class="kv"><div>住んでいる人<b>${n0(r[3])}人</b></div><div>そのうち65歳以上<b>${Math.round(r[4] * 100)}%</b></div><div>宿で働く人<b>${n0(r[11])}人</b></div><div>働く人が30人以上の宿<b>${n0(r[10])}軒</b></div><div>県に泊まる海外の人<b>${pf[5]}%</b></div><div>県の最低賃金<b>${n0(pf[1])}円</b></div></div>
<p class="nt">宿の数と働く人は2021年、お湯に入った人は、2018年度の入湯税を1人150円でわった数です。${r[14] ? '' : 'この街には入湯税の記録がないので、わかしたお湯の宿になります。「温泉」とは名乗れません。'}</p>`, '', 'cc');
}
function stLoc(U, C, s, row, pf) {
  const on = row[14] > 0;
  return sec('どんな場所か', `<p class="le">3Dの宿が、えらんだ場所に建ちます。「見立て」は、ふつうにがんばる人の3年目を、このゲームの計算で試したものです。</p>` + opt(Object.keys(D.LOCS).map(k => {
    const L = D.LOCS[k], mk = G.market(row, pf, k), no = k === 'umi' && !row[19];
    return { a: `set|loc|${k}`, on: s.loc === k, dis: no, t: locName(k, on), d: no ? 'この街は、海に面していません。' : L.d, m: no ? '' : `<i data-out="${k}">${s.out?.[k] ? MITATE[s.out[k].star] : '見立て中'}</i>`, mc: s.out?.[k] ? 's' + s.out[k].star : '', x: no ? '' : `<span class="fx"><span>この街の宿 <b>${n0(mk.nR + mk.oth)}軒</b></span><span>人の集まりやすさ <b>ふつうの${mk.sup.toFixed(1)}倍</b></span><span>海外からの人 <b>${Math.round(mk.gai * (L.like?.gai || 1) * 100)}%</b></span></span>` };
  }), 'loc') + factCard('darede'));
}
export function fillOut(s, C) { // 見立ては1つずつ、画面が止まらないように
  const row = s.row, pf = prefOf(C, row), key = [row[0], s.size, s.who].join(); if (s.outKey !== key) { s.outKey = key; s.out = {}; }
  const L = Object.keys(D.LOCS).filter(k => !s.out[k] && (k !== 'umi' || row[19])); let g = null, k = '';
  const go = () => { if (s.outKey !== key) return; const t = performance.now(); while (performance.now() - t < 9) { if (!g) { k = L.shift(); if (!k) return; g = outlookG({ ...setupCfg(s), loc: k }, row, pf); } const r = g.next(); if (!r.done) continue; s.out[k] = r.value; g = null; const e = document.querySelector(`[data-out="${k}"]`); if (e) { e.textContent = MITATE[s.out[k].star]; e.parentNode.className = 'm s' + s.out[k].star; } } setTimeout(go, 4); }; setTimeout(go, 700);
}
function stSize(U, C, s, row, pf, mk) {
  return sec('宿の大きさ', `<p class="le">どの大きさでも、通帳のお金は、あと3か月ぶんです。大きいほど、売上も、借金も、人も多くなります。</p>` + opt(Object.entries(D.SIZES).map(([k, z]) => { const X = G.newGame({ ...setupCfg(s), size: k }, row, pf); return { a: `set|size|${k}`, on: s.size === k, t: z.n, d: z.d, x: `<span class="fx"><span>去年の売上 <b>${man(X.tax.ys[0])}</b></span><span>働く人 <b>${G.heads(X)}人</b></span><span>借金 <b class="r">${man(X.loan.b)}</b></span></span>` }; }), 'c2') + factCard('chiisai_kuroji') + factCard('heya_uriage'));
}
/* 引きつぐ通帳 */
function stMoney(U, C, s, row, pf) {
  const X = preview(s, C), Z = doomed(s, C), sal = X.staff.reduce((a, p) => a + p.wage * (p.n || 1) * G.SOC, 0), z0 = Z.hist.findIndex(h => h.cash < 0), du = G.dueOf(X);
  return sec('引きつぐ通帳', `<div class="book2"><div class="big2"><div><span>通帳のお金</span><b>${man(X.cash).replace(/万円$/, '')}</b>万円</div><div><span>借金</span><b class="r">${man(X.loan.b).replace(/(億|万)円$/, '')}</b>${/億/.test(man(X.loan.b)) ? '億円' : '万円'}</div></div>
<div class="kv"><div>去年の売上<b>${man(X.tax.ys[0])}</b></div><div>元金の返済<b>月${man(G.prinOf(X.loan, 0))}</b></div><div>働く人の給料<b>月${man(sal)}</b></div><div>1人1泊2食の値段<b>${yen(X.pol.fee)}</b></div>${du ? `<div>${du.label}<b class="r">${man(-du.n)}</b></div><div>税金の、最後の日<b>${dateOf(du.m)}末</b></div>` : ''}</div></div>
<h4>だれも、何もしなかった時の通帳</h4>${cashChart(Z, { all: 1, h: 168 })}<p class="nt">${z0 < 0 ? 'すぐには0円になりません。でも、毎月へっていきます。' : `${z0 + 1}か月目に、0円を下回ります。`}${du ? 'たまった税金の、最後の日が来るからです。相談すれば、分けて払えます。' : G.ana(Z) ? 'いちばん大きな穴は、赤字ではなく「借りたお金の返済」です。' : '穴は、2つあります。宿の商売の赤字と、「借りたお金の返済」です。'}</p>`)
    + sec('いっしょに働く人', `<div class="crw">${X.staff.map(p => `<span>${PT(staffFace(p))}<b>${esc(sei(p.name))}さん</b><small>${D.ROLES[p.role].s}・${p.age}歳${p.boss ? '・板長' : ''}</small></span>`).join('')}</div>${X.staff.some(p => p.n > 1) ? `<p class="nt">大きな宿なので、1人の絵が、${X.staff[0].n}人ずつを表します。</p>` : ''}`)
    + sec('もう書いてある予約', `${ahead(X, 4)}<p class="nt">先の月の宿帳に、もう書いてある部屋の割合です。</p>${factCard('matte')}${factCard('kaesu_nen')}`);
}
