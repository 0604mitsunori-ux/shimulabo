// 予約の計算：1か月の夜を1つずつ見る。お客さんは「どこで見つけて、どの道で予約するか」。3か月先までの宿帳を、本当に持つ。
import * as D from './data.js';
import { clamp, sig, month, year, rni, infl, mget, wordTable, isTr, aiShare, capOf, quality, qual, fairP, can, supK, FEE0, PUP } from './engine.js';
import { starW, listMe } from './rivals.js';

/* ── カレンダー：本物の曜日と祝日 ── */
const dow = (y, m, d) => new Date(Date.UTC(y, m - 1, d)).getUTCDay(), nMon = (y, m, n) => { const f = dow(y, m, 1); return 1 + (8 - f) % 7 + (n - 1) * 7; };
const HC = {};
export function holidays(y) {
  if (HC[y]) return HC[y]; const k = y - 1980, sp = Math.floor(20.8431 + .242194 * k - Math.floor(k / 4)), au = Math.floor(23.2488 + .242194 * k - Math.floor(k / 4));
  const L = [[1, 1], [1, nMon(y, 1, 2)], [2, 11], [2, 23], [3, sp], [4, 29], [5, 3], [5, 4], [5, 5], [7, nMon(y, 7, 3)], [8, 11], [9, nMon(y, 9, 3)], [9, au], [10, nMon(y, 10, 2)], [11, 3], [11, 23]], H = new Set(L.map(([a, b]) => a * 100 + b));
  if (au - nMon(y, 9, 3) === 2) H.add(900 + au - 1);                                  // 祝日にはさまれた日
  for (const [a, b] of L) if (dow(y, a, b) === 0) { let d = b + 1; while (H.has(a * 100 + d)) d++; H.add(a * 100 + d); }
  return HC[y] = H;
}
const DIM = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
export const daysOf = (y, mo) => mo === 2 && (y % 4 === 0 && y % 100 !== 0 || y % 400 === 0) ? 29 : DIM[mo - 1];
const peak = (mo, d) => (mo === 12 && d >= 30) || (mo === 1 && d <= 2) || (mo === 5 && d >= 2 && d <= 4) || (mo === 8 && d >= 11 && d <= 15);
const NC = {};
/* その月の夜。t：0 平日／1 休みの前の日／2 年末年始・連休・お盆　w：曜日 */
export function nightsOf(m) {
  if (NC[m]) return NC[m]; const y = year(m), mo = month(m), n = daysOf(y, mo), L = [];
  for (let d = 1; d <= n; d++) { const w = dow(y, mo, d), H = holidays(y), nx = d < n ? [mo, d + 1, y] : mo === 12 ? [1, 1, y + 1] : [mo + 1, 1, y], hol = holidays(nx[2]).has(nx[0] * 100 + nx[1]); L.push({ d, w, t: peak(mo, d) ? 2 : w === 6 || hol ? 1 : 0, h: H.has(mo * 100 + d) ? 1 : 0 }); }
  return NC[m] = L;
}
/* 休館日。8月と、大きな連休の週は開ける */
const SHUT = [[], [3], [2, 3], [2, 3, 4]];
export const ysOn = (S, m, n) => !!S.flags.ys && S.flags.ys.m === m && n.d >= S.flags.ys.a && n.d <= S.flags.ys.b;   // 工事や故障で、宿ぜんぶを閉める日
export const wkOff = (S, m, n) => n.t === 0 && month(m) !== 8 && !(month(m) === 1 && n.d < 5) && SHUT[S.pol.close].includes(n.w);   // 毎週の休館日
export const kyuOn = (S, m, n) => S.flags.kyuA === m && n.t === 0 && n.d >= 8 && n.d <= 14;   // あなたの休み（平日の5日間、宿を閉める）
export const isShut = (S, m, n) => ysOn(S, m, n) || wkOff(S, m, n) || kyuOn(S, m, n);

/* ── お客さん ── */
export const CH = ['ota', 'kai', 'dai', 'tel', 'hp', 'joren'], SG = ['fufu', 'kazoku', 'nen', 'hitori', 'gai', 'dan'], SRC = ['list', 'kaigai', 'agent', 'map', 'seo', 'ai', 'sns', 'ad', 'word'];
/* この街に来る人の割り合い（海外の人は、都道府県の統計から） */
export function mixOf(mk, m) { const g = clamp(mk.gai * Math.pow(1.035, m / 12), .01, .62), o = {}; let s = 0; for (const k of SG) if (k !== 'gai') s += D.SEG[k].sh * (mk.L.mix?.[k] || 1); for (const k of SG) o[k] = k === 'gai' ? g : D.SEG[k].sh * (mk.L.mix?.[k] || 1) / s * (1 - g); return o; }
/* その月・その種類の夜に、この街の宿の部屋がどれだけほしがられるか（1＝全部の部屋）。都道府県の旅館の稼働率（12か月）に合わせる */
const LAT = 1.8;
export function townOcc(S, m) {
  const { mk } = S, mo = month(m), mx = mixOf(mk, m), N = nightsOf(m), P = [0, 1, 2].map(t => SG.reduce((a, k) => a + mx[k] * D.SEG[k].sea[mo - 1] * D.SEG[k].day[t], 0)), av = N.reduce((a, n) => a + P[n.t], 0) / N.length, k = mk.kado[mo - 1] / 100 * LAT * mk.cf / av * Math.pow(1 + mk.tr, m / 12);
  return { P: P.map(x => x * k), k, mx };
}
/* どこで見つけるか。AIは毎年ふえる。予約サイトの中でさがす人も、少しずつふえる */
export function srcOf(k, m) {
  const s = Object.fromEntries(SRC.map(x => [x, D.SEG[k].src[x] || 0])), a = aiShare(m) * D.SEG[k].ai, cut = Math.min(.8, a), t = m / 12; for (const x in s) s[x] *= x === 'list' ? 1 + .012 * t : x === 'agent' ? Math.pow(.95, t) : x === 'word' ? Math.pow(.985, t) : 1;
  const sum = SRC.reduce((q, x) => q + (s[x] || 0), 0) || 1; for (const x in s) s[x] = s[x] / sum * (1 - cut * (x === 'word' || x === 'agent' ? .5 : 1)); s.ai = Math.max(0, 1 - SRC.reduce((q, x) => q + (x === 'ai' ? 0 : s[x] || 0), 0)); return s;
}

/* ── 自分のホームページの力 ──
   公式ページを見に来た人が、そのまま予約してくれる割合。ページの出来・予約のしやすさ・公式のほうがお得か、で決まる */
export function hpConv(S) {
  const { lv, pol } = S, h = lv.hp / 100, eng = can(S, 'engine') ? 1 : .34, adv = clamp(.5 + 4.6 * (D.BEST[pol.best].v - .035) + (S.flags.ptn > S.m ? -.1 : 0), .16, 1);
  return clamp(Math.pow(h, .8) * eng * adv * 1.05 * (pol.mae ? .95 : 1), 0, .92);
}
const BILL = .42;                                                                     // 予約サイトで見つけたあと、宿のホームページも見る人の割合（設定）
/* 予約サイトの手数料の割合（基本＋ポイント＋上のほうに出すお金） */
export const otaFee = S => S.pol.ota ? D.OTA[S.pol.ota].fee + D.BOOST[S.pol.boost].fee + (S.flags.feeup || 0) : 0, kaiFee = S => D.KAI[S.pol.kai].fee, daiFee = S => D.DAI[S.pol.dai].fee;
export const feeOf = (S, k) => k === 'ota' ? otaFee(S) : k === 'kai' ? kaiFee(S) : k === 'dai' ? daiFee(S) : k === 'hp' ? D.HPFEE : k === 'joren' ? .012 : .016;

/* お客さん6種の、この宿の好かれ方 */
export function likes(S) {
  const { pol, inn, mk } = S, K = pol.kata ? D.KATA[pol.kata] : null, k = clamp(S.kt / 100), Q = quality(S), g = {};
  for (const s of SG) {
    let x = 1; if (K?.seg?.[s]) x *= 1 + (K.seg[s] - 1) * (.2 + .8 * k); if (inn.gear.kashi && (s === 'kazoku' || s === 'fufu' || s === 'gai')) x *= 1.14; if (inn.rot && (s === 'fufu' || s === 'gai')) x *= 1 + .5 * inn.rot / inn.rooms;
    if (inn.gear.barrier && s === 'nen') x *= 1.22; if (inn.gear.bed && (s === 'nen' || s === 'gai')) x *= 1.12; if (inn.gear.shokuji && s === 'kazoku') x *= 1.06; if (s === 'gai') x *= .62 + .5 * clamp(S.lv.eng / 100); if (s === 'hitori') x *= pol.solo ? 1 : .18; if (s === 'dan') x *= D.SIZES[S.cfg.size].dan;
    const M = D.MEAL[pol.meal]; x *= M.seg?.[s] ?? 1; if (!mk.on && s !== 'gai' && s !== 'dan') x *= .92; if (mk.L.like?.[s]) x *= mk.L.like[s]; g[s] = x;
  }
  return { g, Q };
}
/* 値段のとおりやすさ。まわりの値段と、宿の良さから出した「納得の値段」とくらべる */
/* 高い宿に泊まれる人は、ふつうの宿に泊まれる人より少ない */
const DEEP = .55;
const TOWNP = [1, 1.24, 1.56];
export const priceAt = (S, t, m = S.m) => S.pol.fee * D.WEEK[S.pol.week].k[t] * D.MEAL[S.pol.meal].p;
export function priceG(S, s, t) { const f = fairP(S) * TOWNP[t], p = S.pol.fee * D.WEEK[S.pol.week].k[t] * D.MEAL[S.pol.meal].p / D.MEAL[S.pol.meal].val * D.OTA[S.pol.ota].cut0; return Math.pow(clamp(p / f, .35, 3), -D.SEG[s].el) * Math.pow(clamp(S.pol.fee * D.MEAL[S.pol.meal].p / D.MEAL[S.pol.meal].val / (FEE0 * S.mk.kp * S.mk.L.p * infl(S.m, PUP)), .6, 5), -DEEP); }

/* お客さん × 通り道 の表。1夜・部屋の数（季節と曜日はあと）。base＝その宿の大きさなら、ふつうに来る分 */
export const baseRooms = S => 20 * Math.pow(S.inn.rooms / 20, .74);
/* 広告：お金を入れた月だけ、お客さんがふえる。入れるほど、効きはにぶる。u＝効きがにぶりはじめる金額（15室の宿）、k＝いちばん多くてどれだけふえるか。
   1部屋あたりの広告費は、宿の代金の12〜13％（ホテル広告の説明書の例・検索の広告の報告）を土台にした設定 */
const AD = { ghotel: { u: 42000, k: .078, seg: { gai: 1.7 } }, search: { u: 46000, k: .072, seg: { gai: .5 } }, meta: { u: 44000, k: .07, seg: { fufu: 1.4, kazoku: 1.2, hitori: .9, nen: .4, gai: .4 } }, gptads: { u: 120000, k: .07, seg: { gai: 1.3 } } };
export function adPow(S, id, budget) { const p = S.pol.ms[id], A = AD[id], b = budget ?? (p?.mode ? p.budget : 0); if (!b || (D.MEAS[id].need && !can(S, D.MEAS[id].need))) return 0; const t = S.m / 12, u = A.u * (baseRooms(S) / 16.2) * infl(S.m, .02) * (id === 'gptads' ? Math.exp(-.17 * t) : 1); return A.k * (id === 'gptads' ? .4 + 5 * aiShare(S.m) : 1) * (.55 + .7 * qual(S, id)) * (1 - Math.exp(-b / u)); }
export function demand(S, W) {
  const { pol, lv, mk, rev } = S, m = S.m, L = likes(S), c = hpConv(S), A = listMe(S), B = baseRooms(S) * supK(S), M = {}, src = {}, ads = {}, AP = Object.keys(AD).map(k => [k, adPow(S, k)]).filter(a => a[1]), ota = pol.ota > 0, kai = pol.kai > 0, dai = pol.dai > 0, sat = S.last?.sat || 60; let lost = 0;
  const word = clamp((sat - 40) / 22, .15, 2) * (1 + .7 * S.fame) * (1 + .5 * lv.shokai / 100) * mget(S, 'word'), snsA = (S.fol / 900) * clamp(.2 + lv.sns / 55, .2, 1.6) * mget(S, 'sns'), dm = mget(S, 'dem');
  for (const s of SG) {
    const q = srcOf(s, m), o = { ota: 0, kai: 0, dai: 0, tel: 0, hp: 0, joren: 0 }, x = B * L.g[s] * dm * mget(S, s), put = (k, n) => { o[k] += n; }, see = {};
    /* 見つけたあと、どこで予約するか */
    const own = (n, tel = .22) => { const d = lv.hp > 3 ? .14 * clamp(lv.hp / 30) + .8 * c : 0, r = n * (1 - d); put('hp', n * d); if (s === 'gai') { put(kai ? 'kai' : ota ? 'ota' : 'tel', r * (kai || ota ? .62 : .1)); lost += r * .38; return; } if (ota) { put('ota', r * .6); put('tel', r * tel); lost += r * (.4 - tel); } else { put('tel', r * tel * 1.5); lost += r * (1 - tel * 1.5); } };
    if (ota) { const n = q.list * x * A.ota * mget(S, 'ota'), d = BILL * c; see.list = n; put('ota', n * (1 - d)); put('hp', n * d); }
    if (q.kaigai) { if (kai) { const n = q.kaigai * x * A.kai * mget(S, 'ota'), d = BILL * .8 * c * clamp(lv.eng / 60); see.kaigai = n; put('kai', n * (1 - d)); put('hp', n * d); } else if (ota) { const n = q.kaigai * x * A.ota * .12; see.kaigai = n; put('ota', n); } }
    if (dai && q.agent) { const n = q.agent * x * A.dai; see.agent = n; put('dai', n); }
    for (const k of ['map', 'seo', 'ai']) { const n = q[k] * x * (W.A[k][s] || 0); see[k] = n; own(n, k === 'map' ? .3 : .2); }
    if (q.sns) { const n = q.sns * x * snsA; see.sns = n; own(n, .12); }
    if (s !== 'dan') for (const [k, v] of AP) { const n = v * x * (AD[k].seg[s] ?? 1) * (k === 'ghotel' ? clamp(.35 + 1.3 * c, .35, 1.2) : 1); see.ad = (see.ad || 0) + n; ads[k] = (ads[k] || 0) + n; if (k === 'ghotel') put('hp', n); else own(n, .2); }
    if (S.kan > .02) put('tel', x * .012 * S.kan);
    { const n = q.word * x * word, d = lv.hp > 3 ? .5 * c : 0; see.word = n; put('hp', n * d); put('tel', n * (1 - d) * (ota ? .62 : .8)); if (ota) put('ota', n * (1 - d) * .3); }
    M[s] = o; src[s] = see;
  }
  return { M, src, ads, L, c, A, B, lost };
}
/* その月の夜の種類ごとの、1夜あたりの部屋・値段・人数 */
export function nightly(S, R, m, a, ex) {
  const T = townOcc(S, m), mo = month(m), fee = S.pol.fee * mget(S, 'price'), ml = D.MEAL[S.pol.meal].p, W = D.WEEK[S.pol.week].k, rot = S.inn.rot / S.inn.rooms, out = [], N = nightsOf(m);
  for (let t = 0; t < 3; t++) {
    const o = {}; for (const k of CH) o[k] = { n: 0, v: 0, p: 0 }; let ns = {};
    for (const s of SG) { const G = D.SEG[s], w = T.k * T.mx[s] * G.sea[mo - 1] * G.day[t] * priceG(S, s, t) * (ex?.sea?.[s] ?? 1), v1 = G.per * fee * W[t] * ml * G.pf * (1 + .4 * rot); if (s === 'dan') { ns.dan = w; continue; } for (const k of CH) { const n = R.M[s][k] * w; if (!n) continue; o[k].n += n; o[k].v += n * v1 * (k === 'hp' || k === 'joren' ? 1 - D.BEST[S.pol.best].v : k === 'ota' ? D.OTA[S.pol.ota].cut : 1); o[k].p += n * G.per; (o[k].s ||= {})[s] = (o[k].s[s] || 0) + n; } }
    // 常連さん（連絡先のある人は直接。ない人は、また予約サイトから）
    const rg = S.reg, sw = [.92, 1.25, 1.4][t] * [.75, .75, 1, 1.05, 1.05, .85, .9, 1.25, .9, 1.2, 1.3, 1.1][mo - 1] / 30.4, pr = Math.pow(clamp(S.pol.fee / fairP(S), .4, 2.5), -.8), rn = rg.c * rg.rv / 12 * sw * pr * mget(S, 'dem'), rx = rg.x * rg.rv * .8 / 12 * sw * pr * mget(S, 'dem'), v2 = 2.3 * fee * W[t] * ml * .97 * (1 + .4 * rot), add = (k, n, q) => { o[k].n += n; o[k].v += n * v2 * q; o[k].p += n * 2.3; (o[k].s ||= {}).rep = (o[k].s.rep || 0) + n; };
    add('joren', rn, 1 - D.BEST[S.pol.best].v); if (S.pol.ota) add('ota', rx, D.OTA[S.pol.ota].cut); else add('tel', rx * .5, 1);
    for (const k of CH) { const q = o[k]; q.av = q.n ? q.v / q.n : 0; q.pp = q.n ? q.p / q.n : 2.2; q.n *= D.LEAD[k][a]; } o.dan = ns.dan; out.push(o);
  }
  return out;
}

/* ── 宿帳：夜ごとの予約 ── n[夜][道]＝部屋、v[夜][道]＝円、p[夜]＝人 */
export const page = (S, m) => S.book[m] ||= { n: nightsOf(m).map(() => [0, 0, 0, 0, 0, 0]), v: nightsOf(m).map(() => [0, 0, 0, 0, 0, 0]), p: nightsOf(m).map(() => 0), g: 0 };
const sum6 = a => a[0] + a[1] + a[2] + a[3] + a[4] + a[5];
/* 予約の取り消し：frac の割合でへらす。日にち from〜to、道 chs */
export function cancel(S, m, frac, o = {}) {
  const B = S.book[m]; if (!B) return { n: 0, v: 0 }; let N = 0, V = 0; const chs = o.ch || CH;
  B.n.forEach((a, d) => { if (o.from && d + 1 < o.from || o.to && d + 1 > o.to) return; const b0 = sum6(a); chs.forEach(k => { const i = CH.indexOf(k), c = Math.min(a[i], Math.floor(a[i] * frac + rni(S.seed, S.m, m, d, i, 77))); if (c > 0) { const v = B.v[d][i] / a[i] * c; B.v[d][i] -= v; a[i] -= c; N += c; V += v; } }); if (b0) B.p[d] *= sum6(a) / b0; });
  return { n: N, v: V };
}
/* 1か月ぶんの予約の電話とメール。a＝何か月先の夜か（0〜3） */
export function fill(S, W, m0 = S.m, only) {
  const R = demand(S, W), res = { by: null, R, ref: 0, refV: 0 };
  for (let a = 0; a < 4; a++) {
    if (only != null && a !== only) continue; const m = m0 + a; if (m < 0) continue; const N = nightsOf(m), B = page(S, m), Q = nightly(S, R, m, a), by = CH.map(() => [0, 0, 0]), rm = S.inn.rooms - (S.inn.brk || 0), cap = [0, 1, 2].map(t => Math.min(rm, capOf(S, m, t)));
    /* 前から入っていた予約の取り消し（無料で取り消せる予約ほど多い） */
    if (a === 0) { const x = mget(S, 'canc') * (S.pol.mae ? .62 : 1); N.forEach((n, d) => CH.forEach((k, i) => { const q = B.n[d][i]; if (!q) return; const c = Math.min(q, Math.floor(q * D.CANC[k] * x + rni(S.seed, m, d, i, 5))); if (c) { const v = B.v[d][i] / q * c; B.v[d][i] -= v; B.p[d] *= 1 - c / Math.max(1, sum6(B.n[d])); B.n[d][i] -= c; res.cn = (res.cn || 0) + c; res.cv = (res.cv || 0) + v; } })); }
    /* 団体：まとまって来る */
    if (R.M.dan && S.inn.rooms >= 12) { const tot = CH.reduce((x, k) => x + R.M.dan[k], 0), lam = N.reduce((x, n) => x + Q[n.t].dan * tot, 0) * (D.LEAD.dai[a] || .2), g0 = Math.max(4, Math.round(S.inn.rooms * .26)); let k = Math.floor(lam / g0 + rni(S.seed, m0, a, 9, 1)); for (let j = 0; j < Math.min(6, k); j++) { const d = Math.floor(rni(S.seed, m0, a, 10 + j, 2) * N.length), n = N[d], t = n.t, g = Math.max(3, Math.round(g0 * (.6 + .9 * rni(S.seed, m0, a, 20 + j, 3)))); if (isShut(S, m, n) || t === 2) continue; if (cap[t] - sum6(B.n[d]) < g) continue; const i = R.M.dan.dai >= .4 * tot ? 2 : 3, v = g * D.SEG.dan.per * S.pol.fee * D.WEEK[S.pol.week].k[t] * D.MEAL[S.pol.meal].p * D.SEG.dan.pf; B.n[d][i] += g; B.v[d][i] += v; B.p[d] += g * D.SEG.dan.per; B.g += 1; by[i][0]++; by[i][1] += g; by[i][2] += v; } }
    N.forEach((n, d) => {
      const o = Q[n.t], a0 = B.n[d]; if (isShut(S, m, n) && !sum6(a0)) return; const left = Math.max(0, cap[n.t] - sum6(a0)), w = CH.map((k, i) => o[k].n * (.62 + .76 * rni(S.seed, m0, a, d, i, 11)));
      /* 休みの前の日は、予約サイトに出す部屋をしぼる */
      const st = D.STOCK[S.pol.stock].k[n.t]; if (st < 1) { const lim = Math.max(0, Math.floor(cap[n.t] * st) - a0[0] - a0[1]), z = w[0] + w[1]; if (z > lim) { const f = lim / z, cut = z - lim; w[0] *= f; w[1] *= f; w[4] += cut * R.c * .5; } }
      { const hd = D.DAI[S.pol.dai].hold || 0, hold = Math.max(0, Math.round(rm * hd * (a ? 1 : .35)) - a0[2]), lf = Math.max(0, left - hold), z = sum6(w) - w[2]; if (hold && z > lf) { const f = lf / z; res.hold = (res.hold || 0) + z - lf; w.forEach((x, i) => { if (i !== 2) w[i] = x * f; }); } }
      const tot = sum6(w); if (tot <= 0) return; const f = tot > left ? left / tot : 1; let r = left; if (f < 1) { res.ref += tot - left; res.refV += (tot - left) * (o.ota.av || o.tel.av || 0); }
      /* 大きい順に、整数の部屋へ */
      const idx = [0, 1, 2, 3, 4, 5].sort((x, y) => w[y] - w[x]); for (const i of idx) { const k = CH[i], x = w[i] * f, q = Math.min(r, Math.floor(x + rni(S.seed, m0, a, d, i, 13))); if (q <= 0) continue; r -= q; a0[i] += q; const v = q * o[k].av; B.v[d][i] += v; B.p[d] += q * o[k].pp; by[i][0] += q; by[i][1] += q; by[i][2] += v; }
    });
    if (a === 0) res.by = by; (res.new ||= {})[a] = by.map(x => x[1]); if (a === 0) res.Q = Q;
  }
  return res;
}
/* 宿帳のうまり具合（先の月） */
export function pageFill(S, m) { const B = S.book[m], N = nightsOf(m), rm = S.inn.rooms, op = N.filter((n, d) => !isShut(S, m, n) || (B && sum6(B.n[d]))).length, by = CH.map((_, i) => B ? B.n.reduce((x, a) => x + a[i], 0) : 0), n = sum6(by); return { m, n, cap: op * rm, fill: op ? n / (op * rm) : 0, by, yen: B ? B.v.reduce((x, a) => x + sum6(a), 0) : 0 }; }
/* この日から何日か、宿ぜんぶを閉める（もう入っている予約は、取り消し） */
export function stopNights(S, days, from = 1, m = S.m) { const n = nightsOf(m).length, a = clamp(from, 1, n), b = clamp(from + days - 1, a, n), x = cancel(S, m, 1, { from: a, to: b }); S.flags.ys = { m, a, b }; S.tick = (S.tick || 0) + 1; return { ...x, days: b - a + 1 }; }
