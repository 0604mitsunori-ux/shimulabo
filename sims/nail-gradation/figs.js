// グラデーションネイル：解説の3D図解（①粒が光を吸って色がまざる ②磁石で粒の向きがそろう ③膜の厚さで色が変わる）
import { THREE, figure, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import * as P from './pigment.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); }, V = (x, y, z) => new THREE.Vector3(x, y, z);
let sd = 11; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), UP = V(0, 1, 0), C = new THREE.Color(), O = V(0, 0, 0), S1 = V(1, 1, 1);
const add = (p, g, m, x = 0, y = 0, z = 0, sh = true) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = sh; p.add(o); return o; };
const flat = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false, ...o });
const lin = (c, r) => c.setRGB(cl(r[0]), cl(r[1]), cl(r[2]), THREE.LinearSRGBColorSpace);
const beads = (p, n, r, m, seg = 14) => { const im = new THREE.InstancedMesh(new THREE.SphereGeometry(r, seg, seg - 4), m, n); im.frustumCulled = false; for (let i = 0; i < n; i++) im.setColorAt(i, C.set(0xffffff)); p.add(im); return im; };

// ① 青い粒と黄色い粒。赤・緑・青の光の玉が入って、吸われずに残ったものだけが出てくる
figure('fig3d-1', {
  bg: 0xf6f1fa, size: 7, fov: 30, hemi: 1.7, sunI: 1.7, cam: { tgt: [0, 1.75, 0], dist: 11.8, th: .20, ph: .22 }, auto: 7,
  steps: [{ b: '①青い側', note: '青い粒ばかりの所。青い粒は赤い光をよく吸うので、青い光が多く残ります。' }, { b: '②まん中', note: '青い粒が赤い光を、黄色い粒が青い光を吸います。どちらにもあまり吸われない緑の光が、いちばん多く残ります。だから、緑がかった色です。' }, { b: '③黄色い側', note: '黄色い粒ばかりの所。青い光だけがよく吸われて、赤と緑の光が残ります。赤と緑の光が合わさると、黄色です。' }],
  ctl: [{ id: 'u', label: '見る場所', min: 0, max: 100, step: 1, val: 2, fmt: v => v < 15 ? '青い側' : v > 85 ? '黄色い側' : v + '%の所' }],
  build(s) {
    const g = s.scene, a = P.hex2lin('#2456d6'), b = P.hex2lin('#ffd91a'), W = 6.4, X = u => (u - .5) * W, col = u => P.MIX.gel(a, b, u);
    add(g, new THREE.BoxGeometry(W + .5, .34, 2.3), mat(0xf2d9d0, { roughness: .5 }), 0, -.19, 0);
    // 上の面：計算した色を、そのままならべる
    const cv = document.createElement('canvas'); cv.width = 256; cv.height = 4; const c = cv.getContext('2d'); for (let i = 0; i < 256; i++) { c.fillStyle = P.lin2hex(col(i / 255)); c.fillRect(i, 0, 1, 4); } const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace;
    const top = add(g, new THREE.BoxGeometry(W, .05, .62), flat(0xffffff, { map: tx }), 0, 1.43, -.70, false);
    const box = add(g, new THREE.BoxGeometry(W, 1.42, 2.0), new THREE.MeshPhysicalMaterial({ color: 0xffffff, transparent: true, opacity: .16, roughness: .1, depthWrite: false }), 0, .71, 0, false); box.renderOrder = 3;
    const ed = new THREE.LineSegments(new THREE.EdgesGeometry(box.geometry), new THREE.LineBasicMaterial({ color: 0x9a86b4, transparent: true, opacity: .55 })); ed.position.copy(box.position); g.add(ed);
    const N = 640, im = beads(g, N, .078, mat(0xffffff, { roughness: .38 })), ca = new THREE.Color('#2456d6'), cb = new THREE.Color('#ffd91a'), pts = []; im.castShadow = true; for (let i = 0; i < N; i++) { const u = R(), y = .1 + R() * 1.22, z = (R() - .5) * 1.8; pts.push([X(u), y, z]); im.setMatrixAt(i, M4.makeTranslation(X(u), y, z)); im.setColorAt(i, R() < u ? cb : ca); }
    // 光の玉（赤・緑・青）
    const L = 72, li = beads(g, L, .085, flat(0xffffff)), K = [new THREE.Color(1, .10, .10), new THREE.Color(.05, .82, .20), new THREE.Color(.12, .30, 1)], ph = Array.from({ length: L }, (_, i) => ({ k: i % 3, t: -i / L * 3.2, z: 0, x: 0, dead: 0 })); ph.forEach((p, i) => li.setColorAt(i, K[p.k])); li.instanceColor.needsUpdate = true;
    // 残った光の量の柱
    const G = new THREE.Group(); G.scale.setScalar(1.25); g.add(G); const bar = K.map((k, i) => { const o = add(G, new THREE.CylinderGeometry(.13, .13, 1, 28), flat(k), (i - 1) * .42, 0, 0, false); o.geometry.translate(0, .5, 0); return o; }); const ball = add(G, new THREE.SphereGeometry(.34, 40, 28), mat(0xffffff, { roughness: .25 }), 1.12, .36, 0), fr = add(G, new THREE.BoxGeometry(1.30, .03, .34), mat(0xffffff), 0, 0, 0, false);
    const l1 = s.label('残って出てくる光', [0, 1.62, 0], { obj: G, acc: true }), l2 = s.label('', [1.12, .74, 0], { obj: G, dk: true, pri: 2 }); s.label('ジェル（大きくした図）', [-2.2, -.35, 1.2]); const l3 = s.label('白い光＝赤・緑・青', [0, 0, 0]);
    let u = .02; const T = [2, 50, 98]; s.onStep = i => { s.v.u = T[i]; const e = s.box.querySelector('input'); if (e) { e.value = T[i]; e.closest('.fig3d-ctl').querySelector('b').textContent = i === 0 ? '青い側' : i === 1 ? '50%の所' : '黄色い側'; } };
    return (t, dt) => {
      u += (s.v.u / 100 - u) * (1 - Math.exp(-5 * (dt || .1))); const r = col(u), mx = Math.max(...r), x0 = X(cl(u, .05, .95));
      G.position.set(cl(x0 + .1, -2.3, 1.7), 2.25, -.7); bar.forEach((o, i) => { o.scale.y = Math.max(.02, r[i] * 1.55); }); lin(ball.material.color, r); l2.set('見える色：' + P.colorName(r)); l3.at(cl(x0 - 1.5, -2.7, 2.5), 3.6, .5);
      ph.forEach((p, i) => {
        p.t += (dt || 0) * .62; if (p.t > 1 || p.x === 0) { if (p.t > 1) p.t -= 1.06; p.x = x0 + (R() - .5) * .5; p.z = .55 + (R() - .5) * .5; p.dead = R() > r[p.k] / Math.max(mx, .5) * .96 ? .42 + R() * .12 : 9; p.w = [R() - .5, R() - .5, R() - .5]; }
        const k = p.t; let q = 1, x, y, z; if (k < 0) q = 0; const e = cl(k / .34), f = cl((k - .34) / .26), h = cl((k - .60) / .40); if (k < .34) { x = p.x - (1 - e) * 1.25; y = mix(3.7, 1.35, e); z = p.z + (1 - e) * .4; } else if (k < .60) { x = p.x + p.w[0] * .7 * Math.sin(f * 3.14) + f * .25; y = 1.35 - Math.sin(f * Math.PI) * (.55 + p.w[1] * .5); z = p.z + p.w[2] * .5 * Math.sin(f * 6); } else { x = p.x + .25 + h * 1.35; y = mix(1.35, 3.4, h); z = p.z + h * .3; q = 1 - sm(.82, 1, h); } if (k > p.dead) q = 1 - sm(p.dead, p.dead + .07, k);
        li.setMatrixAt(i, M4.compose(O.set(x || 0, y || 0, z || 0), Q.identity(), S1.setScalar(Math.max(.001, q))));
      }); li.instanceMatrix.needsUpdate = true;
    };
  }
});

// ② 磁石と平たい粒。棒磁石のまわりの磁力の線にそって、粒の向きがそろう
figure('fig3d-2', {
  bg: 0x14162a, size: 7, fov: 30, hemi: .9, sunI: .6, shadows: false, swing: .05, cam: { tgt: [0, 1.35, 0], dist: 11.6, th: .16, ph: .20 }, auto: 7,
  steps: [{ b: '①磁石なし', note: '粒の向きは、ばらばら。光もばらばらにはね返るので、全体がぼんやり光ります。' }, { b: '②磁石を近づける', note: '粒が、磁力の線にそって並びます。磁石の真下は、ねた粒。はなれるほど、立った粒になります。' }, { b: '③ライトで固める', note: '固まると、磁石をはなしても向きは変わりません。見る場所を動かすと、光る帯がすべるように動きます。' }],
  ctl: [{ id: 'e', label: '見る場所', min: -60, max: 60, step: 1, val: 0, fmt: v => v === 0 ? 'まん中' : (v < 0 ? '左へ' : '右へ') + Math.abs(v) + '度' }],
  build(s) {
    const g = s.scene, W = 6.6, N = s.mobile ? 520 : 760, gel = add(g, new THREE.BoxGeometry(W, .62, 2.1), new THREE.MeshPhysicalMaterial({ color: 0x6fc7d8, transparent: true, opacity: .13, roughness: .05, depthWrite: false }), 0, .31, 0, false); gel.renderOrder = 3; const ed = new THREE.LineSegments(new THREE.EdgesGeometry(gel.geometry), new THREE.LineBasicMaterial({ color: 0x86c9da, transparent: true, opacity: .5 })); ed.position.copy(gel.position); g.add(ed); add(g, new THREE.BoxGeometry(W + .4, .20, 2.4), mat(0x2b2d47, { roughness: .6 }), 0, -.12, 0, false);
    const fg = new THREE.CylinderGeometry(.10, .10, .012, 18), im = new THREE.InstancedMesh(fg, flat(0xffffff), N); im.frustumCulled = false; g.add(im); const f = []; for (let i = 0; i < N; i++) { const p = V((R() - .5) * (W - .3), .06 + R() * .5, (R() - .5) * 1.9), rn = V(R() - .5, (R() - .5) * 1.2, R() - .5).normalize(); f.push({ p, r: new THREE.Quaternion().setFromUnitVectors(UP, rn), a: new THREE.Quaternion(), q: new THREE.Quaternion(), d: R() * .5 }); im.setColorAt(i, C.set(0xffffff)); }
    // 磁場：棒磁石を、両はしの2つの極に置きかえる
    const HY = 1.62, LP = .95, B = p => { const o = V(0, 0, 0); for (const [x, k] of [[LP, 1], [-LP, -1]]) { const d = V(p.x - x, p.y - HY, 0), r = d.length(); o.addScaledVector(d, k / (r * r * r)); } return o; };
    for (const q of f) { const b = B(q.p).normalize(), n = V(0, 1, 0).addScaledVector(b, -b.y); if (n.length() < 1e-3) n.set(1, 0, 0); n.normalize(); if (n.y < 0) n.negate(); n.z += (R() - .5) * .10; n.x += (R() - .5) * .06; n.normalize(); q.a.setFromUnitVectors(UP, n); q.q.copy(q.r); }
    const mg = new THREE.Group(); g.add(mg); add(mg, new THREE.BoxGeometry(LP + .12, .36, .62), mat(0xe8506a, { roughness: .35 }), (LP + .12) / 2, 0, 0, false); add(mg, new THREE.BoxGeometry(LP + .12, .36, .62), mat(0xf4f4f8, { roughness: .35 }), -(LP + .12) / 2, 0, 0, false); const lm = s.label('磁石', [0, .30, 0], { obj: mg, acc: true });
    // 磁力の線
    const FL = new THREE.Group(); g.add(FL); const fm = flat(0xffd27a, { transparent: true, opacity: 0 }); for (const a0 of [-.35, -.62, -.92, -1.25, -1.62]) { const p = V(LP + Math.cos(a0) * .16, HY + Math.sin(a0) * .16, 0), pt = [p.clone()]; for (let i = 0; i < 900; i++) { const b = B(p).normalize(); p.addScaledVector(b, .02); pt.push(p.clone()); if (Math.hypot(p.x + LP, p.y - HY) < .16 || Math.abs(p.x) > 4.2 || p.y < -.0) break; } if (pt.length > 8) for (const z of [-.75, .0, .75]) { const cr = new THREE.CatmullRomCurve3(pt.filter((_, i) => i % 5 === 0).map(q => q.clone().setZ(z))); const o = new THREE.Mesh(new THREE.TubeGeometry(cr, 80, .014, 6), fm); FL.add(o); if (Math.abs(pt[pt.length - 1].x + LP) > .3) { const m = o.clone(); m.scale.x = -1; FL.add(m); } } }
    const lf = s.label('磁力の線', [1.75, 1.25, .75], { dk: true });
    // 光・目・固めるライト
    const sunL = arrow(0xfff1c9, .05); g.add(sunL); if (sunL.set) sunL.set(V(-1.7, 3.5, 0), V(-1.7, 2.5, 0)); const ll = s.label('光', [-1.7, 3.55, 0], { dk: true }); const eye = new THREE.Group(); add(eye, new THREE.SphereGeometry(.26, 32, 24), mat(0xffffff, { roughness: .2 }), 0, 0, 0, false); add(eye, new THREE.SphereGeometry(.15, 28, 20), mat(0x4b7fc4, { roughness: .2 }), 0, 0, .15, false); add(eye, new THREE.SphereGeometry(.085, 20, 14), mat(0x101018, { roughness: .1 }), 0, 0, .235, false); g.add(eye); s.label('見る人', [0, .28, 0], { obj: eye });
    const led = new THREE.Group(); g.add(led); for (let i = 0; i < 9; i++) add(led, new THREE.SphereGeometry(.07, 14, 10), flat(0xc3a4ff), -2.8 + i * .7, 2.1, -1.3, false); const pl = new THREE.PointLight(0x9a6bff, 0, 9); pl.position.set(0, 2, -.6); g.add(pl); const Lz = s.label('ライト', [2.2, 2.2, -1.3], { dk: true });
    const ray = add(g, new THREE.CylinderGeometry(.012, .012, 1, 8), flat(0xbfefff, { transparent: true, opacity: .55 }), 0, 0, 0, false), sh0 = V(.35, .45, .82).normalize(), dv = V(0, 0, 0); let e = 0, near = 0, al = 0, bx = 0; const Ld = V(0, 1, 0), Ed = V(0, 1, 0), H = V(0, 1, 0), n = V(0, 1, 0), base = new THREE.Color(.10, .22, .30), hi = new THREE.Color(.80, 1.0, 1.0);
    return (t, dt) => {
      const st = s.step, d = dt || .06, tm = s.st; near += ((st === 1 ? 1 : 0) - near) * (1 - Math.exp(-4 * d)); const want = st === 0 ? 0 : 1; al += (want - al) * (1 - Math.exp(-(want ? 2.6 : 4) * d));
      mg.position.set(0, mix(4.6, HY, near), 0); mg.visible = near > .03; lm.show = near > .4; fm.opacity = .75 * near; FL.visible = near > .05; lf.show = near > .7; const glow = st === 2 ? sm(.1, .5, tm) * (1 - sm(1.5, 2.1, tm)) : 0; led.visible = glow > .02; Lz.show = glow > .3; pl.intensity = glow * 30; ll.show = near < .3; sunL.visible = near < .3;
      const auto = st === 2 && s.v.e === 0 && !s.reduced ? Math.sin(Math.max(0, tm - 2.2) * 1.3) * 42 : 0; const te = (s.v.e || auto) * Math.PI / 180; e += (te - e) * (1 - Math.exp(-6 * d)); Ed.set(Math.sin(e), Math.cos(e), .0); eye.position.set(Math.sin(e) * 3.1, .25 + Math.cos(e) * 3.0, .9); eye.lookAt(0, .3, 5.2);
      H.copy(Ld).add(Ed).normalize(); let sw = 0, sx = 0;
      for (let i = 0; i < N; i++) { const q = f[i], k = sm(q.d * .5, .6 + q.d * .4, al); q.q.slerpQuaternions(q.r, q.a, k); M4.compose(q.p, q.q, S1.setScalar(1)); im.setMatrixAt(i, M4); n.copy(UP).applyQuaternion(q.q); const w = Math.pow(Math.abs(n.dot(H)), 60); sw += w; sx += w * q.p.x; C.copy(base).multiplyScalar(.35 + 1.25 * Math.abs(n.dot(sh0))).lerp(hi, cl(w * 1.15)); C.r += glow * .18; C.b += glow * .30; im.setColorAt(i, C); } im.instanceMatrix.needsUpdate = true; im.instanceColor.needsUpdate = true;
      bx += ((sw > .5 ? sx / sw : 0) - bx) * (1 - Math.exp(-6 * d)); dv.set(bx, .45, .4).sub(eye.position); const L = dv.length() - .3; ray.visible = al > .6; ray.scale.y = L; ray.position.copy(eye.position).addScaledVector(dv.normalize(), .3 + L / 2); ray.quaternion.setFromUnitVectors(UP, dv);
    };
  }
});

// ③ うすい膜。上の面と下の面ではね返った2つの波が、厚さによって強め合ったり、弱め合ったりする
const N2 = 2.45;   // このページのオーロラの膜（設定）。pigment.js の film() と同じ
figure('fig3d-3', {
  bg: 0x121428, size: 7, fov: 30, hemi: 1.0, sunI: .9, shadows: false, swing: .10, cam: { tgt: [.05, 2.35, 0], dist: 14.0, th: .30, ph: .13 }, auto: 7,
  steps: [{ b: '①うすい', note: '厚さ50nm。赤・緑・青の光が、どれも強め合います。ぜんぶの色がそろうので、白っぽい銀色です。' }, { b: '②少し厚い', note: '厚さ130nm。青い光は強め合い、赤い光は弱め合います。だから、青く見えます。' }, { b: '③もっと厚い', note: '厚さ180nm。赤と緑の光は強め合い、青い光は弱め合います。赤と緑の光が合わさって、黄色に見えます。' }],
  ctl: [{ id: 'd', label: '膜の厚さ', min: 40, max: 300, step: 2, val: 50, fmt: v => v + 'nm' }],
  build(s) {
    const g = s.scene, LX = [-1.75, 0, 1.75], WL = [620, 535, 450], NM = ['赤', '緑', '青'], K = [new THREE.Color(1, .22, .20), new THREE.Color(.15, .92, .35), new THREE.Color(.28, .48, 1)];
    add(g, new THREE.BoxGeometry(6.2, .26, 2.0), mat(0x2b2d47, { roughness: .6 }), 0, -.75, 0, false);
    const fl = add(g, new THREE.BoxGeometry(5.8, 1, 1.7), new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .12, transparent: true, opacity: .55, clearcoat: 1 }), 0, 0, 0, false), sk = add(g, new THREE.BoxGeometry(5.8, .03, 1.7), flat(0xffffff), 0, 0, 0, false); s.label('うすい膜（とても大きくした図）', [-1.6, -.62, 1.0], { dk: true });
    const n = 46, w1 = beads(g, n * 3, .045, flat(0xffffff), 10), w2 = beads(g, n * 3, .045, flat(0xffffff), 10), m = 70, su = beads(g, m * 3, .075, flat(0xffffff), 12);
    for (let j = 0; j < 3; j++) { for (let i = 0; i < n; i++) { w1.setColorAt(j * n + i, C.copy(K[j]).lerp(new THREE.Color(1, 1, 1), .62)); w2.setColorAt(j * n + i, C.copy(K[j]).multiplyScalar(.62)); } for (let i = 0; i < m; i++) su.setColorAt(j * m + i, K[j]); }
    const la = LX.map((x, j) => s.label('', [x, 5.0, 0], { pri: 3 })); s.label('上の面と下の面からの波', [-3.75, 1.35, 0], { dk: true }); s.label('重なった波', [-3.35, 3.7, 0], { dk: true });
    const ball = add(g, new THREE.SphereGeometry(.52, 48, 32), mat(0xffffff, { roughness: .3 }), 3.55, 2.3, 0, false), lb = s.label('', [3.55, 2.95, 0], { acc: true, pri: 4 });
    let d = 50; const T = [50, 130, 180]; s.onStep = i => { s.v.d = T[i]; const e = s.box.querySelector('input'); if (e) { e.value = T[i]; e.closest('.fig3d-ctl').querySelector('b').textContent = T[i] + 'nm'; } };
    return (t, dt) => {
      d += (s.v.d - d) * (1 - Math.exp(-4 * (dt || .1))); const h = d / 300 * 1.0 + .06; fl.scale.y = h; fl.position.y = -.60 + h / 2; const y0 = -.60 + h; sk.position.y = y0 + .015;
      const c = P.film(d, 1), r = c.map(v => v * 4.3); lin(sk.material.color, r); lin(ball.material.color, r); lb.set('見える色：' + P.colorName(r));
      WL.forEach((wl, j) => { const de = 4 * Math.PI * N2 * d / wl + Math.PI, A = .30, q = 7.2, am = Math.abs(Math.cos(de / 2)); la[j].set(NM[j] + '：' + (am > .8 ? '強め合う' : am > .42 ? '中くらい' : '弱め合う'));
        for (let i = 0; i < n; i++) { const y = i / (n - 1) * 1.95, p = y * q - t * 3.4, e = sm(0, .12, y); w1.setMatrixAt(j * n + i, M4.makeTranslation(LX[j] - .0 + A * Math.sin(p), y0 + .1 + y, .16)); w2.setMatrixAt(j * n + i, M4.makeTranslation(LX[j] + A * Math.sin(p + de), y0 + .1 + y, -.16)); }
        for (let i = 0; i < m; i++) { const y = 2.45 + i / (m - 1) * 2.2, p = y * q - t * 3.4, z = .28 + .72 * am; su.setMatrixAt(j * m + i, M4.compose(O.set(LX[j] + A * (Math.sin(p) + Math.sin(p + de)), y0 + .1 + y, 0), Q.identity(), S1.setScalar(z))); su.setColorAt(j * m + i, C.copy(K[j]).multiplyScalar(.30 + .85 * am)); } }); w1.instanceMatrix.needsUpdate = w2.instanceMatrix.needsUpdate = su.instanceMatrix.needsUpdate = su.instanceColor.needsUpdate = true;
    };
  }
});
