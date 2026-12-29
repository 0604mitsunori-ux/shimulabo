// 商店街の3D：人の骨の計算（前作 gym3d-hito-rig.js を写して、車輪2つと着物のたもとの骨を足した）。体の中の座標（足もとが原点・前が +z・身長1.7m）で、手と足の行き先を決めると、ひじとひざは自動で曲がる。
// 肩・ひじ・もものつけ根・ひざには「半分だけ回る骨」をはさむので、深く曲げても体がつぶれない。足うらと手の向きは、別に決められる（スクワットで足うらが床につく／バーをまっすぐにぎる）
import { THREE, clamp } from './hito3d-geo.js';
import { B, NB, TX, META, NC } from './hito3d-def.js';
const sin = Math.sin, cos = Math.cos;
// ---- まとめ役：1行ごとに「どの形の、どの部品を使うか」を渡すと、1つの大きな形に写す
export class Flock {
  constructor(v = 40000, i = 160000) { this.g = new THREE.BufferGeometry(); this.alloc(v, i); this.tris = this.nv = 0; this.g.setDrawRange(0, 0); }
  alloc(v, i) { this.cv = v; this.ci = i; const g = this.g, a = (nm, A, k, no) => { const b = new THREE.BufferAttribute(A, k, no); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute(nm, b); return A; }; this.P = a('position', new Float32Array(v * 3), 3); this.N = a('normal', new Int8Array(v * 4), 4, true); this.U = a('uv', new Float32Array(v * 2), 2); this.B = a('aB', new Uint8Array(v * 4), 4); this.Q = a('aQ', new Uint8Array(v * 4), 4); const ix = new THREE.BufferAttribute(this.I = new Uint32Array(i), 1); ix.setUsage(THREE.DynamicDrawUsage); g.setIndex(ix); }
  // list=[{row, src, pt:[部品の番号…]}]。大きさが足りない時は、作り直して fresh=1（使う側は mesh.geometry を取りかえる）
  build(list) { const g = this.make(list); while (!g.next().done); return this; }
  // 少しずつ組み立てる（4人ごとに、ひと休み）。画面に出ている形は、さいごに取りかわる
  *make(list) {
    let nv = 0, ni = 0; for (const o of list) for (const p of o.pt) for (const [a, e, i0, i1] of o.src.parts.get(p) || []) { nv += e - a; ni += i1 - i0; }
    let old = null; if (nv > this.cv || ni > this.ci) { old = this.g; this.g = new THREE.BufferGeometry(); this.alloc(Math.max(this.cv, Math.ceil(nv * 1.25)), Math.max(this.ci, Math.ceil(ni * 1.25))); yield; }
    // 向き・骨・模様は4つの数を1つの整数として写す（1点ずつ、いっぺんに。部品ごとに set を5回よぶより、ずっと速い）
    let v = 0, k = 0, c4 = 0; const { P, U, I, g } = this, u4 = A => new Uint32Array(A.buffer, A.byteOffset, A.length >> 2), N = u4(this.N), B = u4(this.B), Q = u4(this.Q);
    for (const o of list) {
      if (++c4 % 4 === 0) yield; const s = o.src, f = s.u4 ||= { N: u4(s.N), B: u4(s.B), Q: u4(s.Q) }, SP = s.P, SU = s.U, SN = f.N, SB = f.B, SQ = f.Q, SI = s.I, m = o.row >> 8 | (o.row & 255) << 24;
      for (const p of o.pt) { const L = s.parts.get(p); if (L) for (let z = 0; z < L.length; z++) { const R = L[z], a = R[0], e = R[1], i1 = R[3], d = v - a; for (let i = a, x = a * 3, y = v * 3, c = a * 2, w = v * 2; i < e; i++, v++) { P[y++] = SP[x++]; P[y++] = SP[x++]; P[y++] = SP[x++]; U[w++] = SU[c++]; U[w++] = SU[c++]; N[v] = SN[i]; B[v] = SB[i]; Q[v] = SQ[i] & 0xffff00 | m; } for (let i = R[2]; i < i1; i++) I[k++] = SI[i] + d; } }
    }
    for (const nm of ['position', 'normal', 'uv', 'aB', 'aQ']) { const at = g.attributes[nm]; at.clearUpdateRanges(); at.addUpdateRange(0, v * at.itemSize); at.needsUpdate = true; } const ix = g.index; ix.clearUpdateRanges(); ix.addUpdateRange(0, k); ix.needsUpdate = true; g.setDrawRange(0, k); this.tris = k / 3; this.nv = v; if (old) { this.fresh = 1; this.old = old; }
  }
}
export const rot = (x, y, z, o) => { const cx = cos(x), sx = sin(x), cy = cos(y), sy = sin(y), cz = cos(z), sz = sin(z); o[0] = cy * cz + sy * sx * sz; o[1] = cx * sz; o[2] = -sy * cz + cy * sx * sz; o[3] = -cy * sz + sy * sx * cz; o[4] = cx * cz; o[5] = sy * sz + cy * sx * cz; o[6] = sy * cx; o[7] = -sx; o[8] = cy * cx; return o; };
export const mul = (a, b, o) => { for (let c = 0; c < 3; c++) { const x = b[c * 3], y = b[c * 3 + 1], z = b[c * 3 + 2]; for (let r = 0; r < 3; r++) o[c * 3 + r] = a[r] * x + a[3 + r] * y + a[6 + r] * z; } return o; };
export const M0 = () => new Float64Array(9);
// 下向き(-y)の骨を d に向ける。f=前(+z)のめやす
export const aim = (dx, dy, dz, fx, fy, fz, o) => { const d = Math.hypot(dx, dy, dz) || 1; let yx = -dx / d, yy = -dy / d, yz = -dz / d, k = fx * yx + fy * yy + fz * yz, zx = fx - k * yx, zy = fy - k * yy, zz = fz - k * yz, l = Math.hypot(zx, zy, zz); if (l < 1e-4) { zx = 0; zy = -yz; zz = yy; l = Math.hypot(zy, zz) || 1; if (l < 1e-3) { zx = 1; l = 1; } } zx /= l; zy /= l; zz /= l; o[0] = yy * zz - yz * zy; o[1] = yz * zx - yx * zz; o[2] = yx * zy - yy * zx; o[3] = yx; o[4] = yy; o[5] = yz; o[6] = zx; o[7] = zy; o[8] = zz; return o; };
// hl・hr＝右手・左手の行き先（hl は -x がわ）。gl・gr＝親指がわの向き（0,0,0 なら自然に。入れると「にぎり」の中心が hl・hr に来る）／dl・dr＝手の指先の向き（0,0,0 なら、ひじから先にまっすぐ）
// el・er＝ひじの向き／fl・fr＝足首／tl・tr＝足の向き [つま先を下げる角, 外むき, かたむき]／kn＝ひざの向き／ho・lo＝持ち物の向き／w・wr＝そばに置く物・バーベルの場所と向き
export const STAND = { p: [0, .90, 0], pr: [0, 0, 0], c: [0, 0, 0], h: [0, 0, 0], hl: [-.232, .80, .035], hr: [.232, .80, .035], el: [-.35, -.1, -1], er: [.35, -.1, -1], gl: [0, 0, 0], gr: [0, 0, 0], dl: [0, 0, 0], dr: [0, 0, 0], fl: [-.105, .085, 0], fr: [.105, .085, 0], tl: [0, -.16, 0], tr: [0, .16, 0], kn: [.12, .1, 1], ho: [0, 0, 0], lo: [0, 0, 0], w: [0, -60, 0], wr: [0, 0, 0], w1: [0, 0, 0], w2: [0, 0, 0] };
export const KEYS = Object.keys(STAND), NK = KEYS.length;
export const mkPose = o => { const p = {}; for (const k of KEYS) p[k] = (o && o[k] || STAND[k]).slice(); return p; };
export const reset = p => { for (const k of KEYS) { const a = p[k], b = STAND[k]; a[0] = b[0]; a[1] = b[1]; a[2] = b[2]; } return p; };
export const blend = (a, b, k, o) => { for (const n of KEYS) { const x = a[n], y = b[n], z = o[n]; if (n === 'w' && (x[1] < -50 || y[1] < -50)) { z[0] = y[0]; z[1] = y[1]; z[2] = y[2]; continue; } z[0] = x[0] + (y[0] - x[0]) * k; z[1] = x[1] + (y[1] - x[1]) * k; z[2] = x[2] + (y[2] - x[2]) * k; } return o; };
export const copyPose = (a, o) => { for (const n of KEYS) { const x = a[n], z = o[n]; z[0] = x[0]; z[1] = x[1]; z[2] = x[2]; } return o; };

const Rp = M0(), Rs = M0(), Rc = M0(), Rh = M0(), Ru = M0(), Rf = M0(), R2 = M0(), R3 = M0(), t1 = M0(), W2 = M0(), Rt = M0();
const half = (A, C, o, bx = 0, by = 0, bz = 0) => aim(-A[3] - C[3] + bx, -A[4] - C[4] + by, -A[5] - C[5] + bz, A[6] + C[6], A[7] + C[7], A[8] + C[8], o);
export class Rig {
  constructor(max = 96) { this.max = max; this.D = new Float32Array(TX * max * 4); const t = this.tex = new THREE.DataTexture(this.D, TX, max, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; this.head = [0, 0, 0]; this.hand = [0, 0, 0]; this.handL = [0, 0, 0]; }
  colors(i, c) { const D = this.D, o = (i * TX + META + 3) * 4; for (let k = 0; k < NC; k++) D[o + k] = c[k] ?? 0; }
  // A=[出方0〜1, まゆの太さ, ひげのこさ, 光る物] F=[目, 口, しわ, ほおの赤み] E=[柄, 柄の場所（0両方 1上 2下）, まゆの高さ, まゆのかたむき（＋こまる −きりっ）]
  meta(i, A, F, E) { const D = this.D, o = (i * TX + META) * 4; const z = v => v > -1e4 && v < 1e4 ? v : 0; for (let k = 0; k < 4; k++) { D[o + k] = z(A[k]); D[o + 4 + k] = z(F[k]); D[o + 8 + k] = z(E[k]); } }
  foot(i, x, y, z, ph) { const D = this.D, o = (i * TX + META + 10) * 4; D[o] = x; D[o + 1] = y; D[o + 2] = z; D[o + 3] = ph; }
  hide(i) { this.D[(i * TX + META) * 4] = 0; }
  // 骨1本を世界の座標で書く（R=向き・p=場所・j=もとの形での回る所・s=大きさ・kx,kz=太さ）
  bone(i, b, R, px, py, pz, jx, jy, jz, s, kx = 1, kz = 1) { const D = this.D, o = (i * TX + b * 3) * 4; for (let r = 0; r < 3; r++) { const a = R[r] * s * kx, e = R[3 + r] * s, d = R[6 + r] * s * kz; D[o + r * 4] = a; D[o + r * 4 + 1] = e; D[o + r * 4 + 2] = d; D[o + r * 4 + 3] = (r ? r === 1 ? py : pz : px) - (a * jx + e * jy + d * jz); } }
  // たもと：ひじから先の布が、重さで下へたれる。腕を下ろすと、うしろ下へながれる
  sode(R, sd, w) { const a = R[3], b = R[4], c = R[5], k = .10 + .55 * Math.max(0, b); let hx = .10 * sd * Math.max(0, b) + w * .5, hy = -1, hz = -k + w; const l = Math.hypot(hx, hy, hz); hx /= l; hy /= l; hz /= l; let x = b * hz - c * hy, y = c * hx - a * hz, z = a * hy - b * hx; const m = Math.hypot(x, y, z) || 1; Rt[0] = x / m; Rt[1] = y / m; Rt[2] = z / m; Rt[3] = a; Rt[4] = b; Rt[5] = c; Rt[6] = hx; Rt[7] = hy; Rt[8] = hz; }
  // 1人分を書く。P=姿勢、x,y,z,ry,s=場所・向き・大きさ、hs=頭の大きさ、wt=胴の太さ、wl=手足の太さ、tm=1 なら着物のたもとも、sw=肩はば
  write(i, P, x, y, z, ry, s, hs = 1, wt = 1, wl = 1, tm = 0, sw = 1, hw = 1) {
    const cr = cos(ry), sr = sin(ry), put = (b, R, ox, oy, oz, jx, jy, jz, kx = 1, kz = kx, k = 1) => { for (let c = 0; c < 3; c++) { W2[c * 3] = cr * R[c * 3] + sr * R[c * 3 + 2]; W2[c * 3 + 1] = R[c * 3 + 1]; W2[c * 3 + 2] = -sr * R[c * 3] + cr * R[c * 3 + 2]; } this.bone(i, b, W2, x + (cr * ox + sr * oz) * s, y + oy * s, z + (-sr * ox + cr * oz) * s, jx, jy, jz, s * k, kx, kz); };
    const px = P.p[0], py = P.p[1], pz = P.p[2], wz = 1 + (wt - 1) * 1.35, wc = (1 + (wt - 1) * .55) * sw; rot(P.pr[0], P.pr[1], P.pr[2], Rp); put(B.pel, Rp, px, py, pz, 0, .90, 0, wt, wz); rot(P.c[0], P.c[1], P.c[2], t1); mul(Rp, t1, Rc); half(Rp, Rc, Rs);
    const ax = px + Rp[3] * .10, ay = py + Rp[4] * .10, az = pz + Rp[5] * .10; put(B.spi, Rs, ax, ay, az, 0, 1.0, 0, wt, wz); const cx = ax + Rs[3] * .09, cy = ay + Rs[4] * .09, cz = az + Rs[5] * .09; put(B.che, Rc, cx, cy, cz, 0, 1.09, 0, wc, 1 + (wz - 1) * .5);
    const hx = cx + Rc[3] * .37, hy = cy + Rc[4] * .37, hz = cz + Rc[5] * .37; rot(P.h[0], P.h[1], P.h[2], t1); mul(Rc, t1, Rh); put(B.head, Rh, hx, hy, hz, 0, 1.46, 0, hw, 2 - hw, hs); { const H = this.head, a = hx + Rh[3] * .15, b = hz + Rh[5] * .15; H[0] = x + (cr * a + sr * b) * s; H[1] = y + (hy + Rh[4] * .15) * s; H[2] = z + (-sr * a + cr * b) * s; }
    for (let q = 0; q < 2; q++) {
      const sd = q ? 1 : -1, H = q ? P.hr : P.hl, E = q ? P.er : P.el, G = q ? P.gr : P.gl, DD = q ? P.dr : P.dl, X = sd * .195, grip = G[0] * G[0] + G[1] * G[1] + G[2] * G[2] > .01, b = grip ? .366 : .285, a = .27;
      // 肩：うでを上げると、肩も少し上がって内へ寄る
      let sx = cx + Rc[0] * X * wc + Rc[3] * .275, sy = cy + Rc[1] * X * wc + Rc[4] * .275, sz = cz + Rc[2] * X * wc + Rc[5] * .275, dx = H[0] - sx, dy = H[1] - sy, dz = H[2] - sz, d = Math.hypot(dx, dy, dz) || 1e-4; { const up = clamp(((dx * Rc[3] + dy * Rc[4] + dz * Rc[5]) / d + .15) / 1.15), u2 = up * up * (3 - 2 * up), l = .050 * u2, m = -.018 * u2 * sd; sx += Rc[3] * l + Rc[0] * m; sy += Rc[4] * l + Rc[1] * m; sz += Rc[5] * l + Rc[2] * m; dx = H[0] - sx; dy = H[1] - sy; dz = H[2] - sz; d = Math.hypot(dx, dy, dz) || 1e-4; }
      const dd = clamp(d, .10, a + b - .0012); dx /= d; dy /= d; dz /= d; const k = (a * a - b * b + dd * dd) / (2 * dd), hh = Math.sqrt(Math.max(0, a * a - k * k)); let ex = E[0], ey = E[1], ez = E[2]; const dt = ex * dx + ey * dy + ez * dz; ex -= dt * dx; ey -= dt * dy; ez -= dt * dz; const l = Math.hypot(ex, ey, ez) || 1; ex /= l; ey /= l; ez /= l; const kx = sx + dx * k + ex * hh, ky = sy + dy * k + ey * hh, kz = sz + dz * k + ez * hh, gx = sx + dx * dd, gy = sy + dy * dd, gz = sz + dz * dd, f = .285 / b, wx = kx + (gx - kx) * f, wy = ky + (gy - ky) * f, wz2 = kz + (gz - kz) * f;
      aim(kx - sx, ky - sy, kz - sz, -ex, -ey, -ez, Ru); put(q ? B.uaR : B.uaL, Ru, sx, sy, sz, X, 1.365, 0, wl); { const la = .5 + .5 * (Rc[3] * -Ru[3] + Rc[4] * -Ru[4] + Rc[5] * -Ru[5]), L = la * sd * 1.1; half(Rc, Ru, R2, Rc[0] * L, Rc[1] * L, Rc[2] * L); put(q ? B.sdR : B.sdL, R2, sx, sy, sz, X, 1.365, 0, wl); }
      aim(wx - kx, wy - ky, wz2 - kz, -ex, -ey, -ez, Rf); put(q ? B.faR : B.faL, Rf, kx, ky, kz, X, 1.095, 0, wl); half(Ru, Rf, R2); put(q ? B.elR : B.elL, R2, kx, ky, kz, X, 1.095, 0, wl); if (tm) { this.sode(Rf, sd, P.c[1] * .3); put(q ? B.tmR : B.tmL, Rt, kx, ky, kz, X, 1.095, 0, 1); }
      // 手。指先の向きと、親指がわの向き
      const free = DD[0] * DD[0] + DD[1] * DD[1] + DD[2] * DD[2] > .01, fx = free ? DD[0] : wx - kx, fy = free ? DD[1] : wy - ky, fz = free ? DD[2] : wz2 - kz; aim(fx, fy, fz, grip ? G[0] : Rf[6], grip ? G[1] : Rf[7], grip ? G[2] : Rf[8], R3); put(q ? B.hdR : B.hdL, R3, wx, wy, wz2, X, .81, 0, 1 + (wl - 1) * .4);
      const ox = wx - R3[3] * .083 - R3[0] * sd * .014, oy = wy - R3[4] * .083 - R3[1] * sd * .014, oz = wz2 - R3[5] * .083 - R3[2] * sd * .014; put(q ? B.grR : B.grL, R3, ox, oy, oz, 0, 0, 0); rot(...(q ? P.ho : P.lo), t1); put(q ? B.itR : B.itL, t1, ox, oy, oz, 0, 0, 0); { const h = q ? this.hand : this.handL; h[0] = x + (cr * ox + sr * oz) * s; h[1] = y + oy * s; h[2] = z + (-sr * ox + cr * oz) * s; }
      // 足
      const F = q ? P.fr : P.fl, O = q ? P.tr : P.tl, Y = sd * .088, Yw = Y * (1 + (wt - 1) * .55), jx = px + Rp[0] * Yw, jy = py + Rp[1] * Yw, jz = pz + Rp[2] * Yw; let ux = F[0] - jx, uy = F[1] - jy, uz = F[2] - jz, g = Math.hypot(ux, uy, uz) || 1e-4; const u = .42, v = .395, gg = clamp(g, .16, .8145); ux /= g; uy /= g; uz /= g; const m = (u * u - v * v + gg * gg) / (2 * gg), nn = Math.sqrt(Math.max(0, u * u - m * m)); let nx = P.kn[0] * sd, ny = P.kn[1], nz = P.kn[2]; const d2 = nx * ux + ny * uy + nz * uz; nx -= d2 * ux; ny -= d2 * uy; nz -= d2 * uz; const nl = Math.hypot(nx, ny, nz) || 1; nx /= nl; ny /= nl; nz /= nl; const qx = jx + ux * m + nx * nn, qy = jy + uy * m + ny * nn, qz = jz + uz * m + nz * nn, bx = jx + ux * gg, by = jy + uy * gg, bz = jz + uz * gg;
      aim(qx - jx, qy - jy, qz - jz, nx, ny, nz, Ru); put(q ? B.thR : B.thL, Ru, jx, jy, jz, Y, .90, 0, wl); half(Rp, Ru, R2); put(q ? B.hpR : B.hpL, R2, jx, jy, jz, Y, .90, 0, 1 + (wl - 1) * 1.05); aim(bx - qx, by - qy, bz - qz, nx, ny, nz, Rf); put(q ? B.shR : B.shL, Rf, qx, qy, qz, Y, .48, 0, wl); half(Ru, Rf, R2); put(q ? B.knR : B.knL, R2, qx, qy, qz, Y, .48, 0, wl); rot(O[0], O[1], O[2], t1); put(q ? B.ftR : B.ftL, t1, bx, by, bz, Y, .085, 0);
    }
    if (P.w[1] > -50) { rot(P.wr[0], P.wr[1], P.wr[2], t1); put(B.wld, t1, P.w[0], P.w[1], P.w[2], 0, 0, 0); if (P.w1[0] || P.w2[0]) for (let q = 0; q < 2; q++) { const w = q ? P.w2 : P.w1; rot(w[2], 0, 0, R2); mul(t1, R2, R3); put(q ? B.w2 : B.w1, R3, P.w[0] + t1[3] * w[0] + t1[6] * w[1], P.w[1] + t1[4] * w[0] + t1[7] * w[1], P.w[2] + t1[5] * w[0] + t1[8] * w[1], 0, 0, 0); } } else { rot(0, 0, 0, t1); this.bone(i, B.wld, t1, x, -60, z, 0, 0, 0, 1); }
  }
}
