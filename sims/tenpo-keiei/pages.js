// 画面の中身：開店のしたく（5歩）と、帳場の5つのページ
import * as D from './data.js'; import * as G from './engine.js';
import { town } from './rank.js'; import { stName, nameLine, renameBox, markWord, rivalName } from './name-ui.js'; import { has, trCard, trStrip, trMemo, mkBox } from './tr-ui.js'; import { esc, n0, yen, sgn, man, pct, last, cl, dateOf, PT, FACE, ownerFace, staffFace, CH, MCH, cashChart } from './u.js';
/* 年ごとの表の数字（万円） */
const m0 = n => (Math.round(n / 1e4) < 0 ? '−' : '') + n0(Math.abs(n) / 1e4);
const seg = (items, cur, a) => `<div class="seg">${items.map(([k, t, s, dis]) => `<button data-a="${a}|${k}" aria-pressed="${String(k) === String(cur)}"${dis ? ' disabled' : ''}>${t}${s ? `<small>${s}</small>` : ''}</button>`).join('')}</div>`;
const stp = (v, a, d, l = '') => `<span class="stp"><button data-a="${a}|${-d}" aria-label="へらす">−</button><b>${v}${l}</b><button data-a="${a}|${d}" aria-label="ふやす">＋</button></span>`;
const h2 = (t, s = '') => `<h2>${t}${s ? `<small>${s}</small>` : ''}</h2>`;

/* ───────── 開店のしたく ───────── */
const JP = [['北海道', 11, 0, 2], ['青森', 11, 2], ['秋田', 10, 3], ['岩手', 11, 3], ['山形', 10, 4], ['宮城', 11, 4], ['石川', 7, 5], ['富山', 8, 5], ['新潟', 9, 5], ['福島', 10, 5], ['福井', 7, 6], ['岐阜', 8, 6], ['長野', 9, 6], ['群馬', 10, 6], ['栃木', 11, 6], ['茨城', 12, 6], ['島根', 3, 7], ['鳥取', 4, 7], ['兵庫', 5, 7], ['京都', 6, 7], ['滋賀', 7, 7], ['愛知', 8, 7], ['山梨', 9, 7], ['埼玉', 10, 7], ['東京', 11, 7], ['千葉', 12, 7], ['山口', 2, 8], ['広島', 3, 8], ['岡山', 4, 8], ['大阪', 6, 8], ['奈良', 7, 8], ['三重', 8, 8], ['静岡', 9, 8], ['神奈川', 11, 8], ['佐賀', 0, 9], ['福岡', 1, 9], ['大分', 2, 9], ['和歌山', 7, 9], ['長崎', 0, 10], ['熊本', 1, 10], ['宮崎', 2, 10], ['愛媛', 4, 10], ['香川', 5, 10], ['鹿児島', 1, 11], ['高知', 4, 11], ['徳島', 5, 11], ['沖縄', 0, 12]];
const RC = ['#f1dcc6', '#e8b896', '#db8765', '#c5523a', '#94210f'], rc = v => v < 6500 ? 0 : v < 8000 ? 1 : v < 10000 ? 2 : v < 13000 ? 3 : 4;
export const STEPS = ['街', '場所', '大きさ', '味と自分', '名前', 'お金'];
const MITATE = ['', '◎ とても堅い', '○ 堅い', '△ ふつう', '▲ きびしい', '× かなり危ない'];
export const short = n => n.replace(/^(.+?)市(.+区)$/, '$1$2');
const day = v => v >= 1e4 ? n0(v / 1e3) / 10 : 0;
export function setupPage(U, C) {
  const s = U.set, row = s.row, pf = row && C.pref[+row[0].slice(0, 2) - 1], mk = row && G.market(row, pf, s.loc);
  const f = [stCity, stLoc, stShop, stWho, stName, stMoney][s.step]; return f(U, C, s, row, pf, mk);
}
function stCity(U, C, s, row, pf, mk) {
  const cp = s.pref, list = s.q ? C.rows.filter(r => r[1].includes(s.q) || r[2].includes(s.q)).slice(0, 14) : cp != null ? C.rows.filter(r => +r[0].slice(0, 2) - 1 === cp).sort((a, b) => b[5] - a[5]) : [], cut = s.q || s.more ? list : list.slice(0, 16);
  return h2('どこで店を開く？') + `<p class="le">日本の${n0(C.rows.length)}の市・区・町・村から選べます。人口・家賃・時給は、国の統計がもとです。</p>
<div style="margin-top:10px"><input type="search" id="q" value="${esc(s.q)}" placeholder="街の名前でさがす（例：ふなばし、長岡）" autocomplete="off" aria-label="街の名前でさがす"></div>${s.q || cp != null ? '' : `<div class="pk"><span>はじめてなら</span>${[['12204', '船橋市', 'やさしめ'], ['06201', '山形市', 'ふつう'], ['15202', '長岡市', 'むずかしい'], ['01209', '夕張市', 'ほぼ無理']].map(([c, n, t]) => `<button data-a="city|${c}" aria-pressed="${!!row && row[0] === c}">${n}<small>${t}</small></button>`).join('')}</div>`}
<div id="qr">${cityList(cut, row, list.length > cut.length ? list.length : 0)}</div>
<div class="jp" ${s.q ? 'hidden' : ''}>${JP.map(([n, x, y, w = 1]) => { const i = C.pref.findIndex(p => p[0].replace(/[都府県]$/, '') === n || p[0] === n), k = rc(C.pref[i][2]); return `<button style="grid-area:${y + 1}/${x + 1}/span ${w}/span ${w};--c:${RC[k]}" class="${k > 2 ? 'w' : ''}" data-a="pref|${i}" aria-pressed="${cp === i}" data-tip="${n}|ラーメンの外食 1世帯で年${n0(C.pref[i][2])}円">${n}</button>`; }).join('')}</div>
<div class="lg" ${s.q ? 'hidden' : ''}>外でラーメンにつかうお金　少ない${RC.map(c => `<i style="background:${c}"></i>`).join('')}多い</div>
${row ? cityCard(row, pf, mk) : ''}`;
}
export const cityList = (L, row, more) => `<div class="cl">${L.map(r => `<button data-a="city|${r[0]}" aria-pressed="${!!row && row[0] === r[0]}">${r[1]}<small>昼の人口 ${r[5] >= 1e4 ? n0(r[5] / 1e4) + '万人' : n0(r[5]) + '人'}</small></button>`).join('')}</div>${more ? `<p style="text-align:center;margin-top:8px"><button class="lk" data-a="more">のこり${more - 16}の街も見る</button></p>` : ''}`;
function cityCard(r, pf, mk) {
  const t = G.market(r, pf, 'ekimae').tsubo, per = r[10] / Math.max(1, r[5]) * 1000;
  return `<div id="cc">${h2(`${pf[0]} ${short(r[1])}`, 'この街の数字')}<div class="kv"><div>住んでいる人<b>${n0(r[3])}人</b></div><div>昼にいる人<b>${n0(r[5])}人</b></div><div>人口の増え方（5年）<b class="${r[3] < r[4] ? 'r' : ''}">${((r[3] / r[4] - 1) * 100).toFixed(1).replace('-', '−')}%</b></div><div>1人あたりの所得<b>年${n0(r[9])}万円</b></div><div>飲食店の数<b>${n0(r[10])}軒</b></div><div>1,000人あたりの飲食店<b>${per.toFixed(1)}軒</b></div><div>駅前1階の家賃（推計）<b>1坪 ${n0(t)}円</b></div><div>最低賃金（県）<b>${n0(pf[1])}円</b></div></div><p class="t1" id="t1">${town(r[0])}</p><p class="le" style="margin-top:8px">飲食店が多い街は、お客さんも多いけれど、ライバルも多い街です。</p></div>`;
}
function stLoc(U, C, s, row, pf) {
  return h2('どんな場所で？', short(row[1])) + `<p class="le">「見立て」は、ふつうにがんばった店が2年目に毎月いくら残せそうかを、このゲームの計算で試したもの。</p><div class="opt" style="margin-top:10px">${Object.keys(D.LOCS).map(k => {
    const L = D.LOCS[k], mk = G.market(row, pf, k), sz = k === 'road' ? (s.size === 's' || s.size === 'm' ? 'l' : s.size) : s.size === 'l' || s.size === 'x' ? 'm' : s.size, rent = Math.round(mk.tsubo * D.SIZES[sz].tsubo / 1000) * 1000, o = G.outlook({ who: s.who, loc: k, size: sz, level: s.level, loan: 9e6, menu: s.menu, name: 'x' }, row, pf);
    return `<button data-a="set|loc|${k}" aria-pressed="${s.loc === k}"><span class="m">${MITATE[o.star]}</span><b>${L.n}</b><small>${L.d}</small><small style="color:var(--sumi)"><span class="nw">家賃 月${man(rent)}（${D.SIZES[sz].tsubo}坪・推計）</span>　<span class="nw">${k === 'road' ? '前を通る車' : '前を通る人'} 1日 約${n0(Math.round(mk.flow / 10 ** Math.floor(Math.log10(mk.flow))) * 10 ** Math.floor(Math.log10(mk.flow)))}${k === 'road' ? '台' : '人'}</span></small></button>`; }).join('')}</div>`;
}
function stShop(U, C, s, row, pf, mk) {
  return h2('どれくらいの店にする？') + `<div class="opt c2">${Object.keys(D.SIZES).map(k => { const z = D.SIZES[k], big = s.loc !== 'road' && k === 'x'; return `<button data-a="set|size|${k}" aria-pressed="${s.size === k}"${big ? ' disabled style="opacity:.45"' : ''}><b>${z.n}</b><span class="m">${z.seats}席</span><small>${big ? '大きな道ぞいだけ' : `${z.tsubo}坪・家賃 月${man(Math.round(mk.tsubo * z.tsubo / 1000) * 1000)}`}</small></button>`; }).join('')}</div>
${h2('内装は？')}<div class="opt">${D.LEVELS.map((l, i) => { const c = G.opening(mk, { ...s, level: i }); return `<button data-a="set|level|${i}" aria-pressed="${s.level === i}"><span class="m">${man(c.dep)}</span><b>${l.n}</b><small>${l.d}</small></button>`; }).join('')}</div>`;
}
function stWho(U, C, s, row, pf) {
  return h2('なにを出す？') + `<div class="opt c2">${Object.keys(D.MENUS).map(k => { const m = D.MENUS[k], lv = m.love[pf[0]] || m.love[pf[0].replace(/[都府県]$/, '')]; return `<button data-a="set|menu|${k}" aria-pressed="${s.menu === k}"><b>${m.n}</b><span class="m">材料 ${m.cost}円</span><small>${lv ? `${pf[0]}では人気の味` : k === 'gattsuri' ? 'お腹いっぱいになる。材料代は高め' : k === 'tsuke' ? '関東で人気。材料代はやや高め' : 'どの街でも好まれる'}</small></button>`; }).join('')}</div>
${h2('あなたは？')}<div class="opt">${Object.keys(D.WHO).map(k => { const w = D.WHO[k]; return `<button data-a="set|who|${k}" aria-pressed="${s.who === k}"><span class="m">貯金 ${man(w.own)}</span><b>${w.n}</b><small>${w.d}</small><small style="color:var(--sumi)">味 ${w.taste}　接客 ${w.svc}　ネット ${Math.round(w.web * 100)}　人をまとめる力 ${Math.round(w.mng * 100)}</small></button>`; }).join('')}</div>`;
}
export const setupCfg = s => ({ seed: s.seed, code: s.row?.[0], loc: s.loc, size: s.size, level: s.level, menu: s.menu, who: s.who, loan: s.loan ?? recLoan(s), name: s.name || s.autoName, nv: 1, price: s.price ?? undefined });
export const recLoan = s => { const op = G.opening(s.mk, s), w = D.WHO[s.who]; return cl(Math.ceil((op.sum + 3.2e6 - w.own) / 5e5) * 5e5, 1e6, w.loan); };
export const leftMoney = s => { const op = G.opening(s.mk, s), w = D.WHO[s.who], loan = s.loan ?? recLoan(s), left = w.own + loan - op.sum, z = D.SIZES[s.size], fix = op.rent + 38000 + z.seats * 1900 + 26000 + 200000 + loan * .029 / 12; return { op, w, loan, left, fix, mon: left / fix }; };
function stMoney(U, C, s, row, pf, mk) {
  const q = leftMoney(s), p0 = Math.round(mk.p0 / 10) * 10, pr = s.price ?? G.startPrice(mk);
  return h2('いくら借りて始める？') + `<div class="fr"><label>借りるお金</label><input type="range" min="0" max="${q.w.loan}" step="500000" value="${q.loan}" data-i="loan"><span class="v" id="loanv">${man(q.loan)}</span></div>
<div id="opr">${openReceipt(s, q)}</div>
${h2('1杯の値段')}<div class="fr"><label>1杯の値段</label><input type="range" min="500" max="1500" step="10" value="${pr}" data-i="sprice"><span class="v" id="spv">${n0(pr)}円</span></div><p class="le">この街のラーメンは、${n0(p0 - 60)}〜${n0(p0 + 60)}円くらいがふつう。あとから変えられます。</p>`;
}
export const openReceipt = (s, q) => `<table><tr><th>開店にかかるお金</th><th></th></tr>${q.op.items.map(([l, n]) => `<tr><td>${l}</td><td>${yen(n)}</td></tr>`).join('')}<tr class="t"><td>合計</td><td>${yen(q.op.sum)}</td></tr><tr><td>あなたの貯金 ＋ 借りたお金</td><td>${yen(q.w.own + q.loan)}</td></tr><tr class="t"><td>開店の日に、手元に残るお金</td><td class="${q.left < 0 ? 'r' : ''}">${yen(q.left)}</td></tr></table>`;
export const leftBar = (s) => { const q = leftMoney(s); return q.left < 0 ? `<span class="r">お金が${man(-q.left)}たりません。</span><span>借りるお金をふやすか、小さくて安い店に。</span>` : `手元に残るお金<b>${man(q.left)}</b><span>お客さんが来なければ <b class="${q.mon < 4 ? 'r' : ''}" style="font-size:18px">${Math.max(0, Math.floor(q.mon))}か月</b> でなくなる</span>`; };

/* ───────── 帳場 ───────── */
export function header(S) {
  const l = last(S), hp = G.hpPlan(S), nt = l ? l.net + (l.oneoff || 0) : 0;
  return `<div class="ca"><small>通帳の残り</small><span class="c ${S.cash < 0 ? 'r' : ''}" id="cashv">${(S.cash < 0 ? '−' : '') + n0(Math.abs(S.cash))}<i>円</i></span></div><div><small>${l ? `先月の残り（${nt >= 0 ? '黒字' : '赤字'}）` : '1か月目'}</small><span class="d ${l && nt < 0 ? 'r' : ''}">${l ? sgn(nt) : '開店の月'}${l ? '<i>円</i>' : ''}</span></div>
<div class="sb"><div><span class="pc">あなたの</span>体力 <b class="${S.own.hp < 30 ? 'r' : ''}">${Math.round(S.own.hp)}</b> <span class="nz nw">→ <span class="pc">来月 </span>${Math.round(hp.end)}</span><span class="gauge ${S.own.hp < 30 ? 'lo' : ''}"><i style="width:${S.own.hp}%"></i><u style="left:${hp.end}%"></u></span></div><div>口コミ<br><b>${S.rev.n >= 1 ? '★' + S.rev.avg.toFixed(1) : 'まだない'}</b>${S.rev.n >= 1 ? ` ${n0(S.rev.n)}件` : ''}</div><div>常連さん<br><b>${n0(S.fans)}人</b></div></div>`;
}
export const TABS = [['now', '今月'], ['promo', '集客'], ['staff', '人'], ['shop', '店'], ['money', 'お金']];
export const page = (S, U) => ({ now: pNow, promo: pPromo, staff: pStaff, shop: pShop, money: pMoney }[U.tab])(S, U);
function visitors(l) {
  const kr = l.served / Math.max(1, l.want), rows = Object.keys(l.ch).map(k => [CH[k], l.ch[k] * kr]).filter(x => x[1] >= .5).sort((a, b) => b[1] - a[1]), mx = Math.max(l.back * kr, ...rows.map(r => r[1]), 1), b = (n, v, c = '') => `<span>${n}</span><span class="${c}"><i style="width:${v / mx * 100}%"></i></span><b>${n0(v)}人</b>`;
  return `<div class="hb">${b('常連さん・2回目以上', l.back * kr, 'b2')}${rows.map(r => b(...r)).join('')}</div>${l.lost >= 1 ? `<p class="r" style="margin-top:8px;font-weight:700">入れずに帰った人　${n0(l.lost)}人</p>` : ''}`;
}
function pNow(S, U) {
  const l = last(S), ad = G.advise(S), md = S.mods.filter(m => m.why), T = { promo: '集客', staff: '人', shop: '店', money: 'お金' };
  if (!l) return h2('はじめの1か月') + `<ol class="st3"><li><b>集客を、1つか2つ選ぶ</b><span>地図の対策と口コミのお願いは、自分でやれば0円。そのかわり、体力をつかいます。</span><button class="sub" data-a="tab|promo">集客へ</button></li><li><b>値段をたしかめる</b><span>いまは1杯 ${n0(S.pol.price)}円。この街のふつうは、${n0(Math.round(S.mk.p0 / 10) * 10)}円くらいです。</span><button class="sub" data-a="tab|shop">店へ</button></li><li><b>「今月を終える」を押す</b><span>1か月ぶんのお客さんが来て、レシートが出ます。決めたことは、変えるまで毎月つづきます。</span></li></ol>`;
  return trMemo(S) + h2('いま、気をつけること') + (ad.length ? `<ul class="adv">${ad.map(([k, t, to]) => `<li class="${k}"><span>${t}</span><button class="lk nw" data-a="tab|${to}">${T[to]}へ</button></li>`).join('')}</ul>` : '<p class="le">大きな心配ごとはありません。</p>')
    + (S.hist.length ? h2('通帳の残り', S.hist.length > 1 ? '点線は、直近3か月のペースが続いた場合' : '') + cashChart(S) : '')
    + (l ? h2('先月のお客さん', `のべ${n0(l.served)}人`) + visitors(l) : '') + (md.length ? h2('いま、起きていること') + `<ul class="adv">${md.map(m => `<li class="${m.v < 1 === (m.k !== 'churn' && m.k !== 'rival') ? 'warn' : 'good'}"><span>${m.why}</span><span class="nz nw" style="flex:none">あと${m.to - S.m > 60 ? 'ずっと' : m.to - S.m + 'か月'}</span></li>`).join('')}</ul>` : '');
}
/* 集客 */
export const msCost = (S, id, p) => { const M = D.MEAS[id]; if (!p?.mode) return 0; return M.plans ? M.plans[p.plan] : M.ad ? p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0) : p.mode === 3 ? (M.base || 0) + p.v.fee : p.mode === 1 ? (M.base || 0) + (M.selfCost || 0) : (M.base || 0) + (id === 'flyer' ? 26000 : 0); };
const yn = n => yen(n).slice(0, -1);
export const perBowl = S => { const l = last(S); if (!l) return Math.round(S.pol.price + 130 - D.MENUS[S.shop.menu].cost * D.GRADES[S.pol.grade].c - 75); const f = l.line.find(x => x[0] === 'food')?.[2] || 0; return (l.sales - f) / Math.max(1, l.served) - 40; };
const GR = [['net', 'ネットで見つけてもらう'], ['repeat', 'もう一度、来てもらう'], ['ad', 'お金を払って広告を出す'], ['off', '紙と取材']];
function pPromo(S, U) {
  const ms = S.pol.ms, c = Object.keys(ms).reduce((a, k) => a + msCost(S, k, ms[k]), 0) + (S.flags.hpMon && S.lv.hp ? S.flags.hpMon : 0) + (S.flags.lease > 0 ? 38000 : 0), h = Object.keys(ms).reduce((a, k) => a + (ms[k].mode === 1 ? D.MEAS[k].self : ms[k].mode === 3 ? 1 : 0), 0), g = perBowl(S);
  return `<div class="sum"><span>今月の集客のお金 <b>${yen(c)}</b></span><span>つかう体力 <b>${h}</b></span><span>1人来ると、手元に残るお金 <b>約${n0(Math.round(g / 10) * 10)}円</b></span></div>`
    + GR.map(([k, t]) => h2(t) + Object.keys(D.MEAS).filter(i => D.MEAS[i].g === k).map(i => meas(S, U, i, g)).join('')).join('') + mkBox(S) + h2('お客さんのスマホを、のぞいてみる', '月の終わりごとに変わります') + phone(S, U)
    + `<p style="margin-top:22px"><button class="sub" data-a="nocall">${S.pol.nocall ? '営業の電話に、また出るようにする' : '営業の電話には、もう出ない'}</button></p>`;
}
const lvOf = (S, id) => id === 'hp' ? S.lv.hp : S.lv[id];
function meas(S, U, id, g) {
  const M = D.MEAS[id], p = S.pol.ms[id], l = last(S), op = U.open === id, on = id === 'hp' ? S.lv.hp > 0 || S.flags.hpNew : p?.mode, kr = l ? l.served / Math.max(1, l.want) : 1, nn = l && MCH[id] ? MCH[id].reduce((a, k) => a + (l.ch[k] || 0), 0) * kr : 0, sp = l?.spend[id] || 0;
  const who = p?.mode !== 3 && G.eff(S, id)?.by ? 'LLMO primeで' : id === 'hp' ? (S.flags.hpNew ? '作っています' : S.lv.hp ? '公開中' : 'まだ') : !on ? 'まだ' : M.plans ? ['小', '中', '大'][p.plan] + 'プラン' : p.mode === 1 ? '自分で' : p.mode === 2 ? 'スタッフが' : p.v.tr ? '長澤' : p.v.name.replace(/株式会社|合同会社/, '');
  const lv = lvOf(S, id), res = MCH[id] && l && (on || nn >= 1) ? `先月 ${n0(nn)}人${sp && nn >= 1 ? `・1人 ${n0(sp / nn)}円` : ''}` : M.s;
  return `<div class="ms ${on ? 'on' : ''} ${op ? 'op' : ''}"><button class="h" data-a="open|${id}" aria-expanded="${op}"><span><b>${M.n}</b><small class="${sp && nn >= 1 && sp / nn > g ? 'r' : ''}">${res}</small></span><span class="who">${who}</span><span class="lv">${lv != null ? `仕上がり ${Math.round(lv)}<i style="--w:${cl(lv, 0, 100)}%"></i>` : M.ad && on ? `月${man(p.budget)}` : ''}</span><u>▶</u></button>${op ? `<div class="bd">${measBody(S, U, id, M, p, g, sp, nn)}</div>` : ''}</div>`;
}
const vkey = v => `${v.id}_${v.slot}_${v.epoch}`;
export const vCard = (S, v, M, cur, id) => { const kn = S.flags['tk' + vkey(v)] || v.asked, left = cur && v.lock > 1 ? cur.since + v.lock - S.m : 0; return `<div class="meishi ${cur ? 'now' : ''}"><div class="t"><b>${v.name}</b><span class="tn nw"><b>${yen(v.fee)}</b>${M.once ? '' : id === 'dev' ? '（1回）' : '／月'}</span></div><div class="nz">担当 ${v.person}${M.once ? `　公開まで2か月・その後 月${yen(v.mon)}` : id === 'dev' ? '' : `　${v.lock > 1 ? `契約は${v.lock}か月から` : 'いつでもやめられる'}`}${M.ad ? '　広告費は別' : ''}</div>${kn ? `<ul>${v.sg.map(s => `<li>${D.signOf(id, s)}</li>`).join('')}</ul>` : ''}<div class="f">${cur ? `<span class="nz">${ymN(S.m - cur.since)}たのんでいる。${left > 0 ? `途中でやめると ${yen(Math.round(left * v.fee * .5))} かかる（あと${left}か月）` : ''}</span>` : `${kn ? '' : `<button class="sub" data-a="talk|${vkey(v)}">会って話を聞く（体力 −1）</button>`}<button class="sub" data-a="hire3|${id}|${v.slot}">ここにたのむ</button>`}</div></div>`; };
const ymN = m => m <= 0 ? '今月から' : m >= 12 ? `${Math.floor(m / 12)}年${m % 12 ? m % 12 + 'か月' : ''}` : `${m}か月`;
function measBody(S, U, id, M, p, g, sp, nn) {
  let h = `<p>${M.d}</p>`; const need = M.need === 'hp' && !S.lv.hp, sk = G.skillOf(S, id), bs = [...S.staff].sort((a, b) => b.web - a.web)[0], cap = q => Math.round(22 + 78 * q), md = p?.mode || 0, vd = U.vend === id;
  const ef = `<dl class="ef"><dt>${id === 'hp' ? 'できるまで' : '効いてくるまで'}</dt><dd>${M.eta}</dd><dt>向いている店</dt><dd>${M.fit}</dd></dl>`;
  if (need) return h + ef + `<p class="r"><b>先にホームページがいります。</b> ${S.flags.hpNew ? 'いま作っているところです。' : ''}</p>${S.flags.hpNew ? '' : '<button class="sub" data-a="open|hp">ホームページを見る</button>'}`;
  if (id === 'hp') {
    if (S.flags.hpNew) return h + `<p><b>いま作っています。${S.flags.hpNew.m - S.m > 0 ? S.flags.hpNew.m - S.m + 'か月後に公開。' : '今月の終わりに公開。'}</b></p>`;
    if (S.lv.hp && U.redo !== 1) return h + `<p>いまの仕上がりは <b>${Math.round(S.lv.hp)}／100</b>。少しずつ古くなります。</p><button class="sub" data-a="redo">作り直す</button>`;
    h += ef + seg([[1, '自分で作る', `${yen(M.selfCost)}・体力 −${M.self}`], [3, '業者にたのむ', '18万〜80万円']], vd ? 3 : 0, 'ms|hp') + (vd ? `<div class="cards">${has(S, id) ? trCard(S, id) : ''}${[0, 1, 2].map(i => vCard(S, G.vendor(S, id, i), M, null, id)).join('')}</div>` : `<p class="le" style="margin-top:8px">自分で作った場合の仕上がりは、いまの腕前だと約${Math.round(20 + 34 * sk)}。</p>` + (has(S, id) ? trStrip(S, id) : '')); return h;
  }
  if (id === 'press' || !M.plans) {
    const it = [[0, 'やらない', '']]; if (!M.noself && M.self != null) it.push([1, '自分で', `<span class="nw">体力 −${M.self}</span>${M.selfCost ? `・<span class="nw">${man(M.selfCost)}</span>` : M.base ? `・<span class="nw">${n0(M.base)}円</span>` : M.ad ? '' : '・0円'}`]);
    if (M.staff) it.push([2, 'スタッフに', bs ? `${bs.name.split(' ')[0]}さん` : 'だれもいない', !bs]); if (M.pro || M.ad) it.push([3, '業者に', M.ad ? '手数料 月3万〜' : id === 'dev' ? '1回 12万〜' : `月${man(M.pro[0])}〜`]);
    h += seg(it, vd ? 3 : md, `ms|${id}`);
  } else h += seg([['off', 'やらない', ''], ...M.plans.map((c, i) => [i, ['小', '中', '大'][i] + 'プラン', `月${man(c)}`])], p ? p.plan : 'off', `plan|${id}`);
  if (M.ad && (md || vd)) h += `<div class="fr"><label>広告費</label><input type="range" min="${M.min}" max="300000" step="5000" value="${p?.budget || M.min}" data-i="bud|${id}"><span class="v" id="bv">月${man(p?.budget || M.min)}</span></div>`;
  if (!md && !vd) h += ef;
  if (sp && nn >= 1) h += `<p class="le">先月は、1人に来てもらうのに <b class="${sp / nn > g ? 'r' : ''}">${n0(sp / nn)}円</b>。1人が1回来て残るお金は約${n0(Math.round(g / 10) * 10)}円です。${sp / nn > g ? 'もう一度来てもらえないと、出すほど減ります。' : ''}</p>`;
  if (!M.ad && !M.plans && md < 2 && !vd && ['meo', 'review', 'seo', 'llmo', 'sns', 'line'].includes(id)) h += `<p class="le" style="margin-top:8px">自分でやると、いまの腕前（${Math.round(sk * 100)}）では仕上がり${cap(sk)}が上限。続けると少しずつ上達します。</p>`;
  if (id === 'dev') h += `<p class="le" style="margin-top:8px">いまの味 <b>${Math.round(S.own.taste)}</b>。自分だけでみがける上限は、およそ${Math.round(S.own.cap / 5) * 5}。</p>`;
  if (id === 'meo') h += nameLine(S, G.wordTable(S));
  if (has(S, id) && G.eff(S, id)?.by && !vd) return h + `<div class="cards">${trCard(S, id)}</div>`;
  if (has(S, id) && md !== 3 && !vd) h += trStrip(S, id);
  if (md === 3 && !vd) h += `<div class="cards">${p.v.tr ? trCard(S, id, p) : vCard(S, p.v, M, p, id)}</div><p style="margin-top:9px"><button class="lk" data-a="vend|${id}">ほかの業者も見る</button></p>`;
  if (vd) h += `<div class="cards">${has(S, id) && !(md === 3 && p.v.tr) ? trCard(S, id) : ''}${[0, 1, 2].map(i => G.vendor(S, id, i)).filter(v => !(md === 3 && v.name === p.v.name)).map(v => vCard(S, v, M, null, id)).join('')}</div><p class="le" style="margin-top:7px">腕のよしあしは、頼んでみるまで分かりません。話を聞くと、手がかりが3つ見つかります。4か月ごとに顔ぶれが変わります。</p>`;
  return h;
}
/* お客さんのスマホ */
const RV = ['らーめん ごろすけ', '中華そば 鐘つき堂', '麺処 ゆげまる', 'ラーメン 三丁目の角', '麺屋 ちょうちん横', '中華 ほしくず亭', 'らーめん 寸胴や', '麺処 なるとばし', 'ラーメン 湯切り番長', '中華そば 夕凪軒', '麺屋 どんぶり坂', 'らーめん 割りばし亭'];
const rivals = S => RV.map((n, i) => ({ n, r: 3.3 + G.rnd(S.seed, 'rv', i) * 1.2, c: Math.round(18 + G.rnd(S.seed, 'rc', i) ** 2 * 900), o: G.rnd(S.seed, 'ro', i) })).sort((a, b) => a.o - b.o);
function phone(S, U) {
  const T = G.wordTable(S), w = T.find(x => x.k === U.w) || T[0], md = U.ph, rv = rivals(S).map((r, i) => ({ ...r, n: rivalName(S, r.n, i) })), me = esc(G.nm(S)), star = S.rev.n >= 1 ? `★${S.rev.avg.toFixed(1)}（${n0(S.rev.n)}）` : '口コミなし', wn = esc(w.name);
  let scr = '';
  if (md === 'map') {
    const r = (...k) => G.rnd(S.seed, 'mp', ...k); let m = `<svg viewBox="0 0 244 128" width="100%" height="128" style="display:block;background:#eef0e8">`; for (let i = 0; i < 5; i++) m += `<path d="M${-10} ${r('a', i) * 128}L254 ${r('b', i) * 128}" stroke="#fff" stroke-width="${i < 2 ? 9 : 5}"/><path d="M${r('c', i) * 244} -5L${r('d', i) * 244} 133" stroke="#fff" stroke-width="${i < 1 ? 9 : 4}"/>`;
    for (let i = 0; i < Math.min(11, w.n - 1); i++) m += `<circle cx="${14 + r('x', i) * 216}" cy="${14 + r('y', i) * 96}" r="${i < 3 ? 6.5 : 4}" fill="#8b8b8b" stroke="#fff" stroke-width="1.5"/>`; m += w.map <= 20 ? `<path d="M122 78c-13-17-13-34 0-34s13 17 0 34z" fill="#c5301d" stroke="#fff" stroke-width="2"/><circle cx="122" cy="55" r="4" fill="#fff"/>` : ''; m += '</svg>';
    const mw = n => S.cfg.nv ? markWord(n, w.k === 'near' ? 'ラーメン' : w.name) : esc(n), L = []; let k = 0; for (let i = 1; i <= 3; i++) L.push(i === w.map ? [i, mw(G.nm(S)), star, 1] : [i, mw(rv[k].n), `★${rv[k].r.toFixed(1)}（${rv[k++].c}）`]);
    scr = `<div class="q">🔍 ${wn}</div>${m}${L.map(([i, n, s, x]) => `<div class="r1 ${x ? 'me' : ''}"><i>${i}</i><div><b>${n}</b><em>${s}</em></div></div>`).join('')}${w.map > 3 ? `<div class="r1 me"><i>${w.map > 99 ? '…' : w.map}</i><div><b>${mw(G.nm(S))}</b><em>${star}　指で${w.map > 20 ? '何度も' : ''}下へ送ると出てくる</em></div></div>` : ''}`;
  } else if (md === 'seo') {
    const L = ['グルメサイト｜おすすめ30選', 'グルメサイト｜人気の順', '旅の雑誌｜地元で愛される10軒', 'まとめ記事｜食べ歩きブログ', '動画｜食べくらべ', 'グルメサイト｜夜もやっている店', '街の情報サイト｜ラーメン地図'], N = Math.round(w.seo); let k = 0, o = ''; for (let i = 1; i <= 6; i++) o += i === N ? `<div class="r1 me"><i>${i}</i><div><b>${me}｜公式サイト</b><em>営業時間・メニュー・行き方</em></div></div>` : `<div class="r1"><i>${i}</i><div><b>${L[k++]}</b><em>${wn}</em></div></div>`;
    scr = `<div class="q">🔍 ${wn}</div>${o}${!N ? `<div class="r1 me"><i>–</i><div><b>${me}</b><em>ホームページがないので、出てこない</em></div></div>` : N > 6 ? `<div class="r1 me"><i>${N}</i><div><b>${me}｜公式サイト</b><em>${N > 10 ? `${Math.ceil(N / 10)}ページ目。ここまで見る人は少ない` : '下のほうに出てくる'}</em></div></div>` : ''}`;
  } else {
    const p = w.ai, why = S.pol.hours === 'late' ? '深夜まで開いていて、' : S.shop.seats >= 24 ? '席が多く、' : '', w2 = S.rev.avg >= 3.9 && S.rev.n > 20 ? '口コミの評判がよいお店です。' : `${D.MENUS[S.shop.menu].w}のお店です。`, li = [rv[4], rv[5], rv[6]].map((x, i) => `<li>${x.n}：${['むかしながらの味で人気です。', '入りやすく、1人でも行きやすいお店です。', '量が多いと評判です。'][(Math.floor(rv[4].o * 3) + i) % 3]}</li>`), mine = `<li><mark>${me}</mark>：${why}${w2}</li>`;
    scr = `<div class="ub">${w.k === 'near' ? 'この近くで、おすすめのラーメン屋は？' : `${wn}で、いい店を教えて`}</div><div class="ab">よく紹介されているお店は、こちらです。<ul style="padding-left:0">${(p >= .5 ? [mine, li[0], li[1]] : p >= .2 ? [li[0], li[1], mine] : li).join('')}</ul>${p < .2 ? `<span style="color:#94210f;font-weight:700">${me}の名前は、出てこない。</span>` : p < .5 ? '<span style="color:#777">※ 出ないときもある</span>' : ''}</div>`;
  }
  const lk = [['ホームページ', S.lv.hp < 25], ['口コミの数と点', S.rev.n < 40 || S.rev.avg < 3.8], ['AIの対策（LLMO）', S.lv.llmo < 30], ['ほかのサイトでの紹介（グルメサイト・取材）', !S.pol.ms.portal?.mode && S.fame < .15]].filter(x => x[1]).map(x => x[0]), n = S.pol.words.length;
  return `<div style="margin-top:12px">${seg([['map', '地図'], ['seo', '検索'], ['ai', 'AIに聞く']], md, 'ph')}</div><div class="ph"><div class="phone"><div>${scr}</div></div><div class="big3"><div>地図の順位<b>${w.map}番目</b><span class="nz">近くのラーメン店 ${w.n + 1}軒の中で</span></div><div>検索の順位<b>${w.seo ? w.seo + '位' : '出ない'}</b></div><div>AIで名前が出る<b>100回中 ${Math.round(w.ai * 100)}回</b>${md === 'ai' && w.ai < .5 && lk.length ? `<span class="nz">足りないもの：${lk.slice(0, 2).join('、')}</span>` : ''}</div><div class="nz" style="border:0">いまAIで店を探す人は、100人のうち約${Math.round(G.aiShare(S.m) * 100)}人（ゲームの設定。毎年ふえる）</div></div></div>
${h2('ねらう言葉', `3つまで（いま${n}つ）。地図・検索・AIの対策が、その言葉に集中します`)}<table class="wt"><tr><th>言葉</th><th>月に調べる人</th><th>地図</th><th>検索</th><th>AI</th></tr>${T.map(x => `<tr class="${x.f ? 'on' : ''}"><td><button class="ck" data-a="word|${x.k}" aria-pressed="${x.f}" aria-label="${esc(x.name)}をねらう">${x.f ? '✓' : ''}</button><button class="lk" data-a="pw|${x.k}">${esc(x.name)}</button></td><td>${n0(x.vm + x.vs + x.va)}</td><td>${x.map}位</td><td>${x.seo ? x.seo + '位' : '−'}</td><td>${pct(x.ai)}</td></tr>`).join('')}</table>`;
}
/* 人 */
const SAY = ['まかないが楽しみです', '土日も入れます', '家が近いので、急なときも来られます', '前に飲食店で3年働いていました', '人と話すのが好きです', '静かに手を動かす仕事が好きです', '写真をとるのが趣味です', 'いつか自分の店を持ちたいんです'];
const mt = (l, v) => `<span class="mt">${l} ${Math.round(v)}<i style="--w:${cl(v, 0, 100)}%"></i></span>`;
function pStaff(S, U) {
  const cp = G.capacity(S), l = last(S), hp = G.hpPlan(S), P = S.pol, w = l ? l.want : null, mx = Math.max(cp.labor, Math.min(cp.seat, cp.labor * 2.2), w || 0, 1), mw = G.wageNow(S);
  return h2('あなた') + `<div class="pr" style="border:0;padding-top:4px">${PT(ownerFace(S))}<div class="x"><div class="pl">${hp.it.map(([t, n]) => `<div><span>${t}</span><b class="tn">${n > 0 ? '＋' : '−'}${Math.abs(n)}</b></div>`).join('')}<div class="t"><span>体力　今 ${Math.round(S.own.hp)} → 来月</span><b class="${hp.end < 25 ? 'r' : ''}">${Math.round(hp.end)}</b></div></div></div></div>
<div class="fr"><label>店に立つ日</label>${stp(`週${P.od}日`, 'step|od', 1)}</div><div class="fr"><label>お金の計算</label>${seg([[0, '自分で', '体力 −5'], [1, '税理士に', '月2万2千円']], P.acct, 'pol|acct')}</div>
${h2('1か月に、何人まで出せる？')}<div class="capb"><span>席で</span><i style="--w:${Math.min(100, cp.seat / mx * 100)}%"></i><b>${n0(cp.seat)}人</b><span>人手で</span><i style="--w:${cp.labor / mx * 100}%"></i><b>${n0(cp.labor)}人</b>${w ? `<span>先月来た人</span><span class="o"><i style="--w:${w / mx * 100}%"></i></span><b>${n0(w)}人</b>` : ''}</div><p class="le" style="margin-top:7px">${w ? (w > cp.cap * .95 ? `<b class="r">${cp.by === 'labor' ? '人手' : '席'}が足りていません。</b>${cp.by === 'labor' ? 'スタッフを増やすか、券売機などで手間をへらすと、もっと出せます。' : '席か、開ける時間を増やすと、もっと入れます。'}` : w < cp.labor * .5 && S.staff.length ? '人手には、まだ余裕があります。' : 'いまの人数で、だいたい回せています。') : 'お客さんが増えて人手をこえると、入れずに帰る人が出ます。'}</p>
${h2('スタッフ', S.staff.length ? `${S.staff.length}人` : '')}${S.staff.length ? S.staff.map(s => person(S, s, mw)).join('') : '<p class="le">まだ、あなた1人です。</p>'}
${S.cand.length ? h2('応募が来ています') + S.cand.map(s => person(S, s, mw, 1)).join('') : ''}
${h2('募集')}${seg([['off', 'しない', ''], ['paper', '店先の貼り紙', '0円・来にくい'], ['site', '求人サイト', '月4万5千円'], ['agent', '人材紹介', '社員・年収の3割']], P.hire || 'off', 'pol|hire')}<div class="fr"><label>出す時給</label>${stp(`${n0(Math.max(P.offer, Math.ceil(G.minNow(S) / 10) * 10))}円`, 'step|offer', 10)}<span class="nz" style="font-size:12.5px">街の相場 約${n0(Math.round(mw / 10) * 10)}円<br>最低賃金 ${n0(G.minNow(S))}円</span></div><p class="le">募集している間、面接などで体力が2へります。応募が来るかどうかは、時給と口コミの点で変わります。</p>`;
}
function person(S, s, mw, c) {
  return `<div class="pr">${PT(staffFace(s), s.face % 2 ? 'fl' : '')}<div class="x"><b class="n">${s.name}</b>　${s.age}歳　<span class="nz">${s.type === 's' ? `社員・月給${man(s.wage)}` : `時給${n0(s.wage)}円・月${s.hrs}時間（月${man(s.wage * s.hrs)}）`}</span><br>${mt('仕事', s.skill)}${mt('ネット', s.web * 100)}${c ? '' : mt('やる気', s.mood)}${c ? `<q>${SAY[s.say]}</q>` : ''}<div class="f">${c ? `<button class="sub" data-a="take|${s.id}">来てもらう${s.fee ? `（紹介料 ${man(s.fee)}）` : ''}</button>` : `<button class="sub" data-a="raise|${s.id}|${s.type === 's' ? 10000 : 30}">${s.type === 's' ? '月給を1万円' : '時給を30円'}上げる</button><button class="sub" data-a="fire|${s.id}">やめてもらう（1か月分の手当）</button>`}</div></div></div>`;
}
/* 店 */
function pShop(S, U) {
  const P = S.pol, l = last(S), s = S.shop, H = D.HOURS, eq = ['clean', 'sign1', 'sign2', 'nobori', 'aircon', 'washer', 'ticket', 'noodle', 'renew'].filter(k => k === 'sign1' ? s.sign < 1 : k === 'sign2' ? s.sign < 2 : k === 'renew' ? s.level < 3 : k === 'clean' ? 1 : !s[k]);
  return h2('1杯の値段') + `<div class="fr"><input type="range" min="400" max="2000" step="10" value="${P.price}" data-i="price"><span class="v" id="pv">${n0(P.price)}円</span></div><p class="le">${l ? `いまの味と街なら、<b>${n0(Math.round(l.fair / 10) * 10)}円</b>くらいが「ふつう」と感じる値段。材料は1杯 約${n0(D.MENUS[s.menu].cost * D.GRADES[P.grade].c * S.food)}円。` : 'お客さんがどう感じるかは、最初の1か月が終わると分かります。'}</p>
${h2('開けている時間')}${seg(Object.keys(H).map(k => [k, H[k].n, k === 'lunch' ? '体力のへりが小さい' : k === 'late' ? '夜の人が多い街むき' : 'ふつう']), P.hours, 'pol|hours')}<div class="fr"><label>開ける日</label>${stp(`週${P.week}日`, 'step|week', 1)}<span class="nz" style="font-size:12.5px">${G.openWeek(S) < P.week ? `まかせられる人がいないので、いまは週${G.openWeek(S)}日` : ''}</span></div>
${h2('材料')}${seg(Object.keys(D.GRADES).map(k => [k, D.GRADES[k].n, k === 'std' ? '' : `材料代 ${k === 'save' ? '−20' : '＋24'}%・味 ${k === 'save' ? '−7' : '＋7'}`]), P.grade, 'pol|grade')}
${h2('味', `いま ${Math.round(S.own.taste)}／100`)}${meas(S, U, 'dev', 0)}
${renameBox(S, U)}${h2('店のようす')}<div>${mt('きれいさ', 100 - s.dirt)}${mt('内装', s.atm)}${mt('道具の新しさ', cl(100 - s.eq * .7, 0, 100))}</div>
${h2('買う・直す', `通帳の残り ${man(S.cash)}`)}${eq.map(k => { const c = G.price4(S, k); return `<div class="shopit"><div><b>${D.EQUIP[k].n}</b><br><span class="nz">${D.EQUIP[k].d}${D.EQUIP[k].hp ? ` 体力 −${D.EQUIP[k].hp}。` : ''}</span></div><button class="sub" data-a="eq|${k}"${S.cash < c ? ' disabled' : ''}>${man(c)}</button></div>`; }).join('')}`;
}
/* お金 */
function pMoney(S, U) {
  const l = last(S), t = G.taxForecast(S), lm = k => G.loanMax(S, k), prev = S.hist[S.hist.length - 2], lin = (h, k) => h?.line.find(x => x[0] === k)?.[2] || 0, ys = {}; for (const h of S.hist) { const y = Math.floor(h.m / 12); const o = ys[y] ||= { s: 0, n: 0, c: 0, v: 0 }; o.s += h.sales; o.n += h.net + h.oneoff; o.c = h.cash; o.v += h.served; }
  const L = [S.loan, ...S.loans].filter(x => x.b > 0);
  return (l ? h2('先月のお金', `${dateOf(l.m)}・円`) + `<table class="mn"><tr><th></th><th>先月</th><th class="nw">売上の<br>何％</th><th>その前の月</th></tr><tr class="t"><td>売上</td><td>${yn(l.sales)}</td><td>100</td><td>${prev ? yn(prev.sales) : '−'}</td></tr>${l.line.map(([k, n, v]) => `<tr><td>${n}</td><td>${yn(-v)}</td><td>${(v / Math.max(1, l.sales) * 100).toFixed(1)}</td><td>${prev ? yn(-lin(prev, k)) : '−'}</td></tr>`).join('')}<tr class="t"><td>店のもうけ</td><td class="${l.oper < 0 ? 'r' : ''}">${yn(l.oper)}</td><td>${(l.oper / Math.max(1, l.sales) * 100).toFixed(1).replace('-', '−')}</td><td>${prev ? yn(prev.oper) : '−'}</td></tr><tr><td>借りたお金の返済</td><td>${yn(-l.prin)}</td><td></td><td>${prev ? yn(-prev.prin) : ''}</td></tr><tr><td>あなたの生活費</td><td>${yn(-l.live)}</td><td></td><td>${prev ? yn(-prev.live) : ''}</td></tr>${l.tax ? `<tr><td>税金</td><td>${yn(-l.tax)}</td><td></td><td></td></tr>` : ''}<tr class="t"><td>今月の残り</td><td class="${l.net < 0 ? 'r' : ''}">${yn(l.net)}</td><td></td><td>${prev ? yn(prev.net) : '−'}</td></tr></table>` : `<p class="le">1か月目が終わると、ここにお金の出入りが出ます。</p>`)
    + h2('借りているお金') + (L.length ? `<table><tr><th></th><th>のこり</th><th>利子</th><th>毎月の返済</th></tr>${L.map(x => { const w = Math.max(0, x.g - (S.m - (x.t0 ?? S.m))); return `<tr><td>${x.name}</td><td class="nw">${yen(x.b)}</td><td>${(x.r * 100).toFixed(1)}%</td><td>${w ? `<span class="nw">${w}か月後から</span> ` : ''}<span class="nw">${yen(x.p / x.n)}</span></td></tr>`; }).join('')}</table>` : '<p class="le">借金はありません。</p>')
    + h2('お金を借りる') + [['family', '家族に頭を下げる', '100万円まで・利子なし・1回だけ'], ['kouko', '公庫で追加の借入', '年2.9%。最近6か月のもうけで上限が決まる'], ['biz', 'ビジネスローン', '年15%。すぐ借りられる。返すのは大変']].map(([k, n, d]) => { const m = lm(k), v = U.loan[k] == null ? m : Math.min(m, U.loan[k]); return `<div class="shopit"><div><b>${n}</b><br><span class="nz">${d}</span>${m > 1e5 ? `<br><input type="range" style="width:100%" min="100000" max="${m}" step="100000" value="${v}" data-i="brw|${k}">` : ''}</div><button class="sub" data-a="loan|${k}" id="b_${k}"${m <= 0 ? ' disabled' : ''}>${m > 0 ? man(v) + 'を借りる' : 'いまは借りられない'}</button></div>`; }).join('')
    + h2('税金の準備') + `<p class="le">毎年3月に、もうけへの税金がまとめて出ていきます。3年目からは消費税もふえます。</p><table style="margin-top:6px"><tr><td>${t.left ? `次の3月（あと${t.left}か月）` : '今月'}の見こみ</td><td><b>${t.inc + t.cons > 5000 ? `約${man(t.inc + t.cons)}` : 'ほぼ0円'}</b></td></tr>${t.cons > 0 ? `<tr><td>うち消費税</td><td>約${man(t.cons)}</td></tr>` : ''}</table>`
    + (S.hist.length ? h2('通帳の残り', '開店からいままで') + cashChart(S, { all: 1 }) + h2('年ごと', 'お金は万円') + `<table class="yt"><tr><th></th><th>売上</th><th>お客さん</th><th>残ったお金</th><th>年末の通帳</th></tr>${Object.keys(ys).map(y => `<tr><td>${+y + 1}年目</td><td>${m0(ys[y].s)}</td><td>${n0(ys[y].v)}</td><td class="${ys[y].n < 0 ? 'r' : ''}">${m0(ys[y].n)}</td><td class="${ys[y].c < 0 ? 'r' : ''}">${m0(ys[y].c)}</td></tr>`).join('')}</table>` : '');
}
