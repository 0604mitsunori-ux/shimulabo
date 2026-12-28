// 予約：6本の道（1部屋で、宿にいくら残るか）・土曜の部屋・流れ出た手数料／値段（納得の値段の目もり）・曜日・先の宿帳
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import * as Y from './yoyaku.js'; import { perStay } from './advise.js'; import { factCard, fact } from './u2.js'; import { ahead } from './band.js'; import { pMiru } from './web-ui.js';
import { esc, n0, cl, man, last, dateOf, sec, h3, seg, subs, yearBars, CHC, CHK, CHO, CHS, NAVY, RED, INK, PAPER } from './u.js';
/* 選ぶ所の決まった形：えらび方の列と「この先を、くらべる」 */
export const choose = (S, U, key, t, L, o = {}) => `<div class="cho1">${t ? h3(t, o.s) : ''}${seg(L, S.pol[key], 'pol|' + key, o.c || 'v')}${o.x || ''}${o.no ? '' : `<button class="cmpb" data-a="ys|${key}" aria-expanded="${U.ys === key}">${U.ys === key ? 'くらべる紙を、しまう' : 'この先を、くらべる'}</button>${U.ys === key ? '<div id="ysb" class="ysb"><p class="nt wait">そろばんを、はじいています…</p></div>' : ''}`}</div>`;
const list = L => L.map((x, i) => [i, x.n, x.d]);
const has = (S, k) => !!S.inn.gear[k];

/* ── 予約の道 ── */
const SAY = {
  ota: S => { const r = V.otaRank(S); return S.pol.ota ? `はじめて会う人が、いちばん多く通る道。${r ? `いま、この街の一覧の、上から${r.r}番目に出ています（${r.n}軒中）。` : ''}` : 'いまは、のせていません。はじめて会う人に、見つけてもらいにくくなります。'; },
  kai: S => S.pol.kai ? 'カードの番号が先に入るので、来ない人は少ない。取り消しは、多い。' : 'いまは、のせていません。海外の人は、ここでさがすことが多い。',
  dai: S => S.pol.dai ? '団体と、年配の人が通る道。部屋を先にあずけるので、自分では売れない夜が出る。' : 'いまは、つきあっていません。',
  tel: () => '「あのー、空いてますか」。昼の12時と、夜の9時によく鳴る。引かれるのは、カードで払う時の分だけ。そのかわり、出る人の時間がかかる。',
  hp: S => has(S, 'engine') ? 'カードと、予約のしくみの分だけ。ここから入る予約が、いちばん多く残る。' : S.lv.hp > 0 ? 'ページはあるが、「ご予約はお電話で」のまま。夜中の1時に、だれも予約できない。' : 'ホームページが、ない。',
  joren: S => `連絡先の分かる常連さんが、${n0(S.reg.c)}組。予約サイトから来て、連絡先を知らない人が、${n0(S.reg.x)}組。`,
};
function chCard(S, U, k, q, mx, l) {
  const i = CHK.indexOf(k), op = U.ch === k, off = k === 'ota' ? !S.pol.ota : k === 'kai' ? !S.pol.kai : k === 'dai' ? !S.pol.dai : k === 'hp' ? !has(S, 'engine') : 0, n = l ? l.chN[i] : null, sh = l && l.nR ? n / l.nR : 0, fee = q.g - q.left;
  return `<div class="chc c_${k}${op ? ' op' : ''}${off ? ' off' : ''}" style="--c:${CHC[k]}"><button class="ch0" data-a="ch|${k}" aria-expanded="${op}"><i class="sw"></i><b>${D.CHN[k].n}</b>${l ? `<span class="q">${n0(n)}<small>部屋</small></span><span class="shb"><i style="--w:${sh * 100}%"></i></span>` : '<span class="q"></span><span></span>'}</button>
<div class="mny" data-tip="${esc(D.CHN[k].n)}の1部屋（大人2人・平日）|宿に残る ${n0(q.left)}円／手数料 ${n0(fee)}円"><i class="lf" style="--w:${q.left / mx * 100}%"><b>${n0(q.left)}<small>円</small></b></i>${fee > 1 ? `<i class="fe" style="--w:${fee / mx * 100}%"></i><em>${k === 'tel' || k === 'joren' ? 'カード代' : '手数料'} ${n0(fee)}円</em>` : '<em class="z">手数料なし</em>'}</div>${off ? `<p class="nt ofn">${k === 'hp' ? (S.lv.hp > 3 ? '予約のしくみがありません。ページを見て、電話をくれた人だけです。金額は、しくみをつけた時のめやす。' : 'ホームページがないので、まだ、この道は開いていません。') : k === 'dai' ? 'いまは、つきあっていません。金額は、つきあった時のめやす。' : 'いまは、のせていません。金額は、のせた時のめやす。'}</p>` : ''}${op ? `<div class="cb">${body(S, U, k)}</div>` : ''}</div>`;
}
const body = (S, U, k) => `<p>${SAY[k](S)}</p>` + (k === 'ota' ? choose(S, U, 'ota', '出し方', list(D.OTA)) + (S.pol.ota ? choose(S, U, 'boost', '手数料の上乗せ', list(D.BOOST)) : '') + factCard('fee_zenbu')
  : k === 'kai' ? choose(S, U, 'kai', '出し方', list(D.KAI)) + (S.own.u.eng ? '' : `<p class="nt">写真と、英語の案内がそろうほど、選ばれます。<button class="lk" data-a="go|hito|me">英語の勉強へ</button></p>`) + factCard('fee_kaigai')
  : k === 'dai' ? choose(S, U, 'dai', 'つきあい方', list(D.DAI)) + factCard('dai_heru')
  : k === 'tel' ? factCard('erabu') + ''
  : k === 'hp' ? (has(S, 'engine') ? '' : `<p class="wn">${S.lv.hp > 3 ? '予約のしくみを入れると、この道が開きます。' : 'まず、ホームページがいります。'}<button class="lk" data-a="${S.lv.hp > 3 ? 'go|tsukuri|dougu' : 'open|hp'}">${S.lv.hp > 3 ? '道具へ' : 'ホームページへ'}</button></p>`) + choose(S, U, 'best', '自分のページだけの、得', list(D.BEST)) + choose(S, U, 'mae', '払ってもらう時', list(D.MAE)) + factCard('ni_man')
  : `<p class="nt">連絡先を知っていれば、つぎは直接来てもらえます。LINEと、はがきが、ここにつながります。</p><button class="lk" data-a="open|line">LINEへ</button>　<button class="lk" data-a="open|dm">はがきへ</button>${factCard('joren60')}`);
const GR = [['間に、人が入る道', ['ota', 'kai', 'dai']], ['直接の道', ['hp', 'joren', 'tel']]];
function pMichi(S, U) {
  const l = last(S), P = Object.fromEntries(perStay(S).map(x => [x.k, x])), mx = Math.max(...Object.values(P).map(x => x.g)), h = S.hist.slice(-12), f12 = h.reduce((a, x) => a + x.fees, 0), all = S.hist.reduce((a, x) => a + x.fees, 0), wg = G.wageNow(S, 'naka') * 12 * G.SOC, nn = f12 / h.length * 12 / wg;
  const o = P.ota, hp = P.hp, df = hp.left - o.left;
  return sec('予約の道', `<p class="ld">大人2人・2食つきの1部屋を、平日に売ると、宿にいくら残るか。札にさわると、その道にどれだけ出すかを決められます。</p>${GR.map(([t, K]) => `<div class="chg"><h3><span>${t}</span></h3>${K.map(k => chCard(S, U, k, P[k], mx, l)).join('')}</div>`).join('')}<p class="nt">手数料の割合は、公開された資料の幅から決めた、めやすです。</p>`)
    + (h.length ? sec('流れた湯', `<div class="lost"><small>${h.length > 11 ? 'この1年' : `この${h.length}か月`}で、宿の外へ流れた手数料</small><b>${man(f12)}</b>${nn > .15 ? `<p>1年に直すと、仲居さん${nn < 1 ? `の、${Math.round(nn * 12)}か月ぶんの給料` : `${nn.toFixed(1)}人ぶんの、1年の給料`}です。${S.hist.length > 12 ? `引きついでから、ぜんぶで<b class="nw">${man(all)}</b>。` : ''}</p>` : ''}</div>${h.length > 1 ? yearBars(h.map(x => ({ n: `${x.mo}月`, b: x.fees, v: `${man(x.fees)}（売上の${(x.fees / Math.max(1, x.sales) * 100).toFixed(1)}%）`, tip: dateOf(x.m), c: RED })), { h: 122, f: v => n0(v / 1e4) + '万', t: '月ごとの、手数料' }) : ''}${h.length > 1 ? dirLine(h) : ''}`) : '')
    + sec('土曜の部屋', `<p class="ld">土曜は、どの道からでも来てくれます。手数料をはらう道に、何部屋わけますか。</p>${choose(S, U, 'stock', '', list(D.STOCK))}${factCard('komuhi')}`)
    + sec('予約の数字', ['ota_wari', 'hp_dake', 'hp_11nen', 'chokusetsu_1nen'].map(k => factCard(k)).join(''));
}
/* 月ごとの、直接の予約の割合（道ごとに積む） */
function dirLine(h) {
  const W = 470, H = 118, L = 44, B = 22, T = 8, w = (W - L - 6) / h.length, bw = Math.min(26, w - 5); let g = ''; for (const v of [0, 50, 100]) { const y = T + (1 - v / 100) * (H - T - B); g += `<line x1="${L}" x2="${W - 6}" y1="${y}" y2="${y}" stroke="${v ? '#d9cbb2' : INK}"/><text x="${L - 6}" y="${y + 4}" text-anchor="end">${v}%</text>`; }
  h.forEach((x, i) => { let y = H - B; const X = L + w * i + (w - bw) / 2; g += `<g data-tip="${dateOf(x.m)}|${CHO.filter(k => x.chN[CHK.indexOf(k)]).map(k => `${CHS[k]}${Math.round(x.chN[CHK.indexOf(k)] / Math.max(1, x.nR) * 100)}%`).join('・')}"><rect x="${X}" y="${T}" width="${bw}" height="${H - T - B}" fill="#e9dfcc"/>`; for (const k of CHO) { const q = x.nR ? x.chN[CHK.indexOf(k)] / x.nR * (H - T - B) : 0; if (q < .5) continue; y -= q; g += `<rect x="${X}" y="${y.toFixed(1)}" width="${bw}" height="${Math.max(.5, q - 1).toFixed(1)}" fill="${k === 'joren' ? '#b9a57f' : CHC[k]}"/>`; } g += `</g><text x="${X + bw / 2}" y="${H - 6}" text-anchor="middle">${x.mo}月</text>`; });
  return h3('どの道から来た？', '月ごとの割合') + `<div class="fig"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="月ごとの、予約の道の割合">${g}</svg></div><ul class="lgn sm">${CHO.map(k => `<li><i style="background:${k === 'joren' ? '#b9a57f' : CHC[k]}"></i>${CHS[k]}</li>`).join('')}</ul>`;
}

/* ── 値段 ── */
export const feeSay = (S, v) => { const r = v / G.fairP(S), p = Math.round(Math.abs(r - 1) * 100); return r > 1.16 ? `宿の値打ちより、${p}％高い。帰ったあとの口コミに、出ます。` : r > 1.05 ? `宿の値打ちより、${p}％高い。` : r >= .95 ? '宿の値打ちと、つりあっています。' : r > .86 ? `宿の値打ちより、${p}％安い。うまりますが、残りが少なくなります。` : `宿の値打ちより、${p}％安い。うまっても、残りません。`; };
export const feeTable = S => ['平日', '休みの前の日', '連休・お盆・正月'].map((t, i) => { const p = G.R100(Y.priceAt(S, i)); return `<div><small>${t}</small><b>${n0(p)}<i>円</i></b><span>2人で ${n0(p * 2)}円</span></div>`; }).join('');
/* もとの値段と、じっさいに売る値段がちがうわけ */
const pc = v => `${v > 1 ? '＋' : '−'}${Math.round(Math.abs(v - 1) * 100)}％`, why2 = S => { const m = D.MEAL[S.pol.meal], w = D.WEEK[S.pol.week].k[0], L = [...(Math.abs(m.p - 1) > .004 ? [`${m.n}の分（${pc(m.p)}）`] : []), ...(Math.abs(w - 1) > .004 ? [`平日の分（${pc(w)}）`] : [])]; return `<p class="nt">上の3つが、じっさいに売る値段です。${L.length ? `平日は、もとの値段に、${L.join('と、')}を入れています。` : ''}</p>`; };
const range = S => { const f = G.fairP(S); return [Math.max(4000, G.R100(Math.min(f * .55, S.pol.fee))), Math.min(80000, G.R100(Math.max(f * 1.65, S.pol.fee)))]; };
/* 値段の目もり：納得の値段と、まわりの宿の値段（点） */
function scale(S) {
  const [lo, hi] = range(S), W = 470, H = 92, L = 12, X = v => L + (v - lo) / (hi - lo) * (W - L * 2), f = G.fairP(S), rv = V.open(S).map(r => ({ r, p: G.R100(G.FEE0 * S.mk.kp * r.pr * G.infl(S.m, G.PUP)) })).filter(x => x.p >= lo && x.p <= hi), st = hi - lo > 30000 ? 10000 : hi - lo > 14000 ? 5000 : 2000; let g = '';
  for (let v = Math.ceil(lo / st) * st; v <= hi; v += st) g += `<path d="M${X(v).toFixed(1)} 52v8" stroke="#9c8a74"/><text x="${X(v).toFixed(1)}" y="75" text-anchor="middle">${n0(v / 1000)}千円</text>`;
  const col = {}; for (const x of rv) { const k = Math.round(X(x.p) / 9), j = col[k] = (col[k] || 0) + 1; g += `<circle cx="${X(x.p).toFixed(1)}" cy="${46 - (j - 1) * 8.500}" r="4" fill="#8b7a68" stroke="${PAPER}" stroke-width="1.500" data-tip="${esc(x.r.n)}|平日の1人分 ${n0(x.p)}円"/>`; }
  return `<div class="fig scl"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="納得の値段は、およそ${n0(G.R100(f))}円"><rect x="${X(Math.max(lo, f * .95)).toFixed(1)}" y="20" width="${(X(Math.min(hi, f * 1.05)) - X(Math.max(lo, f * .95))).toFixed(1)}" height="33" fill="#cfe3dc"/><line x1="${L}" x2="${W - L}" y1="53" y2="53" stroke="${INK}" stroke-width="1.500"/><path d="M${X(f).toFixed(1)} 18v35" stroke="${NAVY}" stroke-width="2"/><text x="${cl(X(f), 60, W - 60).toFixed(1)}" y="13" text-anchor="middle" class="k" fill="${NAVY}">納得の値段 ${n0(G.R100(f))}円</text>${g}</svg></div>`;
}
function pNedan(S, U) {
  const [lo, hi] = range(S), f = S.pol.fee, q = G.goodness(S), up = S.m - (S.flags.up ?? -99);
  return sec('1泊の値段', `<p class="ld">平日・大人1人・2食つきの、もとになる値段。</p><p class="price"><b id="ctv">${n0(f)}<i>円</i></b><span id="cts">${feeSay(S, f)}</span></p>${scale(S)}<input type="range" class="fee" min="${lo}" max="${hi}" step="100" value="${f}" data-i="fee" aria-label="1泊の値段"><p class="nt">緑の帯が、この宿の値打ちとつりあう所。点は、まわりの宿です。値打ちは、部屋・お湯・料理・もてなし・口コミ・宿の型で、上がっていきます。${up < 3 ? '<b>いま、上げたばかりです。常連さんが、おどろいています。</b>' : ''}</p><div class="kv3" id="feet">${feeTable(S)}</div>${why2(S)}<button class="cmpb" data-a="ys|fee" aria-expanded="${U.ys === 'fee'}">${U.ys === 'fee' ? 'くらべる紙を、しまう' : '上げたら、下げたら、どうなる？'}</button>${U.ys === 'fee' ? '<div id="ysb" class="ysb"><p class="nt wait">そろばんを、はじいています…</p></div>' : ''}`)
    + sec('宿の値打ち', `<div class="mts">${[['部屋', q.room], ['お湯', q.bath], ['料理', q.food], ['もてなし', q.omo], ['きれいさ', q.clean]].map(([t, v]) => `<span class="mt">${t}<b>${Math.round(v)}</b><i style="--w:${cl(v, 0, 100)}%"></i></span>`).join('')}<span class="mt">口コミ<b>${S.rev.avg.toFixed(2)}</b><i style="--w:${cl((S.rev.avg - 2.5) / 2.5 * 100, 0, 100)}%"></i></span></div>${factCard('itten')}`)
    + sec('曜日と季節', choose(S, U, 'week', '', D.WEEK.map((x, i) => [i, x.n, x.d, x.need && !G.can(S, x.need) && S.pol.week !== i])) + (G.can(S, 'pms') ? '' : `<p class="nt">毎日変えるには、「宿の台帳ソフト」がいります。<button class="lk" data-a="go|tsukuri|dougu">道具へ</button></p>`) + factCard('maishuu') + factCard('oomisoka'))
    + sec('先の宿帳', `<p class="ld">今月から先の夜に、もう書かれている予約。</p>${ahead(S, 4)}${factCard('neage_81')}`);
}
export const pYoyaku = (S, U) => { const s = U.sub.yoyaku; return subs('sub', s, [['michi', '予約の道'], ['nedan', '値段'], ['miru', '見つけてもらう']]) + (s === 'nedan' ? pNedan(S, U) : s === 'miru' ? pMiru(S, U) : pMichi(S, U)); };
