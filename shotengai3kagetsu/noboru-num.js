// のぼる（noboru.js）の部品：数の道具と設計図（通りの51軒・街の道と家・商店街の場所）。長さはm。
//  手もとの座標：原点＝通りのまん中（＝街のまん中）、+x＝通りの東の口（駅）、z＜0＝八百屋のある側、y＝上。北は +x から少し手前へ回った向き（HN）
import { rng, clamp, lerp, smooth } from '/sims/shotengai-keiei/hito3d-geo.js';
export { rng, clamp, lerp, smooth };
const { sin, cos, abs, min, max, floor, round, hypot, atan2, PI, sqrt, log, exp } = Math;
export const LEN = 321, HB = 3, X0 = -LEN / 2, X1 = LEN / 2, HN = 108 * PI / 180, RE = 6371000, RAD = PI / 180;
export const h1 = (a, b = 0) => { const s = sin(a * 127.1 + b * 311.7) * 43758.5453; return s - floor(s); };
export const ease = k => k * k * (3 - 2 * k), ss = (a, b, x) => smooth(a, b, x);

// ---- 通り：51軒（全国の平均）。空き店舗4.5軒＝V 4つ と、半分だけ開いた T。H 家 P 駐車場 M マンション R 横の道 r すきま Y 八百屋
const SEG = [[-160.5, -124], [-120, -24], [-20, 78], [82, 160.5]], TK = [
  ['S S H H S S', 'H r Y S S P S V H S S H S', 'S S H S P V S M S H S', 'S S H S S H H S P S S'],
  ['S H H S S S', 'S C S S H S S V H H S S H', 'S S H H S T H S S P S H H', 'S S H H S V H S P S H']];
// 店の種類は、全国の商店街の平均の割合（食べる20・服や家電9・食べ物や日用品8・髪や洗たく7・医療4・その他3）
const KD = ['ramen yofuku kissa kusuri', 'yao niku soba kutsu hana shokudo biyo', 'izaka hon tofu kuri toki coffee', 'pan seikotsu yaki kome juku denki kara'], KD2 = ['shokudo kaban sushi gofuku', 'izaka riyo uo soba futon ramen kissa', 'yaki wagashi shika sozai kuri beer', 'gyoza kaijo naika biyo coffee'];
const OLD = ['geta', 'omocha', 'kanamono', 'bungu', 'kesho'];
export const LOTS = (() => {
  const out = [], W = { S: 5.3, V: 5.1, T: 5.6, Y: 4.5, r: 1.6, C: 16 }, r = rng(23); let od = 0;
  for (let s = 0; s < 2; s++) for (let q = 0; q < 4; q++) {
    const [a, b] = SEG[q], tk = TK[s][q].split(' '), ks = (s ? KD2 : KD)[q].split(' '); let ki = 0, fx = 0, fl = 0; const ws = tk.map((t, i) => { let w = W[t]; if (t === 'S') w += (h1(i, s * 9 + q) - .5) * 1.5; if (s && q === 1 && !i) w = 4.8; if (w) fx += w; else fl += t === 'P' ? 1.7 : t === 'M' ? 2.2 : 1; return w; }), u = (b - a - fx) / fl; let x = a;
    tk.forEach((t, i) => { const w = ws[i] ?? u * (t === 'P' ? 1.7 : t === 'M' ? 2.2 : 1), o = { s: s ? 1 : -1, x0: x, x1: x + w, x: x + w / 2, w, t: 'SVTY'.includes(t) ? 'mise' : t === 'H' ? 'ie' : t === 'M' ? 'man' : t === 'r' ? 'roji' : 'chu', op: t === 'V' ? 0 : t === 'T' ? .5 : 1, yao: t === 'Y', c: t === 'C', sd: out.length * 7 + 3 }; if (o.t === 'mise') { o.k = t === 'V' ? OLD[od++] : ks[ki++ % ks.length]; if (!o.k) o.k = 'zakka'; o.fl = r() < .16 ? 3 : 2; o.dp = 9 + r() * 3; } out.push(o); x += w; });
    out.push({ s: s ? 1 : -1, x0: b, x1: b + 4, x: b + 2, w: 4, t: q < 3 ? 'yoko' : 'end', sd: 1 }); if (q === 3) out.pop();
  } return out;
})();
export const YAO = LOTS.find(l => l.yao), XG = YAO.x, SHOPS51 = LOTS.filter(l => l.t === 'mise'), AKI = SHOPS51.filter(l => l.op < 1);
export const YOKO = [-122, -22, 80];
// 街灯（通りの両がわ・かわりばんこ）
export const LAMPS = Array.from({ length: 14 }, (_, i) => ({ x: -150 + i * 23.2, s: i % 2 ? 1 : -1 }));

// ---- 街：まっすぐな格子を、ゆるく曲げて使う（まん中の通りのまわりは曲げない）
export const warp = (u, v) => { const k = ss(280, 1700, sqrt(u * u + v * v)); return [u + k * (105 * sin(v / 820 + .6) + 190 * sin(v / 2300 + 1.9)), v + k * (85 * sin(u / 760 + 2.1) + 170 * sin(u / 2100 + .4))]; };
export const WARP = `vec2 warp(vec2 w){float k=smoothstep(280.,1700.,length(w));return w+k*vec2(105.*sin(w.y/820.+.6)+190.*sin(w.y/2300.+1.9),85.*sin(w.x/760.+2.1)+170.*sin(w.x/2100.+.4));}\n`;
export const railX = z => 226 + 420 * (1 - cos(z / 2600)), rivX = z => -1480 + 560 * sin(z / 2700 + .8) + 150 * sin(z / 900 + .5), rivW = z => 62 + 14 * sin(z / 700);
export const RIVG = `float riv(vec2 p){return abs(p.x+1480.-560.*sin(p.y/2700.+.8)-150.*sin(p.y/900.+.5))-62.-14.*sin(p.y/700.);}\n`;
const lines = (a, b, sd, lo) => { const r = rng(sd), L = [a, b]; let x = a; while (x > -lo) L.push(x -= 540 + r() * 430); x = b; while (x < lo) L.push(x += 540 + r() * 430); return L.sort((p, q) => p - q); };
export const CR = 10600, UA = lines(-178, 505, 41, CR), VA = lines(-486, 440, 77, CR), AW = 15;
export const MALL = (() => { const c = warp(1390, 860), e = warp(1391, 860); return { x: c[0], z: c[1], a: atan2(-(e[1] - c[1]), e[0] - c[0]), w: 250, d: 130, h: 21 }; })();
const MC = cos(MALL.a), MS = sin(MALL.a), inMall = (x, z, m) => { const X = x - MALL.x, Z = z - MALL.z, c = MC, s = MS; if (abs(X) + abs(Z) > 900) return false; return abs(X * c - Z * s) < 180 + m && abs(X * s + Z * c) < 175 + m; };
const cell = (i, j, q = null) => { const u0 = q ? q[0] : UA[i] + AW / 2, u1 = q ? q[1] : UA[i + 1] - AW / 2, v0 = q ? q[2] : VA[j] + AW / 2, v1 = q ? q[3] : VA[j + 1] - AW / 2, mid = !!q, al = mid ? 0 : h1(i, j) < .5 ? 0 : 1, L = al ? u1 - u0 : v1 - v0, dep = 15 + 2 * h1(i + 3, j), lane = 4.4 + h1(i, j + 5) * 1.2, n = max(1, round(L / (dep * 2 + lane))), pt = L / n; return { i, j, u0, u1, v0, v1, mid, al, n, pt, dep: (pt - lane) / 2, lane, ty: h1(i * 3 + 1, j * 5 + 2) }; };
export const CELLS = (() => { const L = []; for (let i = 0; i < UA.length - 1; i++) for (let j = 0; j < VA.length - 1; j++) { if (UA[i] < 0 && UA[i + 1] > 0 && VA[j] < 0 && VA[j + 1] > 0) { const a = UA[i] + AW / 2, b = UA[i + 1] - AW / 2, c = VA[j] + AW / 2, d = VA[j + 1] - AW / 2; L.push(cell(i, j, [a, 206, c, -22]), cell(i, j, [a, 206, 22, d]), cell(i, j, [246, b, c, d])); } else L.push(cell(i, j)); } return L.filter(c => hypot(...warp((c.u0 + c.u1) / 2, (c.v0 + c.v1) / 2)) < CR + 200); })();
const at = (A, x) => { let i = 0; while (i < A.length - 2 && A[i + 1] < x) i++; return i; };
const un = (x, z) => { let u = x, v = z; for (let k = 0; k < 4; k++) { const w = warp(u, v); u += x - w[0]; v += z - w[1]; } return [u, v]; };

// 街を作る（少しずつ）。H=近くの家 F=空から写す家 [x,z,向き,形, はば,おく,高さ,たね]…　L=道 [x0,z0,x1,z1,はば,明るさ]…　P=灯りの点 [x,y,z, 色,たね,大きさ]…
//  形：0 切妻 1 寄棟 3・4 平らな屋根のビル 9 木
export function* city(NEAR = 1000, MIDR = 1950) {
  let F = new Float32Array(60000 * 8), nf = 0; const L = [], P = [], r = rng(907), pt = (x, y, z, c, s) => { P.push(x, y, z, c, r(), s); }, add = (x, z, ro, k, w, d, h) => { if (nf * 8 + 8 > F.length) { const q = new Float32Array(F.length * 2); q.set(F); F = q; } const o = nf++ * 8; F[o] = x; F[o + 1] = z; F[o + 2] = ro; F[o + 3] = k; F[o + 4] = w; F[o + 5] = d; F[o + 6] = h; F[o + 7] = r(); };
  const band = (x, z, m) => abs(x) < 176 + m && abs(z) < 20 + m || x > 150 && x < 214 + m && abs(z) < 34 + m, bad = (x, z, m) => band(x, z, m) || abs(x - rivX(z)) < rivW(z) + 26 + m || abs(x - railX(z)) < 11 + m || inMall(x, z, m), sta = (x, z) => sqrt((x - 226) * (x - 226) + z * z);
  let cn = 0;
  for (const C of CELLS) {   // 遠い街の灯りの点は、GPUで（noboru-machi.js の field）。ここでは、近くの家と灯りだけ
    const wc = warp((C.u0 + C.u1) / 2, (C.v0 + C.v1) / 2), A0 = C.al ? C.v0 : C.u0, A1 = C.al ? C.v1 : C.u1, B0 = C.al ? C.u0 : C.v0; if (max(abs(wc[0]), abs(wc[1])) > MIDR + 380) continue; if (++cn % 8 === 0) yield;
    const kou = !C.mid && C.ty > .93, dan = !C.mid && C.ty > .80 && C.ty <= .93;   // 公園・学校、団地
    let a = A0; while (a < A1 - 24) {   // 家の並び（かたまりごとに、向きを1回だけ計算）
      const bl = min(A1 - a, 66 + r() * 36), ac = a + bl / 2; for (let q = 0; q < C.n; q++) {
        const bc = B0 + C.pt * (q + .5), w0 = C.al ? warp(bc, ac) : warp(ac, bc), w1 = C.al ? warp(bc, ac + 1) : warp(ac + 1, bc), ax = w1[0] - w0[0], az = w1[1] - w0[1], l = sqrt(ax * ax + az * az), cx = ax / l, cz = az / l, ro = atan2(-cz, cx), X = w0[0], Z = w0[1], hp = C.pt / 2, hb = bl / 2, chk = bad(X, Z, 62);
        const wet = chk && abs(X - rivX(Z)) < rivW(Z) + hb; if (!wet) L.push(X - cx * hb + cz * hp, Z - cz * hb - cx * hp, X + cx * hb + cz * hp, Z + cz * hb - cx * hp, C.lane, .5); if (a + bl < A1 - 6 && !wet) L.push(X + cx * hb + cz * hp, Z + cz * hb - cx * hp, X + cx * hb - cz * hp, Z + cz * hb + cx * hp, 4.2, .4);
        { const s = (r() - .5) * bl * .6, x = X + cx * s + cz * hp, z = Z + cz * s - cx * hp; if (!chk || !(abs(x) < 172 && abs(z) < 17) && abs(x - railX(z)) > 8 && !inMall(x, z, 0) && abs(x - rivX(z)) > rivW(z) + 12) pt(x, 5, z, 2, .74 + r() * .3); }
        if (kou && r() < .8) { for (let k = 0; k < 3; k++) { const s = (r() - .5) * bl, t = (r() - .5) * C.pt, x = X + cx * s - cz * t, z = Z + cz * s + cx * t; if (!chk || !bad(x, z, 3)) add(x, z, 0, 9, 7 + r() * 6, 1, 5 + r() * 4); } continue; }
        if (dan) { for (const e of [-.25, .25]) { const s = bl * e, x = X + cx * s, z = Z + cz * s; if (r() < .15 || chk && bad(x, z, 22)) continue; add(x, z, ro, 4, bl * .42, 11.5, 14 + floor(r() * 4) * 2.8); for (let k = 0; k < 3; k++) { const g = (r() - .5) * bl * .38; pt(x + g * cx, 4 + r() * 10, z + g * cz, r() < .6 ? 0 : 1, .6); } } continue; }
        const lt = bl - 4.4; let s = -lt / 2; while (s < lt / 2 - 7) {
          let wd = 10.5 + r() * 5; if (lt / 2 - s - wd < 7) wd = lt / 2 - s; const sm = s + wd / 2, al = a + hb + sm; for (let t = -1; t < 2; t += 2) {
            const x = X + cx * sm - cz * t * C.dep / 2, z = Z + cz * sm + cx * t * C.dep / 2; if (chk && bad(x, z, 6)) continue; const st = sta(x, z), edge = al - A0 < 16 || A1 - al < 16 || q === 0 && t < 0 || q === C.n - 1 && t > 0, k = r(), big = abs(x + 98) < 74 && z > 0 && z < 95 ? 0 : st < 330 ? .5 : edge ? .40 : .035;
            if (k < .06) { if (r() < .6) add(x, z, 0, 9, 5 + r() * 4, 1, 4 + r() * 3); continue; }
            if (r() < big) { const fl = st < 330 ? 4 + floor(r() * 8) : 3 + floor(r() * r() * 7); add(x, z, ro, 3 + (r() < .5 ? 1 : 0), wd - .8, C.dep * .84, fl * 3.1); if (r() < .75) pt(x, fl * 2, z, r() < .35 ? 0 : r() < .5 ? 1 : 2, .9 + r() * .5); if (fl > 9 && r() < .3) pt(x, fl * 3.1 + 2, z, 3, .8); }
            else { add(x, z, ro + (r() < .22 ? PI / 2 : 0), r() < .62 ? 0 : 1, min(12, wd * (.70 + r() * .16)), C.dep * (.54 + r() * .14), r() < .84 ? 5.5 : 3); if (r() < .24) pt(x - cz * t * C.dep * .34, 2 + r() * 3, z + cx * t * C.dep * .34, r() < .74 ? 0 : 1, .45 + r() * .35); if (r() < .12) add(x - cz * t * C.dep * .42 + (r() - .5) * 3, z + cx * t * C.dep * .42, 0, 9, 2.6 + r() * 2.4, 1, 3 + r() * 2); }
          } s += wd;
        }
      } a += bl; if (++cn % 6 === 0) yield;
    }
  }
  // 大きな道の街灯
  for (const [A, B, f] of [[UA, VA, 0], [VA, UA, 1]]) for (let i = 0; i < A.length; i++) { const lo = max(-CR, B[0]), hi = min(CR, B[B.length - 1]), c = h1(i, f + 7); let k = 0; for (let s = lo; s < hi; s += 45) { const o = k++ & 1 ? 7 : -7, w = f ? warp(s, A[i] + o) : warp(A[i] + o, s); if (w[0] * w[0] + w[1] * w[1] > CR * CR) continue; pt(w[0], 9, w[1], c < .42 ? 0 : c < .7 ? 1 : 2, 1.2); } if (i % 5 === 4) yield; }
  yield; const ix = [], D = new Float32Array(nf); for (let i = 0; i < nf; i++) { const d = D[i] = hypot(F[i * 8], F[i * 8 + 1]); if (d < NEAR) ix.push(i); } ix.sort((a, b) => D[a] - D[b]); const H = new Float32Array(ix.length * 8); ix.forEach((k, n) => H.set(F.subarray(k * 8, k * 8 + 8), n * 8)); yield;
  // 駅・線路ぞい・モールの灯り
  for (let k = 0; k < 46; k++) pt(railX((k - 23) * 4.4) + (k % 2 ? 5.5 : -5.5), 5, (k - 23) * 4.4, 2, 1.0); for (let z = -CR; z < CR; z += 90) pt(railX(z) + 8, 6, z, 2, .5);
  { const m = MALL, c = cos(m.a), s = sin(m.a); for (let i = 0; i < 9; i++) for (let j = 0; j < 4; j++) { const X = -150 + i * 37, Z = 88 + j * 26; pt(m.x + X * c + Z * s, 9, m.z - X * s + Z * c, 2, 1.25); } }
  return { H, F: F.slice(0, nf * 8), L, P };
}

// 線路（下絵用）と、大きな道
export function* michi() { const L = []; for (let z = -CR; z < CR; z += 120) L.push(railX(z), z, railX(z + 120), z + 120, 10, .0); yield; for (const [A, B, f] of [[UA, VA, 0], [VA, UA, 1]]) for (let i = 0; i < A.length; i++) for (let s = -CR; s < CR; s += 150) { const p = f ? warp(s, A[i]) : warp(A[i], s), q = f ? warp(s + 150, A[i]) : warp(A[i], s + 150); L.push(p[0], p[1], q[0], q[1], 15, 1); } return L; }

// ---- 商店街の場所：街のまん中（0番＝いまの通り）から、ひまわりの種のように散らす（めやす）。長さも、ばらつかせる（めやす）
export const cityR = (ha, n) => clamp(sqrt(max(80, ha || 900) * 1e4 / PI) * .92, 1300, 4700) * min(1, .42 + .58 * sqrt(n / 26));
// 遠くから見る用（日本の段）：東へ e・北へ n（m）
export function scat(code, n, R, f) { const a0 = h1(code, 3) * 6.283; for (let k = 0; k < n; k++) { if (!k) { f(0, 0, 0); continue; } const r = R * sqrt((k + .3) / n) * (.80 + .36 * h1(code + k * 1.7, 5)), a = a0 + k * 2.39996 + (h1(code + k * 3.1, 8) - .5) * .9; f(k, r * cos(a), r * sin(a)); } }
// 近くで見る用：手もとの座標で [x,z,向き,長さ]。道の列にのせ、川とモールをよける
export function toori(code, n, R) {
  const out = [], cn = cos(HN), sn = sin(HN); scat(code, n, R, (k, e, no) => {
    if (!k) { out.push([0, 0, 0, LEN]); return; } let x = e * cn + no * sn, z = e * sn - no * cn; for (let q = 0; q < 6; q++) { const d = x - rivX(z), m = rivW(z) + 130; if (abs(d) < m) x += (d < 0 ? -1 : 1) * (m - abs(d) + 20); if (inMall(x, z, 120)) { x += 190; z -= 90; } if (abs(x) < 420 && abs(z) < 190) z += z < 0 ? -210 : 210; }
    const [u, v] = un(x, z), i = clamp(at(UA, u), 0, UA.length - 2), j = clamp(at(VA, v), 0, VA.length - 2), C = cell(i, j), b0 = C.al ? C.u0 : C.v0, b = b0 + C.pt * clamp(round(((C.al ? u : v) - b0) / C.pt), 0, C.n), p = C.al ? warp(b, v) : warp(u, b), p1 = C.al ? warp(b, v + 1) : warp(u + 1, b), g = h1(code + k * 5.3, 2), len = clamp(321 * (.42 + .78 * g + 1.5 * g ** 9), 130, 840); out.push([p[0], p[1], atan2(p1[1] - p[1], p1[0] - p[0]), len]);
  }); return out;
}

// ---- カメラの道。段ごとの「見る所・おさめたい半分のはば・見おろす角度・向き」を、なめらかにつなぐ（遠さは、かけ算で変わる）
export const pchip = (X, Y) => { const n = X.length, d = [], m = new Array(n).fill(0); for (let i = 0; i < n - 1; i++) d.push((Y[i + 1] - Y[i]) / (X[i + 1] - X[i])); for (let i = 1; i < n - 1; i++) if (d[i - 1] * d[i] > 0) { const a = 2 * (X[i + 1] - X[i]) + X[i] - X[i - 1], b = X[i + 1] - X[i] + 2 * (X[i] - X[i - 1]); m[i] = (a + b) / (a / d[i - 1] + b / d[i]); } return x => { if (x <= X[0]) return Y[0]; if (x >= X[n - 1]) return Y[n - 1]; let i = 0; while (X[i + 1] < x) i++; const h = X[i + 1] - X[i], t = (x - X[i]) / h, a = t * t * t, b = t * t; return Y[i] * (2 * a - 3 * b + 1) + h * m[i] * (a - 2 * b + t) + Y[i + 1] * (3 * b - 2 * a) + h * m[i + 1] * (a - b); }; };
