// ブラックホールの計算（回転しないブラックホール＝シュバルツシルト解）。元のページの計算を、そのまま移したもの
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
// ---------- 定数 ----------
const GC = 6.67430e-11, C = 299792458, MSUN = 1.98841e30, G0 = 9.80665;
const RS_SUN_KM = 2 * GC * MSUN / (C * C) / 1000;          // 太陽1個ぶんの rs（約2.95km）
const R_EARTH = 6378.1, R_SUN = 695700, AU = 149597870.7;  // km
const YEAR = 365.25 * 86400, LIMIT_G = 10;
const PRE = {
  star: { m: 10, name: '恒星質量ブラックホール', info: '重い星が一生の終わりにつぶれてできる種類のブラックホールです。ここでは例として、重さを太陽の10倍にしています。' },
  sgr: { m: 4.0e6, name: 'いて座A*', info: 'いて座A*（エースター）は、天の川銀河の中心にあるブラックホールです。地球から約2万7000光年、重さは太陽の約400万倍。2022年にEHT（イベント・ホライズン・テレスコープ）が影の撮影を発表しました。' },
  m87: { m: 6.5e9, name: 'M87*', info: 'M87*（エムはちじゅうなな・スター）は、楕円銀河M87の中心にあるブラックホールです。地球から約5500万光年、重さは太陽の約65億倍。2019年にEHTが、史上初めてブラックホールの影の撮影を発表しました。' },
};
export const st = { preset: 'sgr', m: 4.0e6, x: 10, xGo: null, h: 1.5 };
// ---------- 計算 ----------
const rsKm = () => RS_SUN_KM * st.m;
const unitT = () => rsKm() * 1000 / C;                       // rs ÷ c（秒）
const dil = x => Math.sqrt(Math.max(0, 1 - 1 / x));          // dτ/dt
const tideG = x => 2 * GC * st.m * MSUN * st.h / Math.pow(x * rsKm() * 1000, 3) / G0;   // 頭と足の差（地球の重力の何倍か）
const xSpag = () => Math.cbrt(2 * GC * st.m * MSUN * st.h / (LIMIT_G * G0)) / (rsKm() * 1000);
const tauMax = () => Math.PI / 2 * unitT();                  // ＝ πGM/c³
const bhName = () => st.preset ? PRE[st.preset].name : '太陽の約' + jp(st.m, 3) + '倍のブラックホール';

// ---------- 数字の書き方 ----------
const sig = (v, n) => Number(v.toPrecision(n));
const num = v => Number(v.toPrecision(6)).toLocaleString('ja-JP', { maximumFractionDigits: 6 });
function jp(v, n) {
  const s = sig(v, n || 3);
  if (s >= 1e16) return num(s / 1e16) + '京';
  if (s >= 1e12) return num(s / 1e12) + '兆';
  if (s >= 1e8) return num(s / 1e8) + '億';
  if (s >= 1e4) return num(s / 1e4) + '万';
  return num(s);
}
const f3 = v => v < 10 ? v.toFixed(2) : v < 100 ? v.toFixed(1) : v.toFixed(0);
function fmtT(s) {
  if (!isFinite(s)) return '∞';
  if (s < 1e-6) return f3(s * 1e9) + 'ナノ秒';
  if (s < 1e-3) return f3(s * 1e6) + 'マイクロ秒';
  if (s < 1) return f3(s * 1e3) + 'ミリ秒';
  if (s < 60) return f3(s) + '秒';
  if (s < 3600) return Math.floor(s / 60) + '分' + Math.floor(s % 60) + '秒';
  if (s < 172800) return Math.floor(s / 3600) + '時間' + Math.floor(s % 3600 / 60) + '分';
  if (s < YEAR) return f3(s / 86400) + '日';
  return jp(s / YEAR, 3) + '年';
}
function fmtHMS(s) {
  s = Math.round(s);
  if (s >= 172800) return '約' + f3(s / 86400) + '日';
  const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), ss = s % 60;
  return (h ? h + '時間' : '') + m + '分' + (ss ? ss + '秒' : '');
}
const fmtKm = km => km >= 1e4 ? jp(km, 3) + 'km' : km >= 100 ? Math.round(km).toLocaleString('ja-JP') + 'km' : km.toFixed(1) + 'km';
const fmtX = x => x < 1.1 ? x.toFixed(3) : x < 10 ? x.toFixed(2) : x < 100 ? x.toFixed(1) : String(Math.round(x));
function bai(v) {
  if (v >= 1000) return '約' + jp(v, 2) + '倍';
  if (v >= 0.001) return '約' + sig(v, 2) + '倍';
  return '約' + jp(1 / v, 2) + '分の1';
}
function sizeCmp(km) {
  if (km < R_EARTH / 2) return '直径は約' + fmtKm(2 * km);
  if (km < R_SUN / 2) return '直径は地球 約' + jp(km / R_EARTH, 2) + '個ぶん';
  if (km < AU / 2) return '直径は太陽 約' + jp(km / R_SUN, 2) + '個ぶん（地球なら約' + jp(km / R_EARTH, 2) + '個ぶん）';
  return '半径は、太陽から地球までの距離の約' + jp(km / AU, 3) + '倍';
}
const stage = g => g < 0.1 ? 'ほとんど感じません' : g < 1 ? '頭と足を引っぱられる感じがします' : g < LIMIT_G ? '強く引っぱられます' : 'スパゲッティ化のゾーンです';

function stretchOf(g) {          // 重力の差 → 絵ののび方（絵のための決めごと）
  const lg = Math.log10(Math.max(g, 1e-30));
  const S = lg <= -1 ? 1 : lg <= 1 ? 1 + .5 * (lg + 1) : Math.min(2.5, 2 + .12 * (lg - 1));
  const wS = 1 / Math.sqrt(S) * (lg > 1 ? Math.max(.35, 1 - .12 * (lg - 1)) : 1);
  return { S, wS, lg };
}
function tCoord(f, eta) { const q = Math.sqrt(f.x0 - 1), tn = Math.tan(eta / 2); return Math.log(Math.abs((q + tn) / (q - tn))) + q * (eta + f.x0 / 2 * (eta + Math.sin(eta))); }
// 落ちる：x0 で止まった状態から。時間の進め方（4つの段階）は元のページと同じ
export const D1 = 4.5, D2 = 4.5, D3 = 5.5, D4 = 4;
export function fallStart() { const x0 = st.x, U = unitT(), k = Math.pow(x0, 1.5) / 2, etaH = Math.acos(clamp(2 / x0 - 1, -1, 1)), psiH = 2 * Math.asin(Math.sqrt(1 / x0)), tauEnd = k * Math.PI * U, inside = k * (psiH - Math.sin(psiH)) * U, dxS = Math.min(3e-4, (x0 - 1) * 1e-3), tSlow = Math.max(tCoord({ x0 }, Math.acos(clamp(2 * (1 + dxS) / x0 - 1, -1, 1))) * U, tauEnd + 3 * U); const f = { x0, U, k, etaH, tauEnd, inside, tauH: tauEnd - inside, tSlow, tMax: Math.max(100 * YEAR, tSlow * 1000), s: 0, phase: 1, xA: x0, xB: x0, T: 0, TB: 0, seen: 0, z: 1 / dil(x0) }; return fallStep(f, 0); }
export function fallStep(f, dt) { f.s += dt;
  if (f.s < D1) { f.phase = 1; const eta = f.etaH * (f.s / D1); f.xA = f.x0 / 2 * (1 + Math.cos(eta)); f.T = f.k * (eta + Math.sin(eta)) * f.U; f.TB = f.T; }
  else if (f.s < D1 + D2) { f.phase = 2; f.xA = Math.max(0, 1 - (f.s - D1) / D2); const psi = 2 * Math.asin(Math.sqrt(f.xA / f.x0)); f.T = f.tauEnd - f.k * (psi - Math.sin(psi)) * f.U; f.TB = f.T; }
  else if (f.s < D1 + D2 + D3) { f.phase = 3; f.xA = 0; f.T = f.tauEnd; f.TB = f.tauEnd + (f.tSlow - f.tauEnd) * (f.s - D1 - D2) / D3; }
  else if (f.s < D1 + D2 + D3 + D4) { f.phase = 4; f.xA = 0; f.T = f.tauEnd; f.TB = f.tSlow * Math.pow(f.tMax / f.tSlow, (f.s - D1 - D2 - D3) / D4); }
  else { f.phase = 5; f.xA = 0; f.T = f.tauEnd; f.TB = f.tMax; }
  const tt = f.TB / f.U; let lo = 0, hi = f.etaH; for (let i = 0; i < 64; i++) { const mid = (lo + hi) / 2; if (tCoord(f, mid) < tt) lo = mid; else hi = mid; }
  const dx = f.x0 * Math.sin((f.etaH + lo) / 2) * Math.sin((f.etaH - lo) / 2); f.xB = 1 + dx; f.seen = f.k * (lo + Math.sin(lo)) * f.U;
  const fB = dx / (1 + dx), E = Math.sqrt(1 - 1 / f.x0), ratio = fB / (E + Math.sqrt(Math.max(0, E * E - fB))); f.z = ratio > 0 ? 1 / ratio : Infinity; return f; }
export { GC, C, MSUN, G0, RS_SUN_KM, R_EARTH, R_SUN, AU, YEAR, LIMIT_G, PRE, rsKm, unitT, dil, tideG, xSpag, tauMax, bhName, sig, num, jp, f3, fmtT, fmtHMS, fmtKm, fmtX, bai, sizeCmp, stage, stretchOf, tCoord, clamp };
