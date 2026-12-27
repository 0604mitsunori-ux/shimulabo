// 声の通り道（声道）の形と、その響き。形は、日本語の「あいうえお」の実測（早稲田大学 Yazawa & Kondo 2019 の F1・F2）に合うように決めた
export const PK = ['xc', 'h', 'w', 'lip', 'ph', 'fr'];   // 舌の山の位置・高さ・幅、唇の開き(cm2)、のどの広さ、口の中の広さ
export const VOW = { a: [.379, .65, .335, 4.664, 1.498, 2.325], i: [.753, .748, .367, 2.359, 2.142, 1.717], u: [.6, .795, .325, 1.067, 2.044, 1.814], e: [.699, .561, .354, 3.682, 1.846, 1.904], o: [.456, .843, .324, .717, 1.709, 2.397], n: [.62, .6, .34, 1.0, 1.9, 1.8] };
export const TYPE = { woman: { n: '女の人', L: 14.5, lo: 55, hi: 79, base: -5, fold: 13 }, man: { n: '男の人', L: 17, lo: 43, hi: 67, base: -17, fold: 19 }, child: { n: '子ども', L: 11.5, lo: 60, hi: 84, base: 0, fold: 9 } };
const sst = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
// x=0 声帯 → x=1 唇 での、舌と壁のすきま(cm)
export function gap(p, x) { const dm = p[4] + (p[5] - p[4]) * sst(.42, .72, x), d0 = x < .09 ? .42 + x * 1.2 : x < .24 ? .55 + (p[4] - .55) * sst(.09, .24, x) : dm, u = (x - p[0]) / p[2], hm = Math.abs(u) < 1 ? .5 + .5 * Math.cos(Math.PI * u) : 0, k = sst(.87, .965, x); return Math.max(.16, d0 * (1 - p[1] * hm)) * (1 - k) + Math.pow(p[3] / 1.5, 2 / 3) * k; }
export const areaAt = (p, x) => 1.5 * Math.pow(gap(p, x), 1.5);
// 息でも消えない「響きやすい高さ」（声道の伝わり方を、管をつないで計算する）
export function gain(p, L, f, N = 44) {
  const c = 35000, R = .00114 * c, l = L / N, k = 2 * Math.PI * f / c; let ar = 1, ai = 0, br = 0, bi = 0, cr = 0, ci = 0, dr = 1, di = 0, A = 1;
  for (let i = 0; i < N; i++) { A = areaAt(p, (i + .5) / N); const Z = R / A, x = (.000175 * Math.sqrt(f / A) + .0012) * l, y = k * l, C = Math.cosh(x) * Math.cos(y), D = Math.sinh(x) * Math.sin(y), S = Math.sinh(x) * Math.cos(y), T = Math.cosh(x) * Math.sin(y); const a1 = ar * C - ai * D + (br * S - bi * T) / Z, a2 = ar * D + ai * C + (br * T + bi * S) / Z, b1 = (ar * S - ai * T) * Z + br * C - bi * D, b2 = (ar * T + ai * S) * Z + br * D + bi * C, c1 = cr * C - ci * D + (dr * S - di * T) / Z, c2 = cr * D + ci * C + (dr * T + di * S) / Z, d1 = (cr * S - ci * T) * Z + dr * C - di * D, d2 = (cr * T + ci * S) * Z + dr * D + di * C; ar = a1; ai = a2; br = b1; bi = b2; cr = c1; ci = c2; dr = d1; di = d2; }
  const r = Math.sqrt(A / Math.PI), zr = R / A * (k * r) * (k * r) / 4, zi = R / A * .8 * k * r; return 1 / Math.hypot(cr * zr - ci * zi + dr, cr * zi + ci * zr + di);
}
export function formants(p, L, n = 3) { const F = []; let q = 0, o = 0; for (let f = 140; f < 5600 && F.length < n; f += 14) { const h = gain(p, L, f); if (o > q && o > h) F.push(f - 14 + 7 * (q - h) / (q - 2 * o + h)); q = o; o = h; } return F; }
export const mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
