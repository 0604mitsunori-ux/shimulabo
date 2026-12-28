// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_slime_bokujou.py が作る
export const g = {};
(() => {
'use strict';

const $ = id => document.getElementById(id), clamp = (v, a, b) => v < a ? a : v > b ? b : v, mix = (a, b, t) => a + (b - a) * t, TAU = Math.PI * 2;
const CALM = matchMedia('(prefers-reduced-motion: reduce)').matches;
// ===== やわらかい体（SOFT）：20この点。形をもどすばね・となりのばね・中の圧力・ねばり =====
const N = 20, G = 18;
// もとの形：前（頭）と後ろの2つのふくらみがある、豆のような形。0番は下のまん中
const Q0 = (() => {
  const c = [[0, 0], [.55, .0], [.98, .10], [1.13, .48], [1.0, .92], [.62, 1.10], [.25, .93], [-.08, .76], [-.45, .84], [-.86, .76], [-1.10, .42], [-.95, .08], [-.52, 0]], M = c.length, P = [];
  for (let i = 0; i < M; i++) for (let k = 0; k < 24; k++) { const t = k / 24, a = c[(i + M - 1) % M], b = c[i], d = c[(i + 1) % M], e = c[(i + 2) % M];
    P.push([0, 1].map(j => (j ? .56 : .5) * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t * t * t))); }
  let L = [0]; for (let i = 1; i <= P.length; i++) { const a = P[i - 1], b = P[i % P.length]; L.push(L[i - 1] + Math.hypot(a[0] - b[0], a[1] - b[1])); }
  const o = []; let j = 0; for (let i = 0; i < N; i++) { const s = L[P.length] * i / N; while (L[j + 1] < s) j++; const t = (s - L[j]) / (L[j + 1] - L[j]), a = P[j], b = P[(j + 1) % P.length]; o.push([mix(a[0], b[0], t), Math.max(0, mix(a[1], b[1], t))]); }
  const my = o.reduce((s, p) => s + p[1], 0) / N, mx = o.reduce((s, p) => s + p[0], 0) / N; return o.map(p => [p[0] - mx, p[1] - my]);
})();
const QM = Q0.map((_, i) => { const p = Q0[(N - i) % N]; return [-p[0], p[1]]; }), REST = -Q0[0][1];
const areaOf = q => { let A = 0; for (let i = 0; i < N; i++) { const a = q[i], b = q[(i + 1) % N]; A += a[0] * b[1] - b[0] * a[1]; } return A / 2; }, AREA = areaOf(Q0);
function mkSoft(cx, y0, size, f) {
  const b = { x: new Float64Array(N), y: new Float64Array(N), vx: new Float64Array(N), vy: new Float64Array(N), qx: new Float64Array(N), qy: new Float64Array(N), gx: new Float64Array(N), gy: new Float64Array(N), size, f: f || 1, sx: 1, sy: 1, k: 400, c: 4, cx, cy: 0, vcx: 0, vcy: 0, th: 0, gnd: 0, hit: 0, grab: null };
  setQ(b); for (let i = 0; i < N; i++) { b.x[i] = cx + b.qx[i]; b.y[i] = y0 + b.qy[i] + REST * size; } b.cy = y0 + REST * size; return b;
}
function setQ(b) { const w = (1 - b.f) / 2, s = b.size, sx = b.sx * s, sy = b.sy * s; for (let i = 0; i < N; i++) { b.qx[i] = mix(Q0[i][0], QM[i][0], w) * sx; b.qy[i] = mix(Q0[i][1], QM[i][1], w) * sy; } b.A0 = AREA * sx * sy * (1 - .06 * (1 - Math.abs(b.f))); }
function step(b, h) {
  const { x, y, vx, vy, qx, qy, gx, gy } = b; let cx = 0, cy = 0, ux = 0, uy = 0;
  for (let i = 0; i < N; i++) { cx += x[i]; cy += y[i]; ux += vx[i]; uy += vy[i]; } cx /= N; cy /= N; ux /= N; uy /= N;
  let sc = 0, ss = 0, I = 1e-9, Lz = 0;
  for (let i = 0; i < N; i++) { const rx = x[i] - cx, ry = y[i] - cy; sc += qx[i] * rx + qy[i] * ry; ss += qx[i] * ry - qy[i] * rx; I += rx * rx + ry * ry; Lz += rx * (vy[i] - uy) - ry * (vx[i] - ux); }
  const th = Math.atan2(ss, sc), co = Math.cos(th), si = Math.sin(th), w = Lz / I, k = b.k, c = b.c, kn = k * .55;
  let A = 0; for (let i = 0; i < N; i++) { const j = i + 1 === N ? 0 : i + 1; A += x[i] * y[j] - x[j] * y[i]; gx[i] = co * qx[i] - si * qy[i]; gy[i] = si * qx[i] + co * qy[i]; } A /= 2;
  const pr = clamp(k * 1.1 * (b.A0 - A) / b.A0, -3 * k, 3 * k) * .9 / b.size, g = b.grab;
  // からだを起こす力（地面にいるときだけ・ゆっくり）
  const up = b.gnd ? -th * 14 - w * 2.5 : -w * .6; let gn = 0, hit = 0;
  for (let i = 0; i < N; i++) {
    const p = i ? i - 1 : N - 1, n = i + 1 === N ? 0 : i + 1, rx = x[i] - cx, ry = y[i] - cy, dx = gx[i] - rx, dy = gy[i] - ry;
    // となりとのばね：もとの曲がり方との差をもどす
    const lx = (x[p] + x[n]) * .5 - x[i] - ((gx[p] + gx[n]) * .5 - gx[i]), ly = (y[p] + y[n]) * .5 - y[i] - ((gy[p] + gy[n]) * .5 - gy[i]);
    const nx = (y[n] - y[p]) * .5, ny = (x[p] - x[n]) * .5;
    let ax = k * dx + kn * lx + pr * nx - c * (vx[i] - ux + w * ry) - ry * up, ay = k * dy + kn * ly + pr * ny - c * (vy[i] - uy - w * rx) + rx * up - G;
    if (g) { const q = g.w[i]; ax += q * (700 * (g.x - g.px) - 30 * vx[i]); ay += q * (700 * (g.y - g.py) - 30 * vy[i]); }
    vx[i] += ax * h; vy[i] += ay * h;
  }
  let mx = 0, my = 0; const fr = b.vcy < -2 || b.vcy > 2 ? 3 : 11, air = 1 - .05 * h;
  if (g) { let X = 0, Y = 0, W = 0; for (let i = 0; i < N; i++) { X += x[i] * g.w[i]; Y += y[i] * g.w[i]; W += g.w[i]; } g.px = X / W; g.py = Y / W; }
  for (let i = 0; i < N; i++) { vx[i] *= air; vy[i] *= air; x[i] += vx[i] * h; y[i] += vy[i] * h; if (y[i] < 0) { if (vy[i] < hit) hit = vy[i]; vy[i] -= y[i] * 16900 * h; if (y[i] < -.09) { y[i] = -.09; if (vy[i] < 0) vy[i] = 0; } vx[i] *= 1 - fr * h; gn++; } mx += x[i]; my += y[i]; }
  b.cx = mx / N; b.cy = my / N; b.vcx = ux; b.vcy = uy; b.th = th; b.gnd = gn; if (hit < b.hit) b.hit = hit; b.sq = A / b.A0;
}
function grabAt(b, X, Y) { const w = new Float64Array(N), r = .34 * b.size; let s = 0; for (let i = 0; i < N; i++) { const d = Math.hypot(b.x[i] - X, b.y[i] - Y); w[i] = Math.exp(-d * d / (2 * r * r)); s += w[i]; } if (s < .8) for (let i = 0; i < N; i++) w[i] *= .8 / (s + 1e-9); let px = 0, py = 0, W = 0; for (let i = 0; i < N; i++) { px += b.x[i] * w[i]; py += b.y[i] * w[i]; W += w[i]; } b.grab = { w, px: px / W, py: py / W, x: X, y: Y }; b.grab.ox = px / W - X; b.grab.oy = py / W - Y; }
function poke(b, X, Y, v) { for (let i = 0; i < N; i++) { const d = Math.hypot(b.x[i] - X, b.y[i] - Y) / b.size, w = Math.exp(-d * d * 5), rx = b.cx - b.x[i], ry = b.cy - b.y[i], l = Math.hypot(rx, ry) + .01; b.vx[i] += rx / l * v * w; b.vy[i] += ry / l * v * w; } }
// 体どうし：相手の体（だ円とみなす）にめりこんだ点を、おし返す
function press(a, b, h) { const rx = 1.02 * b.size, ry = .6 * b.size; for (let i = 0; i < N; i++) { const dx = (a.x[i] - b.cx) / rx, dy = (a.y[i] - b.cy) / ry, d = dx * dx + dy * dy; if (d < 1) { const l = Math.sqrt(d) + .05, nx = dx / l, ny = dy / l; if ((a.vx[i] - b.vcx) * nx + (a.vy[i] - b.vcy) * ny > 1.4) continue; const e = (1 - d) * 80 * h, ux = nx * e, uy = ny * e * (ny > 0 ? .5 : 1); a.vx[i] += ux; a.vy[i] += uy; for (let j = 0; j < N; j++) { b.vx[j] -= ux / N; b.vy[j] -= uy / N; } } } }
const KOF = v => (9 + v * 2.5) ** 2, COF = v => .25 + v * 1.05;   // 実験の目もり → ばねの強さ（1/秒²）・ねばり（1/秒）
function dropRun(k, c, H0) { const b = mkSoft(0, H0, 1, 1); b.k = KOF(k); b.c = COF(c); let t = 0, ph = 0, pk = 0, mn = 9, tr = []; const h = 1 / 480; const base = b.cy - H0;
  for (let n = 0; n < 480 * 4; n++) { step(b, h); t += h; if (!(n % 8)) tr.push(b.cy - base); if (!ph && b.gnd) ph = 1; else if (ph === 1) { mn = Math.min(mn, b.cy); if (b.vcy > 0 && !b.gnd) ph = 2; if (t > 2.5) break; } else if (ph === 2) { if (b.cy - base > pk) pk = b.cy - base; if (b.vcy < 0) break; } }
  return { peak: pk, pct: pk / H0 * 100, min: mn, tr }; }


// ===== 遺伝（GENE）：5組。1＝顕性、0＝潜性。組どうしは独立（設定） =====
const GN = ['赤', '青', 'もよう', 'はずみ', '芽'];
const COL = ['すみれ色', 'もも色', '空色', 'とうめい'], PAT = ['てんてん', 'しま'], BNC = ['ゆったり', 'はずむ'], LEAF = ['まる葉', 'ほそ葉'];
const dom = p => p[0] || p[1], pheno = g => ({ c: dom(g[0]) ? (dom(g[1]) ? 0 : 1) : (dom(g[1]) ? 2 : 3), p: dom(g[2]) ? 0 : 1, b: dom(g[3]) ? 0 : 1, l: dom(g[4]) ? 0 : 1 });
const phId = f => f.c * 8 + f.p * 4 + f.b * 2 + f.l, idPh = i => ({ c: i >> 3, p: i >> 2 & 1, b: i >> 1 & 1, l: i & 1 });
const cross = (a, b, R) => a.map((p, i) => [p[R() < .5 ? 0 : 1], b[i][R() < .5 ? 0 : 1]]);
const gFrom = s => s.split(' ').map(t => [+t[0], +t[1]]);
const pDom = (p, q) => 1 - (2 - p[0] - p[1]) / 2 * ((2 - q[0] - q[1]) / 2);            // 子が顕性になる見こみ
function chance(a, b, want) { let r = 1; if (want.c !== undefined) { const R = pDom(a[0], b[0]), B = pDom(a[1], b[1]); r *= [R * B, R * (1 - B), (1 - R) * B, (1 - R) * (1 - B)][want.c]; }
  for (const [k, i] of [['p', 2], ['b', 3], ['l', 4]]) if (want[k] !== undefined) { const d = pDom(a[i], b[i]); r *= want[k] ? 1 - d : d; } return r; }
const fits = (f, w) => Object.keys(w).every(k => w[k] === f[k]);
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const wantText = w => [w.b !== undefined && (w.b ? 'はずむ' : 'ゆったりした'), w.p !== undefined && PAT[w.p] + 'の', w.l !== undefined && LEAF[w.l] + 'の', w.c !== undefined && (w.c === 3 ? 'とうめいの' : COL[w.c] + 'の')].filter(Boolean).join(' ') + '子';
const frac = p => { if (p <= 0) return '0'; if (p >= 1) return 'かならず'; for (const d of [2, 4, 8, 16, 32, 64, 128, 256, 512, 1024]) { const n = p * d; if (Math.abs(n - Math.round(n)) < 1e-9) return Math.round(n) + '/' + d; } return (p * 100).toFixed(1) + '%'; };


// ===== 絵（DRAW）：光は左上から。体を通った光が、右下と影に色を落とす =====
const HSL = [[266, 66, 64], [344, 88, 70], [200, 88, 58], [158, 34, 88]];
const TINT = { honey: [42, 96, 58], berry: [8, 92, 62], mint: [150, 70, 58] };
const hs = (c, dl, a, ds) => `hsla(${c[0]},${clamp(c[1] + (ds || 0), 0, 100)}%,${clamp(c[2] + dl, 0, 100)}%,${a})`;
const hsl2rgb = ([h, s, l]) => { s /= 100; l /= 100; const f = n => { const k = (n + h / 30) % 12; return l - s * Math.min(l, 1 - l) * Math.max(-1, Math.min(k - 3, 9 - k, 1)); }; return [f(0), f(8), f(4)]; };
const rgb2hsl = ([r, g, b]) => { const M = Math.max(r, g, b), m = Math.min(r, g, b), l = (M + m) / 2, d = M - m; if (!d) return [0, 0, l * 100]; const s = d / (1 - Math.abs(2 * l - 1)); let h = M === r ? (g - b) / d % 6 : M === g ? (b - r) / d + 2 : (r - g) / d + 4; return [(h * 60 + 360) % 360, s * 100, l * 100]; };
function bodyCol(c, food, amt) { if (!food || amt < .02) return HSL[c]; const a = hsl2rgb(HSL[c]), b = hsl2rgb(TINT[food]), t = amt * .6; return rgb2hsl(a.map((v, i) => v * (1 - t) + b[i] * t)); }
const glow = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,252,225,1)'); g.addColorStop(.18, 'rgba(255,236,160,.95)'); g.addColorStop(.45, 'rgba(255,214,110,.32)'); g.addColorStop(1, 'rgba(255,205,90,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return c; })();
// ぼかした丸は、色ごとに1回だけ作って使い回す
const dots = new Map(); function dot(kind, col, al) { const q = col.map(v => Math.round(v / 4) * 4), k = kind + q; let c = dots.get(k); if (c) return c; if (dots.size > 160) dots.clear(); c = document.createElement('canvas'); c.width = c.height = 96; const x = c.getContext('2d'), g = x.createRadialGradient(48, 48, kind === 'd' ? 8 : 0, 48, 48, 48);
  if (kind === 'd') { g.addColorStop(0, hs(q, 0, al)); g.addColorStop(.62, hs(q, 0, al * .8)); g.addColorStop(1, hs(q, 0, 0)); } else if (kind === 'n') { g.addColorStop(0, hs(q, -6, al)); g.addColorStop(1, hs(q, -14, 0)); } else { g.addColorStop(0, hs(q, 14, al, 14)); g.addColorStop(.5, hs(q, 4, al / 2, 14)); g.addColorStop(1, hs(q, 0, 0)); }
  x.fillStyle = g; x.fillRect(0, 0, 96, 96); dots.set(k, c); return c; }
const seedsOf = id => { const R = rng(id * 7919 + 13), o = []; let n = 0; while (o.length < 9 && n++ < 400) { const x = (R() * 2 - 1) * .92, y = (R() * 2 - 1) * .42 + (x > .3 ? .06 : -.02); if (o.every(q => Math.hypot(q[0] - x, q[1] - y) > .29) && !(x > .28 && y > -.12)) o.push([x, y, .05 + R() * .05, R() * 6]); } return o; };
const px = new Float64Array(N), py = new Float64Array(N);
function pathOf(c) { c.beginPath(); c.moveTo((px[N - 1] + px[0]) / 2, (py[N - 1] + py[0]) / 2); for (let i = 0; i < N; i++) { const n = i + 1 === N ? 0 : i + 1; c.quadraticCurveTo(px[i], py[i], (px[i] + px[n]) / 2, (py[i] + py[n]) / 2); } c.closePath(); }
function affine(b) { let a = 0, d = 0, e = 0, f = 0, qa = 0, qb = 0, qd = 0; const w = (1 - b.f) / 2; for (let i = 0; i < N; i++) { const ux = mix(Q0[i][0], QM[i][0], w), uy = mix(Q0[i][1], QM[i][1], w), X = b.x[i] - b.cx, Y = b.y[i] - b.cy; a += X * ux; d += X * uy; e += Y * ux; f += Y * uy; qa += ux * ux; qb += ux * uy; qd += uy * uy; } const D = qa * qd - qb * qb; return [(a * qd - d * qb) / D, (d * qa - a * qb) / D, (e * qd - f * qb) / D, (f * qa - e * qb) / D]; }
// 影：体の形を地面にたおし、まん中に、体を通った色を落とす
function drawShadow(c, b, X, Y, s, col, night, flat) {
  const kx = flat ? .2 : night ? .1 : .95, ky = flat ? .06 : night ? .05 : .3; for (let i = 0; i < N; i++) { px[i] = X + (b.x[i] - b.cx + b.y[i] * kx) * s; py[i] = Y + b.y[i] * ky * s + (b.x[i] - b.cx) * .02 * s; }
  let mnx = 1e9, mxx = -1e9, mxy = -1e9, mny = 1e9; for (let i = 0; i < N; i++) { mnx = Math.min(mnx, px[i]); mxx = Math.max(mxx, px[i]); mxy = Math.max(mxy, py[i]); mny = Math.min(mny, py[i]); }
  const lift = clamp(b.cy / 3, 0, .7), cx = (mnx + mxx) / 2, cy = (mny + mxy) / 2 + .03 * s, rx = (mxx - mnx) / 2, ry = Math.max(.13 * s, (mxy - mny) / 2 + .06 * s);
  c.globalAlpha = (night ? .7 : 1) * (1 - lift); c.drawImage(dot('d', [150, 60, 10], .42), cx - rx * 1.16, cy - ry * 1.16, rx * 2.32, ry * 2.32);
  c.globalAlpha = (night ? .6 : 1) * (1 - lift); c.drawImage(dot('c', col, .85), cx + rx * (.16 - .74), cy - ry * .74, rx * 1.48, ry * 1.48); c.globalAlpha = 1;
}
function leafShape(c, l, w) { c.beginPath(); c.moveTo(0, 0); c.bezierCurveTo(w, -l * .25, w * .9, -l * .8, 0, -l); c.bezierCurveTo(-w * .9, -l * .8, -w, -l * .25, 0, 0); }
function drawBody(c, b, X, Y, s, o) {
  const { col, ph, night, seeds, t, face, fed, leafA } = o, A = affine(b), U = s, cyS = Y - b.cy * s, clear = ph.c === 3;
  const P = (qx, qy) => [X + (A[0] * qx + A[1] * qy) * U, cyS - (A[2] * qx + A[3] * qy) * U], w = b.size, f = b.f;
  // 芽（体のうしろから生える）
  const lp = P(-.08 * f, .74 - REST), upx = A[1], upy = A[3], an = Math.atan2(upx, upy) + (leafA || 0);
  c.save(); c.translate(lp[0], lp[1]); c.rotate(an); const ls = U * w; c.strokeStyle = '#4d8a3a'; c.lineWidth = .055 * ls; c.lineCap = 'round'; c.beginPath(); c.moveTo(0, .12 * ls); c.quadraticCurveTo(.02 * ls, -.08 * ls, 0, -.2 * ls); c.stroke(); c.translate(0, -.18 * ls);
  for (const d of [-1, 1]) { c.save(); if (ph.l) { c.rotate(d * .62 + (leafA || 0) * .5); c.beginPath(); c.moveTo(-.03 * ls, 0); c.quadraticCurveTo(d * .16 * ls - .05 * ls, -.42 * ls, d * .30 * ls, -.62 * ls); c.quadraticCurveTo(d * .02 * ls, -.42 * ls, .035 * ls, 0); c.closePath(); c.fillStyle = d < 0 ? '#a9d86a' : '#6fb04a'; c.fill(); c.strokeStyle = 'rgba(40,90,30,.55)'; c.lineWidth = .016 * ls; c.stroke(); }
    else { c.rotate(d * .95 + (leafA || 0) * .4); leafShape(c, .36 * ls, .19 * ls); c.fillStyle = d < 0 ? '#a5dc78' : '#63ad4c'; c.fill(); c.strokeStyle = 'rgba(40,90,30,.5)'; c.lineWidth = .016 * ls; c.stroke(); c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -.29 * ls); c.stroke(); c.fillStyle = 'rgba(255,255,255,.45)'; c.beginPath(); c.ellipse(-.06 * ls, -.2 * ls, .03 * ls, .08 * ls, .2, 0, TAU); c.fill(); } c.restore(); }
  if (fed > 0) { const r = .15 * ls * Math.min(1, fed); c.translate(0, -.1 * ls); for (let i = 0; i < 5; i++) { c.save(); c.rotate(i * TAU / 5 + .3); c.fillStyle = '#fff7fb'; c.beginPath(); c.ellipse(0, -r * .72, r * .42, r * .62, 0, 0, TAU); c.fill(); c.strokeStyle = 'rgba(200,120,150,.4)'; c.lineWidth = .8; c.stroke(); c.restore(); } c.fillStyle = '#ffc93c'; c.beginPath(); c.arc(0, 0, r * .36, 0, TAU); c.fill(); }
  c.restore();
  for (let i = 0; i < N; i++) { px[i] = X + (b.x[i] - b.cx) * s; py[i] = Y - b.y[i] * s; }
  let L = 1e9, R = -1e9, T = 1e9, B = -1e9; for (let i = 0; i < N; i++) { if (px[i] < L) L = px[i]; if (px[i] > R) R = px[i]; if (py[i] < T) T = py[i]; if (py[i] > B) B = py[i]; } const bw = R - L, bh = B - T;
  if (night) { c.globalCompositeOperation = 'lighter'; c.drawImage(dot('n', col, .26), X - bw, cyS - bw, bw * 2, bw * 2); c.globalCompositeOperation = 'source-over'; }
  c.save(); pathOf(c); c.clip();
  // 1 体の色：光が入る左上は明るくうすく、中はこく、右下へぬける光で明るい
  let g = c.createLinearGradient(L + bw * .15, T, R - bw * .1, B); const al = night ? (clear ? .4 : .72) : clear ? .3 : .64; g.addColorStop(0, hs(col, 12, al)); g.addColorStop(.42, hs(col, clear ? -4 : -9, al + .06, 4)); g.addColorStop(1, hs(col, 8, al + .04, 12)); if (!night) { c.fillStyle = `rgba(255,255,255,${clear ? .22 : .5})`; c.fillRect(L - 2, T - 2, bw + 4, bh + 4); } c.fillStyle = g; c.fillRect(L - 2, T - 2, bw + 4, bh + 4);
  // 2 ぬけた光が集まる所
  g = c.createRadialGradient(R - bw * .3, B - bh * .22, 0, R - bw * .3, B - bh * .22, bw * .46); g.addColorStop(0, night ? hs(col, 16, .7, 20) : `hsla(${col[0]},100%,${clear ? 97 : 84}%,.85)`); g.addColorStop(1, hs(col, 18, 0, 20)); c.fillStyle = g; c.fillRect(L, T, bw, bh);
  // 3 中のもの：体といっしょに、のびちぢみする
  c.save(); c.transform(A[0] * U, -A[2] * U, -A[1] * U * -1, -A[3] * U, X, cyS);
  if (ph.p) { for (let k = 0; k < 4; k++) { const x0 = (-.78 + k * .4) * f + Math.sin(t * .9 + k) * .012; c.beginPath(); c.moveTo(x0 - .07, .75); c.quadraticCurveTo(x0 + .16 * f - .07, 0, x0 - .07, -.75); c.lineTo(x0 + .09, -.75); c.quadraticCurveTo(x0 + .16 * f + .11, 0, x0 + .09, .75); c.closePath(); c.fillStyle = k % 2 ? hs(col, clear ? -30 : -20, .5, 10) : hs(col, clear ? -24 : 26, .62); c.fill(); } }
  if (seeds) { c.globalCompositeOperation = night ? 'lighter' : 'source-over'; const n = ph.p ? 4 : seeds.length; for (let i = 0; i < n; i++) { const q = seeds[i], r = q[2] * (ph.p ? 1.4 : 2.9), y = q[1] + Math.sin(t * 1.1 + q[3]) * .025, x = q[0] * f; if (!ph.p) { c.fillStyle = clear ? 'rgba(226,160,30,.55)' : 'rgba(255,250,225,.5)'; c.beginPath(); c.arc(x, y, q[2] * 1.05, 0, TAU); c.fill(); } c.globalAlpha = night ? .72 : .92; c.drawImage(glow, x - r, y - r, r * 2, r * 2); c.globalAlpha = 1; } }
  c.restore();
  // 4 ふち：うすい所ほど明るい。下は草の照り返し
  c.lineJoin = 'round'; pathOf(c); if (!o.lite) { c.strokeStyle = hs(col, 24, .34, 10); c.lineWidth = .3 * s * w; c.stroke(); } c.strokeStyle = hs(col, 32, .55, 10); c.lineWidth = .13 * s * w; c.stroke();
  g = c.createLinearGradient(0, B - bh * .3, 0, B); g.addColorStop(0, 'rgba(120,190,90,0)'); g.addColorStop(1, night ? 'rgba(60,110,120,.3)' : 'rgba(150,215,100,.36)'); c.fillStyle = g; c.fillRect(L, B - bh * .3, bw, bh * .3);
  c.restore();
  pathOf(c); c.strokeStyle = clear ? 'rgba(90,140,125,.75)' : hs(col, -24, .72); c.lineWidth = Math.max(.9, .028 * s * w); c.stroke();
  // 5 つや：左上の光。体の形にそって曲がる
  c.lineCap = 'round'; const inx = (i, k) => px[i] + (X - px[i]) * k, iny = (i, k) => py[i] + (cyS - py[i]) * k; const back = f > 0 ? [13, 12, 11] : [13, 12, 11];
  let top = 0; for (let i = 1; i < N; i++) if (px[i] * .55 + py[i] < px[top] * .55 + py[top]) top = i; const i1 = (top + 1) % N, i0 = (top + N - 1) % N; c.strokeStyle = `rgba(255,255,255,${night ? .5 : .92})`; c.lineWidth = .1 * s * w; c.beginPath(); c.moveTo(inx(i0, .2), iny(i0, .2)); c.quadraticCurveTo(inx(top, .16), iny(top, .16), inx(i1, .22), iny(i1, .22)); c.stroke();
  const i2 = (top + 2) % N; c.fillStyle = `rgba(255,255,255,${night ? .45 : .85})`; c.beginPath(); c.arc(mix(inx(i1, .22), inx(i2, .26), .9), mix(iny(i1, .22), iny(i2, .26), .9), .05 * s * w, 0, TAU); c.fill();
  // 6 顔：種のような小さな目
  const e1 = P(.44 * f, .62 - REST), e2 = P(.86 * f, .60 - REST), m = P(.66 * f, .45 - REST), ez = s * w, dk = clear ? '#29493f' : `hsl(${col[0]},55%,17%)`; c.fillStyle = dk; c.strokeStyle = dk; c.lineCap = 'round';
  for (const e of [e1, e2]) if (face === 'joy' || o.blink) { c.lineWidth = .05 * ez; c.beginPath(); if (face === 'joy') c.arc(e[0], e[1] + .04 * ez, .085 * ez, Math.PI * 1.1, Math.PI * 1.9); else { c.moveTo(e[0] - .07 * ez, e[1]); c.lineTo(e[0] + .07 * ez, e[1]); } c.stroke(); }
  else { const q = face === 'wow' ? 1.25 : 1; c.beginPath(); c.ellipse(e[0], e[1], .062 * ez * q, .092 * ez * q, 0, 0, TAU); c.fill(); c.fillStyle = '#fff'; c.beginPath(); c.arc(e[0] - .02 * ez, e[1] - .04 * ez, .024 * ez, 0, TAU); c.fill(); c.fillStyle = dk; }
  c.lineWidth = .035 * ez; c.beginPath(); if (face === 'wow') c.ellipse(m[0], m[1], .035 * ez, .05 * ez, 0, 0, TAU); else c.arc(m[0], m[1] - .03 * ez, .05 * ez, .15 * Math.PI, .85 * Math.PI); c.stroke();
}
// 図かんなどの小さな絵
function mini(cv, ph, o) { o = o || {}; if (VW.mini?.(cv, ph, o)) return; const w = o.w || 84, h = o.h || 60, D = 2; cv.width = w * D; cv.height = h * D; const c = cv.getContext('2d'); c.scale(D, D); const b = mkSoft(0, 0, 1, o.f || 1), s = w / 2.75; if (o.sq) { b.sx = 1 + o.sq * .1; b.sy = 1 - o.sq * .1; }
  if (o.hide) { for (let i = 0; i < N; i++) { px[i] = w / 2 + b.x[i] * s; py[i] = h - 6 - b.y[i] * s; } pathOf(c); c.fillStyle = '#d6c8a6'; c.fill(); c.fillStyle = '#a08d62'; c.font = `900 ${h * .34}px sans-serif`; c.textAlign = 'center'; c.fillText('？', w / 2, h - h * .24); return; }
  const col = o.col || HSL[ph.c]; if (!o.nosh) drawShadow(c, b, w / 2 - .1 * s, h - 7, s * .94, col, 0, 1); drawBody(c, b, w / 2, h - 6, s, { col, ph, night: 0, seeds: o.plain ? null : seedsOf(o.seed || 5), t: 0, face: o.face || (ph.b ? 'joy' : ''), fed: 0 }); }


// ===== 牧場（FARM） =====
const KEY = 'slime-bokujou-v1', FMAX = 24, KIDS = 3, PAR = [4, 5, 10];
const DECO = [['花だん', 2], ['きのこ', 5], ['小さな池', 9], ['木のベンチ', 14], ['ランタン', 20], ['葉っぱのかさ', 27], ['風車', 35], ['星の望遠鏡', 45]];
const WHO = ['絵かきさん', '船の番人', 'パン屋さん', '星の学者さん', '森の郵便屋さん', '花屋さん', '時計台の番人', 'となり村の子'];
const S = { mem: [], hill: [], zu: {}, star: 0, done: 0, best: [0, 0, 0], lv: 0, nid: 1, req: null, n: 0, deco: {}, sky: 0, rain: 0, temp: 20, seen: 0, won: 0, last: '' };
const VW = g, cvs = { scrollIntoView: o => $('view3d').scrollIntoView(o) }; let lite = 0, W = 335, HH = 362, dpr = 2, U = 27, now = 0, tool = 'hand', slot = [null, null], bg = null, fg = null, bgKey = '', drops = [], parts = [], foods = [], meet = null, cam = { z: 1, x: 0, y: 0, tz: 1 }, drag = null, ticks = 0, simMs = 0, drawMs = 0, kbd = 0;
const gy = z => HH * (.44 + .47 * z), sz = z => .62 + .45 * z, wx = () => W / U;
const START = ['11 00 10 11 10', '00 11 11 10 11', '10 10 10 10 10', '10 00 00 11 10', '10 11 11 00 00', '00 10 10 11 11'];
function newMem(g, x, z, size, par) { return { id: S.nid++, g, ph: pheno(g), x, z, size, par: par || null, kr: g.map(p => p[0] + p[1] === 0 ? 2 : 0), food: '', fa: 0, fed: 0, born: S.n }; }
function wake(m) { m.b = mkSoft(m.x, 0, m.size, Math.random() < .5 ? 1 : -1); m.tf = m.b.f; m.next = now + .4 + Math.random() * 2.5; m.st = 'idle'; m.bl = Math.random() * 4; m.la = 0; m.lv = 0; m.seeds = seedsOf(m.id); m.joy = 0; m.wow = 0; m.tz = m.z; return m; }
// 分かったこと：潜性の親や子がいれば、かくし持つ遺伝子が分かる（kr 0=? 1=かくし持つ 2=潜性どうし 3=顕性どうし）
function learn(kid, a, b) { for (let i = 0; i < 5; i++) { if (kid.kr[i] === 2) { for (const p of [a, b]) if (p.kr[i] === 0) p.kr[i] = 1; } else if (a.kr[i] === 2 || b.kr[i] === 2) kid.kr[i] = 1; else if (a.kr[i] === 3 && b.kr[i] === 3) kid.kr[i] = 3; } }
const poss = m => m.g.map((p, i) => m.kr[i] === 0 ? [[1, 1], [1, 0]] : [p]);
function range(a, b, w) { let lo = 1, hi = 1; const pa = poss(a), pb = poss(b), one = (i, d) => { let l = 1, h = 0; for (const p of pa[i]) for (const q of pb[i]) { const v = d ? pDom(p, q) : 1 - pDom(p, q); l = Math.min(l, v); h = Math.max(h, v); } lo *= l; hi *= h; };
  if (w.c !== undefined) { one(0, w.c < 2); one(1, w.c % 2 === 0); } if (w.p !== undefined) one(2, !w.p); if (w.b !== undefined) one(3, !w.b); if (w.l !== undefined) one(4, !w.l); return [lo, hi]; }
// 頼まれごとを作る：いまの牧場から、ちょうどよい見こみのものを選ぶ
function pickReq(mem, lv, R, last) { const box = [[.24, .57], [.09, .2], [.03, .08]][lv], nk = [[1, 2], [2, 2], [3, 4]][lv], all = [], K = ['c', 'p', 'b', 'l'], dims = { c: 4, p: 2, b: 2, l: 2 };
  for (let s = 1; s < 16; s++) { const ks = K.filter((_, i) => s >> i & 1); if (ks.length < nk[0] || ks.length > nk[1]) continue; let L = [{}]; for (const k of ks) L = L.flatMap(o => [...Array(dims[k])].map((_, v) => ({ ...o, [k]: v }))); all.push(...L); }
  const sc = all.map(w => { let m = 0; for (let i = 0; i < mem.length; i++) for (let j = i + 1; j < mem.length; j++) { const v = chance(mem[i].g, mem[j].g, w); if (v > m) m = v; } return { w, m }; }).filter(o => JSON.stringify(o.w) !== last && o.m > 0);
  let ok = sc.filter(o => o.m >= box[0] && o.m <= box[1]); if (!ok.length) { const c = (box[0] + box[1]) / 2; sc.sort((a, b) => Math.abs(Math.log(a.m / c)) - Math.abs(Math.log(b.m / c))); ok = sc.slice(0, 4); }
  const nov = ok.filter(o => !mem.some(m => fits(m.ph, o.w))); if (nov.length) ok = nov; return ok[Math.floor(R() * ok.length)]; }
function newReq(first) { const r = first ? { w: { c: 0 }, m: 1 } : pickReq(S.mem, S.lv, Math.random, S.last); S.req = { w: r.w, who: WHO[Math.floor(Math.random() * WHO.length)] }; S.last = JSON.stringify(r.w); S.n = 0; S.won = 0; showReq(); save(); }
function save() { if (VW.quiet) return; try { const pk = m => ({ id: m.id, g: m.g, x: +m.x.toFixed(2), z: +m.z.toFixed(2), size: +m.size.toFixed(2), kr: m.kr, fed: m.fed }); localStorage.setItem(KEY, JSON.stringify({ ...S, mem: S.mem.map(pk), hill: S.hill.map(pk) })); } catch (e) { } }
function load() { try { const d = JSON.parse(localStorage.getItem(KEY)); if (!d || !d.mem || d.mem.length < 2) return false; Object.assign(S, d); const un = m => ({ ...m, ph: pheno(m.g), par: null, food: '', fa: 0, born: -1 }); S.mem = d.mem.map(m => wake(un(m))); S.hill = d.hill.map(un); return !!S.req; } catch (e) { return false; } }
function fresh() { const k = { lv: S.lv }; Object.assign(S, { mem: [], hill: [], zu: {}, star: 0, done: 0, best: [0, 0, 0], nid: 1, n: 0, deco: {}, sky: 0, rain: 0, temp: 20, seen: 0, won: 0, last: '' }, k); const w = wx(); START.forEach((g, i) => S.mem.push(wake(newMem(gFrom(g), w * [.3, .68, .17, .84, .5, .33][i], [.62, .66, .2, .28, .05, .97][i], 1)))); for (const m of S.mem) S.zu[phId(m.ph)] = 1; }
// ----- 音 -----
const tone = (f, d, v, type, f2, at) => VW.tone?.(f, d, v, type, f2, at);
const sPoke = m => { const f = 330 / m.b.size; tone(f, .22, .16, 'sine', f * 1.7); tone(f * 1.02, .3, .07, 'triangle', f * .7, .07); }, sLand = (m, v) => tone(150 / m.b.size, .12, clamp(v / 60, .01, .09), 'sine', 85), sBorn = i => [784, 988, 1175].forEach((f, k) => tone(f * (1 + i * .06), .4, .06, 'sine', 0, k * .07)), sWin = () => [523, 659, 784, 1047, 1319].forEach((f, k) => tone(f, .55, .1, 'triangle', 0, k * .1));
// ----- 動き -----
function props(m) { const T = S.temp, r = m.ph.b, wet = S.rain ? 1 : 0; let w = r ? 25 : 15.5, c = r ? 1.1 : 5; w *= Math.pow(2, (20 - T) / 26); if (wet) w *= .88; if (m.fa > 0) { if (m.food === 'mint') w *= 1 + .35 * m.fa; if (m.food === 'honey') c *= 1 + 1.6 * m.fa; if (m.food === 'berry') w *= 1 - .16 * m.fa; } m.b.k = w * w; m.b.c = c; return m.size * (wet ? 1.1 : 1) * (.94 + .06 * clamp(T / 20, .6, 1.5)); }
function hop(m, dir, zdir, pw) { m.st = 'crouch'; m.ct = .2; m.jx = dir; m.jz = zdir; m.jp = pw || 1; if (dir) m.tf = dir > 0 ? 1 : -1; }
function update(dt) {
  now += dt; const sub = 8, h = dt / sub, M = S.mem, w = wx();
  for (const m of M) { const b = m.b, want = props(m); if (m.size < 1) { m.size = Math.min(1, m.size + dt * (m.size < .8 ? .07 : .02)); } b.size += (want - b.size) * Math.min(1, dt * 4); if (m.fa > 0) m.fa = Math.max(0, m.fa - dt / 70);
    b.f += clamp(m.tf - b.f, -dt * 5, dt * 5); m.joy = Math.max(0, m.joy - dt); m.wow = Math.max(0, m.wow - dt);
    let sy = 1 + Math.sin(now * 2 + m.id) * .015; if (m.st === 'crouch') { m.ct -= dt; sy = .84; if (m.ct <= 0) { m.st = 'air'; m.at = 0; sy = 1.1; const v = (m.ph.b ? 5.6 : 4) * m.jp; for (let i = 0; i < N; i++) { b.vy[i] += v; b.vx[i] += m.jx * 1.7; } } } else if (m.st === 'air') { m.at += dt; sy = m.at < .16 ? 1.12 : 1; if (!m.b.grab) m.z = clamp(m.z + m.jz * dt * .32, 0, 1); if (m.at > .3 && b.gnd) { m.st = 'idle'; m.jz = 0; m.next = Math.max(m.next, now + .8 + Math.random() * 3.4); } if (m.at > 3) m.st = 'idle'; }
    b.sy += (sy - b.sy) * Math.min(1, dt * 22); b.sx = 1 / b.sy; setQ(b);
    // 行き先を決める
    if (!b.grab && m.st === 'idle' && b.gnd && now > m.next && !(meet && (meet.a === m || meet.b === m))) { const fo = foods.length && foods.reduce((a, q) => { const d = Math.hypot(q.x - b.cx, (q.z - m.z) * 6); return d < a.d ? { d, q } : a; }, { d: 5.5 }).q; if (fo) { const dx = fo.x - b.cx, dz = fo.z - m.z; if (Math.abs(dx) < 1.15 && Math.abs(dz) < .13) eat(m, fo); else { hop(m, clamp(dx, -1, 1), clamp(dz * 9, -1, 1), .85); m.next = now + .15; } } else { let bs = -1, dx = 0, dz = 0; for (let k = 0; k < 5; k++) { const ex = Math.random() * 2 - 1, ez = Math.random() * 2 - 1, X = b.cx + ex * 1.5, Z = m.z + ez * .16; if (X < 1.1 || X > w - 1.1 || Z < 0 || Z > .96) continue; let d = 3; for (const o of M) if (o !== m) d = Math.min(d, Math.hypot(o.b.cx - X, (o.z - Z) * 9)); if (d > bs) { bs = d; dx = ex; dz = ez; } } hop(m, dx, dz, .7 + Math.random() * .4); m.next = now + 1.5 + Math.random() * 4; } }
    m.la += m.lv * dt; m.lv += (-m.la * 90 - m.lv * 5 - (b.vcx - (m.pvx || 0)) * 5) * dt * 1; m.la = clamp(m.la, -.9, .9); m.pvx = b.vcx; b.hit = 0; }
  const near = []; for (let i = 0; i < M.length; i++) for (let j = i + 1; j < M.length; j++) { const a = M[i], b = M[j], dz = Math.abs(a.z - b.z), dx = Math.abs(a.b.cx - b.b.cx); if (dx < 2.4 && dz < .1) near.push(a.b, b.b); if (dx < 1.9 && dz < .1 && !a.b.grab && !b.b.grab && !(meet && (meet.a === a || meet.b === a))) { const s = (a.z < b.z || (a.z === b.z && a.id < b.id) ? -1 : 1) * dt * .05; a.z = clamp(a.z + s, 0, 1); b.z = clamp(b.z - s, 0, 1); } }
  for (let s = 0; s < sub; s++) { for (let i = 0; i < near.length; i += 2) { press(near[i], near[i + 1], h); press(near[i + 1], near[i], h); } for (const m of M) step(m.b, h); }
  for (const m of M) { const b = m.b; if (b.cx < .9) for (let i = 0; i < N; i++) b.vx[i] += (0.9 - b.cx) * 30 * dt; if (b.cx > w - .9) for (let i = 0; i < N; i++) b.vx[i] -= (b.cx - w + .9) * 30 * dt; if (!(Math.abs(b.cx) < 200) || !(Math.abs(b.cy) < 60)) { m.x = w / 2; const f = b.f; m.b = mkSoft(w / 2, .5, m.size, f); } m.x = b.cx; if (b.hit < -4.5) { sLand(m, -b.hit); if (b.hit < -7) puff(m); } }
  // 食べもの・粒・生まれる露
  for (const q of foods) { q.y = Math.max(0, q.y - q.v * dt); q.v += 16 * dt; q.t += dt; } foods = foods.filter(q => q.n > 0 && q.t < 25);
  for (const p of parts) { p.t += dt; p.x += p.vx * dt; p.y += p.vy * dt; p.vy += (p.g || 0) * dt; } parts = parts.filter(p => p.t < p.l); if (parts.length > 170) parts.splice(0, parts.length - 170);
  if (meet) meetStep(dt); if (S.rain && !CALM && ticks % 2 === 0) parts.push({ k: 'rip', x: Math.random() * W, y: gy(Math.random()), vx: 0, vy: 0, t: 0, l: .5 });
  if (S.sky === 2 && ticks % 14 === 0) parts.push({ k: 'fly', x: Math.random() * W, y: HH * (.35 + Math.random() * .6), vx: (Math.random() - .5) * 14, vy: -5 - Math.random() * 6, t: 0, l: 3.2 });
  cam.z += (cam.tz - cam.z) * Math.min(1, dt * 4); ticks++; if (ticks % 240 === 0) save();
}
const scr = (m, y) => [m.b.cx * U, gy(m.z) - (y || 0) * U * sz(m.z)];
function puff(m) { VW.fx?.('puff', m); const p = scr(m, 0); for (let i = 0; i < 5; i++) parts.push({ k: 'dew', x: p[0] + (Math.random() - .5) * 46, y: p[1], vx: (Math.random() - .5) * 60, vy: -40 - Math.random() * 40, g: 260, t: 0, l: .45 }); }
function star(x, y, n, col) { for (let i = 0; i < n; i++) { const a = Math.random() * TAU, v = 30 + Math.random() * 110; parts.push({ k: 'pet', x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 50, g: 90, t: 0, l: 1 + Math.random() * .9, c: col || ['#ffd766', '#ff9db4', '#8fd6ff', '#fff'][i % 4], r: Math.random() * 6 }); } }
function eat(m, q) { VW.fx?.('eat', m, q.k); q.n--; m.food = q.k; m.fa = 1; m.fed = (m.fed || 0) + 1; m.size = Math.min(1, m.size + .3); m.joy = 1.4; for (let i = 0; i < N; i++) m.b.vy[i] += 1.6; m.next = now + 1.6; const p = scr(m, 1); star(p[0], p[1], 5, hs(TINT[q.k], 10, 1)); tone(520, .1, .1, 'triangle', 700); tone(700, .12, .08, 'triangle', 900, .1); }
// ----- 会わせる -----
const adult = m => m.size >= .74;
function doMeet(a, b) { if (meet || !a || !b || a === b || S.won) return false; if (!adult(a) || !adult(b)) { tip('まだ小さい子です。えさをあげると、すぐ大きくなるよ。'); return false; } const w = wx(), mx = clamp((a.b.cx + b.b.cx) / 2, 2.2, w - 2.2), z = clamp((a.z + b.z) / 2, .15, .85); if (a.b.cx > b.b.cx) [a, b] = [b, a]; meet = { a, b, t: 0, x: mx, z, ph: 0, kids: [] }; slot = [a, b]; a.tf = 1; b.tf = -1; hideWin(); refreshPair(); tip('草の露に、光のたねが 1つずつ…'); return true; }
function meetStep(dt) { const M = meet; M.t += dt; const pull = (m, x) => { m.z += (M.z - m.z) * Math.min(1, dt * 6); const d = x - m.b.cx; for (let i = 0; i < N; i++) m.b.vx[i] += clamp(d * 26 - m.b.vcx * 7, -40, 40) * dt; m.joy = .3; m.next = now + 1; };
  if (M.ph < 2) { pull(M.a, M.x - 1.02); pull(M.b, M.x + 1.02); } if (M.ph === 0 && (M.t > .75 && M.a.b.gnd && M.b.b.gnd || M.t > 2.2)) { M.ph = 1; M.t = 0; for (const m of [M.a, M.b]) { const p = scr(m, .5); for (let i = 0; i < 9; i++) parts.push({ k: 'seed', x0: p[0], y0: p[1], i: i % KIDS, t: -i * .05, l: .75, x: p[0], y: p[1], vx: 0, vy: 0, c: HSL[m.ph.c] }); } tone(440, .5, .06, 'sine', 880); }
  if (M.ph === 1 && M.t > 1.15) { M.ph = 2; M.t = 0; S.n++; for (let i = 0; i < KIDS; i++) M.kids.push(cross(M.a.g, M.b.g, Math.random)); }
  if (M.ph === 2) { const i = M.kids.length - 1; if (M.t > .24 && i >= 0) { M.t = 0; const g = M.kids.pop(), k = i, m = newMem(g, clamp(M.x + (k - 1) * 1.25, 1, wx() - 1), clamp(M.z + .17, 0, 1), .5, [M.a.id, M.b.id]); room(); S.mem.push(wake(m)); m.b.f = m.tf = k ? -1 : 1; for (let q = 0; q < N; q++) { m.b.vy[q] = 4.5; m.b.vx[q] = (k - 1) * .6; } learn(m, M.a, M.b); m.nw = 1; VW.fx?.('born', m); const id = phId(m.ph), isN = !S.zu[id]; S.zu[id] = (S.zu[id] || 0) + 1; const p = scr(m, .4); star(p[0], p[1], 7, hs(HSL[m.ph.c], 14, 1)); sBorn(k); (M.out = M.out || []).push({ m, isN }); } if (i < 0 && M.t > .5) finishMeet(); } }
function finishMeet() { const M = meet, o = M.out; meet = null; hop(M.a, -.8, -.9, .8); hop(M.b, .8, -.9, .8); const hit = o.find(q => fits(q.m.ph, S.req.w)); $('askN').textContent = S.n + '回'; if (hit) win(hit.m); else { const nw = o.filter(q => q.isN).length, best = o.reduce((a, q) => Math.max(a, Object.keys(S.req.w).filter(k => S.req.w[k] === q.m.ph[k]).length), 0), need = Object.keys(S.req.w).length; tip(o.map(q => COL[q.m.ph.c]).join('・') + ' が生まれた！' + (nw ? ` 図かんに ${nw}しゅるい ふえたよ。` : best === need - 1 && need > 1 ? ' おしい、あと1つ！' : '')); } refreshPair(); refreshAll(); save(); }
function room() { while (S.mem.length >= FMAX) { const cnt = {}; for (const m of S.mem) cnt[phId(m.ph)] = (cnt[phId(m.ph)] || 0) + 1; const c = S.mem.filter(m => !slot.includes(m) && !(drag && drag.m === m) && !(meet && (meet.a === m || meet.b === m || (meet.out || []).some(q => q.m === m)))).sort((a, b) => cnt[phId(b.ph)] - cnt[phId(a.ph)] || a.id - b.id)[0]; S.mem.splice(S.mem.indexOf(c), 1); S.hill.push(c); if (S.hill.length > 40) S.hill.shift(); } }
const starsOf = (n, lv) => n <= PAR[lv] ? 3 : n <= PAR[lv] * 2 ? 2 : 1;
function win(m) { VW.fx?.('win', m); const st = starsOf(S.n, S.lv); S.won = 1; S.star += st; S.done++; if (!S.best[S.lv] || S.n < S.best[S.lv]) S.best[S.lv] = S.n; m.star = 1; m.joy = 6; hop(m, 0, 0, 1.6); const p = scr(m, .5); star(p[0], p[1], CALM ? 12 : 46); sWin(); if (!CALM) { cam.tz = 1.22; cam.x = p[0]; cam.y = p[1]; setTimeout(() => cam.tz = 1, 1900); }
  const got = DECO.filter((d, i) => S.star >= d[1] && S.deco[i] === undefined); DECO.forEach((d, i) => { if (S.star >= d[1] && S.deco[i] === undefined) S.deco[i] = 1; }); const el = $('sbWin'); el.innerHTML = `<b>会えた！</b><span>${'★'.repeat(st)}${'☆'.repeat(3 - st)}</span><small>${S.n}回で ${wantText(S.req.w)}</small>${got.length ? '<br><small>かざり「' + got[0][0] + '」が ふえた</small>' : ''}`; el.hidden = false; tip(st === 3 ? 'みごと！ よろこんでくれたよ。' : 'ありがとう！ よろこんでくれたよ。'); $('bNext').hidden = false; $('bMeet').hidden = true; if (window.ShareCounter) { } }
function hideWin() { $('sbWin').hidden = true; }
function draw() { }
// ----- 画面の表示 -----
let tipT = 0; function tip(t) { if (VW.mute) return; $('sbTip').textContent = t; $('sbTip').hidden = !t; clearTimeout(tipT); tipT = setTimeout(() => $('sbTip').hidden = true, 5200); }
function showReq() { const r = S.req; mini($('askCv'), { c: r.w.c === undefined ? 3 : r.w.c, p: r.w.p === undefined ? 0 : r.w.p, b: r.w.b || 0, l: r.w.l || 0 }, { w: 64, h: 52, seed: 9, col: r.w.c === undefined ? [42, 22, 80] : 0, plain: r.w.p === undefined }); $('askWho').textContent = r.who + (r.w.c === undefined ? '・色は自由' : ''); $('askT').textContent = '「' + wantText(r.w) + 'に 会いたい」'; $('askN').textContent = S.n + '回'; $('askPar').textContent = `★3は${PAR[S.lv]}回まで`; $('bNext').hidden = !S.won; $('bMeet').hidden = !!S.won; }
function gHtml(m) { const open = S.lv === 0; return '<div class="sb-g">' + m.g.map((p, i) => { const d = p[0] + p[1], k = open ? (d === 2 ? 3 : d === 1 ? 1 : 2) : m.kr[i]; return `<span>${GN[i]}<i class="${k === 2 ? '' : 'd'}"></i>${k === 0 ? '<i class="u">?</i>' : `<i class="${k === 3 ? 'd' : ''}"></i>`}</span>`; }).join('') + '</div>'; }
function refreshPair() { slot = slot.map(m => m && S.mem.includes(m) ? m : null); ['slA', 'slB'].forEach((id, k) => { const m = slot[k], el = $(id); el.className = 'sb-slot' + (m ? ' f' : ''); if (!m) { el.innerHTML = `<div class="em">${k + 1}ひきめを<br>牧場で タップ</div>`; return; } el.innerHTML = `<canvas></canvas><div class="tr">${m.ph.c === 3 ? 'とうめい' : COL[m.ph.c]}・${PAT[m.ph.p]}<br>${BNC[m.ph.b]}・${LEAF[m.ph.l]}</div>` + gHtml(m); mini(el.firstChild, m.ph, { seed: m.id, f: k ? -1 : 1 }); });
  const [a, b] = slot, ok = a && b && !meet && !S.won; $('bMeet').disabled = !ok; $('bMeet').textContent = meet ? '生まれるよ…' : a && b ? 'この2ひきを 会わせる' : a || b ? 'もう1ぴき えらんでね' : '2ひきを えらんでね'; let t = '';
  if (a && b && !S.won) { if (S.lv === 2) t = '●＝顕性　○＝潜性　？＝まだ分からない。見こみは、自分で考えてみよう。'; else { const w = S.req.w, [lo, hi] = S.lv === 0 ? [chance(a.g, b.g, w), chance(a.g, b.g, w)] : range(a, b, w); t = lo === 1 ? `「${wantText(w)}」が <b>かならず 生まれます</b>。` : `「${wantText(w)}」が生まれる見こみは、1ぴきにつき <b>${lo === hi ? frac(lo) : frac(lo) + ' 〜 ' + frac(hi)}</b>` + (hi === 0 ? '。この組では生まれません。' : lo !== hi ? '（？の中身しだい）' : '') ; } } $('sbPr').innerHTML = t; }
function refreshAll() { $('sStar').textContent = S.star; $('sDone').textContent = S.done; $('sBest').textContent = S.best[S.lv] ? S.best[S.lv] + '回' : '—'; $('sZu').textContent = Object.keys(S.zu).length + '/32'; const z = $('sbZu'); if (!z.children.length) for (let i = 0; i < 32; i++) { const d = document.createElement('div'); d.append(document.createElement('canvas'), document.createElement('span')); z.append(d); }
  [...z.children].forEach((d, i) => { const f = idPh(i), h = !!S.zu[i], st = h ? '1' : '0'; if (d.dataset.s !== st) { d.dataset.s = st; mini(d.firstChild, f, { w: 74, h: 56, hide: !h, seed: i + 3 }); d.className = h ? '' : 'no'; d.lastChild.innerHTML = h ? `${COL[f.c]}<br>${PAT[f.p]}<br>${BNC[f.b]}<br>${LEAF[f.l]}` : 'まだ<br>会ってない'; } d.classList.toggle('tg', !S.won && fits(f, S.req.w)); });
  $('sbDeco').innerHTML = DECO.map((d, i) => S.deco[i] === undefined ? `<button type="button" disabled>${d[0]}<small>★${d[1]}で もらえる</small></button>` : `<button type="button" data-deco="${i}" class="${S.deco[i] ? 'on' : ''}" aria-pressed="${!!S.deco[i]}">${d[0]}<small>${S.deco[i] ? '出している' : 'しまっている'}</small></button>`).join('');
  $('hillBox').hidden = !S.hill.length; const hb = $('sbHill'); hb.innerHTML = ''; S.hill.slice().reverse().forEach(m => { const b = document.createElement('button'); b.type = 'button'; b.dataset.hill = m.id; const c = document.createElement('canvas'); b.append(c, document.createTextNode(BNC[m.ph.b])); mini(c, m.ph, { w: 74, h: 54, seed: m.id }); hb.append(b); });
  document.querySelectorAll('[data-lv]').forEach(b => b.classList.toggle('on', +b.dataset.lv === S.lv)); document.querySelectorAll('[data-sky]').forEach(b => b.classList.toggle('on', +b.dataset.sky === S.sky)); $('bRain').classList.toggle('on', !!S.rain); $('bRain').setAttribute('aria-pressed', !!S.rain); $('bRain').textContent = S.rain ? '雨を やめる' : '雨を ふらせる'; $('rTemp').value = S.temp; $('vTemp').textContent = S.temp + '℃'; }
// ----- さわる -----
function select(m) { if (S.won) return; if (slot[0] === m || slot[1] === m) return; if (!slot[0]) slot[0] = m; else if (!slot[1]) slot[1] = m; else slot = [slot[1], m]; refreshPair(); }
function giveFood(x, z) { foods.push({ k: tool, x, z: clamp(z, 0, 1), y: 2.4, v: 0, n: 3, t: 0 }); if (foods.length > 6) foods.shift(); tone(300, .1, .06, 'sine', 200); }
$('bMeet').addEventListener('click', () => { if (doMeet(slot[0], slot[1])) cvs.scrollIntoView({ block: 'nearest', behavior: CALM ? 'auto' : 'smooth' }); });
$('bNext').addEventListener('click', () => { hideWin(); S.mem.forEach(m => m.star = 0); newReq(); refreshPair(); refreshAll(); tip(wantText(S.req.w) + 'は、だれと だれから？'); });
$('bOther').addEventListener('click', () => { hideWin(); newReq(); refreshPair(); refreshAll(); });
$('bRain').addEventListener('click', () => { S.rain = S.rain ? 0 : 1; refreshAll(); tip(S.rain ? '水をすって、少し大きく、やわらかくなるよ。' : '晴れたよ。'); });
$('rTemp').addEventListener('input', e => { S.temp = +e.target.value; $('vTemp').textContent = S.temp + '℃'; });
$('bReset').addEventListener('click', () => { if (!confirm('いまの牧場を消して、はじめから作りますか？')) return; hideWin(); slot = [null, null]; meet = null; fresh(); newReq(true); refreshPair(); refreshAll(); });
document.addEventListener('click', e => { const q = k => e.target.closest('[data-' + k + ']'); let b; if (b = q('tool')) { tool = b.dataset.tool; document.querySelectorAll('[data-tool]').forEach(x => x.classList.toggle('on', x === b)); tip({ hand: 'おすと ふるえる。つまんで 持ち上げられるよ。', pet: '体の上で、指を ゆっくり動かしてね。', honey: '花のみつ：金色になって、ねばりが ふえる。', berry: '赤い実：赤っぽくなって、やわらかくなる。', mint: 'すずし草：緑っぽくなって、かたくなる。' }[tool]); }
  else if (b = q('lv')) { if (S.lv !== +b.dataset.lv) { S.lv = +b.dataset.lv; hideWin(); newReq(); refreshPair(); refreshAll(); } } else if (b = q('sky')) { S.sky = +b.dataset.sky; refreshAll(); } else if (b = q('deco')) { S.deco[b.dataset.deco] ^= 1; refreshAll(); save(); } else if (b = q('hill')) { const i = S.hill.findIndex(m => m.id === +b.dataset.hill); if (i >= 0) { const m = S.hill.splice(i, 1)[0]; room(); m.x = wx() / 2; m.z = .5; S.mem.push(wake(m)); refreshAll(); refreshPair(); tip('おかえり！'); save(); } } else if (b = q('tab')) setTab(b.dataset.tab); });
function size() { const r = $('view3d').getBoundingClientRect(); if (r.width < 10) return; const ow = wx(); W = r.width; HH = innerWidth <= 640 ? W * 1.08 : W * 9 / 16; U = clamp(W / 10.2, 30, 62); const k = wx() / ow; if (Math.abs(k - 1) > .01) for (const m of S.mem) { const d = m.b.cx * (k - 1); for (let i = 0; i < N; i++) m.b.x[i] += d; m.b.cx += d; } VW.place?.(wx()); }


// ===== 実験（LAB） =====
let tab = 'farm'; const C1 = cvs, C2 = cvs, fit = cv => { const r = cv.getBoundingClientRect(), D = Math.min(2, devicePixelRatio || 1); if (r.width < 10) return null; if (cv.width !== Math.round(r.width * D) || cv.height !== Math.round(r.height * D)) { cv.width = Math.round(r.width * D); cv.height = Math.round(r.height * D); } const c = cv.getContext('2d'); c.setTransform(D, 0, 0, D, 0, 0); return [c, r.width, r.height]; };
const CX = { di: { a: '11 11 11 11 11', b: '', t: 'どちらも、「赤なし」「青なし」の遺伝子を 1つずつ かくしています。すみれ：もも：空：とうめい ＝ 9：3：3：1 に近づくはずです。' }, mono: { t: 'どちらも、「しま」の遺伝子を 1つずつ かくしています。てんてん：しま ＝ 3：1 に近づくはずです。' }, pure: { t: 'どちらも純系（同じ遺伝子が2つ）です。子は、ぜんぶ すみれ色になります。' }, test: { t: 'かくし持つ遺伝子を調べる方法です。とうめいの親は 潜性の遺伝子しか わたさないので、すみれの親の中身が、そのまま子の見た目に出ます。' }, mine: { t: '' } };
const CG = { di: ['10 10 11 11 11', '10 10 11 11 11'], mono: ['11 11 10 11 11', '11 11 10 11 11'], pure: ['11 00 11 11 11', '00 11 11 11 11'], test: ['10 10 11 11 11', '00 00 11 11 11'] };
const X1 = { k: 'di', cnt: [0, 0, 0, 0], tot: 0, bod: [], run: 0, spr: {}, tr: { 4: [], 20: [], 100: [] }, q: [] };
const parents = () => X1.k === 'mine' ? (slot[0] && slot[1] ? [slot[0].g, slot[1].g] : [S.mem[0].g, S.mem[1].g]) : CG[X1.k].map(gFrom);
function cats() { const [a, b] = parents(); if (X1.k === 'mono') return [['てんてん', { c: 0, p: 0, b: 0, l: 0 }, chance(a, b, { p: 0 }), f => f.p === 0], ['しま', { c: 0, p: 1, b: 0, l: 0 }, chance(a, b, { p: 1 }), f => f.p === 1]]; return [0, 1, 2, 3].map(i => [['すみれ', 'もも', '空', 'とうめい'][i], { c: i, p: 0, b: 0, l: 0 }, chance(a, b, { c: i }), f => f.c === i]).filter(q => q[2] > 0 || X1.k !== 'mine'); }
function setCx(k) { X1.k = k; X1.cs = cats(); X1.cnt = X1.cs.map(() => 0); X1.tot = 0; X1.full = null; X1.bod = []; X1.q = []; X1.tr = { 4: [], 20: [], 100: [] }; document.querySelectorAll('[data-cx]').forEach(b => b.classList.toggle('on', b.dataset.cx === k)); $('cxT').innerHTML = k === 'mine' ? '牧場で えらんだ2ひき（えらんでいなければ、はじめの2ひき）で ためします。見こみは ' + X1.cs.filter(q => q[2] > 0).map(q => q[0] + ' ' + frac(q[2])).join('、') + ' です。' : CX[k].t; $('cxR').textContent = ''; $('vaT').innerHTML = `点1つが、1回の実験です。横は「${tgt()[0]}」が 生まれた わりあい。数が少ないほど、点が広く ちらばります。`; draw1(); drawVar(); }
const tgt = () => { const c = X1.cs.filter(q => q[2] > 0 && q[2] < 1); return c.length ? c[c.length - 1] : X1.cs[0]; };
const birth = R => { const [a, b] = parents(), f = pheno(cross(a, b, R || Math.random)); return X1.cs.findIndex(q => q[3](f)); };
function run1(n) { X1.bod = []; X1.cnt = X1.cs.map(() => 0); X1.n = n; X1.tot = 0; const o = [...Array(n)].map(() => birth()); X1.q = o; X1.t = 0; X1.full = X1.cs.map((_, i) => o.filter(v => v === i).length); const t = tgt(), ti = X1.cs.indexOf(t); if (X1.tr[n]) X1.tr[n].push(X1.full[ti] / n); $('cxR').textContent = ''; drawVar(); }
const ratio = (c, p) => { const m = Math.min(...p.filter(v => v > 0)), e = p.map(v => v / m), s = e.reduce((a, b) => a + b, 0), t = c.reduce((a, b) => a + b, 0); return [c.map(v => (v / t * s).toFixed(1).replace('.0', '')).join('：'), e.map(v => Math.round(v * 10) / 10).join('：')]; };
function step1(dt) { if (X1.q.length || X1.bod.some(b => b.v)) { X1.t += dt; const want = Math.min(X1.n, Math.ceil(X1.t * X1.n / (X1.n > 50 ? 3 : 1.6))); while (X1.tot < want && X1.q.length) { const i = X1.q.shift(); X1.bod.push({ i, k: X1.cnt[i]++, y: 1, v: .001, s: 0, sv: 0 }); X1.tot++; if (X1.tot % 3 === 0) tone(500 + i * 90, .07, .03, 'sine', 700); } if (!X1.q.length && !X1.said) { X1.said = 1; const p = X1.cs.map(q => q[2]), [r, e] = ratio(X1.full, p); $('cxR').innerHTML = `${X1.n}${X1.n === 4 ? 'ひき' : 'ぴき'}の結果：` + X1.cs.map((q, i) => `${q[0]} <b>${X1.full[i]}</b>`).join('、') + `<br>比にすると <b>${r}</b>（りくつでは ${e}）`; } }
  for (const b of X1.bod) { if (b.v) { b.v += 3.4 * dt; b.y -= b.v * dt; if (b.y <= 0) { b.y = 0; b.sv = -b.v * 5; b.v = 0; } } b.sv += (-b.s * 420 - b.sv * 9) * dt; b.s = clamp(b.s + b.sv * dt, -.4, .4); } }
function draw1() { }
function drawVar() { const q = fit($('sbVar')); if (!q) return; const [c, w, h] = q, t = tgt(), L = 62, R = w - 16; c.clearRect(0, 0, w, h); const X = v => L + (R - L) * v, P = t[2]; c.font = '700 11.5px sans-serif'; c.textAlign = 'center'; for (let i = 0; i <= 4; i++) { c.strokeStyle = '#e8e5da'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(i / 4), 14); c.lineTo(X(i / 4), h - 24); c.stroke(); c.fillStyle = '#59616c'; c.fillText(i * 25 + '%', X(i / 4), h - 8); } c.strokeStyle = '#c4442b'; c.lineWidth = 2; c.setLineDash([5, 4]); c.beginPath(); c.moveTo(X(P), 12); c.lineTo(X(P), h - 24); c.stroke(); c.setLineDash([]);
  [4, 20, 100].forEach((n, r) => { const y = 14 + (h - 40) * (r + .5) / 3; c.textAlign = 'right'; c.fillStyle = '#14181d'; c.font = '800 12.5px sans-serif'; c.fillText(n + (n === 4 ? 'ひき' : 'ぴき'), L - 10, y + 4); const cnt = {}; for (const v of X1.tr[n]) { const k = Math.round(X(v) / 5); cnt[k] = (cnt[k] || 0) + 1; const e = cnt[k], o = (e % 2 ? -1 : 1) * Math.floor(e / 2) * 4.2; c.fillStyle = ['rgba(226,110,60,.75)', 'rgba(80,150,90,.75)', 'rgba(50,110,180,.75)'][r]; c.beginPath(); c.arc(X(v), clamp(y + o, y - h * .13, y + h * .13), 4, 0, TAU); c.fill(); } }); }
function var30() { const ti = X1.cs.indexOf(tgt()); for (const n of [4, 20, 100]) for (let k = 0; k < 30; k++) { let c = 0; for (let i = 0; i < n; i++) if (birth() === ti) c++; X1.tr[n].push(c / n); if (X1.tr[n].length > 120) X1.tr[n].shift(); } drawVar(); }
// 落とす実験
const X2 = { on: 0, H0: 4, sl: 0, r: [null, null], b: [], acc: 0, t: 0, tr: [[], []], cache: {} };
const v2 = () => [['kA', 'cA'], ['kB', 'cB']].map(q => q.map(i => +$(i).value));
function reset2() { X2.b = v2().map((q, i) => { const b = mkSoft(0, X2.H0, 1, i ? -1 : 1); b.k = KOF(q[0]); b.c = COF(q[1]); b.ph = 0; b.pk = 0; return b; }); X2.t = 0; X2.tr = [[], []]; X2.on = 0; ['kA', 'cA', 'kB', 'cB'].forEach(i => $(i + 'v').textContent = $(i).value); drawCur(); }
function step2(dt) { if (!X2.on) return; X2.acc += dt * (X2.sl ? .25 : 1); const h = 1 / 480; let n = 0; while (X2.acc >= h && n++ < 20) { X2.acc -= h; X2.t += h; X2.b.forEach((b, i) => { step(b, h); if (!b.ph && b.gnd) { b.ph = 1; tone(150 + i * 40, .12, .09, 'sine', 80); } else if (b.ph === 1) { if (b.vcy > 0 && !b.gnd) b.ph = 2; else if (X2.t > 2.4) { b.ph = 3; } } else if (b.ph === 2) { b.pk = Math.max(b.pk, b.cy - REST); if (b.vcy < 0) b.ph = 3; } if (X2.tr[i].length < 700 && Math.round(X2.t / h) % 6 === 0) X2.tr[i].push([X2.t, b.cy - REST]); }); } if (X2.acc > .1) X2.acc = 0;
  if (X2.b.every(b => b.ph === 3) && X2.on === 1) { X2.on = 2; const p = X2.b.map(b => b.pk / X2.H0 * 100), d = p[0] - p[1]; $('drR').innerHTML = `落とした高さを100とすると、空色 <b>${p[0].toFixed(0)}</b>、もも色 <b>${p[1].toFixed(0)}</b> まで はずみました。` + (Math.abs(d) < 1.5 ? 'ほとんど同じです。' : (d > 0 ? '空色' : 'もも色') + 'のほうが高い！'); } if (X2.t > 7) X2.on = 0; }
const pctOf = (k, c) => { const q = k + '_' + c; return X2.cache[q] === undefined ? X2.cache[q] = dropRun(k, c, X2.H0).pct : X2.cache[q]; };
function drawCur() { const q = fit($('sbCur')); if (!q) return; const [c, w, h] = q, L = 40, B = h - 34, T = 14, V = v2(); c.clearRect(0, 0, w, h); const X = v => L + (w - L - 18) * v / 10, Y = v => B - (B - T) * v / 100; c.font = '700 11.5px sans-serif'; c.fillStyle = '#59616c'; for (let v = 0; v <= 100; v += 25) { c.strokeStyle = '#e8e5da'; c.lineWidth = 1; c.beginPath(); c.moveTo(L, Y(v)); c.lineTo(w - 12, Y(v)); c.stroke(); c.textAlign = 'right'; c.fillText(v, L - 6, Y(v) + 4); } c.textAlign = 'center'; for (let v = 0; v <= 10; v += 2) c.fillText(v, X(v), B + 15); c.fillText('ねばり', (L + w) / 2, h - 4);
  V.forEach((v, i) => { const col = i ? '#d9527a' : '#1f86c4'; c.strokeStyle = col; c.lineWidth = i ? 2.5 : 5; c.globalAlpha = i ? 1 : .55; c.beginPath(); for (let k = 0; k <= 10; k++) { const y = Y(pctOf(v[0], k)); k ? c.lineTo(X(k), y) : c.moveTo(X(k), y); } c.stroke(); c.globalAlpha = 1; c.fillStyle = col; c.strokeStyle = '#fff'; c.lineWidth = 2; c.beginPath(); c.arc(X(v[1]), Y(pctOf(...v)), 7, 0, TAU); c.fill(); c.stroke(); }); }
function setTab(t) { tab = t; VW.tab?.(t); for (const [k, id] of [['farm', 'tFarm'], ['lab1', 'tLab1'], ['lab2', 'tLab2']]) $(id).hidden = k !== t; document.querySelectorAll('[data-tab]').forEach(b => b.classList.toggle('on', b.dataset.tab === t)); if (t === 'lab1') setCx(X1.k); if (t === 'lab2') { reset2(); X2.on = 1; $('drR').textContent = ''; } if (t === 'farm') size(); }
document.querySelectorAll('[data-cx]').forEach(b => b.addEventListener('click', () => { setCx(b.dataset.cx); }));
document.querySelectorAll('[data-n]').forEach(b => b.addEventListener('click', () => { X1.said = 0; run1(+b.dataset.n); C1.scrollIntoView({ block: 'nearest', behavior: CALM ? 'auto' : 'smooth' }); })); $('cxClr').addEventListener('click', () => setCx(X1.k)); $('vaGo').addEventListener('click', var30);
['kA', 'cA', 'kB', 'cB'].forEach(i => $(i).addEventListener('input', () => { reset2(); $('drR').textContent = ''; })); $('drGo').addEventListener('click', () => { reset2(); X2.on = 1; $('drR').textContent = ''; C2.scrollIntoView({ block: 'nearest', behavior: CALM ? 'auto' : 'smooth' }); }); $('drSlow').addEventListener('click', () => { X2.sl ^= 1; $('drSlow').classList.toggle('on', !!X2.sl); $('drSlow').setAttribute('aria-pressed', !!X2.sl); });
const shareText = () => `スライム牧場で、つゆのこ図かん ${Object.keys(S.zu).length}/32。頼まれごとに ${S.done}回こたえて ★${S.star}！`;
// ----- はじめる -----
size(); const had = load(); if (!had) { fresh(); newReq(true); } showReq(); refreshPair(); refreshAll(); if (!had) { setTimeout(() => { slot = [S.mem[0], S.mem[1]]; refreshPair(); tip('もも色の子を つまんで、空色の子の となりへ！'); }, 500); } else tip('おかえり！ みんな、元気だったよ。');
addEventListener('resize', () => { if (tab === 'farm') size(); else if (tab === 'lab1') drawVar(); else drawCur(); }); addEventListener('pagehide', save); document.addEventListener('visibilitychange', () => { if (document.hidden) save(); });
VW.frame = dt => { if (tab === 'farm') { if (drag && drag.m.b.grab) VW.grab?.(); update(dt); } else if (tab === 'lab1') step1(dt); else { now += dt; step2(dt); } };
// ----- 確かめ用 -----
// 3人の役で、頼まれごとを何回もやってみる（new=見た目が近い子をえらぶ／pro=分かった遺伝子から見こみで考える／none=何もしない）
function sim(who, lv, runs, seed) { const R = rng(seed || 5); let s3 = 0, sum = 0, fin = 0; const hist = []; for (let r = 0; r < runs; r++) { let id = 1; let mem = START.map(g => { const q = gFrom(g); return { id: id++, g: q, ph: pheno(q), kr: q.map(p => p[0] + p[1] === 0 ? 2 : 0) }; }); let last = ''; for (let warm = 0; warm < 8; warm++) { const a = mem[Math.floor(R() * mem.length)], b = mem[Math.floor(R() * mem.length)]; if (a !== b) for (let i = 0; i < 2; i++) { const g = cross(a.g, b.g, R), k = { id: id++, g, ph: pheno(g), kr: g.map(p => p[0] + p[1] === 0 ? 2 : 0) }; learn(k, a, b); mem.push(k); } } mem = mem.slice(0, 20); const w = pickReq(mem, lv, R, last).w; const tried = {}; let n = 0, ok = 0; if (who !== 'none') while (n < 30 && !ok) { let A, B, best = -1; const like = m => Object.keys(w).filter(k => k === 'c' ? m.ph.c === w.c || (w.c < 3 && m.ph.c === 0) : m.ph[k] === w[k]).length; for (let i = 0; i < mem.length; i++) for (let j = i + 1; j < mem.length; j++) { let v; if (who === 'new') { v = like(mem[i]) + like(mem[j]) + R() * 2.2; if (lv < 2 && (lv ? range(mem[i], mem[j], w)[1] : chance(mem[i].g, mem[j].g, w)) === 0) v -= 9; } else { if (lv === 0) v = chance(mem[i].g, mem[j].g, w); else { const q = range(mem[i], mem[j], w); v = (q[0] * .5 + q[1] * .5) / (q[0] === q[1] ? 1 : 1 + .5 * (tried[mem[i].id + '_' + mem[j].id] || 0)); } v += R() * .004; } if (v > best) { best = v; A = mem[i]; B = mem[j]; } } n++; tried[A.id + '_' + B.id] = (tried[A.id + '_' + B.id] || 0) + 1; for (let i = 0; i < KIDS; i++) { const g = cross(A.g, B.g, R), k = { id: id++, g, ph: pheno(g), kr: g.map(p => p[0] + p[1] === 0 ? 2 : 0) }; learn(k, A, B); mem.push(k); if (fits(k.ph, w)) ok = 1; } if (mem.length > 24) mem.splice(0, mem.length - 24); } if (ok) { fin++; sum += n; if (n <= PAR[lv]) s3++; } } return { who, lv, star3: +(s3 / runs).toFixed(2), fin: +(fin / runs).toFixed(2), avg: +(sum / Math.max(1, fin)).toFixed(1) }; }
function many(k, n, seed) { const o = X1.k; X1.k = k; X1.cs = cats(); const R = rng(seed || 1), c = X1.cs.map(() => 0); for (let i = 0; i < n; i++) c[birth(R)]++; X1.k = o; X1.cs = cats(); return c; }
X1.cs = cats();
Object.assign(g, { N, Q0, QM, REST, EYE: .52 - REST, affine, mkSoft, grabAt, poke, S, X1, X2, HSL, TINT, COL, PAT, BNC, LEAF, DECO, KIDS, bodyCol, pheno, phId, idPh, cross, gFrom, seedsOf, wx, eat, hop, select, giveFood, doMeet, refreshPair, refreshAll, showReq, hideWin, tip, newMem, wake, fresh, newReq, setTab, setCx, run1, reset2, cats, sPoke, shareText, resize: size, cam3: cam,
  redraw() { [...$('sbZu').children].forEach(d => d.dataset.s = ''); showReq(); refreshPair(); refreshAll(); },
  snap() { const pk = m => ({ id: m.id, g: m.g, x: m.x, z: m.z, size: m.size, kr: m.kr.slice(), fed: m.fed, food: m.food, fa: m.fa, born: m.born, star: m.star || 0, f: m.b ? m.b.f : 1 }); return JSON.stringify({ s: { ...S, mem: S.mem.map(pk), hill: S.hill.map(pk) }, slot: slot.map(m => m ? m.id : 0), win: $('sbWin').hidden ? '' : $('sbWin').innerHTML, tool }); },
  restore(t) { const d = JSON.parse(t), un = m => ({ ...m, ph: pheno(m.g), par: null }); meet = null; drag = null; foods = []; parts = []; cam.z = cam.tz = 1; Object.assign(S, d.s); S.mem = d.s.mem.map(m => { const o = wake(un(m)); o.b.f = o.tf = m.f < 0 ? -1 : 1; return o; }); S.hill = d.s.hill.map(un); slot = d.slot.map(i => S.mem.find(m => m.id === i) || null); $('sbWin').innerHTML = d.win; $('sbWin').hidden = !d.win; showReq(); refreshPair(); refreshAll(); } });
for (const [k, r, w] of [['foods', () => foods], ['meet', () => meet, v => meet = v], ['slot', () => slot, v => { slot = v; refreshPair(); }], ['tool', () => tool, v => tool = v], ['drag', () => drag, v => drag = v], ['now', () => now], ['tabNow', () => tab], ['kbd', () => kbd, v => kbd = v]]) Object.defineProperty(g, k, { get: r, set: w });
window.__t = { tick(n) { for (let i = 0; i < n; i++) { if (drag && drag.m.b.grab) VW.grab?.(); update(1 / 60); } draw(); }, S, sim, many, dropRun, chance, gFrom, doMeet, X1, X2, setTab, newReq, tip, refreshAll, refreshPair, range, get slot() { return slot; }, set slot(v) { slot = v; refreshPair(); }, get meet() { return meet; }, get ms() { return [simMs.toFixed(2), drawMs.toFixed(2)]; }, at: i => VW.at(i), fill(n) { while (S.mem.length < n) { const a = S.mem[S.mem.length % 6], b = S.mem[(S.mem.length * 3 + 1) % 6]; S.mem.push(wake(newMem(cross(a.g, b.g, Math.random), Math.random() * wx(), Math.random(), 1))); } }, max: () => Math.max(...S.mem.map(m => Math.max(...m.b.x.map((v, i) => Math.hypot(v - m.b.cx, m.b.y[i] - m.b.cy) / m.b.size)))) };

})();
