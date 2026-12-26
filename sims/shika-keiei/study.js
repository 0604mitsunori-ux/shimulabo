// 自分のページ：体力の内わけ・休む・腕と人がら・学会と勉強・研修・出世の道
import * as D from './data.js'; import * as G from './engine.js'; import { factCard } from './u2.js';
import { esc, n0, man, cl, PT, ownerFace, seg, h2, bar, ymN } from './u.js'; import { liRow, liHead, isiRow } from './meibo.js';
export const stp = (v, a, d) => `<span class="stp"><button data-a="${a}|${-d}" aria-label="へらす">−</button><b>${v}</b><button data-a="${a}|${d}" aria-label="ふやす">＋</button></span>`;
const SOC = { perio: '歯周病', imp: 'インプラント', ortho: '矯正', kids: '小児歯科' };
export function pMe(S, U) {
  const P = S.pol, hp = G.hpPlan(S), o = S.own, rows = [], VB = /（業者と打ち合わせ）$/; for (const x of hp.it) { const g = VB.test(x[0]) && rows.find(r => r.g); if (g) { g[1] += x[1]; g.g++; } else rows.push(Object.assign([...x], { g: VB.test(x[0]) ? 1 : 0 })); }   // 業者との打ち合わせは、1行にまとめる
  const mx = Math.max(...rows.map(x => Math.abs(x[1])), 1), left = 6 - (S.m - (S.flags.rest ?? -9)), down = (S.sick || []).filter(x => x > S.m - 30).length;
  return h2('あなたの体力', '毎月、体力をつかって働きます') + `<div class="me1">${PT(ownerFace(S))}<div class="x"><div class="hpb"><b class="${o.hp < 30 ? 'r' : ''}">${Math.round(o.hp)}</b><span>→ 来月 <em class="${hp.end < 25 ? 'r' : ''}">${Math.round(hp.end)}</em></span></div><div class="hpl">${rows.map(({ 0: t, 1: n, g }) => `<span>${(g > 1 ? `業者との打ち合わせ（${g}件）` : esc(t)).replace(/（[^）]*）$/, '<em>$&</em>')}</span><i class="${n > 0 ? 'p' : ''}" style="--w:${Math.abs(n) / mx * 100}%"></i><b>${n > 0 ? '＋' : '−'}${Math.abs(n)}</b>`).join('')}</div></div></div>
${down ? `<p class="r b7">この2年半で${down}回、倒れています。3回目は、医院を続けられません。</p>` : ''}
<div class="rest"><div><b>まとめて休む</b><small>体力 ＋24。その月は、${G.fte(S, 'dr') > 0 ? '勤務医が開けてくれる' : 'みられる人数が2割へる'}</small></div><button class="sub" data-a="rest"${left > 0 ? ' disabled' : ''}>${left > 0 ? `あと${left}か月は休めない` : '1週間、休む'}</button></div>
<div class="fr"><label>診療する日</label>${stp(`週${P.od}日`, 'step|od', 1)}<span class="nz s">${G.fte(S, 'dr') > 0 ? 'のこりの日は、勤務医が診る' : `医院も週${G.openWeek(S)}日`}</span></div>
<div class="fr"><label>お金の計算</label>${seg([[1, '税理士に', '月3万6千円'], [0, '自分で', '体力 −5']], P.acct, 'pol|acct')}</div>
<div class="fr"><label>カルテ</label>${seg([[1, 'ていねいに', '体力 −2.5'], [0, 'いそいで', '指導で見られる']], P.chart, 'pol|chart')}</div>
${h2('腕と、人がら')}<div class="abi">${[['治療の腕', o.skill, '治り方と、評判'], ['話す力', o.talk, '自費の相談・口コミ'], ['人をまとめる力', o.mng * 100, 'スタッフの続き方'], ['ネットの腕', o.web * 100, '自分でやる集客'], ['名前の知られ方', S.fame * 100, '検索・AI・紹介']].map(([l, v, d]) => `<div><span>${l}<small>${d}</small></span><i style="--w:${cl(v, 0, 100)}%"></i><b>${Math.round(v)}</b></div>`).join('')}</div>
${h2('学会と、先生の集まり', '権威は、ゆっくりたまる')}${liHead(S)}${['perio', 'imp', 'ortho', 'kids'].map(k => soc(S, k, U)).join('')}
${h2('街・勉強・発信')}${['isikai', 'group', 'column', 'juku'].map(k => stud(S, k)).join('')}${factCard('senmoni_8')}${factCard('senmoni_goukaku')}
${h2('研修とコース', S.proj.length ? `受けている最中 ${S.proj.length}つ（同時に2つまで）` : '同時に2つまで')}${Object.keys(D.COURSE).map(k => crs(S, k)).join('')}`;
}
/* 学会：入会 → 認定医 → 専門医 の道のり */
function soc(S, k, U) {
  const A = D.STUDY[k], a = S.auth[k], on = S.pol.st[k], c = S.cert[k] || 0, mon = a?.mon || 0, L = [['入会', 0], ['認定医', 36], ['専門医', 60]], w = cl(mon / 60 * 100, 0, 100), nx = c < 1 ? (k === 'imp' ? null : 36) : c < 2 ? 60 : null;
  return `<div class="soc ${on ? 'on' : ''}"><div class="h"><b>${A.n}</b>${c ? `<em>${c > 1 ? '専門医' : '認定医'}</em>` : ''}<small>${A.kan ? '' : '「専門医」と看板に書けない'}</small><button class="sub" data-a="st|${k}">${on ? (U.stq === k ? 'ほんとうにやめる' : 'やめる') : `入る（${man(A.once)}）`}</button></div>
<div class="way" style="--w:${w}%">${L.map(([t, m], i) => `<span class="${on || mon ? (mon >= m ? 'ok' : '') : ''} ${c >= i && i ? 'got' : ''}" style="left:${m / 60 * 100}%">${t}</span>`).join('')}<i></i></div><p class="le">${A.d}</p><p class="s">毎月 ${n0(A.mon)}円・体力 −${A.hp}・年に${A.off}日休診${on ? `　<b>いま${ymN(Math.max(1, mon))}目</b>${nx && mon < nx ? `（試験まで あと${ymN(nx - mon)}）` : ''}` : ''}　<span class="nz">ふえるもの：${A.get}</span></p>${on || c ? liRow(S, k) : ''}</div>`;
}
function stud(S, k) {
  const A = D.STUDY[k], on = S.pol.st[k], no = A.need === 'hp' && !S.lv.hp, paid = S.flags['in_' + k];
  return `<div class="shopit ${on ? 'on' : ''}"><div><b>${A.n}</b>${on ? `<em class="tg">${ymN(Math.max(1, S.m - on.since))}</em>` : ''}<br><span class="nz">${A.d}</span><br><span class="s">${A.once && !paid ? `はじめに${man(A.once)}・` : ''}${A.mon ? `毎月 ${n0(A.mon)}円・` : ''}体力 −${A.hp}　<span class="nz">ふえるもの：${A.get}</span></span>${k === 'isikai' ? isiRow(S) : ''}</div><button class="sub" data-a="st|${k}"${no ? ' disabled' : ''}>${on ? 'やめる' : no ? '先にホームページ' : 'はじめる'}</button></div>`;
}
function crs(S, k) {
  const C = D.COURSE[k], done = S.own.u[k], p = S.proj.find(p => p.k === k), poor = S.cash < C.cost;
  return `<div class="shopit ${done ? 'done' : p ? 'on' : ''}"><div><b>${C.n}</b>${done ? '<em class="tg">修了</em>' : ''}<br><span class="nz">${C.d}</span><br><span class="s">${man(C.cost)}・${C.mon}か月・体力 −${C.hp}</span>${p ? `<span class="prg" style="--w:${cl(100 - (p.end - S.m) / C.mon * 100, 4, 100)}%"></span>` : ''}</div>${done && k !== 'talk' ? '' : `<button class="sub" data-a="crs|${k}"${p || poor || S.proj.length > 1 ? ' disabled' : ''}>${p ? `あと${p.end - S.m}か月` : poor ? 'お金がたりない' : S.proj.length > 1 ? '同時に2つまで' : '申しこむ'}</button>`}</div>`;
}
