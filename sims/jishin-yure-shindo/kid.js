// 地震のゆれ：部屋にいる子。ゆれを感じたら、すぐ低くなって、机の下へ（けがをする絵は作らない）
import { V3, smooth } from '../../assets/cine/core.js';
import { person, Q, clip } from '../../assets/cine/figure.js';
const sc = (P, S) => { const o = { ...P, p: P.p.map(v => v * S) }; for (const n of ['hl', 'hr', 'fl', 'fr']) o[n] = { ...P[n], t: P[n].t.map(v => v * S) }; return o; };
const L = (t, pole, q) => ({ t, pole, q: q || Q(0, 0, 0) });
// 左右の足・手の場所は、体の中心からの長さ（身長1.75mの人の寸法で書いて、背たけに合わせる）
const K = [
  { t: 0, p: [0, .955, 0], hips: [0, 0, 0], spine: [0, 0, 0], chest: [0, 0, 0], neck: [.02, 0, 0], head: [.02, .1, 0], hl: { t: [.25, .83, .05], pole: [.35, -.2, -1] }, hr: { t: [-.25, .83, .05], pole: [-.35, -.2, -1] }, fl: L([.10, .085, .02], [.12, 0, 1]), fr: L([-.10, .085, -.01], [-.12, 0, 1]) },
  { t: .22, p: [0, .74, -.03], hips: [.42, 0, 0], spine: [.22, 0, 0], chest: [.12, 0, 0], neck: [-.15, 0, 0], head: [-.2, 0, 0], hl: { t: [.20, 1.18, .40], pole: [.9, -.4, -.2] }, hr: { t: [-.20, 1.18, .40], pole: [-.9, -.4, -.2] }, fl: L([.12, .085, .22], [.14, 0, 1]), fr: L([-.12, .10, -.24], [-.14, 0, 1], Q(.4, 0, 0)) },
  { t: .55, p: [0, .46, -.10], hips: [.98, 0, 0], spine: [.28, 0, 0], chest: [.12, 0, 0], neck: [-.25, 0, 0], head: [-.4, 0, 0], hl: { t: [.24, .16, .56], pole: [.9, .1, -.5] }, hr: { t: [-.24, .34, .46], pole: [-.9, .1, -.5] }, fl: L([.13, .10, -.30], [.2, -.5, .85], Q(1.1, 0, 0)), fr: L([-.13, .09, .02], [-.2, .1, 1], Q(.5, 0, 0)) },
  { t: 1, p: [0, .315, -.16], hips: [.80, 0, 0], spine: [.34, 0, 0], chest: [.22, 0, 0], neck: [.02, 0, 0], head: [-.12, .0, 0], hl: { t: [.40, .50, .60], pole: [.9, -.5, -.1] }, hr: { t: [-.07, .80, .38], pole: [-1, -.1, .25] }, fl: L([.13, .07, -.36], [.18, -.60, .8], Q(2.2, 0, 0)), fr: L([-.13, .07, -.36], [-.18, -.60, .8], Q(2.2, 0, 0)) },
], POSE = clip(K);
// 口のはしを上げて、やわらかい顔に
const smile = H => { const g2 = (a, s) => Math.exp(-a * a / (s * s)), L = H.children.filter(o => o.isMesh), p = L[0].geometry.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i); if (z < .02) continue; const s = Math.sign(x), a = Math.abs(x), k = g2(a - .026, .0095) * g2(y - .047, .008), c = g2(a - .036, .014) * g2(y - .068, .014), m = g2(a, .012) * g2(y - .046, .010); p.setXYZ(i, x + s * (.0030 * k + .0024 * c), y + .0048 * k + .0010 * c - .0010 * m, z + .0044 * c); } p.needsUpdate = true; L[0].geometry.computeVertexNormals(); };
// 顔の下半分を短く、ほほを丸く、目を大きく（小学生くらいに）
const young = H => { const E = .088; for (const o of H.children) { if (o.isMesh) { const p = o.geometry.attributes.position; for (let i = 0; i < p.count; i++) { let x = p.getX(i), y = p.getY(i) + o.position.y, z = p.getZ(i); const ck = Math.exp(-(((y - .055) / .035) ** 2)); if (y < E) y = E - (E - y) * .74; x *= (1.03 + .07 * ck) * (1 - .20 * smooth(.058, .018, y) * (z > -.02 ? 1 : 0)); z *= 1 + .02 * ck; p.setXYZ(i, x, y - o.position.y, z); } p.needsUpdate = true; o.geometry.computeVertexNormals(); } else o.scale.multiplyScalar(1.17); } H.position.y -= .022; H.brow?.(.4); };
export class Kid {
  constructor(c, root) {
    const F = this.F = person({ h: 1.22, build: .24, skin: 0xe8b48e, headScale: 1.46, res: c.q >= 2 ? .0122 : .015, hair: { style: 'short', color: 0x2a1a12 }, wear: [{ part: 'long', color: 0xf07a24, drape: .5 }, { part: 'pants', color: 0x2a4468 }], shoe: { color: 0xf4f5f7, sole: 0xe6e9ee, accent: 0x2f7fe0 }, grips: ['relax', 'relax'] }); smile(F.head); young(F.head); root.add(F.root); this.hd = V3(); this.v = V3(); this.set({ k: 0 }, 3, .42, 0, 0);
  }
  // k=0 立っている → 1 机の下。tx=机の左はし（机が動けば、いっしょに動く）
  set(p, tx, tz, t, wob) {
    const k = p.k, F = this.F, S = F.S, P = sc(POSE(k), S), b = Math.sin(t * 1.9) * .006; P.spine = [P.spine[0] + b, wob * .4 * (1 - k), wob * (1 - k)]; P.hips = [P.hips[0], 0, -wob * .5 * (1 - k)]; F.pose(P); const w = smooth(.55, 1, k); if (w > 0) { const h = F.world('head'), q = this.v.set(-.035, .20, -.045).applyQuaternion(F.wq.head).add(h); P.hr.t = P.hr.t.map((a, i) => a + ([q.x, q.y, q.z][i] - a) * w); F.pose(P); }
    const u = smooth(0, 1, k), x = 3.62 + (tx + .60 - 3.62) * u, z = tz + .42 * (1 - smooth(.1, .8, k)); F.root.position.set(x, 0, z); F.root.rotation.y = -.75 - (Math.PI / 2 - .75) * smooth(0, .4, k); F.root.updateMatrixWorld(true); this.hd.copy(F.world('head')).applyAxisAngle(V3(0, 1, 0), F.root.rotation.y).add(F.root.position);
  }
}
