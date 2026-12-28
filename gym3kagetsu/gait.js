// 走る人の形。p＝足の回り（0〜2π）、r＝速さ（0 立つ・1 歩く・2 走る）から、関節の場所を出す（背の高さ＝1・前が＋x・地面が y=0）
// 返す並び：[こし, かた, 頭, （右）ひざ, 足首, つま先, ひじ, 手, （左）…] を [x,y] の順で。下の絵（2D）と、坂の3Dの両方で使う
export const N = 13, LEG = .236, ARM = .162;
const { sin, cos, max, min, abs, pow, PI } = Math, X = new Float32Array(8);
export function gait(p, r, o) {
  const w = min(1, r), u = max(0, r - 1), lean = .02 + .05 * w + .13 * u; let low = 0;
  for (let s = 0; s < 2; s++) {
    const q = p + s * PI, sq = sin(q), sw = pow(max(0, cos(q + .42)), 1.5), k = s * 5 + 3, th = w * (.03 + .13 * u) + w * (.4 + .37 * u) * sq, kn = .05 + w * (.1 + .16 * u) + w * (.72 + 1.12 * u) * sw + .16 * w * max(0, -cos(q)), ca = th - kn;
    const x1 = sin(th) * LEG, y1 = -cos(th) * LEG, x2 = x1 + sin(ca) * LEG, y2 = y1 - cos(ca) * LEG, st = max(0, -cos(q)), fa = (ca * .92) * (1 - st) - .05 - .3 * w * max(0, -sq) * (1 - st * .6);
    o[k * 2] = x1; o[k * 2 + 1] = y1; o[k * 2 + 2] = x2; o[k * 2 + 3] = y2; o[k * 2 + 4] = x2 + cos(fa) * .092; o[k * 2 + 5] = y2 + sin(fa) * .092 - .012; low = min(low, y2 - .034, o[k * 2 + 5] - .02);
    X[s * 2] = -.03 - w * (.36 + .42 * u) * sq - .1 * u; X[s * 2 + 1] = .12 + w * (.2 + 1.2 * u) + .28 * w * max(0, -sq);
  }
  const hy = -low + u * .055 * pow(abs(sin(p + .5)), 1.6) + w * .008 * cos(p * 2), sx = sin(lean) * .3, sy = hy + cos(lean) * .3;
  o[0] = 0; o[1] = hy; o[2] = sx; o[3] = sy; o[4] = sx + sin(lean * .5) * .125 + .012; o[5] = sy + .125;
  for (let s = 0; s < 2; s++) { const k = s * 5 + 3, a = X[s * 2], f = a + X[s * 2 + 1]; for (let i = 0; i < 3; i++) o[(k + i) * 2 + 1] += hy; const ex = sx + sin(a) * ARM, ey = sy - .025 - cos(a) * ARM; o[(k + 3) * 2] = ex; o[(k + 3) * 2 + 1] = ey; o[(k + 4) * 2] = ex + sin(f) * ARM * .94; o[(k + 4) * 2 + 1] = ey - cos(f) * ARM * .94; }
  return o;
}
