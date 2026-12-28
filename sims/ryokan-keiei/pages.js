// 宿帳のページ：木札（6つ）・見出し（通帳・体力・今月の予約）・宿・お金。ほかのページは yoyaku-ui / staff / make-ui / town へ
import * as D from './data.js'; import * as G from './engine.js'; import * as Y from './yoyaku.js'; import { advise, standing } from './advise.js'; import { factCard } from './u2.js'; import { band, legend, ahead, sumNt, lackOf, lackN } from './band.js'; import { dishes, yen100, DC } from './lines.js';
import { pYoyaku } from './yoyaku-ui.js'; import { trMemo } from './web-ui.js'; import { pHito } from './staff.js'; import { pMake } from './make-ui.js'; import { nineOf, NAVG } from './tehon.js'; import { pTown, kako } from './town.js';
import { wj, esc, n0, yen, sgn, man, cl, last, dateOf, ymN, sec, h3, PT, ownerFace, src, debtOf, CHC, CHK, CHO, cashChart, spark, NAVY, RED } from './u.js';
export { kako, dishes as dishesOf };
export const TABS = [['yado', '宿'], ['yoyaku', '予約'], ['hito', '人'], ['tsukuri', '宿づくり'], ['machi', '街'], ['okane', 'お金']];

/* ── 宿帳の見出し ── */
export function header(S) {
  const c = S.cash, q = Y.pageFill(S, S.m), n = q.cap || 1, hp = Math.round(S.own.hp), l = last(S);
  return `<button class="hme${hp < 30 ? ' lo' : ''}" data-a="go|hito|me" aria-label="あなたの体力 ${hp}。くわしく見る">${PT(ownerFace(S))}<span>体力<b>${hp}</b><i class="hb0"><i style="--w:${hp}%"></i></i></span></button>
<div class="hca"><small>通帳の残り</small><b id="cashv" class="${c < 0 ? 'r' : ''}">${c < 0 ? '−' : ''}${n0(Math.abs(c))}<i>円</i></b>${S.vat > 1e5 ? `<small class="vt">うち、あずかっている消費税 ${man(S.vat)}</small>` : ''}</div>
<button class="hbo" data-a="go|yoyaku|nedan" aria-label="${G.month(S.m)}月の予約 ${Math.round(q.fill * 100)}パーセント。くわしく見る"><small>${G.month(S.m)}月の予約</small><b>${Math.round(q.fill * 100)}<i>%</i></b><i class="tr">${CHO.map(k => { const v = q.by[CHK.indexOf(k)]; return v ? `<i style="--w:${v / n * 100}%;--c:${CHC[k]}"></i>` : ''; }).join('')}</i></button>`;
}

/* ── 宿 ── */
const did = (S, re) => S.log.some(([, a]) => a[0] === 'pol' && re.test(a[1]));
function tejun(S) {
  const rs = S.loan.hold > S.m, p = G.prinOf({ ...S.loan, hold: 0 }, S.m), L = [
    ['go|yoyaku|michi', '「予約」の札を、めくる', `同じ部屋でも、どの道から来たかで、宿に残るお金がちがいます。どの道に、どれだけ出すか。1つ、決めてみましょう。`, did(S, /^(ota|boost|kai|dai|stock|best|week|fee)$/)],
    ['go|okane|kin|@resche', '「お金」の札で、銀行に相談する', `借りたお金の元金を、1年待ってもらえます。毎月${man(p)}、出ていくお金がへります。`, rs],
    ['next', '「ひと月、宿を開ける」を押す', 'ひと月の夜を、1晩ずつ見ます。灯りのつかなかった部屋は、次の日には、もう売れません。', S.m > 0]];
  return sec('はじめに', `<ol class="tej">${L.map(([a, t, d, ok], i) => `<li class="${ok ? 'ok' : ''}"><button data-a="${a}"><i>${['一', '二', '三'][i]}</i><span><b>${t}</b><small>${d}</small></span>${ok ? '<em>すみ</em>' : ''}</button></li>`).join('')}</ol>`, 'fst');
}
/* 引きついだ日の、宿のようす */
function hikitsugi(S) {
  const L = S.loan, p = G.prinOf(L, S.m), it = L.b * L.r / 12, n = S.inn.rooms, st = S.staff.reduce((a, s) => a + (s.n || 1), 0);
  return sec('引きついだ宿', `<dl class="kv">${[['部屋', `${n}室${S.inn.brk ? `（うち${S.inn.brk}室は、こわれていて使えない）` : ''}`], [L.name, man(L.b)], ['毎月の返済', L.hold > S.m ? `利子だけ ${man(it)}（元金は待ってもらっている）` : `${man(p + it)}（元金 ${man(p)}・利子 ${man(it)}）`], ['働く人', `${st}人`], ['1泊2食', `平日の1人分 ${n0(S.pol.fee)}円`], ['口コミ', `★${S.rev.avg.toFixed(1)}（${n0(S.rev.n)}件）`]].map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('')}</dl><p class="ld">何もしなければ、通帳はあと3か月で、0円になります。${G.dueOf(S) ? `${G.dueOf(S).label}${man(-G.dueOf(S).n)}の、最後の日付が来るからです。` : ''}</p>${factCard('shakkin_ooi')}`);
}
const IX = k => CHK.indexOf(k);
function yoru(S) {
  const l = last(S), cnt = { ...Object.fromEntries(CHK.map(k => [k, l.chN[IX(k)]])), ...sumNt(l) }, K = lackOf(l);
  return sec(`${l.mo}月の夜`, `${band(l.nt, l.m, l.inn.rooms, { R: l })}${legend(cnt)}<p class="ld">開けた${l.open}夜で、${n0(l.nR)}部屋がうまり、${n0(cnt.free)}部屋が売れ残りました。${!K && l.turn > 2 ? `満室の夜には、${n0(l.turn)}部屋ぶんをことわっています。` : ''}</p>${K ? `<p class="wn">手が足りず、1晩に${lackN(K)}しか開けられませんでした。いちばん足りないのは、${D.ROLES[K.role].n}です。${l.turn > 2 ? `開けていれば、あと${n0(l.turn)}部屋は、売れていました。` : ''}<button class="lk" data-a="go|hito|boshu">人をさがす</button></p>` : ''}<p class="nt">1本が、1つの夜。1マスが、1つの部屋です。斜めの線は、休館日。</p>`);
}
const LOBAD = { canc: 1, util: 1, food: 1 }, SUMK = { bath: 1, sat: 1 };
function ima(S) { // いま起きていること（わけのあるものだけ・同じわけは1つに）
  const seen = {}, L = S.mods.filter(x => x.why && x.to > S.m && !seen[x.why] && (seen[x.why] = 1)); if (!L.length) return '';
  return sec('いまの事情', `<ul class="ima">${L.slice(0, 7).map(x => { const good = SUMK[x.k] ? x.v > 0 : LOBAD[x.k] ? x.v < 1 : x.v > 1; return `<li class="${good ? 'g' : 'b'}">${esc(x.why)}<small>あと${ymN(x.to - S.m)}</small></li>`; }).join('')}</ul>`);
}
function takara(S) {
  const st = standing(S), h = S.hist, L = [
    ['go|yoyaku|miru', '常連さん', n0(S.reg.c), '組', `連絡先の分からない人が、ほかに${n0(S.reg.x)}組`, spark(h.map(x => x.reg.c))],
    ['go|yoyaku|miru', '口コミ', S.rev.avg.toFixed(2), '点', `${n0(S.rev.n)}件`, spark(h.map(x => x.rev.avg))],
    ['go|machi|yado', '街での評判', st.rank, '番目', `開いている、おもな宿${st.n}軒の中で`, ''],
    ['go|hito|kata2', '働きやすさ', Math.round(S.wr), '点', '応募する人と、やめる人の数が変わります', '']];
  return sec('宿のたから', `<div class="tak">${L.map(([a, t, v, u, d, s]) => `<button data-a="${a}"><small>${t}</small><b>${v}<i>${u}</i></b>${s}<span>${d}</span></button>`).join('')}</div><p class="nt">お金をはらっても、すぐには買えないもの。つぶれそうな時に、宿を助けてくれます。</p>`);
}
/* 1年の暦：その月に旅館がどれだけうまるか（県の統計をもとにした、この街の数字） */
const KOYO = { 1: ['お正月', '三が日のあとは、1年でいちばん静かな平日がつづく'], 2: ['雪とお湯', '寒い夜ほど、お湯がよろこばれる。燃料のお金は、いちばん高い'], 3: ['春休み', '卒業の旅行。1年ぶんの税金を、まとめてはらう月'], 4: ['新年度', '平日は静か。人を雇いやすい月'], 5: ['大型連休', '連休のあとは、急に空く。あずかった消費税を納める月'], 6: ['梅雨', '平日が空く。工事をするなら、いま'], 7: ['夏休み', '家族づれがふえ始める'], 8: ['お盆', '1年で、いちばん高く売れる夜がつづく'], 9: ['台風', '取り消しが多い。連休だけ、こむ'], 10: ['紅葉', '土曜から先に、うまっていく。最低賃金が上がる月'], 11: ['紅葉', '年配の人の、平日の旅。あずかった消費税を納める月'], 12: ['大みそか', '忘年会と、年こし。大みそかは、ふだんの2倍ほどの値段がつく'] }, ZK = { 3: '税', 5: '税', 11: '税', 10: '賃' };
function koyomi(S) {
  const K = S.mk.kado, hi = Math.max(...K), m0 = S.m;
  return sec('1年の暦', `<div class="koy">${Array.from({ length: 12 }, (_, i) => { const mo = G.month(m0 + i), v = K[mo - 1], own = S.hist.filter(h => h.mo === mo).pop(); return `<div class="${i ? '' : 'on'}" data-tip="${mo}月　${KOYO[mo][1]}|まわりの旅館 ${Math.round(v)}%${own ? `・この宿 ${Math.round(own.occ * 100)}%` : ''}"><span><i style="--h:${v / hi * 100}%"></i>${own ? `<u style="--h:${cl(own.occ * 100 / hi * 100, 0, 128)}%"></u>` : ''}</span><b>${mo}<small>月</small></b><em>${KOYO[mo][0]}</em>${ZK[mo] ? `<s>${ZK[mo]}</s>` : ''}</div>`; }).join('')}</div><p class="ld"><b>${G.month(m0)}月</b>　${KOYO[G.month(m0)][1]}。</p><p class="nt">棒は、まわりの旅館がうまる割合（県の統計をもとに、ゲーム用にならした数字）。${S.hist.length ? '赤い線は、この宿がいちばん新しい年にうまった割合。' : ''}</p>${factCard('kado')}`);
}
function pYado(S, U, ad) {
  const l = last(S);
  return (S.m < 3 ? tejun(S) : '') + sec('帳場のメモ', `<ul class="adv">${ad.slice(0, 5).map(([k, t, a, b]) => `<li class="${k}"><button data-a="go|${a}|${b}">${t}</button></li>`).join('')}</ul>${S.m > 0 ? `<button class="thl" data-a="go|tsukuri|tehon"><i class="an${nineOf(S) > 3 ? ' ok' : ''}"></i><span>うまくいった62軒が、やっていたこと<small>あなたの宿は、9つのうち<b>${nineOf(S)}つ</b>。62軒の平均は${NAVG}個</small></span></button>` : ''}`) + trMemo(S)
    + (l ? yoru(S) : hikitsugi(S)) + sec('先の宿帳', `<p class="ld">来てくれる人が、もう書かれている夜。</p>${ahead(S, 4)}`) + (l ? sec('通帳', `${cashChart(S)}<p class="nt">点線は、この3か月のペースがつづいた時です。</p>`) : '') + ima(S) + takara(S) + koyomi(S) + factCard('takai_akaji');
}

/* ── お金 ── */
const y1 = n => (n < 0 ? '−' : '') + n0(Math.abs(n));
/* 売上100円のうち、何円か。ふつうの旅館とくらべる（実データ） */
const AV = [['働く人', ['jinken'], 29.7, 'jinkenhi'], ['料理の材料', ['shokuzai'], 16, 'zairyou'], ['手数料と、集客', ['tesuryo', 'koukoku'], 12.9, 'tesuuryou'], ['燃料・電気・水道', ['konetsu'], 6, 'konetsu']];
function hikaku(S) {
  const h = S.hist.slice(-12), d = dishes(h), p = k => d.L.filter(x => k.includes(x.k)).reduce((a, x) => a + x.p * 100, 0), R = AV.map(([n, k, v, f]) => ({ n, v, f, o: p(k), c: DC[k[0]] })), hi = Math.max(...R.map(r => Math.max(r.o, r.v)));
  return `${h3('ふつうの旅館とくらべる', `売上100円のうち・${h.length > 11 ? 'この1年' : `この${h.length}か月`}`)}<div class="hik">${R.map(r => `<div><span>${r.n}</span><p class="me"><i style="--w:${r.o / hi * 100}%;--c:${r.c}"></i><b class="${r.o > r.v * 1.18 ? 'r' : ''}">${r.o.toFixed(1)}円</b></p><p class="av"><i style="--w:${r.v / hi * 100}%"></i><b>${r.v.toFixed(1)}円</b>${src(r.f)}</p></div>`).join('')}</div><p class="nt">上の帯が、この宿。下の帯が、調査に答えた旅館の平均です。材料の平均は、宿泊の売上100円に対する数字です。</p>`;
}
function ozen(S) {
  const l = last(S), d = dishes([l]), t = d.L.find(x => x.k === 'tesuryo');
  return sec(`${l.mo}月のお膳`, `<p class="ld">売上を、お膳にならべました。皿がぜんぶ下がったあとに残ったものが、宿のお金です。</p>${yen100(d)}${t.p > .08 ? `<p class="wn">売上100円のうち、${(t.p * 100).toFixed(1)}円が、予約サイトなどの手数料です。<button class="lk" data-a="go|yoyaku|michi">予約の道へ</button></p>` : ''}${hikaku(S)}`);
}
function hyou(S) {
  const l = last(S), dc = l.net + (l.oneoff || 0) + l.ct - l.vatP, pv = S.hist[S.hist.length - 2], lin = (h, k) => h?.line.find(x => x[0] === k)?.[2] || 0, R = (n, a, b, c = '') => `<tr class="${c}"><th scope="row">${n}</th><td class="${a < 0 && c ? 'r' : ''}">${y1(a)}</td><td>${(a / Math.max(1, l.sales) * 100).toFixed(1).replace('-', '−')}</td><td>${pv ? y1(b) : '−'}</td></tr>`;
  const T = [['宿泊', 't1'], ['飲み物と、おみやげ', 't2'], ['日帰りのお湯', 't3'], ['取り消し料', 'cxl']].filter(([, k]) => l[k] > 0 || pv?.[k] > 0);
  return sec('先月のお金', `<div class="twr"><table class="mn"><tr><th></th><th>${l.mo}月（円）</th><th>売上の%</th><th>前の月（円）</th></tr>${T.map(([n, k]) => R(n, Math.round(l[k]), Math.round(pv?.[k] || 0))).join('')}${R('売上', l.sales, pv?.sales || 0, 't')}${l.line.filter(x => x[2] || lin(pv, x[0])).map(([k, n, v]) => R(n, -Math.round(v), -Math.round(lin(pv, k)), k === 'fee' ? 'f' : '')).join('')}${R('宿のもうけ', Math.round(l.oper), Math.round(pv?.oper || 0), 't')}</table></div>
<dl class="flow"><dt>宿のもうけ</dt><dd class="${l.oper < 0 ? 'r' : ''}">${sgn(l.oper)}</dd><dt>借りたお金の、元金を返す</dt><dd>${l.prin ? '−' + n0(l.prin) : '0'}</dd><dt>あなたの生活費</dt><dd>−${n0(l.live)}</dd>${l.tax ? `<dt>もうけへの税金</dt><dd class="r">−${n0(l.tax)}</dd>` : ''}${l.oneoff ? `<dt>そのほかの、急な出入り</dt><dd class="${l.oneoff < 0 ? 'r' : ''}">${sgn(l.oneoff)}</dd>` : ''}<dt>お客さんから、あずかった消費税</dt><dd>${sgn(l.ct)}</dd>${l.vatP ? `<dt>消費税を、国に納めた</dt><dd class="r">−${n0(l.vatP)}</dd>` : ''}<dt class="t">通帳の、${dc < 0 ? 'へった' : 'ふえた'}分</dt><dd class="t ${dc < 0 ? 'r' : ''}">${sgn(dc)}</dd></dl>${l.once?.length ? `<ul class="onc">${l.once.map(([t, v]) => `<li>${esc(t)}<b class="${v < 0 ? 'r' : ''}">${sgn(v)}</b></li>`).join('')}</ul>` : ''}<p class="nt">あずかった消費税は、もうけではありません。5月と11月に、まとめて国に納めます。${S.vat > 1e4 ? `いまの通帳のうち、${man(S.vat)}は、あとで出ていくお金です。` : ''}</p>`);
}
/* 先代が払っていなかった税金（引きついで3か月目の末まで。12回に分けてもらえる） */
function zeiDue(S) {
  const d = G.dueOf(S), w = S.recv.filter(x => /^税金の、分けた分/.test(x.label)); if (!d && !w.length) return '';
  return (d ? `<div class="res due"><p><b>${esc(d.label)}　${man(-d.n)}</b>　${dateOf(d.m)}の末までに、払わなくてはいけません。役所に相談すると、分けて払えます。</p><button class="go" data-a="due"><b>12回に、分けてもらう</b><small>毎月 ${man(-d.n * 1.01 / 12)}ずつ、1年</small></button></div>` : `<p class="ok2">税金を、分けて払っています。毎月${man(-w[0].n)}、<b>あと${w.length}回</b>です。</p>`) + factCard('yuuyo');
}
function kari(S) {
  const L = [S.loan, ...S.loans].filter(x => x.b > 0), hold = S.loan.hold > S.m, can = G.canResche(S), p0 = G.prinOf({ ...S.loan, hold: 0 }, S.m), ys = G.yearSales(S), deb = debtOf(S);
  return sec('借りているお金', (L.length ? `<div class="twr"><table class="ln"><tr><th></th><th>のこり</th><th>利子（年）</th><th>毎月の元金</th></tr>${L.map(x => { const p = G.prinOf(x, S.m), g = Math.max(0, (x.g || 0) - (S.m - (x.t0 ?? S.m))); return `<tr><th scope="row">${esc(x.name)}</th><td>${man(x.b)}</td><td>${(x.r * 100).toFixed(1)}%</td><td>${x.hold > S.m ? `あと${ymN(x.hold - S.m)}、待ってもらう` : g ? `${ymN(g)}後から` : man(p)}</td></tr>`; }).join('')}</table></div>${S.hist.length > 11 && ys ? `<p class="ld">1年の売上の、${(deb / ys).toFixed(1)}倍です。</p>` : ''}` : '<p class="ld">借りているお金は、ありません。</p>')
    + zeiDue(S) + (hold ? `<p class="ok2">元金の返済は、<b>${dateOf(S.loan.hold)}</b>まで待ってもらっています。そのあいだに、もうけの出る宿に。</p>` : can ? `<div class="res"><p>銀行の人は、つぶれた宿からは、返してもらえません。だから、相談に乗ってくれます。</p><button class="go" data-a="resche"><b>元金を、1年待ってもらう</b><small>毎月 ${man(p0)}が、出ていかなくなる</small></button><p class="nt">利子は、はらいつづけます。待ってもらうあいだは、ふつうの借り方では、新しく借りられません。銀行からの見え方は、少し悪くなります。</p></div>` : S.loan.b > 0 && S.flags.rsNo ? '<p class="wn">銀行は、もう待てないと言っています。</p>' : '') + (hold || can ? factCard('matte') : '') + (S.leases.length ? `<p class="nt">毎月の決まった払い：${S.leases.map(x => `${esc(x.n || D.EQUIP[x.k]?.n || 'リース')} 月${n0(x.fee)}円（あと${ymN(Math.max(1, x.to - S.m))}）`).join('、')}</p>` : '') + factCard('kaesu_nen'));
}
const LN = [['family', '親せきに、頭を下げる', '150万円まで。利子はなし。1回だけ'], ['un', '公庫か信用金庫に、もう一度借りる', '年3.85%。6か月ぶんの記録と、最近のもうけで、上限が決まる'], ['biz', 'ビジネスローン', '年14.8%。すぐ借りられる。返すのは、とても大変']];
const kariru = (S, U) => sec('お金を借りる', LN.map(([k, n, d]) => { const m = G.loanMax(S, k), v = U.loan[k] == null ? m : Math.min(m, U.loan[k]); return `<div class="lon"><p><b>${n}</b><small>${d}</small></p>${m > 5e5 && k !== 'family' ? `<input type="range" min="${Math.min(3e5, m)}" max="${m}" step="100000" value="${v}" data-i="brw|${k}" aria-label="借りる額">` : ''}<button class="sub" data-a="loan|${k}" id="b_${k}"${m <= 0 ? ' disabled' : ''}>${m > 0 ? man(v) + 'を借りる' : k === 'family' ? 'もう借りた' : 'いまは借りられない'}</button></div>`; }).join('') + factCard('kinri'));
function zeikin(S) {
  const mo = G.month(S.m), nx = [5, 11].map(t => (t - mo + 12) % 12).sort((a, b) => a - b)[0], t3 = (3 - mo + 12) % 12;
  return sec('税金', `<dl class="kv"><dt>あずかっている消費税</dt><dd><b>${man(S.vat)}</b>　${nx ? `あと${nx}か月で納める` : '今月、納める'}</dd><dt>自由に使えるお金</dt><dd><b class="${S.cash - S.vat < 0 ? 'r' : ''}">${man(S.cash - S.vat)}</b>　通帳から、消費税を引いた分</dd><dt>もうけへの税金</dt><dd>${t3 ? `あと${t3}か月で、3月。${S.tax.prof > 0 ? 'いまのところ、もうけが出ています' : '赤字の年でも、7万円はかかる'}` : '今月'}</dd></dl><p class="nt">消費税は、お客さんから、あずかっているだけのお金です。5月と11月に、まとめて出ていきます。</p>`);
}
function toshi(S) {
  const ys = {}; for (const h of S.hist) { const o = ys[Math.floor(h.m / 12)] ||= { s: 0, n: 0, r: 0, o: 0, f: 0, d: 0, c: 0 }; o.s += h.sales; o.r += h.nR; o.o += h.open * (h.inn.rooms - h.inn.brk); o.f += h.fees; o.d += h.dir * h.nR; o.n += h.net + (h.oneoff || 0); o.c = h.cash; }
  const m0 = v => y1(v / 1e4);
  return sec('通帳の動き', `${cashChart(S, { all: 1 })}<div class="twr"><table class="yt"><tr><th></th><th>売上</th><th>うまった</th><th>直接</th><th>手数料</th><th>残り</th><th>通帳</th></tr>${Object.entries(ys).map(([y, o]) => `<tr><th scope="row">${+y + 1}年目</th><td>${m0(o.s)}</td><td>${Math.round(o.r / Math.max(1, o.o) * 100)}%</td><td>${Math.round(o.d / Math.max(1, o.r) * 100)}%</td><td>${m0(o.f)}</td><td class="${o.n < 0 ? 'r' : ''}">${m0(o.n)}</td><td class="${o.c < 0 ? 'r' : ''}">${m0(o.c)}</td></tr>`).join('')}</table></div><p class="nt">お金は、万円。1年は、4月から3月まで。</p>${factCard('honmou')}${factCard('chiisai_kuroji')}`);
}
const pKin = (S, U) => (last(S) ? ozen(S) : '') + (last(S) ? '' : hikitsugi(S)) + kari(S) + (last(S) ? hyou(S) : '') + kariru(S, U) + zeikin(S) + (last(S) ? toshi(S) : '') + factCard('tousan') + factCard('tousan_wake');

export const page = (S, U, ad) => { const t = U.tab; return t === 'yoyaku' ? pYoyaku(S, U) : t === 'hito' ? pHito(S, U) : t === 'tsukuri' ? pMake(S, U) : t === 'machi' ? pTown(S, U) : t === 'okane' ? pKin(S, U) : pYado(S, U, ad || advise(S)); };

/* ── 玄関の灯り：3か月後も、宿を開けていられそうか ── */
const JG = { A: ['あかるく、ついています', '3か月後も、宿を開けている見こみです。つぎの季節の用意が、できます。'], B: ['たぶん、ついています', '悪い月がつづくと、あぶなくなります。いまのうちに、1つ手を打っておきましょう。'], C: ['風が吹いたら、消えそうです', 'つづくか、つぶれるか、半分ずつ。何かを変える時です。'], D: ['いまにも、消えそうです', 'このままなら、たいてい、のれんをおろすことになります。'], E: ['ほとんど、消えています', 'いまのやり方のままでは、3か月もちません。'] };
export function judgeDlg(S, j) {
  const A = advise(S).filter(x => x[0] !== 'good').slice(0, 3);
  return `<div class="sh"><div class="dlg jg" role="dialog" aria-label="3か月後の見こみ"><h2>3か月後の、玄関の灯り</h2><div class="ands">${Object.keys(JG).map((k, i) => `<span class="and g${k}${k === j.g ? ' on' : ''}" style="--l:${[1, .82, .6, .36, .16][i]}"><i class="fr"><b>${k}</b></i></span>`).join('')}</div><p class="big">${JG[j.g][0]}</p><p>${JG[j.g][1]}</p><dl class="kv"><dt>3か月後の通帳の見こみ</dt><dd><b class="${j.cash < 0 ? 'r' : ''}">${man(j.cash)}</b></dd></dl>${A.length ? `${h3('灯りを、あかるくするには')}<ul class="adv">${A.map(([k, t, a, b]) => `<li class="${k}"><button data-a="go|${a}|${b}">${t}</button></li>`).join('')}</ul>` : ''}<p class="nt">いまのやり方のまま、3か月すすめる計算を、運だけ変えて8回くり返した結果です。</p><p class="mt16"><button class="go" data-a="close" data-f><b>とじる</b></button></p></div></div>`;
}

/* ── 決めた時の、ひとこと ── */
const PS = {
  ota: ['予約サイトから、宿を消した。', '予約サイトに、ふつうにのせた。', 'クーポンとセールの旗を、立てた。'], boost: ['手数料の上乗せを、やめた。', '手数料に、3％を上乗せした。', '手数料に、6％を上乗せした。'],
  kai: ['海外の予約サイトから、宿を消した。', '海外の予約サイトに、のせた。', '海外の予約サイトの、上のほうに出した。'], dai: ['旅行会社に、部屋をあずけるのをやめた。', '旅行会社に、少しだけ部屋をあずけた。', '旅行会社に、たくさん部屋をあずけた。'],
  stock: ['土曜の部屋も、全部出すことにした。', '土曜の部屋は、半分だけ出すことにした。', '土曜の部屋は、自分で売ることにした。'], best: ['公式だけの得を、やめた。', '「公式が、いちばんお得です」と書いた。', '公式は1割お得。貸切のお湯もつけた。'],
  week: ['1年じゅう、ほとんど同じ値段にもどした。', '平日は安く、土曜は高くした。', '毎日、予約の入り方を見て、値段を変えることにした。'], close: ['年中無休にもどした。', '水曜を、休館日にした。', '火曜と水曜を、休館日にした。', '火曜から木曜を、休館日にした。'],
  shift: ['中抜けの働き方に、もどした。', '早番とおそ番に、分けた。'], din: ['夕食は、好きな時間に。', '夕食は、18時と19時だけにした。'], higa: ['日帰りのお湯を、やめた。', '平日の昼だけ、お湯を開けた。', '毎日、日帰りの人にもお湯を開けた。'], mae: ['お金は、帰る日にもらうことにした。', '予約の時に、カードで払ってもらうことにした。'],
  food: ['材料のお金を、おさえることにした。', '材料は、ふつうの物にした。', '地元の、いい物を使うことにした。'], solo: ['ひとり旅の予約を、受けるのをやめた。', 'ひとり旅の人も、泊まれるようにした。'], meet: ['1人ずつ話すのを、やめた。', '毎月、1人ずつと話すことにした。'], mk: ['マケスクで勉強するのを、やめた。', 'マケスクで、集客の勉強を始めた。'],
};
export const polSay = (k, n, was) => k === 'meal' ? `夕食を、「${D.MEAL[n].n}」に変えた。` : PS[k]?.[n] || '';
export const polNg = (S, k, n) => k === 'week' && +n === 2 ? '「宿の台帳ソフト」がないと、毎日は変えられない。' : k === 'meal' ? (D.MEAL[n]?.min > S.inn.rooms ? `バイキングは、${D.MEAL[n].min}室より大きい宿むき。` : D.MEAL[n]?.need ? '食事処が、まだない。「宿づくり」の道具から、工事をたのめる。' : 'いまは、えらべない。') : k === 'boost' ? '予約サイトにのせていないと、上乗せはできない。' : 'いまは、えらべない。';
