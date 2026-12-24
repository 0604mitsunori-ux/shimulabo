// 進化シミュレーター：解説の3D図解。1枚目＝変わるのは1ぴきの体でなく、世代ごとの群れ／2枚目＝木の色が変わると、残るガの色も変わる（オオシモフリエダシャク）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };

// ---- 1枚目：ばらつき → えらばれる → 子 → くり返す ----
const RAMP = [0x2f7fd0, 0x35b0a8, 0xf4c63d, 0xf08a2c, 0xdf3f2a].map(c => new THREE.Color(c));
const finCol = f => { const k = clamp((f - 0.4) / 1.3) * 3.999, i = Math.floor(k); return RAMP[i].clone().lerp(RAMP[i + 1], k - i); };
const G = {}; const geo = () => { if (G.b) return G; G.b = new THREE.SphereGeometry(0.2, 22, 16); G.e = new THREE.SphereGeometry(0.036, 10, 8); G.w = new THREE.SphereGeometry(0.058, 12, 9);
  const s = new THREE.Shape(); s.moveTo(0, 0.035); s.quadraticCurveTo(0.45, 0.06, 1, 0.24); s.quadraticCurveTo(0.8, 0, 1, -0.24); s.quadraticCurveTo(0.45, -0.06, 0, -0.035); s.closePath(); G.t = new THREE.ExtrudeGeometry(s, { depth: 0.035, bevelEnabled: true, bevelSize: 0.01, bevelThickness: 0.01, bevelSegments: 2, curveSegments: 10 }); G.t.translate(0, 0, -0.017);
  return G; };
const fish = f => { const q = geo(), g = new THREE.Group(), c = finCol(f), m = mat(c, { roughness: 0.45 }), put = (ge, ma, p, sc, r) => { const o = new THREE.Mesh(ge, ma); o.position.set(...p); if (sc) o.scale.set(...sc); if (r) o.rotation.set(...r); o.castShadow = true; g.add(o); return o; };
  put(q.b, m, [0, 0, 0], [1.15, 0.92, 0.8]); const L = 0.44 * f; g.userData.tail = put(q.t, m, [0.16, 0, 0], [L, 0.4 + 0.62 * f, 1]); g.userData.f1 = put(q.t, m, [-0.02, -0.07, 0.13], [L * 0.62, 0.42, 1], [0.9, 0, -0.55]);
  for (const z of [-1, 1]) { put(q.w, mat(0xffffff), [-0.15, 0.06, z * 0.1]); put(q.e, mat(0x1d2733), [-0.19, 0.065, z * 0.125]); } g.userData.L = L; return g; };
const P1 = [0.9, 0.5, 1.3, 0.72, 0.4, 1.45, 0.75, 1.1, 0.55, 0.95], ALIVE = [2, 5, 7, 8, 9];   // おそい子ほど食べられやすい（0.55 は運よく残り、0.9 は運わるく食べられた子）
const DEL = [0.09, -0.08, 0.1, -0.07, 0.12, -0.08, 0.08, -0.04, 0.12, -0.07], P2 = DEL.map((d, i) => P1[ALIVE[i >> 1]] + d), P3 = [1.62, 1.45, 1.7, 1.55, 1.38, 1.66, 1.5, 1.74, 1.42, 1.6], N = 10, NX = 5;
figure('fig3d-1', {
  bg: 0xd9ecf2, size: 5, fov: 30, hemi: 1.7, sunI: 2.0, swing: 0.1, phMin: 0,
  cam: { tgt: [0.2, 0.25, 1.9], dist: 8.1, th: 0.12, ph: 0.4 }, auto: 7,
  steps: [
    { b: '①ちがい', note: '同じなかまでも、ひれの長さが少しずつちがいます。長い子ほど、速く泳げます。', cam: { tgt: [0.2, 0.25, 1.9], dist: 8.1, ph: 0.4 } },
    { b: '②残る', note: '天敵が来ると、おそい子ほど食べられやすい。速い子が多めに残ります。運よく残る、おそい子もいます。', cam: { tgt: [0.2, 0.25, 1.9], dist: 8.1, ph: 0.4 } },
    { b: '③子ども', note: '残った子が、自分によく似た子を産みます。親の体は、産む前もあとも変わっていません。', cam: { tgt: [0.1, 0.72, 0.9], dist: 9.4, ph: 0.36 } },
    { b: '④その後', note: 'これを何世代もくり返すと、ひれの長い子ばかりに。変わったのは1ぴきの体ではなく、群れです。', cam: { tgt: [0.1, 1.12, 0], dist: 10.6, ph: 0.32 } },
  ],
  build(s) {
    const X = i => (i % NX - 2) * 1.27 - 0.12, tray = [[0, 1.9, 0xb9dbe6], [1.12, 0, 0xa7d0de], [2.24, -1.9, 0x95c5d6]];
    const TR = tray.map(([y, z, c]) => { const o = add(s, rbox(6.9, 0.24 + y, 1.8, 0.1), c, [0, (y + 0.24) / 2 - 0.24, z]); o.castShadow = false; return o; }); const fl = add(s, new THREE.CylinderGeometry(7, 7, 0.1, 60), 0xc9e0e8, [0, -0.3, 0]); fl.castShadow = false;
    const mkRow = (P, k) => P.map((f, i) => { const g = fish(f), [y, z] = tray[k]; g.userData.home = new THREE.Vector3(X(i), y + 0.34, z + (i < NX ? -0.42 : 0.44)); g.position.copy(g.userData.home); s.scene.add(g); return g; }), A = [mkRow(P1, 0), mkRow(P2, 1), mkRow(P3, 2)];
    // 天敵（大きな魚）
    const pr = new THREE.Group(), pm = mat(0x46525f, { roughness: 0.5 }), pb = new THREE.Mesh(new THREE.SphereGeometry(0.5, 28, 20), pm); pb.scale.set(1.5, 0.78, 0.7); pr.add(pb); const pt = new THREE.Mesh(geo().t, pm); pt.scale.set(0.8, 1.9, 2); pt.position.set(-0.6, 0, 0); pt.rotation.y = PI; pr.add(pt); const pf = new THREE.Mesh(new THREE.ConeGeometry(0.2, 0.5, 4), pm); pf.position.set(-0.05, 0.5, 0); pf.rotation.z = 0.5; pf.scale.z = 0.3; pr.add(pf); for (const z of [-1, 1]) { const w = new THREE.Mesh(geo().w, mat(0xffffff)); w.scale.setScalar(1.5); w.position.set(0.48, 0.14, z * 0.23); const e = new THREE.Mesh(geo().e, mat(0x1d2733)); e.scale.setScalar(1.5); e.position.set(0.54, 0.14, z * 0.27); pr.add(w, e); } pr.traverse(o => { o.castShadow = true; }); s.scene.add(pr);
    const L0 = s.label('はじめの群れ', [-2.4, -0.55, 2.9]), L1 = s.label('子の世代', [-2.6, 0.5, 0.95]), L2 = s.label('何世代もあと', [-2.35, 1.62, -0.95], { acc: true }), La = s.label('ひれが短い＝おそい', [0, 0, 0]), Lb = s.label('ひれが長い＝速い', [0, 0, 0]), Lp = s.label('天敵', [0, 0, 0], { dk: true });
    La.at(X(4) - 0.35, 0.72, 1.46); Lb.at(X(0) + 0.45, -0.42, 2.9); const w = P1.map((_, i) => ALIVE.includes(i) ? 1 : 0), app = [0, 0, 0]; let gone = 0;
    return (t, dt) => {
      const k = s.step, q = s.st; gone = k === 0 ? Math.max(0, gone - dt * 3) : k === 1 ? Math.max(gone, clamp((q - 0.5) / 1.6)) : 1; app[1] = clamp(app[1] + (k >= 2 ? dt / 1.3 : -dt * 3)); app[2] = clamp(app[2] + (k >= 3 ? dt / 1.6 : -dt * 3));
      const px = lerp(-5, 5.6, clamp((q - 0.2) / 2.3)); pr.visible = k === 1 && px < 5.5; pr.position.set(px, 0.55, 1.95 + Math.sin(t * 3) * 0.1); pr.rotation.z = Math.sin(t * 5) * 0.05; Lp.show = pr.visible; Lp.at(px, 1.12, 1.95);
      A.forEach((row, r) => row.forEach((g, i) => { const h = g.userData.home; let z = 1, x = h.x, y = h.y, zz = h.z; if (r === 0 && !w[i]) { const u = sm(0, 0.18, gone - (i % NX) / NX * 0.8); z = 1 - u; y -= u * 0.2; }
        if (r > 0) { const u = clamp(app[r] * 1.5 - (r === 1 ? (i >> 1) * 0.08 : (i % NX) * 0.08)), e = 1 - (1 - u) ** 3; z = Math.max(0.0001, e); if (r === 1) { const p = A[0][ALIVE[i >> 1]].userData.home; x = lerp(p.x, h.x, e); y = lerp(p.y, h.y, e) + Math.sin(e * PI) * 0.7; zz = lerp(p.z, h.z, e); } }
        g.visible = z > 0.01; g.scale.setScalar(Math.max(0.001, z * 1.28)); g.position.set(x, y + Math.sin(t * 2 + i * 1.7) * 0.025, zz); g.userData.tail.rotation.y = Math.sin(t * (4 + g.userData.L * 6) + i) * 0.28; }));
      TR.forEach((o, i) => { if (!i) return; const e = 1 - (1 - clamp(app[i] * 1.8)) ** 3; o.visible = e > 0.01; o.scale.y = Math.max(0.01, e); o.position.y = -0.24 + (tray[i][0] + 0.24) / 2 * e; }); L0.show = k >= 2; L1.show = app[1] > 0.6; L2.show = app[2] > 0.6; La.show = Lb.show = k === 0;
    };
  },
});

// ---- 2枚目：木の色と、残るガの色 ----
figure('fig3d-2', {
  bg: 0xdfe6df, size: 5, fov: 30, hemi: 1.6, sunI: 1.9, swing: 0.1, phMin: 0,
  cam: { tgt: [0, 1.7, 0], dist: 8.7, th: 0.05, ph: 0.06 }, auto: 7,
  steps: [
    { b: '明るい木', note: '木の幹が明るい色のとき。黒いガは目立つので、鳥に見つかりやすくなります。' },
    { b: '黒い木', note: '工場のけむりで幹が黒くなると、逆に。こんどは白っぽいガが目立ち、食べられやすくなります。' },
    { b: '世代が進む', note: '見つかりにくい黒いガが生き残り、子を残します。世代が進むと、群れのほとんどが黒いガになりました。' },
  ],
  build(s) {
    // 幹：でこぼこの樹皮
    const R = 1.75, H = 7.4, hash = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); }, tg = new THREE.CylinderGeometry(R * 0.96, R * 1.05, H, 120, 90, true), p = tg.attributes.position, col = [], shade = [], v = new THREE.Vector3();
    for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const a = Math.atan2(v.x, v.z), n = Math.abs(Math.sin(a * 13 + Math.sin(v.y * 1.7 + a * 3) * 1.1)) ** 0.6 * 0.7 + Math.sin(v.y * 5 + a * 9) * 0.12 + 0.3 * Math.sin(a * 31 + v.y * 2); const r = 1 + 0.028 * n; p.setXYZ(i, v.x * r, v.y, v.z * r); shade.push(0.72 + 0.28 * n + (hash(i, 3) - 0.5) * 0.1); col.push(1, 1, 1); }
    tg.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); tg.computeVertexNormals(); const trunk = new THREE.Mesh(tg, mat(0xffffff, { vertexColors: true, roughness: 0.95 })); trunk.position.y = 1.7; trunk.receiveShadow = true; s.scene.add(trunk);
    const light = new THREE.Color(0xe2ddcf), light2 = new THREE.Color(0xaaa896), dark = new THREE.Color(0x3a3735), dark2 = new THREE.Color(0x1d1b1a), ca = new THREE.Color(), cb = new THREE.Color(), paint = k => { const c = tg.attributes.color; for (let i = 0; i < c.count; i++) { const h = clamp(shade[i]); ca.copy(light2).lerp(light, h); cb.copy(dark2).lerp(dark, h); ca.lerp(cb, k); c.setXYZ(i, ca.r, ca.g, ca.b); } c.needsUpdate = true; };
    // 遠くの木（空気の色でうすく）
    [[-5.4, -7, 0.55], [5.2, -8, 0.6], [-3.4, -12, 0.5], [3.4, -13, 0.5]].forEach(([x, z, r]) => { const o = new THREE.Mesh(new THREE.CylinderGeometry(r, r * 1.1, 16, 20), new THREE.MeshBasicMaterial({ color: z < -10 ? 0xcfd9d1 : 0xbfcbc2 })); o.position.set(x, 1, z); s.scene.add(o); });
    // ガ：三角に広げた前ばね・後ろばね・体・しょっかく（本文の種類に合わせ、白地に黒い点のある型と、黒い型）
    const tex = w => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.fillStyle = w ? '#e4e0d4' : '#2b2826'; x.fillRect(0, 0, 128, 128); let r = 5; const rn = () => (r = r * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 230; i++) { x.fillStyle = w ? 'rgba(45,42,38,' + (0.25 + rn() * 0.5) + ')' : 'rgba(80,74,70,' + (0.2 + rn() * 0.4) + ')'; x.beginPath(); x.arc(rn() * 128, rn() * 128, 0.7 + rn() * 2.1, 0, 7); x.fill(); } if (w) { x.strokeStyle = 'rgba(45,42,38,.55)'; x.lineWidth = 2; for (const y of [40, 84]) { x.beginPath(); for (let i = 0; i <= 128; i += 4) x.lineTo(i, y + Math.sin(i * 0.25) * 5); x.stroke(); } } const q = new THREE.CanvasTexture(c); q.colorSpace = THREE.SRGBColorSpace; q.wrapS = q.wrapT = THREE.RepeatWrapping; return q; };
    const wing = (a) => { const h = new THREE.Shape(); a.forEach((q, i) => i ? (q.length === 2 ? h.lineTo(...q) : h.quadraticCurveTo(...q)) : h.moveTo(...q)); h.closePath(); const g = new THREE.ShapeGeometry(h, 8); return g; }, fw = wing([[0.02, 0.2], [0.35, 0.22, 0.6, 0.02], [0.56, -0.12, 0.44, -0.2], [0.2, -0.12, 0.02, -0.06]]), bw = wing([[0.02, 0], [0.3, -0.05, 0.44, -0.2], [0.38, -0.4, 0.2, -0.44], [0.06, -0.34, 0.02, -0.16]]);
    const mw = [tex(1), tex(0)].map(q => new THREE.MeshStandardMaterial({ map: q, side: THREE.DoubleSide, roughness: 0.9 })), mb = [mat(0xcfcabb), mat(0x24211f)], moth = (d) => { const g = new THREE.Group(), i = d ? 1 : 0; for (const x of [-1, 1]) { const a = new THREE.Mesh(fw, mw[i]), b = new THREE.Mesh(bw, mw[i]); a.scale.x = b.scale.x = x; a.position.z = 0.03; b.position.z = 0.012; a.rotation.y = b.rotation.y = -x * 0.12; a.castShadow = b.castShadow = true; g.add(a, b); } const c = new THREE.Mesh(new THREE.CapsuleGeometry(0.05, 0.36, 4, 10), mb[i]); c.position.set(0, -0.02, 0.05); g.add(c); for (const x of [-1, 1]) { const an = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.004, 0.24, 6), mb[i]); an.position.set(x * 0.07, 0.29, 0.06); an.rotation.z = -x * 0.6; g.add(an); } return g; };
    const POS = [[-0.62, 3.35], [0.1, 3.55], [0.68, 3.05], [-0.3, 2.62], [0.38, 2.25], [-0.72, 1.85], [0.02, 1.45], [0.7, 1.35], [-0.42, 0.75], [0.3, 0.45], [-0.75, 0.0], [0.72, 0.1]], RZ = [0.2, -0.3, 0.4, -0.15, 0.1, 0.35, -0.4, 0.15, -0.2, 0.3, 0, -0.35];
    const SET = [[1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0], [0, 0, 0, 1, 0, 0, 0, 1, 0, 1, 0, 0], [1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1]], EAT = [[7], [2, 6, 10], []];   // 黒い型の数＝2→3→11（12ひきの中・模式）
    const slot = POS.map(([a, y], i) => { const g = new THREE.Group(), w = moth(0), d = moth(1); g.add(w, d); const r = R * 1.045; g.position.set(Math.sin(a) * r, y, Math.cos(a) * r); g.rotation.set(0, a, 0); w.rotation.z = d.rotation.z = RZ[i]; w.position.z = d.position.z = 0.03; const sc = 0.86; w.scale.setScalar(sc); d.scale.setScalar(sc); s.scene.add(g); return { g, w, d, z: [1, 0] }; });
    // 鳥（小さな鳥の模型）
    const bird = new THREE.Group(), bm = mat(0x7a5a44), bb = mat(0xe8b99a); const B = (ge, m, q, sc, r) => { const o = new THREE.Mesh(ge, m); o.position.set(...q); if (sc) o.scale.set(...sc); if (r) o.rotation.set(...r); o.castShadow = true; bird.add(o); return o; }; B(new THREE.SphereGeometry(0.3, 24, 18), bm, [0, 0, 0], [1.35, 0.95, 0.95], [0, 0, 0.35]); B(new THREE.SphereGeometry(0.24, 22, 16), bb, [-0.12, -0.08, 0.06], [1.1, 0.9, 0.95]); B(new THREE.SphereGeometry(0.2, 22, 16), bm, [-0.36, 0.26, 0]); B(new THREE.ConeGeometry(0.05, 0.2, 10), mat(0x33302d), [-0.6, 0.25, 0], null, [0, 0, PI / 2]); for (const z of [-1, 1]) B(new THREE.SphereGeometry(0.03, 8, 6), mat(0x111111), [-0.47, 0.31, z * 0.13]); B(rbox(0.6, 0.06, 0.2, 0.02), bm, [0.56, 0.16, 0], null, [0, 0, 0.35]); const wl = B(new THREE.SphereGeometry(0.3, 18, 12), mat(0x5e4433), [0.08, 0.12, 0.25], [1.2, 0.18, 0.7]), wr = B(new THREE.SphereGeometry(0.3, 18, 12), mat(0x5e4433), [0.08, 0.12, -0.25], [1.2, 0.18, 0.7]); s.scene.add(bird);
    const LB = s.label('目立つ → 食べられやすい', [0, 0, 0], { acc: true }), LG = s.label('見つかりにくい', [0, 0, 0]), LT = s.label('', [-2.35, 3.75, 0]); let k0 = -1, dk = 0, last = -1;
    s.onStep = i => { k0 = i; };
    return (t, dt) => {
      const k = s.step, q = s.st; dk += ((k ? 1 : 0) - dk) * Math.min(1, dt * 4); if (Math.abs(dk - last) > 0.004) { paint(dk); last = dk; }
      const e = EAT[k], T = 2.2, u = e.length ? q % (T * e.length + 1.6) : 99, j = Math.floor(u / T); slot.forEach((o, i) => { const want = SET[k][i], n = e.indexOf(i), eaten = n >= 0 && u > n * T + 1.1 ? 1 : 0; [o.w, o.d].forEach((m, c) => { const g = want === c && !eaten ? 1 : 0; o.z[c] += (g - o.z[c]) * Math.min(1, dt * 6); m.visible = o.z[c] > 0.02; m.scale.setScalar(0.86 * Math.max(0.001, o.z[c])); }); });
      if (j < e.length) { const f = slot[e[j]].g.position, w = u - j * T, a = w < 1.1 ? sm(0, 1.05, w) : 1 - sm(1.15, 2.1, w), sx = 3.6, X = lerp(sx, f.x + 0.62, a), Y = lerp(4.2, f.y - 0.1, a) + Math.sin(t * 16) * 0.05, Z = lerp(2.6, f.z + 0.35, a); bird.visible = true; bird.position.set(X, Y, Z); bird.rotation.y = w < 1.1 ? 0.35 : 2.8; const fl = Math.sin(t * 26) * 0.9; wl.rotation.x = -fl; wr.rotation.x = fl; } else bird.visible = false;
      const cand = [[7, 0], [2, 6, 10, 4], []][k], fi = cand.find(i => slot[i].z[k ? 0 : 1] > 0.5), f = fi ?? 0, g = [3, 7, 8][k], pf = slot[f].g.position, pg = slot[g].g.position; LB.show = fi != null; LB.at(pf.x + 0.2, pf.y - 0.62, pf.z); LG.show = true; LG.at(pg.x, pg.y - 0.62, pg.z); LT.set(k ? '黒くなった幹' : '明るい幹');
    };
  },
});
