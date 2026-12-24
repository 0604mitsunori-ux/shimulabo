// カム機構・ベルトとプーリ 3D（上の図の2つの画面を、厚みのある機械模型にする）
// ・回転角・直径・カムの形・掛け方は、上の図の値（window.__kamu）をそのまま読む。カムの形の式も上の図の camR をそのまま使う
// ・単位：1 ＝ 10mm。正面（+z 側）から見ると上の図と同じ向き（x＝右、y＝上）。上の図の「時計回り」＝ z 軸まわりのマイナス回転
import { THREE, createView } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const K = window.__kamu;
if (!K) throw new Error('kamu-pulley: hook');
const PI = Math.PI, sin = Math.sin, cos = Math.cos;
const clamp = (x, a, b) => Math.max(a, Math.min(b, x));
const U = 0.1, UP = new THREE.Vector3(0, 1, 0);
const PXU = U / K.KS;                              // 上の図の px → 3Dの長さ（ベルトとプーリ）

const v = createView($('view3d'), {
  views: { persp: { tgt: [0, 0, 0], dist: 42, th: 0.6, ph: 0.34 }, front: { tgt: [0, 0, 0], dist: 37, th: 0, ph: 0.02 }, top: { tgt: [0, 0, 0], dist: 37, th: 0, ph: 1.45 } },
  camRow: '#camRow3d', bg: 0xf3f4f6, shadows: true, minDist: 8, maxDist: 110,
});
const { scene } = v, SM = v.mobile, ZF = SM ? 0.94 : 1;
v.sun.position.set(-18, 34, 30); v.hemi.intensity = 1.75; v.sun.intensity = 2;
function shift(sx, sy) { const c = v.camera; c.setViewOffset(1, 1, -sx, -sy, 1, 1); c.aspect = (v.el.clientWidth || 16) / (v.el.clientHeight || 10); c.updateProjectionMatrix(); }   // 左上の説明の箱をよけて、絵を画面の中でずらす
{ const c = v.sun.shadow.camera; c.left = -26; c.right = 26; c.top = 26; c.bottom = -26; c.near = 1; c.far = 130; c.updateProjectionMatrix(); v.sun.shadow.normalBias = 0.04; v.sun.shadow.bias = -0.0006; }

// ---- 道具 ----
const std = (c, o) => new THREE.MeshStandardMaterial(Object.assign({ color: c, roughness: 0.62, metalness: 0.04 }, o || {}));
const M = {
  table: std(0xd9ccb0, { roughness: 0.9 }), board: std(0xdfe5ec, { roughness: 0.85 }), foot: std(0x9aa5b1), shaft: std(0x9ca3af, { roughness: 0.35, metalness: 0.5 }),
  collar: std(0xb6bec8, { roughness: 0.45, metalness: 0.3 }), motor: std(0x475569), hub: std(0x334155), light: std(0xf8fafc), red: std(0xdc2626, { roughness: 0.45 }),
  aFill: std(0xdbeafe), aEdge: std(0x1d4ed8), bFill: std(0xffedd5), bEdge: std(0xc2410c), dark: std(0x475569), rod: std(0xcbd5e1, { roughness: 0.35, metalness: 0.35 }),
  camFace: std(0xfbc94f), camSide: std(0xc2830f), teal: std(0x0e7490), mark: std(0xfbbf24, { roughness: 0.5 }), dash: std(0x475569, { transparent: true, opacity: 0.6 }),
  belt: new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, side: THREE.DoubleSide }),
};
function add(parent, geo, mat, x = 0, y = 0, z = 0) { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.castShadow = true; m.receiveShadow = true; parent.add(m); return m; }
const box = (parent, x0, x1, y0, y1, z0, z1, mat) => add(parent, new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0), mat, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
function cylZ(parent, r, z0, z1, mat, x = 0, y = 0, seg = 40) { const m = add(parent, new THREE.CylinderGeometry(r, r, z1 - z0, seg), mat, x, y, (z0 + z1) / 2); m.rotation.x = PI / 2; return m; }   // 軸が z 向きの円柱
function clear(g) { for (let i = g.children.length - 1; i >= 0; i--) { const c = g.children[i]; c.traverse(o => { if (o.geometry) o.geometry.dispose(); }); g.remove(c); } }
function ringGeo(r0, r1, depth) { const s = new THREE.Shape(); s.absarc(0, 0, r1, 0, PI * 2, false); const h = new THREE.Path(); h.absarc(0, 0, r0, 0, PI * 2, true); s.holes.push(h); const g = new THREE.ExtrudeGeometry(s, { depth, bevelEnabled: false, curveSegments: 48 }); g.translate(0, 0, -depth / 2); return g; }
// 上の図の角度（時計回りが正）で a0→a1 の円弧と、回る向きの矢じり
function arcArrow(g, R, a0, a1, dir, mat, z) {
  clear(g); const pts = [];
  for (let k = 0; k <= 16; k++) { const a = a0 + (a1 - a0) * k / 16; pts.push(new THREE.Vector3(R * cos(a), -R * sin(a), z)); }
  add(g, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 24, 0.075, 8, false), mat).castShadow = false;
  const ae = dir > 0 ? a1 : a0, d = new THREE.Vector3(-sin(ae) * dir, -cos(ae) * dir, 0);
  const h = add(g, new THREE.ConeGeometry(0.22, 0.55, 14), mat, R * cos(ae) + d.x * 0.2, -R * sin(ae) + d.y * 0.2, z); h.quaternion.setFromUnitVectors(UP, d); h.castShadow = false;
}
const fmtN = x => { const r = Math.round(x * 100) / 100; return (Math.abs(x - r) < 1e-9 ? '' : '約') + r; };   // 上の図と同じ書き方

const gP = new THREE.Group(), gC = new THREE.Group(); gP.visible = gC.visible = false; scene.add(gP, gC);
const LB = { P: [], C: [] };
const lab = (m, t, pos, o) => { const l = v.label(t, pos, o || {}); l.show = false; LB[m].push(l); return l; };
const tint = (l, c) => { l.el.style.color = c; l.el.style.borderColor = c; };

// ================= ベルトとプーリ =================
const CX = (K.BX - K.AX) / 2 * PXU;               // 2本の軸は中心から左右へ CX（軸の間は約156mm）
const PW = 1.12, FL = 0.14, BW = 0.7, BT = 0.26, ZB = 0.36;   // プーリの幅・つばの厚み／ベルトの幅・厚み／十字掛けですれちがう分
box(gP, -15.4, 15.4, -7.6, -7, -6.8, 3.6, M.table);
box(gP, -14.4, 14.4, -7, 7.2, -2.2, -1.8, M.board);
box(gP, -14.4, 14.4, -7, -6.4, -3.6, -0.4, M.foot);
for (const s of [-1, 1]) { cylZ(gP, 0.3, -2.6, 0.95, M.shaft, s * CX, 0, 24); cylZ(gP, 0.62, -1.8, -1.35, M.collar, s * CX, 0, 28); }
cylZ(gP, 1.7, -5.2, -2.2, M.motor, -CX, 0, 36); cylZ(gP, 1.2, -5.5, -5.2, M.hub, -CX, 0, 28);      // 原動軸を回すモーター（板の裏）
cylZ(gP, 0.62, -2.65, -2.2, M.collar, CX, 0, 28);
const pA = new THREE.Group(), pB = new THREE.Group(), arA = new THREE.Group(), arB = new THREE.Group();
pA.position.x = -CX; pB.position.x = CX; arA.position.x = -CX; arB.position.x = CX; gP.add(pA, pB, arA, arB);
function buildPulley(g, rpx, mFill, mEdge) {
  clear(g);
  const R = rpx * PXU, core = R - BT / 2, hub = Math.min(9, rpx * 0.35) * PXU, sl = (rpx - 5) * PXU - hub;
  cylZ(g, core, -PW / 2, PW / 2, mFill, 0, 0, 56);
  for (const s of [-1, 1]) add(g, ringGeo(core, R + 0.3, FL), mEdge, 0, 0, s * (PW / 2 - FL / 2));          // ベルトがはずれないための「つば」
  for (const s of [-1, 1]) for (let k = 0; k < 4; k++) { const a = k * PI / 2, m = add(g, new THREE.BoxGeometry(sl, 0.16, 0.07), mEdge, (hub + sl / 2) * cos(a), (hub + sl / 2) * sin(a), s * (PW / 2 + 0.035)); m.rotation.z = a; }
  cylZ(g, hub, -PW / 2 - 0.22, PW / 2 + 0.22, M.hub, 0, 0, 24); cylZ(g, 2.5 * PXU, PW / 2 + 0.22, PW / 2 + 0.26, M.light, 0, 0, 16);
  cylZ(g, Math.max(3.5, Math.min(6, rpx * 0.12)) * PXU, PW / 2, PW / 2 + 0.12, M.red, Math.max(rpx * 0.68, rpx - 12) * PXU, 0, 20);   // 赤い印（上の図と同じ位置）
}
// ベルトの道すじ。区間 0＝原動プーリに巻きつく弧、1＝行きの直線、2＝従動プーリの弧、3＝帰りの直線（上の図の beltPath と同じ形）
const fr0 = () => ({ p: new THREE.Vector3(), t: new THREE.Vector3(), n: new THREE.Vector3(), w: new THREE.Vector3() });
function beltFrame(B, sec, f, o) {
  let px, py, tx, ty, phi = 0, zb = 0;
  if (sec === 0) { const a = B.ph + (2 * PI - 2 * B.ph) * f; px = B.ax + B.R1 * cos(a); py = -B.R1 * sin(a); tx = -sin(a); ty = -cos(a); }
  else if (sec === 2) {
    if (!B.cross) { const a = -B.ph + 2 * B.ph * f; px = B.bx + B.R2 * cos(a); py = -B.R2 * sin(a); tx = -sin(a); ty = -cos(a); }
    else { const a = (PI - B.ph) - (2 * PI - 2 * B.ph) * f; px = B.bx + B.R2 * cos(a); py = -B.R2 * sin(a); tx = sin(a); ty = cos(a); phi = PI; }
  } else {
    const s = sec === 1 ? B.s1 : B.s2; px = s.x0 + (s.x1 - s.x0) * f; py = s.y0 + (s.y1 - s.y0) * f; tx = s.tx; ty = s.ty;
    if (B.cross) {   // 十字掛け：直線の間で半回転（180°）ねじれ、交わる所では面どうしが向き合ってすれちがう
      const m = f < s.uc ? 0.5 * f / s.uc : 0.5 + 0.5 * (f - s.uc) / (1 - s.uc), b = sin(PI * m);
      phi = (sec === 1 ? 0 : PI) + PI * m; zb = (sec === 1 ? 1 : -1) * ZB * b * b;
    }
  }
  const nx = ty, ny = -tx, c = cos(phi), sn = sin(phi);       // n＝プーリに当たる面の向き、w＝ベルトの幅の向き
  o.p.set(px, py, zb); o.t.set(tx, ty, 0); o.n.set(nx * c, ny * c, sn); o.w.set(-nx * sn, -ny * sn, c);
}
function beltModel(pv, cross) {
  const d = K.BX - K.AX, ph = Math.acos(clamp((cross ? (pv.r1 + pv.r2) : (pv.r1 - pv.r2)) / d, -1, 1));
  const B = { cross, ph, R1: pv.r1 * PXU, R2: pv.r2 * PXU, ax: -CX, bx: CX }, o = fr0(), o2 = fr0();
  const mk = (sa, fa, sb, fb, uc) => { beltFrame(B, sa, fa, o); beltFrame(B, sb, fb, o2); const dx = o2.p.x - o.p.x, dy = o2.p.y - o.p.y, L = Math.hypot(dx, dy) || 1; return { x0: o.p.x, y0: o.p.y, x1: o2.p.x, y1: o2.p.y, tx: dx / L, ty: dy / L, L, uc }; };
  B.s1 = mk(0, 1, 2, 0, B.R1 / (B.R1 + B.R2)); B.s2 = mk(2, 1, 0, 0, B.R2 / (B.R1 + B.R2));
  const chord = (r, da) => 72 * 2 * r * sin(Math.abs(da) / 144), span = 2 * PI - 2 * ph;      // 上の図と同じ「72本の折れ線」の長さ（px）
  B.L = [chord(pv.r1, span), B.s1.L / PXU, chord(pv.r2, cross ? span : 2 * ph), B.s2.L / PXU]; B.len = B.L[0] + B.L[1] + B.L[2] + B.L[3];
  return B;
}
function beltAt(B, s, o) { s = ((s % B.len) + B.len) % B.len; let sec = 0; while (sec < 3 && s >= B.L[sec]) { s -= B.L[sec]; sec++; } beltFrame(B, sec, clamp(s / B.L[sec], 0, 1), o); }
function beltGeo(B) {
  const o = fr0(), smp = [], nA = 56, nS = B.cross ? 72 : 6, pos = [], col = [];
  const push = (sec, n, i0, i1) => { for (let i = i0; i <= i1; i++) smp.push([sec, i / n]); };
  push(0, nA, 0, nA); push(1, nS, 1, nS); push(2, nA, 1, nA); push(3, nS, 1, nS - 1);
  const rings = smp.map(([sec, f]) => { beltFrame(B, sec, f, o); return [[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([sw, sn]) => o.p.clone().addScaledVector(o.w, sw * BW / 2).addScaledVector(o.n, sn * BT / 2)); });
  const cIn = new THREE.Color(0x9aa3b2), cOut = new THREE.Color(0x1f2937), cSide = new THREE.Color(0x111827);   // うすい色＝プーリに当たる面
  for (let i = 0; i < rings.length; i++) { const a = rings[i], b = rings[(i + 1) % rings.length];
    for (let k = 0; k < 4; k++) { const k2 = (k + 1) % 4, c = k === 0 ? cIn : k === 2 ? cOut : cSide;
      for (const p of [a[k], b[k], b[k2], a[k], b[k2], a[k2]]) { pos.push(p.x, p.y, p.z); col.push(c.r, c.g, c.b); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.computeVertexNormals(); return g;
}
const beltMesh = add(gP, new THREE.BufferGeometry(), M.belt);
const marks = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), M.mark, 64); marks.count = 0; marks.frustumCulled = false; gP.add(marks);
const lA = lab('P', '', [-CX, 0, 0.8]), lB = lab('P', '', [CX, 0, 0.8]), lBelt = lab('P', 'ベルト', [0, 0, 0.6]);
const lDA = lab('P', '時計回り', [-CX, 0, 1], { sub: true }), lDB = lab('P', '', [CX, 0, 1], { sub: true }), lMo = lab('P', 'モーター', [-CX, 2.1, -3.8], { sub: true });
tint(lA, '#1d4ed8'); tint(lB, '#c2410c'); tint(lDA, '#1d4ed8'); tint(lDB, '#c2410c');
let BM = null, keyP = '', yA = 0, yB = 0, bx = 0, by = 0;
const F = fr0(), _m = new THREE.Matrix4(), _s = new THREE.Vector3(), _z = new THREE.Vector3();
function updP(st) {
  const pv = K.PV(), key = pv.d1 + '|' + pv.d2 + '|' + (st.cross ? 1 : 0);
  if (key !== keyP) {
    keyP = key; buildPulley(pA, pv.r1, M.aFill, M.aEdge); buildPulley(pB, pv.r2, M.bFill, M.bEdge);
    BM = beltModel(pv, st.cross); beltMesh.geometry.dispose(); beltMesh.geometry = beltGeo(BM);
    arcArrow(arA, BM.R1 + 0.8, -PI * 0.72, -PI * 0.28, 1, M.aEdge, 0.95); arcArrow(arB, BM.R2 + 0.8, -PI * 0.72, -PI * 0.28, st.cross ? -1 : 1, M.bEdge, 0.95);
    lA.set(SM ? '原動 ' + pv.d1 + 'mm' : '原動プーリ（直径' + pv.d1 + 'mm）'); yA = -BM.R1 - 2.9;
    lB.set(SM ? '従動 ' + pv.d2 + 'mm' : '従動プーリ（直径' + pv.d2 + 'mm）'); yB = Math.max(-BM.R2 - 2.9, -8.2);
    lDA.at(-CX, BM.R1 + 2.2, 1); lDB.set(st.cross ? '反時計回り' : '時計回り'); lDB.at(CX, BM.R2 + 2.2, 1);
    if (st.cross) { lBelt.set('ねじれてすれちがう'); bx = -CX + 2 * CX * BM.R1 / (BM.R1 + BM.R2); by = 5.2; }
    else { lBelt.set('ベルト'); bx = 0; by = (BM.s1.y0 + BM.s1.y1) / 2 + 0.7; }
  }
  { const top = v.cam.ph > 1.1; lA.at(-CX, top ? 0 : yA, top ? 2.6 : 0.8); lB.at(CX, top ? 0 : yB, top ? 2.6 : 0.8); lMo.show = top; lDA.show = lDB.show = !top; lBelt.at(top ? 0 : bx + (!SM && Math.abs(v.cam.th) > 0.25 ? 1.6 : 0), top ? 0 : by, top ? 5.4 : 0.6); }   // 真上から見るときは手前へ出す
  pA.rotation.z = -st.thA; pB.rotation.z = -st.thB;          // 上の図の角度（時計回りが正）をそのまま使う
  const n = Math.max(6, Math.floor(BM.len / 26));           // ベルトの黄色い印（上の図の ● と同じ数・同じ位置）
  for (let k = 0; k < n; k++) { beltAt(BM, st.beltS + k * BM.len / n, F); _z.crossVectors(F.t, F.n); _m.makeBasis(F.t, F.n, _z); _m.scale(_s.set(0.2, BT + 0.05, BW + 0.05)); _m.setPosition(F.p); marks.setMatrixAt(k, _m); }
  marks.count = n; marks.instanceMatrix.needsUpdate = true;
  const dir = st.cross ? '逆向き（十字掛け）' : '同じ向き（平行掛け）';
  return SM ? '速度伝達比 <b>' + fmtN(pv.i) + '</b><br>' + pv.n1 + ' → ' + fmtN(pv.n2) + '回/分・' + (st.cross ? '逆向き' : '同じ向き')
    : '速度伝達比 <b>' + fmtN(pv.i) + '</b>（＝' + pv.d2 + ' ÷ ' + pv.d1 + '）<br>原動 ' + pv.n1 + '回/分 → 従動 ' + fmtN(pv.n2) + '回/分<br>回る向き：' + dir + '<br>回った数：原動 ' + Math.abs(st.turnA).toFixed(1) + '／従動 ' + Math.abs(st.turnB).toFixed(1) + ' 回転';
}

// ================= カム機構 =================
const CT = 1.2;                                    // カムの板の厚み（12mm・模式）
box(gC, -9.2, 9.8, -8.6, -8, -6.8, 3.6, M.table);
box(gC, -8, 8.6, -8, 14.8, -2.2, -1.8, M.board);
box(gC, -8, 8.6, -8, -7.4, -3.6, -0.4, M.foot);
cylZ(gC, 0.3, -2.6, 1.0, M.shaft, 0, 0, 24); cylZ(gC, 0.62, -1.8, -1.35, M.collar, 0, 0, 28);
cylZ(gC, 1.7, -5.2, -2.2, M.motor, 0, 0, 36); cylZ(gC, 1.2, -5.5, -5.2, M.hub, 0, 0, 28);
{ // ガイド（従動節がまっすぐ上下するように支える。穴に棒が通る）
  const s = new THREE.Shape(); s.moveTo(-1.3, -0.7); s.lineTo(1.3, -0.7); s.lineTo(1.3, 0.7); s.lineTo(-1.3, 0.7); s.closePath();
  const h = new THREE.Path(); h.absarc(0, 0, 0.29, 0, PI * 2, true); s.holes.push(h);
  const g = new THREE.ExtrudeGeometry(s, { depth: 0.74, bevelEnabled: false, curveSegments: 24 }); g.rotateX(-PI / 2);
  add(gC, g, M.collar, 0, 6.42, 0); box(gC, -0.6, 0.6, 6.5, 7.08, -1.8, -0.7, M.foot);
}
const camRot = new THREE.Group(), fol = new THREE.Group(), ruler = new THREE.Group(), arC = new THREE.Group(); gC.add(camRot, fol, ruler, arC);
{ // 従動節：とがった先＋棒＋上の板＋目盛りを指す針
  const s = new THREE.Shape(); s.moveTo(0, 0); s.lineTo(0.26, 0.36); s.lineTo(-0.26, 0.36); s.closePath();
  const g = new THREE.ExtrudeGeometry(s, { depth: CT, bevelEnabled: false }); g.translate(0, 0, -CT / 2); add(fol, g, M.dark);
  add(fol, new THREE.CylinderGeometry(0.24, 0.24, 5.74, 24), M.rod, 0, 3.23, 0);
  box(fol, -1.05, 1.05, 6.1, 6.47, -0.65, 0.65, M.dark);
  box(fol, 1.05, 3.4, 6.44, 6.5, 0.22, 0.28, M.teal); const h = add(fol, new THREE.ConeGeometry(0.13, 0.3, 12), M.teal, 3.53, 6.47, 0.25); h.rotation.z = -PI / 2;
}
const aFol = new THREE.Object3D(); aFol.position.set(-1.5, 3.9, 0.4); fol.add(aFol);
{ // 目盛り（従動節のいちばん下からの高さ・mm）。0 の線は、従動節がいちばん下のときの上の板の高さ
  const cv = document.createElement('canvas'); cv.width = 128; cv.height = 416; const g = cv.getContext('2d'), Y = mm => 416 - (mm + 4) / 39 * 416;
  g.fillStyle = '#fffdf5'; g.fillRect(0, 0, 128, 416); g.strokeStyle = '#334155'; g.fillStyle = '#334155'; g.font = 'bold 30px sans-serif'; g.textBaseline = 'middle';
  for (let mm = 0; mm <= 30; mm++) { const y = Y(mm), big = mm % 10 === 0, mid = mm % 5 === 0; g.lineWidth = big ? 4 : mid ? 3 : 1.5; g.beginPath(); g.moveTo(0, y); g.lineTo(big ? 44 : mid ? 30 : 16, y); g.stroke(); if (big) g.fillText(String(mm), 54, y + 1); }
  g.font = 'bold 22px sans-serif'; g.fillText('mm', 78, Y(34));
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  box(ruler, 3.7, 4.9, -0.4, 3.5, -0.02, 0.1, std(0xfffdf5)); const pl = add(ruler, new THREE.PlaneGeometry(1.2, 3.9), new THREE.MeshStandardMaterial({ map: t, roughness: 0.8 }), 4.3, 1.55, 0.102); pl.castShadow = false;
  box(ruler, 4.1, 4.5, 1.2, 1.8, -1.8, -0.02, M.foot);
}
function buildCam(c) {
  clear(camRot); const pts = [];
  for (let k = 0; k < 240; k++) { const a = k / 240 * 2 * PI, r = K.camR(a, c) * U; pts.push(new THREE.Vector2(r * cos(a), r * sin(a))); }
  const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts), { depth: CT, bevelEnabled: false }); g.translate(0, 0, -CT / 2); add(camRot, g, [M.camFace, M.camSide]);
  cylZ(camRot, 0.42, -CT / 2 - 0.2, CT / 2 + 0.2, M.hub, 0, 0, 24); cylZ(camRot, 0.13, CT / 2 + 0.2, CT / 2 + 0.24, M.light, 0, 0, 16);
  cylZ(camRot, 0.21, CT / 2, CT / 2 + 0.1, M.red, K.camR(0, c) * U * 0.72, 0, 20);                       // 赤い印（上の図と同じ位置）
  if (c.sh === 'ecc') { const e = c.p * U, z0 = CT / 2, z1 = CT / 2 + 0.06;                             // ＋＝円板の中心（回転の中心からずれている）
    box(camRot, e - 0.32, e + 0.32, -0.05, 0.05, z0, z1, M.red); box(camRot, e - 0.05, e + 0.05, -0.32, 0.32, z0, z1, M.red); if (e > 0.5) box(camRot, 0.42, e, -0.025, 0.025, z0, z0 + 0.03, M.red); }
  if (c.sh === 'egg') for (let k = 0; k < 36; k++) { const a = k * PI / 18, m = add(camRot, new THREE.BoxGeometry(0.26, 0.05, 0.03), M.dash, 2.95 * cos(a), 2.95 * sin(a), CT / 2 + 0.015); m.rotation.z = a + PI / 2; m.castShadow = false; }   // 点線＝もとの円
}
const lCam = lab('C', SM ? 'カム' : 'カム（原動節）', [0, 0, 0.9], { accent: true }), lFol = lab('C', '従動節', [0, 0, 0], { accent: true, obj: aFol });
const lGd = lab('C', 'ガイド', [-2.9, 6.3, 0.8], { sub: true }), lSc = lab('C', '高さの目盛り（mm）', [4.3, 0, 0.3], { sub: true }), lCw = lab('C', '時計回りに回る', [0, 0, 1], { sub: true });
let keyC = '', RMIN = 0, RMAX = 0, camR3 = 3;
function updC(st) {
  const c = K.CP(), key = c.sh + c.p;
  if (key !== keyC) {
    keyC = key; let mn = 1e9, mx = -1e9;
    for (let k = 0; k <= 720; k++) { const r = K.camR(PI - k / 720 * 2 * PI, c); mn = Math.min(mn, r); mx = Math.max(mx, r); }   // 上の図の prep() と同じ求め方
    RMIN = mn; RMAX = mx; buildCam(c); ruler.position.y = RMIN * U + 6.47;
    const R = RMAX * U + 0.7; arcArrow(arC, R, PI * 0.82, PI * 1.18, 1, M.teal, 0.95);
    camR3 = R; lSc.at(4.3, ruler.position.y + 4.0, 0.3); lCw.at(-R - 0.5, 1.6, 1);
  }
  const th = st.thC, rUp = K.camR(PI - th, c), disp = rUp - RMIN, deg = ((th * 180 / PI) % 360 + 360) % 360;
  { const top = v.cam.ph > 1.1; lCam.at(top ? 0 : -(camR3 * 0.72 + 2.3), top ? 0 : -(camR3 * 0.72 + 1.9), top ? 3 : 0.9); aFol.position.set(top ? -5 : -2.9, top ? 3.9 : 6.2, top ? -0.6 : 0.4); }
  camRot.rotation.z = 1.5 * PI - th;                        // 上の図：th＝0 でとがった側が真下。時計回りに回る
  fol.position.y = rUp * U;                                 // 従動節の先は、真上の向きのカムの半径の所にある
  const name = $('shape').selectedOptions[0].textContent, stroke = Math.round((RMAX - RMIN) * 10) / 10;
  return SM ? '<b>' + name.replace(/（.*$/, '') + '</b><br>' + Math.round(deg) + '°・高さ ' + disp.toFixed(1) + 'mm'
    : '<b>' + name + '</b><br>回転角 ' + Math.round(deg) + '°　いまの高さ ' + disp.toFixed(1) + 'mm<br>上下の幅 ' + stroke + 'mm（カム1回転で1往復）';
}

// ---- 毎フレーム ----
const hud = $('hud3d'); hud.style.display = '';
if (SM) { hud.style.fontSize = '11px'; hud.style.padding = '3px 6px'; hud.style.left = hud.style.top = '6px'; }
const CAMS = { P: { tgt: [0, -0.3, 0], d: [42, 37, 36] }, C: { tgt: [0.5, 3.3, 0], d: [44, 42, 30] } };
// 動きを減らす設定の端末では止めておき、上の図を操作したときだけ、そのときの形に書きかえる
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
let liveUntil = performance.now() + 700;
if (RM) for (const e of ['input', 'change', 'click', 'pointermove']) (document.querySelector('.panel') || document).addEventListener(e, () => { liveUntil = performance.now() + 350; });
const still = () => RM && performance.now() > liveUntil;
let cur = '', lastHud = '';
v.onFrame(() => {
  const st = K.st(), m = st.mode === 'C' ? 'C' : 'P';
  if (m !== cur) {
    gP.visible = m === 'P'; gC.visible = m === 'C';
    LB.P.forEach(l => { l.show = m === 'P'; }); LB.C.forEach(l => { l.show = m === 'C'; });
    if (SM) shift(m === 'C' ? 0.13 : 0, m === 'C' ? 0.03 : 0.05); else shift(m === 'C' ? 0.12 : 0.04, m === 'C' ? 0 : 0.05);
    const c = CAMS[m]; ['persp', 'front', 'top'].forEach((k, i) => { v.views[k].tgt = c.tgt; v.views[k].dist = c.d[i] * ZF; });
    const on = document.querySelector('#camRow3d button.on'); v.setView(on ? on.dataset.v : 'persp', !cur); if (!cur && !RM) { v.cam.dist *= 1.4; v.cam.th -= 0.6; } cur = m;   // 出だしだけ、カメラがゆっくり寄る
  }
  if (still() && lastHud) return;
  const h = m === 'P' ? updP(st) : updC(st);
  if (h !== lastHud) { lastHud = h; hud.innerHTML = h; }
});

// ---- 保険：速くスクロールしたとき、共通部品の「見えているか」の判定が古いままで絵が止まることがある。見えているのに描かれていなければ、ここから描く ----
{ let vis = true, n = 0, seen = -1; v.onFrame(() => { n++; });
  new IntersectionObserver(es => { vis = es[es.length - 1].isIntersecting; }).observe(v.el);
  (function watch(now) { requestAnimationFrame(watch); if (vis && n === seen) { try { v.step(now); } catch (e) { window.__err = String(e && e.stack || e); } } seen = n; })(performance.now()); }
