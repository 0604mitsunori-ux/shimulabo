// 集客のページ：しかけを選ぶ・業者に会う・患者さんのスマホ・ねらう言葉
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import { fact, factCard } from './u2.js';
import { esc, n0, yen, man, pct, last, cl, CH, MCH, seg, h2, ymN, src } from './u.js';
export const msCost = (S, id, p) => { const M = D.MEAS[id]; if (!p?.mode) return 0; return M.plans ? M.plans[p.plan] : M.ad ? p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0) : (M.base || 0) + (p.mode === 3 ? p.v.fee : p.mode === 1 ? M.selfCost || 0 : p.mode === 2 && id === 'flyer' ? 32000 : 0); };
/* 新しい患者さん1人が、治療を終えるまでに残すお金（材料・技工・消耗を引いたもの） */
export const perPt = S => { const l = last(S); if (!l) return 34000; const v = l.ins / Math.max(1, l.served - (l.vv || 0)), jh = l.jhS / Math.max(1, l.nw + S.fans * .02); return Math.max(8000, 5 * v * .8 + Math.min(30000, jh * .45)); };
const GR = [['net', 'ネットで見つけてもらう'], ['repeat', 'また来てもらう・とりこぼさない'], ['ad', 'お金を払って広告を出す'], ['off', '街に出る']];
export function pPromo(S, U) {
  const ms = S.pol.ms, c = Object.keys(ms).reduce((a, k) => a + msCost(S, k, ms[k]), 0) + (S.flags.hpMon && S.lv.hp ? S.flags.hpMon : 0) + (S.flags.lease > 0 ? 46000 : 0), h = Object.keys(ms).reduce((a, k) => a + (ms[k].mode === 1 ? D.MEAS[k].self : ms[k].mode === 3 && !ms[k].once ? 1 : 0), 0), g = perPt(S);
  return `<div class="sum"><span>今月の集客のお金 <b>${yen(c)}</b></span><span>つかう体力 <b>${Math.round(h)}</b></span><span>新しい患者さん1人で残るお金 <b>約${n0(Math.round(g / 1000) * 1000)}円</b></span></div>`
    + h2('患者さんのスマホを、のぞいてみる', '月の終わりごとに変わります') + phone(S, U) + GR.map(([k, t]) => h2(t) + Object.keys(D.MEAS).filter(i => D.MEAS[i].g === k).map(i => meas(S, U, i, g)).join('')).join('') + mitsuke();
}
function meas(S, U, id, g) {
  const M = D.MEAS[id], p = S.pol.ms[id], l = last(S), op = U.open === id, on = id === 'hp' ? S.lv.hp > 0 || S.flags.hpNew : p?.mode, kr = l ? l.nw / Math.max(.1, l.nw + l.lostN) : 1, nn = l && MCH[id] ? MCH[id].reduce((a, k) => a + (l.ch[k] || 0), 0) * kr : 0, sp = l?.spend[id] || 0;
  const who = id === 'hp' ? (S.flags.hpNew ? '作っています' : S.lv.hp ? '公開中' : 'まだ') : !on ? 'まだ' : M.plans ? ['小', '中', '大'][p.plan] + 'プラン' : id === 'yoyaku' ? '使っている' : p.mode === 1 ? '自分で' : p.mode === 2 ? 'スタッフが' : p.v.name.replace(/株式会社|合同会社/, ''), lv = S.lv[id];
  const res = MCH[id] && l && (on || nn >= 1) ? `先月 ${n0(nn)}人${sp && nn >= 1 ? `・1人 ${man(sp / nn)}` : ''}` : M.s;
  return `<div class="ms ${on ? 'on' : ''} ${op ? 'op' : ''}"><button class="h" data-a="open|${id}" aria-expanded="${op}"><span><b>${M.n}</b><small class="${sp && nn >= 1 && sp / nn > g ? 'r' : ''}">${res}</small></span><span class="who">${who}</span><span class="lv">${lv != null ? `仕上がり ${Math.round(lv)}<i style="--w:${cl(lv, 0, 100)}%"></i>` : M.ad && on ? `月${man(p.budget)}` : ''}</span><u></u></button>${op ? `<div class="bd">${measBody(S, U, id, M, p, g, sp, nn)}</div>` : ''}</div>`;
}
export const vkey = v => `${v.id}_${v.slot}_${v.epoch}`;
export const vCard = (S, v, M, cur, id) => { const kn = S.flags['tk' + vkey(v)] || v.asked, left = cur && v.lock > 1 ? cur.since + v.lock - S.m : 0; return `<div class="meishi ${cur ? 'now' : ''}"><div class="t"><b>${v.name}</b><span class="tn nw"><b>${yen(v.fee)}</b>${M.once ? '' : '／月'}</span></div><div class="nz">担当 ${v.person}${M.once ? `　公開まで2か月・その後 月${yen(v.mon)}` : `　${v.lock > 1 ? `契約は${v.lock}か月から` : 'いつでもやめられる'}`}${M.ad ? '　広告費は別' : ''}</div>${kn ? `<ul>${v.sg.map(s => `<li>${D.signOf(id, s)}</li>`).join('')}</ul>` : ''}<div class="f">${cur ? `<span class="nz">${ymN(S.m - cur.since)}たのんでいる。${left > 0 ? `途中でやめると ${yen(Math.round(left * v.fee * .5))} かかる（あと${left}か月）` : ''}</span>` : `${kn ? '' : `<button class="sub" data-a="talk|${vkey(v)}">会って話を聞く（体力 −1）</button>`}<button class="sub" data-a="hire3|${id}|${v.slot}">ここにたのむ</button>`}</div></div>`; };
function measBody(S, U, id, M, p, g, sp, nn) {
  let h = `<p>${M.d}</p>`; const need = M.need === 'hp' && !S.lv.hp, sk = G.skillOf(S, id), bs = S.staff.filter(s => s.start <= S.m).sort((a, b) => b.web - a.web)[0], cap = q => Math.round(22 + 78 * q), md = p?.mode || 0, vd = U.vend === id;
  const ef = `<dl class="ef"><dt>${id === 'hp' ? 'できるまで' : '効いてくるまで'}</dt><dd>${M.eta}</dd><dt>向いている医院</dt><dd>${M.fit}</dd></dl>`;
  if (need) return h + ef + `<p class="r"><b>先にホームページがいります。</b> ${S.flags.hpNew ? 'いま作っているところです。' : ''}</p>${S.flags.hpNew ? '' : '<button class="sub" data-a="open|hp">ホームページを見る</button>'}`;
  if (id === 'hp') {
    if (S.flags.hpNew) return h + `<p><b>いま作っています。${S.flags.hpNew.m - S.m > 0 ? S.flags.hpNew.m - S.m + 'か月後に公開。' : '今月の終わりに公開。'}</b></p>`;
    if (S.lv.hp && U.redo !== 1) return h + `<p>いまの仕上がりは <b>${Math.round(S.lv.hp)}／100</b>。少しずつ古くなります。</p><button class="sub" data-a="redo">作り直す</button>`;
    return h + ef + seg([[1, '自分で作る', `${yen(M.selfCost)}・体力 −${M.self}`], [3, '業者にたのむ', `${man(M.pro[0])}〜${man(M.pro[1])}`]], vd ? 3 : 0, 'ms|hp') + (vd ? `<div class="cards">${[0, 1, 2].map(i => vCard(S, G.vendor(S, id, i), M, null, id)).join('')}</div>` : `<p class="le mt8">自分で作った場合の仕上がりは、いまの腕前だと約${Math.round(16 + 32 * sk)}。</p>`);
  }
  if (id === 'yoyaku') h += seg([[0, 'つかわない', ''], [1, 'つかう', `月${man(M.base)}・体力 −${M.self}`]], md ? 1 : 0, `ms|${id}`);
  else if (M.plans) h += seg([['off', 'やらない', ''], ...M.plans.map((c, i) => [i, ['小', '中', '大'][i] + 'プラン', `月${man(c)}`])], p ? p.plan : 'off', `plan|${id}`);
  else { const it = [[0, 'やらない', '']]; it.push([1, '自分で', `<span class="nw">体力 −${M.self}</span>${M.selfCost ? `・<span class="nw">${man(M.selfCost)}</span>` : M.base ? `・<span class="nw">${n0(M.base)}円</span>` : M.ad ? '' : '・0円'}`]); if (M.staff) it.push([2, 'スタッフに', bs ? `${bs.name.split(' ')[0]}さん` : 'だれもいない', !bs]); if (M.pro || M.ad) it.push([3, '業者に', M.ad ? '手数料 月3万〜' : `月${man(M.pro[0])}〜`]); h += seg(it, vd ? 3 : md, `ms|${id}`); }
  if (M.ad && (md || vd)) h += `<div class="fr"><label>広告費</label><input type="range" min="${M.min}" max="${M.max}" step="10000" value="${p?.budget || M.min}" data-i="bud|${id}"><span class="v" id="bv">月${man(p?.budget || M.min)}</span></div>`;
  if (!md && !vd) h += ef;
  if (sp && nn >= .5) h += `<p class="le">先月は、1人に来てもらうのに <b class="${sp / nn > g ? 'r' : ''}">${man(sp / nn)}</b>。新しい患者さん1人が残すお金は、約${man(g)}です。${sp / nn > g ? '検診に通いつづけてもらえないと、出すほど減ります。' : ''}</p>`;
  if (!M.ad && !M.plans && md < 2 && !vd && ['meo', 'review', 'seo', 'llmo', 'sns', 'line', 'yt', 'kenko'].includes(id)) h += `<p class="le mt8">自分でやると、いまの腕前（${Math.round(sk * 100)}）では仕上がり${cap(sk)}が上限。続けると少しずつ上達します。</p>`;
  if (md === 3 && !vd) h += `<div class="cards">${vCard(S, p.v, M, p, id)}</div><p class="mt8"><button class="lk" data-a="vend|${id}">ほかの業者も見る</button></p>`;
  if (vd) h += `<div class="cards">${[0, 1, 2].map(i => G.vendor(S, id, i)).filter(v => !(md === 3 && v.name === p.v.name)).map(v => vCard(S, v, M, null, id)).join('')}</div><p class="le mt8">腕のよしあしは、頼んでみるまで分かりません。話を聞くと、手がかりが3つ見つかります。4か月ごとに顔ぶれが変わります。</p>`;
  return h + (id === 'review' ? factCard('koukoku_ihan') + factCard('hoshi4') : id === 'seo' ? factCard('click1') : id === 'llmo' || id === 'gptads' ? factCard('ai_sagasu') : id === 'line' ? factCard('shirase') : id === 'hagaki' ? factCard('kenshin1') : '');
}
/* 歯医者の見つけ方（ほんとうの調査） */
const mitsuke = () => { const L = ['shokai', 'kensaku', 'kanban', 'chizu', 'sns'].map(k => [fact('mitsuke_' + k), { shokai: '知り合いの紹介', kensaku: 'Google検索', kanban: '看板・町の広告', chizu: '地図アプリ', sns: 'SNS' }[k]]).filter(x => x[0]); if (!L.length) return ''; const mx = parseFloat(L[0][0].big); return `${h2('ほんとうは、どこで歯医者を見つけている？')}<div class="hb rl">${L.map(([f, t]) => `<span>${t}</span><span><i style="width:${parseFloat(f.big) / mx * 100}%"></i></span><b>${f.big}%</b>`).join('')}</div><p class="le">「おもに使うもの」を500人に聞いた答え。<button class="src" data-a="src|mitsuke_shokai">実データ</button></p>${factCard('kokoku_nashi')}`; };
/* 患者さんのスマホ */
const star = (n, a) => n >= 1 ? `★${a.toFixed(1)}（${n0(n)}）` : '口コミなし';
export function phone(S, U) {
  const T = G.wordTable(S), w = T.find(x => x.k === U.w) || T[0], md = U.ph, me = esc(S.cfg.name), my = star(S.rev.n, S.rev.avg), wn = esc(w.name); let scr = '';
  if (md === 'map') {
    const L = w.L.M, P = L.slice(0, 12).map((x, i) => { const d = x.me ? 0 : Math.min(1, x.r.d / 1500), a = x.me ? 0 : x.r.ang; return [122 + Math.cos(a) * (18 + 92 * d) * (d ? 1 : 0), 66 + Math.sin(a) * (14 + 44 * d) * (d ? 1 : 0), i, x.me]; });
    let m = `<svg viewBox="0 0 244 132" width="100%" height="132" class="mp">`; for (let i = 0; i < 6; i++) m += `<path d="M-10 ${G.rnd(S.seed, 'a', i) * 132}L254 ${G.rnd(S.seed, 'b', i) * 132}M${G.rnd(S.seed, 'c', i) * 244} -5L${G.rnd(S.seed, 'd', i) * 244} 137" stroke="#fff" stroke-width="${i < 2 ? 9 : 4}"/>`;
    for (const [x, y, i, mine] of P.reverse()) m += mine ? `<path d="M${x} ${y + 12}c-12-15-12-30 0-30s12 15 0 30z" fill="#e4604e" stroke="#fff" stroke-width="2"/><circle cx="${x}" cy="${y - 7}" r="4" fill="#fff"/>` : `<circle cx="${x}" cy="${y}" r="${i < 3 ? 8 : 4.5}" fill="${i < 3 ? '#1f6f63' : '#93a8a3'}" stroke="#fff" stroke-width="1.6"/>${i < 3 ? `<text x="${x}" y="${y + 3.6}" text-anchor="middle" fill="#fff" font-size="10" font-weight="700">${i + 1}</text>` : ''}`; m += '</svg>';
    scr = `<div class="q">${wn}</div>${m}${L.slice(0, 3).map((x, i) => `<div class="r1 ${x.me ? 'me' : ''}"><i>${i + 1}</i><div><b>${x.me ? me : esc(x.r.n)}</b><em>${x.me ? my : `${star(x.r.rn, x.r.ra)}　${x.r.d}m`}</em></div></div>`).join('')}${w.map > 3 ? `<div class="r1 me"><i>${w.map}</i><div><b>${me}</b><em>${my}　指で${w.map > 8 ? '何度も' : ''}下へ送ると出てくる</em></div></div>` : ''}`;
  } else if (md === 'seo') {
    const L = w.L.G, row = (x, i) => `<div class="r1 ${x.me ? 'me' : ''}"><i>${i + 1}</i><div><b>${x.me ? me + '｜公式サイト' : x.por ? x.por : esc(x.r.n)}</b><em>${x.me ? '院長の紹介・治療・値段' : x.por ? wn : x.r.foc?.includes(w.k) ? '専門のページがある' : '治療の説明がのっている'}</em></div></div>`, N = w.seo;
    scr = `<div class="q">${wn}</div>${L.slice(0, 6).map(row).join('')}${!N ? `<div class="r1 me"><i>–</i><div><b>${me}</b><em>ホームページがないので、出てこない</em></div></div>` : N > 6 ? `<div class="r1 me"><i>${N}</i><div><b>${me}｜公式サイト</b><em>${N > 10 ? `${Math.ceil(N / 10)}ページ目。ここまで見る人は少ない` : '下のほうに出てくる'}</em></div></div>` : ''}`;
  } else {
    const p = w.ai, A = w.L.A.filter(x => !x.me).slice(0, 3), WHY = r => r.k === 'chain' ? '夜や日曜も開いていて、院の数も多いグループです。' : r.k === 'spec' ? 'むずかしい治療の説明が、くわしく書かれています。' : r.k === 'kids' ? '子ども連れの口コミが多い歯医者です。' : r.k === 'old' ? 'むかしから通う人が多い歯医者です。' : r.ra >= 4.2 ? '口コミの評判がよい歯医者です。' : '治療の説明が見つかりやすい歯医者です。', li = A.map(x => `<li><b>${esc(x.r.n)}</b>：${WHY(x.r)}</li>`), mine = `<li><mark>${me}</mark>：${S.rev.avg >= 4 && S.rev.n > 25 ? '「説明がていねい」という口コミが多い歯医者です。' : S.cert.perio ? '歯周病の専門の先生がいます。' : '院長が、治療の考え方を自分の言葉で書いています。'}</li>`;
    scr = `<div class="ub">${{ near: 'この近くで、いい歯医者は？', pain: '歯が痛い。すぐみてくれる所は？', rec: `${esc(S.mk.short)}で、おすすめの歯医者は？` }[w.k] || `${wn}で、いい所を教えて`}</div><div class="ab">よく紹介されているのは、こちらです。<ul>${(p >= .5 ? [mine, li[0], li[1]] : p >= .2 ? [li[0], li[1], mine] : li).join('')}</ul>${p < .2 ? `<span class="no">${me}の名前は、出てこない。</span>` : p < .5 ? '<span class="nz">出ないときもある</span>' : ''}</div>`;
  }
  const lk = [['ホームページ', S.lv.hp < 25], ['口コミの数と点', S.rev.n < 25 || S.rev.avg < 3.9], ['AIの対策', S.lv.llmo < 30], ['学会の資格や、ほかのサイトでの紹介', !Object.keys(S.cert).length && S.fame < .15]].filter(x => x[1]).map(x => x[0]), n = S.pol.words.length;
  return `<div class="mt8">${seg([['map', '地図'], ['seo', '検索'], ['ai', 'AIに聞く']], md, 'ph')}</div><div class="ph"><div class="phone"><div>${scr}</div></div><div class="big3"><div>地図の順位<b>${w.map}番目</b><span class="nz">近くの歯医者 ${w.n}軒の中で</span></div><div>検索の順位<b>${w.seo ? w.seo + '位' : '出ない'}</b></div><div>AIで名前が出る<b class="nw">100回中 ${Math.round(w.ai * 100)}回</b>${md === 'ai' && w.ai < .5 && lk.length ? `<span class="nz">足りないもの：${lk.slice(0, 2).join('、')}</span>` : ''}</div><div class="nz">いまAIで歯医者をさがす人は、100人のうち約${Math.round(G.aiShare(S.m) * 100)}人（ゲームの設定。毎年ふえる）</div></div></div>
${h2('ねらう言葉', `3つまで（いま${n}つ）。地図・検索・AIの対策が、その言葉に集まります`)}<table class="wt"><tr><th>言葉</th><th>月に調べる人</th><th>地図</th><th>検索</th><th>AI</th></tr>${T.map(x => `<tr class="${x.f ? 'on' : ''}"><td><button class="ck" data-a="word|${x.k}" aria-pressed="${x.f}" aria-label="${esc(x.name)}をねらう"></button><button class="lk" data-a="pw|${x.k}">${esc(x.name)}</button></td><td>${n0(x.vm + x.vs + x.va)}</td><td>${x.map}位</td><td>${x.seo ? x.seo + '位' : '−'}</td><td>${pct(x.ai)}</td></tr>`).join('')}</table><p class="le">調べる人の数は、全国の検索回数の比から、この場所に通える人の数に合わせた推計です。</p>`;
}
/* 先月、新しい患者さんがどこから来たか */
export function visitors(l) {
  const kr = l.nw / Math.max(.1, l.nw + l.lostN), rows = Object.keys(l.ch).map(k => [CH[k] || k, l.ch[k] * kr]).filter(x => x[1] >= .5).sort((a, b) => b[1] - a[1]), mx = Math.max(...rows.map(r => r[1]), 1);
  return `<div class="hb">${rows.map(([n, v]) => `<span>${n}</span><span><i style="width:${v / mx * 100}%"></i></span><b>${n0(v)}人</b>`).join('')}</div>${l.lostN >= 1 ? `<p class="r b7">予約が先すぎて、よそへ行った人　${n0(l.lostN)}人</p>` : ''}`;
}
