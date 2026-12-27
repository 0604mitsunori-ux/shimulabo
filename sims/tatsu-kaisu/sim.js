// いすから立つ時の、重さのつりあいと筋肉の力（横から見た3つの棒で計算するめやす）。長さm・重さkg・力N
export const H = 1.65, K = H / 1.75, G = 9.81, LS = .4 * K, LT = .42 * K, AN = .085 * K, HJ = .905 * K, UP = .30, HEEL = -.045, TOE = .17;
export const WAY = { norm: { n: 'ふつうに', m: .06, max: 66, f: 0 }, fast: { n: 'はずみをつけて', m: .13, max: 66, f: 0 }, hand: { n: 'ひじかけをおして', m: .06, max: 66, f: .25 }, stiff: { n: 'おじぎをしない', m: .03, max: 9, f: 0 } };
const D = 180 / Math.PI, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
// すわった姿勢：足首が原点、前が＋。back=ひざの真下から足を引いた長さ
export function sit({ seat, back }) { const hy = seat / 100 + .085, kx = back / 100, ky = AN + Math.sqrt(LS * LS - kx * kx), hx = kx - Math.sqrt(Math.max(.01, LT * LT - (hy - ky) ** 2)); return { hx, hy, kx, ky, al: Math.asin(kx / LS) }; }
export const com = (p, th) => { const x = (.678 * (p.hx + UP * Math.sin(th)) + .2 * (p.hx * .567 + p.kx * .433) + .093 * p.kx * .567) / .971, y = (.678 * (p.hy + UP * Math.cos(th)) + .2 * (p.hy * .567 + p.ky * .433) + .093 * (AN + (p.ky - AN) * .567)) / .971; return [x, y]; };
export function stand({ seat, back, kg, way }) {
  const w = WAY[way], p = sit({ seat, back }), xh = p.hx + .16, lim = (HEEL + .015) * (1 - w.f) + w.f * xh - w.m, base = com(p, 0)[0], s = (lim - base) / (.678 * UP / .971), need = s >= 1 ? 90 : Math.max(0, Math.asin(Math.max(-1, s)) * D), ok = need <= w.max, th = ok ? Math.max(way === 'stiff' ? 0 : 18, need) : w.max, c = com(p, th / D), cop = cl((c[0] + (way === 'fast' ? .05 : 0) - w.f * xh) / (1 - w.f), HEEL, TOE); const flex = (p.al + Math.PI / 2 - Math.asin((p.hy - p.ky) / LT)) * D, arm = .049 - .00019 * cl(flex - 40, 0, 90), M = (1 - w.f) * kg * G * Math.max(.02, p.kx - cop) / 2 * (way === 'fast' ? 1.12 : 1), F = M / arm, MH = Math.max(0, .678 * kg * G * UP * Math.sin(th / D) / 2 - w.f * kg * G * .16 / 2); return { ok, need, th, p, c, cop, flex, arm, M, F: F / G, MH, rise: RISE - c[1], c0: com(p, .04) };
}
const RISE = com({ hx: -.03, hy: HJ - .008, kx: .037, ky: AN + LS * .995 }, 0)[1];
export const YEAR = 365.25, BASE = { avg: 60, sd: 22, sit: 66, act: 54, work: 65, off: 55 };
export function year({ per, seat, back, kg }) { const p = sit({ seat, back }), up = RISE - com(p, .04)[1], n = per * YEAR; return { n, up, km: n * up / 1000, day: per * up, kcal: n * up * kg * G / 4184 }; }
export const PLACE = [[333, '東京タワー'], [634, 'スカイツリー'], [3776, '富士山'], [8849, 'エベレスト']];
