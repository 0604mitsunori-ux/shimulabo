// はじめるしたく：だれが → どの街で → どの通りで → 名前は
import * as D from './data.js'; import * as G from './engine.js'; import { $, wj, esc, n0, man, pct, cl, short, sec, h3, PT, LB } from './u.js'; import { factCard, whyFact } from './u2.js'; import { readName, ideas, autoName } from './namae.js'; import { lots0 } from './scene.js';
export const STEPS = ['あなた', '街', '通り', '名前'];
export const setupCfg = s => ({ seed: s.seed, code: s.row?.[0], loc: s.loc, who: s.who, name: s.name || s.autoName });
export const wan = n => n >= 1e8 ? (n / 1e8).toFixed(2) + '億' : n >= 1e5 ? n0(n / 1e4) + '万' : n >= 1e4 ? (n / 1e4).toFixed(1) + '万' : n0(n);
const sp = (...L) => L.map(t => `<span>${t}</span>`).join(''), tick = '<i class="tk" aria-hidden="true">✓</i>', KEN = n => n === '東京' ? '東京都' : /^(大阪|京都)$/.test(n) ? n + '府' : n === '北海道' ? n : n + '県';
/* 街の表の1行 → 名前つきの物／計算に渡す形 */
export const rowO = (C, r) => Object.fromEntries(C.cols.map((k, i) => [k, r[i]])), prefO = (C, r) => Object.fromEntries(C.pcols.map((k, i) => [k, C.pref[+String(r[0]).slice(0, 2) - 1][i]]));
export function cityOf(C, row) { const r = rowO(C, row), p = prefO(C, row); return { code: r.code, name: r.name, pref: p.name, pop: r.pop25, old: r.old, kid: r.kid / r.pop25, young: r.young || .045, day: r.day ?? 1, lc: r.land_com ?? (r.land_res || 40000) * 1.7, inc: r.income_man || 330, wage: p.wage, yuki: Math.min(1, r.yuki || 0), tour: cl(Math.pow((r.yw || 0) / r.pop25 * 1000 / 4.55, .4), .4, 3), rain: p.rain, shr: r.pop50 != null ? 1 - Math.pow(r.pop50 / r.pop25, 1 / 25) : .008, sho: r.toori }; }
export function setupPage(U, C) { const s = U.set; return [stWho, stCity, stLoc, stName][s.step](U, C, s); }

/* ── 1 あなた ── */
const rack = (t, v) => `<div class="pwr"><dt>${t}</dt><dd style="--v:${Math.round(cl(v, 3, 100))}%" aria-label="${Math.round(v)}"><i aria-hidden="true"></i></dd></div>`;
function stWho(U, C, s) {
  return sec('「…だれか、やりたい人は？」', `<p class="le">${sp('夜の会館。', '81歳の理事長が、そう言いました。', 'だれも、顔を上げません。')}<br>${sp('そのとき、', 'あなたのパイプいすが、', 'ギイと鳴りました。')}</p><div class="whl">${Object.entries(D.WHO).map(([k, w]) => `<button data-a="set|who|${k}" aria-pressed="${s.who === k}">${PT(k + '_0', 'big')}<span class="tx"><b>${w.n}</b><small>${w.a}歳。${w.s}。</small></span>${s.who === k ? tick : ''}<dl class="pws">${rack('ひと月に歩ける力', w.feet * 9)}${rack('はじめの信頼', 30 + w.tr * 2.4)}${rack('書類の力', w.doc * 100)}${rack('ネットの力', w.web * 100)}${rack('体力', w.hp)}</dl><span class="yow"><em class="p">${w.plus.join('。')}。</em><em class="m">${w.minus.join('。')}。</em></span></button>`).join('')}</div><p class="nt">${sp('理事長の給料は、0円です。', '命令も、できません。', 'できるのは、歩いて、会って、話すこと。')}</p>`);
}

/* ── 2 街 ── */
const AREA = [['北海道・東北', 0, 7], ['関東', 7, 14], ['中部', 14, 23], ['近畿', 23, 30], ['中国・四国', 30, 39], ['九州・沖縄', 39, 47]], TRC = ['#f5dcc6', '#eebf9c', '#e59a70', '#d8734a', '#b9472c'], keep = p => { const i = p.k21 / p.k81; return i >= .58 ? 0 : i >= .53 ? 1 : i >= .48 ? 2 : i >= .43 ? 3 : 4; };
export const PICKS = [['12204', 'はじめて向き'], ['13109', '商店街の多い街'], ['37201', '屋根のある街'], ['28209', '雪と温泉の街'], ['45204', '南の港町'], ['01209', 'とても、むずかしい']];
export const cityList = (L, row, more, C) => L.length ? `<div class="cl">${L.map(r => { const o = rowO(C, r); return `<button data-a="city|${r[0]}" aria-pressed="${!!row && row[0] === r[0]}"><b>${esc(short(r[1]))}</b><small>${L.some(x => x[0].slice(0, 2) !== L[0][0].slice(0, 2)) ? prefO(C, r).name + '・' : ''}商店街\u00a0${o.toori ?? 0}・${wan(o.pop25)}人</small></button>`; }).join('')}</div>${more ? `<p class="mr"><button class="sub" data-a="more">のこり${n0(more)}の街も見る</button></p>` : ''}` : '';
export const findCity = (C, q) => { const i = C.cols.indexOf('pop25'); return q ? C.rows.filter(r => r[1].includes(q) || r[2].includes(q)).sort((a, b) => b[i] - a[i]).slice(0, 14) : []; };
function stCity(U, C, s) {
  const row = s.row, cp = s.pref, pi = C.cols.indexOf('pop25'), F = findCity(C, s.q), L = cp == null ? [] : C.rows.filter(r => +r[0].slice(0, 2) - 1 === cp).sort((a, b) => b[pi] - a[pi]), cut = s.more ? L : L.slice(0, 15), hid = s.q ? ' hidden' : '', P = PICKS.map(([c, t]) => [C.rows.find(r => r[0] === c), t]).filter(x => x[0]), pr = C.pref.map(p => Object.fromEntries(C.pcols.map((k, i) => [k, p[i]])));
  return (row ? cityCard(C, row) : '') + sec(row ? 'ほかの街にする' : 'どの街の商店街ですか', `<p class="le">${sp('日本の1,892の、', '市・区・町・村から。', '商店街の数も、店の数も、', '国の調査の数字です。')}</p><label class="srch"><span class="vh">街の名前でさがす</span><input type="search" id="q" value="${esc(s.q)}" placeholder="街の名前でさがす（例：ふなばし）" autocomplete="off" enterkeyhint="search"></label><div id="qr">${s.q ? F.length ? cityList(F, row, 0, C) : '<p class="nt">見つかりません。ひらがなでも、さがせます。</p>' : ''}</div>
<div class="pk"${hid}>${h3('まよったら')}<div class="pks">${P.map(([r, t]) => `<button data-a="city|${r[0]}" aria-pressed="${row === r}"><b>${short(r[1])}</b><small>${t}</small></button>`).join('')}</div></div>
<div class="jp"${hid}>${h3('県からさがす', '数字は、通りの商店街の数')}${AREA.map(([t, a, b]) => `<div class="ar"><span>${t.replace('・', '・<wbr>')}</span><div>${pr.slice(a, b).map((p, j) => { const i = a + j, k = keep(p); return `<button data-a="pref|${i}" aria-pressed="${cp === i}" class="t${k}" style="--c:${TRC[k]}" data-tip="${p.name}：小売の店 1981年→2021年|${n0(p.k81)}→${n0(p.k21)}軒">${p.name}<small>${p.toori}</small></button>`; }).join('')}</div></div>`).join('')}</div><p class="lg ramp"${hid}><span>${sp('色は、1981年にあった小売の店が、', '2021年に、どれだけのこったか。')}</span>${['58%から上', '53', '48', '43', '43%より下'].map((t, i) => `<em><i style="background:${TRC[i]}"></i>${t}</em>`).join('')}</p>
${cp == null ? '' : `<div class="pk pcl"${hid}>${h3(`${pr[cp].name}の街`, `人口の多い順。${n0(L.length)}か所`)}${cityList(cut, row, L.length > cut.length ? L.length - cut.length : 0, C)}</div>`}`, 'ctp') + (row ? factCard(whyFact('machi', 0)) : '');
}
/* 40年で、店がどれだけ閉まったか：20枚のシャッター */
const shut20 = (a, b, t) => { const k = cl(Math.round(b / a * 20), 0, 20); return `<div class="s20" role="img" aria-label="${t}：1981年${n0(a)}軒、2021年${n0(b)}軒">${Array.from({ length: 20 }, (_, i) => `<i class="${i < k ? 'o' : ''}" style="--i:${i}"></i>`).join('')}</div>`; };
const three = (k, t, a, b) => `<div>${LB(k)}<span><small>${t}</small><b>${n0(a)}<i>→</i><strong>${b ? n0(b) : 0}</strong><small>軒</small></b></span></div>`;
function habits(C, o, p) {
  const L = [], x = (t, ...d) => L.push([t, sp(...d)]), A = C.all;
  if (!o.toori) x('通りの商店街が、数えられていない街', '国の調査に、出てくる通りがありません。', 'ゲームでは、のこった1本の通りが舞台です。'); else if (o.toori >= 25) x('商店街の多い街', `通りの商店街が、${n0(o.toori)}か所。`, 'となり町とも、くらべられます。');
  if (o.car != null) { if (o.car >= 68) x('車で動く街', `通勤と通学は、${Math.round(o.car)}%が車だけ。`, '歩く人を、どう作るかが勝負です。'); else if (o.car <= 22) x('歩く人の多い街', `車だけで通う人は、${Math.round(o.car)}%。`, '前を通る人は、多い街です。'); }
  if (o.old >= .37) x('年配の人が多い街', `65歳からの人が、${Math.round(o.old * 100)}%。`, 'ベンチとトイレが、きいてきます。'); if (o.pop50 != null && o.pop50 / o.pop25 < .68) x('人が、へっていく街', `2050年の見通しは、いまの${Math.round(o.pop50 / o.pop25 * 100)}%。`, '遠くの人にも、来てもらいます。'); else if (o.pop50 != null && o.pop50 > o.pop25) x('人が、ふえる街', `2050年の見通しは、いまの${Math.round(o.pop50 / o.pop25 * 100)}%。`);
  if (o.yuki) x('雪の多い街', '屋根のありがたみが、ちがいます。', '雪の日は、足もとも売上も冷えます。'); else if (p.rain > .36) x('雨の多い県', `1年の${Math.round(p.rain * 100)}%の日に、雨がふります。`); if (o.yw / o.pop25 * 1000 > 16) x('旅の人が来る街', '宿ではたらく人が多い街です。', 'おみやげと食べ歩きが、強くなります。'); if (o.day >= 1.18) x('昼に、人がふえる街', `昼は、住む人の${o.day >= 2 ? o.day.toFixed(1) + '倍' : Math.round(o.day * 100) + '%'}に。`);
  if (L.length < 2) x(L.length ? 'ほかは、ふつう' : 'ふつうの街', L.length ? 'ほかに、とびぬけた所は、ありません。' : 'とびぬけた所は、ありません。', '通りのくふうが、そのまま出ます。'); return L.slice(0, 3);
}
function cityCard(C, row) {
  const o = rowO(C, row), p = prefO(C, row), hin = (C.all.hinan || []).includes(o.code), k0 = o.k81 == null && C.all.k0?.[o.code], a = k0 ? k0[1] : o.k81, ya = k0 ? k0[0] : 1981, nm = esc(short(o.name));
  return `<section class="sc cc"><p class="cty"><small>${KEN(p.name)}</small><b>${nm}</b><i>${esc(o.kana)}</i></p><dl class="big4"><div><dt>住んでいる人</dt><dd>${wan(o.pop25)}<small>人</small></dd></div><div><dt>通りの商店街</dt><dd>${o.toori ?? '―'}<small>か所</small></dd></div><div><dt>まん中の大きさ</dt><dd>${o.tmed ? n0(o.tmed) : '―'}<small>${o.tmed ? '軒' : ''}</small></dd></div><div><dt>いちばん大きい通り</dt><dd>${o.tmax ? n0(o.tmax) : '―'}<small>${o.tmax ? '軒' : ''}</small></dd></div></dl>
${!hin && a && o.k21 ? `<div class="dec">${h3('街ぜんたいの、小売の店', `${ya}年 → 2021年`)}<p class="big"><b>${n0(a)}</b><i>→</i><b class="${o.k21 < a ? 'r' : ''}">${n0(o.k21)}</b><small>軒</small></p>${shut20(a, o.k21, nm)}<p class="nt">20枚のうち、開いているのが、のこった店のわりあいです。</p>${o.uo86 != null && ya === 1981 ? `<div class="th3">${three('uo', '魚屋', o.uo86, o.uo21)}${three('yao', '八百屋・くだもの屋', o.yao86, o.yao21)}${three('niku', '肉屋', o.niku86, o.niku21)}</div><p class="nt">1986年 → 2021年。スーパーの中の売り場は、入っていません。</p>` : ''}</div>` : hin ? `<p class="nt">この街の店の数は、原発の事故とひなんで、大きく変わりました。ほかの街とは、くらべていません。</p>` : ''}
<ul class="kse">${habits(C, o, p).map(([t, d]) => `<li><b>${t}</b><span>${d}</span></li>`).join('')}</ul><p class="nt">「通りの商店街」は、国が2021年に数えた商店の集まりのうち、道ぞいの店と、駅ビルなどをのぞいた数です。通りが閉まっているかどうかの、街ごとの調査はありません。</p><details class="dsr"><summary>この数字の、出どころ</summary><p class="nt">${esc(C.src)}</p></details></section>`;
}

/* ── 3 通り ── */
const pic = p => `<svg class="pic" viewBox="0 0 76 44" aria-hidden="true"><g fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">${p}</g></svg>`;
const PIC = {
  eki: pic('<path d="M5 41h66M12 41V16h26v25M12 24h26M18 30h6M28 30h6M38 24h22v17M44 30h10M20 10h10M25 6v10"/><circle cx="52" cy="14" r="5"/>'), mon: pic('<path d="M10 12c18 6 38 6 56 0M14 20h48M20 20v21M56 20v21M38 15v5M28 41v-9h20v9"/>'),
  juta: pic('<path d="M4 41h68M8 41V27l10-8 10 8v14M30 41V23l9-8 9 8v18M50 41V27l9-7 9 7v14M36 41V31h6v10"/>'), mati: pic('<path d="M4 41h68M8 41V9h18v32M30 41V15h18v26M52 41V11h16v30M8 26h18M30 28h18M52 26h16M11 30h12M11 34h12M33 32h12M33 36h12M55 30h10M55 34h10"/>'),
  umi: pic('<path d="M4 33c6-5 12-5 18 0s12 5 18 0 12-5 18 0 10 4 14 1M12 24h34l-6 8H18zM28 24V8l12 11H28M54 16c3-4 7-4 9 0M63 16c2-4 6-4 8 0"/>'),
};
function stLoc(U, C, s) {
  const c = cityOf(C, s.row), o = rowO(C, s.row); return sec('どんな通りですか', `<p class="le">${sp('長さは、どれも同じ。', '北がわに20軒、南がわに20軒。', '合わせて40軒です。')}</p><div class="lcs">${Object.entries(D.LOC).map(([k, L]) => { const m = G.market(c, k), men = G.walk0(c, k), n = lots0(k).filter(l => l.st === 'open').length, no = k === 'umi' && !o.sea; return `<button data-a="set|loc|${k}" aria-pressed="${s.loc === k}"${no ? ' disabled' : ''}>${PIC[k]}<span class="tx"><b>${L.n}</b><small>${no ? '海に面していない街では、えらべません。' : L.s + '。'}</small></span>${s.loc === k ? tick : ''}<dl><div><dt>はじめに開いている店</dt><dd>${n}<small>／40軒</small></dd></div><div><dt>1日に歩く人</dt><dd>およそ${n0(Math.round(men / 10) * 10)}<small>人</small></dd></div><div><dt>家賃（1か月）</dt><dd>${man(m.rent)}</dd></div></dl></button>`; }).join('')}</div>${s.loc === 'mon' && o.s5 ? `<p class="nt">この街には、観光地やお寺・神社のそばの商店街が、本当に${o.s5}か所あります。</p>` : ''}`, '', '', short(o.name)) + factCard(whyFact('hiro', 0));
}

/* ── 4 名前 ── */
const bar = (t, v, d) => { const p = Math.round((v - 1) * 100); return `<li class="${p > 2 ? 'u' : p < -2 ? 'd' : ''}"><span>${t}</span><i style="--w:${cl(50 + p * 1.25, 6, 100)}%"></i><b>${p > 2 ? '▲ 有利' : p < -2 ? '▼ 不利' : '− ふつう'}</b><small>${d}</small></li>`; };
export function judgeName(N, mk) {
  const t = mk.short, SEG = { p: '街の名前', t: '何の場所か', c: 'よび名' }; if (!N.n) return '<p class="nt">通りの名前を、入れてください。</p>';
  return `<div class="sgb">${N.seg.map(s => `<span class="k_${s[1]}"><b>${esc(s[0])}</b><small>${SEG[s[1]]}</small></span>`).join('')}</div>${N.ng.length ? `<p class="r">「${N.ng.map(esc).join('」「')}」は、使えません。証拠のない「一番」や、役所とまちがえる言葉だからです。</p>` : N.hard ? '<p class="r">記号や、読めない字が入っています。</p>' : ''}<ul class="nmr">${bar('地図', N.k.map, N.place ? `「${t} 商店街」とさがす人に、出やすい` : `「${t}」を入れると、地図で見つかりやすくなる`)}${bar('検索', N.k.seo, N.type === '銀座' && !N.place ? '「銀座」のつく通りは、日本じゅうにある' : N.place ? '街の名前で、さがす人に届く' : 'よび名を知っている人には、届く')}${bar('AIの答え', N.k.ai, N.type ? '「何の場所か」が、名前だけで分かる' : '商店街だと、名前から分からない')}${bar('口コミと写真', N.k.kuti, N.L <= 6 ? '短いので、口に出しやすい' : N.L > 10 ? `${N.L}文字は、少し長い` : N.core ? 'おぼえやすい、よび名がある' : 'よび名が、ない')}</ul>`;
}
export function nzName(N, mk) { const t = mk.short; return !N.ok ? ['その名前は、看板に出せません。', '別の言葉で、考えましょう。'] : N.place && N.type && N.core && N.L <= 10 ? ['いい名前ですね。', '街の名前と、何の場所かと、よび名。さがす人に、いちばん見つかりやすい形です。'] : !N.type ? ['これだけだと、何の場所か分かりません。', '「商店街」や「銀座」を、足しましょう。'] : !N.place ? [`「${t}」を足すと、地図で上に出やすくなります。`, 'いまの名前も、おぼえやすくて、すてきです。'] : !N.core ? ['まちがえない名前です。でも、おぼえてもらえません。', 'よび名を、1つ足しましょう。'] : ['少し長いですね。', '電話で言うと、とちゅうで聞き返されます。']; }
export const ideaHtml = (mk, seed, cur, loc) => ideas(mk, seed, cur, loc).map(x => `<button data-a="nmset|${esc(x)}">${esc(x)}</button>`).join('') + '<button class="rl" data-a="nmroll">ほかの案</button>';
export const NZ = (i, L, x = '') => `<div class="nzs">${PT('nz_' + i)}<div class="bb"><small class="nmw">コンサルタント 長澤（トリニアス）<i class="prl">PR</i></small><p><b>${esc(L[0])}</b>${esc(L[1] || '')}</p>${x}</div></div>`;
function stName(U, C, s) {
  const mk = s.mk, nm = s.name || s.autoName, N = readName(nm, mk); return sec('通りの名前', `<p class="le">${sp('門の看板に入る名前です。', '名前で、見つかりやすさが変わります。')}</p><label class="srch nmf"><span class="vh">通りの名前</span><input id="nm" data-i="name" value="${esc(nm)}" maxlength="12" autocomplete="off" enterkeyhint="done"></label><div class="ideas" id="nmi">${ideaHtml(mk, s.nk ?? s.seed, nm, s.loc)}</div><div id="nmv">${judgeName(N, mk)}${NZ(0, nzName(N, mk))}</div><p class="nt">登場する通り・店・人は、すべて架空です。同じ名前の通りがあっても、関係ありません。</p>`);
}
export const mkSet = (s, C) => { if (!s.row) return; s.mk = G.market(cityOf(C, s.row), s.loc); s.autoName = autoName(s.mk, s.seed, s.loc); };
/* したくの時の、下の札 */
export function stTags(U, C, tag) { const s = U.set, o = s.row && rowO(C, s.row); return tag('あなた', `<span class="w">${D.WHO[s.who].n}</span>`, '', 'step2|0') + tag('街', `<span class="w">${o ? esc(short(o.name)) : '―'}</span>`, o ? prefO(C, s.row).name : '', 'step2|1') + (o ? tag('通り', `<span class="w">${D.LOC[s.loc].n}</span>`, '', 'step2|2') + tag('名前', `<span class="w">${esc(s.name || s.autoName || '―')}</span>`, '', 'step2|3') : ''); }
export { $, wj, pct };
