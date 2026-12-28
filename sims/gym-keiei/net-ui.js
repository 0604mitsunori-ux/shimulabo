// 集客：見つけてもらう（お客さんのスマホ・ねらう言葉・どこで知ったか） ／ しかけ（15の手・業者・コンサルタント 長澤＝株式会社トリニアス・PR） ／ 見学と体験（ひと月の流れ・むかえ方・キャンペーン）
import * as D from './data.js'; import * as G from './engine.js'; import { factCard } from './u2.js'; import { ysB, P1 } from './pages.js';
import { esc, rn, n0, yen, man, pct, last, cl, seg, sec, h3, ymN, PT } from './u.js'; import { strength, renameBox } from './name-ui.js';
const T = D.TR, sp = (...L) => L.map(t => `<span>${t}</span>`).join(''), star = (n, a) => n >= 1 ? `★${a.toFixed(1)}（${n0(n)}）` : '口コミなし', nin = v => v >= 9.5 || Number.isInteger(v) ? n0(v) : v < .05 ? '0' : v.toFixed(1), sgn = (v, f = nin) => { const t = f(Math.abs(v)); return (v < 0 && t !== '0' ? '−' : '＋') + t; };
const F = L => (L || []).map(k => factCard(k)).join(''), wOf = (W, k) => W.find(x => x.k === k) || W.find(x => x.k === 'gym') || W[0], w1 = (S, W) => wOf(W, S.pol.words[0]);

/* ── 計算：もし、こうだったら（もとの店は、変えない） ── */
const alt = (S, f) => { const X = { ...S, flags: { ...S.flags }, lv: { ...S.lv }, own: { ...S.own, u: { ...S.own.u } }, pol: { ...S.pol, ms: { ...S.pol.ms } }, wk: null }; f?.(X); return X; };
/* 今月、どの道から何人が見に来て、何人が入会しそうか */
export function mikomi(S0, f) {
  const S = alt(S0, f), W = G.wordTable(S), d = G.demand(S, W), k = D.TRI[S.pol.tri].v * Math.sqrt(G.campJ(S)), L = {}, J = {}, K = {}; let look = 0, join = 0; S.wk ||= G.work(S);
  for (const c in d.out) for (const s in d.out[c]) { const v = d.out[c][s] * k, j = v * G.convOf(S, s, c); L[c] = (L[c] || 0) + v; J[c] = (J[c] || 0) + j; (K[s] ||= [0, 0])[0] += v; K[s][1] += j; look += v; join += j; }
  return { W, L, J, K, look, join, r: look ? join / look : 0 };
}
/* 3か月つづけた時：ゲームの本番の計算を、写しで3か月すすめる how＝self 自分・staff 働く人・ven ほかの業者（まん中の腕）・tr 長澤 */
const LC = new Map(); function sim3(S, id, how) {
  const key = [S.seed, S.m, S.tick || 0, S.cfg.code, id, how].join(); if (LC.has(key)) return LC.get(key); let o = { lv: S.lv, fol: S.fol, dn: 0 }; const st = Math.max(1, Math.ceil(S.mem.length / 40)), wt = c => Math.max(1, c.reg + .4 * c.far);
  try {
    const X = JSON.parse(JSON.stringify({ ...S, mem: S.mem.filter((e, i) => i % st === 0), hist: S.hist.slice(-2), log: [], ev: [], news: [], cnt: null, wk: null })), v = how === 'tr' ? G.trin(id) : how === 'ven' ? { ...G.vendor(X, id, 0), q: .56, lock: 1, name: 'ほかの業者' } : null; X.cash = 1e8; X.over = null; if (id === 'hp') { X.flags.hpNew = null; X.lv.hp = Math.min(X.lv.hp, 1); }
    G.act(X, ['ms', id, { mode: how === 'self' ? 1 : how === 'staff' ? 2 : 3, v }], true);
    if (id === 'hp') o = { lv: { ...S.lv, hp: X.flags.hpNew?.q ?? 0 }, fol: S.fol, dn: 0 }; else { const c0 = wt(G.count(S)); let dn = 0; for (let i = 0; i < 3; i++) { X.ev = []; X.over = null; X.cash = 1e8; X.own.hp = 80; const n = X.rev.n; G.step(X); dn += (X.rev.n - n) * c0 / wt(G.count(X)); } o = { lv: { ...X.lv }, fol: X.fol, dn }; }
  } catch (e) { /* 計算できない時は、いまのまま */ }
  if (LC.size > 160) LC.clear(); LC.set(key, o); return o;
}
const after = (S, id, how) => mikomi(S, X => { const o = sim3(S, id, how), v = o.lv; X.lv[id] = v[id]; if (id === 'sns') X.fol = o.fol; if (id === 'llmo' && how === 'tr') { X.lv.meo = Math.max(X.lv.meo, v.meo); X.lv.seo = Math.max(X.lv.seo, v.seo); } if (id !== 'hp') X.pol.ms[id] = { mode: how === 'self' ? 1 : how === 'staff' ? 2 : 3, v: how === 'tr' ? G.trin(id) : how === 'ven' ? { q: .56 } : undefined, since: S.m, plan: 1, budget: 0 }; });
/* 1か月に使うお金 */
export const msCost = (S, id, p = S.pol.ms[id]) => { const M = D.MEAS[id], up = G.infl(S.m, .015); if (id === 'hp') return S.flags.hpMon && S.lv.hp ? S.flags.hpMon * up : 0; if (!p?.mode) return 0; return M.plans ? M.plans[p.plan] * up : M.ad ? p.budget + (p.mode === 3 ? Math.max(p.v.fee, p.budget * .2) : 0) : ((M.base || 0) + (p.mode === 3 ? p.v.fee : 0)) * up; };
/* 先月、見に来た人：人の数なので、まるい数に（順番を待っていて、すぐ入会した人も、来た人に入れる） */
const vis = l => { const o = {}; for (const c in D.CHN) { const v = Math.max(Math.round(l.lookC[c] || 0), l.joinC[c] || 0); if (v) o[c] = v; } return o; }, visN = l => Object.values(vis(l)).reduce((a, b) => a + b, 0);
/* 先月、その広告から見に来た人 */
const adN = (l, id) => { const t = Object.values(l?.adr || {}).reduce((a, b) => a + b, 0); return t ? Math.round((vis(l).ads || 0) * l.adr[id] / t) : 0; };

/* ── お客さんのスマホ ── */
const WHY = {
  h24: '24時間あいています。ひとりで、だまって通いたい人に。', conv: '会費がとても安く、短い時間だけ動きたい人に向いています。', big: 'プールやお風呂もあり、教室の数が多めです。', pers: '先生が、1対1でついてくれます。', pila: '機械を使う、ピラティスの教室です。',
  onna: '女の人だけの店で、<span class="nw">1回30分</span>で終わります。', kids: 'とび箱や鉄ぼうを教えてくれる、子どもの教室です。', kick: '音楽に合わせて、キックの練習ができます。', city: '市の施設で、1回ずつ払えます。', ex: '先生がひとりで開いた、小さな店です。',
};
const ASK = {
  gym: '{街}で、通いやすいジムは？', near: 'この近くに、ジムはある？', osusume: '{街}でおすすめのジムを、3つ教えて', h24: '{街}で、夜中でも行けるジムは？', hatsu: '運動が苦手でも通えるジムは、{街}にある？', josei: '{街}に、女の人だけのジムはある？', pers: '{街}で、1対1で教えてくれる所は？',
  pila: '{街}で、ピラティスの機械がある教室は？', senior: '{街}で、60代の母が通えるジムは？', kids: '{街}で、小学生の体操教室をさがしています', omo: '{街}で、重いバーベルを使えるジムは？', yasui: '{街}で、いちばん安いジムは？',
};
/* AIがこの店を紹介する時の一言：店が本当にやっている事から */
const mineWhy = S => S.pol.kata && S.kt > 25 ? `「${D.KATA[S.pol.kata].s}」として、名前があがります。` : S.pol.ban >= 2 ? 'はじめの3回は、先生がいっしょに回ってくれます。' : S.pol.tri === 3 ? 'まず30分、話を聞いてくれます。' : S.pol.cls ? '教室もある、街のジムです。' : S.rev.n >= 60 && S.rev.avg >= 4 ? `口コミの点が★${S.rev.avg.toFixed(1)}の、街のジムです。` : '街の、小さなジムです。';
const PH = [['map', '地図'], ['seo', '検索'], ['ai', 'AI'], ['name', '店の名前']], O24 = { h24: 1, conv: 1 };
function screen(S, w, md) {
  const me = esc(G.nm(S)), my = star(S.rev.n, S.rev.avg), wn = esc(w.name), stop = S.flags.stop > S.m, q = t => `<p class="pq">${t}</p>`;
  const low = (at, sub) => `<div class="rw me"><i>${at}</i><div><b>${me}</b><em>${sub}</em></div></div>`, pull = n => n > 8 ? '指で何度も下へ送ると、出てくる' : '指で下へ送ると、出てくる';
  if (md === 'map') {
    const L = w.L.M.filter(x => !(stop && x.me)), r = (...k) => G.rnd(S.seed, 'mp', ...k), P = w.L.M.slice(0, 15).map((x, i) => { const d = x.me ? 0 : .16 + .84 * Math.min(1, x.r.d / 2400), a = x.me ? 0 : x.r.ang; let X = 150 + Math.cos(a) * 128 * d, Y = 72 + Math.sin(a) * 58 * d; if (!x.me && Math.abs(X - 150) < 27 && Y > 32 && Y < 92) X = 150 + (X < 150 ? -28 : 28); return [X, Y, i, x.me]; });
    for (let k = 0; k < 8; k++) for (const a of P) for (const b of P) { if (a === b || a[3] || a[2] < b[2]) continue; const u = a[0] - b[0], v = a[1] - b[1], z = Math.hypot(u, v) || 1, w = a[2] < 3 && b[2] < 3 ? 24 : 17; if (!b[3] && z < w) { a[0] = cl(a[0] + (u || 1) / z * (w - z + 1), 12, 288); a[1] = cl(a[1] + (v || 1) / z * (w - z + 1), 12, 132); } }
    let m = `<svg viewBox="0 0 300 144" class="mp" aria-hidden="true"><rect width="300" height="144" fill="#e8ebe3"/><path d="M${r(1) * 200} -4h${54 + r(2) * 30}l8 40-${70 + r(3) * 20} 9z" fill="#cfe2c2"/><path d="M-6 ${84 + r(4) * 50}C80 ${60 + r(5) * 70} 190 ${90 + r(6) * 50} 306 ${70 + r(7) * 60}" stroke="#a9cfe0" stroke-width="12" fill="none"/>`;
    for (let i = 0; i < 6; i++) m += i % 2 ? `<path d="M${(r('a', i) * 300).toFixed(0)} -4L${(r('b', i) * 300).toFixed(0)} 150" stroke="#fff" stroke-width="${i < 2 ? 8 : 4}"/>` : `<path d="M-6 ${(r('a', i) * 144).toFixed(0)}L306 ${(r('b', i) * 144).toFixed(0)}" stroke="#fff" stroke-width="${i < 2 ? 8 : 4}"/>`;
    const ry = 22 + r(8) * 90; m += `<path d="M-6 ${ry}L306 ${ry + 14}" stroke="#7b838a" stroke-width="4"/><path d="M-6 ${ry}L306 ${ry + 14}" stroke="#fff" stroke-width="2" stroke-dasharray="9 7"/>`;
    for (const [x, y, i, mine] of P.reverse().sort((a, b) => !!a[3] - !!b[3])) m += mine ? (stop ? `<circle cx="${x}" cy="${y}" r="10" fill="none" stroke="#6c747b" stroke-width="2" stroke-dasharray="4 3"/>` : `<path d="M${x} ${y + 9}c-15-18-15-37 0-37s15 19 0 37z" fill="#d7263d" stroke="#fff" stroke-width="2"/><circle cx="${x}" cy="${y - 13}" r="5" fill="#fff"/>`) : i < 3 ? `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="10" fill="#17191c" stroke="#fff" stroke-width="2"/><text x="${x.toFixed(1)}" y="${(y + 4.6).toFixed(1)}" text-anchor="middle" fill="#fff" font-size="13" font-weight="700">${i + 1}</text>` : `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5" fill="#6c747b" stroke="#fff" stroke-width="1.6"/>`;
    const row = (x, i) => `<div class="rw${x.me ? ' me' : ''}"><i>${i + 1}</i><div><b>${x.me ? me : rn(x.r.n)}</b><em>${x.me ? my : star(x.r.rn, x.r.ra)}${x.me ? '' : `　${n0(Math.round(x.r.d / 10) * 10)}m`}</em></div><u>${(x.me ? S.pol.open === 2 : O24[x.r.k]) ? '<s>24時間</s>' : ''}月${n0(x.me ? S.pol.fee : x.r.fee)}円</u></div>`;
    return q(wn) + m + '</svg>' + L.slice(0, 3).map(row).join('') + (stop ? low('−', '地図の登録が、止まっている') : w.map > 3 ? low(w.map, `${my}　${pull(w.map)}`) : '');
  }
  if (md === 'seo') {
    const L = w.L.G, N = w.seo, row = (x, i) => { const [a, b] = x.por ? x.por.split('｜') : []; return `<div class="rw${x.me ? ' me' : x.por ? ' po' : ''}"><i>${i + 1}</i><div><b>${x.me ? `${me}｜公式ページ` : x.por ? esc(b || a) : rn(x.r.n)}</b><em>${x.me ? '会費・店の中・先生・やめ方' : x.por ? `<s>${esc(b ? a : 'まとめ')}</s>${esc(S.mk.short)}の店を、まとめて紹介` : x.r.foc?.includes(w.k) ? 'この言葉の、くわしいページがある' : '会費と、場所の案内'}</em></div></div>`; };
    return q(wn) + L.slice(0, 6).map(row).join('') + (!N ? low('−', 'ホームページがないので、出てこない') : N > 6 ? low(N, N > 10 ? `${Math.ceil(N / 10)}ページ目。ここまで見る人は、少ない` : pull(N)) : '');
  }
  if (md === 'ai') {
    const p = w.ai, li = w.L.A.filter(x => !x.me).slice(0, 3).map(x => `<li><b>${rn(x.r.n)}</b>${WHY[x.r.k] || WHY.ex}</li>`), mine = `<li class="me"><b>${me}</b>${mineWhy(S)}</li>`;
    return `<p class="ub">${esc(ASK[w.k].replace('{街}', S.mk.short))}</p><div class="ab"><p>近くで名前があがるのは、この店です。</p><ol>${(p >= .5 ? [mine, li[0], li[1]] : p >= .2 ? [li[0], li[1], mine] : li).join('')}</ol>${p < .2 ? `<p class="no">「${me}」の名前は、出てきませんでした。</p>` : p < .5 ? `<p class="no y">${sp('聞くたびに、変わります。', '出ない時も、あります。')}</p>` : ''}</div>`;
  }
  const O = D.OPEN[S.pol.open], hp = S.lv.hp > 3; if (stop) return q(me) + (hp ? `<div class="rw me"><i>1</i><div><b>${me}｜公式ページ</b><em>会費・店の中・先生・やめ方</em></div></div>` : '') + '<p class="no">地図の登録が、止まっています。店の名前で調べても、電話も、道順も、口コミも、出てきません。</p>'; return q(me) + `<div class="pf"><b>${me}</b><em>${my}</em><div class="bt"><span>電話</span><span>道順</span><span class="${hp ? '' : 'x'}">${hp ? 'ページ' : 'ページなし'}</span></div><dl><dt>開いている時間</dt><dd>${O.n}</dd><dt>会費</dt><dd>月${n0(S.pol.fee)}円</dd><dt>場所</dt><dd>${esc(S.mk.short)}・${D.LOCS[S.cfg.loc].n}</dd></dl></div>${hp ? '' : '<p class="no">店の中の写真も、先生の顔も、どこにも出てきません。</p>'}`;
}
/* 1番の店との差：どこで差がついているか */
function gap(S, w) {
  const L = w.L.M, t = L[0], stop = S.flags.stop > S.m; if (stop) return `<p class="wn">地図の登録が、止まっています。あと${ymN(S.flags.stop - S.m)}は、地図で調べても出てきません。${G.nameFx(S).ad ? '店の名前から、宣伝の言葉を外しましょう。<button class="lk" data-a="ph|name">店の名前へ</button>' : ''}</p>`;
  if (t.me) { const s = L[1], d = s ? t.s - s.s : 9; return `<p class="ok2">いま、1番目です。${s ? `2番目の「${rn(s.r.n)}」${d < 5 ? 'が、すぐうしろにいます。' : 'とは、少し差があります。'}` : ''}手をとめると、3か月ほどで追いつかれます。</p>`; }
  const r = t.r, a = v => 9.5 * Math.log10(1 + v), R = [['手入れの点', `${Math.round(S.lv.meo)}点`, `${Math.round(r.map)}点`, .4 * (r.map - S.lv.meo), 'open|meo', '地図の対策'], ['口コミの数', `${n0(S.rev.n)}件`, `${n0(r.rn)}件`, a(r.rn) - a(S.rev.n), 'open|review', '口コミのお願い'], ['口コミの点', `★${S.rev.avg.toFixed(1)}`, `★${r.ra.toFixed(1)}`, 15 * (r.ra - S.rev.avg), 'open|review', '口コミのお願い'], ['この言葉を、ねらっているか', w.f ? 'はい' : 'いいえ', r.foc?.includes(w.k) ? 'はい' : 'いいえ', w.f ? -1 : r.foc?.includes(w.k) ? 7 : 5, `word|${w.k}`, 'この言葉をねらう']], b = [...R].sort((x, y) => y[3] - x[3])[0];
  return `<table class="gp"><tr><th>1番の店との差</th><th class="nw">あなたの店</th><th>${rn(r.n)}</th></tr>${R.map(x => `<tr class="${x === b && b[3] > 1 ? 'on' : ''}"><td>${x[0]}${x === b && b[3] > 1 ? '<em>いちばんの差</em>' : ''}</td><td>${x[1]}</td><td>${x[2]}</td></tr>`).join('')}</table>${b[3] > 1 ? `<p class="nt">地図の順番は、手入れ・口コミ・近さ・言葉で決まります（ゲームの設定）。<button class="lk" data-a="${b[4]}">${b[5]}へ</button></p>` : ''}`;
}
function hint(S, U, w, md) {
  if (md === 'map') return gap(S, w); if (md === 'name') return `<div class="mt12">${renameBox(S, U)}</div>`;
  if (md === 'seo') { const p = w.L.G.slice(0, 5).filter(x => x.por).length; return `<p class="ld">上の5つ${p === 5 ? 'は、<b>ぜんぶ</b>、おすすめをまとめた記事や、さがすためのサイトです。' : p ? `のうち、<b>${p}つ</b>は、おすすめをまとめた記事や、さがすためのサイトです。` : 'には、店のページが、ならんでいます。'}${p ? `小さな店が、広い言葉で上に出るのは、むずかしい。せまい言葉なら、勝てます。` : 'この言葉なら、小さな店でも上に出られます。'}</p><div class="row">${S.lv.hp < 4 ? '<button class="sub" data-a="open|hp">ホームページを作る</button>' : '<button class="sub" data-a="open|seo">検索の対策へ</button>'}<button class="sub" data-a="open|port">ジムさがしのサイトにのせる</button></div>`; }
  const L = [['口コミの数と点', S.rev.n < 90 || S.rev.avg < 4, 'open|review'], ['「だれの店か」', !S.pol.kata, 'go|mise|kata'], ['ホームページ', S.lv.hp < 40, 'open|hp'], ['AIの対策', S.lv.llmo < 30, 'open|llmo']].filter(x => x[1]);
  return `<p class="ld">ジムをさがす時にAIに聞く人は、いま100人のうち${n0(G.aiShare(S.m) * 100)}人ほど。毎年ふえます（ゲームの設定）。</p>${w.ai < .5 && L.length ? `<p class="tari"><b>足りないもの</b>${L.slice(0, 4).map(x => `<button class="lk" data-a="${x[2]}">${x[0]}</button>`).join('')}</p>` : ''}`;
}
function phone(S, U, TB) {
  const w = wOf(TB, U.w), md = PH.some(x => x[0] === U.ph) ? U.ph : 'map', stop = S.flags.stop > S.m, on = S.pol.words.map(k => TB.find(x => x.k === k)).filter(Boolean), Q = on.some(x => x.k === w.k) ? on : [...on, w];
  const val = { map: stop ? ['出ない', '登録が止まっている'] : [`${w.map}<i>番目</i>`, `${n0(w.n)}か所の中で`], seo: w.seo ? [`${w.seo}<i>番目</i>`, 'まとめ記事も入れて'] : ['出ない', 'ページがない'], ai: [`${Math.round(w.ai * 100)}<i>回</i>`, '100回聞いた時に'], name: [`${Math.round(strength(G.nameFx(S)))}<i>点</i>`, 'ふつうは、56点'] };
  return `<div class="wch"><span>調べる言葉</span>${Q.map(x => `<button data-a="pw|${x.k}" aria-pressed="${x.k === w.k}">${esc(x.name)}</button>`).join('')}</div><div class="phw"><div class="rdo" role="tablist" aria-label="スマホで見る画面">${PH.map(([k, t]) => `<button role="tab" data-a="ph|${k}" aria-selected="${k === md}"><span>${t}</span><b${/^\d/.test(val[k][0]) ? '' : ' class="jn"'}>${val[k][0]}</b><small>${val[k][1]}</small></button>`).join('')}</div><div class="phone"><div class="scr">${screen(S, w, md)}</div></div></div><div class="hnt">${hint(S, U, w, md)}</div>`;
}
/* 調べた人 → 見に来た人 */
function nagare(S) {
  const l = last(S), W = l?.W || G.wordTable(S), M = l ? { L: vis(l) } : mikomi(S), z = k => W.reduce((a, w) => a + w[k], 0), R = [['map', z('vm')], ['seo', z('vs')], ['ai', z('va')]], t = R.reduce((a, x) => a + x[1], 0), v = R.reduce((a, x) => a + (M.L[x[0]] || 0), 0);
  return `<p class="ld">${l ? `${l.mo}月に、` : '1か月に、'}この街でジムを調べた人は、のべ<b class="n">${n0(t)}</b>人。そのうち、この店を見に${l ? '来た' : '来そうな'}人は<b class="n">${n0(v)}</b>人${l ? 'でした' : 'です'}。</p><table class="gp"><tr><th>道</th><th>調べた人</th><th>${l ? '見に来た人' : '見こみ'}</th></tr>${R.map(([k, n]) => `<tr><td>${D.CHN[k].n}</td><td>${n0(n)}人</td><td>${nin(M.L[k] || 0)}人</td></tr>`).join('')}</table>`;
}
/* どこで、この店を知ったか */
function found(S) {
  const l = last(S), M = l ? { L: vis(l), J: l.joinC } : mikomi(S), R = Object.keys(D.CHN).map(k => [k, M.L[k] || 0, M.J[k] || 0]).filter(x => x[1] > .3 || x[2] > .3).sort((a, b) => b[1] - a[1] || b[2] - a[2]), hi = Math.max(1, ...R.map(x => Math.max(x[1], x[2]))); if (!R.length) return '';
  const top = R[0], ne = R.filter(x => /^(map|seo|ai|ads|port)$/.test(x[0])).reduce((a, x) => a + x[1], 0) / R.reduce((a, x) => a + x[1], 0);
  return `<p class="ld">${l ? '先月' : '今月の見こみ'}、いちばん多かったのは「<b>${D.CHN[top[0]].n}</b>」${l ? '' : 'です'}。ネットで知った人は、10人のうち${n0(ne * 10)}人${l ? 'でした' : 'ほど'}。</p><div class="mit">${R.map(([k, a, b]) => `<div data-tip="${D.CHN[k].n}：見に来た ${nin(a)}人|入会 ${nin(b)}人"><span>${D.CHN[k].n}</span><i><u style="--w:${a / hi * 100}%"></u><s style="--w:${b / hi * 100}%"></s></i><b>${nin(a)}<small>人</small></b><em>${nin(b)}<small>人</small></em></div>`).join('')}</div><p class="lg"><span><i class="q lo"></i>見に来た人</span><span><i class="q hi"></i>入会した人</span></p>`;
}
/* ねらう言葉 */
function wordsBox(S, TB, U) {
  const n = S.pol.words.length, L = [...TB].sort((a, b) => (b.f ? 1 : 0) - (a.f ? 1 : 0) || (b.vm + b.vs + b.va) - (a.vm + a.vs + a.va)), stop = S.flags.stop > S.m, no = Object.entries(D.WORDS).filter(([k]) => !TB.some(x => x.k === k)), cur = wOf(TB, U.w).k;
  return `<p class="ld">3つまで、えらべます。いま${n}つ。えらんだ言葉に、地図・検索・AIのしかけが、集まります。</p><div class="wdt"><div class="hd2"><span>言葉</span><span>1か月に調べる人</span><span>地図</span><span>検索</span><span>AI</span></div>${L.map(x => `<div class="${x.f ? 'on' : ''}${cur === x.k ? ' cur' : ''}"><button class="ck" data-a="word|${x.k}" aria-pressed="${!!x.f}" aria-label="「${esc(x.name)}」をねらう"></button><button class="wn1" data-a="pw|${x.k}">${esc(x.name)}</button><span class="v"><small>調べる人 </small>${n0(x.vm + x.vs + x.va)}<small>人</small></span><span class="p"><small>地図 </small>${stop ? '−' : `${x.map}<small>番目</small>`}</span><span class="p"><small>検索 </small>${x.seo ? `${x.seo}<small>番目</small>` : '−'}</span><span class="p"><small>AI </small>${Math.round(x.ai * 100)}<small>回</small></span></div>`).join('')}</div>
<p class="nt">言葉をおすと、上のスマホが、その言葉の画面に変わります。AIの数は、100回聞いた時に名前が出る回数。調べる人の数は、全国の検索の多さの比から、この街に合わせた見つもりです。</p>${no.length ? `<details class="dsr"><summary>まだ、ねらえない言葉（${no.length}つ）</summary><ul class="nwd">${no.map(([k, w]) => `<li><b>${esc(G.wordName(S, k))}</b><small>${w.nd || '用意がいる'}</small></li>`).join('')}</ul></details>` : ''}`;
}
function miru(S, U) {
  const TB = G.wordTable(S);
  return sec('お客さんのスマホ', phone(S, U, TB), '', 'sumaho') + sec('ねらう言葉', wordsBox(S, TB, U), '', 'kotoba') + sec('調べた人と来た人', nagare(S) + F(['kensaku'])) + sec('どこで、知ってくれた？', found(S)) + diagRow(S);
}

/* ── しかけ ── */
const GRP = [['net', 'ネットで、見つけてもらう'], ['tsuzuku', '会員さんから、ひろがる'], ['off', '街を、まわる'], ['ad', 'お金をはらって、広告を出す']];
/* 効くまでの早さ 3＝その月から、2＝2〜3か月、1＝4か月より先 */
const HAYA = { search: 3, meta: 3, gptads: 3, chira: 3, review: 2, line: 2, shokai: 2, port: 2, meo: 2, kanban: 2, hp: 2, sns: 1, hojin: 1, llmo: 1, seo: 1 }, HN = ['', '4か月より先', '2〜3か月', 'すぐ'], haya = n => `<span class="hys h${n}" role="img" aria-label="効くまで ${HN[n]}"><i></i><i></i><i></i></span>`;
const FC = { review: ['hoshi35'], hp: ['tenshu_hp', 'taiken_nashi'], llmo: ['ai_sagasu', 'ai_hp'], shokai: ['mijika'], chira: ['chirashi'], search: ['hitori_koukoku'], line: ['sono_hito'], sns: ['tenshu_hp'], meo: ['kensaku'] };
/* いまの効き目：その手をやめて、仕上がりも無くなった時とくらべる */
const OFF = { meo: X => { X.lv.meo = 5; }, hp: X => { X.lv.hp = 0; }, seo: X => { X.lv.seo = 0; }, llmo: X => { X.lv.llmo = 0; }, sns: X => { X.lv.sns = 0; }, shokai: X => { X.lv.shokai = 0; }, kanban: X => { X.kan = 0; } };
const gain = (S, id) => { const a = mikomi(S), tr = id === 'llmo' && G.isTr(S, 'llmo'), b = mikomi(S, X => { OFF[id]?.(X); if (tr) { if (!S.pol.ms.meo?.mode) X.lv.meo = 5; if (!S.pol.ms.seo?.mode) X.lv.seo = 0; } delete X.pol.ms[id]; }); return [a.look - b.look, a.join - b.join]; };
const res = (S, id, w, l, on) => ({
  meo: S.flags.stop > S.m ? '<b class="r">地図に、出ていない</b>' : `「${esc(w.name)}」の地図で <b>${w.map}番目</b>`, review: `<b>★${S.rev.avg.toFixed(2)}</b>・${n0(S.rev.n)}件`, hp: S.flags.hpNew ? 'いま、作っている' : S.lv.hp < 4 ? 'まだ、ない' : '公開中', seo: w.seo ? `検索で <b>${w.seo}番目</b>` : '出てこない', llmo: `100回のうち <b>${Math.round(w.ai * 100)}回</b>、名前が出る`, sns: `見ている人 <b>${n0(S.fol)}人</b>`,
  line: on ? `声かけが、<b>${Math.round(S.lv.line / 2)}％</b> とどきやすい` : '', shokai: l && on ? `先月、紹介で来た人 <b>${vis(l).word || 0}人</b>` : '', hojin: S.hj.length ? `<b>${S.hj.length}社</b>と、契約している` : '', chira: l && on ? `先月 <b>${vis(l).chira || 0}人</b>が、見に来た` : '', port: l && on ? `先月 <b>${vis(l).port || 0}人</b>が、見に来た` : '',
})[id] || '';
function meas(S, U, id, TB) {
  const M = D.MEAS[id], p = S.pol.ms[id], op = U.open === id, by = G.eff(S, id).by, hp = id === 'hp', on = hp ? S.lv.hp > 3 || !!S.flags.hpNew : !!(p?.mode || by), l = last(S), lv = S.lv[id], n = M.ad ? adN(l, id) : 0, sq = l?.spend?.[id], w = w1(S, TB);
  const who = p?.mode !== 3 && by ? '長澤' : hp ? (S.flags.hpNew ? '工事中' : S.lv.hp > 3 ? '公開中' : 'まだ') : !on ? 'まだ' : M.plans ? (M.sheets ? n0(M.sheets[p.plan]) + '枚' : ['小さく', 'ふつう', '大きく'][p.plan]) : p.mode === 1 ? '自分で' : p.mode === 2 ? '働く人' : p.v.tr ? '長澤' : esc(p.v.name.replace(/株式会社|合同会社/, ''));
  const t = p?.mode && p.since >= S.m && !hp ? `${M.ad || M.plans ? '今月から、出します' : '今月から、始めます'}` : M.ad && on && sq ? (n ? `先月 <b>${n}人</b>が、見に来た<span class="nw">（1人 ${n0(sq / n)}円）</span>` : '先月は、だれも見に来なかった') : (on || ['meo', 'review', 'hp'].includes(id)) && res(S, id, w, l, on) || M.s;
  return `<div class="ms${on ? ' on' : ''}${op ? ' op' : ''}"><button class="h" data-a="open|${id}" aria-expanded="${op}">${haya(HAYA[id])}<span class="t"><b>${M.n}</b><small>${t}${by && p?.mode !== 3 ? '<i class="in">LLMO primeの中</i>' : ''}</small></span><span class="wh">${on && !hp ? '✓ ' : ''}${who}</span><span class="lv">${lv != null && (on || lv > 1) ? `<small>仕上がり</small><b>${Math.round(lv)}</b><i style="--w:${cl(lv, 0, 100)}%"></i>` : M.ad && on ? `<small>月に</small><b>${man(p.budget)}</b>` : ''}</span></button>${op ? `<div class="bd">${body(S, U, id, M, p, TB)}</div>` : ''}</div>`;
}
/* 業者の名刺 */
const LOGO = ['<circle cx="18" cy="18" r="13"/>', '<path d="M4 31 18 5l14 26z"/>', '<path d="M5 5h26v26H5z"/>', '<path d="M4 18 18 4l14 14-14 14z"/>', '<path d="M5 31V5h12a9 9 0 0 1 0 18H5"/>', '<path d="M4 12h28M4 24h28" stroke-width="8"/>'], LGC = ['#1f5fbf', '#2e9e4f', '#7a5cc4', '#c98a3a', '#2b9fb0', '#9a6b4b'];
export const vkey = v => `${v.id}_${v.slot}_${v.epoch}`;
function vCard(S, v, M, cur, id) {
  const kn = S.flags['tk' + vkey(v)] || cur, left = cur && v.lock > 1 ? cur.since + v.lock - S.m : 0, c = LGC[v.face % 6], poor = M.once && S.cash < v.fee;
  return `<div class="msh${cur ? ' now' : ''}"><svg viewBox="0 0 36 36" aria-hidden="true" fill="${v.face % 6 === 5 ? 'none' : c}" stroke="${c}">${LOGO[v.face % 6]}</svg><div class="t"><b>${esc(v.name).replace('株式会社', '株式会社<wbr>')}</b><small>担当 ${esc(v.person)}</small></div><p class="pr2"><b>${M.once ? '' : '<i>月に</i>'}${yen(v.fee)}</b><small>${M.once ? `公開まで3か月。そのあと、月に${yen(v.mon)}` : `${M.ad ? '広告費は、べつ。' : ''}${v.lock > 1 ? `${v.lock}か月は、やめられない約束` : 'いつでも、やめられる'}`}</small></p>${kn ? `<ul>${v.sg.map(s => `<li>${D.signOf(id, s)}</li>`).join('')}</ul>` : ''}<div class="f">${cur ? `<small>たのんで、${ymN(Math.max(1, S.m - cur.since))}。${left > 0 ? `いまやめると、${yen(Math.round(left * v.fee * .5))}かかります（あと${left}か月）。` : ''}</small>` : `${kn ? '' : `<button class="sub" data-a="talk|${vkey(v)}">会って、話を聞く<small>体力 −1</small></button>`}<button class="sub" data-a="hire3|${id}|${v.slot}"${poor ? ' disabled' : ''}>${poor ? 'お金が、たりない' : 'ここに、たのむ'}</button>`}</div></div>`;
}
/* 先のめやす：いまの運び（自分・働く人）で、3か月つづけた時 */
function mitate(S, id, L) {
  if (!['meo', 'seo', 'llmo', 'sns'].includes(id)) return ''; const now = mikomi(S), w = w1(S, now.W), key = { meo: 'map', seo: 'seo', llmo: 'ai' }[id], f = x => key === 'ai' ? `${Math.round(x.ai * 100)}回` : key ? x[key] ? `${x[key]}番目` : '出ない' : '';
  return `<table class="gp"><tr><th>3か月つづけた時のめやす</th><th>${key === 'ai' ? '100回聞いて' : key ? `「${esc(w.name)}」` : '見ている人'}</th><th>見に来る人</th></tr><tr><td>いま<small>仕上がり ${Math.round(S.lv[id])}点</small></td><td>${key ? f(w) : n0(S.fol) + '人'}</td><td>月に${now.look.toFixed(1)}人</td></tr>${L.map(([h, t]) => { const a = after(S, id, h), x = wOf(a.W, w.k), o = sim3(S, id, h); return `<tr><td>${t}<small>仕上がり ${Math.round(o.lv[id])}点</small></td><td>${key ? f(x) : n0(o.fol) + '人'}</td><td>月に${a.look.toFixed(1)}人</td></tr>`; }).join('')}</table>`;
}
function body(S, U, id, M, p, TB) {
  let h = `<p>${esc(M.d.replaceAll('{街}', S.mk.short))}</p>`; const need = M.need && !G.can(S, M.need), sk = G.skillOf(S, id), bs = G.webBest(S), top = q => Math.round(22 + 78 * q), md = p?.mode || 0, vd = U.vend === id, bn = bs ? esc(bs.name.split(' ')[0]) : '', by = G.eff(S, id).by, fc = F(FC[id]), l = last(S), ef = `<dl class="efx"><div><dt>${haya(HAYA[id])}${id === 'hp' ? 'できるまで' : '効いてくるまで'}</dt><dd>${M.eta}</dd></div><div><dt>向いている店</dt><dd>${M.fit}</dd></div></dl>`;
  if (need) return h + ef + `<p class="wn">先に、ホームページがいります。${S.flags.hpNew ? 'いま、作っているところです。' : '<button class="lk" data-a="open|hp">ホームページへ</button>'}</p>` + fc;
  if (id === 'hp') {
    const N = S.flags.hpNew; if (N) return h + `<p class="ok2">いま、作っています。${N.m - S.m > 0 ? `あと${N.m - S.m}か月で、公開します。` : '今月の終わりに、公開します。'}</p>` + fc;
    const st = S.lv.hp > 3 ? `<p class="ld">いまの仕上がりは、<b>${Math.round(S.lv.hp)}点</b>。直さないと、少しずつ古くなります。</p>` : ''; if (S.lv.hp > 30 && !U.redo) return h + st + (S.lv.hp < 90 ? '<button class="sub" data-a="redo">作り直す</button>' : '') + kikime(S, id, l) + fc;
    return h + st + ef + seg([[1, '自分で作る', `${yen(M.selfCost)}・体力 −${M.self}`], [3, '業者にたのむ', `${man(M.pro[0])}〜${man(M.pro[1])}`]], vd ? 3 : 0, 'ms|hp', 'v2') + (vd ? cards(S, id, M, null) : `<p class="nt">自分で作った時の仕上がりは、いまの腕だと、${Math.round(20 + 44 * sk)}点ほどです。</p>${has(S, id) ? trStrip(S, id) : ''}`) + fc;
  }
  if (by && md !== 3) return h + '<p class="ok2">LLMO primeの中に、入っています。長澤さんがいっしょに進めるので、ここは「やらない」のままで、だいじょうぶです。</p>' + `<button class="nzt" data-a="open|llmo">${PT('nz_2', 'l')}<span><small>${PRL}トリニアス・コンサルタント 長澤</small><b>LLMO prime</b><em>地図・検索・AIを、まとめて進めています</em></span><u>見る</u></button>` + fc;
  if (M.plans) h += seg([['off', 'やらない', ''], ...M.plans.map((c, i) => [i, M.sheets ? `${n0(M.sheets[i])}枚` : ['小さく', 'ふつう', '大きく'][i], `月${man(c)}`])], md ? p.plan : 'off', `plan|${id}`, 'v2');
  else { const it = [[0, 'やらない', ''], [1, '自分で', `体力 −${M.self}${M.base ? `・${n0(M.base)}円` : ''}`]]; if (M.staff) it.push([2, '働く人に', bs ? `${bn}さん` : 'だれもいない', !bs]); if (M.pro || M.ad) it.push([3, '業者に', M.ad ? '手数料 月2万円〜' : `月${man(M.pro[0])}〜`]); h += seg(it, vd ? 3 : md, `ms|${id}`, 'v2'); }
  if (M.ad && (md || vd)) h += `<div class="bdg"><label for="bg_${id}">1か月の広告費</label><b id="bv">月${man(p?.budget || M.min)}</b><input id="bg_${id}" type="range" min="${M.min}" max="${M.max}" step="${id === 'gptads' ? 5000 : 10000}" value="${p?.budget || M.min}" data-i="bud|${id}"${md ? '' : ' disabled'}></div>`;
  if (md === 2 && !bs) h += '<p class="wn">たのんでいた人が、もういません。この仕事は、いま止まっています。<button class="lk" data-a="go|hito|boshu">人さがしへ</button></p>'; else if (md) h += kikime(S, id, l); if (id === 'hojin' && S.hj.length) h += `<p class="nt">いまの契約：${S.hj.map(x => `${esc(x.n)}（${x.z}人）`).join('・')}</p>`;
  if (!md && !vd) h += ef;
  if (!M.ad && !M.plans && !vd && md !== 3) { const by2 = md === 2 && bs, L = [...(by2 ? [] : [['self', '自分で']]), ...(M.staff && bs ? [['staff', `${bn}さんに`]] : [])]; h += mitate(S, id, L) + `<p class="nt">${by2 ? `${bn}さんのネットの腕は${Math.round(bs.web * 100)}点。仕上がりは、${top(bs.web)}点までです。` : `この仕事の、あなたの腕は${Math.round(sk * 100)}点。仕上がりは、${top(sk)}点までです。つづけると、腕も少しずつ上がります。`}このゲームの中の計算です。</p>`; }
  if (md === 3 && !vd) h += (p.v.tr ? trCard(S, id, p) : `<div class="cds">${vCard(S, p.v, M, p, id)}</div>`) + `<p><button class="lk" data-a="vend|${id}">ほかの業者も、見る</button></p>`;
  else if (vd) h += cards(S, id, M, p); else if (has(S, id)) h += trStrip(S, id);
  return h + fc;
}
/* いまの効き目と、1人にかかったお金 */
function kikime(S, id, l) {
  if (['review', 'line', 'hojin'].includes(id)) return ''; const p = S.pol.ms[id], M = D.MEAS[id], [a, b] = gain(S, id), c = id === 'hp' ? 0 : msCost(S, id), sq = l?.spend?.[id], n = M.ad ? adN(l, id) : 0, cap = l && l.cr && Math.max(...l.cr) > 1; const mada = p?.mode && S.m - p.since < 2; if (a < .15 || (mada && !M.ad)) return mada ? '<p class="nt">始めたばかりです。数字に出るのは、これからです。</p>' : '';
  return `<dl class="kv kk"><div><dt>この手で、見に来る人</dt><dd>${sgn(a)}<i>人／月</i></dd></div><div><dt>この手で、入会する人</dt><dd>${sgn(b)}<i>人／月</i></dd></div>${c && b > .1 ? `<div><dt>入会1人にかかるお金</dt><dd>${man(c / b)}<i>会費の${(c / b / S.pol.fee).toFixed(1)}か月分</i></dd></div>` : ''}</dl>${M.ad && sq ? `<p class="nt">先月は、${man(sq)}で${n}人が見に来ました。やめると、その月から、止まります。</p>` : ''}${id === 'llmo' && G.isTr(S, 'llmo') ? '<p class="nt">地図・検索・AIの、3つを合わせた数です。</p>' : ''}${cap ? '<p class="wn">いちばん混む時間は、もういっぱいです。ふえた人の分だけ、いまの会員さんが、待つことになります。</p>' : ''}`;
}
const cards = (S, id, M, p) => `<div class="cds">${has(S, id) && !p?.v?.tr ? trCard(S, id) : ''}${[0, 1, 2].map(i => G.vendor(S, id, i)).filter(v => v.name !== p?.v?.name).map(v => vCard(S, v, M, null, id)).join('')}</div><p class="nt">業者の腕は、たのんでみるまで分かりません。会って話を聞くと、手がかりが3つ見つかります。4か月ごとに、顔ぶれが変わります。</p>`;
function shikake(S, U) {
  const TB = G.wordTable(S), I = Object.keys(D.MEAS), l = last(S), c = I.reduce((a, k) => a + msCost(S, k), 0), hp = I.reduce((a, k) => { const p = S.pol.ms[k]; return a + (p?.mode === 1 ? D.MEAS[k].self || 0 : p?.mode === 3 && !p.once ? 1 : 0); }, 0) + (S.pol.mk ? 2 : 0), n = I.filter(k => k === 'hp' ? S.lv.hp > 3 : S.pol.ms[k]?.mode || G.eff(S, k).by).length, cr = l ? Math.max(...l.cr) : 0, W = G.work(S);
  const warn = cr > 1 ? `<p class="wn">いちばん混む時間は、気持ちよく使える人数の<b>${Math.round(cr * 100)}％</b>です。人を集める前に、マシンか、時間を。<button class="lk" data-a="go|mise|dougu">マシンへ</button><button class="lk" data-a="go|mise|kimari">開ける時間へ</button></p>` : l && l.quit > l.join + 2 && l.quit / Math.max(1, l.n) > YAME && S.pol.ban < 2 ? `<p class="wn">先月は、入った人が${n0(l.join)}人、やめた人が${n0(l.quit)}人。集めるより先に、つづくしかけを。<button class="lk" data-a="go|kaiin|tsuzuku|ban">はじめの4週間へ</button></p>` : W.cov < .85 ? '<p class="wn">手が、足りていません。集めた人を、むかえる人がいません。<button class="lk" data-a="go|hito|boshu">人さがしへ</button></p>' : '';
  return sec('いま、動いているしかけ', `<dl class="kv k3"><div><dt>1か月のお金</dt><dd>${man(c)}</dd></div><div><dt>あなたの体力</dt><dd>${hp ? '−' + Math.round(hp) : '0'}</dd></div><div><dt>動いているしかけ</dt><dd>${n}<i>／${I.length}</i></dd></div></dl>${warn}<p class="lg hyl">${[3, 2, 1].map(k => `<span>${haya(k)}${k === 3 ? 'その月から効く' : k === 2 ? '2〜3か月で効く' : '4か月より先に効く'}</span>`).join('')}</p>${S.m < 4 ? `<p class="nt">あと3か月をのりきる間は、しるしの多いしかけから。のりきった後で効くのは、しるしの少ないしかけです。</p>` : ''}`)
    + GRP.map(([k, t]) => sec(t, I.filter(i => D.MEAS[i].g === k).sort((a, b) => HAYA[b] - HAYA[a]).map(i => meas(S, U, i, TB)).join(''), 'mss')).join('') + mkBox(S) + diagRow(S);
}

/* ── コンサルタント 長澤（PR）。実在の会社の商材は、ここにだけ出てくる ── */
const pubFee = { meo: '公式ページにある、固定プランの月の金額', llmo: '公式ページにある目安で、月9万8千円から。ほかに初期費用がかかりますが、ゲームには入れていません' };
export const has = (S, id) => !!S.cfg.nv && !!T.ms[id];
const PRL = '<i class="prl">PR</i>', note = id => `<p class="nt">実在の会社のサービスです。${pubFee[id] ? `料金は、${pubFee[id]}。` : '料金は公開されていないので、ゲームの設定です。'}効き目も、このゲームの中の計算で、実際の成果を約束するものではありません。<a href="${T.ms[id].u}" target="_blank" rel="sponsored nofollow noopener">公式ページ</a></p>`;
const CALL = { meo: ['地図の3番目までに、', '入りに行きましょう。'], review: ['「つづいてます」を、', 'ためていきましょう。'], hp: ['見に来る前に、', 'もう決めています。'], llmo: ['AIに、名前で', 'よばれる店へ。'], sns: ['先生の顔が、', 'いちばんの看板です。'] };
const LEAD = { meo: '地図の対策を、まるごと引き受けます', review: '通っている人の声を、毎月あつめます', hp: 'だれに来てほしい店か、から作ります', llmo: '地図・検索・AIを、まとめて引き受けます', sns: '1か月ぶんの投稿を、先に作っておきます' }, NZI = { meo: 0, review: 5, hp: 1, llmo: 3, sns: 4 };
/* 3とおりのやり方で、3か月後をくらべる（このゲームの計算） */
function kura(S, id) {
  const now = mikomi(S), w = w1(S, now.W), key = { meo: 'map', llmo: 'ai' }[id], R = [['self', '自分で'], ['ven', 'ほかの業者'], ['tr', '長澤']].map(([h, t]) => { const o = sim3(S, id, h), m = after(S, id, h), x = wOf(m.W, w.k), d = [m.look - now.look, m.join - now.join]; return { h, t, lv: o.lv[id] || 0, s: id === 'review' ? `3か月で、口コミが ${sgn(Math.round(o.dn))}件` : [key === 'ai' ? `100回のうち${Math.round(x.ai * 100)}回` : key ? `${x.map}番目` : '', id === 'hp' ? '' : `見に来る人 ${sgn(d[0])}人`, `入会 ${sgn(d[1])}人`].filter(Boolean).map((v, i, L) => `<span class="nw">${v}${i < L.length - 1 ? '・' : ''}</span>`).join('') }; });
  return `<div class="krb"><h5>${id === 'hp' ? '公開した時の、仕上がり' : '3か月後の、仕上がり'}</h5>${R.map(x => `<div class="${x.h}" data-tip="${x.t}|仕上がり ${Math.round(x.lv)}点"><span>${x.t}</span><i><u style="--w:${cl(x.lv, 0, 100)}%"></u></i><b>${Math.round(x.lv)}</b><em>${x.s}</em></div>`).join('')}<p class="nt">${key === 'map' ? `順番は、「${esc(w.name)}」の地図。` : key === 'ai' ? `回数は、AIに「${esc(w.name)}」を聞いた時に、名前が出る回数。` : ''}${id === 'review' ? '' : '人数は、1か月に、いまよりふえる数。'}ほかの業者は、腕がまん中の所。まわりの店が、いまのままの時の計算です。</p></div>`;
}
export function trCard(S, id, cur) {
  const m = T.ms[id], by = G.eff(S, id)?.by, once = id === 'hp', on = cur || by, poor = once && S.cash < m.fee;
  return `<div class="nzc${on ? ' now' : ''}"><div class="tp">${PT('nz_' + (on ? 2 : NZI[id]), 'xl')}<q>${sp(...CALL[id])}</q><p>${PRL}<small>${T.full}</small><span>${T.job}</span><b>${T.who}</b></p></div><div class="x"><h4>${m.p}</h4><p>${m.d}</p><ul>${m.k.map(x => `<li>${x}</li>`).join('')}</ul>${on ? '' : kura(S, id)}
<p class="fe"><b>${once ? '' : '月に '}${yen(m.fee)}</b><small>${once ? `公開したあとは、月に${yen(m.mon)}` : 'ゲームの中では、いつでも、やめられます'}</small></p>${by ? '<p class="ok2">LLMO primeに入っているので、もう動いています。</p>' : cur ? `<p class="ok2">たのんで、${ymN(Math.max(1, S.m - cur.since))}。いまの仕上がりは、<b>${Math.round(S.lv[id] || 0)}点</b>です。</p>` : `<button class="go" data-a="hire3|${id}|t"${poor ? ' disabled' : ''}>${poor ? 'お金が、たりない' : '長澤に、たのむ'}</button>`}${note(id)}</div></div>`;
}
export const trStrip = (S, id) => `<button class="nzt" data-a="vend|${id}">${PT('nz_' + NZI[id], 'l')}<span><small>${PRL}トリニアス・コンサルタント 長澤</small><b>${T.ms[id].p}</b><em>${LEAD[id]}</em></span><u>くらべて見る</u></button>`;
const diagRow = S => S.cfg.nv ? `<button class="nzt dgr" data-a="nzdiag">${PT('nz_3', 'l')}<span><small>${PRL}トリニアス・コンサルタント 長澤</small><b>店の集客を、点数で見てもらう</b><em>0円・時間も、かかりません</em></span><u>見てもらう</u></button>` : '';
/* つぎの一手（いちばん足りないもの。先に、お金のかからないことから） YAME＝ひと月にやめる人の割合が、これより多いと「多い」 */
const YAME = .035;
function next(S) {
  const l = last(S), w = w1(S, l.W), c = `「${esc(w.name)}」`, cr = Math.max(...l.cr), cov = (S.wk || G.work(S)).cov, h3m = S.hist.slice(-3), jn = h3m.reduce((a, x) => a + x.join, 0), qt = h3m.reduce((a, x) => a + x.quit, 0);
  if (S.own.hp < 34) return ['顔色が、よくないです。集めるのは、少し休みましょう。いちばん先に、守るのは、店長の体です。', 'go|hito|me', 'あなたのことへ'];
  if (S.cash < 0) return ['通帳が、0円より下です。集めるより先に、出ていくお金を、へらしましょう。銀行にも、大家さんにも、相談できます。', 'go|okane|kari', 'お金の相談へ'];
  if (S.flags.stop > S.m) return G.nameFx(S).ad ? ['地図の登録が、止まっています。店の名前から、宣伝の言葉を外しましょう。', 'go|mise|kata|namae', '店の名前へ'] : ['地図の登録が、止まっています。手つづきが終わるまで、看板と、会員さんの紹介でつなぎましょう。', 'go|net|shikake|shokai', '友だちの日へ'];
  if (cr > 1.05) return ['夜は、マシンの前で、待つ人がいます。いま人を集めると、いい会員さんから、いなくなります。', 'go|mise|dougu', '道具と工事へ'];
  if (cov < .85) return [`手が、仕事の量の${Math.round(cov * 100)}％しかありません。このままだと、見学に来た人を、むかえられません。ふやす前に、まず、人です。`, 'go|hito|boshu', '人さがしへ'];
  if (S.pol.ban < 2 && qt / h3m.length / Math.max(1, l.n) > YAME) return [`この${h3m.length}か月で、入った人は${n0(jn)}人、やめた人は${n0(qt)}人。集めるより先に、はじめの4週間です。`, 'go|kaiin|tsuzuku|ban', 'はじめの4週間へ'];
  if (S.pol.tri < 2) return [`先月、見に来た${visN(l)}人のうち、入会したのは${n0(l.join)}人。むかえ方を変えるだけなら、お金はかかりません。`, 'go|net|taiken', '見学と体験へ'];
  if (S.rev.avg < 3.9 || S.rev.n < 60) return [`口コミは、★${S.rev.avg.toFixed(1)}・${n0(S.rev.n)}件。いちばん通っている人に、お願いしてみましょう。`, 'go|net|shikake|review', '口コミのお願いへ'];
  if (S.lv.hp < 20 && !S.flags.hpNew) return ['会費も、先生の顔も、ネットのどこにもありません。見に来る前に、もう決めている人が、多いんです。', 'go|net|shikake|hp', 'ホームページへ'];
  if (!S.pol.kata) return ['お客さんが、この店をえらぶわけは、何でしょう。「だれでも、どうぞ」だと、AIにも、すすめてもらえません。', 'go|mise|kata', 'だれの店か、へ'];
  if (!G.isTr(S, 'meo') && w.map > 3) return [`${c}の地図で、いま${w.map}番目です。3番目までに入ると、見てもらえる回数が、大きく変わります。`, 'nz|meo', 'MEO primeを見る'];
  if (!G.isTr(S, 'llmo') && w.ai < .5 && S.lv.hp > 3) return [`AIに${c}と聞いて、この店の名前が出るのは、100回のうち${Math.round(w.ai * 100)}回。ここが、まだ空いています。`, 'nz|llmo', 'LLMO primeを見る'];
  if (!S.pol.ms.shokai?.mode && S.cnt?.reg > 60) return ['つづいている人が、ふえてきました。友だちをつれて来られる日を、作りましょう。', 'go|net|shikake|shokai', '友だちの日へ'];
  if (!G.isTr(S, 'sns') && S.fol < 1200) return ['Instagramは、入会する人だけでなく、働きたい人も見ています。先生さがしにも、使えます。', 'go|net|shikake|sns', 'Instagramへ'];
  return ['いい形です。来月も、この調子でいきましょう。', '', ''];
}
/* 「今月」のページに置く、長澤メモ */
export function trMemo(S) {
  const l = last(S), b = S.hist[S.hist.length - 2]; if (!S.cfg.nv || !l) return ''; const on = ['meo', 'review', 'llmo', 'sns'].filter(k => G.isTr(S, k)), N = next(S), f = l.W.filter(w => w.f).map(w => ({ ...w, o: b?.W.find(x => x.k === w.k)?.map ?? w.map })).sort((x, y) => (y.o - y.map) - (x.o - x.map)), w = f[0], d = w ? w.o - w.map : 0;
  const rp = w && G.isTr(S, 'meo') && !(S.flags.stop > S.m) ? `<p class="rk2"><span>「${esc(w.name)}」の地図</span>${d ? `<b>${w.o}<i>番目</i></b><u aria-label="から"></u>` : ''}<b class="nw">${w.map}<i>番目</i></b></p><p class="nt">${d > 0 ? `先月より、${d}つ上がりました。${w.map <= 3 ? '3番目までに入ると、見てもらえる回数が、大きく変わります。' : ''}` : w.map === 1 ? '1番目を、守っています。' : d < 0 ? 'ほかの店も、力を入れてきました。写真を足して、つづけます。' : '先月と、同じ順番です。写真と、お知らせを、つづけます。'}</p>` : '';
  return sec('長澤メモ', `<div class="nzm">${PT('nz_' + (d > 0 || (w?.map === 1 && on.length) ? 2 : on.length ? 1 : 3), 'l')}<div class="bb"><small class="nmw">コンサルタント 長澤（トリニアス）${PRL}</small>${rp}<p>${N[0]}</p><div class="row">${N[1] ? `<button class="sub" data-a="${N[1]}">${N[2]}</button>` : ''}<button class="lk" data-a="nzdiag">店の集客を、点数で見る</button></div></div></div>`);
}
/* 店の集客の点数（いまの数字から、そのまま出す） */
const mark = v => v >= 60 ? '○' : v >= 30 ? '△' : '×';
/* 順番 → 点。地図は3番目まで、検索は1ページ目（10番目まで）が大事 */
const mPt = r => [0, 100, 90, 80, 50, 38, 28, 20, 14, 9][r] ?? 5, gPt = r => !r ? 0 : r > 20 ? 4 : [0, 100, 92, 84, 75, 66, 58, 50, 42, 35, 28][r] ?? 28 - r;
export function trDiag(S) {
  const TB = G.wordTable(S), w = w1(S, TB), M = mikomi(S), l = last(S), c = S.cnt || G.count(S), stop = S.flags.stop > S.m, rv = cl(Math.log10(1 + S.rev.n) / 2.7 * 62 + (S.rev.avg - 3.4) * 34, 0, 100), h3m = S.hist.slice(-3), qt = h3m.reduce((a, x) => a + x.quit, 0) / Math.max(1, h3m.length) / Math.max(1, c.n);
  const L = [['地図', stop ? 0 : mPt(w.map), stop ? '登録が、止まっている' : `「${esc(w.name)}」で${w.map}番目`, 'nz|meo'], ['口コミ', rv, `★${S.rev.avg.toFixed(2)}・${n0(S.rev.n)}件`, 'nz|review'], ['店の名前', strength(G.nameFx(S)), w.m0 && w.m0 !== w.map ? `ふつうの名前なら${w.m0}番目、いま${w.map}番目` : 'ふつうの名前と、同じくらい', 'go|mise|kata|namae'], ['ホームページ', S.lv.hp, S.lv.hp > 3 ? '公開中' : S.flags.hpNew ? 'いま、作っている' : 'まだ、ない', 'nz|hp'], ['検索', gPt(w.seo), w.seo ? `「${esc(w.name)}」で${w.seo}番目` : '出てこない', 'go|net|shikake|seo'], ['AI', Math.round(w.ai * 100), `100回のうち${Math.round(w.ai * 100)}回、名前が出る`, 'nz|llmo'], ['SNS', S.lv.sns, `見ている人 ${n0(S.fol)}人`, 'nz|sns'], ['見学と体験', cl(M.r / .7 * 100, 0, 100), `今月の見こみは、10人のうち${n0(M.r * 10)}人が入会`, 'go|net|taiken'], ...(l ? [['つづく人', cl(100 - (qt - .015) / .06 * 100, 0, 100), `ひと月に、100人のうち${(qt * 100).toFixed(1)}人がやめる`, 'go|kaiin|tsuzuku']] : [])];
  const bad = [...L].sort((a, b) => a[1] - b[1])[0], good = L.slice(0, 7).sort((a, b) => b[1] - a[1])[0], N = l ? next(S) : null;
  return `<div class="sh"><div class="dlg dgn" role="dialog" aria-modal="true" aria-label="店の集客の点数"><button class="x" data-a="close" data-f aria-label="とじる">×</button><div class="tp">${PT('nz_3', 'l')}<div><small class="nmw">コンサルタント 長澤（トリニアス）${PRL}</small><h2>${sp(`${esc(G.nm(S))}の、`, '集客の点数')}</h2><p>「点が、いちばん低いのは、<b>${bad[0]}</b>。${bad[1] < 20 ? 'ここは、これからです。' : 'まだ、のばせます。'}${good[1] >= 60 ? `${good[0]}は、もう強みです。` : ''}」</p></div></div>
<ul class="dgl">${L.map(x => `<li class="${x === bad ? 'bad' : ''}"><b>${x[0]}</b><i style="--w:${cl(x[1], 0, 100)}%"></i><em>${mark(x[1])} ${Math.round(x[1])}</em><span>${x[2]}</span><button class="lk" data-a="${x[3]}">${x[1] < 60 ? '手をうつ' : '見る'}</button></li>`).join('')}</ul><p class="nt">点数は、いまの店の数字から出した、このゲームの中の計算です。</p>${N ? `<div class="nxt"><b>いま、先にやること</b><p>${N[0]}</p>${N[1] ? `<button class="sub" data-a="${N[1]}">${N[2]}</button>` : ''}</div>` : ''}
<div class="mkx"><p><b>自分で勉強するなら「マケスク」</b>${PRL}</p><p>トリニアスがやっている、お店の集客の記事サイトです。無料で読めます。<a href="https://media.meo-taisaku.com/llmo-shindan/" target="_blank" rel="sponsored nofollow noopener">本物の、AI対策の診断（無料）</a></p></div><button class="go" data-a="close">とじる</button></div></div>`;
}
export function mkBox(S) {
  if (!S.cfg.nv) return ''; const on = S.pol.mk, w = Math.round(S.own.web * 100);
  return sec('自分の腕をみがく', `<div class="mkx${on ? ' on' : ''}"><p><b>マケスクで、勉強する</b>${PRL}</p><p>お店の集客の記事を、毎日ひとつ読む。トリニアスの、無料のサイトです（<a href="https://media.meo-taisaku.com/" target="_blank" rel="sponsored nofollow noopener">実物を見る</a>）。0円・体力 −2。いまのネットの腕は<b>${w}点</b>。自分でやる集客が、少しずつうまくなります。</p><button class="sub" data-a="pol|mk|${on ? 0 : 1}">${on ? '勉強を、やめる' : '勉強を、はじめる'}</button></div>`);
}

/* ── 見学と体験 ── */
/* 入会を、ふやしている物・へらしている物：1つだけ変えた時の「入会する割合」とくらべる */
function wake(S, M) {
  const fp = G.R100(G.fairP(S)), up = X => mikomi(S, X).r, r = f => { const b = up(f); return b ? M.r / b - 1 : 0; }, L = [
    ['見学と体験の、やり方', '「タダの体験」とくらべて', S.pol.tri === 1 ? 0 : r(X => { X.pol.tri = 1; }), ''],
    ['割引', '「やらない」とくらべて', S.pol.camp ? r(X => { X.pol.camp = 0; }) : 0, ''],
    ['会費', `中身に合う会費（${n0(fp)}円）とくらべて`, r(X => { X.pol.fee = fp; }), 'go|kaiin|kaihi'],
    ['こみぐあい', 'すいている時とくらべて', S.last?.cr ? r(X => { X.last = { ...S.last, cr: S.last.cr.map(x => Math.min(x, .6)) }; }) : 0, 'go|mise|dougu'],
    ['口コミの点', `★${S.rev.avg.toFixed(1)}。★3.6の店とくらべて`, r(X => { X.rev = { ...S.rev, avg: 3.6 }; }), 'open|review'],
    ['人の手', '足りている時とくらべて', r(X => { X.wk = { ...G.work(S), cov: 1 }; }), 'go|hito|boshu'],
    ['やめ方と、続ける約束', '「いつでも、スマホでやめられる」とくらべて', r(X => { X.pol.quit = 2; X.pol.lock = 0; }), 'go|kaiin|kaihi'],
    ['むかえ方の練習', S.own.u.outai ? '練習する前とくらべて' : '', S.own.u.outai ? r(X => { X.own.u.outai = 0; }) : 0, 'go|hito|me'],
  ].filter(x => Math.abs(x[2]) >= .008).sort((a, b) => b[2] - a[2]), hi = Math.max(.15, ...L.map(x => Math.abs(x[2])));
  const pl = S.own.u.outai ? 0 : up(X => { X.own.u.outai = 1; }) / Math.max(.01, M.r) - 1;
  return `${L.length ? `<ul class="dvs dv2">${L.map(([t, s, v, a]) => `<li class="${v > 0 ? 'u' : 'd'}"><span class="t">${a ? `<button class="lk" data-a="${a}">${t}</button>` : t}</span><i class="tr" aria-hidden="true"><i style="${v < 0 ? 'right:50%' : 'left:50%'};width:${Math.max(2, Math.abs(v) / hi * 50)}%"></i></i><b>${v > 0 ? '▲ ＋' : '▼ −'}${Math.round(Math.abs(v) * 100)}%</b><small>${s}</small></li>`).join('')}</ul>` : '<p class="nt">いまは、とくに強い物も、弱い物も、ありません。</p>'}${pl > .01 ? `<p class="nt">「体験の人の、むかえ方を練習する」をやると、入会が${Math.round(pl * 100)}％ほどふえる計算です。<button class="lk" data-a="go|hito|me">勉強へ</button></p>` : ''}`;
}
function taiken(S, U) {
  const l = last(S), M = mikomi(S), P = l ? { a: l.W.reduce((a, w) => a + w.vm + w.vs + w.va, 0), b: visN(l), c: l.join, m: l.mo } : { a: M.W.reduce((a, w) => a + w.vm + w.vs + w.va, 0), b: M.look, c: M.join, m: G.month(S.m) }, h = S.hist.find(x => x.m === S.m - 4) || S.hist.find(x => x.m === S.m - 3), J = h ? S.mem.filter(e => e.m0 === h.m) : [], jr = J.filter(e => G.isReg(e)).length, jn = h ? Math.max(h.join, J.length) : 0;
  const st = (t, v, u, s, c = '') => `<li class="${c}"><small>${t}</small><b>${v}<i>${u}</i></b><em>${s}</em></li>`, ra = P.c / Math.max(.01, P.b);
  const flow = `<ol class="flw">${st('ネットで調べた人', n0(P.a), '人', `${esc(S.mk.short)}の街で、のべ`)}${st('見に来た人', nin(P.b), '人', '看板や、紹介の人も入れて')}${st('入会した人', nin(P.c), '人', `10人のうち、${n0(ra * 10)}人`, 'hi')}${h && jn >= 1 ? st('いまも来る人', n0(jr), '人', `${h.mo}月に入った${n0(jn)}人のうち`) : ''}</ol>${l && l.full >= 1 ? `<p class="wn">入れる人数のきまりで、${n0(l.full)}人を、断りました。</p>` : ''}`;
  const KS = Object.entries(M.K).filter(x => x[1][0] > .4).sort((a, b) => b[1][0] - a[1][0]), km = KS.length ? KS.map(([s, [a, b]]) => ({ s, a, b, r: b / a })) : [];
  const m3 = D.TRI.map((x, i) => i === S.pol.tri ? M : mikomi(S, X => { X.pol.tri = i; })), mc = D.CAMP.map((x, i) => i === S.pol.camp ? M : mikomi(S, X => { X.pol.camp = i; })), cap = l && Math.max(...l.cr) > 1;
  return sec('ひと月の流れ', flow + (km.length ? `${h3('入会する割合', '今月の見こみ・人の種類ごと')}<div class="kai2">${km.map(x => `<div data-tip="${D.KIND[x.s].n}：見に来る ${nin(x.a)}人|入会 ${nin(x.b)}人"><span>${D.KIND[x.s].n}</span><i><u style="--w:${x.r * 100}%"></u></i><b>${Math.round(x.r * 100)}%</b></div>`).join('')}</div>` : '') + F(['taiken_nashi']), '', '', l ? `${l.mo}月` : '今月の見こみ')
    + sec('入会を動かしている物', `<p class="ld">まん中より右が、入会をふやしている物。左が、へらしている物です。</p>${wake(S, M)}`)
    + sec('見学と体験のやり方', `${P1(S, 'tri', D.TRI, { m: (x, i) => `入会 ${nin(m3[i].join)}人` })}<table class="gp tr4"><tr><th>やり方</th><th>見に来る人</th><th>かかる時間</th></tr>${D.TRI.map((x, i) => `<tr class="${i === S.pol.tri ? 'on' : ''}"><td>${x.n}${i === S.pol.tri ? '<em>いま</em>' : ''}</td><td>${nin(m3[i].look)}人</td><td>${nin(m3[i].look * x.hr)}時間</td></tr>`).join('')}</table><p class="nt">人数は、どれも、1か月の見こみです。ていねいにむかえた人ほど、入ったあとも、つづきやすくなります。タダの体験だけで決めた人は、少し、つづきにくくなります（ゲームの設定）。</p>${ysB(U, 'tri')}${F(['tada_nagasa', 'denwa_nashi'])}`, '', 'tri')
    + sec('割引のキャンペーン', `${cap ? '<p class="wn">いちばん混む時間は、もういっぱいです。いま割引で人をふやすと、いまの会員さんが、待つことになります。</p>' : ''}${S.pol.camp && (S.flags.cpN || 0) > 2 ? `<p class="wn">この割引は、もう${Math.floor(S.flags.cpN)}か月、つづいています。街の人が慣れて、人をふやす力は、はじめの${Math.max(1, Math.round((G.campJ(S) - 1) / (D.CAMP[S.pol.camp].j - 1) * 10))}割ほどです。</p>` : ''}${P1(S, 'camp', D.CAMP, { m: (x, i) => `入会 ${nin(mc[i].join)}人` })}<p class="nt">人数は、1か月の見こみです。0円の月に入った人は、「なんとなく」の人が多く、来る回数が少なめです。0円の間は、会費も入りません。割引がよく効くのは、はじめの2か月。ずっとつづけると、街の人が慣れて、前からの会員さんは、がっかりします（ゲームの設定）。</p>${ysB(U, 'camp')}${F(['tada_uriage', 'ichigatsu'])}`, '', 'camp');
}

export const pNet = (S, U) => { const k = U.sub.net; return k === 'shikake' ? shikake(S, U) : k === 'taiken' ? taiken(S, U) : miru(S, U); };

/* ためし用 */
export const _t = { sim3, after, mikomi, gain };
