// 日本はいまも揺れている：解説の3D図解。1枚目＝M が1・2大きいとエネルギーは約32倍・約1000倍（立方体の数）／2枚目＝同じ大きさの地震でも、深さと大きさで地上のゆれ方が変わる
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const rnd = (seed => () => (seed = (seed * 16807) % 2147483647) / 2147483647)(4649);

// ---- 1枚目：エネルギーを立方体の数で ----
figure('fig3d-1', {
  bg: 0xf0ece2, size: 5, fov: 30, hemi: 1.6, sunI: 2.4, swing: 0.14, phMin: 0,
  cam: { tgt: [-2.5, 0.3, 0], dist: 4.6, th: 0.3, ph: 0.36 }, auto: 6,
  steps: [
    { b: 'M5', note: 'マグニチュード5の地震のエネルギーを、小さな箱1こ分とします。', cam: { tgt: [-2.5, 0.3, 0], dist: 4.6 } },
    { b: 'M6', note: 'マグニチュードが1大きいと、エネルギーは約32倍。箱は32こになります。', cam: { tgt: [-1.9, 0.45, 0], dist: 6 } },
    { b: 'M7', note: '2大きいと約1000倍。32倍の、さらに32倍だからです。数字は2ちがうだけでも、中身は大ちがいです。', cam: { tgt: [0, 0.92, 0], dist: 9.6 } },
  ],
  build(s) {
    const fl = add(s, new THREE.CylinderGeometry(4.3, 4.4, 0.2, 90), 0xe2dccd, [0, -0.1, 0]); fl.castShadow = false; const a = 0.205, pt = 0.222, geo = new THREE.BoxGeometry(a, a, a), M4 = new THREE.Matrix4(), C = new THREE.Color();
    const grp = [[1, 1, 1, -3.05, 0xe9b93c], [4, 2, 4, -1.55, 0xee8a3a], [10, 10, 10, 1.55, 0xd8452f]].map(([nx, ny, nz, x0, c], gi) => { const n = nx * ny * nz, im = new THREE.InstancedMesh(geo, mat(0xffffff, { roughness: 0.55 }), n), P = []; for (let y = 0; y < ny; y++) for (let z = 0; z < nz; z++) for (let x = 0; x < nx; x++) P.push([x0 + (x - (nx - 1) / 2) * pt, a / 2 + y * pt, (z - (nz - 1) / 2) * pt, (y + rnd() * 0.9) / ny]); P.forEach((p, i) => { im.setColorAt(i, C.setHex(c).offsetHSL(0, 0, (rnd() - 0.5) * 0.09)); }); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; s.scene.add(im); const pad = add(s, new THREE.CylinderGeometry(nx * pt * 0.72 + 0.16, nx * pt * 0.72 + 0.2, 0.05, 50), 0xffffff, [x0, 0.0, 0]); pad.castShadow = false; pad.position.y = -0.012; return { im, P, u: gi ? 0 : 1, x0, h: ny * pt }; });
    const L = ['M5：箱1こ', 'M6：約32倍', 'M7：約1000倍'].map((n, i) => s.label(n, [grp[i].x0, grp[i].h + 0.22, 0], { acc: i === 2 }));
    return (t, dt) => {
      grp.forEach((g, i) => { const w = s.step >= i ? 1 : 0; if (w) g.u = Math.min(1, g.u + dt / (i === 2 ? 1.5 : 0.9)); else g.u = Math.max(0, g.u - dt * 3); g.im.visible = g.u > 0; L[i].show = g.u > 0.85;
        g.P.forEach((p, j) => { const k = clamp((g.u * 1.7 - p[3] * 0.7)), e = 1 - (1 - k) ** 3, z = k <= 0 ? 0.0001 : 1; M4.makeScale(z, z, z); M4.setPosition(p[0], p[1] + (1 - e) * 3, p[2]); g.im.setMatrixAt(j, M4); }); g.im.instanceMatrix.needsUpdate = true; });
    };
  },
});

// ---- 2枚目：震源の深さ・地震の大きさと、地上のゆれ ----
const RAMP = [[0, 0xe9eef0], [0.12, 0xc4dbe8], [0.3, 0x74b3d6], [0.46, 0xf6e07a], [0.62, 0xf2a53c], [0.8, 0xdd4f2c], [1, 0x9c1f1a]].map(q => [q[0], new THREE.Color(q[1])]);
const ramp = (x, c) => { x = clamp(x); let i = 1; while (i < RAMP.length - 1 && x > RAMP[i][0]) i++; const a = RAMP[i - 1], b = RAMP[i]; return c.copy(a[1]).lerp(b[1], clamp((x - a[0]) / (b[0] - a[0]))); };
figure('fig3d-2', {
  bg: 0xdfe9ee, size: 6, fov: 30, hemi: 1.6, sunI: 2.2, swing: 0.1, phMin: 0.05,
  cam: { tgt: [0, -0.98, -0.9], dist: 11.8, th: 0.26, ph: 0.46 }, auto: 7,
  steps: [
    { b: '浅い地震', note: '震源が浅いと、真上のあたりが強くゆれます。はなれると、ゆれは急に弱くなります。' },
    { b: '深い地震', note: '大きさ（M）は同じでも、深いと地上まで遠いので、真上のゆれも弱め。近くと遠くの差も小さくなります。' },
    { b: 'Mが大きい', note: '深さは「浅い地震」と同じで、Mが1大きい場合。どこもゆれが強くなり、強くゆれる範囲が広がります。' },
  ],
  build(s) {
    const W = 8.4, D = 4.6, H = 3.3, HY = [-0.55, -2.55, -0.55], ADD = [0, 0, 0.24];
    // 地面のかたまり（手前の面は、震源を通る切り口）
    const layer = (y0, y1, c) => { const o = add(s, new THREE.BoxGeometry(W, y0 - y1, D), c, [0, (y0 + y1) / 2, -D / 2]); o.castShadow = false; return o; }; layer(-0.02, -0.75, 0xc9a478); layer(-0.75, -1.9, 0xa9835f); layer(-1.9, -H, 0x86664e); const gr = layer(0, -0.06, 0x9dbb84); gr.position.y = -0.03;
    // 波：震源からのきょりで光る輪（切り口と地面の両方に、同じ計算でかく）
    const um = { c: { value: new THREE.Vector3() }, r: { value: 0 }, k: { value: 1 } }, sm_ = new THREE.ShaderMaterial({ uniforms: um, transparent: true, depthWrite: false, side: THREE.DoubleSide, vertexShader: 'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}', fragmentShader: 'varying vec3 w;uniform vec3 c;uniform float r,k;void main(){float d=distance(w,c),a=0.;for(int i=0;i<4;i++){float q=r-float(i)*.55;if(q>0.){a=max(a,smoothstep(.13,.0,abs(d-q))*(1.-float(i)*.2));}}a*=k*clamp(1.25-d*.16,.25,1.);gl_FragColor=vec4(1.,.97,.86,a*.85);\n#include <colorspace_fragment>\n}' });
    const f1 = new THREE.Mesh(new THREE.PlaneGeometry(W, H), sm_); f1.position.set(0, -H / 2, 0.012); const f2 = new THREE.Mesh(new THREE.PlaneGeometry(W, D), sm_); f2.rotation.x = -PI / 2; f2.position.set(0, 0.014, -D / 2); s.scene.add(f1, f2);
    // 震源と真上への線
    const hy = new THREE.Mesh(new THREE.IcosahedronGeometry(0.2, 1), new THREE.MeshBasicMaterial({ color: 0xff3d1f })), ha = new THREE.Mesh(new THREE.SphereGeometry(0.36, 24, 16), new THREE.MeshBasicMaterial({ color: 0xffb03a, transparent: true, opacity: 0.45, depthWrite: false })); s.scene.add(hy, ha);
    const dash = Array.from({ length: 9 }, () => { const o = new THREE.Mesh(new THREE.BoxGeometry(0.035, 0.14, 0.02), new THREE.MeshBasicMaterial({ color: 0xffffff })); s.scene.add(o); return o; });
    // 町：家の色と下の板の色＝その場所のゆれの強さ
    const HS = []; for (let j = 0; j < 7; j++) for (let i = 0; i < 15; i++) HS.push([(i - 7) * 0.55, -0.32 - j * 0.6, rnd() * 6.28]); const n = HS.length, wm = mat(0xffffff, { roughness: 0.8 }), box = new THREE.InstancedMesh(new THREE.BoxGeometry(0.24, 0.2, 0.22), wm, n), rg = new THREE.ConeGeometry(0.235, 0.17, 4); rg.rotateY(PI / 4); const roof = new THREE.InstancedMesh(rg, mat(0xffffff, { roughness: 0.6 }), n), pad = new THREE.InstancedMesh(new THREE.BoxGeometry(0.5, 0.03, 0.54), mat(0xffffff, { roughness: 0.9 }), n);
    for (const o of [box, roof, pad]) { o.frustumCulled = false; o.castShadow = o !== pad; o.receiveShadow = true; s.scene.add(o); } const M4 = new THREE.Matrix4(), E = new THREE.Euler(), c = new THREE.Color(), white = new THREE.Color(0xe9eef0);
    const L0 = s.label('震源', [0, 0, 0.1], { acc: true }), L1 = s.label('真上', [0, 0.62, -0.3]), L2 = s.label('', [3.2, 0.62, -0.4]); let y = HY[0], ex = 0;
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 5); y += (HY[k] - y) * e; ex += (ADD[k] - ex) * e; const cyc = s.st % 6.2, r = Math.max(0, cyc - 0.35) * 2.1, fade = 1 - sm(5.5, 6.1, cyc); hy.position.set(0, y, 0.05); const z = 1 + 0.18 * Math.sin(t * 7); hy.scale.setScalar(k === 2 ? 1.5 : 1); ha.position.copy(hy.position); ha.scale.setScalar(z * (k === 2 ? 1.7 : 1)); um.c.value.set(0, y, 0); um.r.value = r; um.k.value = fade * (k === 2 ? 1.25 : 1);
      dash.forEach((o, i) => { const q = -0.12 - i * 0.27; o.position.set(0, q, 0.03); o.visible = q > y + 0.3; });
      for (let i = 0; i < n; i++) { const h = HS[i], R = Math.hypot(h[0], y, h[1]), I = clamp(0.8 + ex - 0.74 * Math.log10(R / 0.62)), on = sm(0, 0.5, r - R) * fade, a = I * I * 0.085 * on, x = h[0] + a * Math.sin(t * 27 + h[2]), rz = a * 1.7 * Math.sin(t * 23 + h[2] * 2); E.set(0, 0, rz); M4.makeRotationFromEuler(E); M4.setPosition(x, 0.13, h[1]); box.setMatrixAt(i, M4); M4.setPosition(x - rz * 0.18, 0.31, h[1]); roof.setMatrixAt(i, M4); M4.makeTranslation(h[0], 0.018, h[1]); pad.setMatrixAt(i, M4); ramp(I, c).lerp(white, 1 - on); roof.setColorAt(i, c); pad.setColorAt(i, c); }
      for (const o of [box, roof, pad]) o.instanceMatrix.needsUpdate = true; roof.instanceColor.needsUpdate = pad.instanceColor.needsUpdate = true;
      L0.at(k === 2 ? 1.75 : 1.45, y - 0.14, 0.1); L0.set(k === 2 ? '震源（M＋1）' : k === 1 ? '震源（深い）' : '震源（浅い）'); L1.set(k === 1 ? '真上：弱め' : k === 2 ? '真上：とても強い' : '真上：強い'); L2.set(k === 2 ? '遠く：ゆれる' : '遠く：弱い'); L1.show = L2.show = r > 1.2;
    };
  },
});
