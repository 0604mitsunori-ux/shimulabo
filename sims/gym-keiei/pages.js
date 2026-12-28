// 記録カードのページ：重りのタブ（6枚）・見出し（あなたの体力）・ジム（今月のメモ・店の決まり）。ほかのページは kaiin / net-ui / staff / town / okane / make-ui へ
import * as D from './data.js'; import * as G from './engine.js'; import { advise, standing } from './advise.js'; import { factCard } from './u2.js'; import { dayChart, hours, memBar } from './month.js'; import { pKaiin } from './kaiin.js'; import { pNet, trMemo } from './net-ui.js'; import { pHito } from './staff.js'; import { pTown } from './town.js'; import { tehon, nineOf, NINE, NAVG } from './tehon.js'; import { pKata, pDougu } from './make-ui.js'; import { pOkane, hikitsugi } from './okane.js';
import { esc, n0, yen, man, cl, last, dateOf, ymN, sec, h3, opt, PT, ownerFace, cashChart, spark, subs, pct } from './u.js';
export const TABS = [['mise', 'ジム', '決まり'], ['kaiin', '会員', '名簿'], ['net', '集客', 'しかけ'], ['hito', '人', '先生'], ['machi', '街', '強い店'], ['okane', 'お金', '通帳']];
const SUBS = { mise: [['kon', '今月'], ['kimari', '店の決まり'], ['kata', 'だれの店か'], ['dougu', '道具と工事']], kaiin: [['meibo', '名簿'], ['tsuzuku', 'つづくしかけ'], ['kaihi', '会費とやめ方']], net: [['miru', '見つけてもらう'], ['shikake', 'しかけ'], ['taiken', '見学と体験']], hito: [['team', 'いまのチーム'], ['boshu', '人をさがす'], ['me', 'あなた']], machi: [['wa', '通える人'], ['mise', '街の店'], ['tehon', 'お手本']], okane: [['kin', '今月のお金'], ['kari', '借金と家賃'], ['kiroku', '通帳の記録']] };
const HEAD = { mise: { kon: '今月のジム', kimari: '店の決まり', kata: 'だれの店にしますか', dougu: '道具と工事' }, kaiin: { meibo: '会員の名簿', tsuzuku: 'つづくしかけ', kaihi: '会費とやめ方' }, net: { miru: '見つけてもらう', shikake: '集客のしかけ', taiken: '見学と体験' }, hito: { team: 'いまのチーム', boshu: '人をさがす', me: 'あなたのこと' }, machi: { wa: '通える人と店', mise: '街の店', tehon: 'うまくいった店' }, okane: { kin: '今月のお金', kari: '借金と家賃', kiroku: '通帳の記録' } };

/* ── 見出し：ページの題と、あなたの体力 ── */
export function header(S, U) {
  const hp = Math.round(S.own.hp); return `<h1>${HEAD[U.tab][U.sub[U.tab]] || ''}</h1><button class="hpb${hp < 30 ? ' lo' : ''}" data-a="go|hito|me" aria-label="あなたの体力 ${hp}。くわしく見る">${PT(ownerFace(S))}<span>あなたの体力<b>${hp}</b><i><u style="--w:${hp}%"></u></i></span></button>`;
}
export const subNav = (S, U) => { const n = { boshu: S.cand.length, dougu: S.gym.brk > 1 ? S.gym.brk : 0 }; return subs('sub', U.sub[U.tab], SUBS[U.tab].map(([k, t]) => [k, t, n[k] || 0])); };

/* ── ジム：今月 ── */
const did = (S, re) => S.log.some(([, a]) => a[0] === 'pol' && re.test(a[1]));
function tejun(S) {
  const p = G.prinOf({ ...S.loan, hold: 0 }, S.m), L = [
    ['go|kaiin|tsuzuku', '「会員」の札で、はじめの4週を決める', '入って4週間のあいだに8回来た人は、8か月後も、10人のうち9人がのこります。7回までの人は、6人です。', did(S, /^(ban|koe)$/)],
    ['go|kaiin|kaihi', '「会員」の札で、会費を、店の中身に合わせる', S.pol.fee < G.fairP(S) * .97 ? `いまの会費は、中身より${Math.round((1 - S.pol.fee / G.fairP(S)) * 100)}％安いです。安いままだと、混むのに、お金がのこりません。` : S.pol.fee > G.fairP(S) * 1.03 ? `いまの会費は、中身より${Math.round((S.pol.fee / G.fairP(S) - 1) * 100)}％高いです。高いままだと、やめる人がふえます。` : 'いまの会費は、中身に、だいたい合っています。', did(S, /^fee$/) || Math.abs(S.pol.fee / G.fairP(S) - 1) <= .03],
    ['go|okane|kari|@resche', '「お金」の札で、銀行に相談する', `借りたお金の元金を、1年待ってもらえます。毎月${man(p)}、出ていくお金がへります。`, S.loan.hold > S.m],
    ['next', 'START を押して、ひと月すすめる', 'ジムの1日を早送りで見て、さいごに、お金のおもさを持ち上げます。', S.m > 0]];
  return sec('はじめに、4つ', `<ol class="tej">${L.map(([a, t, d, ok], i) => `<li class="${ok ? 'ok' : ''}"><button data-a="${a}"><i>${ok ? '✓' : i + 1}</i><span><b>${t}</b><small>${d}</small></span></button></li>`).join('')}</ol>`, 'fst');
}
/* 1日の人数（先月のふつうの日） */
function ichinichi(S) {
  const l = last(S), H = hours(l, S.pol), pk = H.reduce((a, b) => b[1] > a[1] ? b : a), ov = l.cr.map((x, i) => [x, i]).filter(x => x[0] > 1), lo = H.filter(x => x[1] > 0).reduce((a, b) => b[1] < a[1] ? b : a, [0, 1e9]);
  return sec('ジムの1日', `${dayChart(H, l.cap)}<p class="ld">${l.mo}月の、ふつうの日。いちばん人が多いのは${pk[0]}時ごろで、<b class="n">${n0(pk[1])}</b>人。気持ちよく使えるのは、<b class="n">${n0(l.cap)}</b>人までです。</p>${ov.length ? `<p class="wn">${ov.map(x => D.BAND[x[1]]).join('と、')}は、マシンの前で待つ人が出ています。混む店からは、しずかに人がへります。<button class="lk" data-a="go|mise|dougu">マシンをふやす</button></p>` : lo[1] < l.cap * .2 ? `<p class="nt">${lo[0]}時ごろは、${n0(lo[1])}人だけ。空いている時間に来られる人（60歳からの人・子ども・昼だけの会員）をふやすと、混まずに会費がふえます。</p>` : ''}<div class="zen"><p><b>もし、今日、全員が来たら？</b><small>会員は${n0(S.mem.length)}人います。</small></p><button class="go" data-a="zenin">見てみる</button></div>`, '', '', `先月は、1日に${n0(l.vday)}人`);
}
const LOBAD = { quit: 1, util: 1, rent: 1, own: 0 }, SUMK = { T: 1, atm: 1, sat: 1, closeIn: 1 };
/* 2つ目の店 */
function twoBox(S, U) {
  const T = S.two; if (!T || T.end != null) return ''; const b = T.by ? `${esc(T.by.split(' ')[0])}さん` : 'あなた'; if (S.m <= T.m0) return sec('2つ目の店', `<p class="ld"><b>${dateOf(T.m0)}</b>に、開きます。店長は、${b}。</p>`);
  return sec('2つ目の店', `<dl class="kv k3"><div><dt>会員</dt><dd>${n0(T.n)}<i>人</i></dd></div><div><dt>先月</dt><dd${T.v < 0 ? ' class="r"' : ''}>${man(T.v)}</dd></div><div><dt>開いてから、合わせて</dt><dd${T.sum < 0 ? ' class="r"' : ''}>${man(T.sum)}</dd></div></dl><p class="nt">店長は、${b}。もうけは、税金を引いたあと。店を出した借金は、「借金と家賃」に、のっています。</p>${U.tw ? `<button class="sub" data-a="two|close">ほんとうに、たたむ<small>${man(G.twoOut(S))}かかる。借金は、のこる</small></button>` : '<button class="sub" data-a="two|ask">この店を、たたむ</button>'}`);
}
/* いま起きていること（わけのあるものだけ・同じわけは1つに） */
function ima(S) {
  const seen = {}, L = S.mods.filter(x => x.why && x.to > S.m && !seen[x.why] && (seen[x.why] = 1)); if (!L.length) return '';
  return sec('いまの事情', `<ul class="ima">${L.slice(0, 7).map(x => { const good = SUMK[x.k] ? x.v > 0 : LOBAD[x.k] ? x.v < 1 : x.v > 1; return `<li class="${good ? 'g' : 'b'}">${esc(x.why)}<small>あと${ymN(x.to - S.m)}</small></li>`; }).join('')}</ul>`);
}
/* お金では、すぐに買えないもの */
function takara(S) {
  const st = standing(S), h = S.hist, c = S.cnt || G.count(S), L = [['go|kaiin|meibo', '友だちのいる会員', n0(c.fr), '人', '話す人がいると、やめにくい', spark(h.map(x => x.fr))], ['go|net|miru', '口コミ', S.rev.avg.toFixed(2), '点', `${n0(S.rev.n)}件`, spark(h.map(x => x.rev.avg))], ['go|machi|mise', '街での評判', st.rank, '番目', `開いている${st.n}軒の中で`, ''], ['go|hito|team', '働きやすさ', Math.round(S.wr), '点', '応募の数と、やめる人が変わる', '']];
  return sec('この店のたから', `<div class="tak">${L.map(([a, t, v, u, d, s]) => `<button data-a="${a}"><small>${t}</small><b>${v}<i>${u}</i></b>${s}<span>${d}</span></button>`).join('')}</div>`);
}
const KOYO = { 1: ['「今年こそ」の人', '入る人が、少しふえる。つづけるしかけがないと、春には、いなくなる'], 2: ['寒い朝', '朝の会員が、少しへる'], 3: ['引っこし・税金', 'やめる人がふえる。1年ぶんの税金を、まとめてはらう'], 4: ['新しい生活', '入る人が、1年でいちばん多い'], 5: ['連休・消費税', 'あずかった消費税を、国に納める'], 6: ['入る人が多い', '夏の前。雨の日は、空く'], 7: ['夏', '朝の会員がふえる。電気代が、上がる'], 8: ['電気代', '1年で、電気代がいちばん高い'], 9: ['また、入る人', '涼しくなって、「そろそろ」の人が来る'], 10: ['最低賃金', '時給が上がる。給料を、見直す月'], 11: ['消費税', 'あずかった消費税を、国に納める'], 12: ['入る人が、いちばん少ない', 'やめる人は、いちばん多い。来ていない人が、1年の引き落としを、見直す月'] }, ZK = { 3: '税', 5: '税', 11: '税', 10: '賃' };
function koyomi(S) {
  const K = G.SEA, hi = Math.max(...K), m0 = S.m;
  return sec('1年の暦', `<div class="koy">${Array.from({ length: 12 }, (_, i) => { const mo = G.month(m0 + i), own = S.hist.filter(h => h.mo === mo).pop(); return `<div class="${i ? '' : 'on'}" data-tip="${mo}月　${KOYO[mo][1]}|${own ? `この前の${mo}月は、${n0(own.join)}人が入った` : KOYO[mo][0]}"><span><i style="--h:${K[mo - 1] / hi * 100}%"></i></span><b>${mo}<small>月</small></b>${ZK[mo] ? `<s>${ZK[mo]}</s>` : ''}</div>`; }).join('')}</div><p class="ld"><b>${G.month(m0)}月</b>　${KOYO[G.month(m0)][0]}。${KOYO[G.month(m0)][1]}。</p><p class="nt">棒は、入る人の多さのめやす。日本のクラブの、月ごとの会員の動きをもとにした、ゲームの設定です。</p>`);
}
function kon(S, U, ad) {
  const l = last(S), nn = nineOf(S);
  return (S.m < 3 ? tejun(S) : '') + sec('今月のメモ', `<ul class="adv">${ad.slice(0, 6).map(([k, t, a, b]) => `<li class="${k}"><button data-a="go|${a}|${b}">${t}</button></li>`).join('')}</ul>${S.m > 0 ? `<button class="thl" data-a="go|machi|tehon"><b class="n">${nn}<small>／${NINE.length}</small></b><span>うまくいった65軒が、やっていたこと<small>あなたの店は、${NINE.length}個のうち${nn}個。65軒の記事では、平均${NAVG}個</small></span></button>` : ''}`) + trMemo(S)
    + (l ? ichinichi(S) : hikitsugi(S)) + twoBox(S, U) + ima(S) + (l ? sec('通帳', `${cashChart(S)}<p class="nt">点線は、この3か月のペースがつづいた時です。</p>`) : '') + takara(S) + koyomi(S) + factCard('tousan');
}

/* ── ジム：店の決まり ── */
export const ysB = (U, k, t = 'この先3か月を、くらべて見る') => `<button class="sub ysg" data-a="ys|${k}" aria-expanded="${U.ys === k}">${U.ys === k ? 'くらべる表を、しまう' : t}</button>${U.ys === k ? '<div id="ysb"><p class="nt wait">計算しています…</p></div>' : ''}`;
export const P1 = (S, k, L, f = {}) => opt(L.map((x, i) => ({ a: `pol|${k}|${i}`, on: S.pol[k] === i, t: x.n, d: x.d, dis: x.need && !G.can(S, x.need), m: f.m?.(x, i) || '', x: x.need && !G.can(S, x.need) ? `<em class="ned">「${D.NEEDN[x.need]}」が、いる</em>` : '' })));
/* 店の仕事と、手の足り方。何かをふやすと、時間がいる */
const TYN = { front: '受付と見回り', clean: 'そうじ', care: 'マシンの手入れ', koe: '声かけ', off: '事務', onb: 'はじめの4週の伴走', tri: '見学と体験', cls: '教室', per: '1対1' };
export function tema(S) {
  const W = G.work(S), c = W.cov, T = Object.entries(W.ty).filter(x => x[1] > 1).sort((a, b) => b[1] - a[1]), sum = T.reduce((a, x) => a + x[1], 0);
  return `<div class="tem${c < .96 ? ' ng' : ''}"><p><span>いる手</span><b>${n0(W.need)}<small>時間</small></b><span>ある手</span><b>${n0(W.sup)}<small>時間</small></b><em>${c < .8 ? 'まったく足りない' : c < .96 ? '少し足りない' : c < 1.1 ? 'ちょうどよい' : '余裕がある'}</em></p><i class="tb"><u style="--w:${cl(W.sup / Math.max(W.need, W.sup) * 100, 2, 100)}%"></u><s style="--w:${cl(W.need / Math.max(W.need, W.sup) * 100, 2, 100)}%"></s></i><ul>${T.map(([k, v]) => `<li><span>${TYN[k]}</span><i style="--w:${v / T[0][1] * 100}%"></i><b>${n0(v)}</b></li>`).join('')}</ul><p class="nt">1か月の時間です。受付にいるあいだに、そうじや事務もできるので、足した数より、少なくてすみます。</p></div>`;
}
function kimari(S, U) {
  const l = last(S);
  return sec('開ける時間', P1(S, 'open', D.OPEN, { m: x => `${n0(x.hs)}時間` }) + ysB(U, 'open') + factCard('open24'), '', '', '右の数は、1か月に人がいる時間')
    + sec('手の足り方', tema(S), '', 'tema') + sec('そうじ', P1(S, 'sou', D.SOU) + `<dl class="kv mt12"><div><dt>いまのきれいさ</dt><dd>${Math.round(G.goodness(S).clean)}<i>点</i></dd></div><div><dt>マシンの古さ</dt><dd>${Math.round(S.gym.wear)}<small>${S.gym.brk ? `こわれたまま ${n0(S.gym.brk)}台` : 'こわれた物は、なし'}</small></dd></div></dl>` + factCard('souji'))
    + sec('教室', P1(S, 'cls', D.CLS) + (S.pol.cls ? `${h3('教室の時間')}${P1(S, 'clt', D.CLT)}` : '') + `<p class="nt">教室に来る人どうしは、友だちになります。友だちのいる会員は、やめにくくなります。${l && l.bands ? `いま、いちばん空いているのは${D.BAND[l.cr.map((x, i) => [D.OPEN[S.pol.open].b[i] ? x : 9, i]).sort((a, b) => a[0] - b[0])[0][1]]}です。` : ''}</p>` + ysB(U, 'cls') + factCard('tomodachi'))
    + sec('1対1の指導', P1(S, 'per', D.PER) + (l ? `<p class="ld">先月は、${n0(l.sess)}回。1回${n0(l.pp)}円で、売上は${man(l.t2)}でした。</p>` : '') + ysB(U, 'per') + factCard('per_nedan')) + sec('マナー', P1(S, 'man', D.MAN));
}

export const page = (S, U, ad) => { const t = U.tab, s = U.sub[t]; return t === 'kaiin' ? pKaiin(S, U) : t === 'net' ? pNet(S, U) : t === 'hito' ? pHito(S, U) : t === 'machi' ? (s === 'tehon' ? tehon(S, U) : pTown(S, U)) : t === 'okane' ? pOkane(S, U) : s === 'kimari' ? kimari(S, U) : s === 'kata' ? pKata(S, U) : s === 'dougu' ? pDougu(S, U) : kon(S, U, ad || advise(S)); };

/* ── 3つの灯り：1か月・2か月・3か月あとも、持ち上がるか（いまのやり方のまま、運だけ変えて、くり返し計算する） ── */
export function judge(S) {
  const J = JSON.stringify({ ...S, hist: S.hist.slice(-12), log: [], ev: [], news: [] }), N = S.mem.length > 700 ? 4 : 6, ok = [0, 0, 0], fx = G.fixedCost(S); let p = 0, c = 0;
  for (let i = 0; i < N; i++) { const X = JSON.parse(J); X.seed = X.seed + 7919 * (i + 1) | 0; for (let j = 0; j < 3; j++) { if (!X.over) { X.ev = []; G.step(X); } if (X.over ? X.over.why === 'end' : X.cash >= 0) ok[j]++; } p += X.over && X.over.why !== 'end' ? 0 : G.sig((X.cash - X.vat - .15 * fx) / (.42 * fx)); c += X.cash; }
  p /= N; const l = ok.map(x => x >= N * .6), w = l.every(x => x), k = p > .86 ? 0 : p > .64 ? 1 : p > .4 ? 2 : p > .17 ? 3 : 4; return { g: 'ABCDE'[w ? Math.min(k, 1) : Math.max(k, l[2] ? 1 : 2)], l, cash: c / N, p };
}
const JG = { A: ['3つとも、白。らくに上がります', '3か月後も、店を開けている見こみです。つぎの季節の用意が、できます。'], B: ['たぶん、上がります', '悪い月がつづくと、あぶなくなります。いまのうちに、1つ手を打っておきましょう。'], C: ['ひざが、ふるえています', 'つづくか、つぶれるか、半分ずつ。何かを変える時です。'], D: ['いまのままでは、上がりません', 'このままなら、たいてい、シャッターをおろすことになります。'], E: ['床から、浮きません', 'いまのやり方のままでは、3か月もちません。'] };
export function judgeDlg(S, j) {
  const A = advise(S).filter(x => x[0] !== 'good').slice(0, 3);
  return `<div class="sh"><div class="dlg jg" role="dialog" aria-label="3か月先の見こみ"><button class="x" data-a="close" data-f aria-label="とじる">×</button><h2>3か月先まで、持ち上がりますか</h2><div class="l3b">${j.l.map((x, i) => `<span class="${x ? '' : 'x'}"><i></i><b>${i + 1}か月あと</b><small>${x ? '白：お金が、もつ' : '赤：0円より下'}</small></span>`).join('')}</div><p class="big"><em>${j.g}</em>${JG[j.g][0]}</p><p>${JG[j.g][1]}</p><dl class="kv mt12"><div><dt>3か月後の通帳の見こみ</dt><dd class="${j.cash < 0 ? 'r' : ''}">${man(j.cash)}</dd></div></dl>${A.length ? `${h3('灯りを白くするには')}<ul class="adv">${A.map(([k, t, a, b]) => `<li class="${k}"><button data-a="go|${a}|${b}">${t}</button></li>`).join('')}</ul>` : ''}<p class="nt">いまのやり方のまま3か月すすめる計算を、運だけ変えて、何回かくり返した結果です。</p></div></div>`;
}
/* 「もし、今日ぜんいん来たら」 */
export function zeninDlg(S, z) {
  const l = last(S), day = l ? l.vday : S.mem.length * .13, gy = (S.cnt || G.count(S)).gyen;
  return `<div class="sh zn"><div class="dlg" role="dialog" aria-label="もし、今日ぜんいん来たら"><button class="x" data-a="close" data-f aria-label="とじる">×</button><h2>${n0(z.n)}人が、今日、いっぺんに来たら</h2><dl class="kv"><div><dt>マシン1台に</dt><dd>${z.per.toFixed(1)}<i>人が、ならぶ</i></dd></div><div><dt>立っているだけで、いっぱい</dt><dd>${n0(z.max)}<i>人</i></dd></div><div><dt>入れずに外で待つ人</dt><dd class="${z.out ? 'r' : ''}">${n0(z.out)}<i>人</i></dd></div></dl><p class="ld">ふつうの日に来るのは、<b>${n0(day)}人</b>。気持ちよく使えるのは、いちどに${n0(z.cap)}人までです。</p><p>会員の全員が、毎日来ることを、はじめから考えていない。それが、ジムという商売の形です。来ていない人の会費は、いま、ひと月に<b>${man(gy)}</b>。</p><p>でも、その人たちは、いつか気づいて、やめます。来ない人の会費にたよるか、来る人をふやすか。決めるのは、あなたです。</p>${factCard('riyouritsu')}</div></div>`;
}

/* ── 決めた時の、ひとこと ── */
const PS = {
  open: ['10時から21時に、もどした。', '朝7時から、夜11時まで開けることにした。', '夜どおし、開けることにした。灯りが、消えなくなった。', '夜の7時に、閉めることにした。'], sou: ['そうじは、気づいた時に。', '毎日、朝と夜に、そうじをすることにした。', '2時間ごとに、タオルを持って回ることにした。'], cls: ['教室を、やめた。', '週に3本、教室を始めた。', '教室を、週に8本にした。', '教室を、週に16本にした。'], clt: ['教室は、朝と昼を中心に。', '教室は、夜を中心に。'], per: ['1対1の指導を、やめた。', '1対1は、たのまれたら、やることにした。', '1対1に、力を入れることにした。'], man: ['マナーのことは、言わないことにした。', 'かべに、貼り紙をした。', '「もどすの、手伝いますね」と、言うことにした。'],
  ban: ['鍵をわたして、おしまい、にした。', '初日に30分、使い方を説明することにした。', 'はじめの3回は、先生と予約してもらうことにした。', 'はじめの3か月、担当の先生がつくことにした。'], koe: ['声をかけるのを、やめた。', '1週間来ない人に、一言おくることにした。', '1か月来ない人にも、電話することにした。', '来ていない人の全員に、手紙を書くことにした。'], pause: ['お休みの案内を、やめた。', '「やめる前に、お休みもできますよ」と、伝えることにした。'], camp: ['割引の貼り紙を、はがした。', '入会金を、0円にした。', 'はじめの1か月を、0円にした。', '2か月0円の、大きなのぼりを立てた。'], tri: ['見学だけに、した。', '体験を、タダにした。', '体験は、先に2,200円もらうことにした。', 'まず30分、話を聞くことにした。'],
  lock: ['しばりを、なくした。', '3か月は続ける約束に、した。', '半年は続ける約束に、した。', '1年は続ける約束に、した。'], quit: ['やめる時は、店に来て紙に書いてもらう。', 'やめる時は、電話でもよいことにした。', 'やめる手つづきを、スマホで1分にした。'], hiru: ['昼だけの会員を、やめた。', '「昼だけの会員」を、作った。'], u25: ['25歳までの会費を、やめた。', '「25歳までの会費」を、作った。'], kazoku: ['家族の割引を、やめた。', '家族の2人目を、半額にした。'], meet: ['1人ずつ話すのを、やめた。', '毎月、1人ずつと話すことにした。'], mk: ['マケスクで勉強するのを、やめた。', 'マケスクで、集客の勉強を始めた。'], liv: ['家に、月24万円を入れることにした。', '家に入れるお金を、月15万円にした。'],
};
export const polSay = (S, k, n, was) => k === 'teiin' ? (n ? `会員は、${n0(n)}人までにした。` : '定員を、なくした。') : PS[k]?.[n] || '';
export const polNg = (S, k, n) => k === 'open' && +n === 2 ? '「無人で入れるしくみ」がないと、夜どおしは開けられない。' : k === 'cls' ? '教室をひらく先生が、いない。' : 'いまは、えらべない。';
