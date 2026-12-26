// 集めるページ：親のスマホ（地図・検索・AI・くらべるサイト）・だれに来てほしいか・しかけを選ぶ・業者に会う・ねらう言葉
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import { fact, factCard } from './u2.js';
import { esc, n0, yen, man, pct, last, cl, CH, MCH, seg, h2, ymN, src } from './u.js';
import { nameLine, markWord } from './name-ui.js'; import { has, trCard, trStrip, mkBox } from './tr-ui.js';
export const msCost = (S, id, p) => { const M = D.MEAS[id]; if (!p?.mode) return 0; return M.plans ? M.plans[p.plan] : M.ad ? p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0) : (M.base || 0) + (p.mode === 3 ? p.v.fee : p.mode === 1 ? M.selfCost || 0 : p.mode === 2 && id === 'flyer' ? 22000 : 0); };
/* 新しい生徒1人が、1年で残すお金（先生の時給と教材を引いたもの）。3か月でならす */
export const perNew = S => { const h = S.hist.slice(-3), n = h.reduce((a, l) => a + l.n, 0); if (!n) return 120000; const s = h.reduce((a, l) => a + l.t1 + l.t2 + l.t3 - l.line.filter(x => x[0] === 'teach' || x[0] === 'mat').reduce((b, x) => b + x[2], 0), 0) / n; return Math.max(30000, s * 12 * .82); };
/* 道すじごとの、直近3か月の合計。塾は月に数人の世界なので、1か月ではわからない */
export const by3 = (S, ks, id) => { const h = S.hist.slice(-3); return { mon: h.length, ask: h.reduce((a, l) => a + ks.reduce((b, k) => b + (l.ch[k] || 0), 0), 0), join: h.reduce((a, l) => a + l.join.filter(s => ks.includes(s.src)).length, 0), sp: h.reduce((a, l) => a + (l.spend[id] || 0), 0) }; };
const GRP = [['net', 'ネットで見つけてもらう'], ['repeat', 'つづけてもらう・紹介してもらう'], ['off', '街に出る'], ['ad', 'お金を払って広告を出す']];
export function pPromo(S, U) {
  const ms = S.pol.ms, Y = D.YOYAKU[S.pol.por], c = Y.fee + Object.keys(ms).reduce((a, k) => a + msCost(S, k, ms[k]), 0) + (S.flags.hpMon && S.lv.hp ? S.flags.hpMon : 0) + (S.flags.lease > 0 ? 33000 : 0), h = Object.keys(ms).reduce((a, k) => a + (ms[k].mode === 1 ? D.MEAS[k].self || 0 : ms[k].mode === 3 && !ms[k].once ? 1 : 0), 0) + (S.pol.por ? 1.5 : 0), g = perNew(S);
  return `<div class="sum"><span>今月、生徒集めにつかうお金 <b>${yen(c)}</b></span><span>つかう体力 <b>${Math.round(h)}</b></span><span>新しい生徒1人で、1年に残るお金 <b>約${man(Math.round(g / 1e4) * 1e4)}</b></span></div>`
    + h2('おうちの人のスマホを、のぞく', '月の終わりごとに変わります') + phone(S, U)
    + h2('だれに来てほしい？', 'ことばと写真を、だれに向けて作るか') + seg(Object.keys(D.AIM).filter(k => k !== 'h' || G.can(S, 'ko')).map(k => [k, D.AIM[k].n, D.AIM[k].d]), S.pol.aim, 'pol|aim', 'n3 tall') + portal(S, g)
    + GRP.map(([k, t]) => h2(t) + Object.keys(D.MEAS).filter(i => D.MEAS[i].g === k).map(i => meas(S, U, i, g)).join('')).join('') + mkBox(S) + kikkake();
}
/* 塾をくらべるサイト：月の代金はゼロ。1人入ると、お金がかかる */
function portal(S, g) {
  const P = S.pol, x = by3(S, ['por'], 'por'), all = S.hist.slice(-3).reduce((a, l) => a + l.join.length, 0), sh = all ? x.join / all : 0;
  return h2('塾をくらべるサイト', '1人入るたびに、お金がかかる') + `<div class="ybx"><div class="pls">${D.YOYAKU.map((y, i) => `<button data-a="pol|por|${i}" aria-pressed="${P.por === i}"><b>${y.n}</b><span>${i ? `${y.fee ? `月${man(y.fee)}＋` : ''}1人 ${n0(y.per)}円` : '0円'}</span><i style="--w:${y.w / 2.3 * 100}%"></i></button>`).join('')}</div>
<p class="le">${P.por ? D.YOYAKU[P.por].d + '。' : 'くらべる一覧に、名前が出ません。検索のいちばん上は、たいていこのサイトです。'}棒の長さは、見てもらえる強さ。金額は、公開されている料金表の幅から決めた、ゲームの設定です。</p>
${P.por && x.mon ? `<div class="sum s3"><span>この${x.mon}か月で、入った子 <b>${x.join}人</b></span><span>1人に来てもらうお金 <b class="${x.join && x.sp / x.join > g ? 'r' : ''}">${x.join ? man(x.sp / x.join) : '−'}</b></span><span>新しい子のうち <b class="${sh > .5 ? 'r' : ''}">${Math.round(sh * 100)}％</b></span></div>` : ''}</div>${factCard('kurabe')}`;
}
function meas(S, U, id, g) {
  const M = D.MEAS[id], p = S.pol.ms[id], op = U.open === id, on = id === 'hp' ? S.lv.hp > 0 || S.flags.hpNew : p?.mode || G.eff(S, id).by, x = MCH[id] ? by3(S, MCH[id], id) : null, l = last(S);
  const who = p?.mode !== 3 && G.eff(S, id).by ? '長澤' : id === 'hp' ? (S.flags.hpNew ? '作っています' : S.lv.hp ? '公開中' : 'まだ') : !on ? 'まだ' : M.plans ? ['小', '中', '大'][p.plan] : p.mode === 1 ? '自分で' : p.mode === 2 ? '先生が' : p.v.tr ? '長澤' : p.v.name.replace(/株式会社|合同会社/, ''), lv = S.lv[id], bad = M.ad && x?.sp && (x.join ? x.sp / x.join > g : x.mon > 2);
  const res = x && l && (on || x.join) ? `${x.mon}か月で <span class="nw">体験${n0(x.ask)}人・入った子${x.join}人</span>${x.sp && x.join ? `・1人 ${man(x.sp / x.join)}` : ''}${p?.mode !== 3 && G.eff(S, id).by ? '<i class="in">LLMO primeの中</i>' : ''}` : M.s;
  return `<div class="ms ${on ? 'on' : ''} ${op ? 'op' : ''}"><button class="h" data-a="open|${id}" aria-expanded="${op}"><span><b>${M.n}</b><small class="${bad ? 'r' : ''}">${res}</small></span><span class="who">${who}</span><span class="lv">${lv != null ? `<span class="lw">仕上がり </span>${Math.round(lv)}<i style="--w:${cl(lv, 0, 100)}%"></i>` : M.ad && on ? `月${man(p.budget)}` : ''}</span><u></u></button>${op ? `<div class="bd">${measBody(S, U, id, M, p, g, x)}</div>` : ''}</div>`;
}
export const vkey = v => `${v.id}_${v.slot}_${v.epoch}`;
export const vCard = (S, v, M, cur, id) => { const kn = S.flags['tk' + vkey(v)] || v.asked, left = cur && v.lock > 1 ? cur.since + v.lock - S.m : 0; return `<div class="meishi ${cur ? 'now' : ''}"><div class="t"><b>${v.name}</b><span class="tn nw"><b>${yen(v.fee)}</b>${M.once ? '' : id === 'flyer' ? '／1回' : '／月'}</span></div><div class="nz">担当 ${v.person}${M.once ? `　公開まで2か月・その後 月${yen(v.mon)}` : `　${v.lock > 1 ? `契約は${v.lock}か月から` : 'いつでもやめられる'}`}${M.ad ? '　広告費は別' : ''}</div>${kn ? `<ul>${v.sg.map(s => `<li>${D.signOf(id, s)}</li>`).join('')}</ul>` : ''}<div class="f">${cur ? `<span class="nz">${ymN(S.m - cur.since)}たのんでいる。${left > 0 ? `途中でやめると ${yen(Math.round(left * v.fee * .5))} かかる（あと${left}か月）` : ''}</span>` : `${kn ? '' : `<button class="sub" data-a="talk|${vkey(v)}">会って話を聞く（体力 −1）</button>`}<button class="sub" data-a="hire3|${id}|${v.slot}">ここにたのむ</button>`}</div></div>`; };
function measBody(S, U, id, M, p, g, x) {
  let h = `<p>${M.d}</p>`; const need = M.need === 'hp' && !S.lv.hp, sk = G.skillOf(S, id), bs = G.webBest(S), cap = q => Math.round(22 + 78 * q), md = p?.mode || 0, vd = U.vend === id, bn = bs ? esc(bs.name.split(' ')[0]) : '';
  const ef = `<dl class="ef"><dt>${id === 'hp' ? 'できるまで' : '効いてくるまで'}</dt><dd>${M.eta}</dd><dt>向いている塾</dt><dd>${M.fit}</dd></dl>`;
  if (need) return h + ef + `<p class="r"><b>先にホームページがいります。</b> ${S.flags.hpNew ? 'いま作っているところです。' : ''}</p>${S.flags.hpNew ? '' : '<button class="sub" data-a="open|hp">ホームページを見る</button>'}`;
  if (id === 'hp') {
    if (S.flags.hpNew) return h + `<p><b>いま作っています。${S.flags.hpNew.m - S.m > 0 ? S.flags.hpNew.m - S.m + 'か月後に公開。' : '今月の終わりに公開。'}</b></p>`;
    if (S.lv.hp && U.redo !== 1) return h + `<p>いまの仕上がりは <b>${Math.round(S.lv.hp)}／100</b>。少しずつ古くなります。</p><button class="sub" data-a="redo">作り直す</button>`;
    return h + ef + seg([[1, '自分で作る', `${yen(M.selfCost)}・体力 −${M.self}`], [3, '業者にたのむ', `${man(M.pro[0])}〜${man(M.pro[1])}`]], vd ? 3 : 0, 'ms|hp') + (vd ? `<div class="cards">${has(S, id) ? trCard(S, id) : ''}${[0, 1, 2].map(i => vCard(S, G.vendor(S, id, i), M, null, id)).join('')}</div>` : `<p class="le mt8">自分で作った場合の仕上がりは、いまの腕前だと約${Math.round(16 + 34 * sk)}。</p>` + (has(S, id) ? trStrip(S, id) : ''));
  }
  if (M.plans) h += seg([['off', 'やらない', ''], ...M.plans.map((c, i) => [i, ['小', '中', '大'][i], `月${man(c)}`])], p ? p.plan : 'off', `plan|${id}`);
  else { const it = [[0, 'やらない', '']]; it.push([1, '自分で', `<span class="nw">体力 −${M.self}</span>${M.selfCost ? `・<span class="nw">${man(M.selfCost)}</span>` : M.base ? `・<span class="nw">${n0(M.base)}円</span>` : M.ad ? '' : '・0円'}`]); if (M.staff) it.push([2, '先生に', bs ? `${bn}先生` : 'だれもいない', !bs]); if (M.pro || M.ad) it.push([3, '業者に', M.ad ? '手数料 月2万〜' : `月${man(M.pro[0])}〜`]); h += seg(it, vd ? 3 : md, `ms|${id}`); }
  if (M.ad && (md || vd)) h += `<div class="fr"><label>広告費</label><input type="range" min="${M.min}" max="${M.max}" step="10000" value="${p?.budget || M.min}" data-i="bud|${id}" aria-label="広告費"><span class="v" id="bv">月${man(p?.budget || M.min)}</span></div>`;
  if (!md && !vd) h += ef;
  if (x?.sp && x.join) h += `<p class="le">この${x.mon}か月は、1人に来てもらうのに <b class="${x.sp / x.join > g ? 'r' : ''}">${man(x.sp / x.join)}</b>。新しい生徒1人で1年に残るお金は、約${man(g)}です。${x.sp / x.join > g ? '2年つづけて通ってもらえないと、お金をかけるほど、赤字になります。' : ''}</p>`;
  else if (x?.sp && M.ad && x.mon > 2) h += `<p class="le">この3か月で <b class="r">${man(x.sp)}</b> つかって、まだ1人も入っていません。塾をさがす人が少ない月は、広告を出しても来ません。</p>`;
  if (!M.ad && !M.plans && md < 2 && !vd && ['meo', 'review', 'seo', 'llmo', 'sns', 'line'].includes(id)) h += `<p class="le mt8">自分でやると、いまの腕前（${Math.round(sk * 100)}）では仕上がり${cap(sk)}が上限。続けると少しずつ上達します。</p>`;
  if (md === 2 && bs) h += `<p class="le mt8">${bn}先生のネットの腕は${Math.round(bs.web * 100)}。仕上がり${cap(bs.web)}が上限です。</p>`;
  if (id === 'meo') h += nameLine(S, G.wordTable(S));
  if (has(S, id) && md !== 3 && G.eff(S, id).by && !vd) return h + `<div class="cards">${trCard(S, id)}</div>`;
  if (has(S, id) && md !== 3 && !vd) h += trStrip(S, id);
  if (md === 3 && !vd) h += `<div class="cards">${p.v.tr ? trCard(S, id, p) : vCard(S, p.v, M, p, id)}</div><p class="mt8"><button class="lk" data-a="vend|${id}">ほかの業者も見る</button></p>`;
  if (vd) h += `<div class="cards">${has(S, id) && !(md === 3 && p.v.tr) ? trCard(S, id) : ''}${[0, 1, 2].map(i => G.vendor(S, id, i)).filter(v => !(md === 3 && v.name === p.v.name)).map(v => vCard(S, v, M, null, id)).join('')}</div><p class="le mt8">腕のよしあしは、たのんでみるまで分かりません。話を聞くと、手がかりが3つ見つかります。4か月ごとに顔ぶれが変わります。</p>`;
  const F = { review: ['stema', 'kuchikomi'], meo: ['chikai'], llmo: ['ai_sagasu'], gptads: ['ai_sagasu'], shokai: ['shitta'], flyer: ['chirashi'], hp: ['jisseki'], setsu: ['kimete'], tayori: ['shitta'] }[id] || [];
  return h + F.map(k => factCard(k)).join('');
}
/* どこで塾を知ったか（調査の札があれば、その中の数字を棒で見せる） */
const kikkake = () => { const F = fact('shitta'); return F ? h2('ほんとうは、どこで塾を知った？') + factCard('shitta') + factCard('taiken') : ''; };
/* 親のスマホ */
const star = (n, a) => n >= 1 ? `★${a.toFixed(1)}（${n0(n)}）` : '口コミなし';
const LC = ['#24427c', '#a4552f', '#3c6e57', '#7a4a7e', '#8a6a1e', '#46606f'], logo = (t, i, me) => `<i class="lgo" style="--c:${me ? '#d9362b' : LC[i % 6]}">${esc([...t.replace(/^(学習塾|個別指導|進学塾|[^ 　]*塾)[ 　]*/, '') || t][0])}</i>`;
export function porList(S) { const L = V.open(S).filter(r => r.por > .15).map(r => ({ r, s: r.por * V.starW(r.ra) * (.72 + .28 * Math.min(1, r.rn / 14)) })); if (S.pol.por) L.push({ me: 1, s: G.porMe(S) }); L.sort((a, b) => b.s - a.s); return { L, at: L.findIndex(x => x.me) + 1 }; }
const WHY = { big: '合格した子がたくさんいる、大きな塾です。', kobe: '1人ずつ見てくれる、個別指導の塾です。', eizo: '映像の授業で、好きな時間に進められる塾です。', old: 'むかしから、この街にある塾です。', one: '塾長が、ぜんぶ自分で教えている塾です。', chu: '中学受験のクラスがある塾です。', jishu: '自習の席が多く、自分で進めていく塾です。', ex: '独立した先生が、開いたばかりの塾です。' };
export function phone(S, U) {
  const T = G.wordTable(S), w = T.find(x => x.k === U.w) || T[0], md = U.ph, me = esc(G.nm(S)), mw = n => markWord(n, w.k === 'near' ? '塾' : w.name), my = star(S.rev.n, S.rev.avg), wn = esc(w.name), Y = porList(S), fee = n => `中学生 月${n0(Math.round(n / 100) * 100)}円から`; let scr = '';
  if (md === 'por') {
    const row = (x, i) => `<div class="r1 y1 ${x.me ? 'me' : ''}">${logo(x.me ? G.nm(S) : x.r.n, i, x.me)}<div><b>${x.me ? me : esc(x.r.n)}</b><em>${x.me ? my : `${star(x.r.rn, x.r.ra)}　${n0(x.r.d)}m`}</em><u class="${!x.me && x.r.free > S.m ? 'on' : ''}">${!x.me && x.r.free > S.m ? 'はじめての講習 無料' : fee(x.me ? G.monthFee(S, 4, 2) : G.feeAvg(S) * x.r.pr * 2 * G.WK)}</u></div></div>`;
    scr = `<div class="q">${esc(S.mk.short)}の塾　${Y.L.length + S.mk.oth}件</div>${Y.L.slice(0, 4).map(row).join('')}${!Y.at ? `<div class="r1 me"><i>–</i><div><b>${me}</b><em>のせていないので、出てこない</em></div></div>` : Y.at > 4 ? `<div class="r1 me"><i>${Y.at}</i><div><b>${me}</b><em>${my}　指で${Y.at > 8 ? '何度も' : ''}下へ送ると出てくる</em></div></div>` : ''}`;
  } else if (md === 'map') {
    const L = w.L.M, P = L.slice(0, 12).map((x, i) => { const d = x.me ? 0 : Math.min(1, x.r.d / 1800), a = x.me ? 0 : x.r.ang; return [122 + Math.cos(a) * (18 + 92 * d) * (d ? 1 : 0), 66 + Math.sin(a) * (14 + 44 * d) * (d ? 1 : 0), i, x.me]; });
    let m = `<svg viewBox="0 0 244 132" width="100%" height="132" class="mp" aria-hidden="true">`; for (let i = 0; i < 6; i++) m += `<path d="M-10 ${(G.rnd(S.seed, 'a', i) * 132).toFixed(0)}L254 ${(G.rnd(S.seed, 'b', i) * 132).toFixed(0)}M${(G.rnd(S.seed, 'c', i) * 244).toFixed(0)} -5L${(G.rnd(S.seed, 'd', i) * 244).toFixed(0)} 137" stroke="#fff" stroke-width="${i < 2 ? 9 : 4}"/>`;
    for (const [x, y, i, mine] of P.reverse()) m += mine ? `<path d="M${x.toFixed(1)} ${(y + 12).toFixed(1)}c-12-15-12-30 0-30s12 15 0 30z" fill="#d9362b" stroke="#fff" stroke-width="2"/><circle cx="${x.toFixed(1)}" cy="${(y - 7).toFixed(1)}" r="4" fill="#fff"/>` : `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${i < 3 ? 8 : 4.5}" fill="${i < 3 ? '#24427c' : '#97a1b3'}" stroke="#fff" stroke-width="1.6"/>${i < 3 ? `<text x="${x.toFixed(1)}" y="${(y + 3.6).toFixed(1)}" text-anchor="middle" fill="#fff" font-size="10" font-weight="700">${i + 1}</text>` : ''}`; m += '</svg>';
    scr = `<div class="q">${wn}</div>${m}${L.slice(0, 3).map((x, i) => `<div class="r1 ${x.me ? 'me' : ''}"><i>${i + 1}</i><div><b>${mw(x.me ? G.nm(S) : x.r.n)}</b><em>${x.me ? my : `${star(x.r.rn, x.r.ra)}　${n0(x.r.d)}m`}</em></div></div>`).join('')}${w.map > 3 ? `<div class="r1 me"><i>${w.map}</i><div><b>${mw(G.nm(S))}</b><em>${my}　指で${w.map > 8 ? '何度も' : ''}下へ送ると出てくる</em></div></div>` : ''}`;
  } else if (md === 'seo') {
    const L = w.L.G, row = (x, i) => `<div class="r1 ${x.me ? 'me' : ''}"><i>${i + 1}</i><div><b>${x.me ? me + '｜公式サイト' : x.por ? x.por : esc(x.r.n)}</b><em>${x.me ? '塾長のこと・料金・教え方' : x.por ? wn : x.r.foc?.includes(w.k) ? 'くわしいページがある' : '教室の案内がのっている'}</em></div></div>`, N = w.seo;
    scr = `<div class="q">${wn}</div>${L.slice(0, 6).map(row).join('')}${!N ? `<div class="r1 me"><i>–</i><div><b>${me}</b><em>ホームページがないので、出てこない</em></div></div>` : N > 6 ? `<div class="r1 me"><i>${N}</i><div><b>${me}｜公式サイト</b><em>${N > 10 ? `${Math.ceil(N / 10)}ページ目。ここまで見る人は少ない` : '下のほうに出てくる'}</em></div></div>` : ''}`;
  } else {
    const p = w.ai, li = w.L.A.filter(x => !x.me).slice(0, 3).map(x => `<li><b>${esc(x.r.n)}</b>：${x.r.ra >= 4.4 && x.r.k !== 'big' ? '「質問しやすい」という口コミの多い塾です。' : WHY[x.r.k] || WHY.one}</li>`), mine = `<li><mark>${me}</mark>：${S.rev.avg >= 4.2 && S.rev.n > 8 ? '「自分から机に向かうようになった」という口コミがある塾です。' : S.fame > .25 ? '合格した子の話が、くわしくのっている塾です。' : '塾長が、勉強の悩みに自分の言葉で答えている塾です。'}</li>`;
    scr = `<div class="ub">${{ near: '家の近くで、うちの子に合う塾は？', rec: `${esc(S.mk.short)}で、おすすめの塾は？` }[w.k] || `${wn}で、いい所を教えて`}</div><div class="ab">よく紹介されているのは、こちらです。<ul>${(p >= .5 ? [mine, li[0], li[1]] : p >= .2 ? [li[0], li[1], mine] : li).join('')}</ul>${p < .2 ? `<span class="no">${me}の名前は、出てこない。</span>` : p < .5 ? '<span class="nz">出ないときもある</span>' : ''}</div>`;
  }
  const lk = [['塾をくらべるサイトのページ', S.pol.por < 1], ['口コミの数と点', S.rev.n < 12 || S.rev.avg < 4], ['ホームページ', S.lv.hp < 25], ['AIの対策', S.lv.llmo < 30]].filter(x => x[1]).map(x => x[0]), n = S.pol.words.length;
  return `<div class="mt8">${seg([['map', '地図'], ['seo', '検索'], ['ai', 'AIに聞く'], ['por', 'くらべる<wbr>サイト']], md, 'ph', 'n4')}</div><div class="ph"><div class="phone"><div>${scr}</div></div><div class="big3"><div>地図の順位<b>${w.map}番目</b><span class="nz">近くの塾 ${w.n}か所の中で</span></div><div>検索の順位<b>${w.seo ? w.seo + '位' : '出ない'}</b></div><div>AIで名前が出る<b class="nw">100回中 ${Math.round(w.ai * 100)}回</b>${md === 'ai' && w.ai < .5 && lk.length ? `<span class="nz">足りないもの：${lk.slice(0, 2).join('、')}</span>` : ''}</div><div>くらべるサイトの一覧<b>${Y.at ? Y.at + '番目' : 'のせていない'}</b></div><div class="nz">いま、AIで塾をさがす人は、100人のうち約${Math.round(G.aiShare(S.m) * 100)}人（ゲームの設定。毎年ふえる）</div></div></div>
${h2('ねらう言葉', `3つまで（いま${n}つ）。地図・検索・AIの対策が、その言葉に集まります`)}<table class="wt"><tr><th>言葉</th><th>月に調べる人</th><th>地図</th><th>検索</th><th>AI</th></tr>${T.map(x => `<tr class="${x.f ? 'on' : ''}"><td><button class="ck" data-a="word|${x.k}" aria-pressed="${x.f}" aria-label="${esc(x.name)}をねらう"></button><button class="lk" data-a="pw|${x.k}">${esc(x.name)}</button></td><td>${n0(x.vm + x.vs + x.va)}</td><td>${x.map}位</td><td>${x.seo ? x.seo + '位' : '−'}</td><td>${pct(x.ai)}</td></tr>`).join('')}</table><p class="le">調べる人の数は、全国の検索回数の比から、この場所に通える子どもの数に合わせた推計です。コースを開くと、ねらえる言葉がふえます。</p>`;
}
/* 直近3か月の、新しい生徒がどこから来たか */
export function visitors(S) {
  const h = S.hist.slice(-3), c = {}; for (const l of h) for (const s of l.join) c[s.src] = (c[s.src] || 0) + 1; const rows = Object.entries(c).map(([k, v]) => [CH[k] || '近所', v]).sort((a, b) => b[1] - a[1]), mx = Math.max(...rows.map(r => r[1]), 1), ask = h.reduce((a, l) => a + l.ask, 0), jn = h.reduce((a, l) => a + l.join.length, 0), wt = h.at(-1)?.wait || 0;
  return `<div class="fun"><div><b>${n0(ask)}</b><small>体験に来た子</small></div><i></i><div class="${jn ? '' : 'z'}"><b>${jn}</b><small>入った子</small></div></div>${rows.length ? `<div class="hb">${rows.map(([n, v]) => `<span>${n}</span><span><i style="width:${v / mx * 100}%"></i></span><b>${v}人</b>`).join('')}</div>` : ''}${wt ? `<p class="r b7">教える人か席が足りなくて、待ってもらった子　${wt}人</p>` : ''}`;
}
