// 腕のページ：できる技（3Dの髪で見せる）・体力の内わけ・休む・人がら・講習・毎月つづけるもの
import * as D from './data.js'; import * as G from './engine.js'; import { factCard } from './u2.js';
import { esc, n0, yen, man, cl, last, PT, ownerFace, seg, h2, ymN } from './u.js'; import { SCI } from './tress.js';
export const stp = (v, a, d) => `<span class="stp"><button data-a="${a}|${-d}" aria-label="へらす">−</button><b>${v}</b><button data-a="${a}|${d}" aria-label="ふやす">＋</button></span>`;
/* 技の見本：色は、その技の髪の色 */
const HUE = { cut: '#4a3230', color: '#b4552d', treat: '#5b2a3a', spa: '#6f7370', kami: '#3a2326', shuku: '#211a24', high: '#b9ada2', digi: '#a5596a', mens: '#5d5148', lash: '#2f2730', kituke: '#7a2f3c' };
const priceOf = (S, k) => { const l = last(S), n = l?.mN?.[k], v = l?.menu?.[k]; return n >= 1 && v ? Math.round(v / n / 100) * 100 : Math.round(D.MENU[k].price * S.mk.ub * Math.pow(S.mk.kc, .6) * Math.pow(G.priceR(S), .8) * G.infl(S.m, G.PUP) / 100) * 100; };
export const lack = (S, k) => { const M = D.MENU[k]; return [M.need && !S.own.u[M.need] ? D.COURSE[M.need].n : '', M.gear && !S.shop.gear[M.gear] ? D.EQUIP[M.gear].n : ''].filter(Boolean); };
function skill(S, U, k) {
  const base = k === 'cut' || k === 'color', M = base ? { n: k === 'cut' ? 'カット' : 'カラー', hair: k } : D.MENU[k], ok = base || G.can(S, k), on = base || (ok && S.pol.menu[k] !== 0), l = last(S), n = l?.mN?.[k] || 0, sel = U.hair === k, miss = ok ? [] : lack(S, k);
  return `<div class="sw ${on ? 'on' : ''} ${ok ? '' : 'ng'} ${sel ? 'sel' : ''}" style="--h:${HUE[k]}"><button class="sh1" data-a="hair|${k}" aria-pressed="${sel}"><i></i><b>${M.n}</b><small>${base ? (k === 'cut' ? yen(S.pol.cut) : '来た人の半分ほど') : yen(priceOf(S, k))}</small></button><span class="nz">${base ? 'どの店でも、する仕事' : ok ? (l && on ? `先月 ${n0(n)}人` : on ? '来月から出る' : 'お休み中') : `<b class="r">${miss.join('・')}がいる</b>`}</span>${base ? '' : ok ? `<button class="tgl" data-a="menu|${k}" aria-pressed="${on}" aria-label="${M.n}を${on ? 'やめる' : '始める'}"></button>` : `<button class="lk s" data-a="${D.MENU[k].need && !S.own.u[D.MENU[k].need] ? 'go|#crs' : 'tab|shop'}">そろえる</button>`}</div>`;
}
export function pUde(S, U) {
  const P = S.pol, hp = G.hpPlan(S), o = S.own, rows = [], VB = /（業者と打ち合わせ）$/, k = U.hair || 'cut', M = D.MENU[k];
  for (const x of hp.it) { const g = VB.test(x[0]) && rows.find(r => r.g); if (g) { g[1] += x[1]; g.g++; } else rows.push(Object.assign([...x], { g: VB.test(x[0]) ? 1 : 0 })); }   // 業者との打ち合わせは、1行にまとめる
  const mx = Math.max(...rows.map(x => Math.abs(x[1])), 1), left = 6 - (S.m - (S.flags.rest ?? -9)), down = (S.sick || []).filter(x => x > S.m - 30).length;
  return h2('できる技', '名前を押すと、髪でお見せします') + `<div class="sws">${['cut', 'color', ...Object.keys(D.MENU)].map(k => skill(S, U, k)).join('')}</div>${M ? `<p class="le">${M.d}　ふつうの時間に、約${M.t}分たします。材料は、値段の${Math.round(M.mat * 100)}％。</p>` : ''}
${h2('あなたの体力', '毎月、体力をつかって切ります')}<div class="me1">${PT(ownerFace(S))}<div class="x"><div class="hpb"><b class="${o.hp < 30 ? 'r' : ''}">${Math.round(o.hp)}</b><span>→ 来月 <em class="${hp.end < 25 ? 'r' : ''}">${Math.round(hp.end)}</em></span></div><div class="hpl">${rows.map(({ 0: t, 1: n, g }) => `<span>${(g > 1 ? `業者との打ち合わせ（${g}件）` : esc(t)).replace(/（[^）]*）$/, '<em>$&</em>')}</span><i class="${n > 0 ? 'p' : ''}" style="--w:${Math.abs(n) / mx * 100}%"></i><b>${n > 0 ? '＋' : '−'}${Math.abs(n)}</b>`).join('')}</div></div></div>
${down ? `<p class="r b7">この2年半で${down}回、倒れています。3回目は、店を続けられません。</p>` : ''}
<div class="rest"><div><b>まとめて休む</b><small>体力 ＋24。その月は、受けられる人数が2割ほどへる</small></div><button class="sub" data-a="rest"${left > 0 ? ' disabled' : ''}>${left > 0 ? `あと${left}か月は休めない` : '1週間、休む'}</button></div>
<div class="fr"><label>あなたが切る日</label>${stp(`週${P.od}日`, 'step|od', 1)}<span class="nz s">${S.staff.some(s => s.role === 'st') ? 'のこりの日は、スタッフが店を開ける' : 'お店が開くのも、この日だけ'}</span></div>
<div class="fr"><label>お金の計算</label>${seg([[1, '税理士に', '月2万2千円'], [0, '自分で', '体力 −4']], P.acct, 'pol|acct')}</div>
${h2('腕と、人がら')}<div class="abi">${[['切る腕', o.skill, '満足・残ってくれる人'], ['話を聞く力', o.talk, 'また来たくなる・売る品'], ['人をまとめる力', o.mng * 100, 'スタッフの育ち方・続き方'], ['ネットの腕', o.web * 100, '自分でやる集客'], ['名前の知られ方', S.fame * 100, '検索・AI・求人']].map(([l, v, d]) => `<div><span>${l}<small>${d}</small></span><i style="--w:${cl(v, 0, 100)}%"></i><b>${Math.round(v)}</b></div>`).join('')}</div>
<div id="crs"></div>${h2('講習に行く', S.proj.length ? `受けている最中 ${S.proj.length}つ（同時に2つまで）` : '同時に2つまで')}${Object.keys(D.COURSE).map(k => crs(S, k)).join('')}${factCard('menkyo')}
${h2('毎月、つづけること')}${Object.keys(D.STUDY).map(k => stud(S, k)).join('')}${factCard('kumiai') || ''}`;
}
function stud(S, k) {
  const A = D.STUDY[k], on = S.pol.st[k], no = A.need === 'fame' && S.fame < .1, paid = S.flags['in_' + k], m = A.mon < 0 ? `毎月 ${n0(-A.mon)}円もらえる・` : A.mon ? `毎月 ${n0(A.mon)}円・` : '';
  return `<div class="shopit ${on ? 'on' : ''}"><div><b>${A.n}</b>${on ? `<em class="tg">${ymN(Math.max(1, S.m - on.since))}</em>` : ''}<br><span class="nz">${A.d}</span><br><span class="s">${A.once && !paid ? `はじめに${man(A.once)}・` : ''}${m}体力 ${A.hp < 0 ? '＋' + -A.hp : '−' + A.hp}</span></div><button class="sub" data-a="st|${k}"${no ? ' disabled' : ''}>${on ? 'やめる' : no ? '名前が知られてから' : 'はじめる'}</button></div>`;
}
function crs(S, k) {
  const C = D.COURSE[k], done = S.own.u[k] && !C.rep, p = S.proj.find(p => p.k === k), poor = S.cash < C.cost, get = Object.keys(D.MENU).find(m => D.MENU[m].need === k);
  return `<div class="shopit ${done ? 'done' : p ? 'on' : ''}"><div><b>${C.n}</b>${done ? '<em class="tg">修了</em>' : ''}<br><span class="nz">${C.d}</span><br><span class="s">${man(C.cost)}・${C.mon}か月・体力 −${C.hp}${get ? `　<button class="lk s" data-a="hair|${get}">${SCI('ks')}どんな技？</button>` : ''}</span>${p ? `<span class="prg" style="--w:${cl(100 - (p.end - S.m) / C.mon * 100, 4, 100)}%"></span>` : ''}</div>${done ? '' : `<button class="sub" data-a="crs|${k}"${p || poor || S.proj.length > 1 ? ' disabled' : ''}>${p ? `あと${p.end - S.m}か月` : poor ? 'お金がたりない' : S.proj.length > 1 ? '同時に2つまで' : '申しこむ'}</button>`}</div>`;
}
