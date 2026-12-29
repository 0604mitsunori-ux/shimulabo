// 総会とまちの3D：面の模様16種（256×256・色とでこぼこの高さ）。canvas を使わず計算で作るので、フォントや画像はいらない
import { THREE, rng, T, LAYERS } from './hito3d-geo.js';
const S = 256, { sin, cos, abs, max, min, floor, PI } = Math, TAU = PI * 2;
let ARR = null;
// くり返しても切れ目の出ない雑音
const field = (seed, n) => { const r = rng(seed), g = new Float32Array(n * n); for (let i = 0; i < n * n; i++) g[i] = r(); return (x, y) => { x = x / S * n; y = y / S * n; const i = floor(x), j = floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b), q = (p, o) => g[((o % n) + n) % n * n + ((p % n) + n) % n]; return (q(i, j) * (1 - u) + q(i + 1, j) * u) * (1 - v) + (q(i, j + 1) * (1 - u) + q(i + 1, j + 1) * u) * v; }; };
export function* layers(out) {
  const F = (s, n) => field(s, n), n4 = F(1, 4), n8 = F(2, 8), n16 = F(3, 16), n32 = F(4, 32), n64 = F(5, 64), n128 = F(6, 128), m8 = F(7, 8), m16 = F(8, 16), m32 = F(9, 32), h = rng(77), H = Array.from({ length: 1024 }, () => h());
  const lay = function* (k, f) { const o = new Uint8Array(S * S * 4), c = [0, 0, 0, 0]; for (let y = 0, i = 0; y < S; y++) { if (y % 24 === 23) yield; for (let x = 0; x < S; x++, i += 4) { f(x, y, c); for (let j = 0; j < 4; j++) o[i + j] = max(0, min(255, c[j] * 255)); } } out(k, o); };
  const g = (c, v, a) => { c[0] = c[1] = c[2] = v; c[3] = a; }, fbm = (x, y) => n4(x, y) * .4 + n8(x, y) * .25 + n16(x, y) * .18 + n32(x, y) * .10 + n64(x, y) * .07;
  yield* lay(T.flat, (x, y, c) => g(c, 1, .5));
  // 板：木目は x の向きに長い。R=色のこい所 G=ふし B=つや
  yield* lay(T.ita, (x, y, c) => { const w = n4(x * .5, y) * 26 + n8(x, y) * 9 + n16(x * .5, y) * 3, l = .5 + .5 * sin((y + w) * TAU / 16), f = n128(x * .25, y), p = l ** 3 * .30 + f * .30 + n64(x * .25, y) * .22, k = 1 - p * .52; c[0] = k; c[1] = k * (.985 - .05 * l); c[2] = k * (.96 - .09 * l); c[3] = .62 - p * .5; });
  yield* lay(T.tata, (x, y, c) => { const a = abs(sin(y / S * PI * 48)), b = .5 + .5 * sin((x + (floor(y / S * 48) % 2) * 4) / S * TAU * 32), v = .74 + .20 * a + .05 * b + (n64(x * .3, y) - .5) * .12; c[0] = v; c[1] = v * .985; c[2] = v * .90; c[3] = .3 + .5 * a; });
  // かべ：砂がべ・古いよごれ
  yield* lay(T.kabe, (x, y, c) => { const v = .90 + (n128(x, y) - .5) * .08 + (n64(x, y) - .5) * .05 + (fbm(x, y) - .5) * .16; c[0] = v; c[1] = v * .995; c[2] = v * .985; c[3] = .5 + (n128(x, y) - .5) * .7 + (n64(y, x) - .5) * .4; });
  yield* lay(T.tetu, (x, y, c) => { const s = n128(x * .12, y) * .5 + n64(x * .2, y) * .3, sc = n16(x, y) > .72 && n128(x * .1, y * 1.0) > .84 ? .10 : 0, v = .90 + (s - .4) * .10 + (n8(x, y) - .5) * .06 + sc; g(c, v, .5 + (s - .4) * .4); });
  yield* lay(T.nuno, (x, y, c) => { const a = (x >> 1) + (y >> 1) & 1, v = .88 + a * .07 + (n128(x, y) - .5) * .10 + (n16(x, y) - .5) * .06; g(c, v, .35 + a * .35 + (n64(x, y) - .5) * .2); });
  yield* lay(T.kami, (x, y, c) => { const v = .955 + (n128(x, y) - .5) * .04 + (fbm(x, y) - .5) * .07; c[0] = v; c[1] = v * .995; c[2] = v * .98; c[3] = .5 + (n64(x, y) - .5) * .3; });
  yield* lay(T.tile, (x, y, c) => { const X = x % 32, Y = y % 32, e = min(X, 31 - X, Y, 31 - Y), q = H[((x >> 5) * 8 + (y >> 5)) & 255], j = e < 1.5 ? 0 : 1; g(c, j ? .90 + q * .10 : .62, j ? .8 : .2); });
  yield* lay(T.cork, (x, y, c) => { const v = .72 + (n64(x, y) - .5) * .30 + (n128(x, y) - .5) * .34; c[0] = v; c[1] = v * .97; c[2] = v * .92; c[3] = v; });
  yield* lay(T.road, (x, y, c) => { const v = .84 + (n128(x, y) - .5) * .30 + (n128(y, x) - .5) * .18 + (fbm(x, y) - .5) * .16; g(c, v, .5 + (n128(x, y) - .5)); });
  // 葉のかたまり：A は抜き（すきま）にも使う
  yield* lay(T.leaf, (x, y, c) => { const a = n32(x, y) * .5 + n64(x, y) * .5, b = m16(x, y), v = .55 + a * .52 + (b - .5) * .20; c[0] = v * (.96 + b * .10); c[1] = v; c[2] = v * .86; c[3] = a * .6 + m32(y, x) * .4; });
  // 屋根がわら：横に 16 列・たてに 8 段
  yield* lay(T.roof, (x, y, c) => { const row = y / 32 | 0, u = (x + (row & 1) * 0) / 16 % 1, v = y % 32 / 32, a = sin(u * PI), e = v > .90 ? .55 : 1, q = H[((x >> 4) * 8 + row) & 1023], w = (.60 + .30 * a) * e * (.90 + q * .16) + (n64(x, y) - .5) * .08; g(c, w, a * .5 + v * .4); });
  // 窓：R=かべ G=窓の中 B=窓ごとのくじ A=高さ（1枚=4×4つの窓）
  yield* lay(T.mado, (x, y, c) => { const X = x % 64, Y = y % 64, in1 = X > 13 && X < 51 && Y > 14 && Y < 46, bar = in1 && (abs(X - 32) < 1.6 || abs(Y - 30) < 1), si = Y >= 46 && Y < 50 && X > 10 && X < 54; c[0] = si ? 1.0 : .90 + (n64(x, y) - .5) * .10; c[1] = in1 && !bar ? 1 : 0; c[2] = H[((x >> 6) * 4 + (y >> 6) + 40) & 1023]; c[3] = in1 ? .2 : si ? .9 : .6; });
  yield* lay(T.grass, (x, y, c) => { const v = .72 + (n128(x, y) - .5) * .40 + (n32(x, y) - .5) * .22 + (n8(x, y) - .5) * .20; c[0] = v * .98; c[1] = v; c[2] = v * .82; c[3] = v; });
  yield* lay(T.noise, (x, y, c) => { c[0] = n4(x, y) * .45 + n8(x, y) * .27 + n16(x, y) * .16 + n32(x, y) * .12; c[1] = m8(x, y) * .5 + m16(x, y) * .3 + m32(x, y) * .2; c[2] = n32(y, x) * .5 + n64(y, x) * .5; c[3] = m16(y, x) * .5 + n8(y, x) * .5; });
  yield* lay(T.water, (x, y, c) => { const a = sin((y + n8(x, y) * 40) / S * TAU * 6) * .5 + .5, b = sin((x * .4 + y + m8(x, y) * 60) / S * TAU * 9) * .5 + .5, v = a * .5 + b * .5; g(c, .80 + v * .20, v); });
}
// 模様の重ね（ページで1回だけ計算して、2つの3Dで使いまわす）
export function* texArr(aniso = 4) {
  if (!ARR) { const A = ARR = { d: new Uint8Array(S * S * 4 * LAYERS), ok: false }; const G = layers((k, o) => A.d.set(o, k * S * S * 4)); while (!G.next().done) yield; A.ok = true; } while (!ARR.ok) yield;
  const t = new THREE.DataArrayTexture(ARR.d, S, S, LAYERS); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t;
}
