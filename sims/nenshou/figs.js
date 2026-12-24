// ものの燃え方と空気：解説の3D図解（集気びんの中の空気の入れかわり）。酸素の割合はページのシミュレーターの値
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
const TAU = Math.PI * 2, cl = x => Math.max(0, Math.min(1, x)), io = x => { x = cl(x); return x * x * (3 - 2 * x); }, OUT = 4.6;     // OUT＝ふたをしたびんで火が消えるまで（早送り）
const BM = (color, o = 1) => new THREE.MeshBasicMaterial({ color, transparent: o < 1, opacity: o, depthWrite: o === 1, toneMapped: false });
figure('fig3d-1', {
  bg: 0xe4ebef, fov: 32, size: 6, swing: 0.12, phMin: 0, cam: { tgt: [0, 1.95, 0], dist: 9.6, th: 0.2, ph: 0.14 }, auto: 9,
  steps: [
    { b: 'ふたをする', note: '空気が入れかわりません。酸素がへっていき、21%が約17%になった所で火が消えます。酸素はまだ残っています。' },
    { b: 'ふたをしない', note: 'あたためられた空気が真ん中から出ていき、新しい空気が口のふちから入ります。火は燃え続けます。' },
    { b: '下にすき間も', note: '新しい空気が下のすき間から入り、上から出ていきます。空気がよく入れかわるので、よく燃え続けます。' },
  ],
  build(s) {
    ground(s, { r: 4.6, color: 0xd2dce1, edge: 0xb5c3ca }); add(s, new THREE.CylinderGeometry(1.75, 1.8, 0.14, 64), 0xcdb182, [0, 0.07, 0]);
    // ねん土の輪（すき間のときは左右を外す）
    const clay = Array.from({ length: 32 }, (_, i) => { const a = (i + 0.5) / 32 * TAU, m = add(s, new THREE.BoxGeometry(0.34, 0.3, 0.26), mat(0xa9805a, { roughness: 0.95 }), [Math.cos(a) * 1.18, 0.28, Math.sin(a) * 1.18]); m.rotation.y = -a; m.userData.gap = Math.abs(Math.cos(a)) > 0.93; return m; });
    // 集気びん（底なし）
    const pr = [[1.18, 0.42], [1.18, 2.35], [1.1, 2.62], [0.86, 2.82], [0.66, 2.95], [0.62, 3.1], [0.62, 3.4], [0.7, 3.46]].map(q => new THREE.Vector2(...q)), jar = new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(pr).getPoints(40), 64), mat(0xffffff, { transparent: true, opacity: 0.2, roughness: 0.05, side: THREE.DoubleSide, depthWrite: false })); jar.renderOrder = 5; s.scene.add(jar);
    for (const [r, y, o] of [[1.18, 0.44, 0.7], [0.7, 3.46, 0.9]]) { const m = new THREE.Mesh(new THREE.TorusGeometry(r, 0.022, 8, 72), BM(0x86a2b0, o)); m.rotation.x = Math.PI / 2; m.position.y = y; s.scene.add(m); }
    const lid = add(s, new THREE.CylinderGeometry(0.86, 0.86, 0.09, 48), mat(0x9fc3d2, { roughness: 0.2, transparent: true, opacity: 0.85 }), [0, 3.52, 0]);
    // ろうそくと炎
    add(s, new THREE.CylinderGeometry(0.2, 0.21, 1.0, 32), 0xfaf3e0, [0, 0.64, 0]); add(s, new THREE.CylinderGeometry(0.018, 0.018, 0.14, 8), 0x33302c, [0, 1.2, 0]);
    const fl = new THREE.Group(); fl.position.y = 1.2; s.scene.add(fl); for (const [r, c, h, z] of [[0.15, 0xf98a1c, 1.9, 0], [0.09, 0xffe36b, 1.6, 0.1]]) { const pts = []; for (let i = 0; i <= 16; i++) { const u = i / 16; pts.push(new THREE.Vector2(r * Math.sin(Math.PI * Math.pow(u, 0.62)) * (1 - 0.25 * u) + 0.0001, r * 2 * h * u)); } const m = new THREE.Mesh(new THREE.LatheGeometry(pts, 24), BM(c)); m.position.z = z; fl.add(m); }
    const lamp = new THREE.PointLight(0xffa94d, 6, 6); lamp.position.set(0, 1.6, 0.3); s.scene.add(lamp);
    const smoke = Array.from({ length: 9 }, () => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 9), new THREE.MeshBasicMaterial({ color: 0x8d979d, transparent: true, opacity: 0, depthWrite: false })); s.scene.add(m); return m; });
    // 空気の粒の道（①びんの中を回る ②ふちから入って真ん中から出る ③下のすき間から入って上から出る）
    const N = s.mobile ? 120 : 150, V = (r, a, y) => new THREE.Vector3(Math.cos(a) * r, y, Math.sin(a) * r), R = Math.random, C = [0, 1, 2].map(k => Array.from({ length: N }, (_, i) => {
      const a = R() * TAU, j = R(), rr = 0.06 + 0.16 * R(); let p, ld = false;
      if (k === 0) { const t = 2.55 - 0.5 * j, w = 0.92 - 0.2 * R(); p = [V(rr + 0.24, a, 0.75), V(rr, a, 1.5), V(rr * 1.4, a, t), V(w * 0.7, a, t + 0.12), V(w, a, t - 0.35), V(w, a, 1.2), V(w * 0.8, a, 0.6 + 0.2 * j)]; ld = true; }
      else if (k === 1) p = [V(1.25, a, 4.25 + 0.4 * j), V(0.52, a, 3.5), V(0.55, a, 3.05), V(0.95, a, 2.5), V(0.92, a, 1.5), V(0.45, a, 1.0), V(rr, a, 1.45), V(rr, a, 2.5), V(rr, a, 3.4), V(rr * 1.8, a, 4.7)];
      else { const sd = i % 2 ? 0 : Math.PI, b = sd + (R() - 0.5) * 0.36; p = [V(2.7, b, 0.55 + 0.5 * j), V(1.7, b, 0.33), V(1.1, b, 0.29), V(0.62, b, 0.55 + 0.25 * j), V(0.34, b, 1.15), V(rr, a, 1.7), V(rr, a, 2.6), V(rr, a, 3.4), V(rr * 1.8, a, 4.7)]; }
      return { c: new THREE.CatmullRomCurve3(p, ld), o: (i + R()) / N, m: 0.85 + R() * 0.3 };
    })), hot = [0.12, 0.55, 0.46];                                                                    // hot＝炎であたためられる所（道の何割目か）
    const im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.055, 12, 9), mat(0xffffff, { roughness: 0.5 }), N), M = new THREE.Matrix4(), v = new THREE.Vector3(), c = new THREE.Color(), blue = new THREE.Color(0x3f97d6), red = new THREE.Color(0xe06045), gray = new THREE.Color(0x98a0a6); im.frustumCulled = false; for (let i = 0; i < N; i++) im.setColorAt(i, blue); s.scene.add(im);
    const BL = 0x23698a, RD = 0xc4432e, up = arrow(RD, 0.055), i1 = [-1, 1].map(() => arrow(BL, 0.05)); s.scene.add(up, ...i1);
    const LO = s.label('', [2.1, 2.05, 0], { acc: true, pri: 4 }), LL = s.label('ふた', [1.15, 3.42, 0]), LU = s.label('あたたかい空気が出る', [0, 4.5, 0], { pri: 2 }), LI = s.label('新しい空気が入る', [0, 0, 0], { pri: 3 }), LF = s.label('火が消えた', [-2.0, 1.3, 0], { dk: true, pri: 3 }); let u = 0, st0 = -1, fk = 1;
    return (t, dt) => {
      const k = s.step, gone = k === 0 ? cl(s.st / OUT) : 0, dead = k === 0 && s.st > OUT; if (st0 !== k) { st0 = k; u = 0; fk = 1; }
      const spd = [dead ? 0.018 : 0.1 * (1 - 0.6 * gone), 0.085, 0.13][k]; u += dt * spd; const want = k === 0 ? (dead ? 0 : 1.05 - 0.6 * gone * gone) : k === 1 ? 0.85 : 1.15; fk += (want - fk) * Math.min(1, dt * (dead ? 9 : 5));
      fl.visible = fk > 0.04; fl.scale.set(fk * (1 + 0.05 * Math.sin(t * 13)), fk * (1 + 0.09 * Math.sin(t * 9)), fk); lamp.intensity = 6 * fk;
      lid.visible = LL.show = k === 0; clay.forEach(m => { m.visible = !(k === 2 && m.userData.gap); });
      C[k].forEach((q, i) => { const w = (u * q.m + q.o) % 1; q.c.getPoint(w, v); const f = k ? Math.min(1, Math.min(w, 1 - w) * 12) : 1; M.makeScale(f, f, f); M.setPosition(v.x, v.y, v.z); im.setMatrixAt(i, M); if (k) c.copy(blue).lerp(red, io((w - hot[k]) / 0.08)); else { const used = gone > (i * 0.618 % 1) * 0.98 + 0.02; c.copy(used ? (w > 0.08 && w < 0.4 && !dead ? red : gray) : blue); } im.setColorAt(i, c); });
      im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true;
      LO.set(k === 0 ? '酸素 ' + (dead ? '約17.1%' : '約' + (21 - 3.9 * gone).toFixed(0) + '%') : k === 1 ? '酸素 約19.3%' : '酸素 約20.4%'); LF.show = dead;
      smoke.forEach((m, i) => { const w = (s.st - OUT) / 2.4 - i * 0.07; m.visible = dead && w > 0 && w < 1; if (m.visible) { m.position.set(0.09 * Math.sin(w * 9 + i), 1.35 + w * 1.25, 0.05); m.scale.setScalar(0.7 + w * 1.6); m.material.opacity = 0.42 * (1 - w); } });
      up.visible = LU.show = k > 0; const g = 0.06 * Math.sin(t * 3); up.set([0, 3.62 + g, 0], [0, 4.26 + g, 0]); i1.forEach((q, j) => { const d = j ? 1 : -1; q.visible = k > 0; if (k === 1) q.set([d * 1.35, 4.2 - g, 0.1], [d * 0.62, 3.52 - g, 0.1]); else q.set([d * (2.75 - g), 0.42, 0.1], [d * (1.75 - g), 0.31, 0.1]); }); LI.show = k > 0; if (k === 1) LI.at(-1.75, 4.15, 0.1); else LI.at(-2.1, 0.62, 0.1);
    };
  },
});
