// ご飯の食べ方：解説の中の3D図解3枚（①歯の役目 ②でんぷんが麦芽糖に ③飲みこむとき気管にふた）。すべて大きさを強調した模式図
import { figure, mat } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
import { THREE, V3, cl, mix, sm, rng, merge, toothGeo, riceGeo, X } from './parts.js?v=2';
const PI = Math.PI, VC = o => new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .35, ...o });
const add = (p, g, m, x = 0, y = 0, z = 0) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
const m4 = new THREE.Matrix4(), q4 = new THREE.Quaternion(), e4 = new THREE.Euler(), p4 = V3();

// ---- ① 歯の役目 ----
figure('fig3d-1', { bg: 0xfbe9e2, size: 13, fov: 30, hemi: 1.6, swing: .16, auto: 6, cam: { tgt: [-9, 0, 0], dist: 9, th: .95, ph: .1 },
  steps: [{ b: '前歯', note: '前歯は、ふちがうすい板の形。包丁のように、食べ物をかみ切ります。', cam: { tgt: [-9, 0, 0], dist: 8.8, th: 1.0, ph: .08 } }, { b: '犬歯', note: '犬歯は、先がとがっています。かみついて、引きさくのがとくいです。', cam: { tgt: [0, 0, 0], dist: 8.6, th: .3, ph: .1 } }, { b: '奥歯', note: '奥歯の上は山と谷。ご飯つぶを、すりばちのようにすりつぶします。', cam: { tgt: [9, -.1, 0], dist: 8.8, th: .35, ph: .3 } }],
  build(s) {
    const tm = VC({ emissive: 0xfff2d8, emissiveIntensity: .16 }), T = ['i', 'c', 'm'].map((k, i) => { const x = [-9, 0, 9][i], g = merge(toothGeo(k, true, 1.7, 30, 22)), U = new THREE.Group(), D = new THREE.Group(); s.scene.add(U, D); add(U, g, tm).rotation.x = PI; add(D, g, tm); for (const o of [U, D]) { const gum = add(o, new THREE.SphereGeometry(1, 30, 16), mat(0xe58b8e, { roughness: .45, transparent: true, opacity: .55, depthWrite: false }), 0, o === U ? 2.55 : -2.55, 0); gum.scale.set(1.35, 1.0, 1.1); gum.castShadow = false; } return { x, U, D }; });
    const car = [0, 1].map(j => { const o = add(s.scene, rbox(.55, .55, 1.5, .1), mat(0xf08a3a), -9, 0, j ? 1.1 : -.5); return o; });
    const meat = [0, 1].map(j => { const o = add(s.scene, new THREE.SphereGeometry(.62, 24, 16), mat(0xa9553a)); o.scale.set(1.3, .62, .9); return o; });
    const N = 26, KM = 6, rm = new THREE.InstancedMesh(riceGeo(9, 7), mat(0xffffff, { roughness: .35, emissive: 0xffffff, emissiveIntensity: .22 }), N * KM); rm.castShadow = true; rm.frustumCulled = false; s.scene.add(rm); const R = rng(5), P = [...Array(N)].map(() => [R() * 2 - 1, R(), R() * 2 - 1, R() * 6, [...Array(KM)].map(() => [R() - .5, R() - .5, R() - .5])]);
    s.label('うすい板の形', [-9, 1.15, .8], { pri: 1 }); s.label('とがった形', [0, 1.5, .8], { pri: 1 }); s.label('山と谷がある', [9, -1.35, 1.1], { pri: 1 }); const act = [s.label('かみ切る', [-9, -.2, 2], { acc: true }), s.label('引きさく', [0, -1.0, 1.2], { acc: true }), s.label('すりつぶす', [9, 1.2, 1.2], { acc: true })];
    return (t, dt) => { const c = s.st % 3.2, bite = i => s.step === i ? sm(.3, 1.2, c) * (1 - sm(2.4, 3, c)) : 0;
      T.forEach((o, i) => { const b = bite(i), gp = [mix(1.0, .06, b), mix(1.1, .1, b), mix(.95, .3, b)][i], sl = i === 2 && s.step === 2 ? .22 * Math.sin(s.st * 7) * b : 0; o.U.position.set(o.x + sl, gp, i === 0 ? .06 : 0); o.D.position.set(o.x - sl, -gp, i === 0 ? -.06 : 0); act[i].show = s.step === i && b > .5; });
      const b0 = bite(0), cut = sm(.9, 1.2, c) * (s.step === 0 ? 1 : 0) * (1 - sm(3, 3.2, c)); car[0].position.z = -.75 - cut * .1; car[1].position.z = .75 + cut * .55; car[1].rotation.x = cut * .5; car[1].position.y = -cut * .35;
      const te = s.step === 1 ? sm(1.2, 2, c) * (1 - sm(3, 3.2, c)) : 0; meat.forEach((o, j) => { o.position.set((j ? 1 : -1) * (.55 + te * .6), te * (j ? .12 : -.1), 0); o.rotation.z = (j ? 1 : -1) * te * .35; });
      const cr = s.step === 2 ? sm(.8, 2.2, c) * (1 - sm(3.05, 3.2, c)) : 0, k = 1 + Math.round(cr * (KM - 1)), r = Math.pow(1 / k, 1 / 3), h = mix(.95, .3, bite(2)); let n = 0; for (const g of P) for (let j = 0; j < KM; j++) { if (j >= k) { m4.makeScale(0, 0, 0); } else { p4.set(9 + g[0] * (.75 + cr * .2) + g[4][j][0] * cr * .5, (g[1] * 2 - 1) * h * .7, g[2] * .7 + g[4][j][2] * cr * .5); e4.set(g[3], g[3] * 2 + j, g[3] * .5); q4.setFromEuler(e4); m4.compose(p4, q4, V3(.3 * r, .15 * r, .15 * r)); } rm.setMatrixAt(n++, m4); } rm.instanceMatrix.needsUpdate = true; };
  } });

// ---- ② でんぷん → 麦芽糖 ----
figure('fig3d-2', { bg: 0xeaf5ef, size: 7, fov: 30, hemi: 1.6, swing: .2, auto: 6.5, cam: { tgt: [0, .1, 0], dist: 15.6, th: .16, ph: .32 },
  steps: [{ b: '長いまま', note: 'でんぷんは、ブドウ糖が長くつながったもの。長いままだと、あまり甘くありません。' }, { b: '酵素が切る', note: 'だ液の酵素（こうそ）が、くさりを2つずつに切っていきます。' }, { b: '麦芽糖に', note: '2つつながった「麦芽糖」になると、甘く感じます。だから、かむと甘くなるのです。' }],
  build(s) {
    const N = 12, hx = new THREE.CylinderGeometry(.42, .42, .34, 6); hx.rotateX(PI / 2); const wm = mat(0xf7f3e6, { roughness: .4, emissive: 0xffffff, emissiveIntensity: .14 }), gm = mat(0xf6b93b, { roughness: .35 }), B = [], K = [];
    for (let i = 0; i < N; i++) B.push(add(s.scene, hx, wm.clone())); for (let i = 0; i < N - 1; i++) { const c = new THREE.CylinderGeometry(.1, .1, 1, 10); c.rotateZ(PI / 2); K.push(add(s.scene, c, mat(0xc9503a))); }
    // 酵素：口のような切れこみのあるかたまり
    const en = new THREE.Group(); s.scene.add(en); const eg = new THREE.SphereGeometry(1, 40, 28), ep = eg.attributes.position; for (let i = 0; i < ep.count; i++) { const x = ep.getX(i), y = ep.getY(i), z = ep.getZ(i), n = 1 + .07 * Math.sin(x * 6 + 1) * Math.sin(y * 5) * Math.sin(z * 6), d = y < 0 ? 1 - .62 * Math.exp(-(x * x) / .16) * sm(0, -.8, y) : 1; ep.setXYZ(i, x * n, y * n * d, z * n); } eg.computeVertexNormals(); add(en, eg, mat(0x4aa3c9, { roughness: .4 })).scale.set(1.15, 1, 1);
    const tg = add(s.scene, new THREE.SphereGeometry(1, 60, 30), mat(0xe58b8e, { roughness: .5 }), 0, -3.1, 0); tg.scale.set(8.2, 1.6, 3.7); const Rt = rng(9), pg = new THREE.SphereGeometry(.16, 10, 7), pm = mat(0xd97478); for (let i = 0; i < 70; i++) { const x = Rt() * 2 - 1, z = Rt() * 2 - 1, q = x * x + z * z; if (q > .85) continue; add(s.scene, pg, pm, x * 8.2, -3.1 + 1.6 * Math.sqrt(1 - q), z * 3.7); }
    const l = { a: s.label('でんぷん（長いくさり）', [0, 2, 0], { acc: true }), g: s.label('ブドウ糖', [-5, 1.9, 0]), e: s.label('だ液の酵素', [0, 0, 0], { acc: true }), m: s.label('麦芽糖＝2つ組', [0, 1.6, 0], { acc: true }), t: s.label('舌', [-4.4, -2.3, 3]) };
    const base = i => V3((i - (N - 1) / 2) * .98, .95 + Math.sin(i * .9) * .28, Math.cos(i * .7) * .3), gold = new THREE.Color(0xf6b93b), wh = new THREE.Color(0xf7f3e6), Q = [];
    return (t, dt) => { const st = s.step, u = st === 0 ? 0 : st === 1 ? cl(s.st / 5) : 1, xe = mix(-6.4, 6.4, u), dr = st === 2 ? sm(0, 1.6, s.st) : 0;
      for (let i = 0; i < N; i++) { const p = Math.floor(i / 2), cx = ((p * 2 + .5) - (N - 1) / 2) * .98, cut = st === 0 ? 0 : sm(cx + .8, cx + 1.8, xe), q = base(i); q.y += Math.sin(t * 1.4 + i * (cut ? 0 : .6) + p * cut) * .09; q.x += (p - 2.5) * .12 * cut; q.y -= cut * .25 * (p % 2 ? 1 : -.6); q.z += cut * (p % 2 ? .7 : -.4); q.y = mix(q.y, -1.12, dr); q.z = mix(q.z, p % 2 ? 1.1 : -.5, dr); Q[i] = q; B[i].position.copy(q); B[i].material.color.copy(wh).lerp(gold, cut); B[i].material.emissiveIntensity = .14 * (1 - cut); }
      for (let i = 0; i < N - 1; i++) { const a = Q[i], b = Q[i + 1], c = K[i], d = b.clone().sub(a), joint = i % 2 === 1; c.position.copy(a).add(b).multiplyScalar(.5); c.scale.x = Math.max(.01, d.length() - .7); c.quaternion.setFromUnitVectors(V3(1, 0, 0), d.normalize()); const xj = (i + .5 - (N - 1) / 2) * .98; c.visible = !joint || xj > xe - .1 || st === 0; }
      en.visible = st === 1; en.position.set(xe, 2.05 - .28 * Math.abs(Math.sin(s.st * PI * 1.2)), .1); l.a.show = st === 0; l.g.show = st === 0; l.e.show = st === 1; l.e.at(xe, 3.5, 0); l.m.show = st === 2; l.m.at(0, .1, 1); l.t.show = true; };
  } });

// ---- ③ 飲みこむとき ----
figure('fig3d-3', { bg: 0xf3f1ea, size: 7, fov: 30, hemi: 1.7, swing: .16, auto: 5.5, cam: { tgt: [-.3, .35, .4], dist: 17.5, th: .3, ph: .1 },
  steps: [{ b: '息をする', note: '息をしているときは、ふたが上がっていて、空気が気管へ通ります。' }, { b: 'ごくん', note: '飲みこむいっしゅん、ふた（喉頭蓋）が下りて、気管の入り口をふさぎます。', cam: { tgt: [-.1, .2, .4], dist: 13, th: .3, ph: .1 } }, { b: '食道へ', note: '食べ物は、後ろ側の食道へ進みます。通ったら、ふたはまた開きます。', cam: { tgt: [-.1, -.7, .4], dist: 14.5, th: .3, ph: .1 } }],
  build(s) {
    const sk = mat(0xf6c6ab, { roughness: .6, emissive: 0xf0a888, emissiveIntensity: .12 }), ins = mat(0xc9606a, { roughness: .55 }), D = 1.5, ex = { depth: D, bevelEnabled: true, bevelSize: .06, bevelThickness: .06, bevelSegments: 2, curveSegments: 40 };
    const pc = (pts, m) => { const sh = new THREE.Shape(); sh.moveTo(...pts[0]); for (const p of pts.slice(1)) p.length === 2 ? sh.lineTo(...p) : sh.quadraticCurveTo(...p); sh.closePath(); return add(s.scene, new THREE.ExtrudeGeometry(sh, ex), m); };
    pc([[-3.6, 3.85], [-1.2, 4.15, .1, 3.95], [1.0, 3.6, 1.15, 1.6], [1.15, .4, 1.0, -.5], [1.0, -4.2], [2.7, -4.2], [2.7, 3], [2.7, 5.2, 0, 5.2], [-2.7, 5.2], [-3.3, 5.1, -4.5, 4.3], [-4.9, 3.75, -4.2, 3.7]], sk);
    pc([[-3.5, 3.0], [-1.9, 2.98], [-1.1, 2.9, -.85, 2.62], [-.8, 2.4, -1.0, 2.35], [-2.2, 2.55, -3.3, 2.05], [-3.7, 2.4, -3.5, 3.0]], sk);
    pc([[-3.3, 1.35], [-2.3, 1.95, -1.4, 1.6], [-.85, 1.35, -.82, .6], [-.8, .1, -.95, -.4], [-.95, -4.2], [-2.5, -4.2], [-2.5, -1.7], [-3.5, -1.3, -3.4, -.2], [-3.6, .6, -3.3, 1.35]], sk);
    pc([[.3, -4.2], [.3, -.7], [.15, -.25, 0, -.7], [0, -4.2]], sk);
    const bk = add(s.scene, new THREE.BoxGeometry(5.9, 9.1, .1), ins, -.35, .45, -.08); bk.castShadow = false; for (let i = 0; i < 6; i++) add(s.scene, rbox(.2, .34, 1.1, .08), mat(0xeef3f6), -1.0, -1.1 - i * .55, .8);
    const tn = add(s.scene, new THREE.SphereGeometry(1, 28, 18), mat(0xe07f86, { roughness: .45 }), -2.0, 1.35, .78); tn.scale.set(1.3, .5, .72);
    const flap = new THREE.Group(); flap.position.set(-.86, -.08, .78); s.scene.add(flap); const fg = rbox(1.2, .17, 1.25, .08); fg.translate(.58, 0, 0); add(flap, fg, mat(0xf2b632, { roughness: .4 }));
    const pal = new THREE.Group(); pal.position.set(-.95, 2.6, .78); s.scene.add(pal); const pg = rbox(1.15, .24, 1.25, .1); pg.translate(.5, 0, 0); add(pal, pg, mat(0xe79a8c, { roughness: .5 }));
    const food = new THREE.Group(); s.scene.add(food); add(food, new THREE.SphereGeometry(.34, 22, 16), mat(0xfffbea)); for (let i = 0; i < 26; i++) { const a = i * 2.4, y = 1 - 2 * (i + .5) / 26, r = Math.sqrt(1 - y * y), g = add(food, riceGeo(7, 5), mat(0xfffef6), Math.cos(a) * r * .33, y * .33, Math.sin(a) * r * .33); g.scale.set(.15, .08, .08); g.rotation.set(a, a * 2, a); }
    const NA = 34, air = new THREE.InstancedMesh(new THREE.SphereGeometry(.09, 10, 8), mat(0x3f9ad6, { emissive: 0x1f6fa8, emissiveIntensity: .35 }), NA); air.frustumCulled = false; s.scene.add(air); const ac = new THREE.CatmullRomCurve3([V3(-4.4, 3.35, .78), V3(-2, 3.45, .78), V3(-.2, 3.25, .78), V3(.35, 2, .78), V3(.1, .6, .78), V3(-.4, -.6, .78), V3(-.48, -2.4, .78), V3(-.48, -4.4, .78)]);
    const fc = new THREE.CatmullRomCurve3([V3(-2.6, 2.05, .78), V3(-1.3, 2.0, .78), V3(-.2, 1.5, .78), V3(.35, .6, .78), V3(.62, -.4, .78), V3(.65, -2.2, .78), V3(.65, -4.3, .78)]);
    const l = { f: s.label('ふた（喉頭蓋）', [0, 0, 0], { acc: true }), k: s.label('気管（空気）', [-2.0, -2.7, 1.6], { pri: 1 }), e: s.label('食道（食べ物）', [2.0, -2.5, 1.6], { pri: 1 }), t: s.label('舌', [-2.6, .75, 1.7]), a: s.label('空気', [-2.6, 3.9, 1.6]), g: s.label('ご飯', [0, 0, 0]) }; let c = 0, pc2 = 0;
    return (t, dt) => { const st = s.step, u = st === 0 ? 0 : st === 1 ? mix(.1, .5, sm(.3, 3, s.st)) : mix(.5, 1, sm(.2, 3.2, s.st)), tc = st === 0 ? 0 : st === 1 ? sm(.7, 1.7, s.st) : 1 - sm(2.6, 3.8, s.st); c += (tc - c) * Math.min(1, dt * 9 || 1);
      flap.rotation.z = mix(1.25, -.06, c); pal.rotation.z = mix(-.75, .22, c); fc.getPoint(cl(u), food.position); food.visible = st > 0 && u < .985; food.rotation.z = -u * 9;
      const flow = 1 - c; for (let i = 0; i < NA; i++) { const q = (t * .16 + i / NA) % 1; ac.getPoint(q, p4); p4.x += Math.sin(i * 7) * .16; p4.z += Math.cos(i * 5) * .3; const sc = flow > .85 ? 1 : 0; m4.makeScale(sc, sc, sc).setPosition(p4); air.setMatrixAt(i, m4); } air.instanceMatrix.needsUpdate = true;
      l.f.at(-2.35, -.75, 1.6); l.a.show = c < .2; l.g.show = food.visible; l.g.at(food.position.x, food.position.y + .5, 1.6); };
  } });
