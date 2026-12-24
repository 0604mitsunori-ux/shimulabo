// ダニエル電池：解説の3D図解（電子は導線を、イオンはセロハンを通って、ぐるりとつながる）。イオンの色はページのシミュレーターと同じ
import { THREE, figure, flow, add, mat } from '../../assets/three/fig3d.js';
import { arrow, sprite } from '../../assets/three/anim3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const C = { zn: 0x9ca3af, zni: 0x64748b, cu: 0xc2703d, cui: 0x2563eb, so: 0xea580c, e: 0xfacc15 }, cl = x => Math.max(0, Math.min(1, x)), io = x => { x = cl(x); return x * x * (3 - 2 * x); };
const XZ = -2.05, XC = 2.05, ZF = 0.86;            // 亜鉛板・銅板の位置、粒を見せる手前の面
figure('fig3d-1', {
  bg: 0xe9f0f4, fov: 32, size: 6, swing: 0.09, phMin: -0.05, cam: { tgt: [0, 1.7, 0], dist: 11, th: 0.25, ph: 0.2 }, auto: 7,
  steps: [
    { b: '亜鉛板', note: '−極では、亜鉛の原子が電子を2個おいて、亜鉛イオン Zn²⁺ になって液の中へとけ出します。', cam: { tgt: [-1.45, 1.35, 0.3], dist: 5.6, th: 0.2, ph: 0.12 } },
    { b: '導線', note: 'おいていかれた電子は、導線を通って銅板へ流れます。電流の向きは、その反対です。', cam: { tgt: [0, 3.0, 0], dist: 10, th: 0.12, ph: 0.12 } },
    { b: '銅板', note: '＋極では、銅イオン Cu²⁺ が流れてきた電子を2個受け取り、銅の原子になって銅板につきます。', cam: { tgt: [1.45, 1.35, 0.3], dist: 5.6, th: -0.2, ph: 0.12 } },
    { b: 'セロハン', note: 'セロハンの小さな穴を、硫酸イオンは−極側へ、亜鉛イオンは＋極側へ通ります。電気のかたよりが消えて、電流が流れ続けます。', cam: { tgt: [0, 1.05, 0.3], dist: 6.2, th: 0.28, ph: 0.1 } },
  ],
  build(s) {
    add(s, rbox(8.6, 0.24, 3.6, 0.1), 0xd8c3a2, [0, -0.2, 0]);
    // 水そう（すきとおった箱）と、2つの液
    const glass = mat(0xdff1f8, { transparent: true, opacity: 0.2, roughness: 0.05, depthWrite: false, side: THREE.DoubleSide }), g = new THREE.Mesh(new THREE.BoxGeometry(6.2, 2.75, 2.5), glass); g.position.set(0, 1.32, 0.1); g.renderOrder = 6; s.scene.add(g);
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(6.2, 2.75, 2.5)), new THREE.LineBasicMaterial({ color: 0x7f9aa8 })); edge.position.copy(g.position); s.scene.add(edge); add(s, new THREE.BoxGeometry(6.2, 0.06, 2.5), 0xc3d6de, [0, -0.04, 0.1]);
    const liq = (x, color, o) => { const m = new THREE.Mesh(new THREE.BoxGeometry(3, 2.2, 2.4), mat(color, { transparent: true, opacity: o, roughness: 0.15, depthWrite: false })); m.position.set(x, 1.1, 0.1); m.renderOrder = 3; s.scene.add(m); return m; };
    liq(-1.52, 0xbfd6df, 0.2); liq(1.52, 0x60a5fa, 0.32);
    // セロハン（小さな穴をかいた膜）
    const cv = document.createElement('canvas'); cv.width = 128; cv.height = 192; const c = cv.getContext('2d'); c.fillStyle = 'rgba(240,196,120,.62)'; c.fillRect(0, 0, 128, 192); c.globalCompositeOperation = 'destination-out'; for (let y = 0; y < 12; y++) for (let x = 0; x < 8; x++) { c.beginPath(); c.arc(x * 16 + 8 + (y % 2) * 4 - 2, y * 16 + 8, 3.4, 0, 7); c.fill(); }
    const film = add(s, new THREE.BoxGeometry(0.05, 2.5, 2.45), new THREE.MeshStandardMaterial({ map: new THREE.CanvasTexture(cv), transparent: true, side: THREE.DoubleSide, roughness: 0.5, depthWrite: false }), [0, 1.22, 0.1]); film.castShadow = false; film.renderOrder = 5;
    // 金属板
    add(s, rbox(0.34, 3, 1.1, 0.05), mat(C.zn, { metalness: 0.35, roughness: 0.42 }), [XZ, 1.75, -0.1]); add(s, rbox(0.34, 3, 1.1, 0.05), mat(C.cu, { metalness: 0.35, roughness: 0.4 }), [XC, 1.75, -0.1]);
    // 導線とモーター（プロペラ）
    const top = 3.95, wire = pts => new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p)), false, 'catmullrom', 0.12), tube = (pts, col) => { const m = new THREE.Mesh(new THREE.TubeGeometry(wire(pts), 80, 0.05, 10), mat(col)); m.castShadow = true; s.scene.add(m); };
    tube([[XZ, 3.15, 0], [XZ, top - 0.25, 0], [XZ + 0.25, top, 0], [-0.45, top, 0]], 0x3b4754); tube([[0.45, top, 0], [XC - 0.25, top, 0], [XC, top - 0.25, 0], [XC, 3.15, 0]], 0xc0453a);
    const mo = add(s, new THREE.CylinderGeometry(0.36, 0.36, 0.8, 32), mat(0xf0f3f5, { metalness: 0.3, roughness: 0.35 }), [0, top, 0]); mo.rotation.x = Math.PI / 2; const pr = new THREE.Group(); pr.position.set(0, top, 0.56); s.scene.add(pr); for (let i = 0; i < 3; i++) { const b = add(s, rbox(0.2, 0.62, 0.04, 0.02), 0x16a34a, [0, 0, 0], pr); b.geometry.translate(0, 0.4, 0); b.rotation.z = i * 2.094; } const hub = add(s, new THREE.CylinderGeometry(0.1, 0.1, 0.12, 18), 0x374151, [0, 0, 0.02], pr); hub.rotation.x = Math.PI / 2;
    // 電子（黄色）：亜鉛板の手前の面 → 導線 → 銅板の手前の面
    const zf = 0.5, ep = wire([[XZ, 2.55, zf], [XZ, 2.95, zf], [XZ, 3.3, 0.12], [XZ, top - 0.2, 0.12], [XZ + 0.25, top + 0.02, 0.12], [-0.5, top + 0.02, 0.12], [0.5, top + 0.02, 0.12], [XC - 0.25, top + 0.02, 0.12], [XC, top - 0.2, 0.12], [XC, 3.3, 0.12], [XC, 2.95, zf], [XC, 2.55, zf]]); ep.isCurve = true;
    const ef = flow(s, ep, { n: 20, color: C.e, size: 0.085, speed: 0.045, glow: true });
    const BL = [], cv3 = new THREE.Vector3(), ball = (color, r, txt, tc = '#ffffff', z = 1) => { const q = new THREE.Group(), m = new THREE.Mesh(new THREE.SphereGeometry(r, 24, 18), mat(color, { roughness: 0.35 })); m.castShadow = true; q.add(m); const t = sprite(txt, { color: tc, size: r * z, pad: 4 }); t.position.z = r * 1.22; t.renderOrder = 9; q.add(t); s.scene.add(q); BL.push({ q, t, d: r * 1.12 }); return q; };
    const ele = () => ball(C.e, 0.15, 'e⁻', '#5b3d00', 1.25);
    // ①亜鉛：板の右の面から原子が出て、イオンになる ③銅：イオンが板の左の面につく
    const zs = [0, 1].map(i => ({ a: ball(C.zn, 0.27, 'Zn', '#1f2937', 1.2), i: ball(C.zni, 0.27, 'Zn²⁺', '#ffffff', 1), e: [ele(), ele()], y: [1.55, 0.75][i], o: i * 0.5 })), cs = [0, 1].map(i => ({ a: ball(C.cu, 0.27, 'Cu', '#ffffff', 1.2), i: ball(C.cui, 0.27, 'Cu²⁺', '#ffffff', 1), e: [ele(), ele()], y: [1.55, 0.75][i], o: i * 0.5 }));
    // ④セロハンを通るイオン
    const thr = [[C.so, 'SO₄²⁻', -1, 1.86, 0], [C.zni, 'Zn²⁺', 1, 1.14, 0.33], [C.so, 'SO₄²⁻', -1, 0.42, 0.6]].map(([col, t, d, y, o]) => ({ b: ball(col, d < 0 ? 0.33 : 0.27, t, '#ffffff', d < 0 ? 0.78 : 1), d, y, o }));
    // ただよっているイオン
    const idle = [[C.so, 'SO₄²⁻', -1.3, 0.24, -0.75], [C.so, 'SO₄²⁻', 1.3, 0.24, -0.75], [C.zni, 'Zn²⁺', -2.72, 1.4, 0.1], [C.so, 'SO₄²⁻', 2.72, 1.2, 0.2], [C.cui, 'Cu²⁺', 2.75, 0.5, 0.1], [C.so, 'SO₄²⁻', -2.72, 0.45, 0.1]].map(([col, t, x, y, z], i) => ({ b: ball(col, t[0] === 'S' ? 0.27 : 0.22, t, '#ffffff', t[0] === 'S' ? 0.78 : 1), x, y, z, i }));
    const LZ = s.label('亜鉛板（−極）', [XZ, 3.3, 0.5]), LC = s.label('銅板（＋極）', [XC, 3.3, 0.5]), LS = s.label('セロハン', [0, 2.5, 0.8]);
    const ae = arrow(0xb7860b, 0.05).set([-1.7, top + 0.98, -0.2], [1.7, top + 0.98, -0.2]), ac = arrow(0xdc2626, 0.05).set([1.7, top + 1.62, -0.2], [-1.7, top + 1.62, -0.2]); s.scene.add(ae, ac);
    const LE = s.label('電子の向き', [0, top + 1.0, -0.2], { pri: 2 }), LI = s.label('電流の向き', [0, top + 1.64, -0.2], { pri: 2 });
    const L1 = s.label('とけてイオンになる', [-0.95, 2.1, 0.8], { acc: true }), L3 = s.label('電子をもらって銅になる', [0.95, 2.1, 0.8], { acc: true }), P = 4.4;
    return (t, dt) => {
      const st = s.step; pr.rotation.z -= dt * 7;
      zs.forEach(q => { const p = (t / P + q.o) % 1, x0 = XZ + 0.17, out = io((p - 0.22) / 0.55), z = 0.62; q.a.visible = p < 0.22; q.a.position.set(x0 + 0.06, q.y, z); q.a.scale.setScalar(io(p / 0.08)); q.i.visible = p >= 0.22; q.i.position.set(x0 + 0.06 + out * 0.95, q.y + 0.12 * Math.sin(p * 9) * out, z); q.i.scale.setScalar(1 - io((p - 0.9) / 0.1));
        q.e.forEach((e, j) => { e.visible = p >= 0.2 && p < 0.8; const k = io((p - 0.26) / 0.5); e.position.set(XZ - 0.08 + j * 0.16 * (1 - k * 0.4), q.y + 0.08 - j * 0.16 + k * (2.75 - q.y), z + 0.02); e.scale.setScalar(io((p - 0.2) / 0.06) * (1 - io((p - 0.72) / 0.08))); }); });
      cs.forEach(q => { const p = (t / P + q.o + 0.15) % 1, x0 = XC - 0.17, k = io(p / 0.5), z = 0.62; q.i.visible = p < 0.55; q.i.position.set(x0 - 1.01 + k * 0.95, q.y + 0.12 * Math.sin(p * 9) * (1 - k), z); q.i.scale.setScalar(io(p / 0.08)); q.a.visible = p >= 0.55; q.a.position.set(x0 - 0.06, q.y, z); q.a.scale.setScalar(1 - io((p - 0.92) / 0.08));
        q.e.forEach((e, j) => { e.visible = p > 0.05 && p < 0.58; const m = io((p - 0.05) / 0.45); e.position.set(XC - 0.08 + j * 0.16, 2.75 + m * (q.y + 0.08 - j * 0.16 - 2.75), z + 0.02); e.scale.setScalar(io((p - 0.05) / 0.08) * (1 - io((p - 0.52) / 0.06))); }); });
      thr.forEach(q => { const p = (t / 5.2 + q.o) % 1, x = (p * 2 - 1) * 0.95 * q.d; q.b.position.set(x, q.y + 0.08 * Math.sin(t * 1.6 + q.o * 9), 0.62); q.b.scale.setScalar(io(p / 0.1) * (1 - io((p - 0.9) / 0.1))); q.b.visible = st === 3; });
      idle.forEach(q => { q.b.position.set(q.x + 0.08 * Math.sin(t * 0.9 + q.i * 2), q.y + 0.09 * Math.sin(t * 1.1 + q.i), q.z); });
      BL.forEach(({ q, t, d }) => { t.position.copy(cv3.copy(s.camera.position).sub(q.position).normalize().multiplyScalar(d)); });
      if (st === 1) { LZ.at(XZ - 0.95, 2.95, 0); LC.at(XC + 0.95, 2.95, 0); } else { LZ.at(XZ - 0.55, 2.42, 0.6); LC.at(XC + 0.55, 2.42, 0.6); }
      ae.visible = ac.visible = LE.show = LI.show = st === 1; LS.show = st === 3; LZ.show = st !== 2; LC.show = st !== 0; L1.show = st === 0; L3.show = st === 2;
    };
  },
});
