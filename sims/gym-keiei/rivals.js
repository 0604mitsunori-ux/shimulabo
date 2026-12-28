// まわりのジム。1軒ずつが、会費・地図・検索・AI・口コミ・会員の数を持ち、毎月動く。つぶれた店は、テープのはられたガラス戸になって残る。
import * as D from './data.js';
import { rnd, clamp, sig, month, infl, R100, R10 } from './engine.js';
import { nameOf } from './namae.js';
const lerp = (a, r) => a[0] + (a[1] - a[0]) * r, pick = (a, r) => a[Math.min(a.length - 1, Math.floor(r * a.length))];

export function genRivals(S) {
  const L = [], used = {}, n = S.mk.nR, r = (...k) => rnd(S.seed, 'gen', ...k), hall = n && S.mk.hall > 0 && r('ct') < .8 ? 1 : 0;
  for (let i = 0; i < n; i++) L.push(make(S, 'r' + i, hall && i === 0 ? 'city' : null, used)); L.sort((a, b) => a.d - b.d);
  // 安いチェーンが、近くに来る月（どの街にも、いつか来る。来るのがおそい街もある）
  S.kuro = { m: 11 + Math.round(20 * r('ku') + 22 * (1 - S.mk.u) * r('ku2')), k: S.mk.u > .3 || r('ku3') < .4 ? 'conv' : 'h24', d: 180 + Math.round(52 * r('kd')) * 10 }; return L;
}
/* その街らしい顔ぶれ：街の大きさ・子どもの多さ・新しくできるのは、安い店とピラティスが多い */
function kindOf(S, r, fresh) {
  const { mk } = S, u = mk.u, kd = mk.kid / Math.max(300, mk.pop) / .112, W = Object.entries(D.RIVAL).map(([k, v]) => [k, v.w * (k === 'h24' ? (fresh ? 1.5 : 1) * (.55 + .8 * u) : k === 'conv' ? (fresh ? 1.6 : .9) * (.25 + 1.4 * u) : k === 'big' ? (fresh ? .2 : 1) * (.5 + .7 * u) : k === 'pers' ? (fresh ? 1.5 : 1) * (.25 + 1.5 * u) : k === 'pila' ? (fresh ? 2.6 : 1) * (.25 + 1.4 * u) : k === 'onna' ? (fresh ? .5 : 1) * (1.5 - .7 * u) : k === 'kids' ? kd : 1)]);
  let t = r * W.reduce((a, b) => a + b[1], 0); for (const [k, w] of W) if ((t -= w) <= 0) return k; return 'h24';
}
const fill = (S, t, r, j) => t.replace('{b}', pick(D.RB, r('nb', j))).replace('{c}', pick(D.RC, r('nc', j))).replace('{l}', pick(D.RL2, r('nl', j))).replace('{p}', pick(D.RP, r('np', j))).replace('{t}', S.mk.short);
export function make(S, id, kind, used = {}, fresh = 0) {
  const r = (...k) => rnd(S.seed, 'riv', id, ...k), k = kind || kindOf(S, r('k'), fresh), K = D.RIVAL[k], has = n => used[n] || S.rv?.some(x => x.n === n); let n = '', j = 0;
  do n = fill(S, pick(D.RNAME[k], r('nf', j)), r, j); while (has(n) && ++j < 24); if (has(n)) n += ' 2号店'; used[n] = 1; const ch = k === 'conv' || k === 'h24' || k === 'city' || k === 'onna';
  return { id, k, n, d: Math.round((70 + 2100 * r('d') ** 1.15) * (1.45 - .6 * S.mk.u) / 10) * 10, ang: r('a') * 6.283, age: Math.round(lerp([28, 58], r('ag'))), mem: Math.round(lerp(K.mem, r('c') ** 1.4) * clamp(.55 + .6 * S.mk.kT, .5, 1.2) * (fresh ? .3 : 1)), mb: 0, q: lerp(K.q, r('q')) * (fresh ? 1.05 : 1), fee: R10(R100(K.fee * (ch ? 1 : S.mk.kc) * (.95 + .1 * r('pr')) * infl(S.m || 0, D.PUP)) - (k === 'conv' ? 0 : 0)),
    seo: lerp(K.seo, r('s')) * (fresh ? (K.rich ? .85 : .5) : 1), map: lerp(K.map, r('m')) * (fresh ? .8 : 1), ai: lerp(K.ai, r('ai')) * (fresh ? (K.rich ? .85 : .5) : 1), rn: lerp(K.rev, r('rn') ** 1.6) * (fresh ? .06 : 1), ra: lerp(K.av, r('ra')), foc: Object.keys(D.WORDS).filter((w, i) => r('fo', i) < (K.rich ? .5 : .22)), hp: K.rich ? 86 : 34 + 54 * r('hp'), mv: null, st: 'open', face: Math.floor(r('fc') * 8), o: r('o') };
}
export const open = S => S.rv.filter(r => r.st === 'open');

/* 地図・検索・AIの点くらべ。ねらう言葉ごとに、自分とまわりの店を1列にならべる */
const CTR_M = [.27, .18, .13, .075, .055, .043, .035, .029, .024, .02, .017, .015, .013, .012, .011, .01], CTR_S = [.203, .072, .038, .02, .018, .016, .01, .008, .006, .005, .003, .003, .002, .002, .002, .002, .001, .001, .001, .001, .001];
export const PORTAL = [['まとめ記事｜おすすめのジム20選', 90], ['ジムさがしのサイト｜この街のジム', 86], ['まとめ記事｜安い順にくらべた', 74], ['大きなチェーンの、店さがし', 66], ['口コミサイト｜行ってみた', 56]];
export const starW = a => .36 + .56 * sig((a - 3.95) / .17) + .24 * clamp((a - 4.1) / .7) - .2 * clamp((3.5 - a) / 1.4);
export const rateW = (n, a) => starW(a) * (.7 + .3 * Math.min(1, n / 80));
export const mapPt = (lv, n, a, near, foc, pen = 0) => .4 * lv + 9.5 * Math.log10(1 + n) + 15 * (a - 3.6) * Math.min(1, n / 25) + near + (foc ? 7 : 0) - pen;
export const seoPt = (lv, n, hp, foc, fame) => .62 * lv + .16 * hp + 2.4 * Math.log10(1 + n) + (foc ? 7 : 0) + fame;
export const aiPt = (lv, n, a, hp, foc, fame, por) => .42 * lv + .1 * hp + 7.4 * Math.log10(1 + n) + 11 * (a - 3.6) * Math.min(1, n / 40) + (foc ? 8 : 0) + fame + por;
const offers = (r, k) => k === 'h24' ? r.k === 'h24' || r.k === 'conv' : k === 'hatsu' ? r.k === 'conv' || r.k === 'pers' || r.k === 'onna' || (r.k !== 'kids' && r.o < .35) : k === 'josei' ? r.k === 'onna' || r.k === 'pila' || (r.k === 'pers' && r.o < .5) : k === 'pers' ? r.k === 'pers' || r.k === 'ex' || (r.k === 'big' && r.o < .5) : k === 'pila' ? r.k === 'pila' || (r.k === 'big' && r.o < .6) : k === 'senior' ? r.k === 'onna' || r.k === 'big' || r.k === 'city' : k === 'kids' ? r.k === 'kids' || r.k === 'big' : k === 'omo' ? r.k === 'h24' || r.k === 'ex' || (r.k === 'pers' && r.o < .3) : k === 'yasui' ? r.k === 'conv' || r.k === 'city' || r.k === 'h24' : r.k !== 'kids' && (r.k !== 'pila' || k === 'near');
const aiCut = A => Math.max(A[3] ? (A[2].s + A[3].s) / 2 : A.length > 2 ? A[2].s - 6 : 18, 24);
export function aiP(A, s) { const B = A.map(x => x.me ? { me: 1, s } : x).sort((a, b) => b.s - a.s); return clamp(sig((s - aiCut(B)) / 5.5), .01, .95); }
export function rankings(S, k, me) {
  const V = open(S).filter(r => offers(r, k)), fo = r => r.foc.includes(k), nr = d => (k === 'near' ? 11 : 6) * Math.exp(-d / 700), nv = S.cfg.nv, N0 = { pt: {}, seo: 0, ai: 0 };
  const M = [], G = [], A = [];
  for (const r of V) { const w = rateW(r.rn, r.ra), N = nv ? nameOf(r.n, S.mk) : N0; M.push({ r, s: mapPt(r.map, r.rn, r.ra, nr(r.d), fo(r)) + (N.pt[k] || 0) * .6, w }); if (r.seo > 4) G.push({ r, s: seoPt(r.seo, r.rn, 50, fo(r), 0) + N.seo, w }); A.push({ r, s: aiPt(r.ai, r.rn, r.ra, 50, fo(r), 0, 4) + N.ai, w }); }
  const w = rateW(S.rev.n, S.rev.avg); M.push({ me: 1, s: me.map + (k === 'near' ? 4 : 0), w: w * me.xm }); if (me.seo != null) G.push({ me: 1, s: me.seo, w: w * me.xs }); A.push({ me: 1, s: me.ai, w: w * me.xa });
  PORTAL.forEach(([n, s], i) => G.push({ por: n, s: s * (.72 + .22 * D.WORDS[k].por) - i, w: .8 }));
  const by = (a, b) => b.s - a.s || (a.me ? 1 : -1); M.sort(by); G.sort(by); A.sort(by);
  M.forEach((x, i) => x.c = (CTR_M[i] || .008) * x.w); G.forEach((x, i) => x.c = (CTR_S[i] || .002) * x.w);
  const cut = aiCut(A); A.forEach((x, i) => { x.p = clamp(sig((x.s - cut) / 5.5), .01, .95); x.c = x.p * x.w * (i ? 1 : 1.15); });
  return { M, G, A };
}

/* まわりの店の1か月 */
export function stepRivals(S, news) {
  const m = S.m, r2 = (...k) => rnd(S.seed, m, 'rs', ...k), t = m / 12, top = S.last?.W?.filter(w => w.map <= 3).length || 0, hot = 1 + .1 * top, u = S.mk.u, cr = open(S).length / Math.max(1, S.mk.nR);
  for (const r of S.rv) {
    if (r.st === 'new') { if (m >= r.op) { r.st = 'open'; news.push(['open', r.id, r.ex ? `${r.n}が、開きました。あなたの店にいた先生の店です。` : r.k === 'conv' ? `${r.d}m先に、${r.n}が開きました。会費は、月${r.fee.toLocaleString('ja-JP')}円です。` : `${r.n}が、開きました。`]); } continue; }
    if (r.st !== 'open') continue; const K = D.RIVAL[r.k], q = (...k) => r2(r.id, ...k), y = r.op != null ? m - r.op : 99;
    r.seo = Math.max(0, r.seo - .22); r.map = Math.max(0, r.map - .18); r.ai = Math.max(0, r.ai - .18 + .16 * Math.min(1, t / 3));
    // 会員の数：開いて1年でふえて、2年めからへる店が多い
    const mk = lerp(K.mem, r.o) * clamp(.55 + .6 * S.mk.kT, .5, 1.2), wv = r.op == null ? 1 : y < 14 ? 1.12 : y < 30 ? .92 : .8 + .3 * r.o, to = mk * wv * (.7 + .5 * rateW(r.rn, r.ra) / .72) * Math.pow(cr, -.35); r.mem += (to - r.mem) * (y < 14 ? .16 : .06) + (q('mm') - .5) * r.mem * .03; if (!r.mb && y > 8) r.mb = r.mem;
    r.rn += r.mem * .0045 * (.6 + .8 * q('rv')); r.ra = clamp(r.ra + (3.45 + (r.q - 50) / 25 - r.ra) * .012, 2.3, 4.95);
    if (m % 12 === 11) { r.age++; if (r.k !== 'city' && q('fu') < .55) r.fee = R10(r.fee * (1 + D.PUP * 1.6 * (.6 + .8 * q('fv')))); }
    if (r.mv) { const M = D.MOVES[r.mv.k], g = M.g * (K.rich ? 1.25 : 1) * (.8 + .5 * r.o); if (r.mv.k === 'seo') r.seo += g * Math.max(0, 1 - r.seo / 96); if (r.mv.k === 'map') { r.map += g * Math.max(0, 1 - r.map / 95); r.rn += 4 + 10 * r.o; r.ra = clamp(r.ra + .01, 0, 4.9); } if (r.mv.k === 'ai') r.ai += g * Math.max(0, 1 - r.ai / 94); if (r.mv.k === 'sns') { r.ai += .7; r.map += .4; } if (r.mv.k === 'sale') r.mem *= 1.012; if (m >= r.mv.to) r.mv = null; }
    else if (q('mv') < .032 * K.act * hot * (r.hp > 35 ? 1 : .5)) move(S, r, q, news);
    // ふところ具合。会員がへると、家賃と電気代に負けていく
    const z = r.mb ? r.mem / Math.max(5, r.mb * (1 + .01 * t)) - 1 : 0; if (r.k !== 'city') r.hp = clamp(r.hp + clamp(z * 9, -3.2, 1.6) - (K.rich ? .06 : .2) - (r.k === 'conv' && y < 99 ? .55 : 0) - (r.k === 'pila' && y < 99 ? .35 : 0), 0, 100); else r.hp = Math.max(40, r.hp - .02); if (r.hp <= 0) shut(S, r, r.k === 'conv' || r.k === 'h24' ? 'tettai' : 'cash', news);
  }
  // 近くに、安いチェーンが来る（開く5か月前に、工事の幕がかかる）
  const add = (id, k, d, w) => { const r = make(S, id, k, {}, 1); r.st = 'new'; r.op = m + w; r.hp = 80; if (d) r.d = d; S.rv.push(r); return r; };
  if (S.kuro && m === S.kuro.m) { const r = add('ku', S.kuro.k, S.kuro.d, 5), R = D.RIVAL[r.k]; r.kuro = 1; news.push(['build', r.id, `${r.d}m先の空き店舗に、工事の幕がかかりました。「${r.n}　5か月後に開店　月${r.fee.toLocaleString('ja-JP')}円」。`]); S.flags.kuro = r.id; }
  const n = open(S).length + S.rv.filter(r => r.st === 'new').length, p = clamp(.006 + .026 * u, .004, .032) * (n < S.mk.nR ? 1.5 : 1) * (1 - .035 * Math.min(8, t));
  if (m > 5 && n < 17 && r2('newp') < p) { const r = add('n' + m, null, 0, 3 + Math.round(3 * r2('nw'))); news.push(['build', r.id, `${r.d}m先で、「${r.n}」の工事が始まりました。${r.op - m}か月後に開くそうです。`]); }
}
function move(S, r, q, news) {
  const t = S.m / 12, mo = month(S.m), W = Object.entries(D.MOVES).filter(([k]) => !(k === 'renew' && (r.hp < 60 || r.rnw > S.m - 60)) && !(k === 'wage' && (r.k === 'conv' || r.k === 'city'))).map(([k, v]) => [k, v.w * (k === 'ai' ? .4 + .5 * t : k === 'sale' && (r.hp < 45 || mo === 1 || mo === 4) ? 2.2 : k === 'renew' && D.RIVAL[r.k].rich ? 1.6 : k === 'seo' && r.seo > 70 ? .3 : 1)]);
  let x = q('mk') * W.reduce((a, b) => a + b[1], 0), k = 'map'; for (const [a, w] of W) if ((x -= w) <= 0) { k = a; break; }
  const M = D.MOVES[k]; r.mv = { k, to: S.m + Math.round(lerp(M.len, q('ml'))), at: S.m }; if (k === 'sale') r.sale = r.mv.to; if (k === 'renew') { r.rnw = S.m; r.q = Math.min(95, r.q + 10); r.fee = R10(r.fee * 1.08); } if (k === 'wage') r.wage = S.m + 8; r.seen = 1;
  news.push([k, r.id, pick(M.t, q('mt')).replace('{n}', r.n)]);
}
export function shut(S, r, why, news) { r.st = 'closed'; r.cl = S.m; r.why = why; r.mv = null; news.push(['close', r.id, why === 'tettai' ? `${r.n}が、今月で閉まりました。ガラス戸に「閉店のお知らせ」の紙が1枚。会員は、${Math.round(r.mem / 10) * 10}人くらい、いたそうです。` : `${r.n}の電気が、つかなくなりました。ドアのガラスに、手書きの紙がはってあります。`]); S.flags.nokori = { m: S.m, id: r.id, n: Math.round(r.mem), d: r.d }; }
/* 店の具合（窓の明るさ） */
export const HAN = [['にぎやか', 'g0'], ['ふつう', 'g1'], ['すいてきた', 'g2'], ['電気が、半分', 'g3'], ['あと少し', 'g4'], ['閉まった', 'no']];
export const hanOf = r => r.st === 'closed' ? 5 : r.hp > 72 ? 0 : r.hp > 50 ? 1 : r.hp > 30 ? 2 : r.hp > 12 ? 3 : 4;
