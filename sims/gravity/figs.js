// 重力：解説の3D図解（①公転は「落ち続けながら回る」 ②地球のまわりを回る速さ＝ニュートンの大砲）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { sunBall, earth } from '../../assets/three/kit3d.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
// 夜空の星
function stars(s, n = 260, R = 60) {
  const p = new Float32Array(n * 3), c = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const u = Math.random() * 2 - 1, a = Math.random() * 6.283, r = Math.sqrt(1 - u * u), b = 0.35 + Math.random() * 0.6; p.set([R * r * Math.cos(a), R * u, R * r * Math.sin(a)], i * 3); c.set([b, b, b * 1.08], i * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); s.scene.add(new THREE.Points(g, new THREE.PointsMaterial({ size: 2.2, sizeAttenuation: false, vertexColors: true })));
}
// 2点をつなぐ細い棒（線は細くて見えにくいので棒で描く）
function rod(s, color, r = 0.03, opacity = 1) {
  const m = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 1, 8), new THREE.MeshBasicMaterial({ color, transparent: opacity < 1, opacity })), a = new THREE.Vector3(), b = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0); s.scene.add(m);
  m.set = (p, q) => { a.set(...p); b.set(...q).sub(a); const L = b.length(); m.visible = L > 1e-3; if (!m.visible) return; m.position.copy(a).addScaledVector(b, 0.5); m.scale.set(1, L, 1); m.quaternion.setFromUnitVectors(up, b.normalize()); }; m.visible = false; return m;
}

// ① 引く力だけ・横の速さだけ・両方
figure('fig3d-1', {
  bg: 0x0b1024, size: 7, hemi: 1.1, shadows: false, swing: 0.05, cam: { tgt: [0, 0, 0.85], dist: 10.8, th: 0.1, ph: 0.86 }, auto: 7,
  steps: [
    { b: '引く力がない', note: 'もし太陽が引っぱらなかったら、星は横向きの速さのまま、まっすぐ遠くへ飛んでいきます。', sec: 6 },
    { b: '横へ動かない', note: 'もし横向きの速さがなかったら、星はまっすぐ太陽へ落ちてしまいます。', sec: 6 },
    { b: '両方ある', note: 'まっすぐ進もうとしながら、いつも太陽のほうへ落ちています。だから、ぶつからずに回り続けます。これが公転です。', sec: 14 },
  ],
  build(s) {
    stars(s); const sun = sunBall({ r: 0.72 }); s.scene.add(sun); const lt = new THREE.PointLight(0xffe0a0, 60, 30); s.scene.add(lt);
    const R = 3, W = 0.62, V = R * W, SEG = 0.72, NS = Math.floor(6.283 / SEG);
    const pl = add(s, new THREE.SphereGeometry(0.27, 32, 22), mat(0x4a9be0, { roughness: 0.5 })), gh = add(s, new THREE.SphereGeometry(0.27, 24, 18), mat(0xffffff, { transparent: true, opacity: 0.28, depthWrite: false }));
    const orb = new THREE.Mesh(new THREE.TorusGeometry(R, 0.018, 8, 160), new THREE.MeshBasicMaterial({ color: 0x6fb4f0, transparent: true, opacity: 0.55 })); orb.rotation.x = Math.PI / 2; s.scene.add(orb);
    const av = arrow(0xffd24a, 0.055), ag = arrow(0xff5a48, 0.055); s.scene.add(av, ag);
    const path = rod(s, 0x6fb4f0, 0.025, 0.8), tan = Array.from({ length: NS + 1 }, () => rod(s, 0xffffff, 0.016, 0.55)), fall = Array.from({ length: NS + 1 }, () => rod(s, 0xff5a48, 0.034));
    const boom = new THREE.Mesh(new THREE.SphereGeometry(1, 24, 18), new THREE.MeshBasicMaterial({ color: 0xffc46a, transparent: true, opacity: 0, depthWrite: false })); s.scene.add(boom);
    s.label('太陽', [0, 0.75, 0]); const lv = s.label('横向きの速さ', [0, 0, 0], { dk: true }), lg = s.label('太陽が引く力', [0, 0, 0], { dk: true }), lf = s.label('落ちた分', [0, 0, 0], { acc: true, pri: 3 }), ls = s.label('まっすぐなら ここ', [0, 0, 0]);
    const P = a => [R * Math.sin(a), 0, R * Math.cos(a)], T = (a, d) => [R * Math.sin(a) + d * Math.cos(a), 0, R * Math.cos(a) - d * Math.sin(a)];   // 円の上の点・そこから横（接線）へ d 進んだ点
    return t => {
      const k = s.step, u = s.st; pl.visible = true; gh.visible = false; orb.visible = k === 2; boom.material.opacity = 0; lf.show = ls.show = false; tan.forEach(m => m.visible = false); fall.forEach(m => m.visible = false); path.visible = false;
      let x = 0, z = R, vx = 1, vz = 0, gv = 1, gg = 1;
      if (k === 0) { const q = Math.max(0, u % 4.2 - 0.6); x = -1.2 + Math.min(4.3, V * q); gg = 0; path.set([-1.2, 0, R], [x, 0, R]); }
      else if (k === 1) { const q = Math.max(0, u % 5 - 0.9), g = W * W * R; z = R; let v = 0, h = 0.02; for (let a = 0; a < q && z > 0.6; a += h) { v += g * (R / z) ** 2 * h; z -= v * h; } gv = 0; path.set([0, 0, R], [0, 0, Math.max(z, 0.7)]); if (z <= 0.72) { pl.visible = false; const e = cl((q - 1.35) / 0.7); boom.scale.setScalar(0.75 + e * 0.6); boom.material.opacity = 0.7 * (1 - e); gg = 0; } }
      else {
        const a = u * W % 6.283, i = Math.floor(a / SEG), a0 = i * SEG, d = (a - a0) * R; [x, , z] = P(a); vx = Math.cos(a); vz = -Math.sin(a);
        for (let j = 0; j <= Math.min(i, NS); j++) { const A = j * SEG, D = j < i ? SEG * R : d, B = j < i ? A + SEG : a; tan[j].set(P(A), T(A, D)); fall[j].set(T(A, D), P(B)); tan[j].material.opacity = j < i ? 0.3 : 0.75; }
        const g = T(a0, d); gh.visible = true; gh.position.set(...g); lf.show = i > 0; if (i > 0) { const b = T(0, SEG * R); lf.at(b[0] * 1.2, 0, b[2] * 1.24); } if (d > 0.7) { ls.show = true; ls.at(g[0] * 1.06, 0.32, g[2] * 1.06); }
      }
      pl.position.set(x, 0, z); pl.rotation.y = t; const r = Math.hypot(x, z) || 1, L = 1.25;
      av.visible = gv > 0 && pl.visible; ag.visible = gg > 0 && pl.visible && r > 1.75; if (av.visible) av.set([x + vx * 0.3, 0.02, z + vz * 0.3], [x + vx * (0.3 + L), 0.02, z + vz * (0.3 + L)]); if (ag.visible) ag.set([x * (1 - 0.3 / r), 0.02, z * (1 - 0.3 / r)], [x * (1 - 1.2 / r), 0.02, z * (1 - 1.2 / r)]);
      lv.show = av.visible && k < 2; lg.show = ag.visible && k < 2; lv.at(x + 0.5, 0.35, z - 0.2); lg.at(x + 0.95, 0.05, z - 0.62);
    };
  },
});

// ② 地球の上から横に打ち出す（速さで道の形が変わる）。軌道は万有引力で計算
figure('fig3d-2', {
  bg: 0x0a1226, size: 9, hemi: 1.0, sunI: 2.8, shadows: false, swing: 0.06, cam: { tgt: [0, 0.35, 0], dist: 9.6, th: 0.2, ph: 0.12 }, auto: 9,
  steps: [
    { b: '秒速5km', note: '秒速5km。少し飛んで、すぐ地面に落ちます。', cam: { tgt: [0.35, 0.95, 0], dist: 8.2, th: 0.2, ph: 0.14 }, sec: 6 },
    { b: '秒速7.9km', note: '秒速約7.9km。落ちた分だけ、丸い地面も下がっていきます。だから、いつまでも地面にぶつかりません。', cam: { tgt: [0, 0.1, 0], dist: 10.2, th: 0.2, ph: 0.14 }, sec: 11 },
    { b: '秒速9km', note: '秒速9km。遠くまで行ってから、また戻ってきます。細長い円（楕円）の道になります。', cam: { tgt: [0, -1.1, 0], dist: 14.4, th: 0.2, ph: 0.14 }, sec: 14 },
    { b: '秒速11.2km', note: '秒速約11.2kmになると、地球の引く力をふり切って、もう戻ってきません。', cam: { tgt: [3.0, -1.0, 0], dist: 16.5, th: 0.16, ph: 0.14 }, sec: 9 },
  ],
  build(s) {
    stars(s, 300, 70); const RE = 2, R0 = 2.24, e = earth({ r: RE }); e.rotation.set(0.35, -2.2, 0); s.scene.add(e);
    const air = new THREE.Mesh(new THREE.SphereGeometry(RE * 1.035, 48, 32), new THREE.MeshBasicMaterial({ color: 0x7fc4ff, transparent: true, opacity: 0.13, depthWrite: false })); s.scene.add(air);
    const mt = add(s, new THREE.ConeGeometry(0.34, 0.42, 7), mat(0x8a7a62, { flatShading: true }), [-0.1, RE + 0.06, 0]); add(s, new THREE.ConeGeometry(0.12, 0.15, 7), mat(0xffffff, { flatShading: true }), [-0.1, RE + 0.2, 0]);
    const gun = add(s, new THREE.CylinderGeometry(0.075, 0.095, 0.42, 16), mat(0xc9d2da, { metalness: 0.4, roughness: 0.4 }), [-0.08, R0 + 0.02, 0]); gun.rotation.z = -Math.PI / 2;
    const VC = 2.3, GM = VC * VC * R0, H = 1 / 120, KM = [5, 7.9, 9, 7.9 * Math.SQRT2], paths = KM.map(km => {   // 0.1秒ごとの位置を先に計算しておく
      let x = 0, y = R0, vx = VC * km / 7.9, vy = 0, hit = 0; const p = [[x, y]]; for (let i = 0; i < 120 * 26; i++) { let r = Math.hypot(x, y), g = -GM / (r * r * r); vx += g * x * H / 2; vy += g * y * H / 2; x += vx * H; y += vy * H; r = Math.hypot(x, y); g = -GM / (r * r * r); vx += g * x * H / 2; vy += g * y * H / 2; if (i % 12 === 11) p.push([x, y]); if (r < RE) { hit = 1; p.push([x, y]); break; } if (r > 22) break; if (i > 200 && x >= 0 && p[p.length - 2][0] < 0 && y > 0) break; } return { p, hit };
    });
    const N = 270, SZ = [1, 1.1, 1.75, 1.9], im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.036, 8, 6), new THREE.MeshBasicMaterial({ color: 0xffd86a }), N), M = new THREE.Matrix4(); im.frustumCulled = false; s.scene.add(im);
    const ball = add(s, new THREE.SphereGeometry(0.13, 24, 18), mat(0xff7a4a, { emissive: 0x7a2a10 })), ag = arrow(0xff5a48, 0.055); s.scene.add(ag);
    const spl = new THREE.Mesh(new THREE.RingGeometry(0.12, 0.2, 32), new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false })); s.scene.add(spl);
    s.label('地球', [0, -0.35, RE], { dk: true }); const l0 = s.label('ここから横へ', [-1.15, R0 + 0.35, 0]), l1 = s.label('', [0, 0, 0], { acc: true });
    return () => {
      const k = s.step, { p, hit } = paths[k], len = (p.length - 1) / 10, hold = hit ? 1.8 : 0.8, u = Math.max(0, s.st - 0.7), q = hit ? Math.min(len, u % (len + hold)) : k === 3 ? Math.min(len, u % (len + hold)) : Math.min(u, 60) % len, i = Math.min(p.length - 1, Math.floor(q * 10)), f = q * 10 - i, a = p[i], b = p[Math.min(p.length - 1, i + 1)], x = a[0] + (b[0] - a[0]) * f, y = a[1] + (b[1] - a[1]) * f, r = Math.hypot(x, y);
      ball.position.set(x, y, 0); ball.scale.setScalar(k > 1 ? 1.5 : 1.1); const full = !hit && k < 3 && u > len; const n = Math.min(N, full ? p.length : i + 1); for (let j = 0; j < n; j++) { M.makeScale(SZ[k], SZ[k], SZ[k]); M.setPosition(p[j][0], p[j][1], 0); im.setMatrixAt(j, M); } im.count = n; im.instanceMatrix.needsUpdate = true;
      const down = hit && q >= len; spl.visible = down; if (down) { const e = cl((u % (len + hold) - len) / 0.8); spl.position.set(x * 1.01, y * 1.01, 0.02); spl.scale.setScalar(1 + e * 3); spl.material.opacity = 1 - e; }
      ag.visible = !down && r < 9; if (ag.visible) ag.set([x * (1 - 0.17 / r), y * (1 - 0.17 / r), 0.05], [x * (1 - 0.95 / r), y * (1 - 0.95 / r), 0.05]);
      l1.set(['落ちた', '回り続ける', '戻ってくる', '戻ってこない'][k]); l1.show = k === 0 ? down : k === 3 ? u > 1.6 && r < 9 : u > 2.2; l1.at(x * (k === 0 ? 1.22 : 1.16), y * (k === 0 ? 1.1 : 1.16) + 0.1, 0); l0.show = k < 2;
    };
  },
});
