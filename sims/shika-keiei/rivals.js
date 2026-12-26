// 街の歯医者たち。1軒ずつが、口コミ・検索・地図・AI・広告・機械・人を持ち、毎月動く。患者さんは取り合い（合計は変わらない）。
import * as D from './data.js';
import { rnd, clamp, sig, month, liOn, liTop, certOn, LW } from './engine.js';
import { nameOf } from './namae.js';
const lerp = (a, r) => a[0] + (a[1] - a[0]) * r, pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];

/* はじめの顔ぶれ */
export function genRivals(S) {
  const L = [], used = {}, n = S.mk.nR;
  for (let i = 0; i < n; i++) L.push(make(S, 'r' + i, null, used));
  return L.sort((a, b) => a.d - b.d);
}
function kindOf(S, r, fresh) {
  const u = S.mk.u, W = Object.entries(D.RIVAL).map(([k, v]) => [k, v.w * (k === 'chain' || k === 'spec' ? .35 + 1.7 * u : k === 'old' ? (fresh ? 0 : 1.35 - .7 * u) : k === 'std' ? (fresh ? .5 : 1) : k === 'new' ? (fresh ? 3 : 1) : k === 'mall' ? (S.cfg.loc === 'mall' ? 0 : 1) : 1)]);
  let t = r * W.reduce((a, b) => a + b[1], 0); for (const [k, w] of W) if ((t -= w) <= 0) return k; return 'std';
}
export function make(S, id, kind, used = {}, fresh = 0) {
  const r = (...k) => rnd(S.seed, 'riv', id, ...k), k = kind || kindOf(S, r('k'), fresh), K = D.RIVAL[k]; let n = '', j = 0;
  do n = pick(D.RNAME[k], r('nf', j)).replace('{s}', pick(D.RS, r('ns', j))).replace('{p}', pick(D.RP, r('np', j))).replace('{h}', pick(D.RH, r('nh', j))).replace('{c}', pick(D.RC2, r('nc', j))).replace('{t}', S.mk.short); while ((used[n] || S.rv?.some(x => x.n === n)) && ++j < 20); used[n] = 1;
  const st = fresh ? .25 : 1, walk = S.cfg.loc === 'ekimae' || S.cfg.loc === 'bldg';
  return { id, k, n, d: Math.round((walk ? 60 + 760 * r('d') ** 1.3 : 180 + 1900 * r('d') ** 1.1) / 10) * 10, ang: r('a') * 6.283, age: Math.round(lerp(K.age, r('ag'))), ch: Math.round(lerp(K.ch, r('c'))), q: lerp(K.q, r('q')), vis: K.vis * (.8 + .4 * r('v')),
    seo: lerp(K.seo, r('s')) * (fresh ? .5 : 1), map: lerp(K.map, r('m')) * (fresh ? .8 : 1), ai: lerp(K.ai, r('ai')) * (fresh ? .4 : 1), ad: k === 'chain' ? 40 + 40 * r('ad') : 0, rn: lerp(K.rev, r('rn') ** 1.6) * (fresh ? .06 : 1), ra: lerp(K.av, r('ra')), fans: Math.round(lerp(K.fans, r('f')) * st * S.mk.pk), foc: K.foc.filter((_, i) => r('fo', i) < .75), late: r('l') < (k === 'chain' || k === 'mall' ? .8 : k === 'new' ? .4 : .15) ? 1 : 0,
    hp: K.rich ? 88 : 45 + 45 * r('hp'), mv: null, st: 'open', nw: 20, face: Math.floor(r('fc') * 8), o: r('o') };
}
export const open = S => S.rv.filter(r => r.st === 'open');

/* 地図・検索・AIの点くらべ。ねらう言葉ごとに、自分とライバルを1列にならべる */
const CTR_M = [.27, .18, .13, .075, .055, .043, .035, .029, .024, .02, .017, .015, .013, .012, .011, .01], CTR_S = [.203, .072, .038, .02, .018, .016, .01, .008, .006, .005, .003, .003, .002, .002, .002, .002, .001, .001, .001, .001, .001];
export const PORTAL = [['予約サイト｜おすすめ20院', 64], ['まとめサイト｜人気の歯医者', 56], ['口コミサイト｜地域べつ一覧', 49], ['街の情報サイト｜歯医者さがし', 40]];
export const starW = a => .38 + .56 * sig((a - 3.86) / .15) + .2 * clamp((a - 4) / .8) - .2 * clamp((3.4 - a) / 1.4);
const rateW = (n, a) => starW(a) * (.72 + .28 * Math.min(1, n / 25));
export const mapPt = (lv, n, a, near, foc, pen = 0) => .4 * lv + 11 * Math.log10(1 + n) + 15 * (a - 3.6) * Math.min(1, n / 15) + near + (foc ? 7 : 0) - pen;
export const seoPt = (lv, n, hp, foc, fame) => .62 * lv + .16 * hp + 3 * Math.log10(1 + n) + (foc ? 7 : 0) + fame;
export const aiPt = (lv, n, a, hp, foc, fame, por) => .42 * lv + .1 * hp + 9 * Math.log10(1 + n) + 11 * (a - 3.6) * Math.min(1, n / 20) + (foc ? 8 : 0) + fame + por;
const offers = (r, k) => k === 'night' ? r.late : k === 'kids' ? r.k !== 'spec' : k === 'imp' ? r.foc.includes('imp') || r.q > 62 && r.k !== 'kids' : k === 'ortho' ? r.foc.includes('ortho') || r.k === 'chain' || r.k === 'new' : k === 'visit' ? r.o < .3 : k === 'white' ? r.k !== 'old' : k === 'cera' ? r.q > 52 : 1;
const aiCut = A => Math.max(A[3] ? (A[2].s + A[3].s) / 2 : A.length > 2 ? A[2].s - 6 : 18, 24);
/* 自分の点だけを s に変えたら、AIに名前が出る割合はいくつか */
export function aiP(A, s) { const B = A.map(x => x.me ? { me: 1, s } : x).sort((a, b) => b.s - a.s); return clamp(sig((s - aiCut(B)) / 5.5), .01, .95); }
export function rankings(S, k, me) {
  const V = open(S).filter(r => offers(r, k)), W = D.WORDS[k], fo = r => r.foc.includes(k), nr = d => 6 * Math.exp(-d / 500), nv = S.cfg.nv, N0 = { pt: {}, seo: 0, ai: 0 };   // まわりの医院の名前にも、同じ力がある
  const M = [], G = [], A = [];
  for (const r of V) { const w = rateW(r.rn, r.ra), N = nv ? nameOf(r.n, S.mk) : N0; M.push({ r, s: mapPt(r.map, r.rn, r.ra, nr(r.d), fo(r)) + (N.pt[k] || 0), w }); if (r.seo > 4) G.push({ r, s: seoPt(r.seo, r.rn, 50, fo(r), r.k === 'spec' ? 4 : 0) + N.seo, w }); A.push({ r, s: aiPt(r.ai, r.rn, r.ra, 50, fo(r), r.k === 'spec' ? 4 : 0, (r.k === 'chain' ? 4 : 0) + (r.li ? fo(r) ? 7 : 2.5 : 0)) + N.ai, w }); }
  const w = rateW(S.rev.n, S.rev.avg); M.push({ me: 1, s: me.map, w: w * me.xm }); if (me.seo != null) G.push({ me: 1, s: me.seo, w: w * me.xs }); A.push({ me: 1, s: me.ai, w: w * me.xa });
  PORTAL.forEach(([n, s], i) => G.push({ por: n, s: s * (.8 + .22 * W.por) - i, w: .8 }));
  const by = (a, b) => b.s - a.s || (a.me ? 1 : -1); M.sort(by); G.sort(by); A.sort(by);
  M.forEach((x, i) => x.c = (CTR_M[i] || .008) * x.w); G.forEach((x, i) => x.c = (CTR_S[i] || .002) * x.w);
  // AIは3軒ほどの名前を出す。3番目の点とくらべて、名前が出る割合を決める
  const cut = aiCut(A); A.forEach((x, i) => { x.p = clamp(sig((x.s - cut) / 5.5), .01, .95); x.c = x.p * x.w * (i ? 1 : 1.15); });
  return { M, G, A };
}

/* 患者さんの取り合い。戻り値＝自分に来る人（道すじ別）と、ライバル1軒ずつの新しい患者さん */
export function flows(S, Q, me, T) {
  const V = open(S), nw = {}, ch = { near: 0, ref: 0, map: 0, seo: 0, ai: 0, portal: 0 }; V.forEach(r => nw[r.id] = 0);
  const ai = S.aiS, mapS = .225 - ai * .25, seoS = .185 - ai * .45, por = .055, nearS = .19, refS = 1 - ai - mapS - seoS - por - nearS;
  const split = (n, key, wme, wf) => { let s = wme; const w = V.map(r => { const x = wf(r); s += x; return x; }); if (s <= 0) return; ch[key] += n * wme / s; V.forEach((r, i) => nw[r.id] += n * w[i] / s); };
  split(Q * nearS, 'near', me.near, r => r.vis * Math.exp(-r.d / 1500) * (r.late ? 1.12 : 1) * (.8 + .2 * Math.min(1, r.hp / 50)));
  split(Q * refS, 'ref', me.ref, r => (r.fans * .45 + r.nw * 13) * clamp((r.q - 40) / 22, .1, 2));
  split(Q * por, 'portal', me.portal, r => (r.k === 'chain' ? 1.3 : r.k === 'new' || r.k === 'mall' ? .8 : r.k === 'old' ? .06 : .35) * rateW(r.rn, r.ra));
  // 言葉ごと
  const gen = T.filter(t => t.gen), sm = gen.reduce((a, t) => a + t.vm, 0), ss = gen.reduce((a, t) => a + t.vs, 0), sa = gen.reduce((a, t) => a + t.va, 0);
  for (const t of gen) {
    const put = (n, L, key) => { const s = L.reduce((a, x) => a + x.c, 0); if (!s) return 0; let mine = 0; for (const x of L) { const v = n * x.c / s; if (x.me) mine = v * me.rf; else if (x.r) nw[x.r.id] += v; else if (x.por) ch.portal += v * me.portal * .22; } ch[key] += mine; return mine; };
    t.gm = put(Q * mapS * t.vm / sm, t.L.M, 'map'); t.gs = put(Q * seoS * t.vs / ss, t.L.G, 'seo'); t.ga = put(Q * ai * t.va / sa, t.L.A, 'ai');
  }
  return { ch, nw };
}

/* ライバルの1か月 */
export function stepRivals(S, nw, news) {
  const m = S.m, r2 = (...k) => rnd(S.seed, m, 'rs', ...k), t = m / 12, mine = S.last?.W?.filter(w => w.map <= 3 || (w.seo && w.seo <= 4)).length || 0, avg = S.mk.Q0 / Math.max(1, open(S).length + 1), hot = 1 + .22 * mine + (S.last && S.last.nw > avg * 1.35 ? .8 : 0), nv = S.cfg.nv, LT = nv ? liTop(S) : 0;
  for (const r of S.rv) {
    if (r.st === 'new') { if (m >= r.op) { r.st = 'open'; news.push(['open', r.id, `${r.n}が開院しました。内覧会に、列ができています。`]); r.fans = 120 + (r.fans0 || 0); } continue; }
    if (r.st !== 'open') continue; const K = D.RIVAL[r.k], q = (...k) => r2(r.id, ...k); r.nw = nw[r.id] || 0;
    // 力がへる・ふえる
    r.seo = Math.max(0, r.seo - .28); r.map = Math.max(0, r.map - .22); r.ai = Math.max(0, r.ai - .2 + .16 * Math.min(1, t / 3)); r.ad = Math.max(0, r.ad - 6 + (r.k === 'chain' ? 5 : 0));
    r.rn += (r.nw * .035 + r.fans * .0009) * (.6 + .8 * q('rv')); r.ra = clamp(r.ra + (3.1 + (r.q - 50) / 26 - r.ra) * .012, 2.4, 4.9);
    if (r.mv) { const M = D.MOVES[r.mv.k], g = M.g * (K.rich ? 1.25 : 1) * (.8 + .5 * r.o); if (r.mv.k === 'seo') r.seo += g * Math.max(0, 1 - r.seo / 96); if (r.mv.k === 'map') { r.map += g * Math.max(0, 1 - r.map / 95); r.rn += 4 + 9 * r.o; r.ra = clamp(r.ra + .012, 0, 4.8); } if (r.mv.k === 'ai') r.ai += g * Math.max(0, 1 - r.ai / 94); if (r.mv.k === 'ad') r.ad = Math.min(90, r.ad + g); if (r.mv.k === 'sns') { r.ai += .7; r.map += .5; } if (m >= r.mv.to) r.mv = null; }
    else if (q('mv') < .034 * K.act * hot * (r.hp > 35 ? 1 : .35) * (r.age > 66 ? .4 : 1) * (LT && r.foc.some(w => same(S, w)) ? 1 - .3 * LT : 1)) move(S, r, q, news);
    if (LT > .5 && r.foc.length && q('sag') < .022 * LT) { const w = r.foc.find(w => same(S, w) >= 1); if (w) { r.foc = r.foc.filter(x => x !== w); r.seen = 1; news.push(['sag', r.id, `${r.n}が、${{ clean: '歯周病', imp: 'インプラント', ortho: '矯正', kids: '子ども' }[w]}の看板を、小さくしました。「学会の名簿に、あの先生がのっているから」`]); } }   // 名簿の先生がいると、同じ専門で張り合いにくい
    // ふところ具合（患者さんの数で決まる）
    r.fans = Math.max(0, r.fans * (1 - .0168) + r.nw * .46 * (.6 + r.q / 150)); const inc = (r.nw * 5 * 7700 + r.fans * .27 * 7300) * 1.12, cost = (1150000 + r.ch * 560000) * (K.rich ? .92 : 1) * Math.pow(1.012, t), z = inc / cost - 1;
    r.hp = clamp(r.hp + clamp(z * 7, -4.2, 1.8), 0, 100); if (m % 12 === 11) r.age++;
    if (r.age >= 69 && q('age') < .0045 + (r.age - 69) * .0022) { shut(S, r, 'age', news); continue; }
    if (r.hp <= 0) shut(S, r, 'cash', news);
  }
  // 新しい歯医者（すいている街ほど、来やすい）
  const n = open(S).length + S.rv.filter(r => r.st === 'new').length, need = S.mk.T / (n + 2) / 1900, p = clamp((.007 + .016 * S.mk.u) * need ** 1.6, .001, .045);
  if (m > 3 && n < 15 && S.mk.T > 3500 && r2('newp') < p * (1 - .18 * LT)) { const r = make(S, 'n' + m, null, {}, 1); r.st = 'new'; r.op = m + 3; r.hp = 80; r.ad = 50; S.rv.push(r); news.push(['build', r.id, `あなたの医院から${r.d}mの所で、「${r.n}」の工事が始まりました。${r.op - m}か月後に開院するそうです。`]); }
}
const same = (S, w) => { const k = Object.keys(LW).find(k => LW[k] === w); return k && liOn(S, k) ? certOn(S, k) : 0; };
function move(S, r, q, news) {
  const t = S.m / 12, W = Object.entries(D.MOVES).filter(([k]) => !(k === 'late' && r.late) && !(k === 'ct' && r.ct) && !(k === 'ad' && r.hp < 45) && !(k === 'cert' && (!S.cfg.nv || r.li || r.k === 'old' || r.k === 'mall' || r.k === 'chain' || S.m < 12))).map(([k, v]) => [k, v.w * (k === 'ai' ? .4 + .5 * t : k === 'seo' && r.seo > 70 ? .3 : 1)]);
  let x = q('mk') * W.reduce((a, b) => a + b[1], 0), k = 'map'; for (const [a, w] of W) if ((x -= w) <= 0) { k = a; break; }
  const M = D.MOVES[k]; r.mv = { k, to: S.m + Math.round(lerp(M.len, q('ml'))), at: S.m }; if (k === 'ct') { r.ct = 1; r.q = Math.min(92, r.q + 6); r.vis *= 1.12; } if (k === 'late') r.late = 1; if (k === 'cert') { r.li = 1; r.q = Math.min(92, r.q + 3); if (!r.foc.length) r.foc = ['clean']; } if (k === 'wage') r.wage = S.m + 8; r.seen = 1;
  news.push([k, r.id, pick(M.t, q('mt')).replace('{n}', r.n)]);
}
export function shut(S, r, why, news) { r.st = 'closed'; r.cl = S.m; r.why = why; r.mv = null; S.orph = (S.orph || 0) + r.fans * .85; news.push(['close', r.id, why === 'age' ? `${r.n}が、今月で閉院します。院長は${r.age}歳でした。` : `${r.n}に「閉院のお知らせ」が貼られました。`]); }
/* 歯の健康にたとえた、医院の具合 */
export const TEETH = [['健全', 'ok'], ['C1', 'c1'], ['C2', 'c2'], ['C3', 'c3'], ['C4', 'c4'], ['欠損', 'no']];
export const toothOf = r => r.st === 'closed' ? 5 : r.hp > 72 ? 0 : r.hp > 50 ? 1 : r.hp > 30 ? 2 : r.hp > 12 ? 3 : 4;
