// 酵素の失活：解説の3D図解。1枚目＝活性部位のくぼみに形の合う基質だけがはまる／2枚目＝熱で折りたたみがほどけると活性部位がなくなる（アミノ酸59個＝ページのモデルと同じ数）
import { THREE, figure, mat } from '../../assets/three/fig3d.js';
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0);
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _d = V(), _c = V(), _s = V(), _k = new THREE.Color();

// ---- 1枚目：くぼみに形の合う基質だけがはまる ----
figure('fig3d-1', {
  bg: 0xe9eef8, fov: 30, size: 6, hemi: 1.5, sunI: 2.6, swing: 0.16, phMin: -0.1,
  cam: { tgt: [0.7, 0, 0], dist: 10, th: 0.3, ph: 0.2 }, auto: 6,
  steps: [
    { b: '近づく', note: '青いのが酵素。右のくぼみが活性部位です。オレンジの基質が近づいてきます。', cam: { tgt: [0.7, 0, 0], dist: 10.2, th: 0.34, ph: 0.2 }, sec: 5 },
    { b: 'はまる', note: '基質の形はくぼみの形とぴったり合うので、すき間なくはまります。', cam: { tgt: [0.6, 0, 0], dist: 8.8, th: 0.16, ph: 0.16 }, sec: 5 },
    { b: '変わる', note: '基質は酵素のはたらきで生成物（緑）に変わり、くぼみからはなれます。酵素の形は変わりません。', cam: { tgt: [0.8, 0, 0], dist: 10, th: 0.24, ph: 0.18 }, sec: 6 },
    { b: 'ちがう形', note: '形の合わない物質は、くぼみにはまりません。だから反応も起こりません。', cam: { tgt: [1.3, 0, 0], dist: 10.8, th: 0.24, ph: 0.18 }, sec: 6 },
  ],
  build(s) {
    const D = 1.1, bev = { depth: D, bevelEnabled: true, bevelThickness: 0.2, bevelSize: 0.16, bevelOffset: -0.16, bevelSegments: 5, curveSegments: 20 };
    const solid = (pts, color, o = {}) => { const g = new THREE.ExtrudeGeometry(Array.isArray(pts) ? new THREE.Shape(pts.map(p => new THREE.Vector2(...p))) : pts, { ...bev, ...o }); g.translate(0, 0, -D / 2); const m = new THREE.Mesh(g, mat(color, { roughness: 0.38 })); m.castShadow = m.receiveShadow = true; return m; };
    // 酵素：でこぼこの丸い形に、基質の形のくぼみ
    const E = new THREE.Shape(), a0 = 0.44, a1 = Math.PI * 2 - 0.5, P = []; for (let i = 0; i <= 46; i++) { const a = lerp(a0, a1, i / 46), r = 2.12 + 0.13 * Math.sin(3 * a + 0.6) + 0.08 * Math.sin(5 * a + 1); P.push(new THREE.Vector2(r * Math.cos(a) - 0.2, r * Math.sin(a))); }
    E.moveTo(P[0].x, P[0].y); E.splineThru(P.slice(1)); for (const p of [[1.55, -0.92], [0.8, -0.44], [1.24, -0.03], [0.62, -0.03], [0.62, 0.8]]) E.lineTo(...p); E.closePath();
    const enz = solid(E, 0x5b8fd6); s.scene.add(enz);
    // 奥の半分：立体の厚みを出すうしろの丸み
    const back = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 34), mat(0x4a7cc4, { roughness: 0.5 })); back.scale.set(2.0, 2.0, 1.15); back.position.set(-0.3, 0, -0.95); back.receiveShadow = true; s.scene.add(back);
    // 活性部位の2つのアミノ酸（黒いふちの丸）
    for (const [x, y] of [[0.42, 0.38], [0.62, -0.5]]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.15, 20, 14), mat(0xffffff, { roughness: 0.3 })); b.position.set(x, y, D / 2 + 0.18); s.scene.add(b); const r = new THREE.Mesh(new THREE.TorusGeometry(0.17, 0.035, 10, 30), mat(0x1d2733)); r.position.copy(b.position); s.scene.add(r); }
    const S0 = V(1.45, 0, 0), sub = new THREE.Group(); s.scene.add(sub); const A = solid([[0.55, 0.02], [0.55, 0.74], [-0.76, 0.74], [-0.76, 0.02]], 0xf2922c), B = solid([[0.55, -0.0], [-0.17, -0.0], [-0.58, -0.42], [0.14, -0.86], [0.55, -0.86]], 0xf2922c); sub.add(A, B);
    const wr = solid((() => { const h = new THREE.Shape(); h.absarc(0, 0, 0.98, 0, Math.PI * 2); return h; })(), 0x9a8fa8); s.scene.add(wr);
    const L0 = s.label('酵素', [-1.5, 2.15, 0.6]), L1 = s.label('活性部位', [0.6, 1.55, 0.8], { acc: true }), L2 = s.label('基質', [0, 0, 0]), L3 = s.label('生成物', [0, 0, 0]), L4 = s.label('形の合わない物質', [0, 0, 0]), L5 = s.label('はまらない', [0, 0, 0], { acc: true });
    const org = new THREE.Color(0xf2922c), grn = new THREE.Color(0x3fae62);
    return (t, dt) => {
      const k = s.step, st = s.st, bob = 0.05 * Math.sin(t * 1.4); let d = 0, split = 0, g = 0, rot = 0; enz.position.y = back.position.y = 0;
      if (k === 0) { const a = sm(0, 4.2, st); d = lerp(3.4, 1.35, a); rot = (1 - a) * 0.9 + 0.12 * Math.sin(t); } else if (k === 1) { const a = sm(0.2, 1.8, st); d = lerp(1.35, 0, a); rot = 0.12 * Math.sin(t) * (1 - a); } else if (k === 2) { g = sm(0.3, 1.2, st); split = sm(1.3, 4.2, st); }
      sub.visible = k < 3; sub.position.set(S0.x + d, S0.y + (d > 0 ? bob * Math.min(1, d) : 0), 0); sub.rotation.set(rot * 0.7, rot * 0.5, rot); A.material.color.copy(org).lerp(grn, g); B.material.color.copy(A.material.color);
      A.position.set(split * 2.0, split * 0.85, split * 0.3); A.rotation.set(0, split * 0.5, split * 0.5); B.position.set(split * 1.7, -split * 0.95, split * 0.2); B.rotation.set(0, split * 0.3, -split * 0.5);
      const hit = k === 2 ? 0 : 0; wr.visible = k === 3; if (k === 3) { const u = st % 4.2, a = u < 1.5 ? 1 - sm(0, 1.5, u) : u < 2.6 ? 0.12 * Math.abs(Math.sin((u - 1.5) * 5.6)) * (1 - (u - 1.5) * 0.4) : sm(2.6, 4.2, u); wr.position.set(3.02 + a * 2.0, 0.05 + a * 0.5 + bob, 0); wr.rotation.z = a * 0.8; }
      L2.show = k < 2; L2.at(sub.position.x + 0.2, sub.position.y - 1.35, 0.5); L3.show = k === 2 && split > 0.4; L3.at(S0.x + split * 1.9 + 0.2, -0.1, 0.6); L4.show = k === 3; L4.at(wr.position.x + 0.1, wr.position.y - 1.55, 0.5); L5.show = k === 3 && st % 4.2 > 1.4 && st % 4.2 < 3; L5.at(2.6, 1.4, 0.6); L1.show = k !== 3;
    };
  },
});

// ---- 2枚目：熱で折りたたみがほどける ----
figure('fig3d-2', {
  bg: 0xf4efe6, fov: 30, size: 7, shadows: false, hemi: 1.7, sunI: 2.4, swing: 0.2, phMin: -0.1,
  cam: { tgt: [0.1, 0.1, 0], dist: 9.6, th: 0.25, ph: 0.15 }, auto: 8,
  steps: [
    { b: '37℃', note: '1本の鎖が決まった形に折りたたまれ、はなれた番号のアミノ酸（黒いふちの丸）が集まって活性部位をつくります。基質がはまり、反応が進みます。', cam: { tgt: [0.2, 0.3, 0], dist: 10, th: 0.3, ph: 0.15 }, sec: 9 },
    { b: '5℃', note: '分子の動きがおそく、反応もおそくなります。でも形はそのままなので、温度を上げればまたはたらきます。', cam: { tgt: [0.2, 0.3, 0], dist: 10, th: 0.3, ph: 0.15 }, sec: 9 },
    { b: '70℃', note: '激しい熱運動で水素結合などが切れ、折りたたみがほどけます。活性部位の2つもはなれ、基質がはまる所がなくなります。鎖は切れていません。', cam: { tgt: [0, 0, 0], dist: 11.6, th: 0.1, ph: 0.15 }, sec: 9 },
    { b: 'もどす', note: '37℃にもどしても、多くの場合、もとの形にはもどりません。はたらきを失ったままです（失活）。', cam: { tgt: [0, 0, 0], dist: 11.6, th: -0.1, ph: 0.15 }, sec: 8 },
  ],
  build(s) {
    const N = 59, F = [], U = [], key = []; // 折りたたまれた形：らせん(0〜13)→シート3本→らせん(45〜58)
    const hel = (cx, cz, y0, y1, n, ph) => { for (let i = 0; i < n; i++) { const y = lerp(y0, y1, i / (n - 1)), a = y / 0.27 * (100 * Math.PI / 180) + ph; key.push(V(cx + 0.46 * Math.sin(a), y, cz + 0.46 * Math.cos(a))); } }, seg = (a, b, n, zz) => { for (let i = 0; i < n; i++) { const p = V(...a).lerp(V(...b), n > 1 ? i / (n - 1) : 0); if (zz) p.z += (i % 2 ? 0.13 : -0.13); key.push(p); } };
    hel(-1.55, -0.15, -1.75, 1.75, 14, 0); seg([-1.3, 2.05, 0.1], [-0.75, 1.95, 0.15], 3); seg([-0.5, 1.5, 0.05], [-0.62, -1.5, -0.05], 7, 1); seg([-0.42, -1.9, 0], [-0.1, -1.9, 0.05], 2); seg([0.06, -1.5, -0.02], [0, 1.45, 0.08], 7, 1); seg([0.22, 1.72, 0.12], [0.5, 1.35, 0.12], 2); seg([0.6, 0.75, 0.05], [0.66, -1.5, -0.02], 7, 1); seg([0.85, -1.9, 0], [1.55, -2.1, 0.1], 3); hel(1.75, 0.05, -1.75, 1.6, 14, 2.4);
    for (const p of key) F.push(p); for (let i = 0; i < N; i++) { const u = i / (N - 1); U.push(V(lerp(-3.9, 3.9, u) + 0.75 * Math.sin(i * 0.52), 1.25 * Math.sin(i * 0.29 + 0.6) + 0.45 * Math.sin(i * 0.83), 1.0 * Math.cos(i * 0.37))); }
    const col = i => i < 14 || i > 44 ? 0xc77bb5 : (i >= 17 && i < 24) || (i >= 26 && i < 33) || (i >= 35 && i < 42) ? 0x3aa79b : 0xb3bac2, SP = V(0.98, 1.55, 0.2), near = (a, b) => { let q = a; for (let i = a; i <= b; i++) if (F[i].distanceTo(SP) < F[q].distanceTo(SP)) q = i; return q; }, SITE = [near(29, 34), near(48, 58)];
    const ball = new THREE.InstancedMesh(new THREE.SphereGeometry(0.19, 18, 13), mat(0xffffff, { roughness: 0.35 }), N), rod = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.085, 0.085, 1, 10), mat(0xffffff, { roughness: 0.4 }), N - 1); for (const m of [ball, rod]) { m.frustumCulled = false; s.scene.add(m); } for (let i = 0; i < N; i++) { ball.setColorAt(i, _k.set(SITE.includes(i) ? 0xffffff : col(i))); if (i < N - 1) rod.setColorAt(i, _k.set(col(i)).multiplyScalar(0.85)); }
    const ring = SITE.map(i => { const m = new THREE.Mesh(new THREE.SphereGeometry(0.25, 20, 14), new THREE.MeshBasicMaterial({ color: 0x1d2733, side: THREE.BackSide })); s.scene.add(m); return [i, m]; });
    // 水素結合（らせんの中と、シートのとなりどうし）
    const HB = []; for (let i = 0; i < 10; i++) { HB.push([i, i + 4]); HB.push([45 + i, 49 + i]); } for (let i = 0; i < 7; i++) { HB.push([17 + i, 32 - i]); HB.push([26 + i, 41 - i]); }
    const hb = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.03, 0.03, 1, 6), new THREE.MeshBasicMaterial({ color: 0x14b8a6 }), HB.length); hb.frustumCulled = false; s.scene.add(hb);
    const skin = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 28), mat(0x8fb0dc, { transparent: true, opacity: 0.16, depthWrite: false })); skin.scale.set(2.75, 2.55, 1.35); skin.position.set(0.1, 0, 0); skin.renderOrder = 4; s.scene.add(skin);
    const sa = new THREE.Mesh(new THREE.SphereGeometry(0.33, 24, 18), mat(0xf2922c, { roughness: 0.35 })), sb = new THREE.Mesh(new THREE.SphereGeometry(0.27, 24, 18), mat(0xf2922c, { roughness: 0.35 })); s.scene.add(sa, sb); const lost = [0, 1, 2].map(i => { const g = new THREE.Group(); const a = sa.clone(), b = sb.clone(); a.position.set(-0.2, 0.05, 0); b.position.set(0.26, -0.06, 0); a.material = b.material = mat(0xf2922c, { roughness: 0.35 }); g.add(a, b); s.scene.add(g); return g; });
    const L0 = s.label('活性部位', [0, 0, 0], { acc: true }), L1 = s.label('基質', [0, 0, 0]), L2 = s.label('生成物', [0, 0, 0]), L3 = s.label('はまる所がない', [0, 0, 0], { acc: true }), L4 = s.label('水素結合', [-2.45, -0.2, 0.4]), L5 = s.label('', [0, 3.05, 0]);
    const cur = F.map(p => p.clone()), a = V(), org = new THREE.Color(0xf2922c), grn = new THREE.Color(0x3fae62); let un = 0, amp = 0.03, wob = 0;
    return (t, dt) => {
      const k = s.step, st = s.st, tgt = k === 2 ? sm(0.6, 4.2, st) : k === 3 ? 1 : 0; un += (tgt - un) * Math.min(1, dt * (k < 2 ? 4 : 6)); amp += (([0.035, 0.008, 0.11, 0.045][k]) - amp) * Math.min(1, dt * 3); wob += dt * [7, 2, 13, 7][k];
      for (let i = 0; i < N; i++) { const q = clamp(un * 1.7 - Math.abs(i - 29) / 29 * 0.0 - ((i * 7) % 10) * 0.07), e = q * q * (3 - 2 * q); cur[i].lerpVectors(F[i], U[i], e); cur[i].x += amp * Math.sin(wob + i * 1.3) + 0.12 * e * Math.sin(t * 0.8 + i * 0.3); cur[i].y += amp * Math.cos(wob * 1.1 + i * 1.7) + 0.14 * e * Math.sin(t * 0.7 + i * 0.22); cur[i].z += amp * Math.sin(wob * 0.9 + i * 2.1); _m.makeTranslation(cur[i].x, cur[i].y, cur[i].z); ball.setMatrixAt(i, _m); }
      const stick = (m, i, p, q, w) => { _d.subVectors(q, p); const l = _d.length(); _c.addVectors(p, q).multiplyScalar(0.5); _q.setFromUnitVectors(UP, _d.divideScalar(Math.max(l, 1e-5))); _m.compose(_c, _q, _s.set(w, l, w)); m.setMatrixAt(i, _m); };
      for (let i = 0; i < N - 1; i++) stick(rod, i, cur[i], cur[i + 1], 1); HB.forEach((h, i) => { const l = cur[h[0]].distanceTo(cur[h[1]]), l0 = F[h[0]].distanceTo(F[h[1]]); stick(hb, i, cur[h[0]], cur[h[1]], Math.max(0.0001, (1 - sm(0.12, 0.45, l - l0)) * (1 - sm(0.25, 0.7, un)))); }); ball.instanceMatrix.needsUpdate = rod.instanceMatrix.needsUpdate = hb.instanceMatrix.needsUpdate = true;
      ring.forEach(([i, m]) => m.position.copy(cur[i])); skin.material.opacity = 0.16 * (1 - sm(0, 0.35, un)); skin.visible = skin.material.opacity > 0.005;
      const T = k === 1 ? 8.5 : 3.2, u = (st % T) / T, on = k < 2; sa.visible = sb.visible = on; if (on) { const inn = sm(0, 0.36, u), g = sm(0.44, 0.54, u), out = sm(0.58, 1, u); a.set(2.3, 0.75, 1.5).multiplyScalar(1 - inn).add(SP); a.y += 0.05 * Math.sin(t * 2) * (1 - inn); sa.position.set(a.x - 0.2 - out * 0.3, a.y + 0.05 + out * 0.85, a.z + out * 1.6); sb.position.set(a.x + 0.26 + out * 1.9, a.y - 0.06 + out * 0.35, a.z + out * 1.3); sa.material.color.copy(org).lerp(grn, g); sb.material.color.copy(sa.material.color); const z = 1 - sm(0.93, 1, u); sa.scale.setScalar(Math.max(0.01, z)); sb.scale.setScalar(Math.max(0.01, z)); L1.show = u < 0.42; L1.at(a.x + 0.5, a.y + 0.45, a.z); L2.show = u > 0.62 && u < 0.95; L2.at(sb.position.x, sb.position.y + 0.35, sb.position.z); } else { L1.show = un > 0.8; L2.show = false; }
      lost.forEach((g, i) => { g.visible = un > 0.5; g.position.set(-1.6 + i * 2.1 + 0.5 * Math.sin(t * 0.6 + i * 2), 2.05 - (i % 2) * 0.35 + 0.25 * Math.cos(t * 0.8 + i), 0.9); g.rotation.set(0, t * 0.5, t * 0.4 + i); g.scale.setScalar(sm(0.5, 0.9, un)); }); if (!on) L1.at(lost[2].position.x, lost[2].position.y + 0.5, 0.9);
      L0.show = un < 0.2; L0.at(SP.x - 1.25, SP.y + 0.75, 0.5); L3.show = un > 0.85; L3.at(cur[SITE[0]].x, cur[SITE[0]].y - 0.95, cur[SITE[0]].z); L4.show = un < 0.1 && k < 2; L5.show = false;
    };
  },
});
