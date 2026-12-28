// まわりの宿。1軒ずつが、予約サイト・地図・検索・AI・口コミ・値段を持ち、毎月動く。つぶれた宿は、灯りの消えた建物になって残る。
import * as D from './data.js';
import { rnd, clamp, sig, month, townRooms } from './engine.js';
import { nameOf } from './namae.js';
const lerp = (a, r) => a[0] + (a[1] - a[0]) * r, pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];

export function genRivals(S) {
  const L = [], used = {}, n = S.mk.nR; for (let i = 0; i < n; i++) L.push(make(S, 'r' + i, null, used)); L.sort((a, b) => a.d - b.d); return L;
}
/* その街らしい顔ぶれ：温泉の有名さ・大きな宿の割合・駅の近さ・海外の人の多さ */
function kindOf(S, r, fresh) {
  const { mk } = S, on = mk.on ? 1 : 0, f = mk.fame, W = Object.entries(D.RIVAL).map(([k, v]) => [k, v.w * (k === 'old' ? (fresh ? 0 : .5 + 1.1 * on) : k === 'big' ? (fresh ? .4 : 1) * (.15 + 1.7 * on * mk.bigR / .16) : k === 'chain' ? (fresh ? 2.2 : 1) * on * (.4 + f) : k === 'lux' ? (fresh ? 2 : 1) * (.2 + 1.6 * f) : k === 'min' ? (fresh ? .1 : 1) * (1.6 - .8 * mk.u) * (mk.sea ? 1.5 : 1) : k === 'biz' ? (S.cfg.loc === 'machi' ? 2.4 : .15 + .9 * mk.u) * (1.3 - on * .8) : k === 'gai' ? (fresh ? 2.4 : 1) * (.3 + 3 * mk.gai) : k === 'minp' ? (fresh ? 4 : .6) * (.5 + 2 * mk.gai) : 1)]);
  let t = r * W.reduce((a, b) => a + b[1], 0); for (const [k, w] of W) if ((t -= w) <= 0) return k; return 'old';
}
const fill = (S, t, r, j) => t.replace('{s}', pick(D.RS, r('ns', j))).replace('{b}', pick(D.RB, r('nb', j))).replace('{c}', pick(D.RC2, r('nc', j))).replace('{l}', pick(D.RL2, r('nl', j))).replace('{p}', pick(D.RP, r('np', j))).replace('{z}', pick(D.RZ, r('nz', j))).replace('{t}', S.mk.short);
export const exName = (S, id) => fill(S, pick(D.RNAME.ex, .5), (...k) => rnd(S.seed, 'exn', id, ...k), 0);
export function make(S, id, kind, used = {}, fresh = 0) {
  const r = (...k) => rnd(S.seed, 'riv', id, ...k), k = kind || kindOf(S, r('k'), fresh), K = D.RIVAL[k]; let n = '', j = 0;
  do n = fill(S, pick(D.RNAME[k], r('nf', j)), r, j); while ((used[n] || S.rv?.some(x => x.n === n)) && ++j < 24); if (used[n] || S.rv?.some(x => x.n === n)) n += ' 2号館'; used[n] = 1; const far = S.cfg.loc === 'yama' ? 2.6 : 1;
  return { id, k, n, d: Math.round((40 + 900 * r('d') ** 1.2) * far / 10) * 10, ang: r('a') * 6.283, age: Math.round(lerp(K.age, r('ag'))), rm: Math.round(lerp(K.rm, r('c') ** 1.3)), q: lerp(K.q, r('q')) * (fresh ? 1.06 : 1), pr: K.p * (.9 + .2 * r('pr')), ox: .82 + .4 * r('ox') + (K.rich ? .1 : 0),
    seo: lerp(K.seo, r('s')) * (fresh ? .5 : 1), map: lerp(K.map, r('m')) * (fresh ? .8 : 1), ai: lerp(K.ai, r('ai')) * (fresh ? .5 : 1), rn: lerp(K.rev, r('rn') ** 1.6) * (fresh ? .06 : 1), ra: lerp(K.av, r('ra')), oc: .4, base: null, foc: Object.keys(D.WORDS).filter((w, i) => r('fo', i) < (K.rich ? .5 : .22)), kt: k === 'lux' ? 'roten' : k === 'gai' ? 'hitori' : r('kt') < .3 ? pick(['kodomo', 'inu', 'ryori', 'hitori'], r('kt2')) : '',
    hp: K.rich ? 86 : 34 + 54 * r('hp'), mv: null, st: 'open', face: Math.floor(r('fc') * 8), o: r('o') };
}
export const open = S => S.rv.filter(r => r.st === 'open');

/* 地図・検索・AIの点くらべ。ねらう言葉ごとに、自分とまわりの宿を1列にならべる */
const CTR_M = [.27, .18, .13, .075, .055, .043, .035, .029, .024, .02, .017, .015, .013, .012, .011, .01], CTR_S = [.203, .072, .038, .02, .018, .016, .01, .008, .006, .005, .003, .003, .002, .002, .002, .002, .001, .001, .001, .001, .001];
export const PORTAL = [['予約サイト｜この街の旅館', 92], ['予約サイト｜口コミの多い順', 82], ['観光協会｜泊まる', 66], ['まとめ記事｜おすすめの宿15選', 62], ['海外の予約サイト｜この街の宿', 58]];
export const starW = a => .36 + .56 * sig((a - 3.95) / .17) + .24 * clamp((a - 4.1) / .7) - .2 * clamp((3.5 - a) / 1.4);
export const rateW = (n, a) => starW(a) * (.7 + .3 * Math.min(1, n / 80));
export const mapPt = (lv, n, a, near, foc, pen = 0) => .4 * lv + 9.5 * Math.log10(1 + n) + 15 * (a - 3.6) * Math.min(1, n / 25) + near + (foc ? 7 : 0) - pen;
export const seoPt = (lv, n, hp, foc, fame) => .62 * lv + .16 * hp + 2.4 * Math.log10(1 + n) + (foc ? 7 : 0) + fame;
export const aiPt = (lv, n, a, hp, foc, fame, por) => .42 * lv + .1 * hp + 7.4 * Math.log10(1 + n) + 11 * (a - 3.6) * Math.min(1, n / 40) + (foc ? 8 : 0) + fame + por;
const offers = (r, k) => k === 'kodomo' ? r.kt === 'kodomo' || r.k === 'big' : k === 'inu' ? r.kt === 'inu' : k === 'roten' ? r.kt === 'roten' || (r.k === 'big' && r.o < .5) : k === 'hitori' ? r.k === 'biz' || r.k === 'gai' || r.kt === 'hitori' : k === 'heya' ? r.k === 'lux' || r.kt === 'ryori' || (r.k === 'old' && r.q > 62) : k === 'barrier' ? r.k === 'big' || r.o < .08 : k === 'toji' ? r.k === 'min' || r.o < .16 : k === 'gai' ? r.k === 'gai' || r.k === 'lux' || r.k === 'biz' || r.o < .3 : k === 'higa' ? r.k === 'big' || r.k === 'chain' || r.o < .25 : k === 'ryokan' || k === 'onsen' || k === 'osusume' ? r.k !== 'biz' && r.k !== 'minp' && r.k !== 'gai' : 1;
const aiCut = A => Math.max(A[3] ? (A[2].s + A[3].s) / 2 : A.length > 2 ? A[2].s - 6 : 18, 24);
export function aiP(A, s) { const B = A.map(x => x.me ? { me: 1, s } : x).sort((a, b) => b.s - a.s); return clamp(sig((s - aiCut(B)) / 5.5), .01, .95); }
export function rankings(S, k, me) {
  const V = open(S).filter(r => offers(r, k)), fo = r => r.foc.includes(k), nr = d => 5 * Math.exp(-d / 700), nv = S.cfg.nv, N0 = { pt: {}, seo: 0, ai: 0 };
  const M = [], G = [], A = [];
  for (const r of V) { const w = rateW(r.rn, r.ra), N = nv ? nameOf(r.n, S.mk) : N0; M.push({ r, s: mapPt(r.map, r.rn, r.ra, nr(r.d), fo(r)) + (N.pt[k] || 0), w }); if (r.seo > 4) G.push({ r, s: seoPt(r.seo, r.rn, 50, fo(r), 0) + N.seo, w }); A.push({ r, s: aiPt(r.ai, r.rn, r.ra, 50, fo(r), 0, 5 * Math.min(1.6, r.ox)) + N.ai, w }); }
  const w = rateW(S.rev.n, S.rev.avg); M.push({ me: 1, s: me.map, w: w * me.xm }); if (me.seo != null) G.push({ me: 1, s: me.seo, w: w * me.xs }); A.push({ me: 1, s: me.ai, w: w * me.xa });
  PORTAL.forEach(([n, s], i) => G.push({ por: n, s: s * (.76 + .2 * D.WORDS[k].por) - i, w: .8 }));
  const by = (a, b) => b.s - a.s || (a.me ? 1 : -1); M.sort(by); G.sort(by); A.sort(by);
  M.forEach((x, i) => x.c = (CTR_M[i] || .008) * x.w); G.forEach((x, i) => x.c = (CTR_S[i] || .002) * x.w);
  const cut = aiCut(A); A.forEach((x, i) => { x.p = clamp(sig((x.s - cut) / 5.5), .01, .95); x.c = x.p * x.w * (i ? 1 : 1.15); });
  return { M, G, A };
}
/* まわりの平均の宿を1として、わたしの宿がどれだけ見られるか */
export function facOf(S, L, oth) { const me = L.find(x => x.me); if (!me) return 0; const R = L.filter(x => x.r), n = Math.min(14, Math.max(3, R.length + 1 + oth)), s = me.c + R.reduce((a, x) => a + x.c, 0) + Math.min(10, oth) * .3 * (R.length ? R.reduce((a, x) => a + x.c, 0) / R.length : me.c); return Math.min(5, me.c * n / Math.max(1e-6, s)); }

/* 予約サイトの一覧での強さ（1＝まわりの平均） */
export function listMe(S) {
  const { pol, rev, inn, lv } = S, V = open(S), w0 = rateW(rev.n, rev.avg), ph = .8 + .07 * inn.lv + .16 * clamp(lv.hp / 70) + (S.flags.photo > S.m ? .08 : 0), avg = V.length ? V.reduce((a, r) => a + r.ox * rateW(r.rn, r.ra) * (.8 + .004 * (r.q - 50)), 0) / V.length : .72, me = w0 * ph, k = clamp(me / Math.max(.2, avg), .1, 2.4) ** 1.25;
  return { ota: D.OTA[pol.ota].w * D.BOOST[pol.boost].w * k, kai: D.KAI[pol.kai].w * k * (.5 + .6 * clamp(lv.eng / 100)), dai: D.DAI[pol.dai].w * (.7 + .8 * lv.ryoko / 100) * (.72 + .5 * clamp((rev.avg - 3.4) / 1)), k };
}
/* 予約サイトの一覧で、上から何番目に出るか（見せるための計算） */
/* 予約サイトの中の、まわりの宿のならび順（スマホの画面と、3Dの札で、同じ物を使う） */
export const portalList = S => { const pw = r => r.ox * rateW(r.rn, r.ra); return open(S).filter(r => r.k !== 'min' || r.ox > .8).sort((a, b) => pw(b) - pw(a)); };
export function otaRank(S) { if (!S.pol.ota) return null; const A = listMe(S), me = A.ota, V = open(S).filter(r => r.k !== 'min' || r.ox > .8), n = V.length + 1 + Math.round(S.mk.oth * .6), at = V.filter(r => r.ox * rateW(r.rn, r.ra) * 1.35 > me).length; return { r: 1 + Math.round(at + (n - V.length - 1) * clamp(.5 - .5 * Math.log2(Math.max(.1, me)), 0, 1)), n }; }

/* まわりの宿の1か月 */
export function stepRivals(S, occ, news) {
  const m = S.m, r2 = (...k) => rnd(S.seed, m, 'rs', ...k), t = m / 12, top = S.last?.W?.filter(w => w.map <= 3).length || 0, hot = 1 + .12 * top;
  for (const r of S.rv) {
    if (r.st === 'new') { if (m >= r.op) { r.st = 'open'; news.push(['open', r.id, r.ex ? `${r.n}が、開きました。あなたの宿にいた板長の宿です。` : r.buy ? `灯りの消えていた「${r.buy}」に、灯りがつきました。${r.n}として、開きます。` : `${r.n}が、開きました。`]); } continue; }
    if (r.st !== 'open') continue; const K = D.RIVAL[r.k], q = (...k) => r2(r.id, ...k);
    r.seo = Math.max(0, r.seo - .22); r.map = Math.max(0, r.map - .18); r.ai = Math.max(0, r.ai - .18 + .16 * Math.min(1, t / 3)); r.ox = Math.max(.6, r.ox - .006 + (K.rich ? .008 : .0055));
    const oc = clamp(occ * (.55 + .5 * r.ox * rateW(r.rn, r.ra) / .72) * (r.pr < .7 ? 1.25 : 1) * (.9 + .2 * q('oc')), .04, .98); r.oc += (oc - r.oc) * .3; if (r.base == null) r.base = r.oc * (.86 + .1 * r.o);
    r.rn += r.rm * r.oc * 30 * .012 * (.6 + .8 * q('rv')); r.ra = clamp(r.ra + (3.4 + (r.q - 50) / 27 - r.ra) * .01, 2.4, 4.9);
    if (r.mv) { const M = D.MOVES[r.mv.k], g = M.g * (K.rich ? 1.25 : 1) * (.8 + .5 * r.o); if (r.mv.k === 'seo') r.seo += g * Math.max(0, 1 - r.seo / 96); if (r.mv.k === 'map') { r.map += g * Math.max(0, 1 - r.map / 95); r.rn += 4 + 10 * r.o; r.ra = clamp(r.ra + .01, 0, 4.8); } if (r.mv.k === 'ai') r.ai += g * Math.max(0, 1 - r.ai / 94); if (r.mv.k === 'boost') r.ox = Math.min(2.1, r.ox + g * .5); if (r.mv.k === 'sns') { r.ai += .7; r.map += .4; } if (m >= r.mv.to) r.mv = null; }
    else if (q('mv') < .03 * K.act * hot * (r.hp > 35 ? 1 : .5) * (r.age > 68 ? .4 : 1)) move(S, r, q, news);
    // ふところ具合。物の値段が上がるほど、同じ客の数ではくるしくなる
    const z = r.oc / Math.max(.05, r.base * (1 + .012 * t)) - 1; r.hp = clamp(r.hp + clamp(z * 7, -3, 1.5) - (r.k === 'old' || r.k === 'min' ? .12 : .02) + (S.flags.kyubo > m ? .8 : 0), 0, 100); if (m % 12 === 11) r.age++;
    if (r.age >= 72 && q('age') < .003 + (r.age - 72) * .0017) { shut(S, r, 'age', news); continue; } if (r.hp <= 0) shut(S, r, 'cash', news);
  }
  // 新しい宿：つぶれた大きな宿を、チェーンが買う／空き家が民泊になる
  const n = open(S).length + S.rv.filter(r => r.st === 'new').length, p = clamp(.006 + .014 * S.mk.fame + .02 * S.mk.gai, .003, .03) * (n < S.mk.nR ? 1.7 : 1);
  if (m > 5 && n < 16 && r2('newp') < p) { const D0 = S.rv.find(r => r.st === 'closed' && r.rm >= 60 && !r.re && m - r.cl > 14), r = make(S, 'n' + m, D0 ? 'chain' : null, {}, 1); r.st = 'new'; r.op = m + (D0 ? 6 : r.rm > 30 ? 9 : 3); r.hp = 82; if (D0) { D0.re = 1; r.buy = D0.n; r.rm = D0.rm; r.d = D0.d; r.ang = D0.ang; D0.st = 'gone'; } S.rv.push(r); news.push(['build', r.id, D0 ? `閉まっていた「${D0.n}」を、大きな会社が買いました。1年じゅう同じ値段の宿になるそうです。` : `${r.d}m先で、「${r.n}」の工事が始まりました。${r.op - m}か月後に開くそうです。`]); }
}
function move(S, r, q, news) {
  const t = S.m / 12, mo = month(S.m), W = Object.entries(D.MOVES).filter(([k]) => !(k === 'renew' && (r.hp < 60 || r.rnw > S.m - 60)) && !(k === 'boost' && r.ox > 1.9)).map(([k, v]) => [k, v.w * (k === 'ai' ? .4 + .5 * t : k === 'sale' && (r.hp < 45 || mo === 1 || mo === 6) ? 2.4 : k === 'renew' && D.RIVAL[r.k].rich ? 1.6 : k === 'seo' && r.seo > 70 ? .3 : 1)]);
  let x = q('mk') * W.reduce((a, b) => a + b[1], 0), k = 'map'; for (const [a, w] of W) if ((x -= w) <= 0) { k = a; break; }
  const M = D.MOVES[k]; r.mv = { k, to: S.m + Math.round(lerp(M.len, q('ml'))), at: S.m }; if (k === 'sale') r.sale = r.mv.to; if (k === 'renew') { r.rnw = S.m; r.q = Math.min(95, r.q + 12); r.pr *= 1.18; r.ox += .12; } if (k === 'wage') r.wage = S.m + 8; r.seen = 1;
  news.push([k, r.id, pick(M.t, q('mt')).replace('{n}', r.n)]);
}
export function shut(S, r, why, news) { r.st = 'closed'; r.cl = S.m; r.why = why; r.mv = null; news.push(['close', r.id, why === 'age' ? `${r.n}が、今月でのれんをおろします。主人は${r.age}歳でした。` : `${r.n}の玄関に、「しばらく休みます」の紙が貼られました。夜になっても、灯りがつきません。`]); }
/* 宿の具合（ちょうちんの明るさ） */
export const HAN = [['明るい', 'g0'], ['ふつう', 'g1'], ['うすぐらい', 'g2'], ['消えそう', 'g3'], ['あと少し', 'g4'], ['灯りが消えた', 'no']];
export const hanOf = r => r.st === 'closed' ? 5 : r.hp > 72 ? 0 : r.hp > 50 ? 1 : r.hp > 30 ? 2 : r.hp > 12 ? 3 : 4;
