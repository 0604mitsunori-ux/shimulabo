// 犬の目線で過ごす：解説の3D図解（①目の中の細胞とタペタム ②鼻の中の折りたたまれた面 ③見える広さの扇形）
import { THREE, figure, ground, add, mat } from '../../assets/three/fig3d.js';
const mix = (a, b, k) => a + (b - a) * k, cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); };
let sd = 5; const R = () => { sd = (sd * 16807) % 2147483647; return sd / 2147483647; };
const glowTex = (() => { const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.35, 'rgba(255,255,255,.5)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();

// ---- ① 目の奥の細胞：人の3種類と犬の2種類、夜は反射板 ----
figure('fig3d-1', {
  bg: 0x1b2433, size: 5, fov: 30, hemi: 1.7, swing: .12, auto: 7, cam: { tgt: [0, 1.15, 0], dist: 9.4, th: .32, ph: .3 },
  steps: [
    { b: '①人の昼', note: '人の目の奥には、赤・緑・青に強い3種類の細胞（太い方）があります。' },
    { b: '②犬の昼', note: '犬は2種類。赤と緑をうけもつ細胞が分かれていないので、赤と緑が似た色になります。' },
    { b: '③人の夜', note: '夜は光のつぶが少しだけ。細胞が受けとりそこねた光は、奥の黒い層にすいこまれます。' },
    { b: '④犬の夜', note: '犬の目の奥には、はね返す層（タペタム）があります。もどってきた光を、もう一度受けとれます。' },
  ],
  build(s) {
    const g = new THREE.Group(); s.scene.add(g); const W = 7, Dp = 4, W2 = 5.6, D2 = 3;
    add(s, new THREE.BoxGeometry(W2 + .5, .22, D2 + .5), 0x5a3340, [0, -.42, 0], g);
    const mir = mat(0x2a1a20, { roughness: .9 }), base = add(s, new THREE.BoxGeometry(W2 + .5, .14, D2 + .5), mir, [0, -.22, 0], g);
    // 細い細胞（桿体）と太い細胞（錐体）
    const rod = [], cone = []; for (let i = 0; i < 12; i++) for (let j = 0; j < 7; j++) { const x = (i - 5.5) * .47 + (j % 2) * .23, z = (j - 3) * .46; ((i * 2 + j * 3) % 5 === 0 ? cone : rod).push([x, z]); }
    const M = new THREE.Matrix4(), rm = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.075, 1.25, 5, 12), mat(0xaab6c6, { roughness: .45 }), rod.length); rod.forEach(([x, z], i) => { M.makeTranslation(x, .62, z); rm.setMatrixAt(i, M); }); rm.castShadow = rm.receiveShadow = true; g.add(rm);
    const rf = new THREE.InstancedMesh(new THREE.SphereGeometry(.1, 14, 10), mat(0x8b98ab), rod.length); rod.forEach(([x, z], i) => { M.makeTranslation(x, 1.42, z); rf.setMatrixAt(i, M); }); g.add(rf);
    const pr = [[0, 0], [.13, 0], [.17, .18], [.17, .55], [.12, .95], [.055, 1.25], [0, 1.27]].map(p => new THREE.Vector2(...p)), cg = new THREE.LatheGeometry(pr, 22); cg.rotateX(Math.PI); cg.translate(0, 1.27, 0);
    const HU = [0xe2453a, 0x3fae57, 0x3f7fe0], DO = [0xd8c23a, 0xd8c23a, 0x3f7fe0], cm = cone.map(([x, z], i) => { const m = add(s, cg, mat(0xffffff, { roughness: .35 }), [x, .02, z], g), k = i % 3 === 2 && i % 2 ? 2 : i % 2; m.userData.k = i % 7 === 3 ? 2 : k; const h = add(s, new THREE.SphereGeometry(.14, 16, 12), 0xffffff, [x, 1.42, z], g); h.material = m.material; return m; });
    // 光のつぶ
    const N = 60, ph = []; for (let i = 0; i < N; i++) { const p = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: 0xfff2c0, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); p.scale.setScalar(.34); s.scene.add(p); const o = { p, x: (R() - .5) * W2, z: (R() - .5) * D2, o: R(), hit: R(), c: i % 3 }; ph.push(o); }
    const l1 = s.label('色を感じる細胞（錐体）', [-1.2, 2.0, 1.2], { acc: true }), l2 = s.label('明暗を感じる細胞（桿体）', [1.5, 1.8, -1.2], { dk: true }), l3 = s.label('', [0, -.75, 1.9], { dk: true }), l4 = s.label('光', [0, 3.35, 0], { dk: true }), l5 = s.label('↑ もう一度、細胞へ', [-1.5, 1.95, 1.2], { acc: true });
    const cc = new THREE.Color(), t0 = new THREE.Color(0x2a1a20), t1 = new THREE.Color(0x39c9b0); let tk = 0, nk = 0;
    return (t, dt) => {
      const dog = s.step === 1 || s.step === 3, night = s.step >= 2; tk += ((dog ? 1 : 0) - tk) * Math.min(1, dt * 4); nk += ((night ? 1 : 0) - nk) * Math.min(1, dt * 4);
      cm.forEach(m => { cc.setHex((dog ? DO : HU)[m.userData.k]); if (night) cc.lerp(new THREE.Color(0x4a5160), .72); m.material.color.lerp(cc, Math.min(1, dt * 5)); }); rm.material.emissive.setHex(0xa9c8ff); rm.material.emissiveIntensity = nk * .28;
      mir.color.copy(t0).lerp(t1, tk); mir.roughness = mix(.9, .18, tk); mir.metalness = tk * .35; mir.emissive.setHex(0x1f8f80); mir.emissiveIntensity = tk * nk * .7;
      s.hemi.intensity = mix(1.7, .62, nk); s.sun.intensity = mix(2.2, .7, nk);
      l3.set(dog ? 'はね返す層（タペタム）' : '光をすいこむ黒い層'); l1.show = !night; l2.show = true; l5.show = night && dog; l4.set(night ? '少しの光' : 'たくさんの光');
      ph.forEach((o, i) => { const on = night ? i < 14 : true; let u = (t * (night ? .28 : .42) + o.o) % 1, y, a = 1; const back = dog && night;
        if (back) { y = u < .5 ? mix(3.2, -.12, u / .5) : mix(-.12, 1.5 + o.hit, (u - .5) / .5); a = u < .5 ? 1 : 1 - sm((u - .8) / .2); o.p.scale.setScalar(u > .47 && u < .56 ? 1.05 : u > .5 ? .56 : .42); } else { const e = night ? -.12 : mix(.3, 1.2, o.hit); y = mix(3.2, e, u); a = 1 - sm((u - .88) / .12); o.p.scale.setScalar(night ? .42 : .3); }
        o.p.visible = on; o.p.position.set(o.x + (back && u > .5 ? (u - .5) * .3 : 0), y, o.z); o.p.material.opacity = a; o.p.material.color.setHex(night ? (back && u > .5 ? 0x8dfbe6 : 0xdfe9ff) : [0xff8d7a, 0x9df09a, 0x9cc4ff][o.c]); });
    };
  },
});

// ---- ② においを受けとる面：まきもの → 広げる → 人とくらべる（1マス＝1cm四方） ----
figure('fig3d-2', {
  bg: 0xf3e7d8, size: 7, fov: 30, hemi: 1.5, swing: .1, auto: 7, cam: { tgt: [0, 1.6, 0], dist: 12.5, th: .3, ph: .3 },
  steps: [
    { b: '①鼻の中', note: '犬の鼻の奥には、うすい骨がまきもののように折りたたまれています。すいこんだにおいのつぶが、その間を通ります。', cam: { tgt: [0, 1.5, 0], dist: 9.6, th: .55, ph: .22 } },
    { b: '②広げると', note: 'まきものを広げると、においを受けとる面はこんなに大きい。1マスが1cm四方で、110マス（95〜126cm²のまん中くらい）です。', cam: { tgt: [0, .5, -.1], dist: 11.6, th: 0, ph: .8 } },
    { b: '③くらべる', note: '人の面は約10cm²。切手2まいぶんくらいです。犬は、その約10倍の広さで、においをつかまえます。', cam: { tgt: [.62, .5, -.1], dist: 12.8, th: 0, ph: .8 } },
  ],
  build(s) {
    ground(s, { r: 9, color: 0xf7efe3, edge: 0xe2d2ba, y: -.02 });
    const C = .56, nx = 11, nz = 10, SX = 88, SZ = 20, geo = new THREE.PlaneGeometry(nx * C, nz * C, SX, SZ);
    const cv = document.createElement('canvas'); cv.width = 704; cv.height = 640; const q = cv.getContext('2d'); q.fillStyle = '#ee9aa0'; q.fillRect(0, 0, 704, 640); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { q.fillStyle = (i + j) % 2 ? '#f2a9ad' : '#e88d95'; q.fillRect(i * 64 + 2, j * 64 + 2, 60, 60); } q.fillStyle = 'rgba(255,240,235,.5)'; for (let i = 0; i < 900; i++) { q.beginPath(); q.arc(R() * 704, R() * 640, 2.2, 0, 7); q.fill(); } const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.anisotropy = 6;
    const sheet = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tx, side: THREE.DoubleSide, roughness: .55 })); sheet.castShadow = sheet.receiveShadow = true; s.scene.add(sheet); const P = geo.attributes.position, flat = Float32Array.from(P.array);
    // 半分ずつ左右にまいた形（鼻の左右）
    const roll = (u, v) => { const sd_ = u < 0 ? -1 : 1, a = Math.abs(u), th = (1 - a) * 13.2, r = .16 + (1 - th / 13.2) * .0 + th * .062; return [sd_ * (1.02 - Math.cos(th) * r), 1.75 + Math.sin(th) * r, v * 1.7 - .2]; };
    let k = 0; const shape = K => { for (let i = 0; i < P.count; i++) { const x = flat[i * 3], y = flat[i * 3 + 1], u = x / (nx * C / 2), [a, b, c] = roll(u, y / (nz * C / 2) * .82); const o = K * (1.4 - .4 * Math.abs(u)), e = sm(o); P.setXYZ(i, mix(a, x, e), mix(b, .1, e) + Math.sin(e * Math.PI) * .7, mix(c, -y, e)); } P.needsUpdate = true; geo.computeVertexNormals(); }; shape(0); let done = -1;
    // 鼻の外の形（すきとおった殻）と鼻先
    const shell = new THREE.Group(); s.scene.add(shell); const sm1 = mat(0xc27a35, { transparent: true, opacity: .2, depthWrite: false, side: THREE.DoubleSide, roughness: .4 }), pr = [[1.75, -2.6], [1.95, -1.6], [1.8, -.4], [1.45, .8], [1.15, 1.9], [.95, 2.6], [.5, 2.95], [0, 3.02]].map(p => new THREE.Vector2(...p)), sh = new THREE.Mesh(new THREE.LatheGeometry(pr, 40), sm1); sh.rotation.x = Math.PI / 2; sh.position.y = 1.75; sh.scale.set(1.12, 1, .98); shell.add(sh); const ns = add(s, new THREE.SphereGeometry(.62, 28, 20), mat(0x221a17, { roughness: .3 }), [0, 2.25, 2.7], shell); ns.scale.set(1.2, .8, .72); for (const e of [-1, 1]) add(s, new THREE.SphereGeometry(.15, 14, 10), 0x050403, [e * .3, 2.2, 3.1], shell);
    // においのつぶ
    const N = 70, im = new THREE.InstancedMesh(new THREE.SphereGeometry(.075, 10, 8), mat(0xffa62e, { emissive: 0xd97a00, emissiveIntensity: .35 }), N), off = Array.from({ length: N }, () => [R() < .5 ? -1 : 1, R(), R() * 6.28, R()]), M = new THREE.Matrix4(); im.frustumCulled = false; s.scene.add(im);
    // 人の面（10マス）
    const hu = new THREE.Group(); s.scene.add(hu); const hs = new THREE.InstancedMesh(new THREE.BoxGeometry(C * .94, .06, C * .94), mat(0x5b8fd0), 10); for (let i = 0; i < 10; i++) { M.makeTranslation((i % 2) * C, 0, Math.floor(i / 2) * C); hs.setMatrixAt(i, M); } hs.castShadow = true; hu.add(hs); hu.position.set(4.35, .1, -.6);
    const l1 = s.label('折りたたまれた、においの面', [0, 3.75, -.6], { acc: true }), l2 = s.label('においのつぶが入る', [.2, .35, 3.9], {}), l3 = s.label('犬 約110cm²', [0, .4, -3.1], { acc: true }), l4 = s.label('人 約10cm²', [4.6, .5, -1.4], {});
    return (t, dt) => {
      const g = s.step ? 1 : 0; k += (g - k) * Math.min(1, dt * 2.6); if (Math.abs(g - k) < .002) k = g; if (k !== done) { shape(k); done = k; }
      sheet.position.x += ((s.step === 2 ? -1.0 : 0) - sheet.position.x) * Math.min(1, dt * 3); sm1.opacity = .2 * (1 - sm(k * 3)); shell.visible = k < .4; ns.scale.setScalar(Math.max(.001, 1 - sm(k * 2.6))); if (k < .01) ns.scale.set(1.2, .8, .72);
      const h = s.step === 2 ? 1 : 0; hu.scale.setScalar(Math.max(.001, mix(hu.scale.x, h, Math.min(1, dt * 5)))); im.visible = k < .35;
      if (im.visible) { for (let i = 0; i < N; i++) { const o = off[i], u = (t * .16 + o[1]) % 1, a = sm(u * 2.2), b = cl((u - .4) / .6), z = mix(4.6, -2.0, u), ang = o[2] + b * 7, r = (.15 + o[3] * .75) * a, z0 = Math.min(1, Math.min(u, 1 - u) * 9); M.makeScale(z0, z0, z0); M.setPosition(o[0] * mix(.3, 1.02, a) + Math.cos(ang) * r, mix(2.15, 1.75, a) + Math.sin(ang) * r, z); im.setMatrixAt(i, M); } im.instanceMatrix.needsUpdate = true; }
      l1.show = l2.show = k < .2; l3.show = k > .85; l3.at(s.step === 2 ? -1 : 0, .4, -3.1); l4.show = s.step === 2;
    };
  },
});

// ---- ③ 見える広さ：上から見た扇形。ボールを頭のまわりに動かす ----
figure('fig3d-3', {
  bg: 0xdfead0, size: 8, fov: 30, hemi: 1.5, swing: .05, cam: { tgt: [0, 0, 0], dist: 18.2, th: 0, ph: 1.12 }, phMin: .5,
  steps: [
    { b: '人 約180°', note: '人は、両目が前を向いています。横より後ろは見えません。こい所は、両目で重なって見える約140°です。' },
    { b: '犬 約240°', note: '犬は、目が横よりについているので、ななめ後ろまで見えます。両目で重なる所（こい所）は約30〜60°と、せまくなります。' },
  ],
  ctl: [{ id: 'a', label: 'ボールの場所（まん前から横へ）', min: 0, max: 180, step: 1, val: 105, fmt: v => v + '°' }],
  build(s) {
    ground(s, { r: 6.4, color: 0xc9dcb0, edge: 0xa9c18b });
    const ring = new THREE.Mesh(new THREE.RingGeometry(5.28, 5.34, 90), mat(0x8aa56a, { side: THREE.DoubleSide })); ring.rotation.x = -Math.PI / 2; ring.position.y = .02; s.scene.add(ring);
    const fan = (c, o, y) => { const m = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, side: THREE.DoubleSide, depthWrite: false })); m.position.y = y; s.scene.add(m); let last = -1; m.set = d => { if (Math.abs(d - last) < .05) return; last = d; const P = [], n = 72, h = d * Math.PI / 360; for (let i = 0; i < n; i++) { const a = -h + i / n * h * 2, b = -h + (i + 1) / n * h * 2; P.push(0, 0, 0, Math.sin(a) * 5.2, 0, -Math.cos(a) * 5.2, Math.sin(b) * 5.2, 0, -Math.cos(b) * 5.2); } m.geometry.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); m.geometry.computeBoundingSphere(); }; return m; };
    const f1 = fan(0xf2a53a, .5, .05), f2 = fan(0xe2702a, .55, .07);
    // 人の頭
    const man = new THREE.Group(); s.scene.add(man); add(s, new THREE.SphereGeometry(.72, 30, 22), 0xf0c39d, [0, 1.25, 0], man); const hr = add(s, new THREE.SphereGeometry(.78, 30, 18, 0, Math.PI * 2, 0, Math.PI * .5), 0x3b2a20, [0, 1.3, .06], man); hr.rotation.x = .3; add(s, new THREE.CapsuleGeometry(.42, .9, 6, 16), 0x4b7fae, [0, .35, .05], man).rotation.z = Math.PI / 2; add(s, new THREE.ConeGeometry(.13, .3, 12), 0xe8b48c, [0, 1.15, -.78], man).rotation.x = -Math.PI / 2; for (const e of [-1, 1]) add(s, new THREE.SphereGeometry(.1, 14, 10), 0x22262b, [e * .26, 1.36, -.64], man);
    // 犬の頭
    const dg = new THREE.Group(); s.scene.add(dg); const fur = 0xc27a35; add(s, new THREE.SphereGeometry(.72, 30, 22), fur, [0, 1.1, .15], dg).scale.set(1, .9, 1.05); const mz = add(s, new THREE.CapsuleGeometry(.3, .75, 6, 18), 0xf7ecd9, [0, .92, -.82], dg); mz.rotation.x = Math.PI / 2; add(s, new THREE.SphereGeometry(.17, 16, 12), mat(0x1b1512, { roughness: .3 }), [0, 1.04, -1.46], dg); for (const e of [-1, 1]) { const q = add(s, new THREE.ConeGeometry(.27, .72, 16), fur, [e * .46, 1.75, .28], dg); q.scale.z = .5; q.rotation.z = -e * .22; add(s, new THREE.SphereGeometry(.11, 14, 10), 0x1b120c, [e * .45, 1.3, -.42], dg); } add(s, new THREE.CapsuleGeometry(.52, .9, 6, 18), fur, [0, .5, 1.25], dg).rotation.x = Math.PI / 2 - .3; const co = add(s, new THREE.TorusGeometry(.56, .08, 10, 30), 0xd6352b, [0, .78, .72], dg); co.rotation.x = .25;
    const ball = add(s, new THREE.SphereGeometry(.42, 28, 20), mat(0x2864dc, { roughness: .4 })), lb = s.label('見える', [0, 1.0, 0], { acc: true, obj: ball }), lA = s.label('約180°', [-3.3, .1, -2.6], { dk: true }), lB = s.label('両目で重なる 約140°', [0, .1, -2.7], { dk: true }), lF = s.label('▲ まん前', [0, .1, -5.6], {});
    let A = 180, B = 140;
    return (t, dt) => {
      const d = s.step === 1, e = Math.min(1, dt * 3.5); A += ((d ? 240 : 180) - A) * e; B += ((d ? 45 : 140) - B) * e; f1.set(A); f2.set(B); man.visible = !d; dg.visible = d;
      const a = s.v.a * Math.PI / 180; ball.position.set(Math.sin(a) * 4.1, .44 + Math.abs(Math.sin(t * 3)) * .25, -Math.cos(a) * 4.1); const see = s.v.a <= (d ? 120 : 90); lb.set(see ? '見える' : '見えない'); lb.el.classList.toggle('acc', see); ball.material.color.setHex(see ? 0x2864dc : 0x9aa3ab);
      lA.set(d ? '約240°' : '約180°'); lA.at(d ? -4.1 : -3.6, .1, d ? .2 : -1.6); lB.set(d ? '両目で重なる 約30〜60°' : '両目で重なる 約140°');
    };
  },
});
