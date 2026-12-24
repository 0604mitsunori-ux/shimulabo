// ストループテスト：解説の3D図解。1枚目＝「字を読む」と「色の名前を言う」の2つの道が、答えの出口でぶつかる（たとえ）／2枚目＝ブレーキ役（前のほうの横）と見張り役（前のほうの内側）の場所
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const PI = Math.PI, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const RED = 0xe0342c, BLUE = 0x2468d8;

// ---- 1枚目：頭の中の2つの道 ----
figure('fig3d-1', {
  bg: 0xf3efe6, size: 6, fov: 30, hemi: 1.6, sunI: 2.1, swing: 0.08, phMin: 0.05,
  cam: { tgt: [0, 0.45, 0.1], dist: 10, th: 0.1, ph: 0.55 }, auto: 9,
  steps: [
    { b: '字と色が同じ', note: '赤いインクの「あか」。字を読む道からも、色の道からも「赤」がとどくので、すぐに答えられます。' },
    { b: 'ちがう', note: '青いインクの「あか」。読むほうは練習を重ねた太い道なので、「あか」が先に着いて、出口をふさいでしまいます。' },
    { b: 'ブレーキ', note: 'つい読んだ「あか」を止めて、あとから来た「青」を通します。この手間の分だけ、答えがおそくなります。' },
  ],
  build(s) {
    const fl = add(s, rbox(8.3, 0.2, 4.7, 0.1), 0xe2dac8, [0, -0.1, 0.1]); fl.castShadow = false;
    const cv = (txt, fg) => { const c = document.createElement('canvas'); c.width = 512; c.height = 360; const x = c.getContext('2d'); x.fillStyle = '#fffdf8'; x.fillRect(0, 0, 512, 360); x.fillStyle = fg; x.font = '900 208px "Zen Maru Gothic","Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText(txt, 256, 190); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
    const card = new THREE.Group(); card.position.set(-3.15, 0.86, 0.1); card.rotation.y = 0.2; s.scene.add(card); add(s, rbox(1.72, 1.28, 0.12, 0.08), 0x4a5a68, [0, 0, -0.07], card); const T = [cv('あか', '#e0342c'), cv('あか', '#2468d8')], face = new THREE.Mesh(new THREE.PlaneGeometry(1.56, 1.1), new THREE.MeshBasicMaterial({ map: T[0], toneMapped: false })); face.position.z = 0.004; card.add(face);
    // 道（リボン）
    const ribbon = (pts, w, color, y) => { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), P = [], I = [], M = 120, t = new THREE.Vector3(), p = new THREE.Vector3(); for (let i = 0; i <= M; i++) { c.getPointAt(i / M, p); c.getTangentAt(i / M, t); const nx = -t.z, nz = t.x, l = Math.hypot(nx, nz); P.push(p.x + nx / l * w / 2, y, p.z + nz / l * w / 2, p.x - nx / l * w / 2, y, p.z - nz / l * w / 2); if (i < M) { const a = i * 2; I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat(color, { side: THREE.DoubleSide, roughness: 0.9 })); m.receiveShadow = true; s.scene.add(m); return c; };
    ribbon([[-2.7, 0, 1.15], [-1, 0, 1.35], [0.8, 0, 1.2], [2.0, 0, 0.55], [2.9, 0, 0.1]], 1.02, 0x8fa6b3, 0.012); const cR = ribbon([[-2.7, 0, 1.15], [-1, 0, 1.35], [0.8, 0, 1.2], [2.0, 0, 0.55], [2.9, 0, 0.1]], 0.9, 0x6d8796, 0.02);
    const wp = [[-2.6, 0, -0.75], [-1.9, 0, -1.5], [-1.2, 0, -0.62], [-0.5, 0, -1.5], [0.2, 0, -0.62], [0.95, 0, -1.4], [1.9, 0, -0.62], [2.9, 0, 0.1]]; ribbon(wp, 0.5, 0xd8c39a, 0.014); const cC = ribbon(wp, 0.4, 0xbfa470, 0.022);
    // 出口（答え）
    const gate = new THREE.Group(); gate.position.set(3.05, 0, 0.1); gate.rotation.y = 0.35; s.scene.add(gate); for (const z of [-0.62, 0.62]) add(s, rbox(0.24, 1.35, 0.24, 0.05), 0x2f8f9d, [0, 0.67, z], gate); add(s, rbox(0.3, 0.26, 1.56, 0.06), 0x2f8f9d, [0, 1.42, 0], gate);
    // 玉：読んだことば／見た色
    const mr = mat(RED, { roughness: 0.3 }), mc = mat(BLUE, { roughness: 0.3 }), bR = add(s, new THREE.SphereGeometry(0.33, 34, 24), mr), bC = add(s, new THREE.SphereGeometry(0.27, 34, 24), mc);
    // ブレーキ（止める板）
    const br = add(s, rbox(0.14, 0.9, 1.05, 0.04), 0xf2b632); br.position.set(1.5, -0.6, 0.83); br.rotation.y = 0.42; const st1 = add(s, rbox(0.02, 0.2, 1.06, 0.01), 0x2b2f36, [0.075, 0.12, 0], br); st1.castShadow = false;
    const LR = s.label('字を読む道', [-0.9, 0.05, 2.25]), LC = s.label('色の名前を言う道', [-0.5, 0.5, -1.7]), LG = s.label('答えの出口', [3.05, 1.75, 0.1]), LB = s.label('', [0, 0, 0], { acc: true, pri: 2 }), LK = s.label('ブレーキ', [1.5, 1.15, 0.85], { dk: true }), LK2 = s.label('青が通れない', [0, 0, 0], { dk: true });
    const tmpv = new THREE.Vector3();
    return (t, dt) => {
      const k = s.step, C = 6.2, q = s.st % C, f = 1 - sm(C - 0.35, C - 0.05, q); if (face.material.map !== T[k ? 1 : 0]) { face.material.map = T[k ? 1 : 0]; face.material.needsUpdate = true; } mc.color.setHex(k ? BLUE : RED);
      // 読む道は速い（1.3秒）、色の道は時間がかかる（2.9秒）
      let uR = clamp((q - 0.35) / 1.35), uC = clamp((q - 0.35) / 2.9), on = 0; const bump = Math.sin(q * 22) * 0.02 * f;
      if (k === 0) { uR = uR < 1 ? uR * 0.98 : 1; } if (k === 1) { uR *= 0.955; uC = Math.min(uC, 0.875); if (uC >= 0.874) on = 1; } if (k === 2) { uR = Math.min(uR, 0.67); }
      cR.getPointAt(clamp(uR * (k ? 1 : 0.99)), tmpv); bR.position.set(tmpv.x + (on ? bump : 0), 0.35, tmpv.z); bR.rotation.z = -uR * 14; cC.getPointAt(clamp(uC), tmpv); bC.position.set(tmpv.x + (on ? -bump * 1.6 : 0), 0.29, tmpv.z); bC.rotation.z = -uC * 16;
      // 出口に着いたら、外へ出ていく
      const out = (o, a) => { const e = clamp((q - a) / 0.5); if (e > 0) { o.position.x += e * 1.2; o.position.z -= e * 0.35; o.scale.setScalar(Math.max(0.001, 1 - sm(0.5, 1, e))); } else o.scale.setScalar(Math.max(0.001, f)); }; if (k === 0) { out(bR, 1.75); out(bC, 3.3); } else if (k === 2) { bR.scale.setScalar(Math.max(0.001, f)); out(bC, 3.3); } else { bR.scale.setScalar(Math.max(0.001, f)); bC.scale.setScalar(Math.max(0.001, f)); }
      const up = k === 2 ? sm(0.55, 0.95, q) * f : 0; br.position.y = lerp(-0.6, 0.45, up); br.visible = up > 0.02; LK.show = up > 0.6;
      LG.show = true; const done = k === 0 ? q > 1.75 : k === 2 ? q > 3.3 : false; LB.show = done && f > 0.5; LB.set(k === 0 ? '「赤！」すぐ言える' : '「青！」おそくなる'); LB.at(2.35, 2.25, 0.1); LK2.show = k === 1 && on === 1 && f > 0.5; LK2.at(1.55, 1.0, -0.9);
    };
  },
});

// ---- 脳の半分（上=y・前=+z・本人の左=+x）。内側は平らな切り口。zone(名前) の場所を光らせられる（形は模式図） ----
const halfBrain = (sd) => {
  const g = new THREE.SphereGeometry(1, 128, 84), p = g.attributes.position, n = p.count, base = [], W = { dl: new Float32Array(n), ac: new Float32Array(n), vi: new Float32Array(n), pa: new Float32Array(n) }, col = new Float32Array(n * 3), A = new THREE.Color(0xeab3a8), D = new THREE.Color(0xa8635f), CC = new THREE.Color(0xf7ead9), c = new THREE.Color();
  const gs = (d, w) => Math.exp(-(d * d) / (w * w));
  for (let i = 0; i < n; i++) { let x = p.getX(i) * sd, y = p.getY(i), z = p.getZ(i); const med = x <= 0.02, lx = Math.max(0, x);
    const a = Math.sin(7.5 * z + 2.2 * Math.sin(3.1 * y + 1.3 * lx) + 1.6 * Math.sin(5.3 * lx + 0.6)), b = Math.sin(8.2 * y + 2.0 * Math.sin(3.7 * z + 0.8) + 1.1 * Math.sin(4.4 * lx)), f = Math.min(Math.abs(a), Math.abs(b) + 0.12), sul = 1 - sm(0.0, 0.42, f);
    let X = lx * 0.98, Y = y * (y > 0 ? 0.9 : 0.72), Z = z * 1.27; X *= 1 - 0.16 * sm(0.3, 1, z) - 0.2 * sm(0.4, 1, -z); if (y > 0) Y *= 1 - 0.1 * sm(0.3, 1, z);
    const yF = -0.2 + (0.5 - Z) * 0.26, lat = sm(0.35, 0.75, lx) * sm(-0.62, -0.4, Z) * (1 - sm(0.72, 0.9, Z)), fis = gs(Y - yF, 0.055) * lat, tem = lat * sm(0.02, 0.18, yF - Y); X += 0.1 * tem - 0.12 * fis; if (Z > 0.62 && Y < -0.28) Y = -0.28 + (Y + 0.28) * (1 - 0.7 * sm(0.62, 0.95, Z));
    const inn = med ? 0.28 : 1, dep = 1 - 0.055 * sul * inn; X = med ? 0 : X * dep; Y *= dep; Z *= dep; p.setXYZ(i, X * sd, Y, Z);
    c.copy(A).lerp(D, clamp(sul * 0.75 + fis * 0.9)); if (med) { const ez = (Z - 0.02) / 0.52, ey = (Y + 0.06) / 0.33, r = Math.hypot(ez, ey), an = Math.atan2(ey, ez), cc = (1 - sm(0.1, 0.2, Math.abs(r - 1))) * (an > -0.55 || an < -2.95 ? 1 : 0); c.lerp(CC, cc); const e2 = Math.hypot((Z - 0.02) / 0.74, (Y + 0.06) / 0.52), a2 = Math.atan2((Y + 0.06) / 0.52, (Z - 0.02) / 0.74); W.ac[i] = (1 - sm(0.12, 0.2, Math.abs(e2 - 1.0))) * sm(-0.35, -0.1, a2) * (1 - sm(1.35, 1.6, a2)) * (1 - cc); if (r < 0.86 && ey > -0.6) c.lerp(D, 0.35); W.vi[i] = gs(Math.hypot(Z + 1.0, Y - 0.02), 0.26); W.pa[i] = gs(Math.hypot(Z + 0.55, Y - 0.62), 0.24); }
    else { W.dl[i] = sm(0.2, 0.75, gs(Math.hypot((Z - 0.62) / 1.25, Y - 0.42), 0.32)) * sm(0.2, 0.4, lx); W.vi[i] = gs(Math.hypot(Z + 1.12, Y), 0.28); W.pa[i] = gs(Math.hypot(Z + 0.5, Y - 0.66), 0.28); }
    base.push(c.r, c.g, c.b); }
  g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.computeVertexNormals(); const m = new THREE.Mesh(g, mat(0xffffff, { vertexColors: true, roughness: 0.62, transparent: true })); m.castShadow = true;
  const T = new THREE.Color(); let key = ''; m.userData.glow = o => { const k = JSON.stringify(o); if (k === key) return; key = k; for (let i = 0; i < n * 3; i++) col[i] = base[i]; for (const q in o) { const [hex, v] = o[q]; if (v <= 0.001) continue; T.setHex(hex); const w = W[q]; for (let i = 0; i < n; i++) { const k = w[i] * v; if (k > 0.01) { col[i * 3] += (T.r - col[i * 3]) * k; col[i * 3 + 1] += (T.g - col[i * 3 + 1]) * k; col[i * 3 + 2] += (T.b - col[i * 3 + 2]) * k; } } } g.attributes.color.needsUpdate = true; }; m.userData.glow({}); return m; };
const lowerBrain = () => { const G = new THREE.Group(), g = new THREE.SphereGeometry(1, 60, 60), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const y = p.getY(i), k = 1 + 0.03 * Math.sin(y * 34); p.setXYZ(i, p.getX(i) * 0.66 * k, y * 0.34, p.getZ(i) * 0.42 * k); } g.computeVertexNormals(); const a = new THREE.Mesh(g, mat(0xd99a92)); a.position.set(0, -0.66, -0.78); a.castShadow = true; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.17, 0.13, 0.95, 24), mat(0xe9c6b2)); b.position.set(0, -0.86, -0.3); b.rotation.x = 0.16; b.castShadow = true; G.add(a, b); return G; };
// 横顔のシルエット（前=+z）。脳の向こうがわに置く
const profile = (color = 0xf1d9c4) => { const h = new THREE.Shape(); h.moveTo(-0.75, -2.15); h.bezierCurveTo(-0.95, -1.5, -1.6, -1.15, -1.62, 0.05); h.bezierCurveTo(-1.62, 0.95, -0.9, 1.35, 0.05, 1.35); h.bezierCurveTo(1.0, 1.35, 1.6, 0.85, 1.6, 0.12); h.bezierCurveTo(1.6, -0.12, 1.56, -0.2, 1.6, -0.36); h.lineTo(1.86, -0.78); h.bezierCurveTo(1.9, -0.88, 1.8, -0.92, 1.64, -0.93); h.lineTo(1.66, -1.08); h.lineTo(1.58, -1.16); h.lineTo(1.63, -1.28); h.bezierCurveTo(1.62, -1.62, 1.4, -1.68, 1.05, -1.62); h.bezierCurveTo(0.6, -1.6, 0.42, -1.75, 0.4, -2.15); h.closePath(); const g = new THREE.ExtrudeGeometry(h, { depth: 0.22, bevelEnabled: true, bevelSize: 0.05, bevelThickness: 0.05, bevelSegments: 4, curveSegments: 18 }), m = new THREE.Mesh(g, mat(color, { roughness: 0.85 })); m.rotation.y = -Math.PI / 2; m.receiveShadow = true; return m; };

// ---- 2枚目：ブレーキ役と見張り役の場所 ----
figure('fig3d-2', {
  bg: 0xe3ecef, size: 5, fov: 30, hemi: 1.6, sunI: 2.0, swing: 0.12, phMin: -0.2,
  cam: { tgt: [0, -0.2, 0.1], dist: 6.9, th: 1.12, ph: 0.16 }, auto: 7,
  steps: [
    { b: '脳の外がわ', note: 'ブレーキ役は、脳の前のほうの横。「読む」くせをおさえて、色を言う準備をするときに働きます。', cam: { th: 1.12 } },
    { b: '内がわ', note: '脳の左半分をはずすと、見張り役が見えます。前のほうの内側にあり、字と色がちがう問題に答えるときに働きます。', cam: { th: 1.4 } },
  ],
  build(s) {
    s.sun.position.set(5, 6, 4); const L = halfBrain(1), R = halfBrain(-1), low = lowerBrain(), pf = profile(0xd3dde0); pf.position.set(-1.35, 0, 0); s.scene.add(L, R, low, pf);
    const A = s.label('ブレーキ役（前のほうの横）', [0.75, 0.98, 0.75], { acc: true }), B = s.label('見張り役（前のほうの内側）', [0, 0.98, 0.5], { acc: true }), F = s.label('前（顔）', [0, -1.35, 1.5]), Bk = s.label('後ろ', [0, -1.35, -1.3]); let off = 0;
    return (t, dt) => {
      const k = s.step; off = clamp(off + (k ? dt / 0.9 : -dt / 0.7)); const e = off * off * (3 - 2 * off), g = 0.85 + 0.15 * Math.sin(t * 3); L.position.set(e * 1.7, e * 0.2, e * 0.2); L.material.opacity = 1 - sm(0.35, 1, e); L.visible = e < 0.98; L.castShadow = e < 0.4;
      L.userData.glow({ dl: [0xf5a300, Math.round((k === 0 ? g : 0) * 40) / 40] }); R.userData.glow({ ac: [0xe8402f, Math.round((k === 1 ? g : 0) * 40) / 40] }); A.show = k === 0 && e < 0.2; B.show = k === 1 && e > 0.6;
    };
  },
});
