// 滑車と仕事：解説の3D図解。定滑車（左）と動滑車（右）で、同じ荷物を同じ高さまで上げる → 動滑車は力が半分・引く長さが2倍
// 数字は本文と同じ：1000g（10N）を0.5m上げる。定滑車＝10N・0.5m／動滑車＝5N・1.0m。場面の 0.8 が 0.5m
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const H = 0.8, R = 0.4, XF = -1.75, XM = 1.05, RED = 0xd6352b, BLU = 0x2b6fb5, GRN = 0x2f9a5c, ORG = 0xe88a1a;
figure('fig3d-1', {
  bg: 0xe8eef1, size: 5, fov: 32, hemi: 1.65, sunI: 2.1, swing: 0.1, phMin: -0.05,
  cam: { tgt: [-0.1, 2.02, 0], dist: 8.7, th: 0.1, ph: 0.1 }, auto: 9,
  steps: [
    { b: '定滑車', note: '上に固定した滑車です。10Nの荷物を0.5m上げるには、10Nでひもを0.5m引きます。力の大きさは同じで、下向きに引けるようになります。', cam: { tgt: [-0.45, 2.02, 0], dist: 8.5, th: 0.04, ph: 0.1 } },
    { b: '動滑車：力', note: '荷物といっしょに上がる滑車です。左と右の2本のひもで、荷物を5Nずつ支えます。だから、手で引く力は半分の5Nですみます。', cam: { tgt: [0.45, 2.02, 0], dist: 8.5, th: 0.16, ph: 0.1 } },
    { b: '動滑車：長さ', note: '荷物を0.5m上げるには、左のひもも右のひもも0.5mずつ短くします。だから、手で引く長さは合わせて1.0m。力が半分のかわりに2倍です。', cam: { tgt: [0.5, 2.02, 0], dist: 8.5, th: 0.1, ph: 0.08 }, sec: 11 },
  ],
  build(s) {
    const S = s.scene, wood = mat(0xc59a68), iron = mat(0x6d7b85, { roughness: 0.35, metalness: 0.35 }), rope = mat(0xf0e2bd, { roughness: 0.9 }), dark = mat(0x9a7b45);
    const fl = add(s, rbox(7.4, 0.16, 2.6, 0.06), 0xcdd6da, [-0.2, -0.08, 0]); fl.castShadow = false;
    // 木のわく（はりは少し奥）
    const BY = 3.72; add(s, rbox(6.3, 0.24, 0.3, 0.05), wood, [-0.3, BY, -0.55]); for (const x of [-3.3, 2.7]) add(s, rbox(0.24, BY, 0.3, 0.05), wood, [x, BY / 2, -0.55]);
    const cylZ = (r, h, m, p, pr) => { const o = add(s, new THREE.CylinderGeometry(r, r, h, 40), m, p, pr); o.rotation.x = PI / 2; return o; };
    // 滑車：みぞのある輪・4つのあな・軸・わく
    const pulley = (col, up) => { const g = new THREE.Group(), w = new THREE.Group(); S.add(g); g.add(w); const pf = [[0.1, -0.09], [R + 0.075, -0.09], [R + 0.075, -0.06], [R - 0.02, -0.02], [R - 0.02, 0.02], [R + 0.075, 0.06], [R + 0.075, 0.09], [0.1, 0.09]].map(p => new THREE.Vector2(...p)); const lm = add(s, new THREE.LatheGeometry(pf, 60), mat(col, { roughness: 0.4, side: THREE.DoubleSide }), [0, 0, 0], w); lm.rotation.x = PI / 2; for (let i = 0; i < 4; i++) { const a = i * PI / 2 + 0.4; cylZ(0.085, 0.2, mat(i ? 0xf6f3ea : 0xf2b632), [Math.cos(a) * 0.24, Math.sin(a) * 0.24, 0], w); } cylZ(0.07, 0.34, iron, [0, 0, 0], g); for (const z of [-0.145, 0.145]) add(s, rbox(0.13, 0.62, 0.03, 0.01), iron, [0, up * 0.27, z], g); add(s, rbox(0.15, 0.08, 0.32, 0.02), iron, [0, up * 0.6, 0], g); return { g, w }; };
    const weight = () => { const g = new THREE.Group(); S.add(g); const m = mat(0x55646f, { roughness: 0.4, metalness: 0.25 }); add(s, new THREE.CylinderGeometry(0.4, 0.42, 0.66, 44), m, [0, -0.52, 0], g); add(s, new THREE.CylinderGeometry(0.14, 0.4, 0.09, 44), m, [0, -0.145, 0], g); add(s, new THREE.CylinderGeometry(0.424, 0.424, 0.1, 44), mat(0xf2b632), [0, -0.52, 0], g); const h = add(s, new THREE.TorusGeometry(0.08, 0.025, 10, 26), iron, [0, -0.04, 0], g); return g; };
    // にぎった手（そでつき）
    const hand = (dx, dy) => { const g = new THREE.Group(); S.add(g); const sk = mat(0xf0c39d); add(s, rbox(0.24, 0.32, 0.2, 0.08), sk, [0.07, 0, -0.02], g); for (let i = 0; i < 4; i++) { const f = add(s, new THREE.CapsuleGeometry(0.045, 0.16, 5, 12), sk, [0, 0.12 - i * 0.08, 0.1], g); f.rotation.z = PI / 2; } const a = new THREE.Group(); a.position.set(0.14, 0, -0.02); a.rotation.z = Math.atan2(-dx, dy); g.add(a); add(s, new THREE.CapsuleGeometry(0.085, 0.24, 6, 16), sk, [0, 0.2, 0], a); add(s, new THREE.CylinderGeometry(0.13, 0.17, 0.5, 26), 0x2f8f9d, [0, 0.58, 0], a); return g; };
    // ひも：上下のまっすぐな所は長さを変え、滑車の所は半円
    const seg = () => { const m = add(s, new THREE.CylinderGeometry(0.034, 0.034, 1, 12), rope); m.set = (x, a, b) => { m.position.set(x, (a + b) / 2, 0); m.scale.y = Math.max(0.001, Math.abs(b - a)); }; return m; }, arc = () => add(s, new THREE.TorusGeometry(R + 0.012, 0.034, 10, 40, PI), rope);
    const mk = n => { const m = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.042, 0.042, 0.07, 12), dark, n); m.frustumCulled = false; S.add(m); return m; }, M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Z = new THREE.Vector3(0, 0, 1), V1 = new THREE.Vector3(1, 1, 1), P = new THREE.Vector3(), V0 = new THREE.Vector3(0, 0, 0);
    const put = (m, i, x, y, a, on) => { Q.setFromAxisAngle(Z, a); M.compose(P.set(x, y, 0), Q, on ? V1 : V0); m.setMatrixAt(i, M); };
    // 定滑車
    const FY = 2.88, pf = pulley(0x4c9bb0, 1), wf = weight(), hf = hand(0.9, -0.55), f1 = seg(), f2 = seg(), fa = arc(), fm = mk(16); pf.g.position.set(XF, FY, 0); fa.position.set(XF, FY, 0); add(s, rbox(0.16, 0.12, 0.7, 0.03), iron, [XF, FY + 0.68, -0.25]);
    // 動滑車
    const pm = pulley(0xe0704a, -1), wm = weight(), hm = hand(0.9, 0.35), m1 = seg(), m2 = seg(), ma = arc(), mm = mk(20); ma.rotation.z = PI; add(s, rbox(0.14, 0.12, 0.72, 0.03), iron, [XM - R, BY - 0.06, -0.25]); add(s, new THREE.SphereGeometry(0.07, 16, 12), dark, [XM - R, BY - 0.15, 0]);
    // 力の矢印（長さは力に比例）
    const ar = c => { const a = arrow(c, 0.055); S.add(a); a.children.forEach(o => { o.castShadow = false; }); return a; }, K = 0.085, aF = ar(RED), aFw = ar(BLU), aM = ar(RED), aL = ar(BLU), aR = ar(BLU);
    // 長さの棒
    const bar = (c, w = 0.13) => { const m = add(s, new THREE.BoxGeometry(w, 1, 0.06), mat(c, { roughness: 0.5 })); m.castShadow = false; m.set = (x, a, b, z = 0) => { m.visible = Math.abs(b - a) > 0.01; m.position.set(x, (a + b) / 2, z); m.scale.y = Math.max(0.001, Math.abs(b - a)); }; return m; }, bF = bar(ORG), bFw = bar(0x7a8791), bMw = bar(0x7a8791), bM = bar(ORG), bL = bar(GRN), bR = bar(0x9b59b6);
    const gh = pulley(0xe0704a, -1); gh.g.traverse(o => { if (o.isMesh) { o.material = new THREE.MeshBasicMaterial({ color: 0xb9c4ca, transparent: true, opacity: 0.28, depthWrite: false }); o.castShadow = o.receiveShadow = false; } });
    const L = { f: s.label('10N', [0, 0, 0], { acc: true }), fd: s.label('', [0, 0, 0]), fw: s.label('荷物 10N', [0, 0, 0]), m: s.label('5N', [0, 0, 0], { acc: true }), md: s.label('', [0, 0, 0], { acc: true }), l: s.label('5N', [0, 0, 0]), r: s.label('5N', [0, 0, 0]), wl: s.label('左 0.5m', [0, 0, 0]), wr: s.label('右 0.5m', [0, 0, 0]), tf: s.label('定滑車', [XF, 4.0, -0.4]), tm: s.label('動滑車', [XM, 4.0, -0.4]), mw: s.label('荷物 10N', [0, 0, 0]), up: s.label('', [0, 0, 0]) }, V = k => (k * 0.5).toFixed(1) + 'm';
    return t => {
      const k = s.step, per = k === 2 ? 11 : 6, q = s.st % per, u = k === 2 ? sm(0.7, 3.4, q) * (1 - sm(10.3, 10.9, q)) : sm(0.7, 3.4, q) * (1 - sm(5.0, 5.8, q)), up = u * H;
      // 左：定滑車
      const wy = 0.95 + up, hy = 2.25 - up; wf.position.set(XF - R, wy, 0); f1.set(XF - R, wy, FY); f2.set(XF + R, hy - 0.22, FY); hf.position.set(XF + R, hy, 0); pf.w.rotation.z = -up / R;
      for (let i = 0; i < 16; i++) { const d = 0.28 * i + 0.1, a = FY - hy, b = a + PI * R; if (d < a) put(fm, i, XF + R, hy + d, 0, 1); else if (d < b) { const w = (d - a) / R; put(fm, i, XF + Math.cos(w) * (R + 0.012), FY + Math.sin(w) * (R + 0.012), w, 1); } else { const y = FY - (d - b); put(fm, i, XF - R, y, 0, y > wy + 0.05); } } fm.instanceMatrix.needsUpdate = true;
      aF.set([XF + R, hy - 0.24, 0.14], [XF + R, hy - 0.24 - 10 * K, 0.14]); aFw.set([XF - R, wy + 0.05, 0.14], [XF - R, wy + 0.05 + 10 * K, 0.14]); bF.set(XF + R + 0.62, 2.25, hy); bFw.set(XF - R - 0.62, 0.09, 0.09 + up);
      // 右：動滑車（輪の下をひもが通る）
      const py = 1.46 + up, ey = 1.95 + 2 * up; pm.g.position.set(XM, py, 0); pm.w.rotation.z = up / R; wm.position.set(XM, py - 0.6, 0); m1.set(XM - R, py, BY - 0.12); m2.set(XM + R, py, ey + 0.2); ma.position.set(XM, py, 0); hm.position.set(XM + R, ey, 0);
      for (let i = 0; i < 20; i++) { const d = 0.28 * i + 0.1, a = ey - py, b = a + PI * R; if (d < a) put(mm, i, XM + R, ey - d, 0, 1); else if (d < b) { const w = (d - a) / R; put(mm, i, XM + Math.cos(w) * (R + 0.012), py - Math.sin(w) * (R + 0.012), -w, 1); } else { const y = py + (d - b); put(mm, i, XM - R, y, 0, y < BY - 0.2); } } mm.instanceMatrix.needsUpdate = true;
      aM.set([XM + R, ey + 0.22, 0.14], [XM + R, ey + 0.22 + 5 * K, 0.14]); aL.set([XM - R, py + 0.12, 0.14], [XM - R, py + 0.12 + 5 * K, 0.14]); aR.set([XM + R, py + 0.12, 0.14], [XM + R, py + 0.12 + 5 * K, 0.14]); aR.visible = aL.visible = k === 1; aFw.visible = k === 0; aF.visible = k === 0; aM.visible = k > 0;
      // 3段目：短くなった分（左・右）を、引いた長さの棒へ運ぶ
      const c = sm(3.8, 5.2, q) * (k === 2 ? 1 : 0), dn = k === 2 ? 1 - sm(10.2, 10.6, q) : 0, X2 = XM + R + 0.86, y0 = 1.46, e0 = 1.95; gh.g.visible = k === 2 && u > 0.05; gh.g.position.set(XM, y0, -0.02);
      const pl = up * (dn > 0 ? 1 : 0); bL.set(lerp(XM - R, X2, c), lerp(y0, e0, c), lerp(y0, e0, c) + pl, lerp(0.02, 0.05, c) + 0.6 * Math.sin(c * PI)); bR.set(lerp(XM + R, X2, c), lerp(y0, e0 + H, c), lerp(y0, e0 + H, c) + pl, lerp(0.02, 0.05, c) + 0.6 * Math.sin(c * PI)); if (k !== 2) bL.visible = bR.visible = false;
      bM.set(X2 + (k === 2 ? 0.16 : 0), e0, ey); if (k === 0) bM.visible = false; bMw.set(XM - R - 0.72, 0.09, 0.09 + up); bF.visible = bF.visible && k === 0;
      // 名札
      L.f.show = L.fd.show = L.fw.show = k === 0; L.f.at(XF + R + 0.46, hy - 0.9, 0.1); L.fd.set('引く長さ ' + V(u)); L.fd.at(XF + R + 1.0, 2.3, 0); L.fw.at(XF - R, wy - 0.72, 0.45);
      L.up.set('上がる ' + V(u)); L.up.at(k === 0 ? XF - R - 0.62 : XM - R - 0.72, -0.36, 0.1); L.m.show = k === 1; L.m.at(XM + R - 0.42, ey + 0.35, 0.1); L.l.show = L.r.show = k === 1; L.l.at(XM - R - 0.36, py + 0.2, 0.1); L.r.at(XM + R + 0.36, py + 0.16, 0.1); L.mw.show = k === 1; L.mw.at(XM, py - 1.32, 0.45);
      L.md.show = k > 0; L.md.set('引く長さ ' + (2 * +(u * 0.5).toFixed(1)).toFixed(1) + 'm'); L.md.at(X2 + 0.1, e0 - 0.85, 0); L.wl.show = L.wr.show = k === 2 && u > 0.5 && dn > 0.5; L.wl.at(lerp(XM - R - 0.5, X2 + 0.62, c), lerp(y0, e0, c) + 0.22, 0.05); L.wr.at(lerp(XM + R + 0.52, X2 + 0.62, c), lerp(y0, e0 + H, c) + 0.22, 0.05); L.tf.show = k === 0; L.tm.show = k > 0;
    };
  },
});
