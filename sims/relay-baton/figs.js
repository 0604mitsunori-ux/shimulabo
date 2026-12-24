// リレーのバトンパス：解説の中の3D図解。数字はページの計算（window.RB）と日本陸連の競技規則のもの
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { person } from '../../assets/three/kit3d.js';
const RB = window.RB, lerp = (a, b, k) => a + (b - a) * k, clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), ez = k => 1 - Math.pow(1 - clamp(k), 3);
const box = (w, h, d) => new THREE.BoxGeometry(w, h, d), BLUE = 0x2f6fd0, ORG = 0xf08a24, RED = 0xe5322d;
const P = RB.PRE[2], RA = RB.mk(P.V, P.U, P.D), BT = RB.best(P, P.U, RA, 1.4), Q0 = RB.one(P, P.U, RA, BT.M, 1.4, 'run');   // 陸上の選手・ゾーン30m
// 走る人（左から右へ）。run(歩いたきょり, 速さの割合)
function man(s, color, x = 0, z = 0) { const o = new THREE.Group(), g = person({ h: 1.75, shirt: color, pants: 0x27364a }); g.rotation.y = Math.PI / 2; o.add(g); o.position.set(x, 0, z); s.scene.add(o); const p = g.userData.part; o.run = (d, k) => { g.userData.walk(d * 1.45, .15 + .8 * k); g.rotation.z = -.16 * k; for (const a of [p.armL, p.armR]) a.scale.y = lerp(1, .8, k); }; o.p = p; return o; }

// ① ゾーンは速さをそろえる場所：30mの上に、2人の速さの柱
figure('fig3d-1', { bg: 0xe9f1ea, size: 20, hemi: 1.6, cam: { tgt: [14.2, 3.4, 1.2], dist: 32, th: -.56, ph: .3 }, swing: .08,
  steps: [{ b: '前の走者', note: '前の走者（青）は、速いままゾーンに入ってきます。柱の高さが速さです。' }, { b: '次の走者', note: '次の走者（オレンジ）は、ゾーンの入口に止まっていて、走り出してからだんだん速くなります。' }, { b: '渡す所', note: '2人の速さがそろうのは、ゾーンの後ろのほう。ここで渡すと、バトンの速さがほとんど落ちません。' }], auto: 5,
  build(s) {
    add(s, box(38, .3, 15), 0xc06a4c, [15, -.17, 1.8]).castShadow = false; for (const z of [-4, 4]) add(s, box(38, .02, .14), 0xffffff, [15, .0, z]);
    const zn = add(s, box(30, .03, 7.8), mat(0xffd23c, { transparent: true, opacity: .55 }), [15, .005, 0]); zn.castShadow = false; for (const [x, c] of [[0, 0xe0a400], [20, 0xffffff], [30, 0xe0a400]]) add(s, box(.3, .05, 7.8), c, [x, .02, 0]);
    s.label('入口 0m', [0, -1.6, 9.2]); s.label('出口 30m', [30, -1.6, 9.2]);
    const q = Q0, e = q.ev[0], HV = .82, N = 10, A = [], B = [], vAt = (i, x) => { const S = q.S[i], X = x - P.zone[0]; let j = 0; while (j < S.length - 1 && S[j] < X) j++; return q.W[i][j]; }, s1 = e.s1 + P.zone[0];
    for (let i = 0; i < N; i++) { const x = 1.5 + i * 3, a = add(s, box(1.9, 1, 1.9), BLUE, [x, 0, -2]), b = add(s, box(1.9, 1, 1.9), ORG, [x, 0, 1.6]); a.h = x < s1 ? vAt(0, x) * HV : 0; b.h = vAt(1, x) * HV; a.x = b.x = x; A.push(a); B.push(b); }
    const ma = man(s, BLUE), mb = man(s, ORG), bt = add(s, new THREE.CylinderGeometry(.3, .3, 3, 18), RED); bt.rotation.z = 1.2; const l1 = s.label('前の走者 約' + P.U.toFixed(1) + 'm/秒', [5, 9.2, -2]), l2 = s.label('だんだん速くなる', [6, 7.4, 1.6]), l3 = s.label('ここで渡す', [s1, 11.2, 0], { acc: 1 }); ma.scale.setScalar(2.1); mb.scale.setScalar(2.1);
    const set = (m, k) => { const h = Math.max(.001, m.h * k); m.scale.y = h; m.position.y = h / 2; m.visible = h > .01; };
    return t => { const k = s.st, st = s.step; A.forEach((m, i) => set(m, ez((st ? 9 : k * 1.6) - i * .09))); B.forEach((m, i) => { set(m, st < 1 ? 0 : ez((st > 1 ? 9 : k * 1.4) - i * .16)); const hot = st === 2 && Math.abs(m.x - s1) < 3; m.material.emissive.set(hot ? 0x5a2a00 : 0); }); A.forEach(m => m.material.emissive.set(st === 2 && Math.abs(m.x - s1) < 3 ? 0x0c2c60 : 0));
      l1.show = st !== 1; l2.show = st === 1; l3.show = st === 2; const tt = (s.st * .7) % (e.t2 - e.t0 + .35), i = clamp(Math.round((e.t0 + tt) / .02), 0, q.n - 1), xa = q.S[0][i] + P.zone[0], xb = q.S[1][i] + P.zone[0]; ma.position.set(xa, 0, 7.6); mb.position.set(xb, 0, 5.4);
      ma.visible = xa > -4 && xa < 34; mb.visible = st > 0; ma.run(xa, q.W[0][i] / P.V); mb.run(xb, q.W[1][i] / P.V); bt.visible = st === 2; bt.position.set(s1, 9.6 + Math.sin(t * 3) * .15, 0); };
  } });

// ② おそすぎ・ぴったり・はやすぎ
const MS = [BT.M * .42, BT.M, BT.M * 1.4], QS = MS.map(m => RB.one(P, P.U, RA, m, 1.4, 'run'));
figure('fig3d-2', { bg: 0xf4ece0, size: 18, hemi: 1.6, cam: { tgt: [0, 1.15, 0], dist: 11.6, th: .16, ph: .19 }, swing: .06,
  steps: [{ b: 'おそすぎ', note: '目印が近いと、走り出すのがおそくなります。すぐ追いつかれて、つまってしまいます。地面が赤い所は、バトンがおそくなった所です。' }, { b: 'ぴったり', note: '次の走者が速くなったところで追いつき、うでをのばして渡せます。バトンの速さは、ほとんど落ちません。' }, { b: 'はやすぎ', note: '目印が遠いと、早く出すぎます。うでをのばしても届かず、次の走者がおそくなって待つことになります。' }], auto: 7,
  build(s) {
    const X0 = -20, L = 60; add(s, box(64, .3, 6), 0xc06a4c, [12, -.17, 0]).castShadow = false; for (const z of [-2, 2]) add(s, box(64, .02, .12), 0xffffff, [12, .0, z]); const zn = add(s, box(30, .03, 3.9), mat(0xffd23c, { transparent: true, opacity: .5 }), [15, .004, 0]); zn.castShadow = false; for (const x of [0, 30]) add(s, box(.25, .05, 4), 0xe0a400, [x, .02, 0]);
    const N = 100, im = new THREE.InstancedMesh(box(.56, .06, 1), new THREE.MeshStandardMaterial({ roughness: .8 }), N), M = new THREE.Matrix4(), c = new THREE.Color(); im.frustumCulled = false; s.scene.add(im); const hot = r => r < .5 ? 0xd7263d : r < .68 ? 0xf0702a : r < .82 ? 0xf9b233 : r < .92 ? 0xa6c94a : 0x25b36b;
    const mk = add(s, new THREE.ConeGeometry(.4, .9, 18), 0xff2f92, [0, .5, 1.3]), lm = s.label('目印', [0, 1.1, 1.3]), a = man(s, BLUE), b = man(s, ORG), bt = add(s, new THREE.CylinderGeometry(.07, .07, .8, 14), RED), lr = s.label('', [0, 0, 0], { acc: 1, pri: 3 }); s.label('ゾーンの入口', [0, -.35, 2.6]); s.label('ゾーンの出口', [30, -.35, 2.6]); let cur = -1; const bz = .55;
    return () => { const i = s.step, q = QS[i], e = q.ev[0], z = P.zone[0], ta = e.t0 - .3, tb = Math.min(q.T, e.t2 + 1.5), pre = e.t1 - ta, T0 = (s.st * .62) % (tb - ta + 1.1), T = Math.min(tb, ta + T0), k = clamp(Math.round(T / .02), 0, q.n - 1), xa = q.S[0][k] + z, xb = q.S[1][k] + z; if (cur !== i) { cur = i; mk.position.x = -MS[i]; lm.at(-MS[i], 1.2, 1.3); for (let n = 0; n < N; n++) { const x = X0 + n * .6; let j = 0; while (j < q.n - 1 && q.B[j] + z < x) j++; M.makeTranslation(x, .035, 0); im.setMatrixAt(n, M); im.setColorAt(n, c.set(hot(q.G[j] / P.U))); } im.instanceMatrix.needsUpdate = im.instanceColor.needsUpdate = true; }
      im.count = clamp(Math.floor((q.B[k] + z - X0) / .6), 0, N); a.position.set(xa, 0, -bz + .3); b.position.set(xb, 0, bz - .3 + .2); a.visible = xa < 41; a.run(xa, q.W[0][k] / P.V); b.run(xb, q.W[1][k] / P.V);
      const u = clamp((T - e.t1) / (e.t2 - e.t1)); if (u < 1) a.p.armR.rotation.x = -1.15; else b.p.armR.rotation.x = -1.15; const near = T > e.t1 - .3 && T < e.t2 + .2; if (near || (i === 2 && T > e.t1 - 1.3 && T < e.t1)) { a.p.armR.rotation.x = -1.45; if (near) b.p.armL.rotation.x = 1.35; } bt.position.set(u > 0 && u < 1 ? (xa + xb) / 2 : u >= 1 ? xb + .5 : xa + .5, near ? 1.35 : 1.22, u >= 1 ? .3 : .0); bt.rotation.z = near ? 1.45 : .6;
      lr.set(T < e.t0 ? '目印へ走る' : T < e.t1 ? (i === 2 && T > e.t1 - 1.4 ? '届かない！' : 'あいだ ' + (xb - xa).toFixed(1) + 'm') : ['つまった', 'ぴったり！', 'やっと渡せた'][i]); lr.at((xa + xb) / 2 < xb - 4 ? xb - 4 : (xa + xb) / 2, 2.75, 0); const fx = xb - Math.min(xb - xa, 9) * .5; if (Math.abs(fx - s.goal.tgt.x) > 6) s.cam.tgt.x = fx; s.goal.tgt.x = fx; s.cam.tgt.x += (fx - s.cam.tgt.x) * .35; };
  } });

// ③ 階段スタート：同じ1周でも、外がわのレーンは長い
const LW = 1.22, dL = n => n < 2 ? 0 : 2 * Math.PI * (LW * (n - 1) + .2 - .3);   // 1レーンとの長さの差（m）
figure('fig3d-3', { bg: 0xdfeadb, size: 9, hemi: 1.6, cam: { tgt: [.3, 0, .1], dist: 15.2, th: 0, ph: .92 }, swing: .08,
  steps: [{ b: '同じ線から', note: '全員が同じ線からスタートして、同じきょりを走ると、外がわの人はゴールの手前で止まってしまいます。1周が長いからです。' }, { b: '前にずらす', note: '外がわのレーンほど、スタートを前にずらします。すると、全員がゴールの線で同じきょりになります。' }], auto: 9,
  build(s) {
    // 形は模式図：直線をちぢめ、レーンの幅を大きくしている。ずらす長さは「1周の長さの差」と同じ割合で描く
    const HL = 2.7, R0 = 1.35, W = .62, C = [0xd9483b, 0x2f6fd0, 0x1f9d63, 0x7a52c7], rn = n => R0 + W * (n + .5), lap = n => 4 * HL + 2 * Math.PI * rn(n), pt = (n, d) => { const r = rn(n), a = Math.PI * r; d = ((d % lap(n)) + lap(n)) % lap(n); if (d < a) { const q = d / r; return [HL + r * Math.sin(q), r * Math.cos(q)]; } d -= a; if (d < 2 * HL) return [HL - d, -r]; d -= 2 * HL; if (d < a) { const q = d / r; return [-HL - r * Math.sin(q), -r * Math.cos(q)]; } d -= a; return [-HL + d, r]; };
    add(s, box(15, .3, 10.5), 0x86b56c, [0, -.2, 0]).castShadow = false; const sh = r => { const p = new THREE.Shape(); p.absarc(HL, 0, r, -Math.PI / 2, Math.PI / 2); p.absarc(-HL, 0, r, Math.PI / 2, Math.PI * 1.5); return p; }, o = sh(R0 + W * 4); o.holes.push(sh(R0)); const tk = new THREE.Mesh(new THREE.ShapeGeometry(o, 48), mat(0xc06a4c)); tk.rotation.x = -Math.PI / 2; tk.position.y = -.03; tk.receiveShadow = true; s.scene.add(tk);
    for (let i = 0; i <= 4; i++) { const r = R0 + W * i, q = sh(r + .02); q.holes.push(sh(r - .02)); const m = new THREE.Mesh(new THREE.ShapeGeometry(q, 48), new THREE.MeshBasicMaterial({ color: 0xffffff })); m.rotation.x = -Math.PI / 2; m.position.y = -.02; s.scene.add(m); } add(s, box(.07, .03, W * 4), 0xffffff, [HL, -.01, R0 + W * 2]);
    const N = 150, im = C.map(c => { const m = new THREE.InstancedMesh(new THREE.SphereGeometry(.085, 8, 6), mat(c), N); m.frustumCulled = false; s.scene.add(m); return m; }), hd = C.map(c => { const g = new THREE.Group(); add(s, new THREE.CapsuleGeometry(.12, .26, 5, 14), c, [0, .28, 0], g); add(s, new THREE.SphereGeometry(.12, 18, 14), 0xf0c39d, [0, .62, 0], g); s.scene.add(g); return g; }), M = new THREE.Matrix4();
    s.label('ゴールの線', [HL, 0, R0 + W * 4 + .55]); const lb = [1, 2, 3, 4].map(n => s.label('', [0, 0, 0], { acc: n === 4 ? 1 : 0 })); const sg = C.map(c => add(s, box(.09, .05, W * .9), c));
    return () => { const st = s.step, k = clamp((s.st - .6) / 4.6), e = k * k * (3 - 2 * k); C.forEach((c, n) => { const of = st ? lap(n) - lap(0) : 0, d = lap(0) * e; let u = 0; for (let i = 0; i < N; i++) { const x = i / N * lap(0); if (x > d) break; const p = pt(n, of + x); M.makeTranslation(p[0], .06, p[1]); im[n].setMatrixAt(u++, M); } im[n].count = u; im[n].instanceMatrix.needsUpdate = true; const p = pt(n, of + d); hd[n].position.set(p[0], 0, p[1]); const a = pt(n, of), b = pt(n, of + .05); sg[n].position.set(a[0], .02, a[1]); sg[n].rotation.y = -Math.atan2(b[1] - a[1], b[0] - a[0]);
        const l = lb[n]; l.show = st ? n > 0 : k >= 1; l.set(st ? (n + 1) + 'レーン ' + dL(n + 1).toFixed(2) + 'm前' : n ? 'あと ' + dL(n + 1).toFixed(2) + 'm' : 'ゴール'); const z = st ? pt(n, of) : p, q = st ? [[0, 0], [1.5, .75], [1.35, -.35], [.2, -.75]][n] : [0, 0]; l.at(z[0] + q[0], st ? .1 : .75, z[1] + q[1]); }); };
  } });
