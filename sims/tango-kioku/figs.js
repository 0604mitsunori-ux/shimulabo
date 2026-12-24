// 単語記憶テスト：解説の3D図解。「もう一度読む」と「思い出して書く」で、覚えている量が時間とともにどう変わるか
// 柱の高さ＝ Roediger・Karpicke(2006) 実験1で思い出せた割合（もう一度読む 81・54・42%、思い出す 75・68・56%）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { person, table, rbox } from '../../assets/three/kit3d.js';
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const RATE = [[81, 75], [54, 68], [42, 56]], UNIT = 5, K = 2.9 / 100;
figure('fig3d-1', {
  bg: 0xf1ede2, size: 5, fov: 30, hemi: 1.7, sunI: 2.1, swing: 0.1, phMin: 0,
  cam: { tgt: [0, 1.3, 0], dist: 9.6, th: 0, ph: 0.17 }, auto: 6,
  steps: [
    { b: '5分後', note: '5分後は、もう一度読んだ人のほうが、少し多く覚えていました。' },
    { b: '2日後', note: '2日たつと逆になります。何も見ずに思い出して書いた人のほうが、多く残っていました。' },
    { b: '1週間後', note: '1週間後も、思い出す練習をした人のほうが上。「読む」より「思い出す」ほうが、長く残りました。' },
  ],
  build(s) {
    const top = add(s, rbox(8.2, 0.24, 3.6, 0.1), 0xdcd3bf, [0, -0.12, 0.1]); top.castShadow = false;
    const G = [-1, 1].map((d, gi) => {
      const g = new THREE.Group(); g.position.set(d * 2.55, 0, -0.1); s.scene.add(g); const P = person({ h: 1.95, shirt: gi ? 0xe08a3a : 0x6a8fb5, hair: gi ? 0x2b2220 : 0x5a3a26 }); P.position.set(0, 0.02, -0.55); g.add(P); const T = table({ w: 1.7, d: 0.85, h: 0.86 }); T.position.z = 0.25; g.add(T); const u = P.userData.part; u.armL.rotation.set(-1.0, 0, 0.12); u.armR.rotation.set(-1.0, 0, -0.12); u.head.rotation.x = 0.28;
      const it = new THREE.Group(); it.position.set(0, 0.93, 0.28); g.add(it); let page = null, pen = null, lines = [];
      if (!gi) { for (const q of [-1, 1]) { const c = add(s, new THREE.BoxGeometry(0.42, 0.03, 0.54), 0x3f6f9c, [q * 0.21, 0.02, 0], it); c.rotation.z = q * 0.1; const p = add(s, new THREE.BoxGeometry(0.39, 0.04, 0.5), 0xffffff, [q * 0.2, 0.05, 0], it); p.rotation.z = q * 0.1; for (let i = 0; i < 5; i++) { const l = add(s, new THREE.BoxGeometry(0.28, 0.006, 0.022), 0x8a97a3, [q * 0.2, 0.076, -0.16 + i * 0.08], it); l.rotation.z = q * 0.1; l.castShadow = false; } } page = new THREE.Group(); page.position.y = 0.06; it.add(page); add(s, new THREE.BoxGeometry(0.38, 0.008, 0.49), 0xfffdf5, [0.19, 0, 0], page); }
      else { add(s, new THREE.BoxGeometry(0.62, 0.02, 0.56), 0xffffff, [0, 0.02, 0], it); for (let i = 0; i < 5; i++) { const l = add(s, new THREE.BoxGeometry(0.44, 0.006, 0.024), 0x37475a, [0, 0.034, -0.18 + i * 0.085], it); l.castShadow = false; l.geometry.translate(0.22, 0, 0); l.position.x = -0.22; lines.push(l); } pen = new THREE.Group(); it.add(pen); const b = add(s, new THREE.CylinderGeometry(0.022, 0.022, 0.42, 10), 0xe2b23c, [0.07, 0.24, -0.05], pen); b.rotation.set(-0.25, 0, -0.35); }
      // 思い出しているときの「はてな」のかわりの泡
      const bub = []; if (gi) for (const [x, y, r] of [[0.32, 2.02, 0.05], [0.44, 2.18, 0.08], [0.66, 2.42, 0.2]]) { const o = add(s, new THREE.SphereGeometry(r, 24, 18), mat(0xffffff, { roughness: 0.4 }), [x, y, -0.5], g); bub.push(o); }
      return { g, P, page, pen, lines, bub, it };
    });
    const bh = UNIT * K, geo = rbox(0.86, bh * 0.9, 0.86, 0.03), COL = [0x6a8fb5, 0xe08a3a], tw = [-0.72, 0.72].map((x, gi) => { const m = mat(COL[gi], { roughness: 0.5 }), l = Array.from({ length: 17 }, (_, j) => { const o = new THREE.Mesh(geo, m); o.castShadow = o.receiveShadow = true; s.scene.add(o); return o; }); const base = add(s, new THREE.CylinderGeometry(0.66, 0.7, 0.08, 40), 0xc2b493, [x, 0.04, 0.55]); base.castShadow = false; return { x, m, l, h: RATE[0][gi] }; });
    const ring = new THREE.Mesh(new THREE.TorusGeometry(0.78, 0.045, 10, 60), new THREE.MeshBasicMaterial({ color: 0xe23f2f })); ring.rotation.x = Math.PI / 2; s.scene.add(ring);
    const A = s.label('もう一度読む', [-2.6, -0.1, 0.75]), Bq = s.label('思い出して書く', [2.6, -0.1, 0.75]), W = s.label('こちらが多い', [0, 0, 0], { acc: true, pri: 2 }), M = s.label('覚えている量', [0, -0.1, 1.35]);
    let from = [RATE[0][0], RATE[0][1]]; s.onStep = i => { from = tw.map(q => q.h); if (i === 0) from = [100, 100].map((v, j) => Math.max(v * 0.86, RATE[0][j])); };
    return (t, dt) => {
      const k = s.step, f = sm(0.5, 2.0, s.st); tw.forEach((q, gi) => { q.h = lerp(from[gi], RATE[k][gi], f); q.l.forEach((o, j) => { const a = j * UNIT, v = clamp((q.h - a) / UNIT); if (v > 0.02) { o.visible = true; o.scale.set(1, v, 1); o.position.set(q.x, 0.08 + (a + UNIT * v / 2) * K, 0.55); o.rotation.set(0, Math.sin(j * 5.3) * 0.05, 0); } else { const gone = clamp((a - q.h) / 14), was = a < from[gi]; o.visible = was && gone < 1 && f < 1; const e = gone; o.scale.setScalar(Math.max(0.01, 1 - e)); o.position.set(q.x + (gi ? 1 : -1) * 0.25 * e, 0.08 + (a + UNIT / 2) * K + 0.75 * e, 0.55 + 0.5 * e); o.rotation.set(e * 1.2, e, 0); } }); });
      const w = RATE[k][0] > RATE[k][1] ? 0 : 1, on = f > 0.97; ring.visible = W.show = on; ring.position.set(tw[w].x, 0.1 + tw[w].h * K, 0.55); ring.scale.setScalar(1 + 0.04 * Math.sin(t * 4)); W.at(tw[w].x, 0.2 + tw[w].h * K + 0.12, 0.55);
      tw.forEach((q, gi) => q.m.color.setHex(COL[gi]).lerp(new THREE.Color(0xd9d3c4), on && gi !== w ? 0.45 : 0));
      const u = (t * 0.45) % 1; G[0].page.rotation.z = lerp(0.1, Math.PI - 0.1, sm(0.55, 0.95, u)); G[0].P.userData.part.head.rotation.y = 0.18 * Math.sin(t * 1.3); const c = (t * 0.32) % 1, li = Math.min(4, Math.floor(c * 5)), lf = c * 5 - li; G[1].lines.forEach((l, i) => { l.scale.x = i < li ? 1 : i === li ? Math.max(0.01, lf) : 0.01; }); G[1].pen.position.set(-0.22 + 0.44 * lf, 0.03, -0.18 + li * 0.085); G[1].P.userData.part.armL.rotation.z = 0.12 + 0.1 * lf; G[1].bub.forEach((o, i) => o.scale.setScalar(0.85 + 0.15 * Math.sin(t * 2.2 - i * 0.7)));
    };
  },
});
