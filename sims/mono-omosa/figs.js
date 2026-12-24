// 物と重さ：解説の3D図解（①形をかえても、つぶの数が同じだから重さは同じ ②同じ大きさの鉄1こと木16こがつり合う）
import { THREE, figure, mat, add } from '../../assets/three/fig3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), sm = x => { x = cl(x); return x * x * (3 - 2 * x); }, PI = Math.PI;
// 机
function desk(s, y = 0) { const m = add(s, rbox(12, 0.3, 6.4, 0.1), 0xd9b98a, [0, y - 0.15, 0]); m.castShadow = false; return m; }
// 数字の出る画面（文字を描いた板）
function display(w, h, bg = '#dfe9d2', fg = '#1f2b22') { const cv = document.createElement('canvas'); cv.width = 320; cv.height = Math.round(320 * h / w); const c = cv.getContext('2d'), tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: tex })); let old = ''; m.set = x => { if (x === old) return; old = x; c.fillStyle = bg; c.fillRect(0, 0, cv.width, cv.height); c.fillStyle = fg; c.font = '800 ' + Math.round(cv.height * 0.72) + 'px system-ui, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(x, cv.width / 2, cv.height * 0.54); tex.needsUpdate = true; }; return m; }
// つぶをすきまなく積んだ並び（中心に近い順に n こ）
function pack(n, d, { flat = 0 } = {}) { const a = []; for (let k = flat ? 0 : -5; k <= (flat ? flat - 1 : 5); k++) for (let j = -9; j <= 9; j++) for (let i = -9; i <= 9; i++) a.push([d * (i + (j & 1) * 0.5 + (k & 1) * 0.5), d * k * 0.816, d * (j * 0.866 + (k & 1) * 0.289)]); const R = p => flat ? Math.hypot(p[0], p[2]) : Math.hypot(...p); a.sort((p, q) => R(p) - R(q)); const r = a.slice(0, n), y = Math.min(...r.map(p => p[1])); return r.map(p => [p[0], p[1] - y + d * 0.5, p[2]]); }

figure('fig3d-1', {
  bg: 0xe9f1f0, size: 6, fov: 30, swing: 0.12, phMin: 0, cam: { tgt: [0.3, 0.92, 0], dist: 8.4, th: 0.3, ph: 0.32 }, auto: 6,
  steps: [
    { b: '丸い', note: 'ねん土を、100この小さなつぶの集まりと考えます。1つぶが1 gなら、100つぶで100 gです。' },
    { b: '平ら', note: '平らにすると、つぶのならび方が変わりました。でも、つぶは100このまま。重さも100 gのままです。' },
    { b: '分ける', note: '細かく分けても、つぶは1つもへっていません。全部のせれば、やっぱり100 gです。' },
    { b: '1つ外す', note: 'かけらを1つ外に出すと、のっているつぶが90こにへります。だから、90 gになります。' },
  ],
  build(s) {
    desk(s); const TOP = 0.78, d = 0.262, N = 100; add(s, rbox(3.5, 0.5, 2.7, 0.14), 0xf6f7f5, [0, 0.27, 0]); add(s, new THREE.CylinderGeometry(0.32, 0.4, 0.14, 30), 0xb9c4c8, [0, 0.58, 0]); add(s, new THREE.CylinderGeometry(1.76, 1.7, 0.1, 64), mat(0xe3eaed, { metalness: 0.25, roughness: 0.36 }), [0, 0.7, 0]);
    const bz = add(s, rbox(1.62, 0.42, 0.06, 0.03), 0x37505c, [0, 0.27, 1.37]); bz.castShadow = false; const ds = display(1.5, 0.34); ds.position.set(0, 0.27, 1.412); s.scene.add(ds);
    const ball = pack(N, d), flat = pack(N, d, { flat: 2 }), lump = pack(10, d), at = [[0, 0], ...Array.from({ length: 9 }, (_, i) => [1.27 * Math.cos(i * 2 * PI / 9 + 0.35), 1.27 * Math.sin(i * 2 * PI / 9 + 0.35)])], OUT = 1 + 0;      // OUT＝外に出すかけら
    const sp = [], rm = []; for (let i = 0; i < N; i++) { const g = Math.floor(i / 10), p = lump[i % 10], c = at[g]; sp.push([p[0] + c[0], p[1] + TOP, p[2] + c[1]]); rm.push(g === OUT ? [p[0] + 2.6, p[1], p[2] + 1.0] : sp[i]); }
    const near = (from, to) => { const left = to.map((p, i) => i), out = []; from.forEach(p => { let b = 0, bd = 1e9; left.forEach((q, j) => { const e = (to[q][0] - p[0]) ** 2 + (to[q][1] - p[1]) ** 2 + (to[q][2] - p[2]) ** 2; if (e < bd) { bd = e; b = j; } }); out.push(to[left.splice(b, 1)[0]]); }); return out; };   // 近いつぶどうしを対応させる
    const up = a => a.map(p => [p[0], p[1] + TOP, p[2]]), S = [near(sp, up(ball)), near(sp, up(flat)), sp, rm], cur = S[0].map(p => p.slice()), del = cur.map(() => Math.random() * 0.25);
    const im = new THREE.InstancedMesh(new THREE.SphereGeometry(d * 0.56, 18, 13), mat(0xffffff, { roughness: 0.62 }), N), M = new THREE.Matrix4(), C = new THREE.Color(); im.castShadow = im.receiveShadow = true; im.frustumCulled = false; s.scene.add(im); for (let i = 0; i < N; i++) im.setColorAt(i, C.setHSL(0.055 + (i % 7) * 0.003, 0.5, 0.36 + (i * 37 % 11) * 0.01));
    const L = s.label('', [0, 2.6, 0], { acc: true }), lo = s.label('外に出した10つぶ', [2.5, 0.62, 1.0]); let from = cur.map(p => p.slice()), last = -1;
    return t => {
      const k = s.step; if (k !== last) { from = cur.map(p => p.slice()); last = k; } const u = s.st / 1.15;
      for (let i = 0; i < N; i++) { const e = sm(u - del[i]), a = from[i], b = S[k][i], far = Math.hypot(b[0] - a[0], b[2] - a[2]); cur[i] = [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e + Math.sin(PI * e) * (0.12 + far * 0.3), a[2] + (b[2] - a[2]) * e]; M.makeTranslation(...cur[i]); im.setMatrixAt(i, M); } im.instanceMatrix.needsUpdate = true;
      const on = k === 3 ? 100 - Math.round(10 * cl((u - 0.35) / 0.5)) : 100; ds.set(on + ' g'); L.set('つぶ ' + on + 'こ ＝ ' + on + ' g'); L.at(0, [2.55, 1.75, 1.85, 1.85][k], 0); lo.show = k === 3 && u > 1.2;
    };
  },
});

// ② てんびん：鉄1こ（212.5 g）と、同じ大きさの木（1こ13.5 g）
figure('fig3d-2', {
  bg: 0xf0ebe1, size: 7, fov: 30, swing: 0.1, phMin: 0, cam: { tgt: [0, 1.75, 0], dist: 10.4, th: 0.2, ph: 0.16 }, auto: 6,
  steps: [
    { b: '木1こ', note: '同じ大きさの木と鉄を1こずつ。鉄212.5 g、木13.5 g。鉄のほうが、ずっと重いことが分かります。' },
    { b: '木8こ', note: '木を8こにふやしても108 g。まだ、鉄1このほうが重いです。' },
    { b: '木16こ', note: '木を16このせると216 g。やっと、鉄1こ（212.5 g）とほとんど同じ重さになりました。' },
  ],
  build(s) {
    desk(s); const brass = mat(0xc9a24a, { metalness: 0.45, roughness: 0.35 }), H = 3.5, AR = 2.15; add(s, new THREE.CylinderGeometry(0.85, 1.0, 0.18, 48), 0x5a4636, [0, 0.09, 0]); add(s, new THREE.CylinderGeometry(0.08, 0.12, H - 0.1, 20), brass, [0, H / 2 + 0.1, 0]);
    const beam = new THREE.Group(); beam.position.set(0, H, 0); s.scene.add(beam); const bm = add(s, rbox(AR * 2 + 0.24, 0.13, 0.16, 0.05), brass, [0, 0, 0], beam); add(s, new THREE.SphereGeometry(0.17, 24, 16), brass, [0, 0.02, 0], beam); const nd = add(s, new THREE.ConeGeometry(0.05, 0.75, 12), 0xd6352b, [0, -0.45, 0.14], beam); nd.rotation.z = PI; bm.receiveShadow = false;
    const plate = add(s, rbox(0.9, 0.12, 0.05, 0.03), 0xfdfbf5, [0, H - 0.86, 0.1]); plate.castShadow = false; add(s, new THREE.BoxGeometry(0.025, 0.12, 0.02), 0x37505c, [0, H - 0.86, 0.14]).castShadow = false;
    const pan = () => { const g = new THREE.Group(); s.scene.add(g); const prof = [[0, 0], [0.85, 0.01], [1.05, 0.1], [1.08, 0.13]].map(p => new THREE.Vector2(...p)); add(s, new THREE.LatheGeometry(prof, 56), mat(0xd9b65c, { metalness: 0.4, roughness: 0.35, side: THREE.DoubleSide }), [0, 0, 0], g); g.rods = [0, 1, 2, 3].map(i => { const r = add(s, new THREE.CylinderGeometry(0.014, 0.014, 1, 6), 0x9a8350, [0, 0, 0], g), a = PI / 4 + i * PI / 2, p = new THREE.Vector3(1.05 * Math.cos(a), 0.12, 1.05 * Math.sin(a)), q = new THREE.Vector3(0, 1.98, 0), v = q.clone().sub(p); r.position.copy(p).addScaledVector(v, 0.5); r.scale.y = v.length(); r.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), v.normalize()); return r; }); return g; }, pl = pan(), pr = pan();
    const cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d'); c.fillStyle = '#d9a868'; c.fillRect(0, 0, 128, 128); for (let i = 0; i < 15; i++) { c.strokeStyle = i % 3 ? 'rgba(140,86,40,.35)' : 'rgba(120,70,30,.6)'; c.lineWidth = 1 + (i % 4); c.beginPath(); for (let x = 0; x <= 128; x += 8) c.lineTo(x, 5 + i * 8.6 + 3 * Math.sin(x * 0.05 + i)); c.stroke(); } const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
    const Q = 0.48, wood = Array.from({ length: 16 }, (_, i) => { const m = add(s, new THREE.BoxGeometry(Q, Q, Q), mat(0xffffff, { map: tex, roughness: 0.75 }), [0, 0, 0], pl), l = Math.floor(i / 6), k = i % 6, n4 = l === 2; m.userData.p = n4 ? [(k % 2 - 0.5) * (Q + 0.02), l, (Math.floor(k / 2) - 0.5) * (Q + 0.02)] : [(k % 3 - 1) * (Q + 0.02), l, (Math.floor(k / 3) - 0.5) * (Q + 0.02)]; m.userData.a = i === 0 ? 1 : 0; return m; }); const iron = add(s, rbox(Q, Q, Q, 0.03), mat(0x8d98a1, { metalness: 0.3, roughness: 0.36 }), [0, 0.02 + Q / 2, 0], pr);
    const CNT = [1, 8, 16], lw = s.label('', [0, 0, 0]), li = s.label('鉄 1こ 212.5 g', [0, 0, 0]), lr = s.label('', [0, 4.15, 0], { acc: true }); let ang = 0, va = 0, n0 = 1;
    return (t, dt) => {
      const n = CNT[s.step]; let on = 0; wood.forEach((m, i) => { const w = i < n ? 1 : 0, st = i < n ? cl((s.st - 0.12 * Math.max(0, i - n0 + 1)) * 2.2) : 0; m.userData.a += (Math.min(w, i < n0 ? 1 : st) - m.userData.a) * Math.min(1, dt * 9); const a = m.userData.a, p = m.userData.p; m.visible = a > 0.02; if (a > 0.9) on++; m.position.set(p[0], 0.03 + Q / 2 + p[1] * (Q + 0.004) + (1 - sm(a)) * 1.6, p[2]); }); if (s.st > 3) n0 = n; if (n < n0) n0 = n;
      const df = on * 13.5 - 212.5, tg = 0.23 * Math.tanh(df / 45); va += ((tg - ang) * 14 - va * 3.4) * dt; ang += va * dt; beam.rotation.z = ang; const cx = AR * Math.cos(ang), sy = AR * Math.sin(ang); pl.position.set(-cx, H - 2.0 - sy, 0); pr.position.set(cx, H - 2.0 + sy, 0);      // ang>0＝左（木）が下がる
      lw.set('木 ' + on + 'こ ' + (on * 13.5).toFixed(on % 2 ? 1 : 0) + ' g'); lw.at(-cx, H - 2.42 - sy, 0.9); li.at(cx, H - 2.42 + sy, 0.9); lr.set(on === 16 ? 'ほとんど同じ重さ' : '鉄のほうが重い'); 
    };
  },
});
