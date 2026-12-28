// だれの店か（型を1つに決めて、育てる・店の名前） ／ 道具と工事（いまのお金で・リースで・借りて）
import * as D from './data.js'; import * as G from './engine.js'; import { factCard } from './u2.js'; import { renameBox } from './name-ui.js';
import { esc, n0, man, cl, sec, h3, PT, ymN, last } from './u.js';

/* ── だれの店か ── */
const KF = { hatsu: 'jo_5', josei: 'ri_5', omo: 'jo_4', asa: 'jo_1', kids: 'mi_1', koshi: 'ri_3', pila: 'ri_4', kaisha: 'pa_3', mujin: 'mb_5' };
const NEED = { ban2: 'go|kaiin|tsuzuku|ban', clean: 'go|mise|kimari', rack: 'go|mise|dougu', cls: 'go|mise|kimari', asa: 'go|mise|kimari', kids: 'go|mise|dougu', kobeya: 'go|mise|dougu', sen: 'go|hito|boshu', pila: 'go|mise|dougu', hojin: 'go|net|shikake|hojin', open24: 'go|mise|kimari', cam: 'go|mise|dougu' };
const needs = (S, k) => `<ul class="nd">${D.KATA[k].need.map(n => G.can(S, n) ? `<li class="ok">${D.NEEDN[n]}</li>` : `<li><button class="lk" data-a="${NEED[n]}">${D.NEEDN[n]}</button></li>`).join('')}</ul>`;
const who = K => Object.entries(K.k).filter(x => x[1] > 1.2).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([k, v]) => k === 'kodomo' ? D.KIND[k].s : `${D.KIND[k].s} ${v}倍`).join('・'), less = K => Object.entries(K.k).filter(x => x[1] < .66).sort((a, b) => a[1] - b[1]).slice(0, 2).map(([k]) => D.KIND[k].s).join('・');
function kataCard(S, k) {
  const K = D.KATA[k], on = S.pol.kata === k, ok = G.kataOK(S, k), poor = S.cash < K.cost, pp = Math.round((K.p - 1) * 100);
  return `<div class="ktc${on ? ' on' : ok ? ' ok' : ''}">${PT(KF[k], 'l')}<div class="x"><h4>${K.n}</h4><p>${K.d}</p><ul class="kw"><li><i>ふえる人</i>${who(K)}</li>${less(K) ? `<li><i>へる人</i>${less(K)}</li>` : ''}<li><i>会費</i>${pp ? `${pp < 0 ? '−' : '＋'}${Math.abs(pp)}％まで` : 'いまのまま'}</li></ul>${on ? `<span class="mt">街での、知られ方<b>${Math.round(S.kt)}</b><i style="--w:${cl(S.kt, 0, 100)}%"></i></span>${ok ? '' : `<p class="wn">用意が、くずれています。知られ方が、毎月下がっています。</p>${needs(S, k)}`}<button class="lk" data-a="kata|${k}">やめて、「だれでも」の店にもどす</button>` : `${needs(S, k)}<button class="sub" data-a="kata|${k}"${ok && !poor ? '' : ' disabled'}>${ok ? poor ? `用意のお金（${man(K.cost)}）が、たりない` : `この店になる<small>用意に ${man(K.cost)}</small>` : 'まだ、用意がたりない'}</button>`}</div></div>`;
}
export function pKata(S, U) {
  const c = S.pol.kata, ord = k => k === c ? 0 : G.kataOK(S, k) ? 1 : 2;
  return sec('だれの店にしますか', `<p class="ld">${c ? `いまは、「${D.KATA[c].s}」です。` : 'いまは、「だれでも、どうぞ」の店。だから、値段と近さでしか、くらべてもらえません。'}1つに決めると、その人たちが遠くからでも来て、つづきやすくなります。街に知られるまでは、2年ほどかかります。</p>${factCard('shiboru')}${Object.keys(D.KATA).sort((a, b) => ord(a) - ord(b)).map(k => kataCard(S, k)).join('')}`) + sec('店の名前', renameBox(S, U), '', 'namae');
}

/* ── 道具と工事 ── */
const WHY = { max: 'もう、できる所はない', koji: '入れかえの最中', need: '先に、教室の部屋がいる', no: '' };
export function item(S, id, x = '') {
  const E = D.EQUIP[id], ng = G.eqOK(S, id), have = ng === 'have', c = G.price4(S, id), sb = G.subOf(S, id), ln = c > 1e6 ? G.loanMax(S, 'setsu') : 0, k = S.koji.find(z => z.k === id && z.to > S.m), ls = S.leases.find(z => z.k === id), poor = S.cash < c;
  return `<div class="itm${have ? ' done' : k ? ' on' : ''}"><p><b>${E.n}</b><small>${E.d}</small>${x}<span>${have || ng === 'max' ? '' : `${man(c)}${sb ? `（8か月後に、補助金が${man(sb)}もどる）` : ''}`}${E.keep ? `${have || ng === 'max' ? '' : '・'}毎月 ${n0(E.keep)}円` : ''}</span></p>${have ? `<em>${ls ? `リース中<small>月 ${n0(ls.fee)}円</small>` : 'ある'}</em>` : ng ? `<em class="z">${id === 'repair' ? 'たまった修理は、ない' : k ? `あと${ymN(k.to - S.m)}` : WHY[ng]}</em>` : `<div class="f"><button class="sub" data-a="eq|${id}|"${poor ? ' disabled' : ''}>${poor ? `いまは買えない<small>通帳のお金がたりない</small>` : `買う<small>${man(c)}をはらう</small>`}</button>${E.lease ? `<button class="sub" data-a="eq|${id}|lease">リースで入れる<small>月${n0(G.leaseFee(c))}円を5年</small></button>` : ''}${ln >= c ? `<button class="sub" data-a="eq|${id}|loan">借りて入れる<small>月およそ${man(c / 84 + c * .036 / 12)}を7年</small></button>` : ''}</div>`}</div>`;
}
const af = (S, p) => { const a = G.R100(G.fairP(S)), b = G.R100(G.fairP({ ...S, wk: null, gym: { ...S.gym, ...p } })); return Math.abs(b - a) > 60 ? `<span class="af">見合う会費 ${n0(a)}円<u></u><b>${n0(b)}円</b></span>` : ''; };
export function pDougu(S, U) {
  const g = S.gym, V = D.LEVELS[g.lv], N = D.LEVELS[g.lv + 1], q = G.goodness(S), lm = S.leases.reduce((a, l) => a + l.fee, 0), L = k => k.map(x => item(S, x)).join('');
  const T = [['マシン', q.mach], ['きれいさ', q.clean], ['先生', q.coach], ['ふんいき', q.atm], ['すいている', q.space]];
  return sec('いまの店の力', `<p class="ld"><b>${V.n}</b>。${V.d}</p><div class="mts">${T.map(([t, v]) => `<span class="mt${v < 40 ? ' bad' : v > 70 ? ' ok' : ''}">${t}<b>${Math.round(v)}</b><i style="--w:${cl(v, 0, 100)}%"></i></span>`).join('')}</div><dl class="kv mt12"><div><dt>広さ</dt><dd>${n0(g.tsubo)}<i>坪</i></dd></div><div><dt>マシン</dt><dd>${n0(g.mach)}<i>台</i>${g.brk ? `<small>うち${n0(g.brk)}台が、止まっている</small>` : ''}</dd></div><div><dt>マシンの古さ</dt><dd>${Math.round(g.wear)}<small>100に近いほど、こわれやすい</small></dd></div><div><dt>リースのお金</dt><dd>${lm ? man(lm) : '0円'}<i>／月</i></dd></div></dl>${G.hojoOn(S) ? `<p class="ok2">補助金に、えらばれています。あと${man(S.flags.hojoN)}ぶんまで使えます。</p>` : ''}`)
    + sec('直す・入れかえる', item(S, 'repair', af(S, { wear: Math.max(8, g.wear - 32), brk: 0 })) + (N ? item(S, 'renew', `<span class="af">${V.n}<u></u><b>${N.n}</b></span>${af(S, { lv: g.lv + 1, wear: Math.max(5, g.wear - (g.lv > 0 ? 44 : 22)), brk: 0 })}`) : '') + factCard('mashin'))
    + sec('人をよべる物', L(['rack', 'run', 'studio', 'pila', 'kids', 'kobeya']) + factCard('pila')) + sec('長くいたくなる物', L(['plant', 'shower', 'sauna', 'kiroku']) + factCard('erabu'))
    + sec('夜と安全', L(['kagi', 'cam', 'aed']) + factCard('aed')) + sec('建物', L(['gaikan', 'floor', 'led']) + factCard('denki'));
}
