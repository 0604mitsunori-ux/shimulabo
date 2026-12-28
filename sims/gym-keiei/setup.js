// 引きつぐ支度：だれが → どの街で → どんな店を → 何をのこして → 名前は
import * as D from './data.js'; import * as G from './engine.js'; import { outlookG } from './advise.js'; import { plates, PC } from './lines.js'; import { factCard } from './u2.js';
import { $, wj, esc, n0, man, yen, cl, short, sec, h3, owFace, PT, led, ledN, ledYen, prefOf, cashChart, stM } from './u.js'; import { stName, strength } from './name-ui.js';
export { stName } from './name-ui.js';
export const STEPS = ['だれが', '街', 'どんな店', 'のこす物', '店の名前'], MITATE = ['', '◎ 立て直しやすい', '○ 立て直せそう', '△ ぎりぎり', '▲ きびしい', '× とても危ない'];
export const setupCfg = s => ({ nv: 1, seed: s.seed, code: s.row?.[0], loc: s.loc, size: s.size, who: s.who, name: s.name || s.autoName, keep: s.keep.length === 2 ? s.keep : [...s.keep, ...['meibo', 'sensei', 'machine'].filter(k => !s.keep.includes(k))].slice(0, 2) });
const sp = (...L) => L.map(t => `<span>${t}</span>`).join(''), tick = '<i class="tk" aria-hidden="true">✓</i>', wan = n => n >= 1e8 ? (n / 1e8).toFixed(2) + '億' : n >= 1e5 ? n0(n / 1e4) + '万' : n >= 1e4 ? (n / 1e4).toFixed(1) + '万' : n0(n);

/* ── 引きつぐ店を1回だけ作って、おぼえておく（計算は、ゲームの本番と同じ物） */
const PV = new Map(); export const preview = (s, C, o = {}) => {
  const c = { ...setupCfg(s), ...o }, k = [c.code, c.loc, c.size, c.who, c.seed, [...c.keep].sort()].join(); if (!PV.has(k)) { if (PV.size > 60) PV.clear(); PV.set(k, { S: G.newGame(c, s.row, prefOf(C, s.row)) }); } return PV.get(k);
}, has = (s, o = {}) => { const c = { ...setupCfg(s), ...o }; return PV.has([c.code, c.loc, c.size, c.who, c.seed, [...c.keep].sort()].join()); };
/* 何もしないで過ごしたら：はじめのひと月と、通帳が0円を下回る月 */
const doom = p => { if (!p.X) { const X = JSON.parse(JSON.stringify(p.S)); X.ev = []; for (let i = 0; i < 6 && X.cash >= 0 && !X.over; i++) { G.step(X); X.ev = []; } p.X = X; p.dead = X.cash < 0 ? X.hist.length : 0; } return p; };
const sum0 = S => { const c = G.count(S); return { ...c, rent: G.rentOf(S), debt: G.loanSum(S), cash: S.cash0, mach: S.gym.mach, sen: S.staff.filter(x => x.role === 'sen').length, uke: S.staff.filter(x => x.role === 'uke').length, lease: S.leases.reduce((a, l) => a + l.fee, 0) }; };

export function setupPage(U, C) { const s = U.set, row = s.row, pf = row && prefOf(C, row), mk = row && G.market(row, pf, s.loc); return [stWho, stCity, stShop, stKeep, stName][s.step](U, C, s, row, pf, mk); }

/* ── 1 だれが ── */
const pm = v => { const p = Math.round((v - 1) * 100); return p ? `${p > 0 ? '＋' : '−'}${Math.abs(p)}%` : 'ふつう'; };
const WHY = {
  ten: ['会員さんも先生も、もう顔なじみ。', 'ネットのことは、だれかに聞きながら。'],
  sen: ['あなたが教えると、つづく人がふえます。', 'お金と人のことは、ゆっくりおぼえます。'],
  kai: ['ネットに強くて、貯金も多め。', '教えるのは、先生にまかせたほうが安心。'],
};
const rack = (t, v) => `<div class="pwr"><dt>${t}</dt><dd><i style="--v:${Math.round(cl(v, 0, 100) / 10)}" aria-hidden="true"></i><b>${Math.round(v)}</b></dd></div>`;
function stWho(U, C, s) {
  return sec('だれが、引きつぎますか', `<p class="le">${sp('チェーンの会社が、', '街のジムから手を引きました。')}<br>${sp('会員のいる店を、', '引きつぐのは、', 'この3人のうちの1人です。')}</p>
<div class="whl">${Object.entries(D.WHO).map(([k, w]) => `<button data-a="set|who|${k}" aria-pressed="${s.who === k}">${PT(owFace(k), 'big')}<span class="tx"><b>${w.n}</b><small>${w.d}</small></span>${s.who === k ? tick : ''}
<dl class="pws">${rack('教える力', w.sid)}${rack('人をまとめる力', w.mng * 100)}${rack('ネットの腕', w.web * 100)}${rack('働く人の信らい', w.trust)}${rack('体力', w.hp)}<div class="pwr mny"><dt>通帳のお金</dt><dd>${pm(w.cash)}</dd><dt>借金</dt><dd>${pm(w.debt)}</dd></div></dl>
<span class="yow"><em class="p">${WHY[k][0]}</em><em class="m">${WHY[k][1]}</em></span></button>`).join('')}</div><p class="nt">${sp('数字は、100点まんてん。', 'あとから、勉強して', 'ふやせる物もあります。', '通帳と借金の＋と−は、', '店長だった人とくらべた数です。')}</p>`);
}

/* ── 2 街 ── */
const AREA = [['北海道・東北', 0, 7], ['関東', 7, 14], ['中部', 14, 23], ['近畿', 23, 30], ['中国・四国', 30, 39], ['九州・沖縄', 39, 47]], TRC = ['#dfe8f3', '#b3c8e4', '#7d9ecb', '#4a71ab', '#1f3f72'], trc = v => v < 10 ? 0 : v < 11 ? 1 : v < 12 ? 2 : v < 13 ? 3 : 4;
export const PICKS = [['12204', 'はじめて向き'], ['01101', '昼に人がふえる'], ['34207', 'ふつう'], ['20321', '小さな町'], ['28209', '雪の街・むずかしい'], ['13101', 'ジムだらけ']];
/* 0〜14歳の割合：画面の「出どころ」に書いてある、住民基本台帳の人数から */
const kidR = r => r[4] / r[3];
let NA = null; const nat = C => NA || (NA = C.rows.reduce((a, r) => { a.p += r[3]; a.g += r[12]; a.o += r[3] * r[5]; a.k += r[3] * kidR(r); return a; }, { p: 0, g: 0, o: 0, k: 0 }));
const jpos = r => r[12] ? r[3] / r[12] : 0;
function stCity(U, C, s, row, pf) {
  const cp = s.pref, find = s.q ? C.rows.filter(r => r[1].includes(s.q) || r[2].includes(s.q)).sort((a, b) => b[3] - a[3]).slice(0, 14) : [], L = cp == null ? [] : C.rows.filter(r => +r[0].slice(0, 2) - 1 === cp).sort((a, b) => b[3] - a[3]), cut = s.more ? L : L.slice(0, 15), hid = s.q ? ' hidden' : '', P = PICKS.map(([c, t]) => [C.rows.find(r => r[0] === c), t]).filter(x => x[0]);
  return (row ? cityCard(C, row, pf) : '') + sec(row ? 'ほかの街にする' : 'どの街の店ですか', `<p class="le">${sp('日本の1,892の、', '市・区・町・村から。', '人口もジムの数も、', '国の調査の数字です。')}</p>
<label class="srch"><span class="vh">街の名前でさがす</span><input type="search" id="q" value="${esc(s.q)}" placeholder="街の名前でさがす（例：ふなばし）" autocomplete="off" enterkeyhint="search"></label><div id="qr">${s.q ? find.length ? cityList(find, row, 0, C) : '<p class="nt">見つかりません。ひらがなでも、さがせます。</p>' : ''}</div>
<div class="pk"${hid}>${h3('まよったら')}<div class="pks">${P.map(([r, t]) => `<button data-a="city|${r[0]}" aria-pressed="${row === r}"><b>${short(r[1])}</b><small>${t}</small></button>`).join('')}</div></div>
<div class="jp"${hid}>${h3('県からさがす', '数字は、運動する人の割合（%）')}${AREA.map(([t, a, b]) => `<div class="ar"><span>${t.replace('・', '・<wbr>')}</span><div>${C.pref.slice(a, b).map((p, j) => { const i = a + j, k = trc(p[2]); return `<button data-a="pref|${i}" aria-pressed="${cp === i}" class="t${k}" style="--c:${TRC[k]}" data-tip="${p[0]}：この1年にトレーニングをした人|${p[2].toFixed(1)}%">${p[0]}<small>${p[2].toFixed(1)}</small></button>`; }).join('')}</div></div>`).join('')}</div>
<p class="lg ramp"${hid}><span>${sp('この1年に、器具を使った運動', '（筋トレなど）をした人。', '10歳からの人の中で。')}</span>${['10%より下', '10', '11', '12', '13%から上'].map((t, i) => `<em><i style="background:${TRC[i]}"></i>${t}</em>`).join('')}</p>
${cp == null ? '' : `<div class="pk pcl"${hid}>${h3(`${C.pref[cp][0]}の街`, `人口の多い順。${n0(L.length)}か所`)}${cityList(cut, row, L.length > cut.length ? L.length - cut.length : 0, C)}</div>`}`, 'ctp') + (row ? factCard('sanka') : '');
}
export const cityList = (L, row, more, C) => L.length ? `<div class="cl">${L.map(r => `<button data-a="city|${r[0]}" aria-pressed="${!!row && row[0] === r[0]}"><b>${esc(short(r[1]))}</b><small>${C && L.some(x => x[0].slice(0, 2) !== L[0][0].slice(0, 2)) ? prefOf(C, r)[0] + '・' : ''}ジム${n0(r[12])}・${wan(r[3])}人</small></button>`).join('')}</div>${more ? `<p class="mr"><button class="sub" data-a="more">のこり${n0(more)}の街も見る</button></p>` : ''}` : '';
/* 街の「くせ」：数字のとおりに、短い文で */
function habits(C, r, pf) {
  const N = nat(C), all = N.p / N.g, j = jpos(r), L = [], x = t => L.push(t), q = j / all;
  if (!r[12]) x(['ジムのない街', sp('2021年の調査では、', 'ジムは0か所でした。', '通ったことのない人ばかりです。')]); else if (q >= 1.3) x(['ジムの少ない街', sp(`1つのジムに、全国の${q.toFixed(1)}倍の人。`, 'まだ、すきまがあります。')]); else if (q <= .72) x(['ジムの多い街', sp(`1つのジムあたりの人は、`, `全国の${Math.round(q * 100)}%。`, 'お客さんの取りあいです。')]);
  if (r[7] >= 1.2) x(['昼に、人がふえる街', sp(`昼は、住む人の${r[7] >= 2 ? r[7].toFixed(1) + '倍' : Math.round(r[7] * 100) + '%'}に。`, '会社帰りの人が、ねらえます。')]); else if (r[7] <= .88) x(['夜に、人がもどる街', sp(`昼は、${Math.round((1 - r[7]) * 100)}%の人が、よその街へ。`, 'こむのは、夜です。')]);
  if (r[5] >= .36) x(['年配の人が多い街', sp(`65歳からの人が、${Math.round(r[5] * 100)}%。`, '朝と昼の時間が、大事です。')]); if (kidR(r) >= .138) x(['子どもの多い街', sp(`14歳までの子が、${Math.round(kidR(r) * 100)}%。`, '体操教室という手も、あります。')]);
  if (r[19]) x([r[19] === 2 ? '雪が、とても多い街' : '雪の多い街', sp('ゲームでは、', `電気と水のお金が、${r[19] === 2 ? 16 : 8}%高くなります。`)]);
  if (L.length < 2) L.push(pf[2] >= 13 ? ['運動する人の多い県', sp(`県の${pf[2].toFixed(1)}%が、`, 'この1年に、筋トレなどをしました。')] : pf[2] < 11 ? ['まだ、運動する人の少ない県', sp(`筋トレなどをした人は、県の${pf[2].toFixed(1)}%。`, 'はじめての人が、多い所です。')] : ['ふつうの街', sp('とびぬけた所は、ありません。', '店のくふうが、そのまま出ます。')]);
  return L.slice(0, 3);
}
const two = (t, a, b, un, no) => { const hi = Math.max(a[1], b[1], 1e-9); return `<div class="tw"><h4>${t}</h4>${[a, b].map(([n, v], i) => `<div data-tip="${n}|${v ? n0(v) + un : no}"><span>${n}</span><i class="${i ? 'o' : ''}" style="--w:${cl(v / hi * 100, 0, 100)}%"></i><b>${v ? `${n0(v)}<small>${un}</small>` : no}</b></div>`).join('')}</div>`; };
const ages = (n, k, o) => { const A = [['0〜14歳', k, 'a'], ['15〜64歳', 1 - k - o, 'b'], ['65歳から', o, 'c']]; return `<div class="ag"><span>${n}</span><div role="img" aria-label="${n}：${A.map(x => `${x[0]} ${Math.round(x[1] * 100)}%`).join('、')}">${A.map(([t, v, c]) => `<i class="${c}" style="flex:${v}" data-tip="${n}の${t}|${(v * 100).toFixed(1)}%">${v > .08 ? Math.round(v * 100) + '%' : ''}</i>`).join('')}</div></div>`; };
function cityCard(C, r, pf) {
  const N = nat(C), all = N.p / N.g, j = jpos(r);
  return `<section class="sc cc"><p class="cty"><small>${pf[0]}${/^(東京)$/.test(pf[0]) ? '都' : /^(大阪|京都)$/.test(pf[0]) ? '府' : pf[0] === '北海道' ? '' : '県'}</small><b>${esc(short(r[1]))}</b><i>${esc(r[2])}</i></p>
<dl class="big4"><div><dt>住んでいる人</dt><dd>${wan(r[3])}<small>人</small></dd></div><div><dt>街のジム</dt><dd>${n0(r[12])}<small>か所</small></dd></div><div><dt>昼の人（夜を100として）</dt><dd>${r[7] >= 10 ? n0(r[7] * 100) : Math.round(r[7] * 100)}</dd></div><div><dt>運動する人（県）</dt><dd>${pf[2].toFixed(1)}<small>%</small></dd></div></dl>
<ul class="kse">${habits(C, r, pf).map(([t, d]) => `<li><b>${t}</b><span>${d}</span></li>`).join('')}</ul>
${two('1つのジムあたりの、住んでいる人', [short(r[1]), j], ['全国', all], '人', 'ジムなし')}
<div class="tw"><h4>年れいの割合</h4>${ages(short(r[1]), kidR(r), r[5])}${ages('全国', N.k / N.p, N.o / N.p)}<p class="lg agl"><i class="a"></i>0〜14歳<i class="b"></i>15〜64歳<i class="c"></i>65歳から</p></div>
<p class="nt">ジムの数は、2021年の調査（先生1人の店も入る）。${r[16] ? `2024年の調査では、人をやとっているジムが${n0(r[16])}か所。` : ''}ゲームは2027年に始まるので、まわりの店は、これより多くなっています。</p>
<details class="dsr"><summary>この数字の、出どころ</summary><p class="nt">${esc(C.src)}</p></details></section>`;
}

/* ── 3 どんな店：場所と広さ ── */
const pic = p => `<svg class="pic" viewBox="0 0 76 44" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">${p}</g></svg>`;
const PIC = {
  eki: pic('<path d="M10 40V7h25v33M10 18h25M10 29h25M16 12h13M17 24h11M43 40V22h24v11H43M48 40l-3-7M62 40l3-7M49 28h.1M61 28h.1M55 22v-6h12"/>'),
  juta: pic('<path d="M6 22 22 8l16 14M11 18v22h22V18M18 40V28h8v12"/><circle cx="50" cy="35" r="6"/><circle cx="67" cy="35" r="6"/><path d="m50 35 6-11h8l3 11M56 24l3 11M62 20h4"/>'),
  road: pic('<path d="M4 41h68M10 41V12h30v29M10 20h30M18 41V28h14v13M52 36h18v-6l-4-6h-9l-4 6z"/><path d="M52 6h16v9H52zM60 15v9"/><path d="M56 36v3M66 36v3"/>'),
  shote: pic('<path d="M5 41V17C5 0 71 0 71 17v24M12 41V20h20v21M44 41V20h20v21M12 26c0 5 6.6 5 6.6 0 0 5 6.6 5 6.6 0 0 5 6.8 5 6.8 0M44 26c0 5 6.6 5 6.6 0 0 5 6.6 5 6.6 0 0 5 6.8 5 6.8 0"/>'),
  soko: pic('<path d="M6 41V16L38 5l32 11v25M18 41V22h40v19M18 27h40M18 32h40M18 37h40"/>'),
};
/* 広さの絵：四角＝床の広さ（同じものさし）、点＝マシン1台 */
const plan = (k, mach) => { const Z = D.SIZES[k], w = Math.sqrt(Z.tsubo * 1.7) * 3.05, h = Z.tsubo * 9.3 / w, c = Math.ceil(Math.sqrt(mach * w / h)), r = Math.ceil(mach / c); return `<svg class="pln" viewBox="0 0 74 44" aria-hidden="true"><rect x="1" y="${43 - h}" width="${w}" height="${h}" rx="1.5"/>${Array.from({ length: mach }, (_, i) => `<circle cx="${1 + w * (i % c + .5) / c}" cy="${43 - h + h * (Math.floor(i / c) + .5) / r}" r="${Math.min(1.7, w / c * .32)}"/>`).join('')}</svg>`; };
const okey = (s, l, z) => [s.row[0], l, z, s.who, [...s.keep].sort()].join(), mit = (s, l, z) => { const o = s.out?.[okey(s, l, z)]; return `<em class="mi${o ? ' s' + o.star : ''}" data-out="${l}|${z}">${o ? MITATE[o.star] : '見立て中'}</em><em class="bst" data-bst="${l}|${z}" hidden></em>`; };
/* 全部の見立てがそろったら、その中でいちばん もちそうな物に印（見立ての言葉が同じでも、ちがいが分かるように） */
function best(s) {
  for (const L of [Object.keys(D.LOCS).map(l => [l, s.size]), Object.keys(D.SIZES).map(z => [s.loc, z])]) {
    const R = L.map(([l, z]) => [l, z, s.out[okey(s, l, z)]]); if (!R.every(x => x[2])) continue; const T = [...R].sort((a, b) => b[2].k - a[2].k), top = T[0][2].k - T[1][2].k > .004 ? T[0] : null, loc = L[0][1] === L[1][1];
    document.querySelectorAll('[data-bst]').forEach(e => { const [l, z] = e.dataset.bst.split('|'); if (loc ? !e.closest('.lcs') : !e.closest('.szs')) return; e.hidden = !(top && l === top[0] && z === top[1]); e.textContent = `${L.length}つの中では、一番`; });
  }
}
const pv = (s, z, k, v) => `<b data-pv="${z}|${k}">${v ?? '…'}</b>`;
function stShop(U, C, s, row, pf, mk) {
  const S = preview(s, C).S, c = sum0(S), kinds = L => Object.entries(L.k).filter(x => x[1] > 1.12 && x[0] !== 'kodomo').sort((a, b) => b[1] - a[1]).slice(0, 2).map(x => D.KIND[x[0]].n);
  return sec('場所', `<p class="le">${sp('「見立て」は、', 'ふつうにがんばる人が、', '2年つづけた時の見こみ。', 'このゲームの計算です。')}</p><div class="lcs">${Object.entries(D.LOCS).map(([k, L]) => { const m = G.market(row, pf, k), r = G.rentOf({ mk: m, cfg: { size: s.size }, gym: { tsubo: D.SIZES[s.size].tsubo }, rk: S.rk, m: 0 }), n = kinds(L); return `<button data-a="set|loc|${k}" aria-pressed="${s.loc === k}">${PIC[k]}<span class="tx"><b>${L.n}</b>${mit(s, k, s.size)}<small>${L.d}</small></span>${s.loc === k ? tick : ''}
<dl><div><dt>通える所にいる人</dt><dd>${wan(m.T)}人</dd></div><div><dt>近くのジム</dt><dd>${n0(m.nR + m.oth)}か所</dd></div><div><dt>家賃（1か月）</dt><dd>${man(r)}</dd></div><div><dt>音の苦情</dt><dd class="w">${L.noise > 1.1 ? '出やすい' : L.noise < .6 ? '出にくい' : 'ふつう'}</dd></div></dl>${n.length ? `<small class="kd">多く来るのは、${n.join('と、')}</small>` : ''}</button>`; }).join('')}</div>`, '', '', `${short(row[1])}で、5つ`)
    + sec('広さ', `<div class="szs">${Object.entries(D.SIZES).map(([k, Z]) => { const ok = has(s, { size: k }), x = ok ? sum0(preview(s, C, { size: k }).S) : null, m = G.rentOf({ mk, cfg: { size: k }, gym: { tsubo: Z.tsubo }, rk: S.rk, m: 0 }); return `<button data-a="set|size|${k}" aria-pressed="${s.size === k}">${plan(k, Z.mach)}<span class="tx"><b>${Z.n}<i>${Z.tsubo}坪</i></b>${mit(s, s.loc, k)}<small>${Z.d}</small></span>${s.size === k ? tick : ''}
<dl><div><dt>会員</dt><dd>${pv(s, k, 'n', x && n0(x.n))}人</dd></div><div><dt>うち、来ていない人</dt><dd>${pv(s, k, 'g', x && n0(x.ghost))}人</dd></div><div><dt>家賃（1か月）</dt><dd>${man(m)}</dd></div><div><dt>借金</dt><dd>${pv(s, k, 'd', x && man(x.debt))}</dd></div></dl></button>`; }).join('')}</div><p class="nt">四角が床の広さ、点がマシン1台。大きいほど、入るお金も、出ていくお金も、大きくなります。</p>`)
    + sec('この店のひと月', `<div id="fut">${futHtml(preview(s, C))}</div>`) + factCard('erabu');
}
/* 何もしないと、どうなるか：はじめのひと月の、入るお金と出ていくお金 ＋ 通帳 */
function futHtml(p) {
  if (!p.X) return '<p class="nt">計算しています…</p>'; const R = p.X.hist[0], d = plates([R]), hi = Math.max(d.sales, d.sum), L0 = d.L.filter(x => x.v > 0).sort((a, b) => b.v - a.v), re = L0.slice(6).reduce((a, x) => a + x.v, 0), L = [...L0.slice(0, 6), ...(re ? [{ n: 'そのほか', v: re }] : [])], k = p.dead, own = p.S.recv.find(x => x.due);
  return `<p class="le">${sp('何も変えないで、', `${G.month(0)}月をすごすと、`, d.left < 0 ? `<b class="r">${man(-d.left)}</b>、足りません。` : `<b class="g">${man(d.left)}</b>、残ります。`)}</p>
<div class="io"><div><span>入るお金</span><div class="b"><i class="in" style="--w:${d.sales / hi * 100}%" data-tip="会費など|${yen(d.sales)}"></i></div><b>${man(d.sales)}</b></div><div><span>出ていくお金</span><div class="b">${L.map(x => `<i style="--w:${x.v / hi * 100}%;--c:${PC[x.k] || '#c3c8c4'}" data-tip="${x.n}|${yen(x.v)}"></i>`).join('')}</div><b>${man(d.sum)}</b></div></div>
<p class="lg io5">${L.map(x => `<span><i style="background:${PC[x.k] || '#c3c8c4'}"></i>${x.n} ${man(x.v)}</span>`).join('')}</p>
${h3(k ? `このままだと、${k}か月で、通帳が0円に` : '通帳の動き', own ? `${G.month(own.m)}月に、引きつぎのお金の残り ${man(-own.n)}` : '')}${cashChart(p.X, { w: innerWidth < 900 ? 330 : 470, h: 150, all: 1 })}`;
}
/* 重い計算は、画面が止まらないように、少しずつ：広さごとの会員と借金 → 何もしない時のこの先 → 見立て */
let FT = 0;
export function fillOut(s, C) {
  const id = ++FT, row = s.row, pf = prefOf(C, row), J = [], st = () => id === FT && s.step === 2 && s.row === row, K = [s.loc, s.size, s.who, s.keep.join()].join(), same = () => K === [s.loc, s.size, s.who, s.keep.join()].join(); s.out ||= {};
  for (const z of Object.keys(D.SIZES)) J.push(() => { const x = sum0(preview(s, C, { size: z }).S), put = (k, v) => { const e = document.querySelector(`[data-pv="${z}|${k}"]`); if (e) e.textContent = v; }; put('n', n0(x.n)); put('g', n0(x.ghost)); put('d', man(x.debt)); });
  J.unshift(() => { const p = preview(s, C); doom(p); const e = $('#fut'), d = $('#sdm'); if (e) e.innerHTML = wj(futHtml(p)); if (d && p.dead) d.textContent = `何もしないと、${p.dead}か月`; });
  const Q = [[s.loc, s.size], ...Object.keys(D.LOCS).map(l => [l, s.size]), ...Object.keys(D.SIZES).map(z => [s.loc, z])].filter(([l, z], i, A) => !s.out[okey(s, l, z)] && A.findIndex(x => x[0] === l && x[1] === z) === i); let g = null, q = null;
  J.push(() => best(s));
  const go = () => {
    if (!st() || !same()) return; if (J.length) { J.shift()(); return setTimeout(go, 12); }
    const t = performance.now(); while (performance.now() - t < 9) {
      if (!g) { q = Q.shift(); if (!q) return; try { g = outlookG({ ...setupCfg(s), loc: q[0], size: q[1] }, row, pf); } catch (e) { return; } }
      let r; try { r = g.next(); } catch (e) { g = null; continue; } if (!r.done) continue; g = null; if (!r.value?.star) continue; s.out[okey(s, q[0], q[1])] = r.value;
      document.querySelectorAll(`[data-out="${q[0]}|${q[1]}"]`).forEach(e => { e.textContent = MITATE[r.value.star]; e.className = 'mi s' + r.value.star; }); best(s);
    } setTimeout(go, 5);
  }; setTimeout(go, 60);
}

/* ── 4 のこす物：3つから2つ ── */
const KIC = {
  meibo: '<svg viewBox="0 0 64 64" aria-hidden="true"><rect x="12" y="9" width="40" height="50" rx="3" fill="#a8764a"/><rect x="16" y="15" width="32" height="40" fill="#fff"/><rect x="23" y="5" width="18" height="9" rx="2" fill="#aab1b6"/><path d="M21 24h4M29 24h14M21 32h4M29 32h14M21 40h4M29 40h14M21 48h4M29 48h10" stroke="#17191c" stroke-width="2.6"/></svg>',
  machine: '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M6 50 50 44l4 7-46 6z" fill="#30343a"/><path d="M48 46 40 14h-9" fill="none" stroke="#8d9196" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><rect x="25" y="7" width="21" height="11" rx="2.5" transform="rotate(-9 35 12)" fill="#17191c"/><path d="m30 13 9-1.4" stroke="#c6f135" stroke-width="3"/></svg>',
  sensei: '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M14 58c0-15 8-22 18-22s18 7 18 22z" fill="#2b4f86"/><circle cx="32" cy="21" r="12" fill="#e9b48f"/><path d="M19 21c-1-20 27-20 26 0-4-6-20-9-26 0z" fill="#2a2320"/><path d="m26 38 6 9 6-9" fill="none" stroke="#fff" stroke-width="2.6"/><rect x="28" y="46" width="9" height="6" rx="2.5" fill="#f2b705"/></svg>',
};
const PAIR = [['meibo', 'sensei'], ['meibo', 'machine'], ['machine', 'sensei']], sameP = (a, b) => a.length === b.length && a.every(k => b.includes(k)), PN = { meibo: '名簿', machine: 'マシン', sensei: '先生たち' };
let KT = 0;
function stKeep(U, C, s) {
  const full = s.keep.length === 2, id = ++KT;
  setTimeout(() => { const L = PAIR.filter(p => !has(s, { keep: p })), go = () => { const p = L.shift(); if (!p || id !== KT || s.step !== 3) return; preview(s, C, { keep: p }); const e = $('#prs'); if (e) e.innerHTML = wj(pairs(s, C)); setTimeout(go, 12); }; go(); }, 40);
  return sec('のこせるのは、2つだけ', `<p class="le">${sp('前の会社の人が、言いました。')}<br>${sp('「3つのうち、2つまでなら、', 'おゆずりできます」。')}</p>
<div class="kps">${Object.entries(D.KEEP).map(([k, K]) => { const on = s.keep.includes(k); return `<button data-a="keep|${k}" aria-pressed="${on}"><span class="ki">${KIC[k]}</span><span class="tx"><b>${K.n}</b><small>${on ? K.d.split('。').slice(0, 1).join('') + '。' : K.no}</small></span><em>${on ? '✓ のこす' : 'のこさない'}</em></button>`; }).join('')}</div>
<p class="nt" aria-live="polite">${full ? 'さわると、入れかわります。2つえらぶと、もう1つは手ばなすことになります。' : `<b class="r">あと${2 - s.keep.length}つ、えらんでください。</b>`}</p>`)
    + sec('3とおりのはじまり', `<div id="prs">${pairs(s, C)}</div><p class="nt">名簿を手ばなすと、来ていない人の会費は、なくなります。そのかわり、借金と家賃が、ずっと軽くなります。</p>`) + factCard('hikitsugi');
}
function pairs(s, C) {
  return PAIR.map(p => {
    const on = sameP(p, s.keep), ok = has(s, { keep: p }), x = ok ? sum0(preview(s, C, { keep: p }).S) : null, v = f => x ? f(x) : '…', off = Object.keys(D.KEEP).find(k => !p.includes(k));
    return `<div class="pr${on ? ' on' : ''}"><p><b>${p.map(k => PN[k]).join('と、')}</b>${on ? '<i>いまは、これ</i>' : ''}<small>${PN[off]}は、手ばなす</small></p><dl><div><dt>会員</dt><dd>${v(x => n0(x.n))}<small>人</small></dd></div><div><dt>来ていない人</dt><dd>${v(x => n0(x.ghost))}<small>人</small></dd></div><div><dt>借金</dt><dd>${v(x => man(x.debt))}</dd></div><div><dt>通帳</dt><dd>${v(x => man(x.cash))}</dd></div><div><dt>マシン</dt><dd>${v(x => n0(x.mach))}<small>台</small></dd></div><div><dt>先生</dt><dd>${v(x => x.sen)}<small>人</small></dd></div><div><dt>家賃</dt><dd>${v(x => man(x.rent))}</dd></div><div><dt>マシンのリース</dt><dd>${v(x => x.lease ? man(x.lease) : 'なし')}</dd></div></dl></div>`;
  }).join('');
}

/* ── 下の操作パネルの、4つのLED ── */
const f1 = (v, u, c = 'g', d = 1) => `<span class="ln" role="img" aria-label="${v.toFixed(d)}${u}">${led(v.toFixed(d), c)}<small>${u}</small></span>`;
const dash = c => `<span class="ln">${led('−−', c)}</span>`, ledW = n => n >= 1e5 ? `<span class="ln" role="img" aria-label="${n0(n)}人">${led((n / 1e4).toFixed(1))}<small>万人</small></span>` : ledN(n);
export function leds(U, C, lcd) {
  const s = U.set, r = s.row, pf = r && prefOf(C, r);
  if (s.step === 0 || (s.step > 1 && !r)) { const w = D.WHO[s.who]; return lcd('教える力', ledN(w.sid, '点'), w.n) + lcd('ネットの腕', ledN(w.web * 100, '点')) + lcd('人をまとめる力', ledN(w.mng * 100, '点')) + lcd('体力', ledN(w.hp, '点')); }
  if (s.step === 1) { const N = nat(C); if (!r) return lcd('えらべる街', ledN(C.rows.length, 'か所')) + lcd('全国のジム', ledN(C.all.gym21, 'か所'), '2021年') + lcd('1つのジムあたり', ledN(N.p / N.g)) + lcd('運動する人', f1(C.all.tr, '%'), 'この1年に、筋トレなど'); return lcd('住んでいる人', ledW(r[3]), short(r[1])) + lcd('街のジム', ledN(r[12], 'か所'), '2021年') + lcd('1つのジムあたり', r[12] ? ledN(jpos(r)) : dash(), `全国は ${n0(N.p / N.g)}人`) + lcd('運動する人', f1(pf[2], '%'), `全国は ${C.all.tr}%`); }
  if (s.step === 4) { const nm = s.name || s.autoName, { N, r: Q } = G.nameRank(s.mk, nm), q = Q[0], ng = N.ng.length; return lcd('地図で調べると', ng ? dash('r') : ledN(q.b, '番目'), esc(`「${G.wordName({ mk: s.mk }, q.k)}」`)) + lcd('おぼえやすさ', ledN(N.mm, '点'), 'ふつうは、56点') + lcd('通りで、伝わるか', ledN(N.tm, '点'), 'ふつうは、56点') + lcd('文字の数', ledN([...nm].length, '字', [...nm].length > G.NMAX ? 'r' : 'g'), [...nm].length > 12 ? '長い。おぼえにくくなる' : `${G.NMAX}字まで`); }
  const x = sum0(preview(s, C).S), k = preview(s, C).dead;
  if (s.step === 2) return lcd('会員', ledN(x.n), `うち、来ていない人 ${n0(x.ghost)}人`) + lcd('家賃', ledYen(x.rent, 'r'), '1か月') + lcd('借金', ledYen(x.debt, 'r'), short(r[1])) + lcd('通帳のお金', ledYen(x.cash), `<i id="sdm">${k ? `何もしないと、${k}か月` : 'はじめの通帳'}</i>`);
  return lcd('会員', ledN(x.n), `うち、来ていない人 ${n0(x.ghost)}人`) + lcd('借金', ledYen(x.debt, 'r')) + lcd('マシン', ledN(x.mach, '台')) + lcd('先生', ledN(x.sen), x.sen ? '' : 'あなた1人から');
}
