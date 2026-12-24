// 振り子の実験：解説の3D図解（重さ・振れ幅・長さを1つだけ変えて、同時にふる）。1往復の時間はページと同じ T=2π√(L÷9.8)、実際の速さで動く
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const S = 2.7, H = 3.55, X = [-2.05, 0, 2.05], T = L => 2 * Math.PI * Math.sqrt(L / 9.8), rad = d => d * Math.PI / 180;
const CASE = [
  [[10, 50, 20], [30, 50, 20], [50, 50, 20]],     // [重さg, 長さcm, 振れ幅°]
  [[30, 50, 10], [30, 50, 20], [30, 50, 30]],
  [[30, 25, 20], [30, 50, 20], [30, 100, 20]],
];
figure('fig3d-1', {
  bg: 0xe6eef3, fov: 32, size: 6, swing: 0.12, phMin: 0, cam: { tgt: [0, 1.95, 0], dist: 9.1, th: 0.2, ph: 0.12 }, auto: 9,
  steps: [
    { b: '重さ', note: '重さだけを変えました。10gも50gも、ぴったりそろってふれます。1往復の時間は変わりません。' },
    { b: '振れ幅', note: '振れ幅だけを変えました。大きくふると、長い道のりを速く動きます。だから、1往復の時間は変わりません。' },
    { b: '長さ', note: '長さを変えたときだけ、そろいません。長いほどゆっくりで、4倍の長さ（25cm→100cm）だと時間は2倍です。' },
  ],
  build(s) {
    ground(s, { r: 5.2, color: 0xd5e0e6, edge: 0xb7c7d0 }); const wood = mat(0xb98a5a, { roughness: 0.55 });
    add(s, rbox(6.6, 0.2, 0.3, 0.05), wood, [0, H + 0.1, 0]); for (const x of [-3.15, 3.15]) { add(s, rbox(0.2, H + 0.1, 0.26, 0.04), wood, [x, H / 2, 0]); add(s, rbox(0.34, 0.12, 1.5, 0.04), wood, [x, 0.06, 0]); }
    const C = [0x3aa0c9, 0xe0913a, 0xd05a6b], P = X.map((x, i) => {
      const g = new THREE.Group(); g.position.set(x, H, 0); s.scene.add(g); add(s, new THREE.SphereGeometry(0.05, 14, 10), 0x37474f, [x, H, 0]);
      const st = add(s, new THREE.CylinderGeometry(0.013, 0.013, 1, 8), 0x4a5a64, [0, 0, 0], g), b = add(s, new THREE.SphereGeometry(1, 32, 24), mat(C[i], { roughness: 0.3, metalness: 0.2 }), [0, 0, 0], g);
      const arc = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: C[i], transparent: true, opacity: 0.9 })); arc.position.set(x, H, -0.02); arc.frustumCulled = false; s.scene.add(arc);
      const mid = new THREE.Line(new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(), new THREE.Vector3(0, -1, 0)]), new THREE.LineDashedMaterial({ color: 0x8fa3ae, dashSize: 0.05, gapSize: 0.04 })); mid.computeLineDistances(); mid.position.set(x, H, -0.03); s.scene.add(mid);
      return { g, st, b, arc, mid, L: 0.5, A: rad(20), r: 0.2, La: s.label('', [x, H + 0.28, 0], { pri: 2 }), Lb: s.label('', [x, 0.02, 0.6], { acc: true }) };
    });
    if (s.mobile) s.label('1往復の時間', [0, -0.45, 0.9], { dk: true });
    let last = -1;
    return (t, dt) => {
      const i = s.step, now = Math.max(0, s.st - 0.9), k = Math.min(1, dt * 7);
      P.forEach((p, j) => {
        const [m, cm, deg] = CASE[i][j], per = T(cm / 100); if (last !== i) { p.La.set([m + 'g', deg + '°', cm + 'cm'][i]); }
        p.L += (cm / 100 - p.L) * k; p.A += (rad(deg) - p.A) * k; p.r += (0.078 * Math.cbrt(m) - p.r) * k;
        const l = p.L * S; p.st.scale.y = l; p.st.position.y = -l / 2; p.b.position.y = -l; p.b.scale.setScalar(p.r); p.mid.scale.y = l + 0.35;
        p.g.rotation.z = p.A * Math.cos(2 * Math.PI * now / per); const pts = []; for (let q = 0; q <= 24; q++) { const a = p.A * (q / 12 - 1); pts.push(new THREE.Vector3(Math.sin(a) * l, -Math.cos(a) * l, 0)); } p.arc.geometry.setFromPoints(pts);
        p.Lb.set((s.mobile ? '' : '1往復 ') + per.toFixed(2) + '秒'); p.Lb.at(X[j], 0.1, 0.7);
      }); last = i;
    };
  },
});
