// シミュラボ 3Dの子どもたち（立つ・歩く・手をあげる）と、床・文字・光の共通部品（2026-12-24〜）
// 使い方: import { stage, crowd, merge, T, canvas, tex, wood, textSprite } from '../../assets/three/people3d.js';
//   stage(v, { size: 12 });                       // 光・環境光・影
//   const C = crowd(v.scene, 160); C.count(105); C.shirt(i, 0xff0000); C.kids[i].x = 3; v.onFrame(t => C.place(t));
//   kids[i] = { x, y, z, ry, h(身長の倍率), mv(歩く0〜1), up(手をあげる0〜1), turn(首), k(大きさ0〜1), long(髪) }。前は -z、単位はm
//   運動会用（隊形移動3D）: crowd(scene, n, { pon: true }) で両手にポンポン（C.pon(i, 色)）。kids[i].ul(左手をあげる0〜1), dn(ひざをつく0〜1)、detail で形の細かさ
import * as THREE from './three.module.js';
const PI = Math.PI, C3 = h => new THREE.Color(h);
export const seeded = s => () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
export const T = (x, y, z, rx = 0, ry = 0, rz = 0, sx = 1, sy = 1, sz = 1) => new THREE.Matrix4().compose(new THREE.Vector3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), new THREE.Vector3(sx, sy, sz));
export const M = (c, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, metalness: 0, envMapIntensity: 0.75, ...o });
export const VC = (o = {}) => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62, envMapIntensity: 0.8, ...o });
export const tube = (pts, r, seg = 14, rad = 10) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), seg, r, rad);
export const ball = (r, w = 18, h = 14) => new THREE.SphereGeometry(r, w, h);
export const bx = (w, h, d) => new THREE.BoxGeometry(w, h, d);

// 形を1つにまとめる（色は頂点につける）。parts: [geometry, 色, 行列]
export function merge(parts) {
  const P = [], N = [], K = [], I = [];
  for (const [g, c, m] of parts) {
    if (m) g.applyMatrix4(m);
    const p = g.attributes.position, n = g.attributes.normal, o = P.length / 3, k = C3(c);
    for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); K.push(k.r, k.g, k.b); }
    if (g.index) for (let i = 0; i < g.index.count; i++) I.push(g.index.getX(i) + o); else for (let i = 0; i < p.count; i++) I.push(i + o);
  }
  const G = new THREE.BufferGeometry();
  G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); G.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); G.setIndex(I); return G;
}

// ---- 絵（canvas）とテクスチャ
export const canvas = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); return c; };
export const tex = (c, rep) => { const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...rep); } return t; };
export const wood = (base, planks, n = 1024, str = 1, rnd = seeded(7)) => canvas(n, n, (g, w, h) => {
  const pw = w / planks;
  for (let p = 0; p < planks; p++) {
    let y = -rnd() * h * 0.4;
    while (y < h) {
      const L = h * (0.35 + rnd() * 0.35), k = 1 + (rnd() - 0.5) * 0.16 * str; g.fillStyle = `rgb(${base.map(q => Math.min(255, q * k) | 0)})`; g.fillRect(p * pw, y, pw, L);
      for (let i = 0; i < 22; i++) { const x = p * pw + rnd() * pw; g.strokeStyle = `rgba(${rnd() < 0.6 ? '96,58,24' : '255,232,190'},${(0.04 + rnd() * 0.09) * str})`; g.lineWidth = 0.6 + rnd() * 1.8; g.beginPath(); g.moveTo(x, y); g.bezierCurveTo(x + (rnd() - 0.5) * 9, y + L * 0.3, x + (rnd() - 0.5) * 9, y + L * 0.7, x + (rnd() - 0.5) * 6, y + L); g.stroke(); }
      g.fillStyle = 'rgba(70,42,16,.35)'; g.fillRect(p * pw, y, pw, 1.5); y += L;
    }
    g.fillStyle = 'rgba(70,42,16,.4)'; g.fillRect(p * pw, 0, 1.6, h);
  }
});
const FONT = '"Hiragino Kaku Gothic ProN","Yu Gothic","Meiryo",sans-serif';
// 文字の板。set(文字, {color,bg}) で書きかえる。h=板の高さ（m）
export function textSprite(text, { h = 0.5, color = '#17262b', bg = 'rgba(255,255,255,.95)', px = 64, pad = 0.35, radius = 0.28, flat = false, border = '' } = {}) {
  const cv = document.createElement('canvas'), t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8;
  const m = flat ? new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false }) : new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false });
  const o = flat ? new THREE.Mesh(new THREE.PlaneGeometry(1, 1), m) : new THREE.Sprite(m); o.renderOrder = 5;
  o.userData.set = (s, st = {}) => {
    const k = JSON.stringify([s, st]); if (k === o.userData.key) return; o.userData.key = k;
    const g = cv.getContext('2d'), L = String(s).split('\n'), c = st.color || color, b = st.bg === undefined ? bg : st.bg, bd = st.border || border; g.font = `800 ${px}px ${FONT}`;
    const w = Math.max(...L.map(q => g.measureText(q).width)) + px * pad * 2, H = px * (1.22 * L.length + pad * 1.1); cv.width = Math.ceil(w); cv.height = Math.ceil(H);
    if (b) { g.fillStyle = b; g.beginPath(); g.roundRect(2, 2, cv.width - 4, cv.height - 4, px * radius); g.fill(); if (bd) { g.strokeStyle = bd; g.lineWidth = px * 0.08; g.stroke(); } }
    g.font = `800 ${px}px ${FONT}`; g.fillStyle = c; g.textAlign = 'center'; g.textBaseline = 'middle'; L.forEach((q, i) => g.fillText(q, cv.width / 2, H / 2 + (i - (L.length - 1) / 2) * px * 1.22 + px * 0.04));
    t.dispose(); t.needsUpdate = true; const hh = h * H / (px * (1.22 + pad * 1.1)); o.userData.w = hh * cv.width / cv.height; o.userData.h = hh; o.scale.set(o.userData.w, hh, 1);
  };
  o.userData.set(text); return o;
}

// ---- 光と環境
export function stage(v, { size = 10, env = [0xe6dccb, 0xe4f0ff, 0xfff4e2], sun = [-0.9, 1.15, 0.55], power = 2.7, hemi = 0.4, exposure = 1.1 } = {}) {
  const { scene, renderer } = v; renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = exposure;
  const e = new THREE.Scene(), box = (x, y, z, w, h, d, c, k, side) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshBasicMaterial({ color: C3(c).multiplyScalar(k), side: side || THREE.FrontSide })); m.position.set(x, y, z); e.add(m); };
  box(0, 0, 0, 14, 7, 14, env[0], 0.55, THREE.BackSide); box(-6.8, 0.6, 0, 0.1, 3.2, 10, env[1], 5); box(0, 3.4, 0, 6, 0.1, 6, env[2], 2.2);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(e, 0.03).texture;
  v.hemi.intensity = hemi; v.hemi.groundColor.set(0xc9b089); const s = v.sun; s.color.set(0xfff0d6); s.intensity = power; s.position.set(sun[0] * size * 1.6, sun[1] * size * 1.6, sun[2] * size * 1.6); s.target.position.set(0, 0, 0);
  Object.assign(s.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 0.5, far: size * 5 }); s.shadow.camera.updateProjectionMatrix(); s.shadow.normalBias = 0.02; s.shadow.bias = -0.0006; s.shadow.radius = 4;
}

// ---- 子ども（身長1.40mで作る。前は -z）
const SKIN = 0xf2c6a4, NECK = 1.155, SHO = 1.035, HIP = 0.655;
const parts = (q = 1) => {   // q=形の細かさ（1がふつう。人数が多いときは0.6くらい）
  const n = (x, m) => Math.max(m, Math.round(x * q)), bl = (r, w, h) => ball(r, n(w, 6), n(h, 5)), tb = (p, r, sg, rd) => tube(p, r, n(sg, 4), n(rd, 5));
  const lt = new THREE.LatheGeometry([[0, 0.60], [0.112, 0.61], [0.126, 0.67], [0.117, 0.77], [0.125, 0.89], [0.139, 0.985], [0.135, 1.03], [0.106, 1.075], [0.052, 1.10], [0, 1.105]].map(p => new THREE.Vector2(...p)), n(24, 10)); lt.applyMatrix4(T(0, 0, 0, 0, 0, 0, 1.05, 1, 0.70)); lt.computeVertexNormals();
  const hd = bl(0.1, 24, 18); { const p = hd.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i) / 0.1, k = y < 0 ? 1 - 0.18 * y * y : 1; p.setXYZ(i, p.getX(i) * 0.86 * k, p.getY(i) * 1.13, p.getZ(i) * 0.95 * k); } hd.computeVertexNormals(); }
  const eyeY = 0.142, cap = (ph, tilt, sx, sy, sz, dy) => { const g = new THREE.SphereGeometry(0.1, n(24, 12), n(14, 7), 0, PI * 2, 0, ph); g.applyMatrix4(T(0, 0.137 + dy, 0.006, tilt, 0, 0, sx, sy, sz)); return g; };
  return {
    torso: merge([[lt, 0xffffff]]), neck: merge([[new THREE.CylinderGeometry(0.034, 0.04, 0.09, 12), SKIN, T(0, 1.12, -0.002)]]),
    arm: merge([[bl(0.05, 12, 10), 0xffffff, T(0, 0, 0)], [tb([[0, 0, 0], [0.012, -0.2, 0.004], [0.012, -0.385, -0.03]], 0.036, 10, 9), 0xffffff]]), hand: merge([[bl(0.036, 12, 10), SKIN, T(0.012, -0.425, -0.036, 0, 0, 0, 0.8, 1.2, 0.8)]]),
    leg: merge([[tb([[0, 0.03, 0], [0.002, -0.3, -0.008], [0, -0.575, 0.004]], 0.054, 12, 10), 0xffffff]]), shoe: merge([[bl(0.05, 14, 10), 0xfafafa, T(0, -0.612, -0.035, 0, 0, 0, 0.9, 0.82, 1.75)]]),
    head: merge([[hd, SKIN, T(0, 0.13, 0)], ...[-1, 1].flatMap(s => [[bl(0.0098, 10, 8), 0x2a1d17, T(s * 0.031, eyeY, -0.0875, 0, 0, 0, 0.85, 1.25, 0.5)], [bl(0.018, 10, 8), SKIN, T(s * 0.086, 0.128, 0.004, 0, 0, 0, 0.55, 1.1, 0.8)], [bl(0.013, 10, 8), 0xf0a793, T(s * 0.047, 0.112, -0.0775, 0, s * -0.5, 0, 1, 0.65, 0.3)]]), [tb([[-0.014, 0.100, -0.0865], [0, 0.0955, -0.0905], [0.014, 0.100, -0.0865]], 0.0024, 6, 5), 0xa9574a]]),
    hairA: merge([[cap(PI * 0.54, 0.50, 0.95, 1.18, 1.06, 0.002), 0xffffff], [tb([[-0.07, 0.200, -0.062], [-0.02, 0.196, -0.093], [0.035, 0.204, -0.088], [0.072, 0.200, -0.058]], 0.0165, 12, 7), 0xffffff]]),
    hairB: merge([[cap(PI * 0.62, 0.62, 0.99, 1.19, 1.10, 0.002), 0xffffff], [tb([[-0.076, 0.196, -0.056], [-0.03, 0.199, -0.090], [0.03, 0.199, -0.090], [0.076, 0.196, -0.056]], 0.0175, 12, 7), 0xffffff], ...[-1, 1].map(s => [tb([[s * 0.083, 0.17, -0.018], [s * 0.093, 0.11, -0.012], [s * 0.086, 0.052, 0.0]], 0.022, 9, 7), 0xffffff]), [bl(0.085, 16, 12), 0xffffff, T(0, 0.085, 0.032, 0, 0, 0, 1.06, 0.92, 0.82)]]),
  };
};
export function crowd(scene, MAX = 160, { seed = 11, blob = true, pon = false, detail = 1 } = {}) {
  const rnd = seeded(seed), G = parts(detail), I = {}, inst = (g, m, n = MAX, cast = true) => { const k = new THREE.InstancedMesh(g, m, n); k.castShadow = cast; k.receiveShadow = true; k.frustumCulled = false; k.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(k); return k; };
  I.torso = inst(G.torso, VC({ roughness: 0.95 })); I.neck = inst(G.neck, VC(), MAX, false); I.head = inst(G.head, VC({ roughness: 0.6 })); I.hairA = inst(G.hairA, VC({ roughness: 0.55 })); I.hairB = inst(G.hairB, VC({ roughness: 0.55 }));
  I.arm = inst(G.arm, VC({ roughness: 0.95 }), MAX * 2); I.hand = inst(G.hand, VC(), MAX * 2, false); I.leg = inst(G.leg, VC({ roughness: 0.95 }), MAX * 2); I.shoe = inst(G.shoe, VC({ roughness: 0.7 }), MAX * 2);
  if (pon) { const g = new THREE.IcosahedronGeometry(0.14, detail < 1 ? 1 : 2), a = g.attributes.position; for (let i = 0; i < a.count; i++) { const x = a.getX(i), y = a.getY(i), z = a.getZ(i), q = 1 + 0.2 * Math.sin(x * 97 + y * 61) * Math.cos(z * 83 + y * 47); a.setXYZ(i, x * q, y * q, z * q); } g.computeVertexNormals(); I.pon = inst(merge([[g, 0xffffff, T(0.012, -0.45, -0.036)]]), VC({ roughness: 0.5 }), MAX * 2); }
  if (blob) { const g = new THREE.PlaneGeometry(1, 1); g.rotateX(-PI / 2); I.blob = inst(g, new THREE.MeshBasicMaterial({ map: tex(canvas(64, 64, g => { const q = g.createRadialGradient(32, 32, 2, 32, 32, 32); q.addColorStop(0, 'rgba(40,22,6,.5)'); q.addColorStop(0.55, 'rgba(40,22,6,.22)'); q.addColorStop(1, 'rgba(40,22,6,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); })), transparent: true, depthWrite: false }), MAX, false); I.blob.receiveShadow = false; I.blob.renderOrder = 1; }
  const pc = [0x39445a, 0x5a4a3c, 0x2f3338, 0x6f7f92, 0x4b5560], hc = [0x1d1512, 0x2a1c15, 0x33221a, 0x17120f];
  const kids = Array.from({ length: MAX }, () => ({ x: 0, y: 0, z: 0, ry: 0, h: 1 + Math.max(-1.9, Math.min(1.9, (rnd() + rnd() + rnd() - 1.5) / 0.5)) * 0.04, long: rnd() < 0.5, mv: 0, up: 0, ul: 0, dn: 0, turn: 0, k: 1, ph: rnd() * 6.28 }));
  const col = kids.map(() => C3(0xffffff)), goal = kids.map(() => C3(0xffffff));
  kids.forEach((k, i) => { const p = C3(pc[rnd() * pc.length | 0]), h = C3(hc[rnd() * hc.length | 0]); I.leg.setColorAt(i * 2, p); I.leg.setColorAt(i * 2 + 1, p); I.hairA.setColorAt(i, h); I.hairB.setColorAt(i, h); });
  let N = MAX; const m4 = new THREE.Matrix4(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion(), e = new THREE.Euler(), p = new THREE.Vector3(), s3 = new THREE.Vector3(), off = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), base = 1.4;
  const api = {
    I, kids, base: 1.4, get n() { return N; },
    count(n) { N = Math.min(MAX, n); for (const k in I) I[k].count = I[k].instanceMatrix.count > MAX ? N * 2 : N; },
    pon(i, c) { const q = C3(c); I.pon.setColorAt(i * 2, q); I.pon.setColorAt(i * 2 + 1, q); I.pon.instanceColor.needsUpdate = true; },
    shirt(i, c, now) { goal[i].set(c); if (now) col[i].copy(goal[i]); },
    place(t, H = base) {
      for (let i = 0; i < N; i++) {
        const k = kids[i], s = Math.max(0.0001, k.h * H / 1.4 * k.k), w = Math.sin(t * 9.5 + k.ph) * k.mv, bob = Math.abs(Math.cos(t * 9.5 + k.ph)) * 0.022 * k.mv + k.y - 0.3 * k.dn * s, ls = 1 - 0.46 * k.dn, sway = Math.sin(t * 0.8 + k.ph) * 0.012 * (1 - k.mv);
        q0.setFromAxisAngle(UP, k.ry); const put = (mesh, j, ox, oy, oz, q, sy = 1) => { off.set(ox * s, oy * s, oz * s).applyQuaternion(q0); mesh.setMatrixAt(j, m4.compose(p.set(k.x + off.x, bob + off.y, k.z + off.z), q, s3.set(s, s * sy, s))); };
        put(I.torso, i, 0, 0, 0, q0); put(I.neck, i, 0, 0, 0, q0);
        for (const a of [0, 1]) {
          const sd = a ? 1 : -1;
          e.set(w * sd * 0.62, 0, 0, 'YXZ'); q1.copy(q0).multiply(new THREE.Quaternion().setFromEuler(e)); put(I.leg, i * 2 + a, sd * 0.068, HIP, 0, q1, ls); put(I.shoe, i * 2 + a, sd * 0.068, HIP, 0.3 * k.dn, q1, ls);
          const u = a ? k.up : k.ul; e.set(-w * sd * 0.5 + u * 2.95, 0, sd * (0.1 + sway * 2) * (1 - u * 0.4), 'YXZ'); q1.copy(q0).multiply(new THREE.Quaternion().setFromEuler(e)); put(I.arm, i * 2 + a, sd * 0.148, SHO, 0, q1); put(I.hand, i * 2 + a, sd * 0.148, SHO, 0, q1); if (I.pon) put(I.pon, i * 2 + a, sd * 0.148, SHO, 0, q1);
        }
        e.set(0.03 + sway, k.ry + k.turn + Math.sin(t * 0.6 + k.ph) * 0.06 * (1 - k.mv), 0, 'YXZ'); q1.setFromEuler(e); put(I.head, i, 0, NECK, 0, q1);
        const z = s; if (k.long) { put(I.hairB, i, 0, NECK, 0, q1); I.hairA.setMatrixAt(i, m4.makeScale(0, 0, 0)); } else { put(I.hairA, i, 0, NECK, 0, q1); I.hairB.setMatrixAt(i, m4.makeScale(0, 0, 0)); }
        if (I.blob) I.blob.setMatrixAt(i, m4.compose(p.set(k.x, 0.012, k.z), q1.identity(), s3.set(z * 0.62, 1, z * 0.62)));
        col[i].lerp(goal[i], 0.14); I.torso.setColorAt(i, col[i]); I.arm.setColorAt(i * 2, col[i]); I.arm.setColorAt(i * 2 + 1, col[i]);
      }
      for (const k in I) I[k].instanceMatrix.needsUpdate = true; for (const k of ['torso', 'arm', 'leg', 'hairA', 'hairB']) if (I[k].instanceColor) I[k].instanceColor.needsUpdate = true;
    },
  };
  api.count(MAX); return api;
}
