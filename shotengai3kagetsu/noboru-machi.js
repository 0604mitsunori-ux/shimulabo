// のぼる（noboru.js）の部品：1つの街。家1.2万・灯りの点・車・電車・駅・モールと、上から見た下絵（G0・G1・G2）を焼く所
import { THREE, rng } from '/sims/shotengai-keiei/hito3d-geo.js';
import { city, michi, railX, MALL, LOTS, CELLS, UA, VA, HB, h1 } from './noboru-num.js';
const { sin, cos, abs, max, min, atan2 } = Math, two = (g, A) => { const b = new THREE.InstancedInterleavedBuffer(A, 8); g.setAttribute('iA', new THREE.InterleavedBufferAttribute(b, 4, 0)); g.setAttribute('iB', new THREE.InterleavedBufferAttribute(b, 4, 4)); g.instanceCount = A.length / 8; g.buf = b; return g; };
export { city, michi };
// 家のもとの形：足もと4・のき4・むね2 の10点、14三角。A=[x,z,向き,形, はば,おく,高さ,たね]…
export function ieGeo(A) {
  const g = new THREE.InstancedBufferGeometry(), P = [], c = [[-.5, -.5], [.5, -.5], [.5, .5], [-.5, .5]]; for (const y of [0, 1]) for (const [x, z] of c) P.push(x, y, z); P.push(-.5, 2, 0, .5, 2, 0); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3));
  const I = []; for (let i = 0; i < 4; i++) { const j = (i + 1) % 4; I.push(i, i + 4, j + 4, i, j + 4, j); } I.push(4, 8, 9, 4, 9, 5, 6, 9, 8, 6, 8, 7, 5, 9, 6, 7, 8, 4); g.setIndex(I); return two(g, A);
}
export const quadGeo = () => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
const pk = (g, a, k) => { g.setAttribute('position', new THREE.BufferAttribute(a, 3)); g.setAttribute('aK', new THREE.BufferAttribute(k, 4, true)); return g; };
export function tenGeo(P) { const n = P.length / 6, a = new Float32Array(n * 3), k = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { const j = i * 6; a[i * 3] = P[j]; a[i * 3 + 1] = P[j + 1]; a[i * 3 + 2] = P[j + 2]; k[i * 4] = P[j + 3]; k[i * 4 + 1] = P[j + 4] * 255; k[i * 4 + 2] = min(255, P[j + 5] * 100); } return pk(new THREE.BufferGeometry(), a, k); }
// 動く車：[道の番地, はじめの場所, たて横], 速さ
export function carGeo(n) { const r = rng(88), a = new Float32Array(n * 3), k = new Uint8Array(n * 4), L = [...UA.map(x => [x, 0]), ...VA.map(x => [x, 1])].filter(l => abs(l[0]) < 8200), w = L.map(l => 1 / (1 + abs(l[0]) / 1500)), s = w.reduce((p, q) => p + q, 0); for (let i = 0; i < n; i++) { let q = r() * s, j = 0; while (j < L.length - 1 && (q -= w[j]) > 0) j++; const d = r() < .5 ? 1 : -1, l = L[j]; a[i * 3] = l[0] + (l[1] ? 1 : -1) * d * (2 + (r() < .4 ? 3 : 0)); a[i * 3 + 1] = r() * 9600; a[i * 3 + 2] = l[1]; k[i * 4 + 1] = r() * 255; k[i * 4 + 2] = 70 + r() * 30; k[i * 4 + 3] = (30 + d * (9 + r() * 7)) / 60 * 255; } return pk(new THREE.BufferGeometry(), a, k); }
// 街ぜんぶの灯りの粒（区画632 × 乱数の点 FN こ）
export const FN = 420;
export function hataGeo() { const r = rng(5), g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from({ length: FN * 4 }, () => r()), 4)); return two(g, new Float32Array(CELLS.flatMap((C, i) => [C.u0, C.u1, C.v0, C.v1, C.al, C.n, C.ty, h1(i, 4)]))); }
const CARS = 9;   // 電車の車両の数（1本あたり）
// 駅・ホーム・モール（うしろの18こは、電車）
export function eki() {
  const X = [], add = (x, z, ro, k, w, d, h, s = .3) => X.push(x, z, ro, k, w, d, h, s); add(208, 0, 0, 3, 15, 46, 10.5, .81); add(199, 0, 0, 3, 8, 26, 6.5, .33); for (const s of [-1, 1]) for (let i = 0; i < 4; i++) add(railX((i - 1.5) * 46) + s * 7.6, (i - 1.5) * 46, 0, 5, 4.6, 45.6, 4.6, .5); for (const [x, z, w, d, h, s] of [[178, -30, 14, 12, 21, .42], [193, -31, 13, 13, 30, .61], [176, 30, 12, 12, 24, .77], [191, 31, 15, 13, 17, .23]]) add(x, z, 0, 3, w, d, h, s);
  { const m = MALL, c = cos(m.a), s = sin(m.a), at = (x, z) => [m.x + x * c + z * s, m.z - x * s + z * c], B = (x, z, w, d, h, k, q) => add(...at(x, z), m.a, k, w, d, h, q); B(0, -30, m.w, 130, 15, 7, .2); B(-40, -36, 150, 92, 21, 7, .5); B(86, -20, 44, 60, 27, 7, .8); B(-150, 60, 5, 5, 34, 8, .4); }
  const nx = X.length / 8; for (let i = 0; i < CARS * 2; i++) add(0, 0, 0, 6, 19.4, 2.9, 3.7, i / 18); return { X: new Float32Array(X), nx };
}
// 下絵用に、通りの店と家の屋根
const yane = () => { const R = []; for (const l of LOTS) if (l.t !== 'yoko' && l.t !== 'roji') { const d = l.t === 'mise' ? l.dp || 10 : l.t === 'chu' ? 0 : l.t === 'man' ? 11 : 8, b = l.t === 'mise' ? 0 : l.t === 'man' ? 3.2 : 2; if (d) R.push(l.x, l.s * (HB + b + d / 2), 0, l.t === 'ie' ? 0 : 3, l.w - .3, d, 6, h1(l.sd)); } return new Float32Array(R); };
// 電車を走らせる。t 秒、sp はやさ（m/秒）
export function densha(g, nx, t, sp) { const a = g.buf.array, L = 5200; for (let q = 0; q < 2; q++) { const dir = q ? -1 : 1, s0 = (((t * sp + q * 2700) % (L * 2)) + L * 2) % (L * 2) - L; for (let i = 0; i < CARS; i++) { const z = dir * (s0 - i * 20.1), k = (nx + q * CARS + i) * 8, x = railX(z) + dir * 2.0, x1 = railX(z + 1) + dir * 2.0; a[k] = x; a[k + 1] = z; a[k + 2] = atan2(-1, x1 - x); } } g.buf.needsUpdate = true; g.head = [a[nx * 8], a[nx * 8 + 1]]; }

// ---- 下絵を焼く。V＝Noboru（rd・fq・fs・fc を使う）、mt＝{q:道と屋根, p:点, c:1枚に}、done(番号, 絵)。yield の前に、描く設定をもとへもどす（間に、ふつうの絵が描かれるため）
export function* yaku(V, D, mt, small, done) {
  const r = V.rd, LF = THREE.LinearFilter, sc = new THREE.Scene(), cam = new THREE.Camera(), mk = (n, o) => new THREE.WebGLRenderTarget(n, n, { depthBuffer: false, stencilBuffer: false, minFilter: LF, magFilter: LF, ...o }), add = (m, g, P) => { const e = P ? new THREE.Points(g, m) : new THREE.Mesh(g, m); e.frustumCulled = false; e.matrixAutoUpdate = false; sc.add(e); return e; };
  const lane = A => { const n = A.length / 6, a = new Float32Array(n * 8); for (let i = 0; i < n; i++) for (let k = 0; k < 6; k++) a[i * 8 + k] = A[i * 6 + k]; return two(quadGeo(), a); }, roof = A => two(quadGeo(), A), cc = new THREE.Color(), S = small ? 1024 : 2048;
  const g1 = lane(D.L); yield; const g2 = lane(D.L2), g3 = roof(D.F), g4 = roof(yane()), g5 = roof(D.X.slice(0, D.nx * 8)); yield; const m1 = add(mt.q, g1), m2 = add(mt.q, g2), m3 = add(mt.q, g3), m4 = add(mt.q, g4), m5 = add(mt.q, g5), p1 = add(mt.p, V.gTen, 1), all = [m1, m2, m3, m4, m5, p1], go = (rt, L) => { for (const m of all) m.visible = L.includes(m); r.setRenderTarget(rt); r.render(sc, cam); }, set = (rt, v) => { r.getClearColor(cc); r.autoClear = false; r.setRenderTarget(rt); if (v !== undefined) { r.setClearColor(new THREE.Color(v, v, v), 1); r.clear(true, false, false); } }, end = () => { r.setRenderTarget(null); r.setClearColor(cc, 1); r.autoClear = true; };
  let i = 0; for (const [half, N, siz, pw] of [[320, S, 24, 1.25], [2560, S, 26, 1.1], [10240, 1024, 0, 0]]) {   // [半分の広さm, 画素, 点の大きさm, 点の強さ]
    const A = mk(N, {}), B = siz ? mk(N, V.hdr ? { type: THREE.HalfFloatType } : {}) : null, O = mk(N, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, anisotropy: 4 }), u = () => { mt.q.uniforms.uHf.value = mt.p.uniforms.uHf.value = half; }, big = half > 5000;
    u(); set(A, .105); mt.q.uniforms.uMd.value = 0; go(A, big ? [m2] : [m1, m2]); end(); yield; u(); set(A); mt.q.uniforms.uMd.value = 1; go(A, big ? [m5] : [m3, m4, m5]); end(); yield;
    if (B) { u(); set(B, 0); mt.p.uniforms.uSz.value = max(2.4, siz / (half * 2 / N)); mt.p.uniforms.uPw.value = pw; go(B, [p1]); end(); yield; } set(O); const c = mt.c.uniforms; c.tA.value = A.texture; c.tB.value = B ? B.texture : V.t0; V.fq.material = mt.c; r.render(V.fs, V.fc); end(); A.dispose(); B?.dispose(); done(i++, O); yield;
  } for (const g of [g1, g2, g3, g4, g5]) g.dispose();
}
