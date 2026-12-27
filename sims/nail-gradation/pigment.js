// グラデーションネイル：色の計算（スペクトルで混ぜる）
// ① 画面の色 → 8つの波長の帯の反射率（なめらかな曲線を逆算） ② クベルカ・ムンクの式でジェルを混ぜて重ねる ③ 帯 → 画面の色
// 膜の色は、膜の中を何度も行き来する光を足し合わせた式（エアリーの式）で計算する
export const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k;
export const hex2lin = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255].map(v => { v /= 255; return v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); }); };
export const enc = v => v <= .0031308 ? v * 12.92 : 1.055 * Math.pow(v, 1 / 2.4) - .055, dec = v => v <= .04045 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4);
export const lin2hex = c => '#' + c.map(v => Math.round(255 * cl(enc(cl(v)))).toString(16).padStart(2, '0')).join('');
// ── OKLab（目で見た感じに近い色の座標）
export const toLab = ([r, g, b]) => { const l = Math.cbrt(.4122214708 * r + .5363325363 * g + .0514459929 * b), m = Math.cbrt(.2119034982 * r + .6806995451 * g + .1073969566 * b), s = Math.cbrt(.0883024619 * r + .2817188376 * g + .6299787005 * b); return [.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s]; };
export const fromLab = ([L, a, b]) => { const l = (L + .3963377774 * a + .2158037573 * b) ** 3, m = (L - .1055613458 * a - .0638541728 * b) ** 3, s = (L - .0894841775 * a - 1.291485548 * b) ** 3; return [4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s]; };

// ── 目の感じ方（CIE 1931 の近似式）と、昼の光 D65
const gs = (x, m, a, b) => { const t = (x - m) / (x < m ? a : b); return Math.exp(-.5 * t * t); };
export const cmf = w => [1.056 * gs(w, 599.8, 37.9, 31) + .362 * gs(w, 442, 16, 26.7) - .065 * gs(w, 501.1, 20.4, 26.2), .821 * gs(w, 568.8, 46.9, 40.5) + .286 * gs(w, 530.9, 16.3, 31.1), 1.217 * gs(w, 437, 11.8, 36) + .681 * gs(w, 459, 26, 13.8)];
const D65 = [82.75, 91.49, 93.43, 86.68, 104.86, 117.01, 117.81, 114.86, 115.92, 108.81, 109.35, 107.8, 104.79, 107.69, 104.41, 104.05, 100, 96.33, 95.79, 88.69, 90.01, 89.6, 87.7, 83.29, 83.7, 80.03, 80.21, 82.28, 78.28, 69.72, 71.61];
const d65 = w => { const k = cl((w - 400) / 10, 0, 29.999), i = Math.floor(k); return mix(D65[i], D65[i + 1], k - i); };
const M = [[3.2404542, -1.5371385, -.4985314], [-.969266, 1.8760108, .041556], [.0556434, -.2040259, 1.0572252]];
const xyz2rgb = X => M.map(r => r[0] * X[0] + r[1] * X[1] + r[2] * X[2]);
export const NB = 8, BW = 300 / NB;
// 帯ごとの「画面の色への効き」。反射率がぜんぶ1なら、ちょうど白(1,1,1)になるようにそろえる
export const W = (() => { const w = []; for (let i = 0; i < NB; i++) { const s = [0, 0, 0]; for (let k = 0; k < 15; k++) { const l = 400 + BW * (i + (k + .5) / 15), c = cmf(l), e = d65(l); for (let j = 0; j < 3; j++) s[j] += c[j] * e; } w.push(xyz2rgb(s)); } const t = [0, 1, 2].map(j => w.reduce((a, b) => a + b[j], 0)); return w.map(v => v.map((x, j) => x / t[j])); })();
export const band2rgb = R => [0, 1, 2].map(j => R.reduce((a, r, i) => a + r * W[i][j], 0));
// 画面の色 → 反射率の曲線： R = s(c0 + c1 x + c2 x²) を、色が合うまで直していく
const memo = new Map();
export function spectrum(rgb) {
  const key = rgb.map(v => v.toFixed(4)).join(); if (memo.has(key)) return memo.get(key);
  const T = rgb.map(v => cl(v, .008, .97)), X = Array.from({ length: NB }, (_, i) => (i + .5) / NB * 2 - 1), sg = z => .5 + z / (2 * Math.sqrt(1 + z * z)); let c = [0, 0, 0], lam = .02;
  const ev = c => { const R = X.map(x => sg(c[0] + c[1] * x + c[2] * x * x)), o = band2rgb(R); return { R, e: o.map((v, j) => Math.cbrt(Math.max(v, 1e-5)) - Math.cbrt(T[j])) }; };
  let f = ev(c), E = f.e.reduce((a, b) => a + b * b, 0);
  for (let it = 0; it < 90 && E > 1e-10; it++) {
    const J = [0, 1, 2].map(k => { const d = c.slice(); d[k] += 1e-3; const q = ev(d).e; return q.map((v, j) => (v - f.e[j]) / 1e-3); });
    const A = [0, 1, 2].map(i => [0, 1, 2].map(j => J[i].reduce((a, v, n) => a + v * J[j][n], 0) + (i === j ? lam : 0))), b = [0, 1, 2].map(i => -J[i].reduce((a, v, n) => a + v * f.e[n], 0));
    const det = (m => m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0])), D = det(A) || 1e-12;
    const d = [0, 1, 2].map(k => det(A.map((r, i) => r.map((v, j) => j === k ? b[i] : v))) / D), n = c.map((v, i) => cl(v + cl(d[i], -4, 4), -60, 60)), g = ev(n), G = g.e.reduce((a, b) => a + b * b, 0);
    if (G < E) { c = n; f = g; E = G; lam = Math.max(1e-7, lam * .4); } else { lam *= 4; if (lam > 1e6) break; }
  }
  const R = f.R.map(v => cl(v, .006, .985)); memo.set(key, R); return R;
}
// ── ジェル1色分：吸う力K と 散らす力S。sheer=透け感（0=こってり 1=ゼリー）。null は色なし（クリア）
export function gel(hex, sheer = .3) {
  if (!hex) return { K: Array(NB).fill(.004), S: Array(NB).fill(.001), rgb: hex2lin('#f6e3dc'), clear: true };
  const rgb = hex2lin(hex), R = spectrum(rgb), so = 3.4, sj = .16; return { rgb, K: R.map(r => mix(so * (1 - r) ** 2 / (2 * r), -.62 * Math.log(r / .99), sheer)), S: R.map(() => mix(so, sj, sheer)) };
}
// クベルカ・ムンクの式：下地 Rg の上に、厚さ X のジェルを重ねたときの反射率
export function km(K, S, Rg, X = 1) { S = Math.max(S, 1e-4); const a = 1 + K / S, b = Math.sqrt(Math.max(a * a - 1, 1e-7)), x = Math.min(Math.max(b * S * X, 1e-5), 18), bc = b / Math.tanh(x); return (1 - Rg * (a - bc)) / (a - Rg + bc); }
export const BASE = spectrum(hex2lin('#f7dfd6'));   // 爪の下地（うすい桃色）
// 量 am=[根もと,まん中,先] を混ぜて塗ったときの色（画面の色・線形）
export function paint(gels, am, base = BASE) { const R = []; for (let i = 0; i < NB; i++) { let K = 0, S = 0; for (let j = 0; j < gels.length; j++) { K += gels[j].K[i] * am[j]; S += gels[j].S[i] * am[j]; } R.push(km(K, S, base[i], 1)); } return band2rgb(R).map(v => Math.max(0, v)); }
// 4つの「まぜ方」。a,b=線形の色 k=0〜1
export const MIX = {
  gel: (a, b, k) => { const A = spectrum(a), B = spectrum(b), f = r => (1 - r) ** 2 / (2 * r); return band2rgb(A.map((r, i) => { const q = mix(f(r), f(B[i]), k); return 1 + q - Math.sqrt(q * q + 2 * q); })).map(v => Math.max(0, v)); },
  light: (a, b, k) => a.map((v, i) => mix(v, b[i], k)),
  screen: (a, b, k) => a.map((v, i) => dec(mix(enc(v), enc(b[i]), k))),
  eye: (a, b, k) => { const A = toLab(a), B = toLab(b); return fromLab(A.map((v, i) => mix(v, B[i], k))).map(v => cl(v)); },
};
// ── 薄い膜の色（エアリーの式）。n1=まわり n2=膜 d=厚さnm c=光の入る角度のcos
export function film(d, c, n1 = 1.5, n2 = 2.45) { const s2 = (n1 / n2) ** 2 * (1 - c * c), ct = Math.sqrt(1 - s2), rs = (n1 * c - n2 * ct) / (n1 * c + n2 * ct), rp = (n2 * c - n1 * ct) / (n2 * c + n1 * ct), o = [0, 0, 0]; let q = [0, 0, 0]; for (let w = 400; w <= 700; w += 10) { const h = Math.sin(2 * Math.PI * n2 * d * ct / w) ** 2, e = d65(w), m = cmf(w); let R = 0; for (const r of [rs * rs, rp * rp]) { const F = 4 * r / (1 - r) ** 2; R += .5 * F * h / (1 + F * h); } for (let j = 0; j < 3; j++) { o[j] += R * e * m[j]; q[j] += e * m[j]; } } const a = xyz2rgb(o), b = xyz2rgb(q); return a.map((v, j) => v / b[j]); }
// ── 色の名前（めやす）
export function colorName(rgb) { const [L, a, b] = toLab(rgb.map(v => cl(v))), C = Math.hypot(a, b), h = (Math.atan2(b, a) * 180 / Math.PI + 360) % 360; if (C < .025) return L > .93 ? '白' : L > .7 ? 'うすい灰色' : L > .35 ? '灰色' : '黒'; const T = L > .8 ? 'うすい' : L < .42 ? 'こい' : C < .07 ? 'くすんだ' : ''; const N = [[12, 'ピンク'], [35, '赤'], [62, L < .6 ? '茶色' : 'オレンジ'], [85, L < .62 ? '茶色' : 'オレンジ'], [118, L < .6 ? 'オリーブ色' : '黄色'], [135, '黄緑'], [165, '緑'], [210, '青緑'], [245, '水色'], [285, '青'], [318, 'むらさき'], [345, '赤むらさき'], [361, 'ピンク']]; let n = N.find(v => h < v[0])[1]; if (n === '赤' && L > .72) n = 'ピンク'; if (n === '水色' && L < .6) n = '青'; if (n === 'オレンジ' && L > .82 && C < .09) return 'ベージュ'; return T + n; }

// ───────── 同じ計算を、画面の点ごとに（GLSL） ─────────
const v4 = a => `vec4(${a.map(v => v.toFixed(6)).join()})`;
export const GLSL = `
const mat4x3 WA=mat4x3(${W.slice(0, 4).flat().map(v => v.toFixed(6)).join()});const mat4x3 WB=mat4x3(${W.slice(4).flat().map(v => v.toFixed(6)).join()});
const vec4 BSA=${v4(BASE.slice(0, 4))},BSB=${v4(BASE.slice(4))};
vec4 km4(vec4 K,vec4 S,vec4 Rg){S=max(S,vec4(1e-4));vec4 a=1.+K/S,b=sqrt(max(a*a-1.,vec4(1e-7))),x=clamp(b*S,vec4(1e-5),vec4(18.)),c=b/tanh(x);return (1.-Rg*(a-c))/(a-Rg+c);}
vec3 toLab(vec3 c){vec3 l=pow(max(mat3(.4122214708,.2119034982,.0883024619,.5363325363,.6806995451,.2817188376,.0514459929,.1073969566,.6299787005)*c,vec3(1e-9)),vec3(1./3.));return mat3(.2104542553,1.9779984951,.0259040371,.793617785,-2.428592205,.7827717662,-.0040720468,.4505937099,-.808675766)*l;}
vec3 fromLab(vec3 c){vec3 l=mat3(1.,1.,1.,.3963377774,-.1055613458,-.0894841775,.2158037573,-.0638541728,-1.291485548)*c;l=l*l*l;return mat3(4.0767416621,-1.2684380046,-.0041960863,-3.3077115913,2.6097574011,-.7034186147,.2309699292,-.3413193965,1.707614701)*l;}
`;
