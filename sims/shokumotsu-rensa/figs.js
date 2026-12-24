// 食物連鎖：解説の3D図解（①1つの段がへると上下の段がどう変わるか ②分解者がつなぐ物質のめぐり）
// ①の数は、このページのシミュと同じ式で「草食動物を半分に」したときの計算
import { THREE, figure, mat, add, flow } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
const PI = Math.PI, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); }, mix = (a, b, k) => a + (b - a) * k;
let seed = 5; const rnd = () => (seed = seed * 16807 % 2147483647) / 2147483647;
const bl = (s, g, r, c, p, sc) => { const m = add(s, new THREE.SphereGeometry(r, 14, 10), c, p, g); if (sc) m.scale.set(...sc); return m; };
function rabbit(s) { const g = new THREE.Group(), W = 0xf3eee4; bl(s, g, 0.13, W, [0, 0.13, 0], [0.85, 0.85, 1.2]); bl(s, g, 0.095, W, [0, 0.25, 0.13]); for (const k of [-1, 1]) { const e = add(s, new THREE.CapsuleGeometry(0.026, 0.13, 3, 8), 0xe9d9cc, [k * 0.045, 0.39, 0.1], g); e.rotation.set(-0.2, 0, -k * 0.15); bl(s, g, 0.015, 0x2a2320, [k * 0.06, 0.265, 0.2]); } bl(s, g, 0.045, 0xffffff, [0, 0.14, -0.16]); return g; }
function fox(s) { const g = new THREE.Group(), O = 0xdd7a2f; bl(s, g, 0.14, O, [0, 0.25, 0], [0.8, 0.85, 1.7]); bl(s, g, 0.12, O, [0, 0.38, 0.26], [1, 0.9, 1]); const n = add(s, new THREE.ConeGeometry(0.06, 0.16, 10), 0xfaf3e8, [0, 0.35, 0.4], g); n.rotation.x = PI / 2; bl(s, g, 0.02, 0x2a2320, [0, 0.355, 0.48]); for (const k of [-1, 1]) { add(s, new THREE.ConeGeometry(0.045, 0.12, 8), O, [k * 0.07, 0.51, 0.23], g); for (const z of [-0.14, 0.15]) add(s, new THREE.CylinderGeometry(0.026, 0.022, 0.2, 8), 0x4a3324, [k * 0.07, 0.1, z], g); } const t = add(s, new THREE.CapsuleGeometry(0.06, 0.2, 4, 10), O, [0, 0.3, -0.35], g); t.rotation.x = 1.15; bl(s, g, 0.05, 0xfaf3e8, [0, 0.355, -0.48]); return g; }
// 同じ模型をたくさん並べる（部品ごとにまとめて描く）
function herd(s, src, n) { src.updateMatrixWorld(true); const ps = []; src.traverse(o => { if (o.isMesh) ps.push(o); }); const im = ps.map(o => { const m = new THREE.InstancedMesh(o.geometry, o.material, n); m.castShadow = true; m.frustumCulled = false; m.L = o.matrixWorld.clone(); s.scene.add(m); return m; }), T = new THREE.Matrix4(); return { set(i, M) { for (const m of im) m.setMatrixAt(i, T.multiplyMatrices(M, m.L)); }, done(c) { for (const m of im) { m.count = c; m.instanceMatrix.needsUpdate = true; } } }; }

// 草食動物を半分にしたあとの数（植物・草食動物・肉食動物。つり合い＝1）
const REC = []; { let p = 1, h = 0.5, c = 1; for (let i = 0; i <= 3000; i++) { if (i % 10 === 0) REC.push([p, h, c]); const a = p * (1 - p / 2) - 0.5 * p * h, b = 0.9 * p * h - 0.5 * h - 0.4 * h * c, d = 0.6 * h * c - 0.4 * c - 0.2 * c * c; p += a * 0.01; h += b * 0.01; c += d * 0.01; } }

figure('fig3d-1', {
  bg: 0xe3f1f4, size: 7, fov: 30, swing: 0.12, phMin: 0, cam: { tgt: [0, 1.12, 0], dist: 10.2, th: 0.25, ph: 0.27 }, auto: 7,
  steps: [
    { b: 'つり合い', note: '植物がいちばん多く、上の段ほど少ない。食べる・食べられるの数がつり合っています。', sec: 5 },
    { b: '1段へる', note: '草食動物が、急に半分にへりました。上の段と下の段は、どうなるでしょう。', sec: 5 },
    { b: '上と下', note: '食べられる量がへった植物は、ふえます。えさがへった肉食動物は、おくれてへります。', sec: 7 },
    { b: 'もどる', note: '草食動物は、えさが多く敵が少ないのでふえていきます。すると植物はへり、肉食動物はふえて、ゆれながら、もとの数に近づきます。', sec: 12 },
  ],
  build(s) {
    const BR = [2.85, 1.85, 0.98], HT = 0.8, col = [0x69a84f, 0xe7c07a, 0xd98a72], side = [0x4f8a3c, 0xcf9f55, 0xbf6a52]; const gr = add(s, new THREE.CylinderGeometry(4.3, 4.4, 0.2, 72), [mat(0xbda98a), mat(0xd6cbb0), mat(0xbda98a)], [0, -0.1, 0]); gr.castShadow = false;
    const D = BR.map((r, i) => { const m = add(s, new THREE.CylinderGeometry(1, 1, HT, 64), [mat(side[i]), mat(col[i]), mat(side[i])], [0, HT * (i + 0.5), 0]); m.userData.ring = new THREE.Mesh(new THREE.TorusGeometry(1, 0.012, 8, 90), new THREE.MeshBasicMaterial({ color: 0x33506a, transparent: true, opacity: 0.55 })); m.userData.ring.rotation.x = PI / 2; m.userData.ring.position.y = HT * (i + 1) + 0.012; m.userData.ring.scale.set(r, r, 1); s.scene.add(m.userData.ring); return m; });
    const NP = 170, NH = 44, NC = 12, M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), V = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);
    const tuft = new THREE.Group(); for (let i = 0; i < 3; i++) { const a = i * 2.1, c = add(s, new THREE.ConeGeometry(0.045, 0.3, 6), [0x3f8a35, 0x57a046, 0x4a9440][i], [0.045 * Math.cos(a), 0.13, 0.045 * Math.sin(a)], tuft); c.rotation.set(0.3 * Math.sin(a), 0, -0.3 * Math.cos(a)); }
    const hp = herd(s, tuft, NP), hh = herd(s, rabbit(s), NH), hc = herd(s, fox(s), NC), spot = (n, a, b) => Array.from({ length: n }, (_, i) => { const u = (i + 0.5) / n; return { a: i * 2.39996, r: Math.sqrt(mix(a * a, b * b, (i * 0.618 + 0.3) % 1)), o: u, y: rnd() * 6.28 }; }), sp = spot(NP, 0.7, 0.95), sh = spot(NH, 0.64, 0.92), sc = spot(NC, 0.1, 0.78);
    const cur = [1, 1, 1], A = [0, 1, 2].map(() => { const a = arrow(0x2f8f6d, 0.1); s.scene.add(a); return a; }), nm = ['植物', '草食動物', '肉食動物'], base = [1000, 100, 10], L = nm.map((n, i) => s.label(n, [0, 0, 0], { pri: 2 - i })), LA = nm.map(() => s.label('', [0, 0, 0], { acc: true }));
    return (t, dt) => {
      const k = s.step, u = s.st; let g, slope = [0, 0, 0]; if (k === 0) g = [1, 1, 1]; else if (k === 1) g = [1, mix(1, 0.5, sm((u - 0.5) / 0.9)), 1]; else { const y = k === 2 ? 2 * cl((u - 0.3) / 3.4) : 2 + cl(u - 0.4, 0, 5.5) * 0.42 + Math.max(0, u - 5.9) * 3.6, q = Math.min(REC.length - 1.001, y * 10), i = Math.floor(q); g = REC[i].map((v, j) => mix(v, REC[i + 1][j], q - i)); slope = REC[i].map((v, j) => { const r = (REC[i + 1][j] - v) * 10; return y > 4.3 || Math.abs(r) < 0.035 ? 0 : Math.sign(r); }); }
      const e = Math.min(1, dt * 7 + (dt ? 0 : 1)); for (let i = 0; i < 3; i++) { cur[i] += (g[i] - cur[i]) * e; const r = BR[i] * Math.sqrt(cur[i]); D[i].scale.set(r, 1, r); }
      const put = (h, S, i, bob, sz) => { const n = Math.min(S.length, Math.round(S.length / 1.35 * cur[i])), r = BR[i] * Math.sqrt(cur[i]); S.forEach((q, j) => { if (j >= n) return; const b = bob ? Math.max(0, Math.sin(t * bob + q.y * 3)) * 0.05 : 0; P.set(q.r * r * Math.cos(q.a), HT * (i + 1) + b, q.r * r * Math.sin(q.a)); Q.setFromAxisAngle(Y, bob ? PI / 2 - q.a + Math.sin(q.y) * 0.9 : q.y); M.compose(P, Q, V.set(sz, sz, sz)); h.set(j, M); }); h.done(n); };
      put(hp, sp, 0, 0, 1.05); put(hh, sh, 1, 5, 0.92); put(hc, sc, 2, 1.6, 0.86);
      const on = k > 0 && u > (k === 1 ? 0.7 : 0.9), dir = k === 1 ? [0, -1, 0] : k === 2 ? [1, 0, -1] : k === 3 ? slope : [0, 0, 0];
      for (let i = 0; i < 3; i++) { const r = BR[i] * Math.sqrt(cur[i]), x = Math.min(3.6, BR[i] * 1.0 + 0.75), y = HT * (i + 0.5), d = on ? dir[i] : 0; A[i].visible = d !== 0; A[i].mat.color.setHex(d > 0 ? 0x2f8f6d : 0xd6352b); const b = 0.05 * Math.sin(t * 4); if (d) A[i].set([x, y - d * 0.32 + b, 0.9], [x, y + d * 0.38 + b, 0.9]); LA[i].show = d !== 0; LA[i].set(d > 0 ? 'ふえる' : 'へる'); LA[i].at(x + (s.mobile ? 0.15 : 0.7), y + (s.mobile ? 0.36 : -0.14), 0.9); L[i].set(nm[i] + ' ' + (Math.round(cur[i] * base[i] * (i === 2 ? 1 : 1))).toLocaleString()); L[i].at(-BR[i] * 0.45 - 0.35, HT * i + 0.12, BR[i] * 0.9 * Math.sqrt(cur[i])); }
    };
  },
});

// ② 分解者が、死がい・ふんを養分に変えて植物へもどす
figure('fig3d-2', {
  bg: 0xdff0f6, size: 6.5, fov: 30, swing: 0.07, phMin: 0, cam: { tgt: [0, 0.35, 0], dist: 10.4, th: 0.12, ph: 0.17 }, auto: 8,
  steps: [
    { b: 'めぐる', note: '茶色のつぶ＝死がい・ふん。土の中の分解者が、これを養分（緑のつぶ）に変えて、植物の根にもどしています。', cam: { tgt: [0, 0.35, 0], dist: 10.4, th: 0.12, ph: 0.17 } },
    { b: '分解者の仕事', note: 'カビやキノコのなかま（菌類）や細菌類が、有機物を、植物が使える無機物に分解します。', cam: { tgt: [0.35, -0.75, 0.6], dist: 6.1, th: 0.1, ph: 0.1 } },
    { b: 'いないと', note: '分解者がいないと、死がい・ふんがたまるばかり。養分がもどらず、植物も、動物も、へっていきます。', cam: { tgt: [0, 0.35, 0], dist: 10.4, th: 0.12, ph: 0.17 }, sec: 10 },
  ],
  build(s) {
    const top = add(s, new THREE.BoxGeometry(8.4, 0.14, 3), 0x8dbb62, [0, -0.07, 0]), so = add(s, new THREE.BoxGeometry(8.4, 1.75, 3), 0x82603f, [0, -1.02, 0]); top.castShadow = so.castShadow = false; const Z = 1.52;
    for (let i = 0; i < 24; i++) { const m = bl(s, s.scene, 0.05 + rnd() * 0.07, i % 2 ? 0x6e4f33 : 0x9b7a57, [-4 + rnd() * 8, -0.35 - rnd() * 1.4, 1.48], [1.3, 0.8, 0.4]); m.castShadow = false; }
    // 植物（左）と根
    const pl = new THREE.Group(); pl.position.set(-2.55, 0, 0.35); s.scene.add(pl); const lm = mat(0x4f9a43, { side: THREE.DoubleSide }); for (const [x, z, h] of [[-0.75, 0.1, 1.25], [0, -0.1, 1.75], [0.75, 0.15, 1.15], [0.3, 0.6, 0.85], [-0.4, 0.65, 0.8]]) { add(s, new THREE.CylinderGeometry(0.03, 0.045, h, 8), 0x5f8a3a, [x, h / 2, z], pl); const n = Math.round(h * 9); for (let i = 0; i < n; i++) { const a = i * 2.4, m = add(s, new THREE.SphereGeometry(0.2, 12, 8), lm, [x + 0.19 * Math.cos(a), h * (0.25 + 0.75 * i / n), z + 0.19 * Math.sin(a)], pl); m.scale.set(1, 0.22, 0.55); m.rotation.set(0, -a, 0.45); } }
    const rc = 0xcdb088; for (const [x, dx, d] of [[-3.3, -0.35, 0.75], [-3.2, 0.2, 0.95], [-2.6, -0.3, 1.1], [-2.5, 0.35, 1.2], [-2.45, 0.05, 1.35], [-1.8, 0.35, 0.95], [-1.85, -0.15, 0.8]]) { const c = new THREE.CatmullRomCurve3([[x, -0.02, 1.45], [x + dx * 0.3, -d * 0.4, Z], [x + dx, -d, Z]].map(p => new THREE.Vector3(...p))), m = new THREE.Mesh(new THREE.TubeGeometry(c, 24, 0.032, 8), mat(rc)); s.scene.add(m); }
    const rb = [[-0.35, 0.55, 0.5], [0.45, 0.35, -0.7]].map(([x, z, r]) => { const g = rabbit(s); g.position.set(x, 0, z); g.rotation.y = r; g.scale.setScalar(1.55); g.userData.k = 1.55; s.scene.add(g); return g; }), fx = fox(s); fx.position.set(2.65, 0, 0.45); fx.rotation.y = -0.95; fx.scale.setScalar(1.7); fx.userData.k = 1.7; s.scene.add(fx);
    // 分解者：キノコ・菌糸・細菌
    const mu = new THREE.Group(); s.scene.add(mu); for (const [x, z, k] of [[1.15, 1.2, 1], [1.42, 1.3, 0.7], [0.92, 1.32, 0.6]]) { add(s, new THREE.CylinderGeometry(0.055 * k, 0.075 * k, 0.32 * k, 12), 0xf3ead8, [x, 0.16 * k, z], mu); const c = add(s, new THREE.SphereGeometry(0.2 * k, 22, 10, 0, PI * 2, 0, PI / 2), 0xb5623a, [x, 0.29 * k, z], mu); c.scale.y = 0.75; }
    for (let i = 0; i < 16; i++) { const a = -PI * (0.12 + 0.76 * i / 15), l = 0.55 + rnd() * 0.6, c = new THREE.CatmullRomCurve3([[1.15, 0, Z - 0.02], [1.15 + l * 0.5 * Math.cos(a) + (rnd() - 0.5) * 0.2, l * 0.5 * Math.sin(a), Z], [1.15 + l * 1.25 * Math.cos(a), l * 0.95 * Math.sin(a) - 0.05, Z]].map(p => new THREE.Vector3(...p))), m = new THREE.Mesh(new THREE.TubeGeometry(c, 20, 0.012, 6), mat(0xf6efe0)); mu.add(m); }
    const BN = 60, ba = new THREE.InstancedMesh(new THREE.CapsuleGeometry(0.035, 0.07, 4, 8), mat(0xf3a7c4, { roughness: 0.4 }), BN), bp = Array.from({ length: BN }, () => [-0.35 + rnd() * 2.9, -0.55 - rnd() * 0.75, 1.54 + rnd() * 0.05, rnd() * 6.28]), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), V = new THREE.Vector3(); ba.frustumCulled = false; s.scene.add(ba);
    // 流れ
    const zz = Z + 0.1, BR = 0x7a4a22, GR = 0x57c94a, fs = [flow(s, [[2.6, 0.25, 1.1], [2.65, -0.15, zz], [2.1, -0.75, zz], [1.35, -0.85, zz]], { n: 13, color: BR, size: 0.07, speed: 0.16 }), flow(s, [[0.1, 0.2, 1.0], [0.1, -0.1, zz], [0.35, -0.6, zz], [0.85, -0.85, zz]], { n: 10, color: BR, size: 0.07, speed: 0.18 }), flow(s, [[-1.7, 0.7, 1.15], [-1.35, 0.1, 1.4], [-1.1, -0.3, zz], [-0.3, -0.65, zz], [0.5, -0.9, zz]], { n: 13, color: BR, size: 0.07, speed: 0.13 })], fg = [flow(s, [[1.3, -1.05, zz], [0.2, -1.45, zz], [-1.3, -1.5, zz], [-2.35, -1.2, zz], [-2.5, -0.5, zz], [-2.5, 0.3, 1.1]], { n: 26, color: GR, size: 0.08, speed: 0.13 }), flow(s, [[0.8, -1.0, zz], [-0.6, -1.2, zz], [-1.55, -0.95, zz], [-1.8, -0.4, zz], [-1.85, 0.3, 1.1]], { n: 18, color: GR, size: 0.08, speed: 0.15 })];
    const DN = 90, dg = new THREE.InstancedMesh(new THREE.DodecahedronGeometry(0.085, 0), mat(0x74481f), DN), dp = Array.from({ length: DN }, (_, i) => [-1.4 + rnd() * 4.6, i % 3 ? 0.04 + rnd() * 0.07 : -0.2 - rnd() * 0.5, i % 3 ? 0.75 + rnd() * 0.75 : Z, rnd() * 6]); dg.castShadow = true; dg.frustumCulled = false; s.scene.add(dg);
    const lp = s.label('植物', [-2.55, 1.95, 0.35]), lr = s.label('草食動物', [0, 0.85, 0.3]), lf = s.label('肉食動物', [2.65, 1.1, 0.4]), l1 = s.label('死がい・ふん', [2.55, -0.45, zz]), l2 = s.label('養分', [-1.25, -1.35, zz], { acc: true }), l3 = s.label('分解者', [1.05, -0.62, zz], { acc: true, pri: 2 }), l4 = s.label('菌類（キノコ・カビ）', [1.15, 0.5, 1.2]), l5 = s.label('細菌類', [1.9, -1.1, zz]), l6 = s.label('たまるばかり', [1.0, 0.3, 1.2], { acc: true }), cG = new THREE.Color(0x4f9a43), cB = new THREE.Color(0xb3a04c); let off = 0;
    return (t, dt) => {
      const k = s.step; off += ((k === 2 ? 1 : 0) - off) * Math.min(1, dt * 0.75 + (dt ? 0 : 1)); const live = 1 - cl(off * 2.2), hurt = cl((off - 0.25) / 0.7); mu.visible = live > 0.02; mu.scale.set(1, Math.max(0.01, live), 1);
      for (let i = 0; i < BN; i++) { const q = bp[i]; E.set(0, 0, q[3] + 0.5 * Math.sin(t * 2 + i)); P.set(q[0] + 0.05 * Math.sin(t * 1.3 + i), q[1] + 0.04 * Math.cos(t * 1.7 + i * 2), q[2]); const z = Math.max(0.0001, live); M.compose(P, Q.setFromEuler(E), V.set(z, z, z)); ba.setMatrixAt(i, M); } ba.instanceMatrix.needsUpdate = true;
      fg.forEach(f => { f.k = 1; f.on = live > 0.3; }); fs.forEach(f => { f.k = 1 - 0.5 * hurt; }); for (let i = 0; i < DN; i++) { const q = dp[i], z = cl(off * 2.3 - i / DN * 1.3) + 0.0001; E.set(q[3], q[3] * 2, 0); M.compose(P.set(q[0], q[1], q[2]), Q.setFromEuler(E), V.set(z, z, z)); dg.setMatrixAt(i, M); } dg.instanceMatrix.needsUpdate = true;
      pl.scale.set(1 - 0.3 * hurt, 1 - 0.55 * hurt, 1 - 0.3 * hurt); lm.color.copy(cG).lerp(cB, hurt * 0.85); rb.forEach((g, i) => { const z = g.userData.k * (i ? 1 - cl(hurt * 1.6 - 0.3) : 1); g.visible = z > 0.05; g.scale.setScalar(Math.max(0.01, z)); g.position.y = 0.06 * Math.max(0, Math.sin(t * 4 + i * 2)) * (1 - hurt); }); fx.scale.setScalar(Math.max(0.01, fx.userData.k * (1 - cl(hurt * 1.6 - 0.65)))); fx.visible = fx.scale.x > 0.05; fs[0].on = fx.scale.x > 0.5;
      l2.show = l3.show = k < 2; l4.show = l5.show = k === 1; l6.show = k === 2 && off > 0.35; l1.show = k !== 1 || true; lf.show = fx.scale.x > 0.9 && k !== 1; lp.at(-2.55, 1.95 - 0.75 * hurt, 0.35); lr.show = k !== 1;
    };
  },
});
