// 宿づくり：どんな人の宿か（型）・食事・日帰り・宿の名前／部屋と工事（間取り・古さ・部屋をへらす）／道具（予約・お湯・食事・燃料・寮）
import * as D from './data.js'; import * as G from './engine.js'; import { factCard } from './u2.js'; import { choose } from './yoyaku-ui.js'; import { renameBox } from './name-ui.js'; import { tehon } from './tehon.js';
import { esc, n0, man, cl, sec, h3, subs, PT, ymN } from './u.js';
const L = k => D[k].map((x, i) => [i, x.n, x.d]);

/* ── どんな人の宿か ── */
const KF = { kodomo: 'ga_7', hitori: 'ga_3', inu: 'mc_1', ryori: 'sk_0', roten: 'ga_0', tabi: 'ga_4', toji: 'ga_2', dare: 'mt_4' };
const NEED = { kashi: ['貸切風呂', 'go|tsukuri|dougu'], solo: ['ひとり旅を受ける', 'pol|solo|1'], repair: ['古さを45より下に', 'go|tsukuri|heya'], food2: ['材料に、いい物を使う', 'pol|food|2'], rot4: ['露天風呂つきの部屋', 'go|tsukuri|heya'], eng: ['海外の人の、むかえ方の勉強', 'go|hito|me'], barrier: ['段差のない部屋', 'go|tsukuri|heya'] };
const needs = (S, k) => `<ul class="nd">${D.KATA[k].need.map(n => { const ok = G.can(S, n), [t, a] = NEED[n], x = n === 'rot4' ? `を${Math.ceil(Math.max(4, S.inn.rooms * .25))}つ` : ''; return `<li class="${ok ? 'ok' : ''}">${ok ? `<b>${t}${x}</b>` : `<button class="lk" data-a="${a}">${t}${x}</button>`}</li>`; }).join('')}</ul>`;
const who = K => Object.entries(K.seg).filter(x => x[1] > 1.3).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${D.SEG[k].n} ${v}倍`).join('・');
function kataCard(S, k) {
  const K = D.KATA[k], on = S.pol.kata === k, ok = G.kataOK(S, k), poor = S.cash < K.cost, pp = Math.round((K.p - 1) * 100);
  return `<div class="ktc${on ? ' on' : ok ? ' ok' : ''}">${PT(KF[k], 'l')}<div class="x"><h4>${K.n}</h4><p>${K.d}</p><p class="nt">来る人：${who(K)}　値打ち：${pp < 0 ? '−' : '＋'}${Math.abs(pp)}%</p>${on ? `<span class="mt">知られ方<b>${Math.round(S.kt)}</b><i style="--w:${cl(S.kt, 0, 100)}%"></i></span>${ok ? '' : `<p class="wn">用意が、くずれています。知られ方が、毎月下がっています。</p>${needs(S, k)}`}<button class="lk" data-a="kata|${k}">やめて、「だれでも」の宿にもどす</button>` : `${needs(S, k)}<button class="sub" data-a="kata|${k}"${ok && !poor ? '' : ' disabled'}>${ok ? poor ? `用意のお金（${man(K.cost)}）が、たりない` : `この宿になる<small>用意に ${man(K.cost)}</small>` : 'まだ、用意がたりない'}</button>`}</div></div>`;
}
function kata(S, U) {
  const K = Object.keys(D.KATA), c = S.pol.kata, ord = k => k === c ? 0 : G.kataOK(S, k) ? 1 : 2, me = D.MEAL;
  return sec('だれの宿か', `<p class="ld">${c ? `いまは、「${D.KATA[c].s}」です。` : 'いまは、「だれでも」の宿。だから、値段でしかくらべてもらえません。'}1つに決めると、その人たちが遠くからでも来てくれて、値段も通るようになります。知られるまでは、2年ほどかかります。</p>${[...K].sort((a, b) => ord(a) - ord(b)).map(k => kataCard(S, k)).join('')}${factCard('kata_inu')}${factCard('kata_dare')}${factCard('joren60')}`)
    + sec('食事', `${choose(S, U, 'meal', '食べる所', Object.entries(me).map(([k, x]) => [k, x.n, x.d, S.pol.meal !== k && ((x.need && !G.can(S, x.need)) || (x.min && S.inn.rooms < x.min))]))}${G.can(S, 'shokuji') ? '' : '<p class="nt">食事処は、使っていない宴会場を直して作ります。<button class="lk" data-a="go|tsukuri|dougu">道具へ</button></p>'}${choose(S, U, 'food', '材料', L('FOOD'))}${factCard('erabu')}${factCard('heyashoku20')}`)
    + sec('ひとり旅', `${choose(S, U, 'solo', '', [[0, '2人から受ける', '部屋が1つうまるなら、2人のほうが売上は大きい'], [1, '1人でも、泊まれる', '平日に来てくれる。夕食を運ぶ手間は、2人とあまり変わらない']], { no: 1 })}${factCard('darede')}`)
    + sec('日帰り', `${choose(S, U, 'higa', '', L('HIGA'))}`) + sec('宿の名前', renameBox(S, U));
}

/* ── 部屋と工事 ── */
const af = (S, p) => G.R100(G.fairP({ ...S, inn: { ...S.inn, ...p } }));
const nedan = (S, p) => { const a = G.R100(G.fairP(S)), b = af(S, p); return Math.abs(b - a) > 99 ? `<span class="af">納得の値段　${n0(a)}円 <u></u> <b>${n0(b)}円</b></span>` : ''; };
/* 工事・道具の1枚：いまのお金で／リースで／借りて */
const WHY = { max: 'もう、できる所はない', koji: '工事の最中', small: '部屋の少ない宿には、向かない', need: 'さきに、ホームページがいる' };
export function item(S, id, x = '') {
  const E = D.EQUIP[id], ng = G.eqOK(S, id), have = ng === 'have', c = G.price4(S, id), sb = G.subOf(S, id), ln = c > 1.5e6 ? G.loanMax(S, 'setsu') : 0, kp = E.keep ? G.R100(E.keep * Math.pow(S.inn.rooms / 15, .4)) : 0, k = S.koji.find(z => z.k === id && z.to > S.m), ls = S.leases.find(z => z.k === id), poor = S.cash < c;
  return `<div class="itm bg${have ? ' done' : k ? ' on' : ''}"><p><b>${E.n}</b><small>${E.d}</small>${x}<span>${have ? '' : ng === 'max' ? '' : `${man(c)}${sb ? `（あとで、補助金が${man(sb)}もどる）` : ''}`}${kp ? `${have ? '' : '・'}毎月 ${n0(kp)}円` : ''}</span></p>${have ? `<em>${ls ? `リース中<small>月 ${n0(ls.fee)}円</small>` : 'ある'}</em>` : ng ? `<em class="z">${id === 'repair' && ng === 'max' ? 'たまった修理は、ない' : k ? `工事中。あと${ymN(k.to - S.m)}` : WHY[ng]}</em>` : `<div class="f"><button class="sub" data-a="eq|${id}|"${poor ? ' disabled' : ''}>${poor ? '通帳のお金では、たりない' : `${man(c)}を、はらう`}</button>${E.lease ? `<button class="sub" data-a="eq|${id}|lease">リースで入れる<small>月 ${n0(G.leaseFee(c))}円を、6年</small></button>` : ''}${ln >= c ? `<button class="sub" data-a="eq|${id}|loan">借りて、たのむ<small>月 およそ${man(c / 180 + c * .034 / 12)}を、15年</small></button>` : ''}</div>`}</div>`;
}
function heya(S, U) {
  const i = S.inn, n = i.rooms, V = D.LEVELS[i.lv], N = D.LEVELS[i.lv + 1], less = 12 - (S.m - (S.flags.less ?? -99)), sq = i.rot + 2;
  return sec('いまの部屋', `<div class="hym${n > 34 ? ' big' : ''}" role="img" aria-label="部屋は${n}室。露天風呂つき${i.rot}室、使えない部屋${i.brk}室">${Array.from({ length: n }, (_, k) => `<i class="${k < i.brk ? 'x' : k >= n - i.rot ? 'r' : 'l' + i.lv}"></i>`).join('')}</div><ul class="lgn sm"><li><i class="q l${i.lv}"></i>${V.n} ${n - i.rot - i.brk}室</li>${i.rot ? `<li><i class="q r"></i>露天風呂つき ${i.rot}室</li>` : ''}${i.brk ? `<li><i class="q x"></i>売れない部屋 ${i.brk}室</li>` : ''}</ul><p class="ld">${V.d}</p><div class="mts"><span class="mt${i.wear > 60 ? ' lo' : ''}">建物の古さ<b>${Math.round(i.wear)}</b><i style="--w:${cl(i.wear, 0, 100)}%"></i></span><span class="mt${i.dirt > 45 ? ' lo' : ''}">そうじの、行きとどかない所<b>${Math.round(i.dirt)}</b><i style="--w:${cl(i.dirt, 0, 100)}%"></i></span></div>${G.hojoOn(S) ? `<p class="ok2">補助金に、えらばれています。あと${man(S.flags.hojoN)}ぶんまで使えます。</p>` : ''}`)
    + sec('直す', item(S, 'repair', nedan(S, { wear: Math.max(6, i.wear - 36) })) + (N ? item(S, 'renew', `<span class="af">${V.n} <u></u> <b>${N.n}</b></span><small>${N.d}</small>${nedan(S, { lv: i.lv + 1, wear: Math.max(4, i.wear - 26) })}`) : '') + item(S, 'rot', `<span class="af">露天風呂つき　${i.rot}室 <u></u> <b>${sq}室</b></span>${nedan(S, { rot: sq })}`) + factCard('naosu_mannaka') + factCard('roten_1shitsu') + factCard('kata_roten'))
    + sec('だれもが使える', ['bed', 'barrier', 'gaikan', 'taishin'].map(k => item(S, k)).join('') + factCard('taishin'))
    + sec('部屋をへらす', `<p class="ld">こわれた部屋や、使わない部屋を、売るのをやめる。そうじと修理の手が、残った部屋にまわります。もとには、もどせません。</p><div class="f">${[1, 2, 3].map(k => `<button class="sub" data-a="less|${k}"${n - k < 6 || less > 0 ? ' disabled' : ''}>${k}室へらす<small>${n}室 → ${n - k}室</small></button>`).join('')}</div>${less > 0 ? `<p class="nt">部屋をへらせるのは、1年に1回。あと${less}か月。</p>` : ''}${factCard('naosu_mainen')}`);
}

/* ── 道具 ── */
const dougu = S => sec('予約と帳場', ['engine', 'pms', 'sc', 'check'].map(k => item(S, k)).join('') + factCard('fee_hp') + factCard('maishuu'))
  + sec('お湯', ['kashi', 'sauna'].map(k => item(S, k)).join('') + factCard('irezumi')) + sec('食事を運ぶ', ['shokuji', 'robo'].map(k => item(S, k)).join(''))
  + sec('燃料と電気', ['boiler', 'led'].map(k => item(S, k)).join('') + factCard('konetsu')) + sec('働く人に', item(S, 'dorm'));

export const pMake = (S, U) => { const s = U.sub.tsukuri; return subs('sub', s, [['kata', 'だれの宿か'], ['heya', '部屋と工事'], ['dougu', '道具'], ['tehon', 'お手本']]) + (s === 'heya' ? heya(S, U) : s === 'dougu' ? dougu(S) : s === 'tehon' ? tehon(S, U) : kata(S, U)); };
