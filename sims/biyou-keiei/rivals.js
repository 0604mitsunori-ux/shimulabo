// 街の美容室たち。1軒ずつが、口コミ・検索・地図・AI・予約サイト・人を持ち、毎月動く。お客さんは取り合い（合計は変わらない）。
import * as D from './data.js';
import { rnd, clamp, sig, month, wordTable } from './engine.js';
import { nameOf } from './namae.js';
const lerp = (a, r) => a[0] + (a[1] - a[0]) * r, pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];

/* はじめの顔ぶれ */
export function genRivals(S) {
  const L = [], used = {}, n = S.mk.nR; for (let i = 0; i < n; i++) L.push(make(S, 'r' + i, null, used)); L.sort((a, b) => a.d - b.d);
  // 新しいお客さんの入り方とつり合う人数にそろえる（はじめの1年で、みんなが急にふえたり、へったりしないように）
  S.rv = L; for (let i = 0; i < 6; i++) { const F = flows(S, S.mk.Q0, { near: 0, ref: 0, yoy: 0, rf: 0 }, wordTable(S)); for (const r of L) { const e = F.nw[r.id] * keep(r) / CHURN; r.fans = Math.round(Math.max(24, .6 * r.fans + .4 * Math.min(e, capOf(r) * 1.05))); r.base = r.fans; r.nw = F.nw[r.id]; } }
  return L;
}
const CHURN = .0155, keep = r => .3 * (.55 + r.q / 145), capOf = r => r.k === 'cut' ? r.ch * 520 : r.ch * 135 + 70, room = r => clamp((1.1 - r.fans / capOf(r)) / .25, .06, 1);   // 椅子の数で、受けられる人数が決まる
function kindOf(S, r, fresh) {
  const u = S.mk.u, W = Object.entries(D.RIVAL).map(([k, v]) => [k, v.w * (k === 'chain' ? .2 + 1.8 * u : k === 'cut' ? (fresh ? 2 : 1) * (.4 + 1.2 * u) : k === 'men' ? (fresh ? 1.8 : 1) * (.3 + 1.4 * u) : k === 'old' ? (fresh ? 0 : 1.5 - 1.1 * u) : k === 'std' ? (fresh ? .4 : 1) : k === 'new' ? (fresh ? 3 : 1) * (.5 + u) : k === 'one' ? (fresh ? 1.6 : 1) : 1)]);
  let t = r * W.reduce((a, b) => a + b[1], 0); for (const [k, w] of W) if ((t -= w) <= 0) return k; return 'std';
}
const fill = (S, t, r, j) => t.replace('{s}', pick(D.RS, r('ns', j))).replace('{p}', pick(D.RP, r('np', j))).replace('{h}', pick(D.RH, r('nh', j))).replace('{c}', pick(D.RC2, r('nc', j))).replace('{t}', S.mk.short);
export const exName = (S, id) => fill(S, pick(D.RNAME.ex, .5), (...k) => rnd(S.seed, 'exn', id, ...k), 0);
export function make(S, id, kind, used = {}, fresh = 0) {
  const r = (...k) => rnd(S.seed, 'riv', id, ...k), k = kind || kindOf(S, r('k'), fresh), K = D.RIVAL[k]; let n = '', j = 0;
  do n = fill(S, pick(D.RNAME[k], r('nf', j)), r, j); while ((used[n] || S.rv?.some(x => x.n === n) || S.deshi?.some(x => x.shop === n)) && ++j < 24); used[n] = 1;
  const walk = S.cfg.loc === 'ekimae' || S.cfg.loc === 'bldg';
  return { id, k, n, d: Math.round((walk ? 40 + 620 * r('d') ** 1.25 : 140 + 1700 * r('d') ** 1.1) / 10) * 10, ang: r('a') * 6.283, age: Math.round(lerp(K.age, r('ag'))), ch: Math.round(lerp(K.ch, r('c'))), q: lerp(K.q, r('q')), vis: K.vis * (.8 + .4 * r('v')), pr: K.pr * (.9 + .2 * r('pr')),
    seo: lerp(K.seo, r('s')) * (fresh ? .5 : 1), map: lerp(K.map, r('m')) * (fresh ? .8 : 1), ai: lerp(K.ai, r('ai')) * (fresh ? .4 : 1), yoy: lerp(K.yoy, r('y')), sns: k === 'new' || k === 'men' || k === 'chain' || k === 'ex' ? .4 + r('sn') : .15 * r('sn'), ad: k === 'chain' ? 30 + 30 * r('ad') : 0, rn: lerp(K.rev, r('rn') ** 1.6) * (fresh ? .06 : 1), ra: lerp(K.av, r('ra')), fans: Math.round(lerp(K.fans, r('f'))), base: 0, foc: K.foc.filter((_, i) => r('fo', i) < .75), late: r('l') < (k === 'chain' || k === 'cut' ? .8 : k === 'new' || k === 'men' ? .5 : .08) ? 1 : 0,
    hp: K.rich ? 88 : 42 + 48 * r('hp'), mv: null, st: 'open', nw: 12, face: Math.floor(r('fc') * 8), o: r('o') };
}
export const open = S => S.rv.filter(r => r.st === 'open');

/* 地図・検索・AIの点くらべ。ねらう言葉ごとに、自分とライバルを1列にならべる */
const CTR_M = [.27, .18, .13, .075, .055, .043, .035, .029, .024, .02, .017, .015, .013, .012, .011, .01], CTR_S = [.203, .072, .038, .02, .018, .016, .01, .008, .006, .005, .003, .003, .002, .002, .002, .002, .001, .001, .001, .001, .001];
export const PORTAL = [['大手の予約サイト｜この街の美容室', 82], ['大手の予約サイト｜人気の髪型', 70], ['まとめサイト｜おすすめ20店', 56], ['口コミサイト｜地域べつ一覧', 46]];
export const starW = a => .38 + .56 * sig((a - 3.95) / .16) + .2 * clamp((a - 4) / .8) - .2 * clamp((3.4 - a) / 1.4);
const rateW = (n, a) => starW(a) * (.72 + .28 * Math.min(1, n / 25));
export const mapPt = (lv, n, a, near, foc, pen = 0) => .4 * lv + 11 * Math.log10(1 + n) + 15 * (a - 3.6) * Math.min(1, n / 15) + near + (foc ? 7 : 0) - pen;
export const seoPt = (lv, n, hp, foc, fame) => .62 * lv + .16 * hp + 3 * Math.log10(1 + n) + (foc ? 7 : 0) + fame;
/* por＝予約サイトへののせ方。AIは予約サイトのページをよく見るので、点が大きい */
export const aiPt = (lv, n, a, hp, foc, fame, por) => .42 * lv + .1 * hp + 9 * Math.log10(1 + n) + 11 * (a - 3.6) * Math.min(1, n / 20) + (foc ? 8 : 0) + fame + por;
const offers = (r, k) => k === 'night' ? r.late : k === 'cheap' ? r.pr < .86 : k === 'mens' ? r.k === 'men' || r.k === 'cut' || r.k === 'chain' || r.o < .3 : k === 'gray' ? r.q > 58 && r.k !== 'cut' && r.k !== 'men' : k === 'shuku' ? r.q > 54 && r.k !== 'cut' : k === 'kami' ? r.k === 'new' || r.k === 'chain' || r.o < .35 : k === 'spa' ? r.k === 'chain' || r.o < .32 : k === 'lash' ? r.k === 'chain' || r.o > .74 : k === 'kimono' ? r.k === 'old' || r.k === 'std' || r.o < .2 : 1;
const yoyPt = y => y <= 0 ? 0 : Math.min(11, 2 + 3.2 * Math.sqrt(y));
const aiCut = A => Math.max(A[3] ? (A[2].s + A[3].s) / 2 : A.length > 2 ? A[2].s - 6 : 18, 24);
/* 自分の点だけを s に変えたら、AIに名前が出る割合はいくつか */
export function aiP(A, s) { const B = A.map(x => x.me ? { me: 1, s } : x).sort((a, b) => b.s - a.s); return clamp(sig((s - aiCut(B)) / 5.5), .01, .95); }
export function rankings(S, k, me) {
  const V = open(S).filter(r => offers(r, k)), W = D.WORDS[k], fo = r => r.foc.includes(k), nr = d => 6 * Math.exp(-d / 420), nv = S.cfg.nv, N0 = { pt: {}, seo: 0, ai: 0 }, ch = r => k === 'cheap' ? clamp((1 - r.pr) * 22, -6, 14) : 0;   // まわりの店の名前にも、同じ力がある
  const M = [], G = [], A = [];
  for (const r of V) { const w = rateW(r.rn, r.ra), N = nv ? nameOf(r.n, S.mk) : N0; M.push({ r, s: mapPt(r.map, r.rn, r.ra, nr(r.d), fo(r)) + (N.pt[k] || 0) + ch(r), w }); if (r.seo > 4) G.push({ r, s: seoPt(r.seo, r.rn, 50, fo(r), 0) + N.seo + ch(r), w }); A.push({ r, s: aiPt(r.ai, r.rn, r.ra, 50, fo(r), 0, yoyPt(r.yoy)) + N.ai + ch(r), w }); }
  const w = rateW(S.rev.n, S.rev.avg); M.push({ me: 1, s: me.map, w: w * me.xm }); if (me.seo != null) G.push({ me: 1, s: me.seo, w: w * me.xs }); A.push({ me: 1, s: me.ai, w: w * me.xa });
  PORTAL.forEach(([n, s], i) => G.push({ por: n, s: s * (.78 + .22 * W.por) - i, w: .8 }));
  const by = (a, b) => b.s - a.s || (a.me ? 1 : -1); M.sort(by); G.sort(by); A.sort(by);
  M.forEach((x, i) => x.c = (CTR_M[i] || .008) * x.w); G.forEach((x, i) => x.c = (CTR_S[i] || .002) * x.w);
  // AIは3軒ほどの名前を出す。3番目の点とくらべて、名前が出る割合を決める
  const cut = aiCut(A); A.forEach((x, i) => { x.p = clamp(sig((x.s - cut) / 5.5), .01, .95); x.c = x.p * x.w * (i ? 1 : 1.15); });
  return { M, G, A };
}

/* 新しいお客さんの取り合い。戻り値＝自分に来る人（道すじ別）と、ライバル1軒ずつの新しいお客さん。
   はじめの美容室の探し方の割合は、公開の調査（予約サイト・紹介・通りがかり・地図・検索・SNS）をもとにした設定 */
export const shares = ai => { const yoy = .33 - ai * .3, map = .12 - ai * .1, seo = .065 - ai * .15, near = .18, ref = .24; return { ai, yoy, map, seo, near, ref, sns: Math.max(.02, 1 - ai - yoy - map - seo - near - ref) }; };
export function flows(S, Q, me, T) {
  const V = open(S), nw = {}, rm = {}, ch = { near: 0, ref: 0, map: 0, seo: 0, ai: 0, yoy: 0 }, O = S.mk.oth, H = shares(S.aiS), m = S.m; V.forEach(r => { nw[r.id] = 0; rm[r.id] = room(r); }); let shY = 0;
  const split = (n, key, wme, wf, wo) => { let s = wme + wo * O; const w = V.map(r => { const x = wf(r) * rm[r.id]; s += x; return x; }); if (s <= 0) return 0; if (key) ch[key] += n * wme / s; V.forEach((r, i) => nw[r.id] += n * w[i] / s); return wme / s; };
  split(Q * H.near, 'near', me.near, r => r.vis * Math.exp(-r.d / 1200) * (r.late ? 1.1 : 1) * (.8 + .2 * Math.min(1, r.hp / 50)) * (r.k === 'cut' ? 1.5 : 1), .3);
  split(Q * H.ref, 'ref', me.ref, r => (r.fans + 14) * clamp((r.q - 34) / 26, .1, 1.7), 120);
  shY = split(Q * H.yoy, 'yoy', me.yoy, r => r.yoy * (r.half > m ? 1.65 : 1) * rateW(r.rn, r.ra), .5);
  split(Q * H.sns, '', 0, r => r.sns * (r.q / 60) + (r.ad > 0 ? r.ad / 60 : 0) + .05, .12);
  // 言葉ごと
  const gen = T.filter(t => t.gen), sm = gen.reduce((a, t) => a + t.vm, 0), ss = gen.reduce((a, t) => a + t.vs, 0), sa = gen.reduce((a, t) => a + t.va, 0);
  for (const t of gen) {
    const put = (n, L, key, o) => { const s = L.reduce((a, x) => a + x.c, 0) + o * O; if (!s) return 0; let mine = 0; for (const x of L) { const v = n * x.c / s; if (x.me) mine = v * me.rf; else if (x.r) nw[x.r.id] += v * rm[x.r.id]; else if (x.por) ch.yoy += v * shY; } ch[key] += mine; return mine; };
    t.gm = put(Q * H.map * t.vm / sm, t.L.M, 'map', .006); t.gs = put(Q * H.seo * t.vs / ss, t.L.G, 'seo', .001); t.ga = put(Q * H.ai * t.va / sa, t.L.A, 'ai', .01);
  }
  return { ch, nw, H };
}

/* 流行：毎年4月に、さがす人のふえるメニューが変わる */
const TREND = { kami: ['「髪質改善」をさがす人が、ふえています。', .9], high: ['白髪を、かくさずなじませる髪が、はやり始めました。', 1.2], spa: ['「ヘッドスパ」の動画が、よく見られています。', 1], mens: ['男の人のパーマが、はやり始めました。', 1], lash: ['まつげパーマをする人が、ふえています。', .8], shuku: ['まっすぐな髪が、はやり始めました。', .8], digi: ['大きく巻いた髪が、はやり始めました。', .8] };
export function trends(S, news) {
  const y = Math.floor(S.m / 12), r = (...k) => rnd(S.seed, 'trend', y, ...k), K = Object.keys(TREND).filter(k => k !== S.boom), W = K.map(k => TREND[k][1]); let x = r('k') * W.reduce((a, b) => a + b, 0), k = K[0]; for (let i = 0; i < K.length; i++) if ((x -= W[i]) <= 0) { k = K[i]; break; }
  for (const j in TREND) S.trend[j] = clamp(S.trend[j] + (1 - S.trend[j]) * .55 + (r('n', j) - .5) * .12, .6, 1.4); S.trend[k] = 1.6 + .6 * r('p'); S.boom = k; news.push(['trend', k, TREND[k][0]]);
}

/* ライバルの1か月 */
export function stepRivals(S, nw, news) {
  const m = S.m, r2 = (...k) => rnd(S.seed, m, 'rs', ...k), t = m / 12, mine = S.last?.W?.filter(w => w.map <= 3 || (w.seo && w.seo <= 5)).length || 0, avg = S.mk.Q0 / Math.max(1, open(S).length + S.mk.oth + 1), hot = 1 + .2 * mine + (S.last && S.last.nw > avg * 1.5 ? .7 : 0);
  for (const r of S.rv) {
    if (r.st === 'new') { if (m >= r.op) { r.st = 'open'; r.fans = 30 + (r.fans0 || 0); r.base = Math.max(r.base || 0, D.RIVAL[r.k].fans[0] * 1.1); if (!r.ex) news.push(['open', r.id, `${r.n}が開店しました。店の前に、花がならんでいます。`]); else news.push(['open', r.id, `${r.n}が開店しました。あなたの店で働いていた人の店です。`]); } continue; }
    if (r.st !== 'open') continue; const K = D.RIVAL[r.k], q = (...k) => r2(r.id, ...k); r.nw = nw[r.id] || 0;
    // 力がへる・ふえる
    r.seo = Math.max(0, r.seo - .26); r.map = Math.max(0, r.map - .2); r.ai = Math.max(0, r.ai - .2 + .16 * Math.min(1, t / 3)); r.ad = Math.max(0, r.ad - 6 + (r.k === 'chain' ? 5 : 0));
    r.rn += (r.nw * .04 + r.fans * .0012) * (.6 + .8 * q('rv')); r.ra = clamp(r.ra + (3.3 + (r.q - 50) / 24 - r.ra) * .012, 2.4, 4.9);
    if (r.mv) { const M = D.MOVES[r.mv.k], g = M.g * (K.rich ? 1.25 : 1) * (.8 + .5 * r.o); if (r.mv.k === 'seo') r.seo += g * Math.max(0, 1 - r.seo / 96); if (r.mv.k === 'map') { r.map += g * Math.max(0, 1 - r.map / 95); r.rn += 3 + 7 * r.o; r.ra = clamp(r.ra + .012, 0, 4.8); } if (r.mv.k === 'ai') r.ai += g * Math.max(0, 1 - r.ai / 94); if (r.mv.k === 'ad') r.ad = Math.min(90, r.ad + g); if (r.mv.k === 'sns') { r.ai += .7; r.map += .4; r.sns = Math.min(2.4, r.sns + .12); } if (r.mv.k === 'yoy') r.yoy = Math.min(6, r.yoy + .16); if (m >= r.mv.to) r.mv = null; }
    else if (q('mv') < .032 * K.act * hot * (r.hp > 35 ? 1 : .5) * (r.age > 66 ? .4 : 1)) move(S, r, q, news);
    // ふところ具合（お客さんの数で決まる）
    r.fans = Math.max(0, r.fans * (1 - CHURN) + r.nw * keep(r)); const z = (r.fans * .36 + r.nw) / Math.max(4, r.base * (.36 + CHURN / .3) * (.86 + .16 * r.o) * Math.pow(1.009, t)) - 1;
    r.hp = clamp(r.hp + clamp(z * 8, -4.2, 1.8) * (r.half > m ? 1.25 : 1), 0, 100); if (m % 12 === 11) r.age++;
    if (r.age >= 70 && q('age') < .004 + (r.age - 70) * .0019) { shut(S, r, 'age', news); continue; }
    if (r.hp <= 0) shut(S, r, 'cash', news);
  }
  // 新しい美容室（すいている街ほど、来やすい。美容室は、毎年たくさん生まれて、たくさん消える）
  const n = open(S).length + S.rv.filter(r => r.st === 'new').length, need = S.mk.nT / Math.max(1, n + S.mk.oth), p = clamp((.012 + .028 * S.mk.u) * need ** 1.8, .002, .07);
  if (m > 3 && n < 15 && S.mk.T > 2500 && r2('newp') < p) { const r = make(S, 'n' + m, null, {}, 1); r.st = 'new'; r.op = m + 2; r.hp = 78; r.ad = r.k === 'chain' || r.k === 'cut' ? 50 : 20; r.half = r.k === 'cut' ? 0 : m + 7; S.rv.push(r); news.push(['build', r.id, `あなたの店から${r.d}mの所で、「${r.n}」の工事が始まりました。${r.op - m}か月後に開店するそうです。`]); }
}
function move(S, r, q, news) {
  const t = S.m / 12, W = Object.entries(D.MOVES).filter(([k]) => !(k === 'late' && r.late) && !(k === 'ad' && r.hp < 45) && !(k === 'cert' && (r.ce || r.k === 'old' || r.k === 'cut')) && !(k === 'yoy' && (r.k === 'cut' || r.yoy > 5)) && !(k === 'half' && (r.k === 'cut' || r.k === 'old' || r.half > S.m))).map(([k, v]) => [k, v.w * (k === 'ai' ? .4 + .5 * t : k === 'half' && r.hp < 45 ? 2.4 : k === 'seo' && r.seo > 70 ? .3 : 1)]);
  let x = q('mk') * W.reduce((a, b) => a + b[1], 0), k = 'map'; for (const [a, w] of W) if ((x -= w) <= 0) { k = a; break; }
  const M = D.MOVES[k]; r.mv = { k, to: S.m + Math.round(lerp(M.len, q('ml'))), at: S.m }; if (k === 'late') r.late = 1; if (k === 'half') r.half = r.mv.to + 1; if (k === 'cert') { r.ce = 1; r.q = Math.min(92, r.q + 4); r.ai += 5; } if (k === 'wage') r.wage = S.m + 8; r.seen = 1;
  news.push([k, r.id, pick(M.t, q('mt')).replace('{n}', r.n)]);
}
export function shut(S, r, why, news) { r.st = 'closed'; r.cl = S.m; r.why = why; r.mv = null; S.orph = (S.orph || 0) + r.fans * .8; news.push(['close', r.id, why === 'age' ? `${r.n}が、今月で閉店します。店主は${r.age}歳でした。` : `${r.n}に「閉店のお知らせ」が貼られました。`]); }
/* 店の具合（髪にたとえる） */
export const KAMI = [['つやつや', 'g0'], ['ふつう', 'g1'], ['ぱさつき', 'g2'], ['枝毛', 'g3'], ['切れ毛', 'g4'], ['閉店', 'no']];
export const kamiOf = r => r.st === 'closed' ? 5 : r.hp > 72 ? 0 : r.hp > 50 ? 1 : r.hp > 30 ? 2 : r.hp > 12 ? 3 : 4;
