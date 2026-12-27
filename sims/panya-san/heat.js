// パン屋さん：焼け方の計算。まわりから入る熱 → 中の温度 → 水がぬけて皮ができる → 皮だけが100℃をこえて色づく
// 参考にした温度（BAKERpedia）：ふくらむ 35〜70℃ / 酵母が死ぬ 60〜70℃ / でんぷんが固まり始める 76℃ / 茶色くなる 105℃より上
export const REC = {   // R=火が通るまでの厚み(m) g=形(1=棒 2=丸) h=熱の入りやすさ T,t=めやすの温度と時間 st=蒸気 k=中の熱の伝わりやすさ A=色づきの速さ
  french: { R: .030, g: 1, T: 220, t: 25, st: 1, k: 0.532, A: 0.0008821 }, kuro: { R: .026, g: 1, T: 200, t: 16, st: 0, k: 0.706, A: 0.003181 }, shoku: { R: .050, g: 1, T: 200, t: 35, st: 0, k: 1.317, A: 0.002098, hh: 17 },
  melon: { R: .030, g: 2, T: 180, t: 15, st: 0, k: 0.642, A: 0.005414 }, an: { R: .028, g: 2, T: 200, t: 12, st: 0, k: 0.695, A: 0.005641 }, campa: { R: .058, g: 2, T: 230, t: 40, st: 1, k: 0.778, A: 0.0003395 },
};
export const GOAL = { french: .57, kuro: .48, shoku: .52, melon: .48, an: .53, campa: .64 };
const EA = 45000 / 8.314, BM = 1.5, LV = 2.26e6, ss = (a, b, x) => { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
export const TMAX = 60, STEP = .25;
export function bake(id, To, steam, o = {}) {
  const p = { ...REC[id], ...o }, N = 18, dr = p.R / N, rc = 480 * 2800, al = p.k / rc, dt = Math.min(2, .2 * dr * dr / al), T = new Float64Array(N + 1).fill(28), n = Math.round(TMAX / STEP) + 1, out = { ts: new Float32Array(n), tc: new Float32Array(n), tm: new Float32Array(n), cr: new Float32Array(n), br: new Float32Array(n), up: new Float32Array(n), wt: new Float32Array(n) };
  const h0 = p.hh || 24, kc = .075, wv = 190; const ph = new Float64Array(N + 1); let d = 0, B = 0, V = 0, film = steam ? 160 * LV / 1000 * 1 : 0, Ts = 28, next = 0, t = 0, lost = 0;   // film=表面についた水（J/m²）
  for (let i = 0; i < n; i++) {
    while (t < i * STEP * 60 - 1e-6) {
      const st = steam && t < 240, h = h0 * (st ? 1.5 : 1), b = p.k / dr; let Tb = T[N], q;
      if (Tb < 99.9 && d < 1e-6) { q = h * (To - Tb); Ts = Tb; T[N] = Tb + dt * (q - b * (Tb - T[N - 1])) / (rc * dr * .5); if (T[N] > 100) T[N] = 100; }
      else { T[N] = 100; const r = kc / Math.max(d, 1e-4); Ts = d > 1e-6 ? (h * To + r * 100) / (h + r) : 100; q = Math.max(0, h * (To - Ts) - b * (100 - T[N - 1])); if (film > 0) { film -= q * dt; Ts = 100; } else { d += q * dt / (wv * LV); lost += q * dt / LV; } }
      const U = T.slice(); for (let j = 1; j < N; j++) { const r = j * dr; T[j] = U[j] + al * dt * ((U[j + 1] - 2 * U[j] + U[j - 1]) / (dr * dr) + p.g / r * (U[j + 1] - U[j - 1]) / (2 * dr)); } T[0] = U[0] + al * dt * (p.g + 1) * 2 * (U[1] - U[0]) / (dr * dr);
      const K = Ts + 273.15; if (Ts > 105) B += dt * p.A * Math.exp(-EA * (1 / K - 1 / 433)) * ss(105, 118, Ts) * (1 - B / BM);
      // ふくらみ：それぞれの層が35〜70℃を通るとき、ガスがふくらむ。そのとき皮がやわらかければ伸び、かわいて固まっていれば伸びない
      let m = 0, w = 0; for (let j = 0; j <= N; j++) { const v = Math.pow(j + .3, p.g), f = ss(32, 70, T[j]); w += v; if (f > ph[j]) { m += v * (f - ph[j]); ph[j] = f; } } V += m / w * Math.exp(-d / .00042); t += dt;
    }
    let mm = 0, w = 0; for (let j = 0; j <= N; j++) { const v = Math.pow(j + .3, p.g); w += v; mm += v * T[j]; } out.ts[i] = Ts; out.tc[i] = T[0]; out.tm[i] = mm / w; out.cr[i] = d * 1000; out.br[i] = B; out.up[i] = V; out.wt[i] = lost; if (o.prof) (out.pf ||= []).push(Float32Array.from(T));
  } return out;
}
export const at = (a, min) => { const x = Math.max(0, Math.min(a.length - 1.001, min / STEP)), i = Math.floor(x); return a[i] + (a[i + 1] - a[i]) * (x - i); };
