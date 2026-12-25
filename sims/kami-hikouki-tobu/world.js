// 紙飛行機になって飛ぶ：谷の形・風・上昇気流（計算だけ。3Dの部品は使わない）
// 長さはメートル。水面=0。飛び出す丘は +z 側、夕日は -z 側
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k, smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const hs = (x, z, s) => { let h = Math.imul(x | 0, 374761393) + Math.imul(z | 0, 668265263) + s * 1274126177 | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
export const noise = (x, z, s = 1) => { const i = Math.floor(x), j = Math.floor(z); let u = x - i, v = z - j; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); return lerp(lerp(hs(i, j, s), hs(i + 1, j, s), u), lerp(hs(i, j + 1, s), hs(i + 1, j + 1, s), u), v); };
export const fbm = (x, z, s = 1, o = 4) => { let a = .5, r = 0, t; for (let i = 0; i < o; i++) { r += a * noise(x, z, s + i); t = x * 1.62 - z * 1.18 + 3.1; z = x * 1.18 + z * 1.62 + 7.7; x = t; a *= .5; } return r; };
export const ridge = (x, z, s = 1, o = 5) => { let a = .5, r = 0, t; for (let i = 0; i < o; i++) { const n = 1 - Math.abs(noise(x, z, s + i) * 2 - 1); r += a * n * n; t = x * 1.62 - z * 1.18 + 3.1; z = x * 1.18 + z * 1.62 + 7.7; x = t; a *= .5; } return r; };

export const SIZE = 760, HALF = SIZE / 2;
// 川の道すじ（右奥の山 → 村 → 湖 → 左へ）
export const RIVER = [[392, -300], [318, -232], [250, -205], [196, -148], [168, -86], [128, -40], [96, 6], [58, 24], [22, 2], [-8, -34], [-60, -60]], OUTLET = [[-60, -60], [-140, -46], [-196, -8], [-246, 22], [-300, 20], [-392, 52]];
export const spline = (P, n) => { const o = []; for (let i = 0; i < P.length - 1; i++) { const a = P[Math.max(0, i - 1)], b = P[i], c = P[i + 1], d = P[Math.min(P.length - 1, i + 2)]; for (let k = 0; k < n; k++) { const t = k / n, t2 = t * t, t3 = t2 * t; o.push([0, 1].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t2 + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t3))); } } o.push(P[P.length - 1]); return o; };
const segD = (P, x, z) => { let m = 1e9; for (let i = 0; i < P.length - 1; i++) { const [ax, az] = P[i], bx = P[i + 1][0] - ax, bz = P[i + 1][1] - az, t = clamp(((x - ax) * bx + (z - az) * bz) / (bx * bx + bz * bz)), dx = x - ax - bx * t, dz = z - az - bz * t, d = dx * dx + dz * dz; if (d < m) m = d; } return Math.sqrt(m); };
const RV = [...spline(RIVER, 7), ...spline(OUTLET, 7)]; export const riverD = (x, z) => segD(RV, x, z);
export const ROAD = spline([[16, 214], [-22, 196], [-40, 168], [-14, 140], [28, 124], [62, 92], [72, 60], [66, 34], [60, 12], [84, -34], [112, -62], [120, -110], [70, -158], [-20, -178], [-120, -166], [-196, -110], [-236, -40]], 8), ROAD2 = spline([[62, 92], [120, 74], [176, 60], [240, 72], [320, 60]], 8), ROAD3 = spline([[-14, 140], [-80, 122], [-128, 92], [-176, 84], [-240, 104], [-330, 100]], 8);
export const roadD = (x, z) => Math.min(segD(ROAD, x, z), segD(ROAD2, x, z), segD(ROAD3, x, z));
const DN = 191, DS = SIZE / (DN - 1), tab = f => { const T = new Float32Array(DN * DN); for (let j = 0; j < DN; j++) for (let i = 0; i < DN; i++) T[j * DN + i] = f(i * DS - HALF, j * DS - HALF); return (x, z) => { const u = clamp((x + HALF) / DS, 0, DN - 1.001), v = clamp((z + HALF) / DS, 0, DN - 1.001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * DN + i; return (T[k] * (1 - a) + T[k + 1] * a) * (1 - b) + (T[k + DN] * (1 - a) + T[k + DN + 1] * a) * b; }; };
let rT = null, dT = null; export const roadQ = (x, z) => (rT ||= tab(roadD))(x, z), riverQ = (x, z) => (dT ||= tab(riverD))(x, z);
export const LAKE = { x: -62, z: -72, rx: 104, rz: 66 };
export const lakeK = (x, z) => { const a = Math.atan2(z - LAKE.z, x - LAKE.x), w = 1 + .1 * Math.sin(a * 3 + .6) + .06 * Math.sin(a * 5 + 2); return Math.hypot((x - LAKE.x) / LAKE.rx, (z - LAKE.z) / LAKE.rz) / w; };
export const HILL = { x: 2, z: 236, top: 58 }, SCHOOL = { x: 34, z: 252, ry: -.35 }, HAND = [-1.5, 219.5];
export const MILL = { x: -118, z: 104 }, ROCK = { x: -172, z: 28 };
// 夕日の方角（谷が開いていて、日がしずむのが見える）
export const SUN_AZ = 194;
export function height(x, z) {
  const r = Math.hypot(x, z * .96), lk = lakeK(x, z), rd = r > 520 ? 99 : Math.abs(x) > HALF || Math.abs(z) > HALF ? riverD(x, z) : riverQ(x, z);
  let y = 2.1 + (fbm(x * .011 + 4, z * .011, 3, 3) - .45) * 7 * smooth(8, 70, rd) * smooth(1, 1.6, lk) + (fbm(x * .05, z * .05, 9, 3) - .45) * 1.1;
  // 丘（学校）
  const hx = (x - HILL.x) / 104, hz = (z - HILL.z) / (z < HILL.z ? 104 : 150), hd = Math.hypot(hx, hz) * (1 + .22 * (fbm(x * .013, z * .013, 21, 3) - .45)); const hk = Math.exp(-Math.pow(hd, 2.5) * 2.4); y = lerp(y, HILL.top + (fbm(x * .06, z * .06, 5, 2) - .4) * .8, hk);
  y += 13 * Math.exp(-(((x - MILL.x) / 30) ** 2 + ((z - MILL.z) / 27) ** 2)); y += 9 * Math.exp(-(((x - ROCK.x) / 34) ** 2 + ((z - ROCK.z) / 26) ** 2)) * (.7 + .6 * ridge(x * .03, z * .03, 8, 3));
  // まわりの山。日のしずむ方向だけ低い
  const a = Math.atan2(x, -z), gap = 1 - .74 * Math.exp(-(((a + .22) / .3) ** 2)), m = smooth(236, 470, r + 34 * (fbm(x * .008, z * .008, 31, 3) - .45)) * (z > 0 ? 1 - .75 * smooth(60, 200, z) * (1 - smooth(120, 330, Math.abs(x))) : 1);
  y += m * gap * (34 + 118 * ridge(x * .0045 + 2, z * .0045, 41, 4)); const f = smooth(420, 1500, r) * gap; if (f > 0) y += f * (120 + 420 * ridge(x * .0011 + 7, z * .0011 + 3, 61, 5)) * (1 - .5 * smooth(120, 420, z));
  // 右奥の岩山（風が当たって上がる）
  { const q = Math.exp(-((((x - 282) * .9 + (z + 70) * .3) / 56) ** 2 + (((z + 70) * .9 - (x - 282) * .3) / 92) ** 2)); y += q * (30 + 44 * ridge(x * .014, z * .014, 71, 4)); }
  // 学校のまわりは平ら
  { const q = smooth(30, 17, Math.hypot(x - SCHOOL.x, z - SCHOOL.z)); if (q > 0) y = lerp(y, 56.2, q); }
  // 水をほる
  if (Math.abs(x) < HALF + 60 && Math.abs(z) < HALF + 60) y = Math.max(y, 1 + .35 * noise(x * .1, z * .1, 4)); if (lk < 1.32) y = lerp(y, lerp(-5.2, .75, smooth(.62, 1.16, lk)), smooth(1.32, 1.06, lk));
  const wl = 6.2 + 2.2 * noise(x * .02, z * .02, 88), k = smooth(wl + 13, wl, rd); y = lerp(y, Math.min(y, .7), k * k); y = lerp(y, Math.min(y, -1.7), smooth(wl + 1.4, wl - 3.6, rd)); return y;
}
// 高さの表（あとは全部これを読む）
export function makeGrid(N = 256) {
  const n = N + 1, H = new Float32Array(n * n), s = SIZE / N; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) H[j * n + i] = height(i * s - HALF, j * s - HALF);
  const at = (x, z) => { const u = clamp((x + HALF) / s, 0, N - .001), v = clamp((z + HALF) / s, 0, N - .001), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * n + i; return (H[k] * (1 - a) + H[k + 1] * a) * (1 - b) + (H[k + n] * (1 - a) + H[k + n + 1] * a) * b; };
  return { N, n, s, H, at, slope: (x, z) => [(at(x + 3, z) - at(x - 3, z)) / 6, (at(x, z + 3) - at(x, z - 3)) / 6] };
}
// 畑 [中心x, 中心z, 幅, 奥ゆき, 向き, 種類]
export const FIELDS = [[96, 118, 46, 34, .32, 'soil'], [146, 104, 44, 36, .32, 'rape'], [118, 156, 50, 32, .28, 'wheat'], [168, 142, 40, 34, .28, 'green'], [196, 92, 46, 40, .2, 'wheat'], [246, 104, 42, 38, .12, 'soil'], [214, 40, 44, 34, .1, 'green'], [164, 26, 36, 30, .2, 'rape'], [-58, 92, 48, 32, -.18, 'rape'], [-62, 52, 46, 32, -.18, 'green'], [-104, 48, 34, 36, -.18, 'soil'], [-196, 128, 44, 40, .1, 'wheat'], [-34, -206, 60, 32, .06, 'wheat'], [40, -196, 54, 32, .12, 'rape'], [100, -168, 40, 32, .3, 'green'], [-112, -198, 54, 34, -.1, 'soil']];
const FT = FIELDS.map(([a, b, w, d, r]) => [a, b, w / 2, d / 2, Math.cos(r), Math.sin(r), Math.hypot(w, d) / 2]); export const inField = (x, z, pad = 0) => { for (let i = 0; i < FT.length; i++) { const f = FT[i], p = x - f[0], q = z - f[1], R = f[6] + pad; if (p > R || p < -R || q > R || q < -R) continue; if (Math.abs(p * f[4] - q * f[5]) < f[2] + pad && Math.abs(p * f[5] + q * f[4]) < f[3] + pad) return i; } return -1; };
// 上昇気流のある所（日なたで温まりやすい場所）  r=広さ w=いちばん強い所の速さ(m/s)
export const THERMALS = [{ x: 96, z: 112, r: 18, w: 2.4, n: '日なたの畑' }, { x: 122, z: 30, r: 18, w: 2.1, n: '村の屋根' }, { x: -104, z: 50, r: 17, w: 2.2, n: '日なたの畑' }, { x: -172, z: 26, r: 18, w: 2.4, n: '岩場' }, { x: -112, z: -196, r: 18, w: 2.3, n: '日なたの畑' }, { x: 36, z: -190, r: 18, w: 2.2, n: '日なたの畑' }];
export const TOP = 118;      // 上昇気流がとどく高さ（めやす）
export const WIND = [.3, -.95];  // 風のふく向き（丘から夕日のほうへ、すこし右）
export const WIND_V = 1.3;
// 風 [x,y,z]。sunK=日ざしの強さ(1=夕方 →夜は弱まる)
export function wind(g, x, y, z, sunK = 1, o = [0, 0, 0]) {
  const gy = Math.max(0, g.at(x, z)), agl = Math.max(.02, y - gy), p = WIND_V * clamp(Math.pow(agl / 12, .22), .25, 1.6); o[0] = WIND[0] * p; o[2] = WIND[1] * p; let w = 0;
  const [sx, sz] = g.slope(x, z), up = (o[0] * sx + o[2] * sz) * 1.35 * Math.exp(-agl / 34); w += clamp(up < 0 ? up * .12 : up, -.35, 2.1);
  const z1 = clamp(agl / 9) ** .55 * (1 - smooth(TOP * .72, TOP, y)); o[3] = null; for (const t of THERMALS) { const lean = Math.min(18, agl * .12), dx = x - t.x - WIND[0] * lean, dz = z - t.z - WIND[1] * lean, q = (dx * dx + dz * dz) / (t.r * t.r); if (q < 9) { const c = t.w * (.42 + .58 * sunK) * z1 * (Math.exp(-q) - .1 * Math.exp(-((Math.sqrt(q) - 1.75) ** 2) * 3)); w += c; if (q < 1.3) o[3] = t; } }
  o[1] = w; return o;
}
