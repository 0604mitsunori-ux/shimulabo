// 紙飛行機の飛び方の計算：重さ・揚力（うく力）・抗力（じゃまする力）・風。1/240秒ずつ進める
const V = new URL(import.meta.url).search, { clamp, lerp, smooth, wind, THERMALS, WIND, noise } = await import('./world.js' + V);
export const G = 9.8, RHO = 1.2, MASS = .297 * .21 * .09;   // A4の紙 1m²=90g（設定）→ 約5.6g
const D2R = Math.PI / 180;
// b=つばさのはし〜はし(m) S=つばさの広さ(m²)＝plane.js の形をはかった値 cd0=まさつなど st=失速しはじめる角度(度)
export const FOLDS = {
  normal: { n: 'ふつう', b: .19, S: .0286, cd0: .035, st: 15, roll: 1 },
  narrow: { n: '細長い', b: .124, S: .0202, cd0: .026, st: 21, roll: 1.6 },
  wide: { n: 'はば広', b: .27, S: .0343, cd0: .036, st: 12.5, roll: .75 },
};
for (const k in FOLDS) { const f = FOLDS[k]; f.k = k; f.AR = f.b * f.b / f.S; f.cla = 2 * Math.PI * f.AR / (2 + Math.sqrt(4 + f.AR * f.AR)); f.ki = 1 / (Math.PI * f.AR * .7); f.clBest = Math.sqrt(f.cd0 / f.ki); f.LD = 1 / (2 * Math.sqrt(f.cd0 * f.ki)); f.aBest = f.clBest / f.cla; f.vBest = Math.sqrt(2 * MASS * G / (RHO * f.S * f.clBest)); f.gBest = Math.atan(1 / f.LD); f.sink = f.vBest * Math.sin(f.gBest); f.trim = f.aBest - f.gBest; }
// 揚力係数・抗力係数（角度 a はラジアン）。失速の角度をこえると、揚力が落ちて抗力がふえる
export function coef(f, a) { const s = smooth(f.st * D2R, (f.st + 9) * D2R, Math.abs(a)), pl = 1.05 * Math.sin(2 * a), l0 = f.cla * Math.sin(a) * Math.cos(a), cl = lerp(l0, pl * .36, s), cd = f.cd0 + f.ki * l0 * l0 * (1 - s) + s * (1.25 * Math.sin(a) ** 2 + .05); return [cl, cd, s]; }
export const DT = 1 / 240, BANK = 12.5 * D2R;
export function newState(f, p, v) { return { f, x: p[0], y: p[1], z: p[2], vx: v[0], vy: v[1], vz: v[2], th: Math.asin(clamp(v[1] / Math.hypot(...v), -1, 1)) + f.aBest * .8, phi: 0, psi: Math.atan2(v[0], -v[2]), t: 0, dist: 0, top: p[1], V: 5, a: 0, stall: 0, w: [0, 0, 0], L: 0, D: 0, sx: 0, sy: 0, load: 1 }; }
// sx=左右(-1〜1) sy=上下(+で機首を上げる)
export function step(s, g, dt, sx, sy, sunK, help = 0) {
  const f = s.f, w = wind(g, s.x, s.y, s.z, sunK, s.w); const n = s.t; w[1] += (noise(n * .7, 3, 5) - .5) * .22; w[0] += (noise(n * .5, 9, 6) - .5) * .25; if (help) w[1] += help;
  s.sx += (sx - s.sx) * Math.min(1, dt * 5); s.sy += (sy - s.sy) * Math.min(1, dt * 5);
  const ax = s.vx - w[0], ay = s.vy - w[1], az = s.vz - w[2], V = Math.max(.2, Math.hypot(ax, ay, az)), gm = Math.asin(clamp(ay / V, -1, 1)), a = clamp(s.th - gm, -1.2, 1.4), [cl, cd, st] = coef(f, a), q = .5 * RHO * V * V * f.S; const L = q * cl, D = q * cd;
  // うく力の向き：進む向きに直角。かたむけると横へも引っぱる＝曲がる
  const ux = ax / V, uy = ay / V, uz = az / V, hl = Math.hypot(ux, uz) || 1e-4, rx = -uz / hl, rz = ux / hl, px = -rz * uy, py = Math.max(.02, hl), pz = rx * uy, c = Math.cos(s.phi), k = Math.sin(s.phi); const lx = px * c + rx * k, ly = py * c, lz = pz * c + rz * k;
  s.vx += (lx * L - ux * D) / MASS * dt; s.vy += ((ly * L - uy * D) / MASS - G) * dt; s.vz += (lz * L - uz * D) / MASS * dt;
  const x0 = s.x, z0 = s.z; s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt; s.dist += Math.hypot(s.x - x0, s.z - z0); s.t += dt; s.top = Math.max(s.top, s.y);
  const tc = f.trim + (s.sy > 0 ? s.sy * 30 : s.sy * 38) * D2R; s.th += clamp((tc - s.th) * 5, -2.6, 2.2) * dt * (1 - .75 * st) - st * 2.1 * dt * (s.th > -.7 ? 1 : 0);
  s.phi += (s.sx * BANK * f.roll + Math.sin(n * 1.7) * .006 - s.phi) * Math.min(1, dt * 6); s.psi = Math.atan2(ux, -uz); s.V = V; s.a = a; s.gm = gm; s.stall = st; s.L = L; s.D = D; s.load = L / (MASS * G); return s;
}
// ───── おまかせ：景色のよい所をめぐり、低くなったら上昇気流で回って上がる ─────
// [x, z, ねらう高さ, 上昇気流で上がる高さ(あれば)]
export const TOUR = [[4, 150, 50], [70, 122, 38], ['T', 0, 80], [112, 40, 52], [70, 4, 30], [10, -40, 9], [-62, -76, 3.2], [-120, -140, 12], ['T', 4, 84], [-30, -196, 62], ['T', 5, 88], [110, -196, 78], [150, -130, 70], [150, -50, 60], [126, 28, 44], ['T', 1, 80], [40, 70, 40], [-50, 90, 14], [-104, 52, 12], ['T', 2, 74], [-172, 24, 44], ['T', 3, 86], [-150, 84, 40], [-117, 78, 23], [-60, 112, 14], [-104, 50, 14], ['T', 2, 84], [-20, 60, 60], [90, 100, 34], ['T', 0, 92], [60, 20, 64]];
export function pilot() {
  const o = { i: 0, ph: 0, sx: 0, sy: 0, help: 0, dir: 1, t0: 0, name: '' }; const steer = (s, tx, tz, k = 1.5) => { const want = Math.atan2(tx - s.x, -(tz - s.z)); let d = want - Math.atan2(s.vx, -s.vz); d = Math.atan2(Math.sin(d), Math.cos(d)); return clamp(d * k, -1, 1); };
  o.run = (s, g) => {
    const W = TOUR[o.i % TOUR.length], agl = s.y - Math.max(0, g.at(s.x, s.z)), V = Math.hypot(s.vx, s.vz) || 1, ah = Math.max(g.at(s.x + s.vx / V * 12, s.z + s.vz / V * 12), g.at(s.x + s.vx / V * 24, s.z + s.vz / V * 24), 0); let ty;
    if (W[0] === 'T') { const T = THERMALS[W[1]], ln = Math.min(18, agl * .12), cx = T.x + WIND[0] * ln, cz = T.z + WIND[1] * ln, dx = s.x - cx, dz = s.z - cz, r = Math.hypot(dx, dz) || 1, R = T.r * .42; ty = W[2]; if (r > R * 2.4) { o.sx = steer(s, cx, cz); o.dir = (dx * s.vz - dz * s.vx) > 0 ? 1 : -1; } else { const a = Math.atan2(dz, dx) + o.dir * (.95 + clamp((r - R) / R, -.6, .5) * -.5), tx = cx + Math.cos(a) * R, tz = cz + Math.sin(a) * R; o.sx = steer(s, tx, tz, 1.9); } o.sy = .06; if (s.y > ty || (o.t0 += 1 / 60) > 95) { o.i++; o.t0 = 0; } o.name = 'climb'; }
    else { const d = Math.hypot(W[0] - s.x, W[1] - s.z); ty = W[2]; o.sx = steer(s, W[0], W[1], 1.25); const e = s.y - ty; o.sy = clamp(-e * .018 - .0, -.42, .1); if (d < 13) { o.i++; o.t0 = 0; } o.name = 'go'; }
    const cl = s.y - ah; if (cl < 9 && W[0] !== 'T' && ah > ty - 4) { const e = 26, l = g.at(s.x + (s.vx / V * .7 - s.vz / V * .7) * -e, s.z + (s.vz / V * .7 + s.vx / V * .7) * -e * -1), r = g.at(s.x + (s.vx / V * .7 - s.vz / V * .7) * e, s.z + (s.vz / V * .7 + s.vx / V * .7) * e); o.sx += clamp((l - r) * .1, -.8, .8); } if (cl < 5) o.sy = Math.max(o.sy, clamp((5 - cl) * .07, 0, .3)); o.help = agl < 3.4 ? (3.4 - agl) * .55 : 0; if (cl < 1.6) o.help += .5; o.sx += Math.sin(s.t * .6) * .05; return o;
  }; return o;
}
