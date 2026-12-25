// 紙飛行機になって飛ぶ：解説の3D図解（1 三つの力／2 失速／3 上昇気流）。うく力の大きさは、上のシミュレーターと同じ式（flight.js）
import { THREE, figure, flow, ground, add, mat } from '../../assets/three/fig3d.js';
const F = await import('./flight.js' + new URL(import.meta.url).search), N = F.FOLDS.normal, V3 = (x, y, z) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, k) => a + (b - a) * k, R = Math.PI / 180, sm = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
const GL = Math.atan(1 / N.LD), A0 = Math.asin(1) && (() => { let a = 0; while (F.coef(N, a)[0] < N.cl && a < .5) a += .0005; return a; })();   // すべりおりる角度・そのときの羽の角度
// 紙飛行機（先が +x）。10cm=1 の大きさ
function paper(k = 1) {
  const g = new THREE.Group(), m = mat(0xfffdf6, { side: THREE.DoubleSide, roughness: .9, flatShading: true }), m2 = mat(0xf1ebdd, { side: THREE.DoubleSide, roughness: .9, flatShading: true }), tri = (P, mt) => { const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute(P.flat(), 3)); o.computeVertexNormals(); const e = new THREE.Mesh(o, mt); e.castShadow = e.receiveShadow = true; g.add(e); };
  const n = [1.5, 0, 0], q = [], ln = []; for (const s of [-1, 1]) { const a = [-1.45, .07, .95 * s], b = [-1.45, 0, .07 * s], c = [1.42, -.01, .012 * s], d = [-1.45, -.46, 0]; tri([n, a, b], m); tri([n, b, c], m); tri([c, b, d], m2); tri([n, [.5, .042, .33 * s], [.02, .012, .05 * s]], m2); ln.push([.5, .046, .33 * s], [.02, .016, .05 * s], n, [-1.45, .045, .5 * s], n, a, a, b); }
  const L = new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(ln.flat(), 3)), new THREE.LineBasicMaterial({ color: 0x9a8a6c, transparent: true, opacity: .75 })); L.position.y = .006; g.add(L); g.scale.setScalar(k); return g;
}
// のびちぢみする矢印（もとから先へ）
function arrow(s, color, r = .06) { const g = new THREE.Group(), m = mat(color, { roughness: .4, emissive: color, emissiveIntensity: .25 }), a = add(s, new THREE.CylinderGeometry(r, r, 1, 18), m, [0, 0, 0], g), b = add(s, new THREE.ConeGeometry(r * 2.6, r * 5, 24), m, [0, 0, 0], g), up = V3(0, 1, 0); s.scene.add(g); g.set = (o, d) => { const l = Math.max(.02, d.length()), h = r * 5; g.visible = l > .06; g.position.copy(o); g.quaternion.setFromUnitVectors(up, d.clone().normalize()); const k = Math.min(1, l / (h * 1.4)); b.scale.setScalar(k); a.scale.set(1, Math.max(.01, l - h * k), 1); a.position.y = (l - h * k) / 2; b.position.y = l - h * k / 2; }; return g; }
// 空気の流れ：線の上を、小さな粒が右から左へ
function stream(s, n, per, color, size = .024) { const m = new THREE.InstancedMesh(new THREE.SphereGeometry(size, 10, 7), new THREE.MeshBasicMaterial({ color }), n * per), M = new THREE.Matrix4(), c = new THREE.Color(); m.frustumCulled = false; s.scene.add(m); let u = 0; const ph = Array.from({ length: n }, (_, i) => (i * .618) % 1); return { mesh: m, step(dt, sp, at, x0 = 4.4, x1 = -4.6) { u += dt * sp / (x0 - x1); for (let j = 0; j < n; j++) for (let i = 0; i < per; i++) { const q = (i / per + ph[j] / per + u) % 1, x = lerp(x0, x1, q), p = at(j, x), k = Math.min(1, Math.min(q, 1 - q) * 12); M.makeScale(k * 3.4, k, k); M.setPosition(p.x, p.y, p.z); m.setMatrixAt(j * per + i, M); } m.instanceMatrix.needsUpdate = true; } }; }

// ───────── 1 三つの力 ─────────
figure('fig3d-1', {
  bg: 0x4f7fa6, size: 5, fov: 30, hemi: 1.5, sunI: 2.6, swing: .12, phMin: -.3, cam: { tgt: [0, .1, 0], dist: 7.9, th: .42, ph: .2 },
  ctl: [{ id: 'v', label: '飛ぶ速さ', min: 2, max: 4.8, step: .1, val: +N.vBest.toFixed(1), fmt: v => (+v).toFixed(1) + 'm/s' }],
  build(s) {
    const W = new THREE.Group(); W.rotation.z = -GL; s.scene.add(W); const p = paper(1); p.rotation.z = A0; W.add(p);
    const lift = arrow(s, 0xffb52e, .075), drag = arrow(s, 0xff7a5c, .06), wt = arrow(s, 0x16283c, .085), kx = V3(Math.cos(GL), -Math.sin(GL), 0), ky = V3(Math.sin(GL), Math.cos(GL), 0), L = .82;
    const l1 = s.label('うく力', [0, 0, 0], { acc: true }), l2 = s.label('重さ', [0, 0, 0], { dk: true, pri: 1 }), l3 = s.label('空気のじゃま', [0, 0, 0]);
    const Y = [1.5, 1.05, .7, .42, -.42, -.75, -1.15], up = stream(s, 7, 20, 0xd9f1ff), dn = stream(s, 7, 20, 0xb5dcf5), q = V3(0, 0, 0), at = z => (j, x) => { const y0 = Y[j], g = Math.exp(-Math.abs(y0) / 1.1), a = Math.tan(A0), t = x > 1.45 ? 1.45 * a * Math.exp(-(x - 1.45) / .9) : x > -1.45 ? x * a : -1.45 * a - .62 * (1 - Math.exp((x + 1.45) / 1.3)); const y = y0 + t * g; return q.set(kx.x * x + ky.x * y, kx.y * x + ky.y * y, z); };
    const f1 = at(.5), f2 = at(-.5); let v = N.vBest; const o = V3(-.12, .05, 0);
    return (t, dt) => {
      v += (s.v.v - v) * (1 - Math.exp(-dt * 6)); if (!dt) v = s.v.v; const k = (v / N.vBest) ** 2, b = Math.sin(t * 1.4) * .02 * (dt ? 1 : 0); p.position.y = b; W.updateMatrixWorld();
      lift.set(o, ky.clone().multiplyScalar(L * Math.cos(GL) * k)); wt.set(o.clone().add(V3(0, -.1, 0)), V3(0, -L, 0)); drag.set(V3(-1.42, .36, 0), kx.clone().multiplyScalar(-L * Math.sin(GL) * k * 1.6));
      l1.set(`うく力＝重さの${(k * Math.cos(GL)).toFixed(1)}倍`); const e = ky.clone().multiplyScalar(L * Math.cos(GL) * k + .12).add(o); l1.at(e.x, e.y, 0); l2.at(.42, -1.12, 0); l3.at(-1.95, .98 + .1 * k, 0);
      up.step(dt, v * .62, f1); dn.step(dt, v * .62, f2);
    };
  },
});

// ───────── 2 失速 ─────────
figure('fig3d-2', {
  bg: 0x3d6488, size: 5, fov: 30, hemi: 1.45, sunI: 2.6, swing: .1, phMin: -.3, cam: { tgt: [-.2, .22, 0], dist: 7.7, th: .3, ph: .14 }, auto: 6,
  steps: [
    { b: 'ちょうどよい', note: '羽の角度が14度。空気は羽にそって流れ、下へ曲げられます。その分、うく力がはたらきます。' },
    { b: '上げすぎ', note: '羽の角度が26度。空気が羽の上からはがれて、うずになります。うく力がへり、空気のじゃまは約3倍になって、落ちはじめます。' },
    { b: '機首を下げる', note: '羽の角度を小さくすると、空気がまた羽にそって流れます。速さがもどれば、うく力ももどります。' },
  ],
  build(s) {
    const AN = [14, 26, 5], p = paper(1); s.scene.add(p); const lift = arrow(s, 0xffb52e, .075), drag = arrow(s, 0xff7a5c, .065), l1 = s.label('うく力', [0, 0, 0], { acc: true }), l2 = s.label('空気のじゃま', [0, 0, 0]), l3 = s.label('羽の角度 14度', [1.9, .1, 0], { dk: true, pri: 1 }), l4 = s.label('空気がはがれて、うずになる', [-1.2, 1.5, 0]);
    const Y = [1.75, 1.3, .92, .6, .3, -.3, -.62, -1.0], st = [stream(s, 8, 20, 0xe2f4ff), stream(s, 8, 20, 0xbfe0f6)], q = V3(0, 0, 0); let a = 14, sv = 0;
    const at = z => (j, x) => { const y0 = Y[j], g = Math.exp(-Math.abs(y0) / 1.25), T = Math.tan(a * R), xn = 1.48 * Math.cos(a * R), h = xn * T, tw = a / 14, att = x > xn ? h * Math.exp(-(x - xn) / .8) : x > -xn ? x * T : -h - .38 * tw * (1 - Math.exp((x + xn) / 1.2)), sep = x > xn ? h * Math.exp(-(x - xn) / .8) : h + .12 - .1 * Math.max(0, xn - x) * .5; const y = y0 + (y0 > 0 ? lerp(att, sep, sv) : att) * g + (y0 > 0 && x < xn ? sv * .07 * Math.sin(x * 5 + T0 * 7 + j) * g : 0); return q.set(x, y, z); }; let T0 = 0; const f = [at(.5), at(-.5)];
    // はがれた空気のうず
    const nv = 6, per = 26, ed = new THREE.InstancedMesh(new THREE.SphereGeometry(.036, 10, 7), new THREE.MeshBasicMaterial({ color: 0xffd9a8 }), nv * per * 2), M = new THREE.Matrix4(); ed.frustumCulled = false; s.scene.add(ed); let u = 0;
    s.onStep = () => { };
    return (t, dt) => {
      T0 = t; a += (AN[s.step] - a) * (1 - Math.exp(-dt * 1.9)); if (!dt) a = AN[s.step]; const [cl, cd, sp] = F.coef(N, a * R); sv = sp; const [c0] = F.coef(N, 14 * R), k = 1.4 / c0; p.rotation.z = a * R + sv * .05 * Math.sin(t * 13); p.position.y = -sv * .08 + Math.sin(t * 1.5) * .015;
      const o = V3(-.1, .1, 0), up = V3(0, cl * k, 0), bk = V3(-cd * k * 1.15, 0, 0); lift.set(o, up); drag.set(V3(-1.25 * Math.cos(a * R), -1.25 * Math.sin(a * R) + .12, 0), bk); l1.at(-.1, .22 + cl * k, 0); l2.at(-1.55 - cd * k * .6, -.98 - Math.sin(a * R) * .55, 0); l3.set(`羽の角度 ${Math.round(a)}度`); l3.at(1.75, 1.35 * Math.sin(a * R) - .55, 0); l4.show = sv > .5; l4.at(-1.5, 1.62, 0);
      st[0].step(dt, 2.1, f[0]); st[1].step(dt, 2.1, f[1]); u += dt * .16;
      for (let z = 0; z < 2; z++) for (let i = 0; i < nv; i++) { const w = (i / nv + u) % 1, x = lerp(1.1, -3.4, w), T = Math.tan(a * R), base = x > -1.4 ? x * T : -1.4 * T, top = 1.45 * T + .1, y = lerp(base, top, .5) - w * .12, r0 = Math.max(.05, (top - base) * .4) * Math.min(1, w * 5); for (let n = 0; n < per; n++) { const e = n / per, r = r0 * (.25 + .75 * e), b = e * 9 + t * 5.5 + i, kk = sv * Math.min(1, Math.min(w, 1 - w) * 6) * (1 - e * .4); M.makeScale(kk, kk, kk); M.setPosition(x + Math.cos(b) * r, y + Math.sin(b) * r, z ? .5 : -.5); ed.setMatrixAt((z * nv + i) * per + n, M); } } ed.instanceMatrix.needsUpdate = true; ed.visible = sv > .02;
    };
  },
});

// ───────── 3 上昇気流 ─────────
figure('fig3d-3', {
  bg: 0xa9c8d9, fog: [18, 46], size: 7, fov: 32, hemi: 1.35, sunI: 2.9, swing: .22, phMin: .02, cam: { tgt: [0, 2.2, 0], dist: 14, th: .5, ph: .26 }, auto: 7,
  steps: [
    { b: '温まる', note: '日なたのかわいた畑は、よく温まります。水のある所は、温まりにくいままです。', cam: { tgt: [-.2, .8, 0], dist: 10.6, th: .4, ph: .42 } },
    { b: '空気が上がる', note: '畑にふれた空気が温まって軽くなり、柱のように上がっていきます。まわりでは、空気がゆっくり下りています。', cam: { tgt: [0, 2.35, 0], dist: 12.6, th: .5, ph: .24 } },
    { b: '中で回る', note: '上がる空気の中で回ると、紙飛行機も鳥も、下りる分より多く持ち上げられて高くなります。', cam: { tgt: [0, 2.6, 0], dist: 12.2, th: .5, ph: .18 } },
  ],
  build(s) {
    ground(s, { r: 5.4, color: 0x9bab5a, edge: 0x7b6a45, h: .4 }); const soil = mat(0x8a5a38, { roughness: 1 }), hot = new THREE.Color(0xd9743a), cold = new THREE.Color(0x8a5a38); add(s, new THREE.CylinderGeometry(1.95, 2, .06, 56), soil, [0, .03, 0]); const rg = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.05, 1, 4, 10), soil, 13), M = new THREE.Matrix4(), Q = new THREE.Quaternion().setFromAxisAngle(V3(1, 0, 0), Math.PI / 2); for (let i = 0; i < 13; i++) { const x = (i - 6) * .28; M.compose(V3(x, .07, 0), Q, V3(1, 2 * Math.sqrt(Math.max(.02, 1.82 ** 2 - x * x)) / 1.1, 1)); rg.setMatrixAt(i, M); } rg.castShadow = rg.receiveShadow = true; s.scene.add(rg);
    add(s, new THREE.CylinderGeometry(1.25, 1.25, .05, 48), mat(0x3f86b5, { roughness: .12, metalness: .2 }), [-3.55, .02, 1.3]); add(s, new THREE.TorusGeometry(1.27, .07, 10, 56), 0xcdb98a, [-3.55, .02, 1.3]).rotation.x = Math.PI / 2;
    for (const [x, z, h] of [[3.3, -1.6, 1.2], [3.9, -.5, .95], [2.9, -2.7, 1.05], [-3, -2.6, 1.15], [-3.9, -1.5, .9], [3.6, 1.9, 1]]) { add(s, new THREE.CylinderGeometry(.06, .09, h * .5, 10), 0x7b5638, [x, h * .25, z]); for (const [a, b, c, r] of [[0, .72, 0, .42], [.2, .55, .12, .3], [-.2, .58, -.1, .32], [.02, .95, .05, .28]]) add(s, new THREE.IcosahedronGeometry(r * h, 2), 0x6f8f3e, [x + a * h, b * h, z + c * h]); }
    // 上がる空気・下りる空気
    const nu = 230, nd = 90, up = new THREE.InstancedMesh(new THREE.SphereGeometry(.068, 10, 8), new THREE.MeshBasicMaterial(), nu), dn = new THREE.InstancedMesh(new THREE.SphereGeometry(.055, 8, 6), new THREE.MeshBasicMaterial({ color: 0x2f6796 }), nd), c = new THREE.Color(), c1 = new THREE.Color(0xf0581c), c2 = new THREE.Color(0xffd08a), rd = i => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); }; up.frustumCulled = dn.frustumCulled = false; for (let i = 0; i < nu; i++) up.setColorAt(i, c1); s.scene.add(up, dn); let ku = 0, kp = 0, U = 0, H = 0, hs = 0;
    const cl = new THREE.Group(); s.scene.add(cl); for (const [x, y, z, r] of [[0, 0, 0, .8], [.85, -.1, .2, .6], [-.85, -.08, -.1, .62], [.35, .35, -.2, .6], [-.4, .3, .25, .55], [1.45, -.2, 0, .38], [-1.45, -.2, .1, .4]]) { const m = add(s, new THREE.IcosahedronGeometry(r, 4), mat(0xffffff, { roughness: 1, emissive: 0xffe9c8, emissiveIntensity: .25, transparent: true, opacity: 0 }), [x, y, z], cl); m.castShadow = false; m.receiveShadow = false; } cl.position.set(0, 5.6, 0);
    const p = paper(1.02); s.scene.add(p); const bird = new THREE.Group(), bm = mat(0x3a2f2a, { side: THREE.DoubleSide }), wg = [-1, 1].map(k => { const o = new THREE.BufferGeometry(); o.setAttribute('position', new THREE.Float32BufferAttribute([.14, 0, 0, -.12, 0, 0, .02, .05, .42 * k, .02, .05, .42 * k, -.12, 0, 0, -.12, .02, .5 * k], 3)); o.computeVertexNormals(); const w = new THREE.Mesh(o, bm); w.castShadow = true; bird.add(w); return w; }); add(s, new THREE.SphereGeometry(.07, 12, 9), bm, [0, 0, 0], bird).scale.set(2.6, .8, .8); s.scene.add(bird);
    const L1 = s.label('日なたの畑＝温まる', [0, .25, 2.1], { acc: true }), L2 = s.label('水＝温まりにくい', [-3.55, .2, 1.6]), L3 = s.label('温まった空気が上がる', [0, 4.55, 0], { acc: true }), L4 = s.label('まわりは下りる', [3.4, 2.6, 0]), L5 = s.label('紙飛行機', [0, .55, 0], { obj: p, dk: true, pri: 2 }), L6 = s.label('輪をえがく鳥', [0, .2, 0], { obj: bird });
    s.onStep = i => { if (i === 2) H = 0; };
    return (t, dt) => {
      const S = s.step, e = 1 - Math.exp(-dt * 1.6); ku += ((S >= 1 ? 1 : .0) - ku) * e; kp += ((S === 2 ? 1 : 0) - kp) * e; hs += ((S === 0 ? sm(0, 3.5, s.st) : 1) - hs) * e; U += dt; soil.color.copy(cold).lerp(hot, hs * (.72 + .12 * Math.sin(t * 2))); soil.emissive.setHex(0x7a2c08); soil.emissiveIntensity = hs * .35;
      for (let i = 0; i < nu; i++) { const q = (rd(i) + U * (.11 + .05 * rd(i + 500))) % 1, hi = S === 0 && ku < .3 ? .16 : lerp(.16, 1, ku), y = .12 + q * 5 * hi, a = rd(i + 900) * 6.28 + q * 5.5 * ku + U * .3, r = (.35 + 1.45 * Math.sqrt(rd(i + 77))) * (1 - .34 * sm(0, .25, q) * ku + .25 * q * ku), k = Math.min(1, Math.min(q, 1 - q) * 9) * hs * (hi < .5 ? .8 : 1); M.makeScale(k, k * 1.5, k); M.setPosition(Math.cos(a) * r, y, Math.sin(a) * r); up.setMatrixAt(i, M); up.setColorAt(i, c.copy(c1).lerp(c2, q * hi)); } up.instanceMatrix.needsUpdate = true; up.instanceColor.needsUpdate = true;
      for (let i = 0; i < nd; i++) { const q = (rd(i + 40) + U * .05) % 1, a = rd(i + 300) * 6.28, r = 2.9 + 1.7 * rd(i + 11), k = Math.min(1, Math.min(q, 1 - q) * 9) * ku; M.makeScale(k, k * 1.5, k); M.setPosition(Math.cos(a) * r, 4.8 * (1 - q) + .15, Math.sin(a) * r); dn.setMatrixAt(i, M); } dn.instanceMatrix.needsUpdate = true; cl.children.forEach(m => { m.material.opacity = ku * .92; }); cl.scale.setScalar(.6 + .4 * ku); cl.visible = ku > .02;
      // 紙飛行機：はじめは、すべりおりる。3つめで、輪をえがいて上がる
      if (S === 2) { H = Math.min(1, H + dt / 6.2); } const w = t * 1.15, r = 1.25, y = .9 + 3.1 * sm(0, 1, H); if (kp > .02 || S === 2) { p.position.set(Math.cos(w) * r, y, -Math.sin(w) * r); p.rotation.set(0, w + Math.PI / 2, 0); p.rotateX(-.42); p.rotateZ(.06); } else { const x = ((t * .55) % 1.6) / 1.6; p.position.set(lerp(-4.4, 4.4, x), lerp(2.2, .75, x), 2.6); p.rotation.set(0, 0, -.12); } p.visible = S === 2; const wb = t * .8 + 2; bird.position.set(Math.cos(wb) * 1.5, 4.35 + .15 * Math.sin(t * .6), -Math.sin(wb) * 1.5); bird.rotation.set(0, wb + Math.PI / 2, 0); bird.rotateX(-.35); bird.visible = ku > .5; bird.scale.setScalar(1.7); wg.forEach((q, i) => { q.rotation.x = (i ? -1 : 1) * (.12 + .05 * Math.sin(t * 1.3)); });
      L1.show = S === 0; L2.show = S === 0; L3.show = S === 1 && ku > .5; L4.show = S === 1 && ku > .5; L5.show = S === 2; L6.show = S === 2;
    };
  },
});
