// 色当てゲーム：解説の3D図解。1枚目＝色相・彩度・明度を向きにもつ色の立体（ページと同じ HSV）／2枚目＝CIELAB の立体の中で、2つの色の距離が色差
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const hsv = (h, s, v) => { const f = n => { const k = (n + h / 60) % 6; return v - v * s * Math.max(0, Math.min(k, 4 - k, 1)); }; return [f(5), f(3), f(1)]; };   // sRGB 0〜1
const C = new THREE.Color(), lin = c => C.setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace);
const flat = o => new THREE.MeshBasicMaterial({ toneMapped: false, ...o });
// 格子の面：f(u,v) → [位置, 色(sRGB)]
const sheet = (nu, nv, f) => { const P = [], K = [], I = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const [p, c] = f(i / nu, j / nv); P.push(...p); lin(c); K.push(C.r, C.g, C.b); if (i < nu && j < nv) { const a = j * (nu + 1) + i, b = a + nu + 1; I.push(a, b, a + 1, a + 1, b, b + 1); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 3)); g.setIndex(I); return g; };

// ---- 1枚目：色の立体（1切れ切りとって、中も見せる） ----
figure('fig3d-1', {
  bg: 0x2b3038, size: 5, fov: 30, hemi: 1.6, sunI: 1.8, swing: 0.12, phMin: 0,
  cam: { tgt: [0.45, 1.12, 0], dist: 9.2, th: 0, ph: 0.5 }, auto: 7,
  steps: [
    { b: '色の立体', note: '色を、3つの向きをもつ立体にならべました。1切れ切りとって、中も見えるようにしています。どの色も、この中の1つの場所です。' },
    { b: '色相', note: '色相（色み）は、ぐるっと回る向き。赤→黄→緑→青→むらさきと変わって、また赤にもどります。' },
    { b: '彩度', note: '彩度（あざやかさ）は、まん中から外への向き。まん中は灰色で、外へ行くほどあざやかです。' },
    { b: '明度', note: '明度（明るさ）は、上下の向き。いちばん下は黒で、上へ行くほど明るくなります。' },
  ],
  build(s) {
    const R = 1.75, H = 2.3, H0 = 0, H1 = 285, A = h => (h + 37.5) * PI / 180 + 0.16, X0 = -0.75;   // 285〜360°を切りとる（切り口は 0°の赤 と 285°のむらさき）
    const at = (h, q, v) => [X0 + R * q * Math.sin(A(h)), H * v, R * q * Math.cos(A(h))], G = new THREE.Group(); s.scene.add(G); const m = flat({ vertexColors: true, side: THREE.DoubleSide });
    const put = g => { const o = new THREE.Mesh(g, m); G.add(o); return o; };
    put(sheet(96, 12, (u, v) => [at(H1 * u, v, 1), hsv(H1 * u, v, 1)])); put(sheet(96, 24, (u, v) => [at(H1 * u, 1, v), hsv(H1 * u, 1, v)])); put(sheet(16, 24, (u, v) => [at(0, u, v), hsv(0, u, v)])); put(sheet(16, 24, (u, v) => [at(H1, u, v), hsv(H1, u, v)]));
    const base = add(s, new THREE.CylinderGeometry(R + 0.35, R + 0.45, 0.16, 80), 0x424953, [X0, -0.1, 0]); base.castShadow = false;
    // 向きの矢印
    const am = flat({ color: 0xffffff }), arrow = new THREE.Group(); s.scene.add(arrow);
    const arcPts = []; for (let i = 0; i <= 60; i++) { const h = -52 + 250 * i / 60; arcPts.push(new THREE.Vector3(X0 + (R + 0.2) * Math.sin(A(h)), H + 0.03, (R + 0.2) * Math.cos(A(h)))); }
    const cone = (p, d) => { const o = new THREE.Mesh(new THREE.ConeGeometry(0.13, 0.32, 20), am); o.position.set(...p); o.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(...d).normalize()); return o; }, rod = (a, b) => new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(new THREE.Vector3(...a), new THREE.Vector3(...b)), 1, 0.035, 10), am);
    const ar = [new THREE.Group(), new THREE.Group(), new THREE.Group()]; ar.forEach(g => arrow.add(g)); const e = arcPts[60], e1 = arcPts[57]; ar[0].add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(arcPts), 90, 0.035, 10), am), cone(e.toArray(), e.clone().sub(e1).toArray()));
    const off = (p, k = 0.1) => [p[0] - k * Math.cos(A(0)) * 1, p[1], p[2] + k * Math.sin(A(0)) + 0.02], a0 = off(at(0, 0.04, 0.72)), a1 = off(at(0, 1.02, 0.72)), b0 = off(at(0, 0.8, 0.02)), b1 = off(at(0, 0.8, 1.0)), dv = (a, b) => b.map((x, i) => x - a[i]);
    ar[1].add(rod(a0, a1), cone(a1, dv(a0, a1))); ar[2].add(rod(b0, b1), cone(b1, dv(b0, b1)));
    // 動く印と、その色の大きな玉
    const mk = new THREE.Group(); s.scene.add(mk); const mkm = flat(), top = { depthTest: false, transparent: true }, mkf = flat(top), rim = new THREE.Mesh(new THREE.SphereGeometry(0.2, 26, 18), flat({ color: 0xffffff, ...top })), ball = new THREE.Mesh(new THREE.SphereGeometry(0.165, 26, 18), mkf); rim.renderOrder = 5; ball.renderOrder = 6; mk.add(rim, ball);
    const PX = s.mobile ? 2.55 : 2.75, big = new THREE.Mesh(new THREE.SphereGeometry(0.74, 44, 32), mkm), pr = new THREE.Mesh(new THREE.SphereGeometry(0.79, 44, 32), flat({ color: 0xffffff, side: THREE.BackSide })); big.position.set(PX, 1.12, 0.3); pr.position.copy(big.position); s.scene.add(big, pr);
    const ped = add(s, new THREE.CylinderGeometry(0.5, 0.62, 0.28, 40), 0x424953, [PX, 0.05, 0.3]); ped.castShadow = false;
    const T0 = s.label('印の色', [PX, 1.98, 0.3], { acc: true }), T1 = s.label('', [PX, -0.42, 0.6]), D0 = s.label('まん中＝灰色', a0), D1 = s.label('外＝あざやか', [a1[0] - 0.1, a1[1] - 0.75, a1[2]]), D2 = s.label('上＝明るい', [b1[0], b1[1] + 0.25, b1[2]]), D3 = s.label('下＝黒', [b0[0], b0[1] - 0.42, b0[2]]), D4 = s.label('ぐるっと回る', [X0 - 0.2, H + 0.45, -R]);
    const cur = [0, 1, 1];
    return (t, dt) => {
      const k = s.step, q = 0.5 - 0.5 * Math.cos(s.st * 1.25), w = k === 0 ? [0, 0.52 + 0.38 * Math.cos(t * 0.9), 0.56 + 0.34 * Math.sin(t * 0.9)] : k === 1 ? [(s.st * 62) % 360, 1, 1] : k === 2 ? [0, q, 0.72] : [0, 0.8, q];
      const e = Math.min(1, dt * 7); let d = w[0] - cur[0]; if (d < -180) d += 360; if (d > 180) d -= 360; cur[0] = (cur[0] + d * e + 360) % 360; cur[1] += (w[1] - cur[1]) * e; cur[2] += (w[2] - cur[2]) * e;
      const p = at(cur[0], cur[1], cur[2]); if (k !== 1) { const o = off(p, 0.2); mk.position.set(...o); } else mk.position.set(p[0], p[1] + 0.12, p[2]);
      const a = hsv(cur[0], cur[1], cur[2]); mkm.color.setRGB(a[0], a[1], a[2], THREE.SRGBColorSpace); mkf.color.copy(mkm.color); ar.forEach((g, i) => { g.visible = k === i + 1; });
      T1.show = k > 0; T1.set(k === 1 ? '色相 ' + Math.round(cur[0]) + '°' : k === 2 ? '彩度 ' + Math.round(cur[1] * 100) + '%' : '明度 ' + Math.round(cur[2] * 100) + '%'); 
      D0.show = D1.show = k === 2; D2.show = D3.show = k === 3; D4.show = k === 1;
    };
  },
});

// ---- 2枚目：CIELAB の立体と、2つの色の距離 ----
const L2 = (r, g, b) => { const f = x => x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4; r = f(r); g = f(g); b = f(b); const X = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.9505, Y = 0.2126 * r + 0.7152 * g + 0.0722 * b, Z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.089, h = t => t > (6 / 29) ** 3 ? Math.cbrt(t) : t / (3 * (6 / 29) ** 2) + 4 / 29; return [116 * h(Y) - 16, 500 * (h(X) - h(Y)), 200 * (h(Y) - h(Z))]; };
const inv = (L, a, b) => { const y = (L + 16) / 116, h = t => t > 6 / 29 ? t ** 3 : 3 * (6 / 29) ** 2 * (t - 4 / 29), X = 0.9505 * h(y + a / 500), Y = h(y), Z = 1.089 * h(y - b / 200), g = x => { x = clamp(x); return x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055; }; return [g(3.2406 * X - 1.5372 * Y - 0.4986 * Z), g(-0.9689 * X + 1.8758 * Y + 0.0415 * Z), g(0.0557 * X - 0.204 * Y + 1.057 * Z)]; };
figure('fig3d-2', {
  bg: 0xeceae5, size: 5, fov: 30, hemi: 1.7, sunI: 1.8, swing: 0.2, phMin: 0,
  cam: { tgt: [0.12, 1.35, 0], dist: 9.2, th: 0.35, ph: 0.3 }, auto: 7,
  steps: [
    { b: 'はなれた色', note: '色差 ΔE*ab が 40。2つの玉は立体の中で遠くはなれていて、ちがう色だとすぐに分かります。' },
    { b: '近い色', note: '色差 ΔE*ab が 10。玉が近づくと、色も似てきます。くらべれば、まだちがいに気づけます。' },
    { b: 'ぎりぎり', note: '色差 ΔE*ab が 約2.3。玉はほとんど同じ場所。ちょうど気づけるかどうか、のめやすです。' },
  ],
  build(s) {
    const K = 1 / 37, X0 = -1.8, pos = l => [X0 + l[1] * K, l[0] * K, -l[2] * K], G = new THREE.Group(); s.scene.add(G);   // 上＝L*、右＝a*（赤）、奥＝b*（黄）
    const m = flat({ vertexColors: true, transparent: true, opacity: 0.3, side: THREE.DoubleSide, depthWrite: false }), face = [(u, v) => [0, u, v], (u, v) => [1, u, v], (u, v) => [u, 0, v], (u, v) => [u, 1, v], (u, v) => [u, v, 0], (u, v) => [u, v, 1]];
    for (const f of face) G.add(new THREE.Mesh(sheet(16, 16, (u, v) => { const c = f(u, v); return [pos(L2(...c)), c]; }), m));
    const pts = []; for (const f of face) for (let i = 0; i <= 8; i++) for (let j = 0; j <= 8; j++) pts.push(f(i / 8, j / 8)); const im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.036, 8, 6), flat(), pts.length), M4 = new THREE.Matrix4(); pts.forEach((c, i) => { M4.makeTranslation(...pos(L2(...c))); im.setMatrixAt(i, M4); im.setColorAt(i, lin(c)); }); im.frustumCulled = false; G.add(im);
    const ax = (a, b) => { const o = new THREE.Mesh(new THREE.TubeGeometry(new THREE.LineCurve3(new THREE.Vector3(...pos(a)), new THREE.Vector3(...pos(b))), 1, 0.013, 8), flat({ color: 0x5a646e })); G.add(o); }; ax([0, 0, 0], [104, 0, 0]); ax([50, -92, 0], [50, 104, 0]); ax([50, 0, -112], [50, 0, 100]);
    const bm = [flat(), flat()], rm = flat({ color: 0x1d2733, side: THREE.BackSide }), ball = bm.map(q => { const g = new THREE.Group(); g.add(new THREE.Mesh(new THREE.SphereGeometry(0.125, 26, 18), q), new THREE.Mesh(new THREE.SphereGeometry(0.15, 26, 18), rm)); s.scene.add(g); return g; });
    ball.forEach(g => g.children.forEach((c, i) => { c.renderOrder = i ? 5 : 6; c.material.depthTest = false; c.material.transparent = true; }));
    const ln = new THREE.Mesh(new THREE.CylinderGeometry(0.03, 0.03, 1, 10), flat({ color: 0x1d2733, depthTest: false, transparent: true })); ln.renderOrder = 4; s.scene.add(ln);
    // 2色を並べた板（同じ色を大きく見せる）
    const PX = s.mobile ? 2.5 : 2.75, pan = new THREE.Group(); pan.position.set(PX, 1.35, 0.6); pan.rotation.y = 0.35; s.scene.add(pan); const fr = add(s, rbox(2.02, 1.62, 0.14, 0.08), 0xffffff, [0, 0, -0.09], pan); fr.castShadow = false; bm.forEach((q, i) => { const o = new THREE.Mesh(new THREE.PlaneGeometry(0.9, 1.4), q.clone()); o.position.set(i ? 0.45 : -0.45, 0, 0.02); q.userData.b = o.material; o.material.depthTest = true; pan.add(o); });
    const DE = [40, 10, 2.3], base = [63, 10, -24], n = Math.hypot(0.12, 0.85, 0.5), dir = [0.12 / n, 0.85 / n, 0.5 / n], P = new THREE.Vector3(), Q = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
    s.label('明るい', pos([106, 0, 0])); s.label('暗い', pos([-9, 0, 0])); s.label('赤', pos([50, 104, 0])); s.label('緑', pos([50, -96, 0])); s.label('黄', pos([50, 0, 104])); s.label('青', pos([44, 0, -112])); const D = s.label('', [PX, 2.42, 0.6], { acc: true, pri: 3 }), E = s.label('', [PX, 0.2, 0.6], { pri: 2 });
    let d = 40;
    return (t, dt) => {
      const k = s.step; d += (DE[k] - d) * Math.min(1, dt * 3.2); if (Math.abs(d - DE[k]) < 0.03) d = DE[k];
      const l = [-1, 1].map(z => base.map((x, i) => x + dir[i] * d * z / 2)); l.forEach((q, i) => { const c = inv(...q); bm[i].color.setRGB(c[0], c[1], c[2], THREE.SRGBColorSpace); bm[i].userData.b.color.copy(bm[i].color); ball[i].position.set(...pos(q)); });
      P.copy(ball[0].position); Q.copy(ball[1].position); ln.position.copy(P).add(Q).multiplyScalar(0.5); ln.scale.y = Math.max(0.001, P.distanceTo(Q)); ln.quaternion.setFromUnitVectors(up, Q.sub(P).normalize()); D.set('色差 ' + (d < 9.95 ? d.toFixed(1) : Math.round(d))); E.set(k === 0 ? 'ちがう色' : k === 1 ? '似ている色' : 'ほとんど同じ');
    };
  },
});
