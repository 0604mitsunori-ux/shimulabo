// 基礎代謝：解説の3D図解。1日に使うエネルギー＝基礎代謝（どの柱も同じ高さ）＋動いて使う分。計算はページと同じ（ミフリン・サンジョール式×活動係数）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { person, rbox, bed } from '../../assets/three/kit3d.js';
const lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const BMR = 10 * 65 + 6.25 * 170 - 5 * 30 + 5, ACT = [1.2, 1.375, 1.55, 1.725], K = 1 / 620;       // 例＝ページのはじめの値（男性・30歳・170cm・65kg）
const num = n => Math.round(n).toLocaleString('ja-JP'), PX = [-2.4, -0.8, 0.8, 2.4];
figure('fig3d-1', {
  bg: 0xeef0e6, size: 6, fov: 30, hemi: 1.7, sunI: 2.1, swing: 0.1, phMin: 0,
  cam: { tgt: [0, 1.75, 0], dist: 12, th: -0.16, ph: 0.2 }, auto: 6.5,
  steps: [
    { b: 'ほぼなし', note: '運動をほとんどしない人。それでも青い分（基礎代謝）は、体温・呼吸・心臓などのために必ず使われます。' },
    { b: '軽い運動', note: '週1〜3回の運動をする人。青い分はそのままで、オレンジの「動いて使う分」がふえます。' },
    { b: '中程度', note: '週3〜5回の運動をする人。オレンジの分が、もっと高くなります。' },
    { b: 'よく動く', note: '週6〜7回の運動をする人。それでも、1日に使うエネルギーの半分より多くは、青い基礎代謝です。' },
  ],
  build(s) {
    const top = add(s, rbox(7.6, 0.24, 4.2, 0.1), 0xd9ddcb, [0, -0.12, 0.7]); top.castShadow = false;
    const UNIT = 100, bh = UNIT * K, g = rbox(0.98, bh * 0.93, 0.98, 0.03), M4 = new THREE.Matrix4();                   // ブロック1個＝100kcal
    const cols = ACT.map((a, i) => { const q = new THREE.Group(); q.position.set(PX[i], 0, -0.35); s.scene.add(q); const mk = (from, to, c) => { const m = mat(c, { roughness: 0.5 }), l = []; for (let e = from; e < to - 1; ) { const nx = Math.min(to, Math.floor(e / UNIT + 1e-6) * UNIT + UNIT); const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; o.scale.y = (nx - e) / UNIT; o.userData.y = (e + nx) / 2 * K; o.userData.k = l.length; q.add(o); l.push(o); e = nx; } return { m, l }; }; return { q, a, b: mk(0, BMR, 0x3f8fb0), r: mk(BMR, BMR * a, 0xf08a3c), g: i ? 0 : 1 }; });
    // 基礎代謝の高さをそろえて示す板
    const pl = add(s, new THREE.BoxGeometry(6.9, 0.035, 1.3), mat(0x1b4a63, { transparent: true, opacity: 0.32, depthWrite: false }), [0, BMR * K, -0.35]); pl.castShadow = false; pl.renderOrder = 5;
    const P = person({ h: 1.55, shirt: 0xe9e3d2, pants: 0x4b5a66 }); s.scene.add(P); P.position.set(PX[0], 0, 1.35);
    const chair = new THREE.Group(); s.scene.add(chair); add(s, rbox(0.52, 0.08, 0.5, 0.03), 0xb08a5c, [0, 0.62, 0], chair); add(s, rbox(0.52, 0.6, 0.07, 0.03), 0xb08a5c, [0, 0.95, -0.27], chair); for (const x of [-0.2, 0.2]) for (const z of [-0.18, 0.18]) add(s, new THREE.CylinderGeometry(0.03, 0.03, 0.6, 10), 0x8a6a45, [x, 0.3, z], chair);
    const L0 = s.label('基礎代謝', [-3.75, BMR * K * 0.5, 0], { pri: 1 }), L1 = s.label('', [0, 0, 0], { acc: true, pri: 2 }), L2 = s.label('動いて使う分', [0, 0, 0]);
    let x = PX[0], ph = 0;
    return (t, dt) => {
      const k = s.step, e = Math.min(1, dt * 4); cols.forEach((c, i) => { const on = i === k; c.g += ((s.st > 0.3 || on ? 1 : 1) - c.g) * Math.min(1, dt * 2); const lift = on ? sm(0, 0.4, s.st) : 0; c.b.l.forEach(o => { o.position.y = o.userData.y; }); const n = c.r.l.length; c.r.l.forEach((o, j) => { const f = on ? sm(0.35 + j * 0.13, 0.8 + j * 0.13, s.st) : 1; o.position.y = o.userData.y + (1 - f) * 1.6; o.visible = f > 0.02; }); c.b.m.color.setHex(0x3f8fb0).lerp(new THREE.Color(0xa9c3cc), on ? 0 : 0.62); c.r.m.color.setHex(0xf08a3c).lerp(new THREE.Color(0xecd0b6), on ? 0 : 0.66); c.q.scale.setScalar(1 + 0.03 * lift); });
      const d = PX[k] - x; x += clamp(d, -dt * 3, dt * 3); const mv = Math.abs(d) > 0.06, sit = k === 0 && !mv; P.position.set(x, sit ? -0.12 : 0, 1.35 + (sit ? 0.05 : 0)); P.rotation.y += ((mv ? Math.sign(d) * 1.4 : k === 0 ? 0.15 : 0.95) - P.rotation.y) * e; ph += dt * (mv ? 11 : [0, 4.5, 7, 11][k]); const u = P.userData.part;
      if (sit) { u.legL.rotation.x = u.legR.rotation.x = -1.45; u.armL.rotation.x = u.armR.rotation.x = -0.75; } else { P.userData.walk(ph, mv ? 0.7 : [0, 0.4, 0.62, 0.95][k]); P.position.y = Math.abs(Math.sin(ph)) * (mv ? 0.05 : [0, 0.02, 0.05, 0.12][k]); } chair.position.set(PX[0], -0.08, 1.35); chair.visible = k === 0; chair.rotation.y = 0.15;
      const h = BMR * ACT[k] * K; L1.set('×' + ACT[k] + '＝' + num(BMR * ACT[k]) + 'kcal'); L1.at(PX[k], h + (k ? 0.12 : 0.24), -0.35); L1.show = s.st > 0.6; L2.at(PX[k] + (k > 1 ? 1.35 : -1.35), lerp(BMR * K, h, 0.5) - 0.3, 0.1); L2.show = s.st > 1;
    };
  },
});
