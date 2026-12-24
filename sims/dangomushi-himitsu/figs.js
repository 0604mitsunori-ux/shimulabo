// ダンゴムシのひみつ：解説の3D図解（①節とあしの数 ②空気をすう白い所 ③赤ちゃんの育ち方）
import { THREE, figure, ground, add, mat, flow } from '../../assets/three/fig3d.js';
import { makeMushi, SEGS } from './mushi.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), mix = (a, b, k) => a + (b - a) * k, TAU = Math.PI * 2, io = x => x * x * (3 - 2 * x);
const SEC = { head: 0x3f7fc1, per: 0x2a9a86, ple: 0xe8983a, tel: 0x9468b5 }, HOT = 0xe5484d, LEG = 0xcdb994;
const WD = matchMedia('(max-width:640px)').matches ? 1 : 1.22;   // 横長の画面では少し引く
const curl = e => (j, s, f) => { f.z *= 1 - .40 * e; f.y -= .07 * e; };   // ひっくり返った時は、あしを内がわへ曲げてばたつかせる
const bone = (par, a, b, r0, r1, m) => { const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A), l = d.length(), c = new THREE.Mesh(new THREE.CylinderGeometry(r1, r0, l, 10), m); c.position.copy(A).add(B).multiplyScalar(.5); c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); c.castShadow = true; par.add(c); const j = new THREE.Mesh(new THREE.SphereGeometry(r1 * 1.05, 10, 8), m); j.position.copy(B); par.add(j); return c; };

// ① アリ・ダンゴムシ・エビ
figure('fig3d-1', {
  bg: 0xeef0e6, size: 8, fov: 30, swing: .1, phMin: .1, cam: { tgt: [0, .5, 0], dist: 14.5 * WD, th: .16, ph: .86 }, auto: 6,
  steps: [
    { b: 'ならべる', note: 'アリ・ダンゴムシ・エビをならべました。ダンゴムシは、どちらのなかまに見えますか？' },
    { b: '節で分ける', note: 'アリの体は、頭・胸・腹の3つ。ダンゴムシとエビは、どちらも頭1・胸7・腹5・尾1で、同じ14の節です。' },
    { b: 'あしの数', note: 'あしの数は、アリが6本、ダンゴムシが14本、エビ（歩くあし）が10本です。昆虫のあしは6本なので、ダンゴムシは昆虫ではありません。' },
  ],
  build(s) {
    ground(s, { r: 6.3, color: 0xe3dcc4, edge: 0xc9bd99 }); const legs = { ant: mat(0x3a2d26, { roughness: .4 }), ebi: mat(0xf0a48c, { roughness: .4 }), fa: mat(0x3a2d26, { roughness: .4 }), fe: mat(0xf0a48c, { roughness: .4 }) };
    const part = (par, c, geo, sc, pos) => { const g = new THREE.Group(), m = new THREE.Mesh(geo, mat(c, { roughness: .42 })); m.scale.set(...sc); m.castShadow = m.receiveShadow = true; g.add(m); g.position.set(...pos); par.add(g); g.m = m; g.x0 = pos[0]; return g; };
    const sph = new THREE.SphereGeometry(1, 30, 20);
    // アリ
    const an = new THREE.Group(); an.position.set(.1, 0, 3.05); s.scene.add(an); const A = [part(an, SEC.head, sph, [.46, .4, .5], [1.55, .72, 0]), part(an, SEC.per, sph, [.72, .33, .32], [.42, .72, 0]), part(an, SEC.ple, sph, [.86, .56, .6], [-1.25, .78, 0])]; const nd = new THREE.Mesh(sph, mat(SEC.ple)); nd.scale.set(.17, .24, .17); nd.position.set(.98, -.05, 0); A[2].add(nd);
    for (const q of [-1, 1]) { for (const [x, f] of [[.38, .75], [0, .02], [-.36, -.85]]) { bone(A[1], [x, -.05, q * .2], [x + f * .5, .28, q * .72], .07, .055, legs.ant); bone(A[1], [x + f * .5, .28, q * .72], [x + f, -.7, q * 1.2], .055, .025, legs.ant); } bone(A[0], [.3, .15, q * .18], [.75, .4, q * .42], .045, .04, legs.fa); bone(A[0], [.75, .4, q * .42], [1.3, .05, q * .6], .04, .03, legs.fa); const e = new THREE.Mesh(sph, mat(0x15181c, { roughness: .2 })); e.scale.setScalar(.09); e.position.set(.2, .12, q * .43); A[0].add(e); bone(A[0], [.4, -.1, q * .12], [.62, -.14, q * .02], .05, .03, legs.fa); }
    // ダンゴムシ
    const KK = 3.5, mg = new THREE.Group(); mg.scale.setScalar(KK); mg.position.set(0, 0, .15); s.scene.add(mg); const mu = makeMushi(); mg.add(mu.root); const cm = {}; for (const k in SEC) { cm[k] = mu.shell.clone(); cm[k].map = null; cm[k].color.setHex(SEC[k]); } const plain = mu.shell;
    // エビ
    const eb = new THREE.Group(); eb.position.set(.2, 0, -3.1); s.scene.add(eb); const E = []; { let x = 2.0, y = 1.02, a = 0; const W = [.42, .5, .56, .6, .62, .62, .61, .6, .6, .56, .5, .43, .35, .24], L = [.62, .27, .27, .27, .27, .27, .27, .27, .5, .48, .45, .42, .42, .3]; for (let i = 0; i < 14; i++) { const kd = i === 0 ? 'head' : i < 8 ? 'per' : i < 13 ? 'ple' : 'tel', l = L[i], r1 = W[i], r0 = i ? W[i - 1] : .2; if (i > 7) a += .17; x -= Math.cos(a) * l / 2; y -= Math.sin(a) * l / 2; const g = part(eb, SEC[kd], new THREE.CylinderGeometry(i > 7 ? r0 * .97 : r0, r1 * (i > 7 ? 1.05 : 1), l * (i > 7 ? 1.12 : 1), 30, 1), [1, 1, 1], [x, y, 0]); g.rotation.z = a; g.m.rotation.z = -Math.PI / 2; g.m.scale.set(1.12, 1, .82); x -= Math.cos(a) * l / 2; y -= Math.sin(a) * l / 2; E.push(g); } }
    { const h = E[0]; bone(h, [.2, .12, 0], [1.25, .34, 0], .1, .015, new THREE.MeshStandardMaterial({ color: SEC.head, roughness: .4 })); for (const q of [-1, 1]) { bone(h, [.3, .02, q * .14], [.42, .1, q * .32], .04, .04, legs.fe); const e = new THREE.Mesh(sph, mat(0x15181c, { roughness: .15 })); e.scale.setScalar(.1); e.position.set(.45, .12, q * .36); h.add(e); let p = [.3, -.1, q * .1]; for (let i = 1; i < 9; i++) { const n = [.3 + i * .14 - Math.max(0, i - 4) * .5, -.1 + Math.sin(i * .42) * .5, q * (.1 + i * .16)]; bone(h, p, n, .035, .03, legs.fe); p = n; } }
      for (let i = 3; i < 8; i++) for (const q of [-1, 1]) { const f = (5 - i) * .16; bone(E[i], [0, -.45, q * .2], [f * .5, -.38, q * .72], .06, .05, legs.ebi); bone(E[i], [f * .5, -.38, q * .72], [f, -1.02, q * 1.0], .05, .02, legs.ebi); }
      for (let i = 8; i < 13; i++) for (const q of [-1, 1]) { const f = new THREE.Mesh(sph, mat(0xf3c08a)); f.scale.set(.07, .2, .1); f.position.set(-.05, -.6, q * .16); E[i].add(f); }
      for (const q of [-1, -.5, .5, 1]) { const f = new THREE.Mesh(sph, mat(SEC.tel)); f.scale.set(.42, .04, .16); f.position.set(-.42, -.02, q * .27); f.rotation.y = q * .55; f.castShadow = true; E[13].add(f); } }
    const la = s.label('アリ', [-.6, 0, 1.75], { obj: an }), lm = s.label('ダンゴムシ', [0, 1.65, .15], { acc: true }), le = s.label('エビ', [.2, 1.9, 0], { obj: eb }), sec = [['頭', 0], ['胸 7つ', 4], ['腹 5つ', 10], ['尾', 13]].map(([t, i]) => { const l = s.label(t, [0, 0, 0], { dk: true, pri: -1 }); l.i = i; return l; });
    let e = 0, c = -1, gait = 0; const T = [['アリ', 'ダンゴムシ', 'エビ'], ['アリ：頭・胸・腹の3つ', 'ダンゴムシ：14の節', 'エビ：14の節'], ['アリ：6本', 'ダンゴムシ：14本', 'エビ：10本（歩くあし）']], nat = { a: [0x4a3527, 0x4a3527, 0x3b2a20], e: 0xf0987c }, col = new THREE.Color(), lc = new THREE.Color();
    return (t, dt) => {
      const st = s.step, g = st === 1 ? 1 : 0; e += (g - e) * Math.min(1, dt * 3.2); if (c !== st) { c = st; [la, lm, le].forEach((l, i) => l.set(T[st][i])); mu.seg.forEach((q, i) => { q.plate.material = st ? cm[SEGS[i].kind] : plain; }); mu.legCol(() => st === 2 ? HOT : LEG); }
      const q = Math.min(1, dt * 5); A.forEach((p, i) => { p.position.x = p.x0 + (1 - i) * e * .55; p.m.material.color.lerp(col.setHex(st ? [SEC.head, SEC.per, SEC.ple][i] : nat.a[i]), q); }); nd.material.color.copy(A[2].m.material.color); E.forEach((p, i) => { p.position.x = p.x0 + (6 - i) * e * .125; p.m.material.color.lerp(col.setHex(st ? SEC[i === 0 ? 'head' : i < 8 ? 'per' : i < 13 ? 'ple' : 'tel'] : nat.e), q); });
      legs.ant.color.lerp(lc.setHex(st === 2 ? HOT : 0x3a2d26), q); legs.ebi.color.lerp(lc.setHex(st === 2 ? HOT : 0xf0a48c), q); gait += dt * 5; mu.update({ x: .1, gait, go: st === 2 ? .75 : .25, spread: e * .10, t, feel: .5 }); mg.scale.setScalar(KK * (1 - .33 * e));
      sec.forEach(l => { l.show = st === 1; const g = mu.seg[l.i].g.position; l.at((g.x + mu.root.position.x) * mg.scale.x, .1, .15 + 1.75); });
    };
  },
});

// ② おなかの白い所で空気をすう
figure('fig3d-2', {
  bg: 0xe6eef0, size: 5, fov: 30, swing: .12, phMin: .05, cam: { tgt: [0, .9, 0], dist: 9 * WD, th: .5, ph: .5 }, auto: 6,
  steps: [
    { b: 'せなか', note: 'せなかはかたい板でおおわれています。空気をすう所は、おなかがわにあります。', cam: { tgt: [0, .7, 0], dist: 9 * WD, th: .5, ph: .45 } },
    { b: 'うら返す', note: 'うら返すと、胸に14本のあし。その後ろの「腹」には、ひらひらした短いあしがあります。', cam: { tgt: [0, .9, 0], dist: 8.2 * WD, th: .35, ph: .85 } },
    { b: '白い所', note: '腹のあしの前から2対に、白く見える所があります。ここで空気をすいます。', cam: { tgt: [-1.2, 1, 0], dist: 4.6 * WD, th: .25, ph: .95 } },
    { b: '空気', note: '白い所の中には、空気の通る細い管がたくさんあり、酸素が体に入ります。かわきすぎるとうまく働かないので、しめった所が好きなのです。', cam: { tgt: [-1.1, 1.15, 0], dist: 5.4 * WD, th: .5, ph: .7 } },
  ],
  build(s) {
    ground(s, { r: 4.4, color: 0x8d7a5c, edge: 0x6e5d44 }); const K = 4, w = new THREE.Group(); w.scale.setScalar(K); s.scene.add(w); const f = new THREE.Group(); w.add(f); const mu = makeMushi(); f.add(mu.root); mu.legCol(() => LEG);
    const leaf = add(s, new THREE.SphereGeometry(1, 30, 12, 0, TAU, 0, Math.PI / 2), mat(0xb98a4a, { roughness: .8 }), [.2, -.06, .3]); leaf.scale.set(4, .16, 2.4);
    const l1 = s.label('空気をすう白い所（2対）', [-1.25, 1.9, -.4], { acc: true }), l2 = s.label('胸のあし 14本', [1.1, 2.1, .4]), l3 = s.label('酸素', [-1.0, 2.4, 1.2]), l4 = s.label('せなかの板', [0, 1.75, 0]);
    const air = []; for (const z of [-1, 1]) for (const i of [8, 9]) { const x = SEGS[i].x * K; air.push(flow(s, [[x - .3 + i * .05, 3.0, z * 1.5], [x, 2.1, z * .8], [x, 1.35, z * .3], [x + .1, .95, z * .1]], { n: 13, color: 0x3aa0e8, size: .05, speed: .22, spread: .16 })); }
    let k = 0, gait = 0; const wm = mu.lungs[0].material;
    return (t, dt) => {
      const st = s.step; k = cl(k + (st ? 1 : -1) * dt * .9); const e = io(k); f.rotation.x = Math.PI * e; f.position.y = .10 + Math.sin(Math.PI * e) * .28 + e * .30; gait += dt * (4 + 3 * e); mu.update({ gait, go: .55, t, feel: .8, feet: curl(e) });
      wm.emissive.setHex(st > 1 ? 0xfff2c0 : 0xffffff); wm.emissiveIntensity = st > 1 ? .35 + .3 * Math.sin(t * 4) : .12; air.forEach(a => { a.on = st === 3; }); l1.show = st >= 2 && k > .9; l2.show = st === 1 && k > .9; l3.show = st === 3; l4.show = st === 0;
    };
  },
});

// ③ 保育のう と 赤ちゃんのあし
figure('fig3d-3', {
  bg: 0xf1eee2, size: 6, fov: 30, swing: .1, phMin: .05, cam: { tgt: [0, .8, 0], dist: 9 * WD, th: .3, ph: .8 }, auto: 6.5,
  steps: [
    { b: '卵', note: 'お母さんをうら返した所です。胸のあしの間に「保育のう」という、うすい膜のふくろがあり、中で卵を守ります。', cam: { tgt: [.3, .9, 0], dist: 7.4 * WD, th: .3, ph: .9 } },
    { b: 'かえる', note: '卵は、ふくろの中でかえります。かえったあとも、3〜4日ほどは、ふくろの中にいます。', cam: { tgt: [.4, 1, 0], dist: 5.6 * WD, th: .15, ph: 1.0 } },
    { b: '外へ出る', note: '白っぽい赤ちゃんが、歩いて出てきます。1回に平均100匹ほどです。', cam: { tgt: [.6, .5, .6], dist: 9.4 * WD, th: .55, ph: .5 } },
    { b: 'あしの数', note: '生まれたばかりの赤ちゃん（手前）のあしは12本。最後の1対がまだありません。皮をぬいで育つと、14本（奥）になります。', cam: { tgt: [0, .6, 0], dist: 8.4 * WD, th: .12, ph: 1.0 } },
  ],
  build(s) {
    ground(s, { r: 5.2, color: 0xd9ccaa, edge: 0xbfae86 }); const K = 4, mk = (sc, tint) => { const w = new THREE.Group(); w.scale.setScalar(sc); s.scene.add(w); const f = new THREE.Group(); w.add(f); const m = makeMushi({ tint: 0xffffff }); if (tint) { m.shell.map = null; m.shell.color.setHex(tint); } f.add(m.root); return { w, f, m }; };
    const mom = mk(K), bag = new THREE.Mesh(new THREE.SphereGeometry(1, 34, 22), mat(0xffe9b8, { transparent: true, opacity: .34, roughness: .15, depthWrite: false, side: THREE.DoubleSide })); bag.scale.set(.30, .085, .15); bag.position.set(.02, .105, 0); mom.f.add(bag); mom.m.legCol(() => LEG);
    const N = 34, eg = new THREE.InstancedMesh(new THREE.SphereGeometry(.031, 16, 12), mat(0xf4c542, { roughness: .3 }), N), ep = Array.from({ length: N }, (_, i) => { const a = i * 2.4, r = Math.sqrt((i + .5) / N); return [Math.cos(a) * r * .235 + .02, .105 - .03 * Math.sqrt(1 - r * r) - (i % 3) * .008, Math.sin(a) * r * .112, i * 1.7]; }); mom.f.add(eg);
    const bb = new THREE.InstancedMesh(new THREE.CapsuleGeometry(.018, .035, 6, 12).rotateZ(Math.PI / 2), mat(0xfffaf0, { roughness: .5 }), N); mom.f.add(bb); const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), P = new THREE.Vector3(), C = new THREE.Vector3();
    const kids = Array.from({ length: 5 }, (_, i) => { const q = mk(.95, 0xf2ead8); q.a = [.5, -.35, 1.1, -1.1, .1][i]; q.d = i * .55; q.m.legCol(() => 0xefe4cc); return q; }), two = [mk(3.0, 0xf2ead8), mk(3.5, 0xb9b4ab)]; two.forEach((q, i) => { q.w.position.set(0, 0, i ? -1.35 : 1.45); q.f.rotation.x = Math.PI; q.f.position.y = .39; q.m.legCol(j => j === 7 ? HOT : 0xe9dcc0); });
    const L = { a: s.label('保育のう', [.1, 1.95, 0], { acc: true }), b: s.label('卵', [1.0, 1.7, .7]), c: s.label('かえった赤ちゃん', [.9, 1.8, .8]), d: s.label('赤ちゃん', [1.6, .2, 3.1], { acc: true }), e: s.label('お母さん', [-1.2, 1.75, -1]), f: s.label('生まれたて：12本', [0, 1.35, 1.1]), g: s.label('育つと：14本', [0, 1.6, -1.9], { acc: true }), h: s.label('ふえた1対', [-2.7, .9, -.4], { dk: true }) };
    let k = 1, gait = 0, h = 0;
    return (t, dt) => {
      const st = s.step; k = cl(k + (st < 2 ? 1 : -1) * dt * 1.4); const e = io(k); mom.w.visible = st < 3; mom.w.position.set(st === 2 ? -1.2 * (1 - e) : 0, 0, st === 2 ? -1.0 * (1 - e) : 0); mom.f.rotation.x = Math.PI * e; mom.f.position.y = e * .40 + Math.sin(Math.PI * e) * .2; gait += dt * 5; mom.m.update({ gait, go: .4, t, feel: .7, feet: curl(e * .7) }); h += ((st >= 1 ? 1 : 0) - h) * Math.min(1, dt * 2.5); bag.visible = eg.visible = bb.visible = st < 2;
      if (st < 2) { for (let i = 0; i < N; i++) { const q = ep[i], j = cl(h * 1.7 - (i % 7) * .1), wob = Math.sin(t * 5 + q[3]) * .006 * j; M.compose(P.set(q[0] + wob, q[1], q[2]), Q.identity(), C.setScalar(Math.max(.001, 1 - j))); eg.setMatrixAt(i, M); M.compose(P.set(q[0] + wob, q[1], q[2] + wob), Q.setFromEuler(E.set(0, q[3] + Math.sin(t * 3 + i) * .35 * j, 0)), C.setScalar(Math.max(.001, j))); bb.setMatrixAt(i, M); } eg.instanceMatrix.needsUpdate = bb.instanceMatrix.needsUpdate = true; }
      kids.forEach(q => { q.w.visible = st === 2; if (st !== 2) return; const u = cl(((s.st - .7 - q.d * .8) % 9) / 4.6), d = .3 + u * 2.9, x = -.6 + Math.cos(q.a - .5) * d, z = -.4 - Math.sin(q.a - .5) * d; q.w.scale.setScalar(.95 * cl(u * 7, .001, 1)); q.w.position.set(x, 0, z); q.m.update({ yaw: q.a - .5, gait: gait * 1.8 + q.d, go: u < 1 ? 1 : 0, t, leg7: 0 }); });
      two.forEach((q, i) => { q.w.visible = st === 3; if (st === 3) q.m.update({ yaw: 0, gait: gait * .7, go: .6, t, leg7: i ? cl(s.st - .8) : 0, feet: curl(1) }); });
      L.a.show = st === 0; L.b.show = st === 0; L.c.show = st === 1; L.d.show = st === 2 && s.st > 2; L.e.show = st === 2; L.f.show = L.g.show = st === 3; L.h.show = st === 3 && s.st > 1.4;
    };
  },
});
