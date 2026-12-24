// ニュートンのゆりかご：解説の3D図解。同じ重さの玉の衝突では、速さがそっくり入れかわる → 勢いが玉から玉へ受けわたされる
// 「ゆっくり」は、玉と玉の間にごくわずかなすき間がある（1組ずつ順番にぶつかる）と考えたモデル。すき間は大きくえがく
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const R = 0.3, L = 2.3, TY = 3.0, HOT = new THREE.Color(0xff8a1f), OFF = new THREE.Color(0x000000);
const WIDE = { tgt: [0, 1.5, 0], dist: 7.0, th: 0.3, ph: 0.12 }, NEAR = { tgt: [0.08, 1.05, 0], dist: 6.5, th: 0.06, ph: 0.1 };
figure('fig3d-1', {
  bg: 0x1b2740, size: 4, fov: 32, hemi: 1.5, sunI: 2.4, swing: 0.1, phMin: -0.1, cam: WIDE, auto: 9,
  steps: [
    { b: 'ふつうの速さ', note: '左の1こを持ち上げてはなすと、右の1こだけが、ほぼ同じ高さまで上がります。間の3こは、止まったままに見えます。', cam: WIDE },
    { b: 'ゆっくり 1こ', note: '同じ重さの玉がぶつかると、当てた玉は止まり、当てられた玉が同じ速さで動きだします。勢いはとなりへ受けわたされ、わたす相手がいない右はしの玉が飛び出します。', cam: NEAR, sec: 11 },
    { b: 'ゆっくり 2こ', note: '2こ当てると、受けわたしが2回つづけて起こります。1回目の勢いで右はしの玉が、2回目の勢いでそのとなりの玉が飛び出すので、2こ上がります。', cam: NEAR, sec: 11 },
  ],
  build(s) {
    const S = s.scene, fr = mat(0xc9d2d8, { roughness: 0.25, metalness: 0.55 }), base = add(s, rbox(4.4, 0.2, 2.1, 0.08), 0x7a4e32, [0, -0.02, 0]); base.castShadow = false; const fl = new THREE.Mesh(new THREE.CircleGeometry(9, 60).rotateX(-PI / 2), mat(0x26355a)); fl.position.y = -0.13; fl.receiveShadow = true; S.add(fl);
    // わく：角のまるい管
    for (const z of [-0.8, 0.8]) { const c = new THREE.CatmullRomCurve3([[-1.95, 0.05], [-1.95, 1.5], [-1.95, 2.8], [-1.75, 3.0], [0, 3.0], [1.75, 3.0], [1.95, 2.8], [1.95, 1.5], [1.95, 0.05]].map(p => new THREE.Vector3(p[0], p[1], z)), false, 'catmullrom', 0.15), m = add(s, new THREE.TubeGeometry(c, 120, 0.045, 12), fr); m.receiveShadow = false; }
    const balls = Array.from({ length: 5 }, (_, i) => { const m = mat(0xdfe6ea, { roughness: 0.16, metalness: 0.5, emissive: 0x000000 }), b = add(s, new THREE.SphereGeometry(R, 44, 32), m), st = [-1, 1].map(() => { const w = new THREE.Mesh(new THREE.CylinderGeometry(0.0085, 0.0085, 1, 6), new THREE.MeshBasicMaterial({ color: 0xd5dde6 })); S.add(w); return w; }), hk = add(s, new THREE.CylinderGeometry(0.05, 0.05, 0.08, 14), fr); return { b, m, st, hk }; });
    const ar = arrow(0xff8a1f, 0.05), ar2 = arrow(0xff8a1f, 0.05); S.add(ar, ar2); ar.mat.emissive = new THREE.Color(0x8a3d00);
    const up = new THREE.Vector3(0, 1, 0), d = new THREE.Vector3(), A = new THREE.Vector3(), B = new THREE.Vector3();
    // 玉iを、つり下げ位置 px・ふれ角 a に置く
    const place = (i, px, a) => { const o = balls[i], x = px + L * Math.sin(a), y = TY - L * Math.cos(a); o.b.position.set(x, y, 0); o.hk.position.set(px + (L - R - 0.03) * Math.sin(a), TY - (L - R - 0.03) * Math.cos(a), 0); o.hk.rotation.z = a; o.st.forEach((w, j) => { A.set(px, TY, j ? 0.8 : -0.8); B.copy(o.hk.position); d.subVectors(B, A); const n = d.length(); w.position.copy(A).addScaledVector(d, 0.5); w.scale.y = n; w.quaternion.setFromUnitVectors(up, d.normalize()); }); };
    const L0 = s.label('勢い', [0, 0, 0], { acc: true }), L1 = s.label('間の玉は止まったまま', [0, -0.12, 0.95]), L2 = s.label('当てた玉は止まる', [0, 0, 0]), L3 = s.label('飛び出す', [0, 0, 0], { acc: true }), hot = [0, 0, 0, 0, 0];
    const G = 0.2, V = 0.62, AM = 0.62, w = 2.35;   // すき間・勢いの速さ・ふれはば
    return (t, dt) => {
      const k = s.step, on = [0, 0, 0, 0, 0]; let ax = null, ax2 = null; L1.show = k === 0; L2.show = L3.show = false;
      if (k === 0) { const c = Math.cos(w * s.st), a = -AM * c; for (let i = 0; i < 5; i++) { const q = i === 0 ? Math.min(0, a) : i === 4 ? Math.max(0, a) : 0; place(i, (i - 2) * 2 * R, q); } }
      else {
        // 大きさのない玉の列におきかえると、動く玉は「通りぬける」のと同じ。並べ直すと、だれが動いているかが分かる
        const T = s.st % 10.6, n = k, X0 = -(2.5 * G) - 0.85, f = [], fade = 1; for (let i = 0; i < 5; i++) { if (i < n) f.push({ x: X0 - (n - 1 - i) * G + V * Math.max(0, T - 0.7) , mv: 1 }); else f.push({ x: (i - (4 + n) / 2) * G, mv: 0 }); }
        const last = f.filter(q => !q.mv).reduce((m, q) => Math.max(m, q.x), -9); f.sort((p, q) => p.x - q.x); let out = 0;
        f.forEach((q, i) => { const px = (i - 2) * 2 * R + (q.mv ? clamp(q.x, -9, 9) : q.x); let x = px, a = 0; const free = q.mv && q.x > last + 0.001, inn = q.mv && q.x < -(5 - n) / 2 * G; if (q.mv) { on[i] = T > 0.7 ? 1 : 0.55; if (free) { const over = q.x - last; const sw = Math.min(0.85, over); x = (i - 2) * 2 * R + last; a = sw / L * 1.05; out++; if (over > 0.12) { L3.show = true; L3.at(x + L * Math.sin(a), TY - L * Math.cos(a) + R + 0.16, 0); } } else if (inn) { const s0 = (-(5 - n) / 2 * G) - q.x; x = (i - 2) * 2 * R - (5 - n) / 2 * G; a = -Math.min(1.3, s0) / L * 1.05; } } place(i, x, a); if (q.mv && !(free && q.x - last > 0.8)) { if (ax === null) ax = i; else ax2 = i; } });
        if (!out && T > 2.8 && k === 1) { L2.show = true; const p = balls[0].b.position; L2.at(p.x - 0.1, p.y - R - 0.32, 0.2); } if (out >= n) { L2.show = true; L2.set(k === 1 ? '当てた玉は止まる' : '当てた2こは止まる'); const p = balls[k - 1].b.position; L2.at(p.x - 0.15, p.y - R - 0.32, 0.2); } else L2.set('当てた玉は止まる');
        if (ax2 !== null) { const z = ax; ax = ax2; ax2 = z; }
      }
      balls.forEach((o, i) => { hot[i] += (on[i] - hot[i]) * Math.min(1, dt * 14); o.m.emissive.copy(OFF).lerp(HOT, 0.62 * hot[i]); o.m.color.setHex(0xdfe6ea).lerp(HOT, 0.55 * hot[i]); });
      [[ar, ax], [ar2, ax2]].forEach(([a, i]) => { a.visible = i !== null; if (i === null) return; const p = balls[i].b.position; a.set([p.x - 0.28, p.y + R + 0.2, 0.1], [p.x + 0.42, p.y + R + 0.2, 0.1]); }); L0.show = k > 0 && ax !== null && !L3.show; if (ax !== null) { const p = balls[ax].b.position; L0.at(p.x + 0.05, p.y + R + 0.36, 0.1); }
    };
  },
});
