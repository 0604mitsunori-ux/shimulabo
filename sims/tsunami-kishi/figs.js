// 津波：解説の3D図解（①浅くなると、後ろが追いついて高くなる ②ふつうの波と津波では、動く水の深さがちがう）
import { THREE, figure, add, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import { house, tree, building, rbox } from '../../assets/three/kit3d.js';
const cl = x => Math.max(0, Math.min(1, x)), mix = (a, b, k) => a + (b - a) * k, sm = x => { x = cl(x); return x * x * (3 - 2 * x); }, DS = { side: THREE.DoubleSide };
// 断面が見える厚い板（上の面・下の面の高さを関数で決める）
function slab(s, { x0, x1, d, n = 60, top, bot, mats }) {
  const g = new THREE.BufferGeometry(), w = d / 2, N = n + 1, F = [['t', w], ['b', w], ['t', -w], ['t', w], ['b', -w], ['t', -w]], I = [[], []], P = new Float32Array((F.length * N + 8) * 3), q = (a, b, c, e, m) => I[m].push(a, b, c, a, c, e), e0 = F.length * N;
  for (let i = 0; i < n; i++) { const a = f => f * N + i, b = f => f * N + i + 1; q(a(1), b(1), b(0), a(0), 1); q(a(3), b(3), b(2), a(2), 0); q(a(5), b(5), b(4), a(4), 1); } q(e0 + 1, e0, e0 + 2, e0 + 3, 1); q(e0 + 4, e0 + 5, e0 + 7, e0 + 6, 1);
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setIndex(I.flat()); g.addGroup(0, I[0].length, 0); g.addGroup(I[0].length, I[1].length, 1); const m = new THREE.Mesh(g, mats); m.receiveShadow = true; m.frustumCulled = false; s.scene.add(m);
  m.userData.update = () => { const p = g.attributes.position; F.forEach(([k, z], f) => { for (let i = 0; i < N; i++) { const x = mix(x0, x1, i / n); p.setXYZ(f * N + i, x, k === 't' ? top(x) : bot(x), z); } }); let i = e0; for (const x of [x0, x1]) for (const z of [w, -w]) for (const k of ['t', 'b']) p.setXYZ(i++, x, k === 't' ? top(x) : bot(x), z); p.needsUpdate = true; g.computeVertexNormals(); };
  m.userData.update(); return m;
}
const boat = () => { const g = new THREE.Group(), a = new THREE.Shape([[-0.42, 0.16], [-0.3, -0.12], [0.34, -0.12], [0.5, 0.16]].map(p => new THREE.Vector2(...p))), e = new THREE.ExtrudeGeometry(a, { depth: 0.28, bevelEnabled: true, bevelSize: 0.03, bevelThickness: 0.03, bevelSegments: 2 }); e.translate(0, 0, -0.14); const m = new THREE.Mesh(e, mat(0xf4f1ea)); m.castShadow = true; g.add(m); const b = new THREE.Mesh(rbox(0.36, 0.26, 0.24, 0.04), mat(0xd9483b)); b.position.set(-0.05, 0.3, 0); b.castShadow = true; g.add(b); return g; };
const wmat = (o, c = 0x2f8fc4) => mat(c, { transparent: true, opacity: o, roughness: 0.18, depthWrite: false, ...DS });

// ① 沖→浅い海→岸の近く。速さと高さは本文の表の値（グリーンの法則）
figure('fig3d-1', {
  bg: 0xd9ebf5, size: 8, fov: 30, swing: 0.07, phMin: 0, cam: { tgt: [0, -0.62, 0], dist: 12.6, th: 0.2, ph: 0.2 }, auto: 8,
  steps: [
    { b: '沖', note: '水深4,000mの沖。時速約710kmで進みますが、高さは1mほど。船の人はほとんど気づきません。' },
    { b: '浅い海', note: '水深100mになると、先頭は時速約110kmまでおそくなります。後ろの水が追いついて、波の長さが縮み、高くなります。' },
    { b: '岸の近く', note: '水深10mでは時速約36km。縮んだ分だけもり上がり、沖で1mの津波が約4.5mになります。' },
  ],
  build(s) {
    const D = 3.6, X = 5.4, bed = x => mix(-3.1, 0.42, Math.pow(sm((x + 4.6) / 9.6), 0.82)), dep = x => x < -2.9 ? 4000 : x < 1.1 ? 4000 * Math.pow(1 / 40, (x + 2.9) / 4) : 100 * Math.pow(0.1, (x - 1.1) / 1.9);   // 図の位置と水深（目もりは見やすく変えている）
    slab(s, { x0: -X, x1: X, d: D, n: 80, top: bed, bot: () => -3.9, mats: [mat(0xcdb78c, DS), mat(0xb7986a, DS)] });
    let xw = -4; const H = x => Math.pow(4000 / Math.max(10, dep(x)), 0.25), W = x => 1.75 * Math.pow(Math.max(10, dep(x)) / 4000, 0.2), sea = x => { const h = 0.3 * H(xw), w = W(xw), d = (x - xw) / (x > xw ? w * 0.72 : w); return h * Math.exp(-d * d * 1.5); };
    const w = slab(s, { x0: -X, x1: 4.55, d: D - 0.02, n: 130, top: x => { const b = bed(x), h = sea(x); return h > b ? h : b - 0.08; }, bot: x => sea(x) > bed(x) ? bed(x) : bed(x) - 0.08, mats: [wmat(0.72), wmat(0.42)] });
    for (const [x, z, k] of [[4.75, 0.9, 0.36], [4.9, -0.2, 0.32]]) { const h = house({ s: k }); h.position.set(x, bed(x), z); h.rotation.y = -0.9; s.scene.add(h); } const bl = building({ floors: 4, w: 0.6, d: 0.6, fh: 0.24 }); bl.position.set(4.9, bed(4.9), -1.15); s.scene.add(bl);
    const bo = boat(); bo.position.set(-3.7, 0, 0.5); s.scene.add(bo);
    const f = arrow(0xd6352b, 0.075), b = arrow(0xf1a72c, 0.075); s.scene.add(f, b);
    const l1 = s.label('', [0, 0, 0], { acc: true }), l2 = s.label('', [0, 0, 0]), lf = s.label('先頭', [0, 0, 0]), lb = s.label('後ろ', [0, 0, 0]), LD = [s.label('深い', [-4.3, -2.2, D / 2]), s.label('浅い', [2.6, -1.35, D / 2])];
    const FROM = [-4.6, -1.4, 1.7], TO = [-2.6, 1.3, 3.15], V = ['時速約710km', '時速約110km', '時速約36km'], HH = ['高さ 1m', '高さ 約2.5m', '高さ 約4.5m'];
    return (t, dt) => {
      const i = s.step, T = [4, 4.6, 5][i], u = s.st % (T + 1.2), k = cl(u / T); xw = mix(FROM[i], TO[i], i ? 1 - Math.pow(1 - k, 1.7) : k); w.userData.update(); const top = sea(xw), wd = W(xw);
      bo.position.y = sea(-3.7) + 0.02; bo.rotation.z = (sea(-3.6) - sea(-3.8)) * 2.2;
      const y = top + 0.32, vf = [1.5, 0.72, 0.42][i], vb = [1.5, 1.15, 0.72][i]; f.set([xw + 0.15, y, D / 2], [xw + 0.15 + vf, y, D / 2]); b.set([xw - 0.25 - vb, y, D / 2], [xw - 0.25, y, D / 2]);
      lf.at(xw + 0.2 + vf * 0.6, y + 0.12, D / 2); lb.at(xw - 0.3 - vb * 0.6, y + 0.12, D / 2); l1.set(HH[i]); l1.at(xw, top + 1.0, 0); l2.set(V[i]); l2.at(xw, -0.95 - (i ? 0 : 0.25), D / 2); lf.show = lb.show = i > 0;
    };
  },
});

// ② 水の粒の動き：風の波＝海面の近くだけが円をえがく／津波＝海底から海面まで、まるごと行ったり来たり
figure('fig3d-2', {
  bg: 0x0f2436, size: 7, fov: 30, hemi: 1.6, swing: 0.1, phMin: 0, shadows: false, cam: { tgt: [0, 0.1, 0], dist: 12, th: 0.3, ph: 0.2 }, auto: 8,
  steps: [
    { b: 'ふつうの波', note: '風でできる波。動くのは海面の近くの水だけで、深い所の水はほとんど動きません。' },
    { b: '津波', note: '海底から海面まで、水がまるごと同じ向きに動きます。だから、高さ1mでも人を流す力があります。' },
  ],
  build(s) {
    const W = 7.6, D = 2.6, B = -2.3, T0 = 1.25, NX = 24, NY = 9, NZ = 4; let k = 0, ph = 0;
    const kw = 2.6, sf = x => mix(0.17 * Math.sin(kw * x - ph * 2.4), 0.2 * Math.sin(0.28 * x - ph * 0.9), k);
    slab(s, { x0: -W / 2, x1: W / 2, d: D, n: 40, top: x => B + 0.07 * Math.sin(x * 2.1) + 0.05 * Math.sin(x * 4.7), bot: () => B - 0.45, mats: [mat(0xbfa878, DS), mat(0x9c8259, DS)] });
    const w = slab(s, { x0: -W / 2, x1: W / 2, d: D, n: 90, top: x => T0 + sf(x), bot: () => B + 0.05, mats: [wmat(0.4, 0x4fb3e0), wmat(0.17, 0x3f9fd8)] });
    const n = NX * NY * NZ, im = new THREE.InstancedMesh(new THREE.SphereGeometry(0.062, 8, 6), mat(0xffffff, { roughness: 0.4 }), n), M = new THREE.Matrix4(), c = new THREE.Color(), C0 = new THREE.Color(0x2c5f86), C1 = new THREE.Color(0xffd45a); im.frustumCulled = false; s.scene.add(im); for (let i = 0; i < n; i++) im.setColorAt(i, C0);
    const bo = boat(); s.scene.add(bo); const ar = [0, 1, 2].map(i => { const a = arrow(0xffe48a, 0.11); s.scene.add(a); return a; });
    const la = s.label('海面の近くだけ動く', [0.6, 2.35, 0], { acc: true }), lb = s.label('深い所は ほとんど動かない', [0.4, -1.75, D / 2], { dk: true }), lc = s.label('海底から海面まで 全部動く', [0.6, 2.35, 0], { acc: true });
    return (t, dt) => {
      k += (s.step - k) * Math.min(1, dt * 2.2 + (dt ? 0 : 1)); ph += dt; w.userData.update(); let i = 0; const sw = 0.62 * Math.sin(ph * 0.9);
      for (let a = 0; a < NX; a++) for (let b = 0; b < NY; b++) for (let e = 0; e < NZ; e++) {
        const x0 = mix(-W / 2 + 0.5, W / 2 - 0.5, (a + (b % 2) * 0.5) / (NX - 0.5)), y0 = mix(B + 0.25, T0 - 0.12, b / (NY - 1)), z = mix(-D / 2 + 0.25, D / 2 - 0.12, e / (NZ - 1)), q = 0.2 * Math.exp(kw * (y0 - T0) * 0.9), p = kw * x0 - ph * 2.4;      // 風の波：深いほど小さい円
        const x = x0 + mix(q * Math.cos(p), sw, k), y = y0 + mix(q * Math.sin(p), sf(x0) * (y0 - B) / (T0 - B), k); M.makeTranslation(Math.max(-W / 2, Math.min(W / 2, x)), y, z); im.setMatrixAt(i, M); im.setColorAt(i, c.lerpColors(C0, C1, mix(cl(q * 5.2), 0.25 + 0.75 * Math.abs(Math.cos(ph * 0.9)), k))); i++;
      }
      im.instanceMatrix.needsUpdate = im.instanceColor.needsUpdate = true; bo.position.set(-1.9 + mix(0.12 * Math.cos(kw * -1.9 - ph * 2.4), sw, k), T0 + sf(-1.9) + 0.08, 0.4); bo.rotation.z = mix(0.3 * Math.cos(kw * -1.9 - ph * 2.4), 0, k);
      const v = Math.cos(ph * 0.9) * 1.25; ar.forEach((a, j) => { a.visible = k > 0.6 && Math.abs(v) > 0.12; const y = [0.75, -0.55, -1.85][j]; a.set([1.4 - v / 2, y, D / 2 + 0.15], [1.4 + v / 2, y, D / 2 + 0.15]); }); la.show = lb.show = s.step === 0; lc.show = s.step === 1;
    };
  },
});
