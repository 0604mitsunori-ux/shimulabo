// チェス 3D：元の計算（model.js の駒の動き・ルール・読み）を、盤・駒・書斎にうつす
import { THREE, Cine, V3, clamp, lerp, damp, smooth, rng } from '../../assets/cine/core.js';
import { Snd } from '../../assets/cine/sound.js';
import { qs } from '../../assets/cine/kit.js';
import { g as M } from './model.js';
import { shapes, Set3, TALL } from './pieces.js';
import { room, TY } from './room.js';
const PI = Math.PI, H = Math.hypot, og = qs.get('og'), E = M.E; export const S = { auto: false, cam: 'play', mat: 'wood' }, hooks = {}, set = {}; export let c, snd; let W, P, key = '', arrowsM = [], rings = [], pops = [], spk, conf, starsM, lb = {}, topple = null, bnO = null, trayAt = new Map(), mx = new THREE.Matrix4(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), v1 = V3(), v2 = V3(), one = V3(1, 1, 1), UP = V3(0, 1, 0), HT = [0, .8, 1.05, 1.1, .85, 1.35, 1.5];
// 盤の座標 (u,v)：自分から見た左上が (0,0)。3Dの場所は、盤をまわしても変わらない
const wx = u => M.flip ? 4 - u : u - 4, wz = v => M.flip ? 4 - v : v - 4;
export async function boot() {
  const L = p => hooks.load?.(p), nx = () => new Promise(r => setTimeout(r, 0)); c = new Cine(document.getElementById('view3d'), { fov: 26, look: { lift: [.006, .004, .003], gain: [1.04, 1, .95], sat: 1.10, con: .13, vig: .26 }, bloom: .42, threshold: 1.25, near: .5, far: 140, ao: .85, aoR: .55, aoFar: 45, dof: .05, minDist: 5, maxDist: 46, minPh: .16, maxPh: 1.54, wide: .1, shadow: 2048, grain: .010 }); L(.05); await nx();
  W = await room(c, nx); L(.5); await nx(); const G = await shapes(nx, c.q >= 2 ? .0115 : .015); L(.85); P = new Set3(c.scene, G, 14); P.use(S.mat); W.mat(S.mat); await nx(); things(); sounds(); const cv = c.canvas; cv.tabIndex = 0; cv.setAttribute('role', 'application'); cv.setAttribute('aria-label', 'チェスの盤。自分の駒をタップすると、動ける所が光ります。矢印キーとEnterでも動かせます');
  M.bindIn(cv); cv.addEventListener('pointerdown', () => { c.noDrag = !!M.drag; }); for (const k of ['pointerup', 'pointercancel']) addEventListener(k, () => { c.noDrag = false; });
  if (og) { M.demo(M.LABP.mid); S.cam = 'near'; } M.auto = () => S.auto; c.onResize = () => { key = ''; }; cam(true); c.on(tick); window.V = { S, c, M, W, P, hooks, set, halt, auto, px: M.px }; c.start(); L(1); if (!og) M.redrop();
}
set.cam = v => { S.cam = v; key = ''; }; set.mat = v => { S.mat = v; P.use(v); W.mat(v); c.envK(c._ek ?? 1); };
// ───── カメラ ───── 盤の全部が入る距離を、画面の形から決める
const fit = (ph, w = 4.95, top = 1.5) => { const a = c.cw / c.ch, f = Math.tan(13 * PI / 180), s = Math.sin(ph), k = Math.cos(ph); return Math.max(w / (f * a) + 4.7 * k, (4.9 * s + top * k + .25) / f + .5); };
function cam(snap) {
  const m = M.view, mate = m.tk > 1.01, k = [S.cam, M.flip, mate, M.mode === 'brain', Math.round(m.tx), Math.round(m.ty)].join(); if (k === key && !snap) return; const first = !key; key = k; const b = M.flip ? PI : 0, sg = M.flip ? -1 : 1, a = c.cw / c.ch, tall = a < 1; let v;
  if (og) v = { tgt: [.3, .45, .4], dist: 13.5, th: -.52, ph: .40 }; else if (mate) v = { tgt: [wx(m.tx) * .9, .55, wz(m.ty) * .9], dist: tall ? 13 : 9.5, th: b + (m.tx > 4 ? -.42 : .42), ph: .52 };
  else if (S.cam === 'top') v = { tgt: [0, 0, 0], dist: fit(1.5, 5.0, .3), th: b, ph: 1.535 }; else if (S.cam === 'seat') v = { tgt: [0, .35, -.3 * sg], dist: fit(.56, tall ? 4.9 : 5.6, 1.6) * (tall ? 1 : .96), th: b, ph: .56 }; else if (S.cam === 'near') v = { tgt: [0, .55, .4 * sg], dist: tall ? 17 : 13, th: b - .46, ph: .36 };
  else v = { tgt: [0, .1, (tall ? .15 : .42) * sg], dist: fit(.96), th: b, ph: .96 };
  c.view(v, { snap: snap || first, k: mate ? 1.7 : 2.8 }); c.o.dof = mate || S.cam === 'near' ? .20 : S.cam === 'seat' ? .09 : 0; if (og) c.o.dof = .22;
}
// ───── 画面の点と、盤のます ─────
const prj = (x, y, z) => { v1.set(x, y, z).project(c.cam); return [(v1.x * .5 + .5) * c.cw, (.5 - v1.y * .5) * c.ch]; };
M.px = s => { if (!c) return [0, 0, 1, 1]; const [u, v] = M.uvOf(s); return [...prj(wx(u), 0, wz(v)), c.cw, c.ch]; };
const PL = new THREE.Plane(UP, 0); M.uv = (px, py) => { const R = (c._rc ||= new THREE.Raycaster()); R.setFromCamera(new THREE.Vector2(px / c.cw * 2 - 1, 1 - py / c.ch * 2), c.cam); if (!R.ray.intersectPlane(PL, v2)) return [-9, -9]; return M.flip ? [4 - v2.x, 4 - v2.z] : [v2.x + 4, v2.z + 4]; };
M.near = (px, py, list, B) => { let best = -1, bd = 1e9; const gs = M.sqOf(...M.uv(px, py)); for (const s of list) { const [u, v] = M.uvOf(s), x = wx(u), z = wz(v), h = B.b[s] ? HT[Math.abs(B.b[s])] * .92 : 0, a = prj(x, 0, z), b = h ? prj(x, h, z) : a, r = c.cam.matrixWorld.elements, e = prj(x + r[0], r[1], z + r[2]), un = H(e[0] - a[0], e[1] - a[1]) || 1, dx = b[0] - a[0], dy = b[1] - a[1], t = h ? clamp(((px - a[0]) * dx + (py - a[1]) * dy) / (dx * dx + dy * dy || 1)) : 0; let d = H(px - a[0] - dx * t, py - a[1] - dy * t) / un; if (s === gs) d -= .16; if (d < bd) { bd = d; best = s; } } return bd < .60 ? best : -1; };
// ───── 矢印・輪・火花・紙ふぶき・星 ─────
function things() {
  { const g = new THREE.BufferGeometry(), p = [], I = [], N = 26; for (let i = 0; i <= N; i++) for (const s of [-1, 1]) p.push(i / N, s, 0); for (let i = 0; i < N; i++) { const a = i * 2; I.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } const b = p.length / 3; p.push(0, -2.3, 1, 0, 2.3, 1, 1, 0, 1); I.push(b, b + 1, b + 2); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(I);
    for (let i = 0; i < 4; i++) { const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, uniforms: { A: { value: V3() }, B: { value: V3() }, w: { value: .15 }, col: { value: new THREE.Color() }, al: { value: 1 }, t: { value: 0 }, h: { value: .4 }, fl: { value: 0 } }, vertexShader: 'uniform vec3 A,B;uniform float w,h;varying vec2 vQ;void main(){vec3 d=B-A;float L=length(d);d/=L;vec3 s=vec3(-d.z,0.,d.x);float hd=.46,e=1.-hd/L,k=position.z>.5?mix(e,1.,position.x):position.x*e;vec3 p=A+d*L*k+s*position.y*w*(position.z>.5?1.:mix(.62,1.,k));p.y+=.07+h*4.*k*(1.-k);vQ=vec2(k*L,position.z>.5?0.:position.y);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}', fragmentShader: 'uniform vec3 col;uniform float al,t,fl;varying vec2 vQ;void main(){float f=fl>0.?.62+.38*sin(vQ.x*7.-t*8.):1.;float e=smoothstep(.55,1.,abs(vQ.y));gl_FragColor=vec4(col*(.86+.75*e)*f,min(1.,al*(1.02+.3*e)));}' })); m.frustumCulled = false; m.renderOrder = 5; m.visible = false; m.userData.noMirror = true; c.scene.add(m); arrowsM.push(m); } }
  for (let i = 0; i < 5; i++) { const m = new THREE.Mesh(new THREE.RingGeometry(.86, 1, 64).rotateX(-PI / 2), new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false })); m.visible = false; m.position.y = .02; m.renderOrder = 4; c.scene.add(m); rings.push({ m, t: 9 }); }
  { const n = 160, g = new THREE.PlaneGeometry(1, 1), m = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 vU;varying vec3 vC;varying float vA;void main(){vU=uv*2.-1.;vC=instanceColor;vec4 o=instanceMatrix*vec4(0.,0.,0.,1.);float s=length(instanceMatrix[0].xyz);vA=length(instanceMatrix[1].xyz)/max(s,1e-4);vec4 p=viewMatrix*o;p.xy+=position.xy*s;gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec2 vU;varying vec3 vC;varying float vA;void main(){float r=length(vU);if(r>1.)discard;gl_FragColor=vec4(vC*(1.+3.*exp(-r*r*6.)),exp(-r*r*3.)*vA);}' }), n); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); m.frustumCulled = false; m.count = 0; m.renderOrder = 6; c.scene.add(m); spk = { m, L: [], n }; }
  { const n = 110, m = new THREE.InstancedMesh(new THREE.BoxGeometry(.17, .006, .11), new THREE.MeshStandardMaterial({ roughness: .4, metalness: .2 }), n); m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3); m.frustumCulled = false; m.count = 0; m.castShadow = true; c.scene.add(m); conf = { m, L: [], n }; }
  { const s = new THREE.Shape(); for (let i = 0; i < 10; i++) { const a = PI / 2 + i * PI / 5, r = i & 1 ? .125 : .27; s[i ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } s.closePath(); const m = starsM = new THREE.InstancedMesh(new THREE.ExtrudeGeometry(s, { depth: .05, bevelEnabled: true, bevelSize: .025, bevelThickness: .035, bevelSegments: 2 }).translate(0, 0, -.025), new THREE.MeshStandardMaterial({ color: '#ffc93c', metalness: .7, roughness: .26, emissive: '#d98200', emissiveIntensity: .75 }), 8); m.count = 0; m.castShadow = true; m.frustumCulled = false; c.scene.add(m); }
  lb.tap = c.label('光る駒をタップ！', V3(), { cls: 'cg-g' }).show(false); lb.go = c.label('緑のマスへ 動かそう', V3(), { cls: 'cg-g' }).show(false); lb.tap.key = lb.go.key = 1;
}
const col = new THREE.Color(), cs = x => { if (!x.startsWith('rgba')) return col.set(x); const a = x.match(/[\d.]+/g); return col.setRGB(a[0] / 255, a[1] / 255, a[2] / 255, THREE.SRGBColorSpace); };
M.fx = (k, ...a) => {
  if (!c || !spk) return; const R = Math.random;
  if (k === 'ring') { const r = rings.find(r => r.t > .7) || rings[0]; r.t = 0; r.m.position.set(wx(a[0]), .02, wz(a[1])); r.m.material.color.copy(cs(a[2])).multiplyScalar(1.6); }
  if (k === 'burst') for (let i = 0; i < a[3]; i++) { const b = R() * 6.28, s = 1 + R() * 2.6; spk.L.push({ p: [wx(a[0]), .45, wz(a[1])], v: [Math.cos(b) * s, 1.6 + R() * 3.4, Math.sin(b) * s], g: 8, t: 0, d: .5 + R() * .55, c: cs(a[2]).clone(), s: .06 + R() * .09, a: 1 }); }
  if (k === 'dust') for (let i = 0; i < a[2] * 2; i++) { const b = R() * 6.28; spk.L.push({ p: [wx(a[0]) + Math.cos(b) * .3, .05, wz(a[1]) + Math.sin(b) * .3], v: [Math.cos(b) * .8, .18 + R() * .25, Math.sin(b) * .8], g: 0, t: 0, d: .45 + R() * .3, c: cs('#e8d0a0').clone().multiplyScalar(.35), s: .16 + R() * .16, a: .22 }); }
  if (k === 'pop') { const l = c.label(a[2], V3(wx(a[0]), 1.6, wz(a[1])), { cls: 'cg-p' }); l.key = 1; l.pr = 99; pops.push({ l, t: 0 }); }
  if (k === 'conf') { const o = a[1]; conf.L.push({ p: [(R() - .5) * 13, 6 + R() * 5, (R() - .5) * 9], v: [(R() - .5) * 1.4, -1 - R() * 1.4, (R() - .5) * 1.4], r: [R() * 6, R() * 6, R() * 6], w: [(R() - .5) * 7, (R() - .5) * 7, (R() - .5) * 7], t: 0, d: 4.6, c: cs(o.c).clone() }); }
};
function particles(dt) {
  { const m = spk.m, L = spk.L; let n = 0; for (let i = L.length - 1; i >= 0; i--) { const p = L[i]; p.t += dt; if (p.t > p.d) { L.splice(i, 1); continue; } p.v[1] -= p.g * dt; if (!p.g) for (const j of [0, 2]) p.v[j] *= Math.exp(-3 * dt); for (let j = 0; j < 3; j++) p.p[j] += p.v[j] * dt; if (p.p[1] < .03) { p.p[1] = .03; p.v[1] *= -.35; } if (n >= spk.n) continue; const k = p.t / p.d, s = p.s * (p.g ? 1 : 1 + k * 1.8); mx.makeScale(s, s * p.a * (1 - k), s).setPosition(...p.p); m.setMatrixAt(n, mx); m.setColorAt(n, p.c); n++; } m.count = n; m.visible = n > 0; if (n) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; } }
  { const m = conf.m, L = conf.L; let n = 0; for (let i = L.length - 1; i >= 0; i--) { const p = L[i]; p.t += dt; if (p.t > p.d) { L.splice(i, 1); continue; } const fl = Math.abs(p.p[0]) < 4.6 && Math.abs(p.p[2]) < 4.6 ? .02 : TY + .02, on = p.p[1] <= fl; if (!on) { for (let j = 0; j < 3; j++) { p.r[j] += p.w[j] * dt; p.p[j] += (p.v[j] + (j !== 1 ? Math.sin(p.t * 3 + p.w[j]) * .5 : 0)) * dt; } if (p.p[1] <= fl) { p.p[1] = fl; p.r[0] = p.r[2] = 0; } } if (n >= conf.n) continue; q1.setFromEuler(new THREE.Euler(...p.r)); const s = 1 - smooth(p.d - .5, p.d, p.t); mx.compose(v1.set(...p.p), q1, v2.set(s, s, s)); m.setMatrixAt(n, mx); m.setColorAt(n, p.c); n++; } m.count = n; m.visible = n > 0; if (n) { m.instanceMatrix.needsUpdate = true; m.instanceColor.needsUpdate = true; } }
  for (const r of rings) { r.t += dt; const k = r.t / .7; r.m.visible = k < 1; if (k < 1) { const s = .3 + k * 1.2; r.m.scale.set(s, 1, s); r.m.material.opacity = (1 - k) * .9; } }
  for (let i = pops.length - 1; i >= 0; i--) { const p = pops[i]; p.t += dt; p.l.p.y = 1.6 + p.t * .5; if (p.t > 1.3) { p.l.remove(); pops.splice(i, 1); } }
}
// ───── 駒 ─────
const yawOf = (p, s) => Math.abs(p) === 2 ? (p > 0 ? -PI / 2 - .42 : -PI / 2 + .42) : Math.abs(p) === 6 ? 0 : (s * 2.39) % 6.28;
// 取った駒のならべ方。広い画面では盤の横、せまい画面では盤の前後
function tray(p, i, o) { const side = p > 0 ? -1 : 1, wide = c.cw / c.ch > 1.12; if (wide) return o.set(side * (5.55 + (i >> 3) * .82), TY, side * (4.0 - (i & 7) * .80)); return o.set((M.flip && M.mode === 'cpu' ? -1 : 1) * (-4.3 + i * .56), TY, side * 5.5); }
function place(p, x, y, z, { yaw = 0, lean = null, k = 0, glow = 0, s = 1 } = {}) { q1.setFromAxisAngle(UP, yaw); if (k && lean) { q2.setFromAxisAngle(lean, k); q1.premultiply(q2); } mx.compose(v1.set(x, y, z), q1, v2.set(s, s, s)); P.add(p, mx, glow); }
function men(dt, t) {
  P.begin(); const at = M.attract() && !M.RM, F = M.fall, T = M.T, G = M.G; if (!F) topple = null; let bad = null;
  for (const p of M.pcs) {
    const x = wx(p.u), z = wz(p.v), y = Math.max(0, M.zz(p, at)), yaw = yawOf(p.p, p.yw ??= p.s), sel = p === M.sel, gl = sel ? .9 + .2 * Math.sin(t * 6) : at && T > 1.1 && (p.s === 100 || p.s === 118) ? .75 + .35 * Math.sin(t * 6) : p.bob > 0 ? .8 : 0;
    if (F && F.p === p) { // たおれるキング：あいている向きをえらぶ
      if (!topple || topple.p !== p) { const pr = F.dir * (M.flip ? -1 : 1); let b = null, bs = -1e9; for (let i = 0; i < 16; i++) { const a = i / 16 * PI * 2, dx = Math.cos(a), dz = Math.sin(a); let sc = dx * pr * .25 + dz * .12 * (M.flip ? -1 : 1); for (const o of M.pcs) if (o !== p) { const ex = wx(o.u) - x, ez = wz(o.v) - z, l = ex * dx + ez * dz, w = Math.abs(ex * dz - ez * dx); if (l > 0 && l < 2.1 && w < .62) sc -= 2.2 - l * .5 - w; } if (sc > bs) { bs = sc; b = [dx, dz]; } } topple = { p, d: b }; }
      const [dx, dz] = topple.d, th = F.th / 1.5 * 1.655, r = .34, ax = v2.set(dz, 0, -dx).clone(), cx = x + dx * r, cz = z + dz * r; q2.setFromAxisAngle(ax, th); v1.set(-dx * r, 0, -dz * r).applyQuaternion(q2); q1.setFromAxisAngle(UP, yaw).premultiply(q2); mx.compose(V3(cx + v1.x, v1.y + .004, cz + v1.z), q1, one); P.add(p.p, mx, 0); continue; }
    let k = -(p.tilt || 0) * (M.flip ? -1 : 1), lean = v2.set(0, 0, 1).clone(); if (p.w0 !== undefined) { const q = T - p.w0; if (q < .8 && !M.RM) { const a = p.wa * .8 * Math.exp(-q * 7) * Math.sin(q * 34); k += a; } } place(p.p, x, y, z, { yaw, lean, k, glow: gl });
  }
  const n = { 1: 0, [-1]: 0 }; for (const g of G.taken) { const s = Math.sign(g.p), i = n[s]++; if (T < g.at) continue; const o = tray(g.p, i, V3()); place(g.p, o.x, o.y, o.z, { yaw: yawOf(g.p, i * 7) }); }
  for (const f of M.fly) { const q = clamp(f.t / f.d), e = q * q * (3 - 2 * q), o = tray(f.p, Math.max(0, f.k), V3()), x0 = wx(f.u0), z0 = wz(f.v0), y = lerp(0, TY, e) + Math.sin(q * PI) * 2.5; place(f.p, lerp(x0, o.x, e), y, lerp(z0, o.z, e), { yaw: yawOf(f.p, Math.max(0, f.k) * 7), lean: V3(o.z - z0, 0, -(o.x - x0)).normalize(), k: Math.sin(q * PI) * .9 }); }
  P.end();
}
// ───── ますの光 ─────
const setP = (t, s, r, g, b, a) => { const i = ((s >> 4) * 8 + (s & 7)) * 4, d = t.image.data; d[i] = r; d[i + 1] = g; d[i + 2] = b; d[i + 3] = a; }; let mkO = '';
function marks(t) {
  const F = W.fill, B = W.mark, G = M.G, b = G.B, T = M.T; F.image.data.fill(0); B.image.data.fill(0); const f = (s, r, g, bb, a) => setP(F, s, r, g, bb, a * 255), m = (s, r, g, bb, n) => setP(B, s, r, g, bb, n * 25.5);
  if (G.last && M.mode !== 'brain') { f(E.mFrom(G.last), 255, 190, 40, .30); f(E.mTo(G.last), 255, 190, 40, .46); } for (const s of M.hungNow()) m(s, 255, 84, 44, 5);
  if (M.mode === 'dojo' && M.DOJO[M.dj.i].st) M.DOJO[M.dj.i].st.forEach((n, i) => { if (!(M.dj.k >> i & 1)) m(E.sq(n), 255, 204, 70, b.b[E.sq(n)] ? 4 : 0); });
  if (!G.over && T > M.busy && b.inCheck()) m(b.king(b.side), 255, 40, 10, 6); if (M.attract()) for (const n of ['e2', 'g1']) f(E.sq(n), 60, 225, 150, .45 + .25 * Math.sin(t * 5));
  if (M.sel) { f(M.sel.s, 60, 215, 170, .55); for (const q of M.tg) { const bad = q.bad; if (q.cap) m(q.s, ...(bad ? [255, 110, 60] : [255, 200, 40]), 3); else m(q.s, ...(bad ? [255, 92, 48] : [70, 226, 150]), bad ? 2 : 1); if (q.s === M.hov) f(q.s, 255, 255, 255, .38); } }
  F.needsUpdate = B.needsUpdate = true; const U = W.bU; U.t.value = t % 1000; U.vf.value = M.flip ? -1 : 1; const kh = M.kshow > T && M.hov >= 0; U.kc.value.set(M.hov & 7, M.hov >> 4, 0, kh ? 1 : 0);
}
function tick(dt, t) {
  const G = M.G; if (!G) return; cam(); men(dt, t); marks(t); particles(dt);
  M.arrows.slice(0, 4).forEach((a, i) => { const m = arrowsM[i], u = m.material.uniforms, [x0, z0] = M.uvOf(E.mFrom(a.m)), [x1, z1] = M.uvOf(E.mTo(a.m)); m.visible = true; u.A.value.set(wx(x0), 0, wz(z0)); u.B.value.set(wx(x1), 0, wz(z1)); u.w.value = a.w; const L = u.A.value.distanceTo(u.B.value); u.h.value = .18 + .13 * L; u.col.value.copy(cs(`rgba(${a.c},1)`)); u.al.value = a.a; u.t.value = t; u.fl.value = a.dash ? 1 : 0; }); for (let i = Math.min(4, M.arrows.length); i < 4; i++) arrowsM[i].visible = false;
  { let n = 0; if (M.mode === 'dojo' && M.DOJO[M.dj.i].st) M.DOJO[M.dj.i].st.forEach((s, i) => { if (M.dj.k >> i & 1) return; const q = E.sq(s), [u, v] = M.uvOf(q), on = G.B.b[q]; q1.setFromEuler(new THREE.Euler(-.42, (M.flip ? PI : 0) + (M.RM ? 0 : Math.sin(t * 1.7 + i) * .75), 0, 'YXZ')); mx.compose(v1.set(wx(u), (on ? 1.75 : .52) + (M.RM ? 0 : Math.sin(t * 2.6 + i) * .05), wz(v)), q1, v2.setScalar(on ? 1 : 1.5)); starsM.setMatrixAt(n++, mx); }); starsM.count = n; starsM.visible = n > 0; starsM.instanceMatrix.needsUpdate = true; }
  const at = M.attract() && M.T > 1.3 && !S.auto && !og; lb.tap.show(at); if (at) lb.tap.p.set(wx(4.5), 1.55, wz(6.5)); const gg = !!M.sel && G.mv.length < 1 && !M.SV.ok && (M.mode === 'cpu' || M.mode === 'two'); lb.go.show(gg); if (gg) lb.go.p.set(wx(4), .2, wz(3.1));
  const sp = M.spot; c.sunL.intensity = 3.3 * (1 - .52 * sp); c.scene.environmentIntensity = .62 * (1 - .45 * sp); W.bg.material.uniforms.k.value = .62 * (1 - .5 * sp); W.spot.intensity = 420 * sp; if (sp > 0 && M.fall?.p) { const p = M.fall.p; W.spot.target.position.set(wx(p.u), .3, wz(p.v)); W.spot.position.set(wx(p.u) - 3, 13, wz(p.v) + 5); W.spot.target.updateMatrixWorld(); } if (M.shake > 0) c.shake(M.shake * 1.1);
  if (M.banner !== bnO) { bnO = M.banner; hooks.banner?.(bnO); } hooks.data?.();
}
// ───── 音 ───── 木の駒を置く音は、短い雑音と、低い木のひびき
function sounds() { snd = new Snd(document.getElementById('kSnd')); const kn = (v, big) => { const w = S.mat === 'wood', f = w ? 1 : S.mat === 'stone' ? 1.7 : 2.3; snd.hit({ f: 2100 * f, q: 1.1, dur: .045, v: .42 * v, wet: .25 }); snd.note(330 * f, { type: 'triangle', to: 210 * f, dur: .09, v: .26 * v, wet: .3, at: .002 }); snd.note(146 * f, { type: 'sine', to: 96 * f, dur: .13, v: .30 * v, wet: .25, at: .002 }); if (!w) snd.note(1900 * f / 1.7, { dur: S.mat === 'metal' ? .7 : .16, v: .045 * v, wet: .6 }); if (big) snd.hit({ f: 700, q: .8, dur: .16, v: .25, delay: .02 }); };
  const A = { knock: v => kn(v ?? 1), cap: () => kn(1.15, 1), lift: () => snd.hit({ f: 2600, q: 1, dur: .05, v: .08 }), check: () => { snd.bell(740, .10); snd.note(988, { type: 'triangle', dur: .5, v: .10, delay: .1 }); }, win: () => [523, 659, 784, 1047, 1319].forEach((f, i) => snd.note(f, { type: 'triangle', dur: .6, v: .12, delay: i * .1 })), lose: () => [392, 349, 294].forEach((f, i) => snd.note(f, { dur: .6, v: .12, delay: i * .18 })), ng: () => snd.bad(), star: () => { snd.note(1319, { type: 'triangle', dur: .16, v: .1 }); snd.note(1760, { type: 'triangle', dur: .3, v: .1, delay: .07 }); } }; M.se = (k, ...a) => A[k]?.(...a); }
// ───── 通しで見る ───── 記録にさわらない見本。終わったら、元の対局にもどす
let tm = [], keep = null, id = 0; const clr = () => { tm.forEach(clearTimeout); tm = []; id++; }, at = (s, f) => { const k = id; tm.push(setTimeout(() => { if (k === id && S.auto) f(); }, s * 1000)); }, OPERA = '4kb1r/p2n1ppp/4q3/4p1B1/4P3/1Q6/PPP2PPP/2KR4 w k - 1 16';
const TR = [
  [5.0, '① 盤と、32この駒', '白と黒が、16こずつ。白が先に動く', () => { S.cam = 'near'; M.demo(undefined, true); at(1.6, () => c.view({ th: .5 }, { k: .55 })); }],
  [6.4, '② 駒は、1手に1つ動かす', 'ナイトはL字にジャンプ。ほかの駒をとびこせる', () => { S.cam = 'play'; key = ''; at(1.0, () => M.pick('g1')); at(2.4, () => M.move('g1f3')); at(3.6, () => M.move('d7d5')); at(4.6, () => { M.pick('e2'); }); at(5.3, () => M.move('e2e4')); }],
  [4.4, '③ 相手の駒を取る', '行き先に相手の駒がいたら、取って盤の外へ', () => { at(.5, () => M.pick('d5')); at(1.5, () => M.move('d5e4')); }],
  [5.2, '④ キャスリング', 'キングとルークが、1手で同時に動く特別な手', () => { M.demo('r3k2r/ppp2ppp/8/8/8/8/PPP2PPP/R3K2R w KQkq - 0 1'); S.cam = 'seat'; at(.9, () => M.pick('e1')); at(1.9, () => M.move('e1g1')); at(3.4, () => M.move('e8c8')); }],
  [4.6, '⑤ 一番奥まで進むと、変身', 'ポーンは、クイーンなどに変わる（昇格）', () => { M.demo('2k5/4P3/8/8/8/8/5PPP/6K1 w - - 0 1'); S.cam = 'play'; key = ''; at(.8, () => M.pick('e7')); at(1.7, () => M.move('e7e8q')); }],
  [10.6, '⑥ クイーンをわざと取らせて…', 'どうしても助からない。これがチェックメイト', () => { M.demo(OPERA); S.cam = 'seat'; key = ''; at(1.4, () => M.pick('b3')); at(2.4, () => M.move('b3b8')); at(4.4, () => M.move('d7b8')); at(6.0, () => M.pick('d1')); at(6.7, () => M.move('d1d8')); }],
  [4.6, '⑦ 大理石の盤', '素材は、下のボタンで変えられる', () => { M.demo(M.LABP.mid); set.mat('stone'); S.cam = 'near'; key = ''; at(.2, () => c.view({ th: .15 }, { k: .5 })); }],
  [4.6, '⑧ 銀とブロンズの盤', '次は、あなたの番です', () => { set.mat('metal'); at(.1, () => c.view({ th: -.75 }, { k: .5 })); }]];
function run(i) { if (i >= TR.length) { halt(); return; } const [s, a, b, f] = TR[i]; hooks.bar((i + 1) / TR.length); hooks.say(a, b); f(); hooks.mark?.(); at(s, () => run(i + 1)); }
export function auto() { clr(); keep = { cam: S.cam, mat: S.mat, mode: M.mode === 'demo' ? 'cpu' : M.mode }; S.auto = true; run(0); }
export function halt() { if (!S.auto) return; clr(); S.auto = false; hooks.bar(0); hooks.say(''); S.cam = keep.cam; key = ''; if (S.mat !== keep.mat) set.mat(keep.mat); M.setMode(keep.mode); hooks.mark?.(); }
