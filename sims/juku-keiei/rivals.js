// 街の塾たち。1つずつが、口コミ・検索・地図・AI・くらべるサイト・先生を持ち、毎月動く。塾をさがす子は取り合い（合計は変わらない）。
import * as D from './data.js';
import { rnd, clamp, sig, month, wordTable } from './engine.js';
import { nameOf } from './namae.js';
const lerp = (a, r) => a[0] + (a[1] - a[0]) * r, pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];
export const BAND = ['e', 'j', 'h'];                                                  // 小学生・中学生・高校生

/* はじめの顔ぶれ */
export function genRivals(S) {
  const L = [], used = {}, n = S.mk.nR; for (let i = 0; i < n; i++) L.push(make(S, 'r' + i, null, used)); L.sort((a, b) => a.d - b.d);
  // 新しい子の入り方とつり合う人数にそろえる（はじめの1年で、みんなが急にふえたり、へったりしないように）
  S.rv = L; for (let i = 0; i < 6; i++) { const F = flows(S, S.mk.Q0, { near: 0, ref: 0, por: 0, rf: 0, b: { e: 0, j: 0, h: 0 } }, wordTable(S)); for (const r of L) { const e = F.nw[r.id] * .9 / CHURN; r.fans = Math.round(Math.max(9, .6 * r.fans + .4 * Math.min(e, r.cap * 1.02))); r.base = r.fans; r.nw = F.nw[r.id]; } }
  return L;
}
const CHURN = .036, room = r => clamp((1.08 - r.fans / r.cap) / .25, .06, 1);          // 1か月にへる割合（卒業をならしたもの）・席の空き
function kindOf(S, r, fresh) {
  const u = S.mk.u, big = clamp(S.mk.big / .22, .3, 2.2), W = Object.entries(D.RIVAL).map(([k, v]) => [k, v.w * (k === 'old' ? (fresh ? 0 : 1.7 - 1.2 * u) : k === 'one' ? (fresh ? 1.5 : 1) : k === 'kobe' ? (fresh ? 1.6 : 1) * (.35 + 1.1 * u) : k === 'big' ? (.25 + 1.3 * u) * big : k === 'eizo' ? (fresh ? 1.6 : 1) * (.2 + 1.5 * u) : k === 'chu' ? clamp(S.mk.pri * 6, .1, 5) * (.1 + 1.6 * u) : k === 'jishu' ? (fresh ? 2.4 : 1) * (.3 + 1.3 * u) : 1)]);
  let t = r * W.reduce((a, b) => a + b[1], 0); for (const [k, w] of W) if ((t -= w) <= 0) return k; return 'kobe';
}
const fill = (S, t, r, j) => t.replace('{s}', pick(D.RS, r('ns', j))).replace('{p}', pick(D.RP, r('np', j))).replace('{h}', pick(D.RH, r('nh', j))).replace('{c}', pick(D.RC2, r('nc', j))).replace('{t}', S.mk.short);
export const exName = (S, id) => fill(S, pick(D.RNAME.ex, .5), (...k) => rnd(S.seed, 'exn', id, ...k), 0);
export function make(S, id, kind, used = {}, fresh = 0) {
  const r = (...k) => rnd(S.seed, 'riv', id, ...k), k = kind || kindOf(S, r('k'), fresh), K = D.RIVAL[k]; let n = '', j = 0;
  do n = fill(S, pick(D.RNAME[k], r('nf', j)), r, j); while ((used[n] || S.rv?.some(x => x.n === n) || S.deshi?.some(x => x.shop === n)) && ++j < 24); used[n] = 1;
  const walk = S.cfg.loc === 'ekimae';
  return { id, k, n, d: Math.round((walk ? 40 + 760 * r('d') ** 1.25 : 160 + 2100 * r('d') ** 1.1) / 10) * 10, ang: r('a') * 6.283, age: Math.round(lerp(K.age, r('ag'))), cap: Math.round(lerp(K.cap, r('c'))), q: lerp(K.q, r('q')), vis: K.vis * (.8 + .4 * r('v')), pr: K.pr * (.9 + .2 * r('pr')), g: { e: K.g[0], j: K.g[1], h: K.g[2] },
    seo: lerp(K.seo, r('s')) * (fresh ? .5 : 1), map: lerp(K.map, r('m')) * (fresh ? .8 : 1), ai: lerp(K.ai, r('ai')) * (fresh ? .4 : 1), por: lerp(K.por, r('y')), sns: k === 'jishu' || k === 'eizo' || k === 'ex' ? .4 + r('sn') : .15 * r('sn'), ad: K.rich ? 24 + 30 * r('ad') : 0, rn: lerp(K.rev, r('rn') ** 1.6) * (fresh ? .06 : 1), ra: lerp(K.av, r('ra')), fans: Math.round(lerp(K.fans, r('f'))), base: 0, foc: K.foc.filter((_, i) => r('fo', i) < .75), late: r('l') < (K.rich ? .7 : k === 'jishu' ? .9 : .2) ? 1 : 0,
    hp: K.rich ? 88 : 42 + 48 * r('hp'), mv: null, st: 'open', nw: 3, face: Math.floor(r('fc') * 8), o: r('o') };
}
export const open = S => S.rv.filter(r => r.st === 'open');

/* 地図・検索・AIの点くらべ。ねらう言葉ごとに、自分とまわりの塾を1列にならべる */
const CTR_M = [.27, .18, .13, .075, .055, .043, .035, .029, .024, .02, .017, .015, .013, .012, .011, .01], CTR_S = [.203, .072, .038, .02, .018, .016, .01, .008, .006, .005, .003, .003, .002, .002, .002, .002, .001, .001, .001, .001, .001];
export const PORTAL = [['塾をくらべるサイト｜この街の塾', 80], ['塾をくらべるサイト｜口コミの多い順', 69], ['まとめ記事｜おすすめの塾15選', 60], ['口コミサイト｜学校ごとの一覧', 48]];
export const starW = a => .38 + .56 * sig((a - 3.9) / .18) + .2 * clamp((a - 4) / .8) - .2 * clamp((3.4 - a) / 1.4);
const rateW = (n, a) => starW(a) * (.72 + .28 * Math.min(1, n / 14));
export const mapPt = (lv, n, a, near, foc, pen = 0) => .4 * lv + 13 * Math.log10(1 + n) + 15 * (a - 3.6) * Math.min(1, n / 9) + near + (foc ? 7 : 0) - pen;
export const seoPt = (lv, n, hp, foc, fame) => .62 * lv + .16 * hp + 3 * Math.log10(1 + n) + (foc ? 7 : 0) + fame;
/* por＝くらべるサイトへののせ方。AIはそのページをよく見るので、点が大きい */
export const aiPt = (lv, n, a, hp, foc, fame, por) => .42 * lv + .1 * hp + 10 * Math.log10(1 + n) + 11 * (a - 3.6) * Math.min(1, n / 12) + (foc ? 8 : 0) + fame + por;
const offers = (r, k) => k === 'chu' ? r.k === 'chu' || (r.k === 'big' && r.o < .5) : k === 'dai' ? r.g.h > .8 : k === 'futoko' ? r.k === 'one' || r.o < .16 : k === 'eiken' ? r.k !== 'eizo' && r.o < .55 : k === 'jishu' ? r.k === 'jishu' || r.k === 'eizo' || r.k === 'big' || r.late : k === 'yasui' ? r.pr < .97 : k === 'kobe' ? r.k === 'kobe' || r.k === 'one' || r.k === 'jishu' || r.k === 'ex' : k === 'teiki' ? r.k !== 'eizo' && r.k !== 'chu' : k === 'koko' ? r.g.j > .6 : 1;
const porPt = y => y <= 0 ? 0 : Math.min(11, 2 + 5 * Math.sqrt(y));
const aiCut = A => Math.max(A[3] ? (A[2].s + A[3].s) / 2 : A.length > 2 ? A[2].s - 6 : 18, 24);
/* 自分の点だけを s に変えたら、AIに名前が出る割合はいくつか */
export function aiP(A, s) { const B = A.map(x => x.me ? { me: 1, s } : x).sort((a, b) => b.s - a.s); return clamp(sig((s - aiCut(B)) / 5.5), .01, .95); }
export function rankings(S, k, me) {
  const V = open(S).filter(r => offers(r, k)), W = D.WORDS[k], fo = r => r.foc.includes(k), nr = d => 6 * Math.exp(-d / 500), nv = S.cfg.nv, N0 = { pt: {}, seo: 0, ai: 0 }, ch = r => k === 'yasui' ? clamp((1 - r.pr) * 40, -6, 14) : 0;
  const M = [], G = [], A = [];
  for (const r of V) { const w = rateW(r.rn, r.ra), N = nv ? nameOf(r.n, S.mk) : N0; M.push({ r, s: mapPt(r.map, r.rn, r.ra, nr(r.d), fo(r)) + (N.pt[k] || 0) + ch(r), w }); if (r.seo > 4) G.push({ r, s: seoPt(r.seo, r.rn, 50, fo(r), 0) + N.seo + ch(r), w }); A.push({ r, s: aiPt(r.ai, r.rn, r.ra, 50, fo(r), 0, porPt(r.por)) + N.ai + ch(r), w }); }
  const w = rateW(S.rev.n, S.rev.avg); M.push({ me: 1, s: me.map, w: w * me.xm }); if (me.seo != null) G.push({ me: 1, s: me.seo, w: w * me.xs }); A.push({ me: 1, s: me.ai, w: w * me.xa });
  PORTAL.forEach(([n, s], i) => G.push({ por: n, s: s * (.78 + .22 * W.por) - i, w: .8 }));
  const by = (a, b) => b.s - a.s || (a.me ? 1 : -1); M.sort(by); G.sort(by); A.sort(by);
  M.forEach((x, i) => x.c = (CTR_M[i] || .008) * x.w); G.forEach((x, i) => x.c = (CTR_S[i] || .002) * x.w);
  // AIは3つほどの塾の名前を出す。3番目の点とくらべて、名前が出る割合を決める
  const cut = aiCut(A); A.forEach((x, i) => { x.p = clamp(sig((x.s - cut) / 5.5), .01, .95); x.c = x.p * x.w * (i ? 1 : 1.15); });
  return { M, G, A };
}

/* 塾をさがす子の取り合い。戻り値＝自分に来る子（道すじ別・学年の帯べつ）と、まわりの塾1つずつの新しい子。
   塾を知った道すじの割合は、公開の調査（紹介25％・口コミ22％・体験19％・ホームページ8％・学校の近く7％・チラシ7％）をもとに、組み直した設定 */
export const shares = ai => { const por = .14 - ai * .16, map = .14 - ai * .16, seo = .13 - ai * .36, near = .16, ref = .37 - ai * .08; return { ai, por, map, seo, near, ref, sns: Math.max(.015, 1 - ai - por - map - seo - near - ref) }; };
export const CH = ['near', 'ref', 'map', 'seo', 'ai', 'por'];
export function flows(S, Q, me, T) {
  const V = open(S), nw = {}, rm = {}, ch = {}, O = S.mk.oth, H = shares(S.aiS), m = S.m; V.forEach(r => { nw[r.id] = 0; rm[r.id] = room(r); }); CH.forEach(k => { ch[k] = { e: 0, j: 0, h: 0 }; });
  const byB = Object.fromEntries(BAND.map(b => [b, V.map(r => r.g[b])])), gO = { e: 1, j: 1.1, h: .5 }, shP = {};
  const split = (n, key, b, wme, wf, wo) => { let s = wme * me.b[b] + wo * O * gO[b]; const w = V.map((r, i) => { const x = wf(r) * rm[r.id] * byB[b][i]; s += x; return x; }); if (s <= 0) return 0; const mine = wme * me.b[b] / s; if (key) ch[key][b] += n * mine; V.forEach((r, i) => { nw[r.id] += n * w[i] / s; }); return mine; };
  const cheap = r => Math.pow(clamp(r.pr, .5, 2), -.8) * (r.free > m ? 1.35 : 1);
  for (const b of BAND) {
    const q = Q[b]; split(q * H.near, 'near', b, me.near, r => r.vis * Math.exp(-r.d / 1400) * (r.late && b === 'h' ? 1.15 : 1) * (.8 + .2 * Math.min(1, r.hp / 50)) * cheap(r), .35);
    split(q * H.ref, 'ref', b, me.ref, r => (r.fans + 8) * clamp((r.q - 34) / 26, .1, 1.7), 52);
    shP[b] = split(q * H.por, 'por', b, me.por, r => r.por * rateW(r.rn, r.ra) * cheap(r), .35);
    split(q * H.sns, '', b, 0, r => r.sns * (r.q / 60) + (r.ad > 0 ? r.ad / 60 : 0) + .05, .12);
  }
  // 言葉ごと。その言葉でさがす子が、小・中・高のどこに多いかで分ける
  const all = {}; BAND.forEach((b, i) => { all[b] = Object.values(D.WORDS).reduce((a, w) => a + w.v * w.b[i], 0); });
  const done = { e: 0, j: 0, h: 0 }; for (const t of T) { t.gm = t.gs = t.ga = 0; }
  for (const t of T) BAND.forEach((b, i) => {
    const f = D.WORDS[t.k].v * D.WORDS[t.k].b[i] / all[b], q = Q[b] * f * (t.pk || 1); done[b] += f; if (!q) return;
    const put = (n, L, key, o) => { let s = o * O * gO[b]; const w = L.map(x => { const v = x.c * (x.me ? me.b[b] : x.r ? x.r.g[b] : 1); s += v; return v; }); if (!s) return 0; let mine = 0; L.forEach((x, j) => { const v = n * w[j] / s; if (x.me) mine = v * me.rf; else if (x.r) nw[x.r.id] += v * rm[x.r.id]; else if (x.por) ch.por[b] += v * shP[b]; }); ch[key][b] += mine; return mine; };
    t.gm += put(q * H.map, t.L.M, 'map', .006); t.gs += put(q * H.seo, t.L.G, 'seo', .001); t.ga += put(q * H.ai, t.L.A, 'ai', .01);
  });
  // 自分の塾が出ていない言葉でさがした子は、まわりの塾へ
  for (const b of BAND) { const n = Q[b] * (H.map + H.seo + H.ai) * Math.max(0, 1 - done[b]), w = V.map((r, i) => byB[b][i] * (r.map + r.seo + 10) * rm[r.id]), s = w.reduce((a, x) => a + x, 0) + 60 * O; if (s > 0) V.forEach((r, i) => { nw[r.id] += n * w[i] / s; }); }
  return { ch, nw, H };
}

/* まわりの塾の1か月 */
export function stepRivals(S, nw, news) {
  const m = S.m, r2 = (...k) => rnd(S.seed, m, 'rs', ...k), t = m / 12, mine = S.last?.W?.filter(w => w.map <= 3 || (w.seo && w.seo <= 5)).length || 0, avg = (S.mk.Q0.e + S.mk.Q0.j + S.mk.Q0.h) / Math.max(1, open(S).length + S.mk.oth + 1), hot = 1 + .14 * mine + (S.last && S.last.join.length > avg * 1.5 ? .6 : 0);
  for (const r of S.rv) {
    if (r.st === 'new') { if (m >= r.op) { r.st = 'open'; r.fans = 8 + (r.fans0 || 0); r.base = Math.max(r.base || 0, D.RIVAL[r.k].fans[0] * 1.05); if (!r.ex) news.push(['open', r.id, `${r.n}が、教室を開きました。窓に、大きな字がならんでいます。`]); else news.push(['open', r.id, `${r.n}が、教室を開きました。あなたの塾で教えていた先生の塾です。`]); } continue; }
    if (r.st !== 'open') continue; const K = D.RIVAL[r.k], q = (...k) => r2(r.id, ...k); r.nw = nw[r.id] || 0;
    r.seo = Math.max(0, r.seo - .26); r.map = Math.max(0, r.map - .2); r.ai = Math.max(0, r.ai - .2 + .16 * Math.min(1, t / 3)); r.ad = Math.max(0, r.ad - 6 + (K.rich ? 5 : 0));
    r.rn += (r.nw * .05 + r.fans * .0022) * (.6 + .8 * q('rv')); r.ra = clamp(r.ra + (3.3 + (r.q - 50) / 24 - r.ra) * .012, 2.4, 4.9);
    if (r.mv) { const M = D.MOVES[r.mv.k], g = M.g * (K.rich ? 1.25 : 1) * (.8 + .5 * r.o); if (r.mv.k === 'seo') r.seo += g * Math.max(0, 1 - r.seo / 96); if (r.mv.k === 'map') { r.map += g * Math.max(0, 1 - r.map / 95); r.rn += 2 + 5 * r.o; r.ra = clamp(r.ra + .012, 0, 4.8); } if (r.mv.k === 'ai') r.ai += g * Math.max(0, 1 - r.ai / 94); if (r.mv.k === 'ad') r.ad = Math.min(90, r.ad + g); if (r.mv.k === 'sns') { r.ai += .7; r.map += .4; r.sns = Math.min(2.4, r.sns + .12); } if (r.mv.k === 'por') r.por = Math.min(4, r.por + .16); if (m >= r.mv.to) r.mv = null; }
    else if (q('mv') < .032 * K.act * hot * (r.hp > 35 ? 1 : .5) * (r.age > 66 ? .4 : 1)) move(S, r, q, news);
    // ふところ具合（生徒の数で決まる。子どもの数がへると、塾もくるしくなる）
    r.fans = Math.max(0, Math.min(r.cap * 1.05, r.fans * (1 - CHURN) + r.nw * .92)); const z = r.fans / Math.max(4, r.base * (.84 + .16 * r.o)) - 1;
    r.hp = clamp(r.hp + clamp(z * 9, -3.6, 1.8) * (r.free > m ? 1.25 : 1), 0, 100); if (m % 12 === 11) r.age++;
    if (r.age >= 71 && q('age') < .004 + (r.age - 71) * .0019) { shut(S, r, 'age', news); continue; }
    if (r.hp <= 0) shut(S, r, 'cash', news);
  }
  // 新しい塾（すいている街ほど、来やすい）
  const n = open(S).length + S.rv.filter(r => r.st === 'new').length, need = S.mk.nT / Math.max(1, n + S.mk.oth), p = clamp((.009 + .02 * S.mk.u) * need ** 1.8, .002, .055);
  if (m > 3 && n < 15 && S.mk.T > 3500 && r2('newp') < p) { const r = make(S, 'n' + m, null, {}, 1); r.st = 'new'; r.op = m + 2; r.hp = 78; r.ad = D.RIVAL[r.k].rich ? 50 : 20; r.free = m + 7; S.rv.push(r); news.push(['build', r.id, `あなたの塾から${r.d}mの所で、「${r.n}」の工事が始まりました。${r.op - m}か月後に開くそうです。`]); }
}
function move(S, r, q, news) {
  const t = S.m / 12, mo = month(S.m), W = Object.entries(D.MOVES).filter(([k]) => !(k === 'late' && r.late) && !(k === 'ad' && r.hp < 45) && !(k === 'cert' && mo !== 3 && mo !== 4) && !(k === 'por' && r.por > 3.4) && !(k === 'muryo' && (r.k === 'old' || r.k === 'one' || r.free > S.m)) && !(k === 'toku' && !D.RIVAL[r.k].rich)).map(([k, v]) => [k, v.w * (k === 'ai' ? .4 + .5 * t : k === 'muryo' && (r.hp < 45 || mo === 6 || mo === 7) ? 2.2 : k === 'cert' ? 5 : k === 'seo' && r.seo > 70 ? .3 : 1)]);
  let x = q('mk') * W.reduce((a, b) => a + b[1], 0), k = 'map'; for (const [a, w] of W) if ((x -= w) <= 0) { k = a; break; }
  const M = D.MOVES[k]; r.mv = { k, to: S.m + Math.round(lerp(M.len, q('ml'))), at: S.m }; if (k === 'late') r.late = 1; if (k === 'muryo') r.free = r.mv.to + 1; if (k === 'toku') { r.toku = r.mv.to; r.q = Math.min(92, r.q + 2); } if (k === 'cert') { r.q = Math.min(92, r.q + 1.5); r.ai += 3; } if (k === 'wage') r.wage = S.m + 8; r.seen = 1;
  news.push([k, r.id, pick(M.t, q('mt')).replace('{n}', r.n)]);
}
export function shut(S, r, why, news) { r.st = 'closed'; r.cl = S.m; r.why = why; r.mv = null; S.orph = (S.orph || 0) + r.fans * .8; r.last = Math.round(r.fans); news.push(['close', r.id, why === 'age' ? `${r.n}が、今月で教室を閉めます。先生は${r.age}歳でした。` : `${r.n}に「閉校のお知らせ」が貼られました。`]); }
/* 塾の具合（模試の判定にたとえる） */
export const HAN = [['A', 'g0'], ['B', 'g1'], ['C', 'g2'], ['D', 'g3'], ['E', 'g4'], ['閉校', 'no']];
export const hanOf = r => r.st === 'closed' ? 5 : r.hp > 72 ? 0 : r.hp > 50 ? 1 : r.hp > 30 ? 2 : r.hp > 12 ? 3 : 4;
