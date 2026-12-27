// パン屋さん：解説の3D図解（①皮と中の温度 ②生地の中の泡 ③折るたびにふえる層）
import { THREE, figure, mat } from '../../assets/three/fig3d.js';
import { arrow } from '../../assets/three/anim3d.js';
import * as H from './heat.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, sm = (a, b, x) => { const k = cl((x - a) / (b - a)); return k * k * (3 - 2 * k); }, V = (x, y, z) => new THREE.Vector3(x, y, z);
let sd = 29; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
const M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), C = new THREE.Color(), O = V(0, 0, 0), S1 = V(1, 1, 1), E3 = new THREE.Euler();
const add = (p, g, m, x = 0, y = 0, z = 0, sh = true) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = sh; p.add(o); return o; };
const flat = (c, o = {}) => new THREE.MeshBasicMaterial({ color: c, toneMapped: false, ...o });
const TC = [[25, '#a9cfe8'], [45, '#dfe6c4'], [62, '#ffe08c'], [80, '#ffbe5e'], [99, '#ff9440'], [102, '#e8602a'], [130, '#c23a1c'], [170, '#7d1c10'], [230, '#3a0d08']].map(([t, h]) => [t, new THREE.Color(h)]);
const tcol = (t, o) => { let i = 0; while (i < TC.length - 2 && t > TC[i + 1][0]) i++; return o.lerpColors(TC[i][1], TC[i + 1][1], cl((t - TC[i][0]) / (TC[i + 1][0] - TC[i][0]))); };
const setCtl = (s, id, v, tx) => { s.v[id] = v; const e = s.box.querySelector('input'); if (e) { e.value = v; e.closest('.fig3d-ctl').querySelector('b').textContent = tx; } };

// ① フランスパンを輪切りにして、場所ごとの温度を色で見る
figure('fig3d-1', {
  bg: 0xfdf4e8, size: 7, fov: 30, hemi: 1.6, sunI: 1.5, cam: { tgt: [0, 1.55, 0], dist: 11.4, th: .34, ph: .20 }, auto: 7,
  steps: [{ b: '①5分', note: '熱は、外から少しずつ中へ入ります。まん中は、まだぬるい生地です。' }, { b: '②15分', note: 'まん中が80℃をこえ、全体が固まっていきます。水が残っている所は、100℃より上がりません。' }, { b: '③25分', note: '外がわは水がぬけて、うすい皮になりました。皮だけが100℃をこえ、茶色くなります。' }],
  ctl: [{ id: 't', label: '焼く時間', min: 0, max: 40, step: 1, val: 5, fmt: v => v + '分' }],
  build(s) {
    const g = s.scene, sim = H.bake('french', 220, true, { prof: 1 }), N = 18, W = 2.05, HH = 1.42, L = 2.2, y0 = 1.50, grp = new THREE.Group(); grp.position.set(0, y0, 0); g.add(grp);
    add(g, new THREE.BoxGeometry(7, .22, 4), mat(0xc9a57f, { roughness: .8 }), 0, -.12, 0); const sh = (a, b) => { const p = new THREE.Shape(); p.absellipse(0, 0, W * b, HH * b, 0, Math.PI * 2); if (a > .001) { const h = new THREE.Path(); h.absellipse(0, 0, W * a, HH * a, 0, Math.PI * 2, true); p.holes.push(h); } return new THREE.ShapeGeometry(p, 56); };
    const rings = []; for (let i = 0; i < N; i++) { const m = flat(0xffffff); rings.push(m); const o = new THREE.Mesh(sh(i / N * .93, (i + 1) / N * .93), m); o.position.z = L / 2 + .002; grp.add(o); }
    const crM = mat(0xe8c890, { roughness: .6 }), body = add(grp, new THREE.CylinderGeometry(1, 1, L, 72, 1, true).rotateX(Math.PI / 2), crM); body.scale.set(W, HH, 1); const back = add(grp, sh(0, 1), crM, 0, 0, -L / 2); back.rotation.y = Math.PI; const rim = new THREE.Mesh(sh(.93, 1), flat(0xe8c890)); rim.position.z = L / 2 + .003; grp.add(rim); let cz = null, cd = -1;
    const crust = k => { if (Math.abs(k - cd) < .004) return; cd = k; cz && (cz.geometry.dispose(), grp.remove(cz)); cz = new THREE.Mesh(sh(1 - k, 1), rim.material); cz.position.z = L / 2 + .006; grp.add(cz); };
    const ar = []; for (let i = 0; i < 7; i++) { const a = -.35 + i / 6 * (Math.PI + .7), r = arrow(0xf07a30, .055); g.add(r); ar.push([r, a]); } const vp = new THREE.InstancedMesh(new THREE.SphereGeometry(.055, 12, 8), flat(0x8fb7cc, { transparent: true, opacity: .8 }), 40); vp.frustumCulled = false; g.add(vp); const P = Array.from({ length: 40 }, () => ({ a: R() * Math.PI * 1.1 - .15, k: R(), z: (R() - .5) * L }));
    const lc = s.label('', [0, .10, L / 2 + .1], { obj: grp, dk: true, pri: 3 }), ls = s.label('', [W * .80, HH * .86, L / 2], { obj: grp, acc: true, pri: 2 }); s.label('まわりの熱', [-2.7, 3.15, .8]); const lv = s.label('ぬけていく水', [1.35, 3.6, 0]);
    let t = 5; s.onStep = i => setCtl(s, 't', [5, 15, 25][i], [5, 15, 25][i] + '分'); const IDX = 60 / H.STEP;
    return (T, dt) => {
      t += (s.v.t - t) * (1 - Math.exp(-3 * (dt || .1))); const i = cl(Math.round(t / H.STEP), 0, IDX), p = sim.pf[i]; rings.forEach((m, k) => tcol((p[k] + p[k + 1]) / 2, m.color)); const ts = sim.ts[i], b = cl(sim.br[i], 0, 1.4), d = cl(sim.cr[i] / 34, 0, .3); crust(Math.max(.07, d)); C.set('#ecd6a8').lerp(new THREE.Color('#c67f33'), sm(.04, .42, b)).lerp(new THREE.Color('#5b2a10'), sm(.42, .95, b)); rim.material.color.copy(C); crM.color.copy(C);
      lc.set(`中 ${Math.round(sim.tc[i])}℃`); ls.set(`皮 ${Math.round(ts)}℃`); const pu = .12 * Math.sin((T || 0) * 3); ar.forEach(([r, a]) => { const c = Math.cos(a), q = Math.sin(a), e = V(c * (W + .22), y0 + q * (HH + .22), .55), f = V(c * (W + .95 + pu), y0 + q * (HH + .95 + pu), .55); r.set(f, e); });
      const on = sm(2, 6, t); lv.show = on > .2; P.forEach((o, k) => { o.k += (dt || 0) * .35; if (o.k > 1) { o.k -= 1; o.a = R() * Math.PI * 1.1 - .15; } const e = 1.02 + o.k * .62; vp.setMatrixAt(k, M4.compose(O.set(Math.cos(o.a) * W * e, y0 + Math.sin(o.a) * HH * e + o.k * .5, o.z), Q.identity(), S1.setScalar(Math.max(.001, on * Math.sin(o.k * Math.PI))))); }); vp.instanceMatrix.needsUpdate = true;
    };
  }
});

// ② 生地の中を大きくした図：酵母・でんぷんの粒・ガスの泡
figure('fig3d-2', {
  bg: 0xfbf1df, size: 7, fov: 30, hemi: 1.5, sunI: 1.7, cam: { tgt: [0, 1.7, 0], dist: 11.6, th: .30, ph: .22 }, auto: 7,
  steps: [{ b: '①28℃', note: '酵母が糖を食べて、ガスを出します。泡は、まだ小さいままです。' }, { b: '②55℃', note: 'かまに入れると、ガスがふくらんで、泡が大きくなります。酵母も最後のひと働き。' }, { b: '③90℃', note: '酵母は死んで、灰色になりました。でんぷんの粒は水を吸ってふくらみ、泡のかべが固まります。' }],
  ctl: [{ id: 'c', label: '生地の温度', min: 25, max: 95, step: 1, val: 28, fmt: v => v + '℃' }],
  build(s) {
    const g = s.scene, W = 5.6, D = 2.8, box = new THREE.Group(); g.add(box); add(g, new THREE.BoxGeometry(7.4, .2, 4), mat(0xd9bd97, { roughness: .8 }), 0, -.12, 0);
    const bm = new THREE.MeshPhysicalMaterial({ color: 0xffe7b8, transparent: true, opacity: .26, roughness: .55, depthWrite: false }), dg = add(box, new THREE.BoxGeometry(W, 1, D), bm, 0, .5, 0, false); dg.renderOrder = 2; const ed = new THREE.LineSegments(new THREE.EdgesGeometry(dg.geometry), new THREE.LineBasicMaterial({ color: 0xc79a5a, transparent: true, opacity: .7 })); box.add(ed);
    const B = []; for (let n = 0; B.length < 13 && n < 900; n++) { const r = .34 + .42 * R(), p = [(R() - .5) * (W - 1.5), .24 + R() * .52, (R() - .5) * (D - 1.1), r]; if (B.every(q => Math.hypot(q[0] - p[0], (q[1] - p[1]) * 3.1, q[2] - p[2]) > (q[3] + r) * .86)) B.push(p); }
    const GAS = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { k: { value: 0 } }, vertexShader: 'varying vec3 n,v;void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}', fragmentShader: 'varying vec3 n,v;uniform float k;void main(){vec3 N=normalize(n);float f=pow(1.-max(dot(N,normalize(v)),0.),2.2),s=pow(max(dot(N,normalize(vec3(-.45,.8,.55))),0.),46.);vec3 c=mix(vec3(.42,.72,.86),vec3(.80,.55,.24),k);gl_FragColor=vec4(mix(mix(c,vec3(1.),.62),c,f)+s,.20+.72*f+s);}' });
    const bb = B.map(p => { const o = add(g, new THREE.SphereGeometry(1, 40, 28), GAS, 0, 0, 0, false); o.renderOrder = 4; return o; });
    const NY = 20, ym = mat(0xe9a648, { roughness: .45 }), yg = new THREE.SphereGeometry(.13, 22, 16), Y = Array.from({ length: NY }, (_, i) => { const o = new THREE.Group(); add(o, yg, ym).scale.set(1.25, 1, 1); add(o, yg, ym, .17, .05, 0).scale.setScalar(.55); o.rotation.set(R() * 6, R() * 6, R() * 6); g.add(o); return { o, x: (R() - .5) * (W - .5), y: .1 + R() * .8, z: (i % 2 ? .5 : -.5) * (D - .5) * (.45 + .55 * R()), b: i % B.length }; });
    const NS = 150, sm0 = mat(0xffffff, { roughness: .4, emissive: 0xfff2dc, emissiveIntensity: .22 }), st = new THREE.InstancedMesh(new THREE.SphereGeometry(.085, 14, 10), sm0, NS); st.frustumCulled = false; st.castShadow = true; g.add(st); const SP = Array.from({ length: NS }, () => ({ x: (R() - .5) * (W - .2), y: .05 + R() * .9, z: (R() - .5) * (D - .2), r: .65 + R() * .8, q: new THREE.Quaternion().setFromEuler(E3.set(R() * 6, R() * 6, 0)) }));
    const NG = 70, gs = new THREE.InstancedMesh(new THREE.SphereGeometry(.042, 10, 8), flat(0x4aa3d8), NG); gs.frustumCulled = false; g.add(gs); const G = Array.from({ length: NG }, (_, i) => ({ y: i % NY, k: R(), w: R() * 6 }));
    const l1 = s.label('酵母', [0, .26, 0], { obj: Y[1].o, acc: true, pri: 3 }), l2 = s.label('ガスの泡', [0, 0, 0], { dk: true, pri: 2 }), l3 = s.label('でんぷんの粒', [0, 0, 0]);
    let t = 28; s.onStep = i => setCtl(s, 'c', [28, 55, 90][i], [28, 55, 90][i] + '℃'); const pos = V(0, 0, 0);
    return (T, dt) => {
      const d = dt || .1; t += (s.v.c - t) * (1 - Math.exp(-2.4 * d)); const up = sm(30, 70, t), HY = mix(1.55, 3.05, up), al = 1 - sm(60, 70, t), ge = sm(74, 88, t), wk = al * mix(.5, 1.5, sm(28, 45, t)); dg.scale.y = HY; dg.position.y = HY / 2; ed.scale.y = HY; ed.position.y = HY / 2; bm.color.set(0xffe7b8).lerp(C.set(0xf2cf8a), ge); bm.opacity = mix(.24, .34, ge);
      B.forEach((p, i) => { const r = p[3] * mix(.42, 1.10, up) * (1 + .012 * Math.sin((T || 0) * 2.2 + i)); bb[i].position.set(p[0], p[1] * HY, p[2]); bb[i].scale.set(r, r * mix(.92, 1.05, up), r); }); GAS.uniforms.k.value = ge; ym.color.set(0xe9a648).lerp(C.set(0x9a948a), 1 - al);
      Y.forEach((y, i) => { y.o.position.set(y.x, y.y * HY, y.z); y.o.scale.setScalar(mix(.86, 1, al) * (1 + .05 * wk * Math.sin((T || 0) * 5 + i * 2))); });
      SP.forEach((p, i) => { const k = p.r * mix(1, 1.75, ge); st.setMatrixAt(i, M4.compose(O.set(p.x, p.y * HY, p.z), p.q, S1.set(k * 1.2, k, k))); }); sm0.color.set(0xffffff).lerp(C.set(0xffdf9e), ge); st.instanceMatrix.needsUpdate = true;
      G.forEach((q, i) => { q.k += d * .55 * wk; if (q.k > 1) q.k -= 1; const y = Y[q.y], b = bb[y.b]; pos.copy(y.o.position).lerp(b.position, q.k); pos.y += .18 * Math.sin(q.k * 3.14); gs.setMatrixAt(i, M4.compose(pos, Q.identity(), S1.setScalar(Math.max(.001, wk > .03 ? Math.sin(q.k * Math.PI) : 0)))); }); gs.instanceMatrix.needsUpdate = true;
      const b = bb[0]; l2.at(b.position.x, b.position.y + b.scale.y * .3, b.position.z); l3.at(SP[7].x, SP[7].y * HY, D / 2); l1.set(al > .5 ? '酵母（ガスを出す）' : '酵母（死んだ）');
    };
  }
});

// ③ 三つ折りをくり返すと、バターの層が3倍ずつふえる
figure('fig3d-3', {
  bg: 0xfdf3e2, size: 7, fov: 30, hemi: 1.6, sunI: 1.7, cam: { tgt: [0, 1.25, 0], dist: 11.8, th: .30, ph: .30 }, auto: 8,
  steps: [{ b: '①はさむ', note: 'のばした生地で、バターを1枚はさみます。バターの層は1つです。' }, { b: '②1回折る', note: '3つに折って重ね、うすくのばします。バターの層は3つになりました。' }, { b: '③3回折る', note: 'もう2回くり返すと、3×3×3で27層。1枚1枚は、とてもうすくなっています。' }, { b: '④焼く', note: 'バターなどの水が蒸気になって、層を下から持ち上げます。すきまができて、さくさくになります。' }],
  build(s) {
    const g = s.scene, L = 5.4, H0 = .54, D = 2.7, root = new THREE.Group(); root.position.y = .02; g.add(root); add(g, new THREE.BoxGeometry(8, .22, 4.4), mat(0xb98f66, { roughness: .8 }), 0, -.11, 0);
    const tex = n => { const cv = document.createElement('canvas'); cv.width = 64; cv.height = 512; const c = cv.getContext('2d'), nd = n + 1, u = 512 / (nd * 1.55 + n); c.fillStyle = '#ffe9bd'; c.fillRect(0, 0, 64, 512); c.fillStyle = '#ffc81e'; for (let i = 0; i < n; i++) c.fillRect(0, u * 1.55 + i * u * 2.55, 64, u); const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = THREE.RepeatWrapping; t.anisotropy = 8; t.repeat.x = 4; return t; };
    const TX = [1, 3, 9, 27].map(tex), sideM = mat(0xffffff, { roughness: .7, map: TX[0], emissive: 0xffffff, emissiveMap: TX[0], emissiveIntensity: .22 }), topM = mat(0xffe6b0, { emissive: 0xffd890, emissiveIntensity: .16, roughness: .75 }), mats = [sideM, sideM, topM, topM, sideM, sideM], bx = new THREE.BoxGeometry(L / 3, H0, D), pv = [new THREE.Group(), new THREE.Group(), new THREE.Group()]; pv.forEach(p => root.add(p));
    add(pv[1], bx, mats, 0, H0 / 2, 0); pv[0].position.set(-L / 6, H0, 0); add(pv[0], bx, mats, -L / 6, -H0 / 2, 0); pv[2].position.set(L / 6, H0 * 1.5, 0); add(pv[2], bx, mats, L / 6, -H0, 0);
    // 焼くとき：28枚の生地が、蒸気で持ち上がる
    const N = 28, bg = new THREE.BoxGeometry(L * .72, 1, D * .8, 26, 1, 14), Bk = new THREE.Group(); Bk.visible = false; g.add(Bk); const sheets = Array.from({ length: N }, (_, i) => { const q = bg.clone(), p = q.attributes.position, a = R() * 6, b = R() * 6; for (let k = 0; k < p.count; k++) { const x = p.getX(k), z = p.getZ(k); p.setY(k, p.getY(k) * .040 + .055 * Math.sin(x * 2.3 + a) * Math.sin(z * 2.1 + b)); } q.computeVertexNormals(); const e = Math.abs(i / (N - 1) - .5) * 2, m = mat(C.set('#f2cf83').lerp(new THREE.Color('#a9571b'), Math.pow(e, 3)).getHex(), { roughness: .5 }); return add(Bk, q, m); });
    const NV = 90, vp = new THREE.InstancedMesh(new THREE.SphereGeometry(.05, 10, 8), flat(0x7fb4d2, { transparent: true, opacity: .85 }), NV); vp.frustumCulled = false; Bk.add(vp); const P = Array.from({ length: NV }, () => ({ x: (R() - .5) * L * .66, z: (R() - .5) * D * .74, l: R(), k: R() }));
    const lb = s.label('', [0, 0, 0], { dk: true, pri: 3 }), l2 = s.label('バター', [0, 0, 0], { acc: true, pri: 2 }); let u = 0, bk = 0, tg = 0; s.onStep = i => { tg = i === 3 ? 3 : [0, 1, 3][i]; s.bk = i === 3 ? 1 : 0; if (tg < u - .01) u = tg; };
    return (T, dt) => {
      const d = dt || .1; if (s.reduced) { u = tg; bk = s.bk || 0; } if (u < tg) u = Math.min(tg, u + d * (tg - u > 2.05 || s.bk && u < 2.99 ? 1.5 : .42)); if (u >= tg - .001 || bk > s.bk) bk += ((s.bk || 0) - bk) * (1 - Math.exp(-1.8 * d)); const n = Math.min(3, Math.floor(u + 1e-4)), f = u - n, a = sm(0, .32, f), b = sm(.30, .62, f), r = sm(.66, 1, f), hot = bk > .02 && u > 2.99; if (sideM.map !== TX[n]) { sideM.map = sideM.emissiveMap = TX[n]; sideM.needsUpdate = true; } root.visible = !hot; Bk.visible = hot; pv[0].rotation.z = -Math.PI * a; pv[2].rotation.z = Math.PI * b; root.scale.set(mix(1, 3, r), mix(1, 1 / 3, r), 1);
      const nn = [1, 3, 9, 27], top = hot ? .1 + N * mix(.034, .098, bk) : f > 0 ? H0 * 3 * root.scale.y : H0; lb.set(hot ? '層のあいだに、すきま' : `バターの層 ${nn[n]}${f > .62 && n < 3 ? ' → ' + nn[n + 1] : ''}`); lb.at(0, top + .45, 0); l2.show = !hot && n < 2 && f < .01; l2.at(L / 2 - .4, H0 / 2, D / 2 + .05);
      if (hot) { const sp = mix(.022, .098, sm(0, 1, bk)); sheets.forEach((o, i) => { o.position.y = .06 + i * sp + .008 * Math.sin((T || 0) * 3 + i); o.scale.x = mix(1.38, 1, bk); }); P.forEach((p, i) => { p.k += d * .5; if (p.k > 1) { p.k -= 1; p.l = R(); } vp.setMatrixAt(i, M4.compose(O.set(p.x * (1 + p.k * .75), .08 + p.l * N * sp + p.k * .35, p.z * (1 + p.k * .75)), Q.identity(), S1.setScalar(Math.max(.001, bk * Math.sin(p.k * Math.PI))))); }); vp.instanceMatrix.needsUpdate = true; }
    };
  }
});
