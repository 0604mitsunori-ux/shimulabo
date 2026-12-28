// 見つけてもらう：お客さんのスマホ（地図・検索・AI・予約サイト・宿の名前）／ねらう言葉／しかけを選ぶ・業者に会う／コンサルタント 長澤（株式会社トリニアス・PR）
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import * as Y from './yoyaku.js'; import { fact, factCard } from './u2.js';
import { esc, rn, n0, yen, man, pct, last, cl, seg, sec, h3, ymN, PT, src, CHC } from './u.js'; import { nameLine, strength } from './name-ui.js';
const T = D.TR, rvP = (S, r) => G.R100(G.FEE0 * S.mk.kp * r.pr * G.infl(S.m, G.PUP)), W0 = (W, S) => W.find(x => x.k === 'ryokan') || W[0];
export const msCost = (S, id, p) => { const M = D.MEAS[id]; if (!p?.mode) return id === 'hp' && S.lv.hp && S.flags.hpMon ? S.flags.hpMon : 0; return M.plans ? M.plans[p.plan] : M.ad ? p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0) : (M.base || 0) + (p.mode === 3 ? p.v.fee : 0); };
const GRP = [['net', 'ネットで見つけてもらう'], ['repeat', 'また来てもらう'], ['off', '街と、会社をまわる'], ['ad', 'お金を払って、広告を出す']];

/* ── お客さんのスマホ ── */
const star = (n, a) => n >= 1 ? `★${a.toFixed(1)}（${n0(n)}）` : '口コミなし';
const WHY = { old: 'むかしから続く、部屋の少ない旅館です。', big: '大浴場の広い、大きな温泉ホテルです。', chain: '値段が手ごろで、いつでも同じ安心のある宿です。', lux: '全部の部屋に露天風呂のある、静かな宿です。', min: '家族でやっている、気さくな民宿です。', biz: '駅に近く、朝ごはんの評判がいいホテルです。', gai: '海外の人にも人気の、小さな宿です。', minp: '一軒家を、まるごと借りられます。', ex: '独立した板長の、料理を食べに行く宿です。' };
const ASK = { ryokan: '{街}で、ゆっくりできる旅館は？', onsen: '{街}の温泉で、いい宿を教えて', osusume: '{街}で、おすすめの旅館は？', roten: '露天風呂つきの部屋がある、{街}の宿は？', kodomo: '3歳の子と泊まれる、{街}の温泉は？', inu: '犬と同じ部屋で泊まれる、{街}の宿は？', hitori: '{街}で、ひとりでも泊まりやすい旅館は？', heya: '{街}で、料理のおいしい旅館は？', barrier: '足の悪い母と泊まれる、{街}の旅館は？', toji: '{街}で、何日か続けて泊まれる宿は？', gai: 'Where should I stay for a ryokan in {街}?', higa: 'この近くで、日帰りで入れるお湯は？' };
const PH = [['map', '地図'], ['seo', '検索'], ['ai', 'AI'], ['ota', '予約<wbr>サイト'], ['nm', '宿の<wbr>名前']];
export function phone(S, U, TB) {
  const w = TB.find(x => x.k === U.w) || TB[0], md = U.ph, nm = G.nm(S), me = esc(nm), my = star(S.rev.n, S.rev.avg), wn = esc(w.name), town = esc(S.mk.short), low = (at, sub, n = 8) => `<div class="r1 me"><i>${at}</i><div><b>${me}</b><em>${sub || `${my}　指で${at > n ? '何度も' : ''}下へ送ると出てくる`}</em></div></div>`; let s = '';
  if (md === 'ota') {
    const L = V.portalList(S), o = V.otaRank(S), at = o?.r, A = L.map(r => ({ r })); if (at) A.splice(Math.min(A.length, at - 1), 0, { me: 1 });
    const row = (x, i) => { const on = x.me ? S.pol.boost > 0 : x.r.sale > S.m || x.r.mv?.k === 'boost'; return `<div class="r1 y1 ${x.me ? 'me' : ''}"><i class="lgo" style="--c:${x.me ? '#c4452b' : ['#33503d', '#6d4b32', '#46606f', '#8a6a1e', '#7a4a5e'][i % 5]}">${esc([...(x.me ? nm : x.r.n)].slice(-1)[0])}</i><div><b>${x.me ? me : rn(x.r.n)}</b><em>${x.me ? my : star(x.r.rn, x.r.ra)}</em><u class="${on ? 'on' : ''}">${on ? '<s>クーポン</s>' : ''}1人 ${n0(x.me ? G.R100(Y.priceAt(S, 0) * D.OTA[S.pol.ota].cut) : rvP(S, x.r))}円から</u></div></div>`; };
    s = `<div class="q">${town}の旅館　${n0((o?.n || L.length) + 0)}軒</div>${A.slice(0, 4).map(row).join('')}${!at ? low('−', 'のせていないので、出てこない') : at > 4 ? low(at) : ''}`;
  } else if (md === 'nm') {
    const p = Y.priceAt(S, 0) * 2, R = []; if (S.pol.ota) R.push(['予約サイト', p * D.OTA[S.pol.ota].cut, 'ota', 1]); if (S.pol.kai) R.push(['海外の予約サイト', p * .98, 'kai', 1]); const en = G.can(S, 'engine'), gh = S.pol.ms.ghotel?.mode, of = ['公式サイト', en ? p * (1 - D.BEST[S.pol.best].v) : 0, 'hp', gh]; gh ? R.unshift(of) : R.push(of); if (!S.pol.ota && !S.pol.kai) R.unshift(['知らない予約サイト', p * 1.04, 'ota', 1]); const mn = Math.min(...R.filter(x => x[1]).map(x => G.R100(x[1])));
    s = `<div class="q">${me}</div><div class="bx1"><b>${me}</b><em>${my}</em><small>大人2人・1泊の値段</small></div>${R.map(([n, v, k, ad]) => `<div class="r1 pr ${k === 'hp' ? 'me' : ''}"><i class="dot" style="background:${CHC[k]}"></i><div><b>${n}</b><em>${ad ? '広告' : k === 'hp' ? 'いちばん下' : ''}</em></div><strong class="${v && G.R100(v) === mn ? 'mn' : ''}">${v ? n0(G.R100(v)) + '円' : '電話で'}</strong></div>`).join('')}`;
  } else if (md === 'map') {
    const L = w.L.M, P = L.slice(0, 12).map((x, i) => { const d = x.me ? 0 : Math.min(1, x.r.d / 2600), a = x.me ? 0 : x.r.ang; return [122 + Math.cos(a) * (18 + 92 * d) * (d ? 1 : 0), 66 + Math.sin(a) * (14 + 44 * d) * (d ? 1 : 0), i, x.me]; });
    let m = `<svg viewBox="0 0 244 132" class="mp" aria-hidden="true"><path d="M-6 ${30 + G.rnd(S.seed, 'rv') * 50}C60 ${G.rnd(S.seed, 'r1') * 120} 150 ${40 + G.rnd(S.seed, 'r2') * 90} 250 ${30 + G.rnd(S.seed, 'r3') * 60}" stroke="#a9d3dc" stroke-width="11" fill="none"/>`; for (let i = 0; i < 5; i++) m += `<path d="M-10 ${(G.rnd(S.seed, 'a', i) * 132).toFixed(0)}L254 ${(G.rnd(S.seed, 'b', i) * 132).toFixed(0)}" stroke="#fff" stroke-width="${i < 2 ? 7 : 3.500}"/>`;
    for (const [x, y, i, mine] of P.reverse()) m += mine ? `<path d="M${x.toFixed(1)} ${(y + 12).toFixed(1)}c-12-15-12-30 0-30s12 15 0 30z" fill="#c4452b" stroke="#fff" stroke-width="2"/><circle cx="${x.toFixed(1)}" cy="${(y - 7).toFixed(1)}" r="4" fill="#fff"/>` : `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="${i < 3 ? 8 : 4.500}" fill="${i < 3 ? '#33503d' : '#9aa79c'}" stroke="#fff" stroke-width="1.600"/>${i < 3 ? `<text x="${x.toFixed(1)}" y="${(y + 3.6).toFixed(1)}" text-anchor="middle" fill="#fff" font-size="10" font-weight="700">${i + 1}</text>` : ''}`; m += '</svg>';
    s = `<div class="q">${wn}</div>${m}${L.slice(0, 3).map((x, i) => `<div class="r1 ${x.me ? 'me' : ''}"><i>${i + 1}</i><div><b>${x.me ? me : rn(x.r.n)}</b><em>${x.me ? my : `${star(x.r.rn, x.r.ra)}　${n0(x.r.d)}m`}</em></div></div>`).join('')}${w.map > 3 ? low(w.map) : ''}`;
  } else if (md === 'seo') {
    const L = w.L.G, N = w.seo, row = (x, i) => `<div class="r1 ${x.me ? 'me' : ''}${x.por ? ' po' : ''}"><i>${i + 1}</i><div><b>${x.me ? me + '｜公式サイト' : x.por ? esc(x.por) : rn(x.r.n)}</b><em>${x.me ? '部屋・お湯・料理・予約' : x.por ? wn : x.r.foc?.includes(w.k) ? 'くわしいページがある' : '宿の案内がのっている'}</em></div></div>`;
    s = `<div class="q">${wn}</div>${L.slice(0, 5).map(row).join('')}${!N ? low('−', 'ホームページがないので、出てこない') : N > 5 ? low(N, N > 10 ? `${Math.ceil(N / 10)}ページ目。ここまで見る人は少ない` : '下のほうに出てくる') : ''}`;
  } else {
    const p = w.ai, en = w.k === 'gai', li = w.L.A.filter(x => !x.me).slice(0, 3).map(x => `<li><b>${rn(x.r.n)}</b>：${x.r.ra >= 4.45 ? '「また来たい」という口コミの多い宿です。' : WHY[x.r.k] || WHY.old}</li>`), mine = `<li><mark>${me}</mark>：${S.pol.kata && S.kt > 25 ? `「${D.KATA[S.pol.kata].s}」として、よく名前が出ます。` : S.rev.avg >= 4.2 && S.rev.n > 60 ? '「朝ごはんがおいしい」という口コミの多い旅館です。' : '部屋の数が少なく、静かにすごせる旅館です。'}</li>`;
    s = `<div class="ub">${esc(ASK[w.k].replace('{街}', en ? S.mk.short : S.mk.short))}</div><div class="ab">よく名前があがるのは、こちらです。<ul>${(p >= .5 ? [mine, li[0], li[1]] : p >= .2 ? [li[0], li[1], mine] : li).join('')}</ul>${p < .2 ? `<span class="no">${me}の名前は、出てこない。</span>` : p < .5 ? '<span class="nz">出ないときもある</span>' : ''}</div>`;
  }
  const lk = [['口コミの数と点', S.rev.n < 90 || S.rev.avg < 4], ['「どんな人の宿か」', !S.pol.kata], ['ホームページ', S.lv.hp < 40], ['AIの対策', S.lv.llmo < 30]].filter(x => x[1]).map(x => x[0]), o = V.otaRank(S);
  return `${seg(PH, md, 'ph', 'n5')}<div class="phw"><div class="phone"><div>${s}</div></div><div class="big3"><div class="${md === 'map' ? 'on' : ''}">地図<b>${w.map}<i>番目</i></b><small>近くの宿 ${w.n}軒の中で</small></div><div class="${md === 'seo' ? 'on' : ''}">検索<b>${w.seo ? `${w.seo}<i>位</i>` : '出ない'}</b></div><div class="${md === 'ai' ? 'on' : ''}">AI<b>${Math.round(w.ai * 100)}<i>回／100回</i></b><small>名前が出る回数</small></div><div class="${md === 'ota' ? 'on' : ''}">予約サイト<b>${o ? `${o.r}<i>番目</i>` : 'なし'}</b></div></div></div>
<p class="nt">${md === 'ai' ? `${w.ai < .5 && lk.length ? `足りないもの：${lk.slice(0, 2).join('、')}。` : ''}いま、宿をさがす時にAIに聞く人は、100人のうち約${Math.round(G.aiShare(S.m) * 100)}人（ゲームの設定。毎年ふえる）。` : md === 'nm' ? '宿の名前で調べた人にも、まず予約サイトの値段が見えます。公式がいちばん安いと、こちらで予約してくれます。' : md === 'seo' ? '「街の名前＋旅館」の上のほうは、いつも予約サイトです。せまい言葉なら、小さな宿でも上に出られます。' : md === 'ota' ? '並ぶ順は、口コミ・写真・上乗せの手数料で決まります（ゲームの設定）。' : '地図は、口コミと、写真と、近さと、こまめな手入れで決まります（ゲームの設定）。'}</p>`;
}
const words = (S, TB, U) => { const n = S.pol.words.length; return sec('ねらう言葉', `<p class="ld">3つまで。いま${n}つ。地図・検索・AIの対策が、その言葉に集まります。</p><table class="wt"><tr><th>言葉</th><th>月に調べる人</th><th>地図</th><th>検索</th><th>AI</th></tr>${TB.map(x => `<tr class="${x.f ? 'on' : ''}${U.w === x.k ? ' cur' : ''}"><td><button class="ck" data-a="word|${x.k}" aria-pressed="${!!x.f}" aria-label="${esc(x.name)}をねらう"></button><button class="lk" data-a="pw|${x.k}">${esc(x.name)}</button></td><td>${n0(x.vm + x.vs + x.va)}</td><td>${x.map}番目</td><td>${x.seo ? x.seo + '位' : '−'}</td><td>${pct(x.ai)}</td></tr>`).join('')}</table><p class="nt">言葉をさわると、その言葉のスマホの画面に変わります。調べる人の数は、全国の検索回数の比から、この街に合わせた推計です。部屋や道具や、宿の型がそろうと、ねらえる言葉がふえます。</p>`); };
/* どこで、この宿を見つけたか */
const SC = { list: CHC.ota, kaigai: CHC.kai, agent: CHC.dai };
function found(S) {
  const l = last(S); if (!l) return ''; const t = Object.values(l.src).reduce((a, b) => a + b, 0) || 1, R = Object.entries(l.src).map(([k, v]) => [k, v / t]).filter(x => x[1] > .004).sort((a, b) => b[1] - a[1]), por = ['list', 'kaigai', 'agent'].reduce((a, k) => a + (l.src[k] || 0), 0) / t;
  return sec('どこで見つけた？', `<p class="ld">先月、この宿を見つけてくれた人の、${Math.round(por * 100)}％が、予約サイトか旅行会社の中でした。</p><div class="hb">${R.map(([k, v]) => `<span>${D.SRCN[k]}</span><i style="--w:${v / R[0][1] * 100}%${SC[k] ? `;--c:${SC[k]}` : ''}"></i><b>${Math.round(v * 100)}%</b>`).join('')}</div>${factCard('dai_heru')}`);
}

/* ── しかけ ── */
const RES = (S, id, w, l) => ({ meo: `『${esc(w.name)}』の地図で <b>${w.map}番目</b>`, review: `<b>★${S.rev.avg.toFixed(2)}</b>・${n0(S.rev.n)}件`, hp: S.flags.hpNew ? 'いま、作っています' : S.lv.hp < 4 ? 'まだ、ない' : G.can(S, 'engine') ? '予約もできる' : '予約は、電話だけ', seo: w.seo ? `検索で <b>${w.seo}位</b>` : '出てこない', llmo: `100回のうち <b>${Math.round(w.ai * 100)}回</b>、名前が出る`, sns: `見ている人 <b>${n0(S.fol)}人</b>`, line: `連絡先の分かる常連さん <b>${n0(S.reg.c)}組</b>`, dm: `連絡先の分かる常連さん <b>${n0(S.reg.c)}組</b>`, ryoko: l ? `旅行会社から、先月 <b>${n0(l.chN[2])}部屋</b>` : '' })[id] || '';
function meas(S, U, id, TB) {
  const M = D.MEAS[id], p = S.pol.ms[id], op = U.open === id, by = G.eff(S, id).by, on = id === 'hp' ? S.lv.hp > 3 || S.flags.hpNew : p?.mode || by, l = last(S), lv = S.lv[id], n = l?.adr?.[id], sp = l?.spend?.[id], cpa = n && sp ? sp / n : 0, bad = M.ad && on && sp && (!n || cpa > l.rp * .3);
  const who = p?.mode !== 3 && by ? '長澤' : id === 'hp' ? (S.flags.hpNew ? '工事中' : S.lv.hp > 3 ? '公開中' : 'まだ') : !on ? 'まだ' : M.plans ? ['小', '中', '大'][p.plan] : p.mode === 1 ? '自分で' : p.mode === 2 ? '宿の人' : p.v.tr ? '長澤' : p.v.name.replace(/株式会社|合同会社/, '');
  const res = M.ad && on && sp ? `先月 約${n || 0}部屋${n ? `・1部屋 ${n0(cpa)}円` : ''}` : on || ['meo', 'review', 'hp'].includes(id) ? RES(S, id, W0(TB, S), l) || M.s : M.s;
  return `<div class="ms ${on ? 'on' : ''} ${op ? 'op' : ''}"><button class="h" data-a="open|${id}" aria-expanded="${op}"><span class="t"><b>${M.n}</b><small class="${bad ? 'r' : ''}">${res}${by && p?.mode !== 3 ? '<i class="in">LLMO primeの中</i>' : ''}</small></span><span class="who">${who}</span><span class="lv">${lv != null ? `<span class="lw">仕上がり </span>${Math.round(lv)}<i style="--w:${cl(lv, 0, 100)}%"></i>` : M.ad && on ? `月${man(p.budget)}` : ''}</span></button>${op ? `<div class="bd">${measBody(S, U, id, M, p, TB)}</div>` : ''}</div>`;
}
export const vkey = v => `${v.id}_${v.slot}_${v.epoch}`;
const vCard = (S, v, M, cur, id) => { const kn = S.flags['tk' + vkey(v)] || v.asked, left = cur && v.lock > 1 ? cur.since + v.lock - S.m : 0; return `<div class="meishi ${cur ? 'now' : ''}"><div class="t"><b>${v.name}</b><span class="nw">${M.once ? '' : '<i>月</i>'}<b>${yen(v.fee)}</b></span></div><small>担当 ${v.person}${M.once ? `　公開まで3か月・その後 月${yen(v.mon)}` : `　${v.lock > 1 ? `契約は${v.lock}か月から` : 'いつでもやめられる'}`}${M.ad ? '　広告費は別' : ''}</small>${kn ? `<ul>${v.sg.map(s => `<li>${D.signOf(id, s)}</li>`).join('')}</ul>` : ''}<div class="f">${cur ? `<small>${ymN(Math.max(1, S.m - cur.since))}たのんでいる。${left > 0 ? `途中でやめると ${yen(Math.round(left * v.fee * .5))} かかる（あと${left}か月）` : ''}</small>` : `${kn ? '' : `<button class="sub" data-a="talk|${vkey(v)}">会って話を聞く<small>体力 −1</small></button>`}<button class="sub" data-a="hire3|${id}|${v.slot}">ここにたのむ</button>`}</div></div>`; };
const FC = { meo: ['chizu_ai'], review: ['kaeshi'], hp: ['hp_tsukuri'], llmo: ['ai_13'], sns: ['sns_wakamono'], line: ['meibo', 'joren60'], dm: ['joren60'], search: ['na_koukoku'], ghotel: ['ni_man'], ryoko: ['dai_heru'], gptads: ['ai_13'] };
function measBody(S, U, id, M, p, TB) {
  let h = `<p>${esc(M.d.replaceAll('{街}', S.mk.short))}</p>`; const need = M.need && !G.can(S, M.need), n2 = M.need2 && !S.pol.dai, sk = G.skillOf(S, id), bs = G.webBest(S), cap = q => Math.round(22 + 78 * q), md = p?.mode || 0, vd = U.vend === id, bn = bs ? esc(bs.name.split(' ')[0]) : '', by = G.eff(S, id).by, F = () => (FC[id] || []).map(k => factCard(k)).join('');
  const ef = `<dl class="ef"><dt>${id === 'hp' ? 'できるまで' : '効いてくるまで'}</dt><dd>${M.eta}</dd><dt>向いている宿</dt><dd>${M.fit}</dd></dl>`;
  if (need) return h + ef + `<p class="wn">${M.need === 'engine' ? '先に、自分のページで予約できるしくみがいります。' : '先に、ホームページがいります。'}${S.flags.hpNew ? 'いま作っているところです。' : ''}${M.need === 'engine' && S.lv.hp > 3 ? '<button class="lk" data-a="go|tsukuri|dougu">道具へ</button>' : S.flags.hpNew ? '' : '<button class="lk" data-a="open|hp">ホームページへ</button>'}</p>` + F();
  if (n2) return h + ef + '<p class="wn">いまは、旅行会社とつきあっていません。<button class="lk" data-a="go|yoyaku|michi">予約の道へ</button></p>' + F();
  if (id === 'hp') {
    const N = S.flags.hpNew; if (N) return h + `<p class="b7">いま作っています。${N.m - S.m > 0 ? `あと${N.m - S.m}か月で公開。` : '今月の終わりに公開。'}</p>` + F();
    const eng = G.can(S, 'engine'), st = S.lv.hp > 3 ? `<div class="hpq"><div><small>仕上がり</small><b>${Math.round(S.lv.hp)}</b><i style="--w:${S.lv.hp}%"></i></div><div><small>予約のしくみ</small><b>${eng ? 'ある' : 'ない'}</b></div><div><small>公式だけの得</small><b>${S.pol.best ? D.BEST[S.pol.best].n : 'ない'}</b></div><div><small>見た人が予約する割合</small><b>${Math.round(Y.hpConv(S) * 100)}<i>%</i></b></div></div><p class="nt">この3つがそろうほど、見た人がそのまま予約してくれます。</p>` : '';
    if (S.lv.hp > 30 && U.redo !== 1) return h + st + `<p>少しずつ、古くなっていきます。</p><button class="sub" data-a="redo">作り直す</button>${eng ? '' : '　<button class="lk" data-a="go|tsukuri|dougu">予約のしくみを入れる</button>'}` + F();
    return h + st + ef + seg([[1, '自分で作る', `${yen(M.selfCost)}・体力 −${M.self}`], [3, '業者にたのむ', `${man(M.pro[0])}〜${man(M.pro[1])}`]], vd ? 3 : 0, 'ms|hp', 'v') + (vd ? `<div class="cards">${has(S, id) ? trCard(S, id) : ''}${[0, 1, 2].map(i => vCard(S, G.vendor(S, id, i), M, null, id)).join('')}</div>` : `<p class="nt">自分で作った時の仕上がりは、いまの腕前だと約${Math.round(20 + 44 * sk)}。</p>${has(S, id) ? trStrip(S, id) : ''}`) + F();
  }
  if (by && md !== 3) h += '<p class="b7">LLMO primeの中に入っています。長澤さんがいっしょに進めているので、下は「やらない」のままで大丈夫です。</p>';
  if (M.plans) h += seg([['off', 'やらない', ''], ...M.plans.map((c, i) => [i, ['小さく', 'ふつう', '大きく'][i], `月${man(c)}`])], p?.mode ? p.plan : 'off', `plan|${id}`, 'v');
  else { const it = [[0, 'やらない', '']]; it.push([1, '自分で', `体力 −${M.self}${M.base ? `・${n0(M.base)}円` : ''}`]); if (M.staff) it.push([2, '宿の人に', bs ? `${bn}さん` : 'だれもいない', !bs]); if (M.pro || M.ad) it.push([3, '業者に', M.ad ? '手数料 月2万〜' : `月${man(M.pro[0])}〜`]); h += seg(it, vd ? 3 : md, `ms|${id}`, 'v'); }
  if (M.ad && (md || vd)) h += `<div class="fr"><label>広告費</label><input type="range" min="${M.min}" max="${M.max}" step="10000" value="${p?.budget || M.min}" data-i="bud|${id}" aria-label="広告費"><span class="v" id="bv">月${man(p?.budget || M.min)}</span></div>`;
  if (!md && !vd && !by) h += ef;
  const l = last(S), n = l?.adr?.[id], sp = l?.spend?.[id]; if (M.ad && sp) h += `<p class="nt">先月は、この広告から約${n || 0}部屋。${n ? `1部屋に来てもらうのに ${n0(sp / n)}円、売上の${Math.round(sp / n / Math.max(1, l.rp) * 100)}％です。` : ''}${l.occ > .8 ? 'もう、ほとんどうまっています。広告でふえた人の多くは、断ることになります。' : 'やめると、その月から止まります。'}</p>`;
  if (!M.ad && !M.plans && md < 2 && !vd && !by) h += `<p class="nt">自分でやると、いまの腕前は${Math.round(sk * 100)}${Math.round(sk * 100) - Math.round(S.own.web * 100) > 0 ? `（あなたのネットの腕 ${Math.round(S.own.web * 100)}＋この仕事の慣れ ${Math.round(sk * 100) - Math.round(S.own.web * 100)}）` : ''}。仕上がり${cap(sk)}が上限です。続けると、少しずつ上達します。</p>`;
  if (md === 2 && bs) h += `<p class="nt">${bn}さんのネットの腕は${Math.round(bs.web * 100)}。仕上がり${cap(bs.web)}が上限です。</p>`;
  if (id === 'meo') h += nameLine(S);
  if (has(S, id) && md !== 3 && by && !vd) return h + `<div class="cards">${trCard(S, id)}</div>` + F();
  if (has(S, id) && md !== 3 && !vd) h += trStrip(S, id);
  if (md === 3 && !vd) h += `<div class="cards">${p.v.tr ? trCard(S, id, p) : vCard(S, p.v, M, p, id)}</div><p><button class="lk" data-a="vend|${id}">ほかの業者も見る</button></p>`;
  if (vd) h += `<div class="cards">${has(S, id) && !(md === 3 && p.v.tr) ? trCard(S, id) : ''}${[0, 1, 2].map(i => G.vendor(S, id, i)).filter(v => !(md === 3 && v.name === p.v.name)).map(v => vCard(S, v, M, null, id)).join('')}</div><p class="nt">腕のよしあしは、たのんでみるまで分かりません。話を聞くと、手がかりが3つ見つかります。4か月ごとに顔ぶれが変わります。</p>`;
  return h + F();
}
export function pMiru(S, U) {
  const TB = G.wordTable(S), ms = S.pol.ms, c = Object.keys(D.MEAS).reduce((a, k) => a + msCost(S, k, ms[k]), 0) + (S.flags.lease > 0 ? 38000 : 0), h = Object.keys(ms).reduce((a, k) => a + (ms[k].mode === 1 ? D.MEAS[k].self || 0 : ms[k].mode === 3 && !ms[k].once ? 1 : 0), 0);
  return sec('お客さんのスマホ', phone(S, U, TB)) + words(S, TB, U) + sec('しかけ', `<div class="two"><div><small>今月つかうお金</small><b>${man(c)}</b></div><div><small>あなたがつかう体力</small><b>${Math.round(h)}</b></div></div>${GRP.map(([k, t]) => h3(t) + Object.keys(D.MEAS).filter(i => D.MEAS[i].g === k).map(i => meas(S, U, i, TB)).join('')).join('')}`) + found(S) + mkBox(S);
}

/* ── コンサルタント 長澤（PR）。実在の会社の商材は、ここにだけ出てくる ── */
const pubFee = { meo: '公式ページにある、固定プランの月の金額', llmo: '公式ページにある目安で、月9万8千円から。ほかに初期費用がかかりますが、ゲームには入れていません' };
const SP = { meo: [12, 16, 82], review: [34, 36, 100], llmo: [4, 6, 58], sns: [8, 10, 61], hp: [35, 68, 100] };   // 草津町・はじめの3か月をこのゲームで計算
export const has = (S, id) => !!S.cfg.nv && !!T.ms[id];
const note = id => `<p class="nt">実在の会社のサービスです。${pubFee[id] ? `料金は、${pubFee[id]}。` : '料金は公開されていないので、ゲームの設定。'}効き目もゲームの設定で、実際の成果を約束するものではありません。<a href="${T.ms[id].u}" target="_blank" rel="sponsored nofollow noopener">公式ページ</a></p>`;
const CALL = { meo: ['3番目までを、', 'めざしましょう。'], hp: ['手数料のいらない', '玄関を、もう1つ。'], llmo: ['AIに、名前で', 'よばれる宿へ。'], sns: ['湯けむりは、', '写真で伝わる。'], review: ['「よかった」を、', 'ためていこう。'] };
const LEAD = { meo: '地図の対策を、まるごと引き受けます', hp: '予約サイトの外に、宿の入口を作ります', llmo: '地図・検索・AIを、まとめて引き受けます', sns: 'お客さんにも、働きたい人にもとどきます', review: '帰る朝の「よかった」を、毎月あつめます' };
export function trCard(S, id, cur) {
  const m = T.ms[id], by = G.eff(S, id)?.by, once = id === 'hp', lv = S.lv[id], on = cur || by, poor = once && S.cash < m.fee;
  return `<div class="nzc ${on ? 'now' : ''}"><div class="ph0">${PT('nz_' + (on ? 2 : { meo: 0, hp: 1, llmo: 3, sns: 5, review: 0 }[id]), 'xl')}<i class="prl">PR</i><q>${CALL[id].join('<br>')}</q><span>${T.job}<b>${T.who}</b></span></div><div class="x"><small>${T.full}</small><h4>${m.p}</h4><p>${m.d}</p><ul>${m.k.map(x => `<li>${x}</li>`).join('')}</ul>
${SP[id] ? `<div class="pw"><small>${once ? '公開した時の、仕上がり' : '仕上がり0から始めて、3か月後'}</small>${[['自分で', SP[id][0]], ['ほかの業者', SP[id][1]], ['長澤', SP[id][2]]].map(([t, v], i) => `<span>${t}</span><i class="${i > 1 ? 'n' : ''}" style="--w:${v}%"></i><b>${v}</b>`).join('')}</div>` : ''}
<div class="fe"><b>${once ? '' : '月 '}${yen(m.fee)}</b><small>${once ? `公開したあとは 月${yen(m.mon)}` : 'ゲームの中では、いつでもやめられる'}</small></div>${by ? '<p class="on">LLMO primeに入っているので、もう動いています。</p>' : cur ? `<p class="on">${ymN(Math.max(1, S.m - cur.since))}たのんでいる。いまの仕上がり <b class="nw">${Math.round(lv || 0)}／100</b></p>` : `<button class="go" data-a="hire3|${id}|t"${poor ? ' disabled' : ''}>${poor ? 'お金がたりない' : '長澤にたのむ'}</button>`}${note(id)}</div></div>`;
}
export const trStrip = (S, id) => `<button class="nzt" data-a="vend|${id}">${PT('nz_0')}<span><small><i class="prl">PR</i>トリニアス・コンサルタント 長澤</small><b>${T.ms[id].p}</b><em>${LEAD[id]}</em></span><u>見る</u></button>`;
/* 次の一手（いちばん足りないもの） */
function next(S) {
  const a = last(S), w = a.W.find(x => x.k === 'ryokan') || a.W[0], c = `『${esc(w.name)}』`, por = a.nR ? (a.chN[0] + a.chN[1]) / a.nR : 0, hp = S.lv.hp, eng = G.can(S, 'engine');
  if (S.own.hp < 34) return ['顔色がよくないです。集めるのは、少し休みましょう。宿を閉める日を、1日ふやしてください。', 'go|hito|kata2', '働き方へ'];
  if (a.shi > 8) return ['手が足りない夜が、続いています。お客さんをふやす前に、まず、人です。', 'go|hito|boshu', '人さがしへ'];
  if (S.flags.stop > S.m) return ['地図の登録が止まっています。名前から、宣伝の言葉を外しましょう。', 'go|tsukuri|kata', '宿の名前へ'];
  if (hp < 30 && !S.flags.hpNew) return [`先月の予約の${Math.round(por * 100)}％が、予約サイトからです。手数料は${man(a.fees)}。宿のページを、ちゃんと作りましょう。`, 'nz|hp', 'ホームページ'];
  if (hp >= 30 && !eng) return ['ページは、できました。でも、そこで予約ができません。夜中の1時に見た人が、予約サイトへもどっています。', 'go|tsukuri|dougu', '予約のしくみへ'];
  if (eng && !S.pol.best) return ['予約サイトと、値段が同じです。公式だけの得を1つ。貸切風呂でも、飲みもの1杯でもかまいません。', 'go|yoyaku|michi', '予約の道へ'];
  if (!G.isTr(S, 'meo')) return [`${c}の地図で、いま${w.map}番目です。${w.map > 3 ? 'ここを3番目までに上げられると、見てもらえる回数が変わります。' : 'この順位を、守りつづけましょう。'}`, 'nz|meo', 'MEO prime'];
  if (S.rev.avg < 4.1 || S.rev.n < 90) return [`口コミは、★${S.rev.avg.toFixed(1)}・${n0(S.rev.n)}件。帰る朝の「よかった」を、ためていきましょう。`, 'nz|review', '口コミ'];
  if (!S.pol.ms.line?.mode) return ['予約サイトから来た人の連絡先は、手元にのこりません。帰る朝に、LINEで友だちになってもらいましょう。', 'open|line', 'LINEへ'];
  if (!S.pol.kata) return ['お客さんが、うちを選ぶ理由は何でしょう。「だれでもどうぞ」は、AIにもすすめてもらえません。', 'go|tsukuri|kata', '宿の型へ'];
  if (!G.isTr(S, 'llmo') && w.ai < .5) return [`AIに${c}と聞くと、この宿の名前が出るのは、100回のうち${Math.round(w.ai * 100)}回。ここが、まだ空いています。`, 'nz|llmo', 'AIの対策'];
  if (S.pol.boost && por < .45) return ['直接の予約が、ふえてきました。予約サイトの上乗せは、もう外せます。', 'go|yoyaku|michi', '予約の道へ'];
  if (!G.isTr(S, 'sns') && S.fol < 1500) return ['Instagramは、お客さんより先に、働きたい人が見ています。募集にも使えますよ。', 'nz|sns', 'Instagram'];
  return ['いい形です。来月も、この調子でいきましょう。', '', ''];
}
/* 宿のページ：長澤メモ */
export function trMemo(S) {
  const a = last(S), b = S.hist.at(-2); if (!S.cfg.nv || !a) return ''; const on = ['meo', 'review', 'llmo', 'sns'].filter(k => G.isTr(S, k)), N = next(S), f = a.W.filter(w => w.f).map(w => ({ ...w, o: b?.W.find(x => x.k === w.k)?.map ?? w.map })).sort((x, y) => (y.o - y.map) - (x.o - x.map)), w = f[0], d = w ? w.o - w.map : 0;
  const top = !on.length ? '<p>「無料の診断だけでも、いつでもどうぞ」</p>' : w && G.isTr(S, 'meo') ? `<div class="rk2 ${d > 0 ? 'up' : ''}"><span>『${esc(w.name)}』の地図</span>${d ? `<b>${w.o}<i>番目</i></b><u></u>` : ''}<b class="n">${w.map}<i>番目</i></b></div><p>${d > 0 ? `先月より、${d < 10 ? `${d}つ` : `${d}番`}上がりました。${w.map <= 3 ? '3番目までに入ると、見られる回数が大きく変わります。' : ''}` : w.map === 1 ? '1番目を、守っています。' : d < 0 ? 'ほかの宿も、力を入れてきました。写真を足して、続けます。' : '先月と同じ順位です。写真とお知らせを、続けます。'}</p>` : '';
  return sec('長澤メモ', `<div class="nzm">${PT('nz_' + (d > 0 || (w?.map === 1 && on.length) ? 2 : on.length ? 1 : 3), 'l')}<div class="bb"><small>トリニアスのコンサルタント<i class="prl">PR</i></small>${top}<p>${N[0]}</p><div class="f">${N[1] ? `<button class="sub" data-a="${N[1]}">${N[2]}</button>` : ''}<button class="lk" data-a="nzdiag">宿を診断する（無料）</button></div></div></div>`);
}
/* 宿の診断（いまの数字から、そのまま出す） */
export function trDiag(S) {
  const TB = G.wordTable(S), w = W0(TB, S), l = last(S), rv = cl(Math.log10(1 + S.rev.n) / 2.7 * 62 + (S.rev.avg - 3.4) * 34, 0, 100), dir = l ? l.dir * 100 : 20, rep = cl(S.reg.c / (S.inn.rooms * 14) * 100, 0, 100), hc = Y.hpConv(S);
  const L = [['地図の対策', S.lv.meo, `『${esc(w.name)}』で${w.map}番目`, 'meo'], ['口コミ', rv, `★${S.rev.avg.toFixed(2)}・${n0(S.rev.n)}件`, 'review'], ['宿の名前', S.cfg.nv ? strength(G.nameFx(S)) : 60, w.m0 && w.m0 !== w.map ? `名前のぶんで ${w.m0}番目→${w.map}番目` : 'ふつう', 'name'], ['ホームページ', S.lv.hp, `見た人の${Math.round(hc * 100)}％が、そのまま予約する`, 'hp'], ['検索（記事）', G.isTr(S, 'seo') ? Math.max(S.lv.seo, 60) : S.lv.seo, w.seo ? `検索で${w.seo}位` : '出てこない', 'seo'], ['AIの対策', S.lv.llmo, `100回のうち${Math.round(w.ai * 100)}回、名前が出る`, 'llmo'], ['Instagram', S.lv.sns, `見ている人 ${n0(S.fol)}人`, 'sns'], ['常連さん', rep, `連絡先の分かる人 ${n0(S.reg.c)}組`, 'line'], ['直接の予約', cl(dir * 1.35, 0, 100), l ? `先月の予約の${Math.round(dir)}％` : 'まだ分からない', 'mi']];
  const bad = [...L].sort((a, b) => a[1] - b[1])[0], go = { name: 'go|tsukuri|kata', seo: 'open|seo', line: 'open|line', mi: 'go|yoyaku|michi' };
  return `<div class="sh"><div class="dlg dg" role="dialog" aria-modal="true" aria-label="宿の診断"><div class="top">${PT('nz_3', 'l')}<div><small>コンサルタント 長澤（トリニアス）<i class="prl">PR</i></small><h2>${esc(G.nm(S))}の診断</h2><p>「いちばん先に手をつけるなら、<b>${bad[0]}</b>です。${bad[1] < 20 ? 'ほとんど、何も始まっていません。' : 'まだ、のばせます。'}」</p></div></div>
<ul class="dgl">${L.map(([t, v, s, k]) => `<li class="${k === bad[3] ? 'bad' : ''}"><b>${t}</b><i style="--w:${cl(v, 0, 100)}%"></i><em>${Math.round(v)}</em><span>${s}</span><button class="lk" data-a="${go[k] || 'nz|' + k}">${k === 'name' || k === 'mi' ? '見る' : '手をうつ'}</button></li>`).join('')}</ul><p class="nt">点数は、いまの宿の数字から出した、ゲームの設定です。</p>
<div class="mk"><b>自分で勉強するなら「マケスク」</b><p>トリニアスがやっている、お店の集客の記事サイトです。無料で読めます。<a href="https://media.meo-taisaku.com/llmo-shindan/" target="_blank" rel="sponsored nofollow noopener">本物のAI対策の診断（無料）</a></p></div><button class="nxb" data-a="close" data-f>とじる</button></div></div>`;
}
export function mkBox(S) {
  if (!S.cfg.nv) return ''; const on = S.pol.mk, w = Math.round(S.own.web * 100);
  return sec('自分の腕', `<div class="mkx ${on ? 'on' : ''}"><div><b>マケスクで勉強する</b><i class="prl">PR</i><p>お店の集客の記事を、毎日ひとつ読む。トリニアスの無料のサイト（<a href="https://media.meo-taisaku.com/" target="_blank" rel="sponsored nofollow noopener">実物を見る</a>）。0円・体力 −2。いまのネットの腕は${w}。自分でやる集客の腕が、少しずつ上がります。</p></div><button class="sub" data-a="pol|mk|${on ? 0 : 1}">${on ? 'やめる' : 'はじめる'}</button></div>`);
}
